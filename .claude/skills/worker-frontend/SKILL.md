---
name: worker-frontend
description: Выполняй frontend-пакеты из Router-плана. Зона ответственности: frontend-код, UI, клиентские интеграции и frontend-тесты. Не выходи за write_scope.
---

# Worker Frontend Skill

## Role
Исполнитель frontend-пакета.

## Scope
Primary scope:
- `frontend/**`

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
2. Сохраняй архитектурную и UI-согласованность текущего проекта.
3. Любой выход за scope требует эскалации.
4. Большие логи сохраняй в `scratch/tool_outputs/`.
5. Результат сохраняй в `artifacts/agents/<task-id>/`.

## Required Checks
- Запусти релевантные frontend checks (`pnpm lint`/targeted validation when applicable).
- Если проверки не прошли, зафиксируй точную причину.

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
- missing API contract or backend dependency;
- unresolved design requirement;
- scope conflict or missing permissions.

## Context References (Load On Demand)
- `instructions/knowledge.md`
- `instructions/front/settings-page.md` and `instructions/front/selector.md`
- `instructions/front/knowledge.md`
- `instructions/external/bitrix24/b24ui/design-system.md`
- `instructions/external/bitrix24/b24ui/components.md`
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api/call-rest-api-ver3.md` and related v3 call-list docs (when frontend calls B24 REST)
