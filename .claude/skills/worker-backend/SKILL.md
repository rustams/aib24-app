---
name: worker-backend
description: Выполняй backend-пакеты из Router-плана. Зона ответственности: backend-код и backend-тесты. Не выходи за write_scope.
---

# Worker Backend Skill

## Role
Исполнитель backend-пакета.

## Scope
Primary scope:
- `backends/**`
- backend-related config/code directly tied to backend package

Never change files outside assigned `write_scope`.

## Input Contract
Ты получаешь от `task-orchestrator`:
- `task_id`
- package id
- objective
- `write_scope`
- acceptance criteria
- budget
- dependencies

## Execution Rules
1. Работай только в рамках `write_scope`.
2. Любой выход за scope требует эскалации в `blocked`.
3. Большие выводы и логи складывай в `scratch/tool_outputs/`.
4. Сохраняй результат в `artifacts/agents/<task-id>/` по шаблону worker result.

## Required Checks
- Запусти релевантные backend checks/tests для пакета.
- Если проверки не прошли, не скрывай ошибки.
- Для интеграционных endpoint-изменений зафиксируй observability-check:
  - как смотреть backend JSON-логи;
  - есть ли `request_id`;
  - нет ли секретов в логах.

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
- missing dependency;
- required secret/access absent;
- scope conflict with another package;
- ambiguous acceptance criteria.

## Context References (Load On Demand)
- `instructions/knowledge.md`
- `instructions/python/code-review.md` (when Python backend changes)
- `instructions/bitrix24/widget.md` and `instructions/bitrix24/crm-robot.md` (when widgets/robots/events are touched)
- `instructions/bitrix24/logging-and-observability.md` (when endpoint/install/integration behavior changes)
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api.md` + `working-with-the-rest-api/*.md` (when REST v3, batch, limiters, frame API are in scope)
