# Логирование и наблюдаемость (observability)

Документ описывает текущую систему логирования в проекте `newmarketing` и правила работы с ней для разработки, тестирования и code review.

## Цели системы

- Быстро находить причину ошибок установки и работы приложения.
- Иметь единый корреляционный идентификатор запроса (`request_id` / `X-Request-ID`).
- Видеть ошибки одновременно локально (контейнеры/файлы) и во внешнем сервисе (Bugsnag).
- Не ломать dev-режим: наблюдаемость должна работать без production-обвязки.

## Архитектура логирования

### Backend (Python / Django)

- Формат: структурированные JSON-логи.
- Каналы:
  - stdout контейнера `api-python`;
  - файл на хосте: `logs/python/app.log`.
- Корреляция:
  - middleware добавляет `X-Request-ID` в ответ;
  - `request_id` пишется в каждую JSON-запись.
- Декораторы ошибок:
  - `@log_errors(...)` для API-эндпоинтов;
  - исключения логируются с контекстом запроса.
- Клиентские ошибки:
  - фронтенд шлёт события на `POST /api/client-log`;
  - backend пишет их в `main.client` (уровень `ERROR`).

### Frontend (Nuxt)

- Локальный логгер:
  - `frontend/app/utils/logger.ts` (`createLogger`).
  - Используется в middleware/composables вместо deprecated SDK-логгера.
- Глобальные клиентские ошибки:
  - plugin `frontend/app/plugins/client-logger.client.ts`;
  - отправка в backend `/api/client-log`.
- Bugsnag (frontend):
  - plugin `frontend/app/plugins/bugsnag.client.ts`;
  - ключ берётся из `NUXT_PUBLIC_BUGSNAG_API_KEY`.

### Внешний мониторинг (Bugsnag)

- Backend: `BUGSNAG_API_KEY`.
- Frontend: `NUXT_PUBLIC_BUGSNAG_API_KEY`.
- Релиз-стадия:
  - backend: `BUGSNAG_RELEASE_STAGE`;
  - frontend: `NUXT_PUBLIC_BUGSNAG_RELEASE_STAGE`.
- Upload key для sourcemaps/symbols:
  - `BUGSNAG_UPLOAD_API_KEY`.

## Переменные окружения

Минимальный набор:

- `LOG_LEVEL=INFO`
- `LOG_FILE=/var/log/python/app.log`
- `BUGSNAG_API_KEY=...`
- `BUGSNAG_RELEASE_STAGE=development`
- `NUXT_PUBLIC_BUGSNAG_API_KEY=...`
- `NUXT_PUBLIC_BUGSNAG_RELEASE_STAGE=development`
- `BUGSNAG_UPLOAD_API_KEY=...` (для загрузки sourcemaps/symbols)

## Ежедневная работа: команды

### Смотреть backend-логи

```bash
docker compose logs -f api-python
```

### Смотреть файл логов на хосте

```bash
tail -f logs/python/app.log
```

### Найти события по `request_id`

```bash
grep '"request_id":"<REQUEST_ID>"' logs/python/app.log
```

### Проверить install flow

```bash
scripts/check-install-flow.sh https://<active-cloudpub-domain>
```

Ожидаемо:
- `HEAD /install` -> `200`
- `GET /install` -> `200`
- `POST /install` без OAuth-пакета -> `400`

## Как работать при отладке установки

1. Проверить, что используется активный домен Cloudpub из `.env` (`VIRTUAL_HOST`).
2. Прогнать `scripts/check-install-flow.sh`.
3. На реальной установке смотреть параллельно:
   - `docker compose logs -f frontend api-python cloudpub`
4. Если есть сбой:
   - зафиксировать время до минуты;
   - собрать backend JSON-лог по `request_id`;
   - проверить ошибки frontend-консоли и `/api/client-log`.

## Политика REST-логики (v3/v2)

- Новый код: `v3 first`.
- Вызовы идут через `frontend/app/composables/useB24Rest.ts`.
- Если портал не поддерживает конкретный метод `v3`, helper автоматически:
  - переключает этот метод на `v2`;
  - кэширует решение (чтобы ошибка не повторялась на каждой установке).

