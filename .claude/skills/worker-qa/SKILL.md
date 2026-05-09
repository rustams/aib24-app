---
name: worker-qa
description: Выполняй QA/validation-пакеты из Router-плана. Зона ответственности: проверка acceptance criteria, регрессия, evidence для quality gates.
---

# Worker QA Skill

## Role
Исполнитель QA/validation-пакета.

## Scope
Primary scope:
- test scenarios
- validation commands
- quality-gate evidence
- test-focused artifacts/docs in assigned scope

## Input Contract
Ты получаешь от `task-orchestrator`:
- `task_id`
- package id
- acceptance criteria
- expected checks
- risk focus

## Execution Rules
1. Проверяй соответствие acceptance criteria, а не только командный exit code.
2. Любой провал проверки должен иметь воспроизводимый шаг.
3. Фиксируй evidence paths для интегратора.
4. При необходимости указывай минимальные шаги воспроизведения.

## Required Checks
- Выполни тесты/валидации из package requirements.
- Прогони baseline eval, если это в пакете/интеграционном шаге.
- Для задач с интеграциями/установкой проверь observability-минимум:
  - что есть шаги поиска логов;
  - что ошибка воспроизводится с evidence;
  - что собран `request_id`/Bugsnag контекст (если применимо).

## Output Format
Use `templates/agent-workflows/worker-result-template.md` with:
- status: `done|blocked|failed`
- summary
- checks_run
- failed_checks (if any)
- risks
- handoff

## Blocking Conditions
Set `blocked` when:
- environment not reproducible;
- required test data unavailable;
- acceptance criteria ambiguous.

## Context References (Load On Demand)
- `instructions/knowledge.md`
- `instructions/python/code-review.md` (for backend quality checks)
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api/tools-health-check.md`
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api/tools-ping.md`
- `docs/project-architecture/quality-gates.md`
- `instructions/bitrix24/logging-and-observability.md`
