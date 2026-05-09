# Orchestrator Quickstart

## How to use
Пишите задачу обычным языком.

Пример:

"Нужно добавить очередь для отправки вебхуков, покрыть тестами и обновить документацию. Срок: сегодня."

Агент с skill `task-orchestrator` должен автоматически:
1. создать план;
2. декомпозировать подзадачи;
3. выполнить и интегрировать;
4. прогнать eval;
5. обновить память, прогресс, риски и ADR (если применимо);
6. выдать финальный отчёт.

## Recommended call pattern
- Указывайте цель и ограничения.
- Если есть критичные файлы/модули, перечисляйте их.
- Если нужен конкретный формат результата (PR, changelog, runbook), пишите сразу.

## Governance Coverage
`task-orchestrator` обязан использовать:
- `docs/project-architecture/task-system-rules.md`
- `docs/project-architecture/goals-and-krs.md`
- `docs/project-architecture/quality-gates.md`
- `docs/project-architecture/progress-log.md`
- `docs/project-architecture/risk-register.md`
- `docs/project-architecture/decisions/`
