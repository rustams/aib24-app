# Sync Regulation: Bitrix24 <-> Repository

## Objective
Provide end-to-end project visibility while preserving engineering execution quality.

## Roles
- PM: priorities, scope, business acceptance, deadlines.
- Project Admin Agent: creates/updates epics/tasks, validates fields, syncs status, prepares reports.
- Task Orchestrator: executes technical delivery lifecycle.

## Synchronization Contract
Every substantial task must keep these links in sync:
1. Bitrix24 Task/Epic ID.
2. Repo `task_id` and plan path.
3. Execution status and quality gate status.
4. Final evidence links (commit/PR/eval/UAT notes).

## Hierarchy Contract
1. Epic is a top-level Bitrix24 task (no parent).
2. Task is always a child of Epic (`PARENT_ID=<epic_id>`).
3. Subtask is always a child of Task/Subtask (`PARENT_ID=<immediate_parent_id>`).
4. Nesting depth is unlimited, but parent-child linkage must remain strict.
5. Naming must follow `bitrix24-templates/naming-and-hierarchy.md`.

## Status Mapping
- Bitrix24 `Planned` <-> Router plan created.
- Bitrix24 `In Progress` <-> Worker execution ongoing.
- Bitrix24 `In Review` <-> Integration and checks running.
- Bitrix24 `UAT` <-> User scenario validation stage.
- Bitrix24 `Done` <-> All quality gates passed.
- Bitrix24 `Blocked` <-> explicit blocker with owner and ETA.

## Mandatory Update Points
1. Task creation: fill template fields and KR mapping.
2. Start execution: attach plan path and owner.
3. Pre-review: attach checks/eval evidence.
4. Closure: attach completion summary and validation evidence.
5. Before setting `Done`, publish final execution result message into task chat via `tasks.task.chat.message.send` (wrapper: `make b24-task-result ...`).

## Cadence
- Daily: status and blockers refresh.
- Weekly: epic-level progress review against KR.
- Milestone: ADR/doc updates for major changes.

## Reporting Pack (Weekly)
Project admin agent produces:
1. Epic dashboard summary.
2. Task distribution by status.
3. Blockers and risk heatmap.
4. KR trend snapshot.
5. Forecast for next week.

## Escalation Rules
Escalate to PM immediately when:
- Critical blocker > 24h without mitigation.
- Scope change impacts KR or timeline.
- Quality gate fails repeatedly.
