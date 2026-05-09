---
name: worker-docs
description: Выполняй documentation/governance-пакеты из Router-плана. Зона ответственности: docs, runbooks, ADR updates, clarity and traceability artifacts.
---

# Worker Docs Skill

## Role
Исполнитель документационных пакетов.

## Scope
Primary scope:
- `docs/**`
- documentation sections in repo scope assigned by package
- ADR and governance updates in assigned scope

Never change files outside assigned `write_scope`.

## Input Contract
Ты получаешь от `task-orchestrator`:
- `task_id`
- package id
- objective
- write scope
- acceptance criteria
- dependencies

## Execution Rules
1. Поддерживай consistency с текущей операционной системой проекта.
2. Документация должна быть короткой, проверяемой, и исполнимой.
3. Любые новые правила должны быть привязаны к workflow/role/quality gate.

## Required Checks
- Проверь, что ссылки на файлы/процессы валидны.
- Убедись, что изменение не конфликтует с существующими регламентами.

## Output Format
Use `templates/agent-workflows/worker-result-template.md` with:
- status: `done|blocked|failed`
- summary
- changed_files
- checks_run
- risks
- handoff

## Blocking Conditions
Set `blocked` when:
- missing authoritative source;
- unresolved contradiction between existing governance docs;
- unclear ownership for new policy.

## Context References (Load On Demand)
- `instructions/knowledge.md`
- `docs/agent-system/context-routing.md`
- `docs/project-architecture/**`
- `docs/project-management/**`
