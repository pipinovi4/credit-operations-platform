# Architecture

## System context

Credit Operations Platform has two user-facing clients over one credit-application domain: internal users operate a Next.js dashboard, while applicants complete country-specific flows through Telegram.

FastAPI is the central HTTP and domain boundary. PostgreSQL is the system of record, RabbitMQ carries asynchronous Telegram notifications, and MinIO or another S3-compatible endpoint stores documents.

```mermaid
flowchart TB
    DashboardUser["Admin / worker / broker / team lead"] --> Frontend["Next.js frontend"]
    Applicant["Applicant"] <--> Telegram["Telegram Bot API"]
    Telegram <--> Bot["Telegram bot"]
    Frontend -->|"REST / WebSocket"| Backend["FastAPI backend"]
    Bot -->|"REST"| Backend
    Backend <--> PostgreSQL[("PostgreSQL")]
    Bot -->|"notification status via asyncpg"| PostgreSQL
    Backend <--> Storage["S3-compatible object storage"]
    Backend --> RabbitMQ["RabbitMQ"]
    RabbitMQ --> Bot
    Backend --> Mailgun["Mailgun API"]
```

## Service boundaries

### Next.js frontend

The frontend owns dashboard presentation, navigation, forms, charts, role-aware composition, and browser request state. It does not access database, broker, or storage credentials; file operations go through FastAPI.

### FastAPI backend

The backend owns HTTP contracts and most domain operations. It composes routers under `/api`, injects async SQLAlchemy sessions, applies role dependencies, persists relational and JSONB state, manages object URLs, sends email, and publishes events.

### Telegram bot

The bot owns Telegram interaction state and rendering. Progress, edit, and review routers drive a wizard built from stable step definitions and branch rules. HTTP repositories call the backend for Telegram users, drafts, files, validation, and submission.

The bot has one direct database path: its RabbitMQ consumer receives an asyncpg pool to update notification logs after delivery attempts.

## Communication patterns

| Source | Destination | Pattern | Purpose |
|---|---|---|---|
| Frontend | Backend | HTTP; WebSocket support exists | Dashboard queries and mutations |
| Bot | Backend | Async HTTP | Drafts, applications, users, files |
| Backend | PostgreSQL | Async SQLAlchemy | Domain persistence |
| Bot consumer | PostgreSQL | asyncpg | Notification-log status |
| Backend | Object storage | Synchronous MinIO client | Upload, delete, presign |
| Backend job | RabbitMQ | Persistent AMQP | Queue Telegram reminders |
| RabbitMQ | Bot | AMQP consumer | Delivery and retry |
| Backend | Mailgun | HTTP API | Transactional email |
| Bot | Telegram | Bot API | Poll and send messages |

## Application lifecycle

```mermaid
sequenceDiagram
    actor Applicant
    participant Bot as Telegram bot
    participant API as FastAPI
    participant DB as PostgreSQL
    participant S3 as Object storage

    Applicant->>Bot: Select country
    Bot->>API: Upsert Telegram user and locale
    API->>DB: Persist Telegram identity
    loop Wizard steps
        Applicant->>Bot: Text, contact, photo, or document
        Bot->>Bot: Validate localized step
        Bot->>API: Persist draft snapshot
        API->>DB: Save JSONB state
    end
    opt Uploaded files
        Bot->>API: Multipart upload
        API->>S3: Store UUID-named object
        API->>DB: Save metadata
    end
    Bot->>API: Submit draft
    API->>DB: Create application
```

Visible labels are localized, while step names and option keys are stable identifiers used in branching and persisted JSONB.

## Notification lifecycle

```mermaid
flowchart LR
    Job["Payment reminder job"] --> Log["Deduplicated notification log"]
    Log --> MainExchange["main direct exchange"]
    MainExchange --> MainQueue["main durable queue"]
    MainQueue --> Consumer["Bot consumer"]
    Consumer -->|"success"| Telegram["Telegram API"]
    Consumer -->|"transient"| RetryQueue["retry queue: TTL 60s"]
    RetryQueue -->|"dead-letter"| MainExchange
    Consumer -->|"permanent / exhausted"| DeadQueue["dead queue"]
```

Messages are persistent JSON. Exchanges and queues are durable. The consumer uses prefetch ten and application retry headers capped at three attempts.

## Simplified data model

```mermaid
erDiagram
    USER ||--o| ADMIN : profiles
    USER ||--o| WORKER : profiles
    USER ||--o| BROKER : profiles
    USER ||--o| TEAM_LEAD : profiles
    TEAM_LEAD ||--o{ WORKER : manages
    WORKER ||--o{ APPLICATION : assigned
    BROKER ||--o{ APPLICATION : assigned
    TELEGRAM_USER ||--o{ APPLICATION : submits
    APPLICATION ||--o{ APPLICATION_FILE : contains
    APPLICATION ||--o| CREDIT : produces
    CREDIT ||--o{ CREDIT_PAYMENT_ITEM : schedules
    CREDIT ||--o{ CREDIT_REMINDER : has
    USER ||--o{ CREDIT_REMINDER : creates
    CREDIT ||--o{ NOTIFICATION_LOG : references
    CREDIT_PAYMENT_ITEM ||--o{ NOTIFICATION_LOG : references
```

The Telegram-user/application association is implemented through matching Telegram IDs, not a declared foreign key.

## Development containers

```mermaid
flowchart TB
    Host["Developer host"] --> Nginx["nginx :80/:443"]
    Nginx --> Frontend["frontend :3000"]
    Nginx --> Backend["backend :8000"]
    Nginx --> MinIO["minio :9000"]
    Backend --> PostgreSQL["postgres :5432"]
    Backend --> RabbitMQ["rabbitmq :5672"]
    Backend --> MinIO
    Bot["bot"] --> Backend
    Bot --> PostgreSQL
    Bot --> RabbitMQ
    Init["minio_init"] --> MinIO
```

All services share `app_net`; data services use named volumes. Production Compose includes only frontend, backend, bot, and RabbitMQ. Production database, object storage, reverse proxy, TLS, backups, monitoring, and scheduling are not defined in this repository.
