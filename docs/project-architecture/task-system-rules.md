# Task System Rules

These rules are mandatory for substantial tasks.

## 1. Task Registration
1. Every substantial task must have a `task_id`.
2. A plan file must exist in `scratch/plans/<date>-<task-id>.md`.
3. Task must be mapped to at least one KR from `goals-and-krs.md`.

## 2. Scope Control
1. Each work package must define explicit `write_scope`.
2. Any out-of-scope change requires integrator note and justification.
3. Parallel work is allowed only for disjoint write scopes.

## 3. Artifact Discipline
1. Verbose outputs go to `scratch/tool_outputs/`.
2. Worker outputs go to `artifacts/agents/<task-id>/`.
3. Integrator report must be produced for substantial tasks.

## 4. Quality and Evaluation
1. Relevant tests/checks are mandatory.
2. `make agent-eval` must run before completion.
3. Task is blocked from completion if quality gates fail.
4. Final execution result must be posted to Bitrix24 task chat (`tasks.task.chat.message.send` via `make b24-task-result`).
5. Done stage must use Bitrix status `5`; Blocked stage must use status `6` with blocker fields set.

## 5. Memory Integration
1. Ephemeral findings: `memory/ephemeral/`.
2. Verified durable findings: `memory/stable/`.
3. Stable entries must include `date`, `source`, `confidence`, `revalidate_when`.

## 6. Governance Updates
1. Progress updates must be reflected in `progress-log.md`.
2. New systemic risk must be logged in `risk-register.md`.
3. Significant architecture/process changes require ADR in `decisions/`.
