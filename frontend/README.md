# GitHub Analytics — интерфейс

Требуется Node.js 22.12+ (или 20.19+). Из папки `frontend`:

```sh
npm ci
npm run dev
```

Откройте `http://127.0.0.1:5173`. Vite проксирует `/api` в backend на
`http://127.0.0.1:8000`. Для другого адреса задайте `BACKEND_URL` при запуске.
Backend запускается отдельно из папки `backend` командой `uv run uvicorn main:app`.

## Вход через GitHub

В настройках OAuth App и в корневом `.env` для backend задайте один и тот же
callback URL фронтенда:

```dotenv
GITHUB_CALLBACK_URI=http://127.0.0.1:5173/auth/github/callback
```

Используйте тот же хост при открытии приложения, чтобы браузер отправил cookie
состояния запроса. Страница callback передаёт код и state в существующий
`/api/auth/github/callback`. Токены приложения хранятся в текущей вкладке
(`sessionStorage`), access-токен обновляется через API. Выход очищает локальную
сессию.

## Сборка

```sh
npm run build
```

Раздавайте `dist/` с fallback на `index.html` для `/auth/github/callback` и
проксируйте `/api/*` в FastAPI на том же домене. Для облака задайте HTTPS callback
этого домена. Облачные очереди и хранилище для синхронизации и CSV настраиваются
по корневому README.
