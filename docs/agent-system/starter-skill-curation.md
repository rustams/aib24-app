# Starter Skill Curation

## Decision
Наследуем знания из starter-скиллов в новую ролевую систему и удаляем legacy skill-папки, чтобы не дублировать инструкции.

## Mapping

1. `bitrix24-static-local-app`
- Интеграция: `worker-frontend`, `worker-infra`
- Где использовать: сборка/архив static app, debug `app_local/index.html`.

2. `develop-b24-frontend`
- Интеграция: `worker-frontend`
- Где использовать: `.client.vue`, B24 UI Kit, JS SDK в iframe.

3. `develop-b24-python`
- Интеграция: `worker-backend`
- Где использовать: Django endpoints, auth decorators, b24 client.

4. `implement-b24-features`
- Интеграция: `worker-backend`, `worker-frontend`, `task-orchestrator`
- Где использовать: widgets, robots, events, queue-driven automation.

5. `manage-b24-environment`
- Интеграция: `worker-infra`
- Где использовать: docker/make/cloudpub/runtime setup.

6. `navigate-b24-project`
- Интеграция: `task-orchestrator`
- Где использовать: быстрый выбор зоны кода и write_scope.

## Remove
Удаляются как отдельные skills (избежать дублирования и случайного вызова):
- `.claude/skills/bitrix24-static-local-app/`
- `.claude/skills/develop-b24-frontend/`
- `.claude/skills/develop-b24-python/`
- `.claude/skills/implement-b24-features/`
- `.claude/skills/manage-b24-environment/`
- `.claude/skills/navigate-b24-project/`
