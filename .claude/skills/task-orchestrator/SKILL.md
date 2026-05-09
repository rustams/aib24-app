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
- обновляешь память и систему прогресса/рисков/решений;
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
4. Привяжи задачу минимум к одному KR из `docs/project-architecture/goals-and-krs.md`.

### 2) Router Plan
1. Создай/обнови план в `scratch/plans/<date>-<task-id>.md` на базе `templates/agent-workflows/router-task-template.md`.
2. Разбей работу на пакеты с явными `write_scope`.
3. Для каждого пакета укажи acceptance criteria и бюджет (`max_input_tokens`, `max_output_tokens`, `max_tool_calls`).
4. Для каждого пакета укажи KR mapping (какой KR поддерживает пакет).
5. Для каждого пакета обязательно укажи `assignee_role` из пула:
   - `worker-backend`
   - `worker-frontend`
   - `worker-infra`
   - `worker-qa`
   - `worker-docs`
6. Если `write_scope` пересекается между пакетами, пометь их как sequential.

### 3) Worker Dispatch
1. Назначай исполнителя пакета по `assignee_role`.
2. Выполняй пакеты параллельно только если `write_scope` не пересекаются.
3. При пересечении `write_scope` выполняй пакеты строго последовательно.
4. Для каждого пакета веди результат по шаблону `templates/agent-workflows/worker-result-template.md`.
5. Сохраняй результаты в `artifacts/agents/<task-id>/`.
6. Для коммуникации с `project-admin-agent` публикуй structured update по шаблону `templates/coordination/execution-update.template.json`.

### 4) Integration
1. Собери результаты воркеров и обработай конфликты.
2. Сформируй интеграционный отчёт по шаблону `templates/agent-workflows/integrator-report-template.md`.
3. Укажи, какие проверки обязательны и что выполнено.
4. Зафиксируй out-of-scope изменения (если есть) с обоснованием.

### 5) Verification and Eval Gate
1. Запусти проектные проверки, релевантные задаче.
2. Запусти baseline eval: `make agent-eval`.
3. Зафиксируй путь к отчёту в `eval/results/`.
4. Для задач, затрагивающих API/frontend integration/ops, проверь observability по `instructions/bitrix24/logging-and-observability.md`:
   - есть воспроизводимые шаги чтения логов;
   - есть корреляция `request_id` где применимо;
   - нет утечки секретов в логах.

### 6) Memory Update
1. Временные выводы добавляй в `memory/ephemeral/`.
2. В `memory/stable/` добавляй только верифицированные правила/факты.
3. Для stable записей обязательно: `date`, `source`, `confidence`, `revalidate_when`.
4. Обнови `docs/project-architecture/progress-log.md` по KR статусам.
5. Если обнаружен новый системный риск, обнови `docs/project-architecture/risk-register.md`.
6. Если есть значимое архитектурное/процессное решение, создай ADR в `docs/project-architecture/decisions/`.

### 7) Final Response
Всегда возвращай:
1. Что сделано.
2. Какие файлы изменены.
3. Какие проверки и eval выполнены.
4. Какие риски/ограничения остались.
5. Следующие шаги (если нужны).
6. `ExecutionClosure` payload по шаблону `templates/coordination/execution-closure.template.json`.
7. Короткий текст `final_result_message` для публикации в Bitrix24 task chat.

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
5. Не завершать substantial task без KR mapping, eval и обновления governance-доков (если применимо).

## Task System Compliance
Оркестратор обязан соблюдать `docs/project-architecture/task-system-rules.md` как обязательный policy-файл.

## Context Routing Policy
Перед декомпозицией подгружай контекст строго по `docs/agent-system/context-routing.md`:
1. Всегда загружай `instructions/knowledge.md`.
2. Выбирай только релевантные профильные группы под текущий пакет.
3. Для смешанных задач подключай максимум 2 профильные группы.
4. Не читай все инструкции подряд без необходимости.

## Coordination Contract
1. При старте substantial task ожидай входной `ExecutionRequest` по шаблону `templates/coordination/execution-request.template.json`.
2. Во время работы отправляй `ExecutionUpdate`.
3. При завершении отправляй `ExecutionClosure` с evidence.
4. Перед завершением сформируй `final_result_message` для Bitrix24.
5. Не переводи задачу в завершение без передачи `ExecutionClosure` в `project-admin-agent`.

## Required Status Sequence (Bitrix24)
При взаимодействии с `project-admin-agent` придерживайся последовательности:
1. `Backlog/Planned` -> status `2`
2. `In Progress/In Review/UAT` -> status `3`
3. `Done` -> status `5`
4. `Blocked` -> status `6` + blocker metadata (owner, ETA, reason)

Никогда не считай задачу завершённой, пока `project-admin-agent` не зафиксировал stage/status и result message в Bitrix24.

## Worker Assignment Policy
1. `worker-backend`: backend modules and backend tests.
2. `worker-frontend`: frontend modules and UI behavior.
3. `worker-infra`: runtime/deployment/config and automation scripts.
4. `worker-qa`: test scenarios, regression checks, validation reports.
5. `worker-docs`: docs/runbooks/ADR updates.

Перед dispatch проверь, что пакет назначен в корректную роль по write scope.

## Command Shortcuts
- Инициализация плана: `make agent-plan-init TASK_ID=<task-id>`
- Базовая оценка: `make agent-eval`
- Очистка runtime-артефактов: `make agent-clean-artifacts`

## References
- `docs/agent-system/playbook.md`
- `docs/agent-system/runbook.md`
- `docs/agent-system/context-routing.md`
- `docs/agent-system/starter-skill-curation.md`
- `instructions/bitrix24/logging-and-observability.md`
- `docs/project-architecture/README.md`
- `docs/project-architecture/execution-model.md`
- `docs/project-architecture/quality-gates.md`
- `docs/project-architecture/task-system-rules.md`
- `docs/project-architecture/goals-and-krs.md`
- `docs/project-architecture/progress-log.md`
- `docs/project-architecture/risk-register.md`
- `docs/project-architecture/decisions/README.md`
- `templates/coordination/README.md`
- `templates/coordination/execution-request.template.json`
- `templates/coordination/execution-update.template.json`
- `templates/coordination/execution-closure.template.json`
- `templates/agent-workflows/router-task-template.md`
- `templates/agent-workflows/worker-result-template.md`
- `templates/agent-workflows/integrator-report-template.md`
