# Context Routing for Skills

## Goal
Минимизировать лишний контекст: каждый агент читает только релевантные инструкции под текущий тип задачи.

## Source Groups

### Frontend
- `instructions/front/settings-page.md`
- `instructions/front/selector.md`
- `instructions/front/knowledge.md`
- `instructions/external/bitrix24/b24ui/design-system.md`
- `instructions/external/bitrix24/b24ui/components.md`

### Backend/Python
- `instructions/python/code-review.md`
- `instructions/python/knowledge.md`

### Bitrix24 Integrations
- `instructions/bitrix24/widget.md`
- `instructions/bitrix24/crm-robot.md`
- `instructions/bitrix24/mcp.md`
- `instructions/bitrix24/logging-and-observability.md`
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api.md`
- `instructions/external/bitrix24/b24jssdk/working-with-the-rest-api/*.md`

### Queues/Async
- `instructions/queues/prompt.md`
- `instructions/queues/python.md`
- `instructions/queues/server.md`

### Project Core
- `instructions/knowledge.md`
- `README.md` sections:
  - `Аутентификация и безопасность`
  - `API endpoints`
  - `Frontend: структура и работа с Bitrix24`
  - `Встройки (Widgets), События (Events) и Роботы (Robots)`

## Routing Rules
1. Всегда начинай с `instructions/knowledge.md`.
2. Затем подключай только один профиль задачи:
- UI/страницы/компоненты: Frontend.
- API/бэкенд/валидация Python: Backend/Python.
- REST Bitrix24, frame, batch, лимиты, логирование: Bitrix24 Integrations.
- Фоновые задачи/очереди/воркеры: Queues/Async.
3. Если задача смешанная (например frontend + REST), подключай максимум 2 профильные группы.
4. При конфликте между локальными docs и imported docs:
- сначала следуй локальным правилам проекта;
- imported docs используй как reference для API/SDK деталей.
