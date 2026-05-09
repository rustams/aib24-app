# Project Operating System (Start Here)

Этот документ — единая точка входа для руководителя проекта, владельца продукта и нового участника команды.

Цель: после прочтения вы должны уметь
- поставить задачу в проект;
- запустить агентное выполнение;
- контролировать прогресс в Bitrix24 и репозитории;
- проверить качество результата и observability;
- закрыть задачу по правилам Done.

## 1. Что это за система

Проект работает как связка 5 подсистем:
1. Product/Project Management (Bitrix24 + PM-регламенты).
2. Agent Execution System (task-orchestrator + worker roles).
3. Memory System (ephemeral/stable знания и фиксация решений).
4. Architecture & Governance (KRs, quality gates, риски, ADR).
5. Logging & Observability (логи, request_id, Bugsnag, install-flow диагностика).

## 2. Где source of truth

Два обязательных слоя:
1. Bitrix24 — портфель задач, статусы, владельцы, сроки, канбан-этапы.
2. Репозиторий — техническая истина выполнения:
- планы: `scratch/plans/`
- артефакты агентов: `artifacts/agents/`
- eval-результаты: `eval/results/`
- архитектурные правила: `docs/project-architecture/`
- процесс управления: `docs/project-management/`

Правило: задача не считается завершённой, пока данные согласованы в обоих слоях.

## 3. Роли агентов

### 3.1 Task Orchestrator
Главный исполнительный агент:
- принимает задачу в свободной форме;
- формализует цель и KR mapping;
- декомпозирует на пакеты;
- назначает worker-роли;
- интегрирует результат;
- запускает проверки/eval;
- публикует execution closure.

Skill: `.claude/skills/task-orchestrator/SKILL.md`

### 3.2 Worker роли
- `worker-backend` — backend логика и backend тесты.
- `worker-frontend` — UI, frontend интеграции, клиентское поведение.
- `worker-infra` — runtime/config/scripts/devops-поток.
- `worker-qa` — acceptance/regression/evidence.
- `worker-docs` — документация, runbook, governance/ADR.

### 3.3 Project Admin Agent
PM-ассистент:
- создаёт/обновляет Epic/Task структуру;
- следит за stage/status pairings;
- собирает evidence и контролирует Done-критерии;
- ведёт синхронизацию Bitrix24 <-> repository artifacts.

Skill: `.claude/skills/project-admin-agent/SKILL.md`

## 4. Управление задачами (Bitrix24)

## 4.1 Канбан-стадии
- Backlog
- Planned
- In Progress
- In Review
- UAT
- Done
- Blocked

## 4.2 Обязательные пары stage/status
- Backlog -> status `2` (Ждёт выполнения)
- Planned -> status `2`
- In Progress -> status `3` (Выполняется)
- In Review -> status `3`
- UAT -> status `3`
- Done -> status `5` (Завершена)
- Blocked -> status `6` (Отложена)

Для Blocked обязательно заполнить:
- blocker owner;
- ETA разблокировки;
- blocker reason.

## 4.3 Иерархия задач
- Epic = top-level задача.
- Task = подзадача Epic.
- Subtask = подзадача Task (глубина не ограничена).

Шаблоны:
- `docs/project-management/bitrix24-templates/epic-template.md`
- `docs/project-management/bitrix24-templates/task-template.md`
- `docs/project-management/bitrix24-templates/naming-and-hierarchy.md`

## 5. Стандартный workflow (end-to-end)

1. PM/PO формулирует цель.
2. Project Admin оформляет Epic/Task в Bitrix24 + KR привязку.
3. Project Admin передаёт `ExecutionRequest` в task-orchestrator.
4. Task-orchestrator строит router plan и назначает worker-пакеты.
5. Workers выполняют пакеты в своих write scopes.
6. Orchestrator интегрирует, запускает проверки и `make agent-eval`.
7. Формируется `ExecutionClosure` + `final_result_message`.
8. Project Admin публикует результат в задачу Bitrix24 (task chat/result), обновляет stage/status.
9. Governance-обновления: progress log, risk register, ADR (если нужно).

Координационные шаблоны:
- `templates/coordination/execution-request.template.json`
- `templates/coordination/execution-update.template.json`
- `templates/coordination/execution-closure.template.json`

