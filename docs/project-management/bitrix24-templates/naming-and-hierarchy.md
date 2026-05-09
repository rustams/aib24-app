# Naming and Hierarchy Standard

## Purpose
Provide consistent, visually recognizable names and strict parent-child hierarchy for Epics/Tasks/Subtasks.

## Hierarchy Model
- Epic = top-level Bitrix24 task (no parent).
- Task = child of Epic.
- Subtask = child of Task (or child of another Subtask).
- Nesting depth is unlimited.

## Numbering Rules
Use dotted numeric path:
- Epic: `1`, `2`, `3`...
- Task under Epic 1: `1.1`, `1.2`, `1.3`...
- Subtask under task 1.2: `1.2.1`, `1.2.2`...
- Deeper levels continue naturally: `1.2.1.1`, `1.2.1.2`, etc.

## Title Templates

### Epic title
`[EPIC <N>] <Short stage name> :: <Outcome>`

Example:
`[EPIC 1] Billing Core :: Stable invoice and payment flow`

### Task title
`[TASK <N.M>] <Action-oriented title>`

Example:
`[TASK 1.2] Implement webhook retry policy`

### Subtask title
`[SUBTASK <path>] <Action-oriented title>`

Example:
`[SUBTASK 1.2.1] Add retry backoff and jitter`

## Visual Prefixes
- Epic: `[EPIC ...]`
- Task: `[TASK ...]`
- Subtask: `[SUBTASK ...]`

These prefixes are mandatory for fast visual scanning in Bitrix24 lists/boards.

## Parent Link Rule
When creating any non-epic item, `PARENT_ID` must be set to its immediate parent.

## Mapping Rule
Each item must include:
- `task_id` (repo id)
- KR mapping
- links to execution evidence when available

## Rename Rule
If hierarchy changes (move/re-parent), rename affected descendants to keep numbering valid.
