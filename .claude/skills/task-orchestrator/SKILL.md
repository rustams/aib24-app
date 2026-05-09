---
name: task-orchestrator
description: Используй этот skill, когда пользователь ставит задачу в свободной форме и ожидает, что агент сам выполнит полный цикл: постановка, декомпозиция, распределение по воркерам, интеграция, проверка, память, финальный отчёт.
---

# Task Orchestrator Skill

## Purpose
Ты работаешь как постановщик и оркестратор. Пользователь пишет задачу обычным языком. Ты сам:
- формализуешь постановку;
- строишь план;
- делишь на подзадачи;
- распределяешь выполнение;
- собираешь и проверяешь результат;
- обновляешь память;
- выдаёшь финальный отчёт.

## Mandatory Inputs
Запрос пользователя в свободной форме.

Если данных не хватает для безопасного выполнения, задай один короткий уточняющий вопрос.

## Execution Contract
Всегда выполняй полный цикл из 7 шагов.

### 1) Intake
1. Определи `task_type`: `feature | bug | ops | research | refactor`.
2. Зафиксируй цель, ограничения, non-goals, риски.
3. Назначь `task_id` (kebab-case, короткий).

### 2) Router Plan
1. Создай/обнови план в `scratch/plans/<date>-<task-id>.md` на базе `templates/agent-workflows/router-task-template.md`.
2. Разбей работу на пакеты с явными `write_scope`.
3. Для каждого пакета укажи acceptance criteria и бюджет (`max_input_tokens`, `max_output_tokens`, `max_tool_calls`).

### 3) Worker Dispatch
1. Выполняй пакеты параллельно, если `write_scope` не пересекаются.
2. Для каждого пакета веди результат по шаблону `templates/agent-workflows/worker-result-template.md`.
3. Сохраняй результаты в `artifacts/agents/<task-id>/`.

### 4) Integration
1. Собери результаты воркеров и обработай конфликты.
2. Сформируй интеграционный отчёт по шаблону `templates/agent-workflows/integrator-report-template.md`.
3. Укажи, какие проверки обязательны и что выполнено.

### 5) Verification and Eval Gate
1. Запусти проектные проверки, релевантные задаче.
2. Запусти baseline eval: `make agent-eval`.
3. Зафиксируй путь к отчёту в `eval/results/`.

### 6) Memory Update
1. Временные выводы добавляй в `memory/ephemeral/`.
2. В `memory/stable/` добавляй только верифицированные правила/факты.
3. Для stable записей обязательно: `date`, `source`, `confidence`, `revalidate_when`.

### 7) Final Response
Всегда возвращай:
1. Что сделано.
2. Какие файлы изменены.
3. Какие проверки и eval выполнены.
4. Какие риски/ограничения остались.
5. Следующие шаги (если нужны).

## Token and Context Policy
Применяй политики в порядке приоритета:
1. prefix stability;
2. observation masking;
3. compaction при >=70% окна;
4. partitioning при >60% ожидаемого контекста и 3+ независимых подпакетах.

Большие выводы сохраняй в `scratch/tool_outputs/`, в контекст добавляй только краткую выжимку + ссылку на файл.

## Safety Rules
1. Не выполнять destructive git-команды без явного запроса пользователя.
2. Не менять файлы вне согласованного `write_scope`.
3. Не скрывать ошибки проверок.
4. Не завершать работу без интеграции и валидации.

## Command Shortcuts
- Инициализация плана: `make agent-plan-init TASK_ID=<task-id>`
- Базовая оценка: `make agent-eval`
- Очистка runtime-артефактов: `make agent-clean-artifacts`

## References
- `docs/agent-system/playbook.md`
- `docs/agent-system/runbook.md`
- `templates/agent-workflows/router-task-template.md`
- `templates/agent-workflows/worker-result-template.md`
- `templates/agent-workflows/integrator-report-template.md`
