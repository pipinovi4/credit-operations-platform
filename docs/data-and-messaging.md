# Data and messaging

## PostgreSQL model

The backend uses SQLAlchemy 2 with asyncpg. FastAPI receives `AsyncSession` through `get_async_db`; services also accept sessions explicitly. PostgreSQL JSONB, UUID, array, and enum types are used where appropriate.

### Identity and roles

`users` holds shared authentication and status fields. Admin, worker, broker, and team-lead tables are one-to-one profiles keyed by the user UUID. Team leads can own workers, and workers can create join requests.

### Applications

`telegram_user` stores Telegram identity, chat ID, country, and language. `applications_draft` stores one active draft per Telegram ID, with answers and restoration state in JSONB.

Submitted `applications` store the Telegram ID, assigned worker/broker, assignment timestamps, active flag, and canonical answer JSONB. Application files are separate records pointing to object-storage URLs.

### Credits and notifications

An application can have one credit. Credits can be assigned to workers and brokers and carry a stable status enum. Each credit can contain multiple bank payment items and reminders.

`notification_logs` records deduplication and delivery state for Telegram reminders, with optional references to a credit and payment item.

```mermaid
erDiagram
    USER ||--o| WORKER : profiles
    USER ||--o| BROKER : profiles
    USER ||--o| TEAM_LEAD : profiles
    TEAM_LEAD ||--o{ WORKER : manages
    TELEGRAM_USER ||--o| APPLICATION_DRAFT : "domain link"
    TELEGRAM_USER ||--o{ APPLICATION : "domain link"
    WORKER ||--o{ APPLICATION : assigned
    BROKER ||--o{ APPLICATION : assigned
    APPLICATION ||--o{ APPLICATION_FILE : owns
    APPLICATION ||--o| CREDIT : creates
    CREDIT ||--o{ CREDIT_PAYMENT_ITEM : contains
    CREDIT ||--o{ CREDIT_REMINDER : has
    CREDIT ||--o{ NOTIFICATION_LOG : referenced
    CREDIT_PAYMENT_ITEM ||--o{ NOTIFICATION_LOG : referenced
```

Telegram-ID links are used by code but are not database foreign keys.

## Migrations

Alembic configuration is in `backend/alembic.ini`; revisions are under `backend/alembic/versions`. Production deployment runs `alembic upgrade head` inside the backend container.

Read-only/inspection commands from `backend/`:

```bash
alembic heads
alembic history
alembic current
```

`alembic current` requires a configured database. Upgrades change state and should target a disposable/local database during validation.

## RabbitMQ topology

`rabbitmq/definitions.json` defines three durable direct exchanges and queues:

| Purpose | Exchange | Queue | Routing key |
|---|---|---|---|
| Main | `telegram.notifications.exchange` | `telegram.notifications` | `telegram.notifications` |
| Retry | `telegram.notifications.retry.exchange` | `telegram.notifications.retry` | `telegram.notifications.retry` |
| Dead | `telegram.notifications.dead.exchange` | `telegram.notifications.dead` | `telegram.notifications.dead` |

The retry queue has a 60-second TTL and dead-letters expired messages to the main exchange. The main queue has a dead-letter route to the dead exchange.

### Publisher

The backend producer opens a robust aio-pika connection, obtains the configured exchange, serializes UUID/date/decimal values to JSON, marks the message persistent, and publishes it.

Payment reminder payloads contain the type `payment_reminder`, notification/credit/payment identifiers, Telegram user ID, bank, amount, date, days remaining, and optional language/name data.

### Consumer

The bot opens a robust connection and consumes with prefetch ten:

- success: send Telegram message, mark sent, acknowledge;
- rate limit/network/timeout: increment retry header and republish to retry;
- forbidden/bad request: mark skipped and publish to dead;
- unsupported or exhausted: mark failed and publish to dead.

This is at-least-once broker delivery combined with application logging and deduplication. There is no transactional outbox: the database log and RabbitMQ publication are separate, and failed publication is recorded.

## Object storage

`backend/app/storage/s3.py` connects through `S3_ENDPOINT`. Uploads receive UUID names, infer extensions/content types, and return a URL based on `S3_PUBLIC_URL` and `S3_BUCKET`.

Private routes can derive an object key from a stored URL and issue a time-limited presigned GET. Deletion removes the corresponding object. Backend startup verifies the bucket but does not create it.

Development `minio_init` creates the bucket and enables anonymous downloads. Use that policy only with explicitly non-sensitive development data.
