# Agent System Playbook

## Purpose
This playbook defines a production baseline for agent work in this repository with three goals:
- minimize token and latency costs without quality loss;
- keep durable project memory across runs;
- run multi-agent work safely with deterministic integration.

## Default Architecture
Use `Router -> Workers -> Integrator`.

### Router
Responsibilities:
- classify request (`feature`, `bug`, `ops`, `research`, `refactor`);
- split into bounded subtasks with explicit input/output contracts;
- assign ownership by file/module to avoid write conflicts;
- define token, tool-call, and time budgets per subtask.

Router output format:
- task id
- objective
- owner (`worker-1`, `worker-2`, ...)
- assignee role (`worker-backend|worker-frontend|worker-infra|worker-qa|worker-docs`)
- write scope (exact files/directories)
- acceptance criteria
- budget (`max_input_tokens`, `max_output_tokens`, `max_tool_calls`)
- risk level

### Worker Role Matrix
- `worker-backend`: `backends/**`, backend API/domain logic, backend tests.
- `worker-frontend`: `frontend/**`, UI behavior, frontend integration.
- `worker-infra`: `docker-compose.yml`, `makefile`, `scripts/**`, deployment/runtime config.
- `worker-qa`: test plans, validation scenarios, verification commands, regression checks.
- `worker-docs`: `docs/**`, runbooks, ADR updates, product/engineering documentation.

Assignment rules:
1. Every package must have `assignee_role`.
2. One file/module owner per iteration (no overlapping write ownership).
3. If write scopes overlap, packages must be sequential, not parallel.

Skill mapping:
1. `worker-backend` -> `.claude/skills/worker-backend/SKILL.md`
2. `worker-frontend` -> `.claude/skills/worker-frontend/SKILL.md`
3. `worker-infra` -> `.claude/skills/worker-infra/SKILL.md`
4. `worker-qa` -> `.claude/skills/worker-qa/SKILL.md`
5. `worker-docs` -> `.claude/skills/worker-docs/SKILL.md`

### Workers
Responsibilities:
- execute one bounded task;
- avoid touching files outside assigned write scope;
- return a structured result with evidence.

Worker result format:
- `status`: `done | blocked | failed`
- `summary`: short what changed
- `changed_files`: list
- `checks`: tests/commands executed
- `risks`: regressions or unknowns
- `handoff`: what integrator needs next

### Integrator
Responsibilities:
- merge worker outputs;
- resolve integration issues;
- run verification suite;
- publish final summary and update memory.

## Context and Token Policy
Use the policy order below:
1. `KV/prefix stability`
2. `observation masking`
3. `compaction`
4. `context partitioning`

### Prefix Stability Rules
- Keep static instructions and schemas byte-stable.
- Put dynamic metadata at the tail, not in static prefix.
- Reuse stable prompt fragments and prompt cache keys per workflow.

### Observation Masking Rules
- If tool output is verbose, write full output to `scratch/tool_outputs/`.
- Keep only compact summary + file reference in active context.
- Never mask recent error traces during active debugging.

### Compaction Triggers
- Soft trigger: total context usage >= 70%.
- Hard trigger: total context usage >= 80%.
- Compaction summary must preserve:
  - user constraints;
  - accepted decisions;
  - open risks;
  - next concrete actions.

### Partitioning Triggers
- Planned context for a task > 60% of window.
- 3+ independent subtasks exist.
- Expected coordination overhead is lower than single-context overflow cost.

## Memory Model
Use two layers.

### Stable Memory (`memory/stable/`)
Store durable facts:
- architecture decisions;
- coding conventions;
- runbook decisions;
- validated incident lessons.

### Ephemeral Memory (`memory/ephemeral/`)
Store working state:
- current rollout snapshots;
- temporary assumptions;
- in-progress diagnostics.

### Memory Write Rules
- Persist only validated facts.
- Each memory item must include:
  - `date`
  - `source`
  - `confidence`
  - `revalidate_when`
- Promote ephemeral -> stable only after verification.

## File-System-First Context
Use repository storage as external context buffer:
- `scratch/tool_outputs/`: large tool outputs
- `scratch/plans/`: active execution plans
- `artifacts/agents/`: worker outputs
- `eval/results/`: evaluation runs

Guideline: do not keep large raw outputs in chat context when file references are enough.

## Multi-Agent Guardrails
- max 3-5 workers per integrator.
- disjoint write scopes by default.
- no destructive git operations by workers.
- mandatory output validation before integration.
- explicit escalation on blockers, no silent assumptions.

## Evaluation Gate
Every substantial change should run a baseline evaluation:
- quality dimensions: correctness, completeness, source quality, tool efficiency, process hygiene;
- operational dimensions: token/task, cache hit ratio (if available), time-to-result, rework rate.

Fail gate if:
- critical dimension score < threshold;
- regression exceeds agreed delta;
- required verification checks were skipped without reason.

## KPI Targets (Initial)
- reduce median `token_per_task` by 25% from first baseline.
- keep `first_pass_success_rate` >= 70%.
- keep `rework_rate` <= 20%.
- maintain `time_to_validated_result` trend downward week-over-week.

## Operating Rhythm
- per task: route -> execute -> integrate -> evaluate -> memory update.
- weekly: review KPI trends and tune budgets/triggers.
- monthly: consolidate memory and remove stale rules.
