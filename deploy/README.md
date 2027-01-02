# Запуск GitHub Analytics

## Локальный запуск

В GitHub OAuth App укажите `http://127.0.0.1:5173/auth/github/callback` как Authorization callback URL. Такой же адрес должен быть в `GITHUB_CALLBACK_URI` корневого `.env`. Используйте `127.0.0.1` и при открытии фронтенда.

Если локальная YDB ещё не создана, из любого каталога выполните:

```sh
docker run -d --name github-analytics-ydb -h localhost --platform linux/amd64 \
  -p 127.0.0.1:2136:2136 \
  -v github-analytics-ydb-data:/ydb_data \
  -e GRPC_PORT=2136 -e YDB_PDISK_SIZE=4GB \
  ydbplatform/local-ydb:latest
```

При повторном запуске используйте `docker start github-analytics-ydb`. Для уже запущенной YDB на порту 2136 этот шаг пропустите. Дождитесь готовности YDB перед миграциями.

Из корня проекта в первом терминале:

```sh
cd backend
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked uvicorn main:app --host 127.0.0.1 --port 8000
```

Из корня проекта во втором терминале:

```sh
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Откройте `http://127.0.0.1:5173`. Для проверки связи API с YDB откройте
`http://127.0.0.1:8000/health/db`. В этом режиме доступны вход и API чтения и
управления отслеживаниями. Чтобы сработали новые синхронизации и экспорт,
нужны очереди, запущенные обработчики и источник событий для них.

## Облачное развёртывание

### Образ и сервисы

Соберите образ из корня проекта и загрузите его в свой Container Registry:

```sh
docker build --platform linux/amd64 -t github-analytics:local .
```

Из этого образа создайте три приватных Serverless Containers. Для веб-приложения
подходит команда образа по умолчанию. Для остальных ревизий передайте
`/bin/sh` как entrypoint и аргументы `-c` и соответствующую строку из таблицы.

| Ревизия | Команда |
| --- | --- |
| Веб и API | `exec uvicorn web_app:app --host 0.0.0.0 --port "$PORT"` |
| Воркер синхронизации | `exec uvicorn sync_worker:app --host 0.0.0.0 --port "$PORT"` |
| Воркер отчётов | `exec uvicorn report_worker:app --host 0.0.0.0 --port "$PORT"` |

Создайте Serverless YDB, две стандартные очереди и приватный бакет. У обеих
очередей настройте отдельные триггеры с путём `/` и размером пакета 1.
Таймаут ревизии должен превышать таймаут воркера (по умолчанию 240 и 120 секунд
соответственно). Период невидимости сообщения должен превышать таймаут ревизии.
Для исчерпанных попыток настройте DLQ. Сервисным аккаунтам триггеров нужны права
на чтение соответствующей очереди и вызов соответствующего контейнера.

Подставьте ID веб-контейнера и сервисного аккаунта с правом вызова этого
контейнера в [шаблон API Gateway](api-gateway.yaml). Через шлюз публикуется
только веб-приложение. После создания шлюза задайте его HTTPS-адрес с путём
`/auth/github/callback` в GitHub OAuth App и в `GITHUB_CALLBACK_URI`.

### Переменные окружения

Возьмите общие настройки из корневого `.env`: `GITHUB_CLIENT_ID`,
`GITHUB_CLIENT_SECRET`, `GITHUB_CALLBACK_URI`, `GITHUB_AUTHORIZE_URL`,
`GITHUB_TOKEN_URL`, `GITHUB_USER_URL`, `GITHUB_API_VERSION`, `GITHUB_HTTP_TIMEOUT`,
`JWT_ALGORITHM`, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` и `JWT_REFRESH_TOKEN_EXPIRE_DAYS`.

- Для всех трёх ревизий укажите облачные `YDB_ENDPOINT` (с `grpcs://`) и
  `YDB_DATABASE`. Установите `YDB_ANONYMOUS_CREDENTIALS=false` и
  `YDB_METADATA_CREDENTIALS=1`. Прикрепите сервисный аккаунт с правами чтения
  и записи данных YDB. Для миграций используйте учётные данные с правами на
  изменение схемы и выполните `uv run --locked alembic upgrade head` из `backend`
  до запуска ревизий.
- Вебу передайте `JWT_PRIVATE_KEY_PEM` и `JWT_PUBLIC_KEY_PEM` как многострочные
  значения, например через Lockbox. Локальные настройки `JWT_*_KEY_PATH`
  продолжают работать, если ключи предоставлены файлами.
- Вебу нужны `SYNC_QUEUE_URL`, `REPORT_QUEUE_URL`, `REPORT_STORAGE_BUCKET` и
  статический ключ через `AWS_ACCESS_KEY_ID` и `AWS_SECRET_ACCESS_KEY`, с правами
  отправки в очереди и чтения объектов. Воркеру отчётов нужны
  `REPORT_STORAGE_BUCKET` и свой статический ключ с правом записи в бакет.
- Для воркера синхронизации можно задать `GITHUB_SYNC_ACCESS_TOKEN` для запросов
  к публичным репозиториям с аутентификацией.

После запуска откройте адрес API Gateway, войдите через GitHub и добавьте
публичный репозиторий. Дождитесь завершения синхронизации, проверьте снимок
аналитики, создайте отчёт и скачайте CSV.

Документация: [YDB в Docker](https://ydb.tech/docs/en/reference/docker/start),
[интеграция API Gateway с контейнером](https://yandex.cloud/ru/docs/api-gateway/concepts/extensions/containers),
[триггер очереди](https://yandex.cloud/en/docs/serverless-containers/concepts/trigger/ymq-trigger).
