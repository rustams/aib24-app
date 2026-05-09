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
Canonical mapping for project group `53`:

| Kanban stage | stageId | Required status | Status meaning |
|---|---:|---:|---|
| Backlog | 107 | 2 | Waiting |
| Planned | 97 | 2 | Waiting |
| In Progress | 99 | 3 | In progress |
| In Review | 103 | 3 | In progress |
| UAT | 105 | 3 | In progress |
| Done | 101 | 5 | Completed |
| Blocked | 109 | 6 | Deferred/Blocked |

Operational note: stage and status are independent in Bitrix24 and must be set intentionally.

For `Blocked` state, these fields are mandatory:
- `Blocker owner`
- `Unblock ETA`
- blocker reason (comment in task chat)

## Required Transition Sequence
All substantial tasks must follow this sequence:
1. `Backlog` -> `Planned` (status `2`)
2. `Planned` -> `In Progress` (status `3`)
3. `In Progress` -> `In Review` (status `3`)
4. `In Review` -> `UAT` (status `3`)
5. `UAT` -> `Done` (status `5`)

At any point, task may move to `Blocked` with status `6`; resume returns to the relevant active stage with status `3` (or `2` if work not started).

## Mandatory Update Points
1. Task creation: fill template fields and KR mapping.
2. Start execution: attach plan path and owner.
3. Pre-review: attach checks/eval evidence.
4. Closure: attach completion summary and validation evidence.
5. Before setting `Done`, publish final execution result message into task chat via `tasks.task.chat.message.send` (wrapper: `make b24-task-result ...`).
6. For `Blocked`, set blocker owner and unblock ETA custom fields.
7. For `Blocked`, set status `6` and post blocker reason comment.
8. For `Done`, set status `5` and ensure quality gates are passed.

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