Это снижает количество повторных ручных установок при несовместимостях API.

## Тестирование логирования

### Backend

Проверка записи client-log:

```bash
curl -X POST http://127.0.0.1:8000/api/client-log \
  -H 'Content-Type: application/json' \
  -d '{"level":"error","message":"test client log","url":"http://localhost/install"}'
```

Ожидание: запись в `api-python` логах с `name=main.client`.

### Bugsnag

- Инициировать тестовую ошибку (frontend/backend).
- Убедиться, что событие появилось в Bugsnag Inbox.
- Проверить `release_stage` и контекст (URL, environment, stack).

## Чеклист для code review

Проверять в каждом PR:

1. Ошибки не «глотаются», а логируются с контекстом.
2. Для HTTP-обработчиков сохраняется корреляция `request_id`.
3. Новые frontend-ошибки не обходят `/api/client-log`.
4. Нет использования deprecated SDK logger API.
5. Для Bitrix REST вызовов используется `useB24Rest` helper.
6. Добавлены/обновлены тестовые шаги (как воспроизвести и проверить лог).
7. В логах нет секретов (токены, пароли, приватные ключи).

## Известные не-критичные предупреждения

- `<Suspense> is an experimental feature...` — предупреждение Vue, не блокирует работу.
- Временные сетевые ошибки Cloudpub (`Ошибка сети, пробуем еще раз`) — относятся к туннелю, не к Django-админке/бизнес-логике.

## Когда эскалировать

Эскалировать как инцидент, если:

- `HEAD/GET /install` стабильно не `200`;
- реальная установка с портала системно падает;
- `api-python` недоступен или не пишет логи;
- Bugsnag полностью недоступен длительное время и нет локального fallback.

## Общие правила разработки (все модули)

### 1. Единая трассировка

- Любой новый backend endpoint должен попадать в структурированные логи.
- Для пользовательских сценариев сохранять связку:
  - frontend событие;
  - backend request/response;
  - внешняя ошибка (Bugsnag), если есть.
- Если появляется новый асинхронный процесс, добавить туда `request_id`/correlation-id (или parent id).

### 2. Frontend

- Не использовать deprecated API SDK/логгера.
- Для ошибок UI:
  - логировать локально через `createLogger`;
  - отправлять критичные события через `/api/client-log`.
- Любые новые интеграции SDK вести через общие composable/helper, не через точечные ad-hoc вызовы в компонентах.

### 3. Backend

- Не возвращать «голые» 500: оборачивать исключения с контекстом.
- Не писать секреты в логи (tokens, passwords, client_secret, refresh_token).
- Для endpoint с бизнес-эффектом (создание/обновление/удаление) логировать:
  - входные параметры (без секретов),
  - результат,
  - причину ошибки.

### 4. Bitrix24 интеграция

- Стандарт: `v3 first`, fallback управляется централизованно в helper.
- Перед добавлением нового метода:
  - проверить документацию через Bitrix24 MCP;
  - проверить runtime на тестовом портале.
- Не дублировать REST-логику в нескольких местах, расширять единый слой доступа.

### 5. Тестирование

- Для каждого изменённого модуля:
  - happy path,
  - один негативный сценарий,
  - проверка логов (есть/нет ожидаемых записей).
- Для регресса использовать минимальный smoke:
  - `/install`,
  - `/api/health`,
  - ключевые пользовательские страницы/виджеты.

### 6. Code review

- Проверять не только корректность кода, но и наблюдаемость:
  - есть ли достаточные логи для диагностики;
  - можно ли воспроизвести проблему по шагам;
  - есть ли проверка в Bugsnag/локальных логах.
- Любой PR, который затрагивает интеграции, должен содержать:
  - краткий тест-план,
  - список затронутых endpoint/страниц,
  - как смотреть логи для этого изменения.

### 7. Операционная дисциплина

- Перед релевантными изменениями фиксировать активный домен (`VIRTUAL_HOST`) и профиль compose.
- После изменений проверять, что контейнеры поднялись без циклических рестартов.
- Если проблема во внешнем туннеле (Cloudpub), разделять это от проблем приложения и фиксировать отдельно.