## 6. Как запускать работу в новом чате

Базовый сценарий для PM/PO:
1. Дайте задачу обычным языком.
2. Уточните, что выполнение через `task-orchestrator`.
3. Если задача проектная — укажите Epic/Task ID из Bitrix24.
4. Попросите на выходе:
- список изменённых файлов;
- какие проверки и eval выполнены;
- финальный текст результата для Bitrix24;
- остаточные риски и next steps.

Рекомендуемый стартовый промпт:
"Запусти задачу через task-orchestrator: [цель].
Привяжи к KR [..], работай по task-system-rules,
обнови артефакты выполнения и подготовь final_result_message для Bitrix24."

## 7. Память проекта

Модель памяти:
- `memory/ephemeral/` — рабочие временные выводы.
- `memory/stable/` — только верифицированные правила и факты.

Для stable записей обязательны поля:
- date
- source
- confidence
- revalidate_when

Правило: непроверенные гипотезы не попадают в stable.

## 8. Качество и контроль

Обязательный минимум для substantial задач:
1. KR mapping.
2. Acceptance criteria на пакетах.
3. Проверки по задаче + `make agent-eval`.
4. Evidence paths (логи/тесты/артефакты/commit).
5. Обновление governance-доков при изменении статуса/рисков/решений.

Основные документы:
- `docs/project-architecture/goals-and-krs.md`
- `docs/project-architecture/quality-gates.md`
- `docs/project-architecture/task-system-rules.md`
- `docs/project-architecture/progress-log.md`
- `docs/project-architecture/risk-register.md`
- `docs/project-architecture/decisions/README.md`

## 9. Logging & Observability

Ключевой регламент:
- `instructions/bitrix24/logging-and-observability.md`

Что обязательно в интеграционных задачах:
1. Понимание где смотреть логи (container + file).
2. Проверка корреляции `request_id`/`X-Request-ID`.
3. Проверка, что секреты не попадают в логи.
4. Проверка Bugsnag (когда применимо).
5. Воспроизводимые шаги диагностики install/integration flow.

## 10. Context routing (чтобы не раздувать контекст)

Агенты не должны читать все инструкции подряд.

Роутинг задаётся здесь:
- `docs/agent-system/context-routing.md`

Правило:
- всегда читать базовый `instructions/knowledge.md`;
- затем подключать только релевантные группы инструкций (макс 2 профильные группы для смешанной задачи).

## 11. Что смотреть РП каждый день

1. Bitrix24 доска:
- сколько задач в In Progress / In Review / UAT / Blocked;
- где есть просрочки и блокеры.

2. Репозиторий:
- новые `ExecutionClosure` по активным задачам;
- свежие записи в `progress-log.md` и `risk-register.md`.

3. Качество:
- прошли ли проверки и eval;
- есть ли невыполненные UAT.

## 12. Быстрый чеклист Done для PM

Задача может быть закрыта только если:
1. Stage/status пара корректна.
2. Есть финальный result message в Bitrix24.
3. Есть evidence (tests/eval/commit/PR/UAT notes).
4. Нет скрытых блокеров.
5. KR impact зафиксирован.

## 13. Локальный maintenance

Периодически (например, раз в 1-2 недели или при заметном росте workspace) очищать runtime-кэши, которые не являются исходным кодом.

Текущий обязательный кандидат:
1. `frontend/node-compile-cache/` — compile cache Node.js.
2. Безопасная очистка: `rm -rf frontend/node-compile-cache`
3. Папка уже в `.gitignore`, в репозиторий не коммитится.

---

## Карта ключевых документов

- Агентная система:
  - `docs/agent-system/playbook.md`
  - `docs/agent-system/runbook.md`
  - `docs/agent-system/orchestrator-quickstart.md`
- Архитектура и качество:
  - `docs/project-architecture/README.md`
  - `docs/project-architecture/architecture/`
- Управление проектом:
  - `docs/project-management/README.md`
  - `docs/project-management/process/pm-operating-rhythm.md`
  - `docs/project-management/process/sync-regulation.md`
- Координационные шаблоны:
  - `templates/coordination/README.md`
