# Development and deployment

## Local topology

`docker-compose.dev.yml` is the only self-contained topology. It starts Nginx, Next.js, FastAPI, the Telegram bot, RabbitMQ, PostgreSQL 16, MinIO, and a one-shot bucket initializer. Services share `app_net` and load a root `.env` where configured.

The backend validates most settings during import, so integrations not exercised immediately may still need correctly formatted development placeholders.

Start from `.env.example`: every value in it is a working local placeholder. With `EMAIL_BACKEND=console`, verification codes and invites are written to the backend log instead of being sent through Mailgun.

The Alembic history begins with an empty baseline, because the original database was created from the models and stamped afterwards. `scripts/init_db.py` handles this: on an empty database it creates the schema from the models and stamps `head`, and on an existing one it runs `alembic upgrade head`.

## Docker Compose workflow

```bash
# Validate
docker compose --env-file .env -f docker-compose.dev.yml config

# Start and build
docker compose --env-file .env -f docker-compose.dev.yml up --build

# Create the schema (empty DB) or migrate (existing DB)
docker compose --env-file .env -f docker-compose.dev.yml exec backend python -m scripts.init_db

# Load fictional demo data (add --reset to recreate it)
docker compose --env-file .env -f docker-compose.dev.yml exec backend python -m scripts.seed_demo

# Inspect
docker compose --env-file .env -f docker-compose.dev.yml ps
docker compose --env-file .env -f docker-compose.dev.yml logs backend frontend bot rabbitmq

# Stop without deleting named data volumes
docker compose --env-file .env -f docker-compose.dev.yml down
```

Adding `--volumes` would delete local PostgreSQL, RabbitMQ, and MinIO data and is intentionally not part of the routine workflow.

MinIO stopped publishing free community Docker images, so the local object storage runs on [Silo](https://github.com/pgsty/silo) (`pgsty/silo`), an AGPL fork of MinIO with the same S3 API, `MINIO_*` variables and data layout. The image is pinned by digest and also provides the `mc` client used by `minio_init`. The backend talks to it through the regular MinIO Python client.

## Environment variables

All of them are listed with safe placeholder values in [`.env.example`](../.env.example).

| Variable(s) | Service | Purpose |
|---|---|---|
| `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_MODE` | Backend, bot | PostgreSQL and SSL mode |
| `SQLALCHEMY_POOL_PRE_PING`, `SQLALCHEMY_POOL_SIZE`, `SQLALCHEMY_MAX_OVERFLOW`, `SQLALCHEMY_POOL_TIMEOUT` | Backend | Connection pool |
| `JWT_SECRET`, `JWT_ALGO`, `ACCESS_EXPIRE_SECONDS`, `REFRESH_EXPIRE_SECONDS`, `REGISTRATION_EXPIRE_SECONDS` | Backend | Tokens and lifetimes |
| `MAILGUN_API_KEY`, `MAILGUN_DOMAIN`, `MAILGUN_BASE_URL`, `MAILGUN_FROM` | Backend | Transactional email |
| `EMAIL_BACKEND` | Backend | `console` logs emails instead of sending them; `mailgun` sends them |
| `FRONTEND_URL`, `BACKEND_URL`, `ALLOWED_ORIGINS`, `NEXT_PUBLIC_API_URL` | Backend/frontend | URLs and CORS |
| `TELEGRAM_BOT_TOKEN`, `SUPPORT_USERNAME`, `APPLICATION_NAME` | Bot | Telegram and display settings |
| `ABOUT_FILE_ID`, `TELEGRAM_BOT_SUPPORT_USERNAME`, `BOT_SECRET_HEADER`, `BOT_SECRET_ENV` | Backend | Optional bot metadata/security configuration |
| `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_USER`, `RABBITMQ_PASS`, `RABBITMQ_QUEUE`, `RABBITMQ_URL` | Backend, bot | Message broker |
| `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_BUCKET`, `S3_PUBLIC_URL` | Backend | Object storage |
| `ENV` | Backend | Environment name shown by the status endpoint |
| `DOCKER_NAMESPACE` | Production Compose | Docker Hub namespace for prebuilt images |

Most backend settings are required at import time. Bot display settings have defaults. Never commit real values.

## Native commands

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:application --host 0.0.0.0 --port 8000 --reload
```

Startup requires reachable PostgreSQL and object storage. It fails if the configured bucket does not exist.

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

Browser requests use `NEXT_PUBLIC_API_URL` or same-origin paths. Server-side requests go directly to the Docker backend at `http://backend:8000`.

### Telegram bot

```bash
cd bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

This starts real Telegram polling and RabbitMQ consumption. Use only development credentials and services.

## Scheduled jobs

The payment enqueue script can run from the backend environment:

```bash
cd backend
python -m scripts.enqueue_payment_reminders
```

This is not a validation command: it reads payment schedules, creates logs, and publishes events. Use only a disposable stack. The repository does not define its production schedule.

## Validation

### Backend

```bash
cd backend
ruff check .
radon cc app -s
pytest
```

Known limitation: `tests/conftest.py` imports missing `app.main` and `app.db.init_test_db`. Several test-bearing modules also lack default pytest filename prefixes.

### Frontend

```bash
cd frontend
npm ci
npx tsc --noEmit
npx eslint .
npm run build
```

No frontend unit or end-to-end tests are committed. The package's lint script calls `next lint`; direct ESLint invocation matches the installed setup more closely.

### Bot

```bash
python -m compileall bot
cd bot
black --check .
isort --check-only .
```

Black and isort are development dependencies. No automated bot tests are committed.

### Compose and images

```bash
docker compose --env-file .env -f docker-compose.dev.yml config
docker build -f backend/Dockerfile backend
docker build -f bot/Dockerfile bot
docker build -f frontend/Dockerfile frontend
```

Builds need network access and create local images/cache.

## Production deployment represented here

The original pipeline is kept, commented out, in `.github/workflows/deploy.yml.disabled` and does not run in this public demo. It detected changed services, built and pushed images, uploaded production Compose over SCP, started remote services, ran migrations, and checked health. To re-enable it, uncomment the file, rename it to `deploy.yml`, and configure the `SERVER_*`, `DOCKERHUB_*` secrets and the `PUBLIC_BASE_URL` variable.

Production Compose is incomplete infrastructure: it does not contain PostgreSQL, object storage, Nginx, TLS, backups, monitoring, or job scheduling. Those dependencies must be external, but their implementation is outside this repository.

## Public demo changes

This repository is an anonymized version of a production system. Compared with the original:

- client branding, domains, social links, the Docker Hub namespace and VPS paths were replaced or removed;
- the public offer document was replaced with demo terms;
- debug output that printed request bodies and applicant data was removed or turned into debug-level logging;
- `.env.example`, `scripts/init_db.py`, `scripts/seed_demo.py` and the console email backend were added;
- the CI/CD pipeline was disabled and the code was published without its git history.
