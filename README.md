# Credit Operations Platform

**A production credit-operations system, rebuilt as a public demo.** Applicants apply through a multilingual Telegram bot; a team of workers, brokers, team leads and admins processes every application through a role-based web dashboard, from the first message to the last loan payment.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy%202-4169E1?logo=postgresql&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-retry%20%2B%20DLQ-FF6600?logo=rabbitmq&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

| 240+ | 18 | 4 | 6 | 3 |
|:---:|:---:|:---:|:---:|:---:|
| REST endpoints | database tables | staff roles with RBAC | bot languages | deployable services |

> [!IMPORTANT]
> **This is an anonymized portfolio version of a real system.**
> I designed and built the original platform for a private client, and it ran in production. This repository is **not** the client's live codebase. Before publishing it, I:
> - removed the client's name, branding, domains, social links and infrastructure identifiers;
> - replaced legal documents with demo text and added a fictional seed dataset;
> - disabled the production CI/CD pipeline and published the code without its git history.
>
> Git history was reset when the project was anonymized; the original development history is private.
>
> No real customer data, credentials or business secrets are included. The architecture, the domain logic and the engineering decisions are what I built for production.

**Demo video:** _coming soon_ · **Author:** [Mykyta Bozhenko](https://mykytabozhenko.site)

---

## What problem it solves

A lending intermediary receives credit applications from several countries and passes them through a chain of people: the worker who brought the applicant, the broker who works with partner banks, team leads and admins. The platform turns that chain into one pipeline:

1. **Intake.** An applicant answers a questionnaire in Telegram, adapted to their country, in their own language, and uploads documents. Drafts survive restarts, and every step is validated.
2. **Processing.** Each worker has a personal access code. The applicant enters it in the bot, and the application is linked to that worker. Brokers take applications to partner banks, team leads supervise their workers, and admins see everything.
3. **Credit tracking.** Approved credits get a bank payment schedule, internal reminders and broker commission accounting.
4. **Payment reminders.** A background job finds payments due in 1 or 3 days and delivers Telegram reminders through RabbitMQ, with retries and a dead-letter queue.
5. **Analytics.** Each role sees its own dashboards, metrics and filterable data tables.

## Architecture

```mermaid
flowchart LR
    Applicant(["👤 Applicant"]) <--> TG["Telegram API"]
    TG <--> Bot["🤖 Telegram bot<br/>python-telegram-bot"]
    Staff(["🧑‍💼 Staff<br/>admin · team lead · worker · broker"]) --> Nginx["Nginx"]
    Nginx --> FE["🖥️ Next.js dashboard<br/>React Query"]
    Nginx --> API
    FE -->|"REST, cookie JWT"| API["⚡ FastAPI backend<br/>240+ endpoints · RBAC"]
    Bot -->|"REST (httpx)"| API
    API <--> DB[("🐘 PostgreSQL<br/>SQLAlchemy async · Alembic")]
    API <--> S3[("🪣 MinIO / S3<br/>documents")]
    API -->|"payment events"| MQ{{"🐇 RabbitMQ<br/>retry + dead-letter"}}
    MQ --> Bot
    Bot -->|"delivery status"| DB
    API -.->|"verification, invites"| Mail["✉️ Mailgun"]
```

Three services (API, dashboard, bot) share one domain model and run together in Docker Compose behind Nginx. The bot never writes business data directly: it goes through the API like any other client. The one exception is notification-delivery logs, which it writes to PostgreSQL itself.

## Application lifecycle

```mermaid
flowchart LR
    A["📝 Telegram<br/>questionnaire"] --> B["New application"]
    B -->|"worker's access code"| C["Linked to worker"]
    C -->|"broker assigns it"| D["Assigned to broker"]
    D --> E{"Credit"}
    E --> N["new"] --> T["treatment"]
    T --> AP["approved"]
    T --> R["rejected"]
    AP -->|"payment schedule<br/>+ reminders"| CO["completed"]
```

### Payment reminder delivery

```mermaid
sequenceDiagram
    participant Job as Reminder job
    participant DB as PostgreSQL
    participant MQ as RabbitMQ
    participant Bot as Telegram bot
    participant User as Applicant
    Job->>DB: Find payments due in 1 or 3 days
    Job->>DB: Create notification log (deduplicated)
    Job->>MQ: Publish persistent event
    MQ->>Bot: Deliver (prefetch 10)
    Bot->>User: Telegram reminder
    Bot->>DB: Mark sent / failed / skipped
    Bot-->>MQ: Transient error → retry queue (60s TTL, 3 attempts)
    Bot-->>MQ: Permanent error → dead-letter queue
```

## Roles and permissions

| Capability | Admin | Team lead | Worker | Broker |
|---|:---:|:---:|:---:|:---:|
| Invite new users | ✅ | ✅ (workers) | | |
| Manage users, reassign applications | ✅ | | | |
| View applications | all | own team | own (via access code) | assigned + unassigned |
| Assign applications to themselves | | | | ✅ |
| Create and update credits | ✅ | | | ✅ |
| Edit bank payment schedules | ✅ | | | |
| View credits and payments | all | own team | own | own |
| Internal credit reminders | ✅ | | | |
| Promotions | manage | view | | |
| Dashboards and analytics | global | team | personal | personal |

Each role has its own dashboard router, and access is checked on the server for every request. The frontend only adapts its UI to the role.

## Engineering highlights

- **Generic CRUD layer.** Router factories combine role-specific models, schemas, services and filters, so most of the 240+ endpoints are declared once and generated per role.
- **Auth.** JWT access and refresh tokens in HTTP-only cookies, invite-only registration, email verification, password reset and change of email, rate limiting (slowapi) and WebSocket authentication middleware.
- **Polymorphic users.** Admin, team lead, worker and broker models share one `users` table through SQLAlchemy joined-table inheritance.
- **Flexible applications.** Questionnaire answers live in PostgreSQL JSONB, because the set of fields depends on the country and on earlier answers. Assignments, credits, payments and reminders stay relational.
- **Bot wizard engine.** Conditional steps (country-specific prompts and formats, branching on employment type), an edit and review mode, 13 field validators, draft persistence through the API, document upload to S3, and 7 locales with English fallback.
- **Reliable messaging.** Durable RabbitMQ topology with a retry queue and a dead-letter queue, plus deduplicated notification logs.
- **Frontend.** Next.js 15 App Router and React 19. TanStack React Query manages server state. A fetch wrapper refreshes an expired session and retries once. The UI is role-aware, with charts (Recharts) and Zod-validated metadata contracts.
- **Operations.** Docker Compose for all services, Nginx reverse proxy, a MinIO bucket initializer, health endpoints, and a GitHub Actions pipeline that built images and deployed them to a VPS (kept for reference, disabled here).

## Tech stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.12, FastAPI, async SQLAlchemy 2, asyncpg, Alembic, Pydantic v2, passlib (bcrypt), PyJWT, slowapi |
| Frontend | Next.js 15, React 19, TypeScript, TanStack React Query, Tailwind CSS, Recharts, Zod, Vitest |
| Bot | python-telegram-bot, httpx, aio-pika, ReportLab (PDF) |
| Data | PostgreSQL, RabbitMQ, S3-compatible storage (MinIO API; locally [Silo](https://github.com/pgsty/silo), a maintained MinIO fork) |
| Infrastructure | Docker Compose, Nginx, GitHub Actions, Linux VPS |

## Quick start

You need Docker with Compose.

```bash
git clone https://github.com/pipinovi4/credit-operations-platform.git
cd credit-operations-platform
cp .env.example .env
```

```bash
docker compose --env-file .env -f docker-compose.dev.yml up -d --build
```

Create the schema and load the demo data:

```bash
docker compose --env-file .env -f docker-compose.dev.yml exec backend python -m scripts.init_db
```

```bash
docker compose --env-file .env -f docker-compose.dev.yml exec backend python -m scripts.seed_demo
```

Open **http://localhost** and sign in with one of the demo accounts below. The interactive API docs (Swagger UI) are at **http://localhost/docs**.

The Telegram bot needs its own token: create a bot with [@BotFather](https://t.me/BotFather) and set `TELEGRAM_BOT_TOKEN` in `.env`. Everything else works without it. Emails (verification codes, invites) are written to the backend log, because `EMAIL_BACKEND=console` is set in `.env`.

### Demo accounts

All accounts use the password **`Demo12345!`**.

| Role | Email |
|---|---|
| Admin (super admin) | `admin@example.com` |
| Team lead | `teamlead@example.com` |
| Worker | `worker@example.com`, `worker2@example.com` |
| Broker | `broker@example.com`, `broker2@example.com` |

The seed adds 12 fictional applicants from 8 countries, applications at every stage, credits in every status with payment schedules, reminders and promotions. To start over, run `python -m scripts.seed_demo --reset`.

## Repository structure

```text
.
├── backend/                 FastAPI service
│   ├── app/
│   │   ├── routes/          auth, sessions, CRUD factories, dashboards, analytics, system
│   │   ├── services/        business logic per entity and role
│   │   ├── schemas/         Pydantic contracts
│   │   ├── models/          SQLAlchemy entities and mixins
│   │   ├── permissions/     role resolution and enforcement
│   │   └── jobs/            payment and credit reminder jobs
│   ├── alembic/             42 migrations
│   ├── scripts/             init_db, seed_demo, reminder enqueue
│   └── smoke_tests/         API, auth, model, messaging and storage tests
├── frontend/                Next.js dashboard
│   └── src/{app,components,lib,services,test}
├── bot/                     Telegram bot
│   ├── wizard/              conditional step engine
│   ├── services/validators/ field validation
│   ├── locales/             ar, de, el, en, en_gb, fr, hi
│   └── rabbitmq/            notification consumer
├── rabbitmq/                exchange and queue definitions
├── docs/                    architecture, services, data and messaging, development
└── docker-compose.dev.yml   full local stack
```

## Testing

```bash
cd backend && pytest smoke_tests
```

```bash
cd frontend && npm ci && npm test
```

The backend smoke suite (32 tests) covers auth, models, API boundaries, messaging and storage. The frontend suite (Vitest) covers the auth guard, the HTTP client, configuration mappings and key UI components.

## Documentation

- [Architecture](docs/architecture.md): service boundaries, flows, deployment topology
- [Application services](docs/services.md): backend, frontend and bot internals
- [Data model and messaging](docs/data-and-messaging.md)
- [Development and deployment](docs/development.md), including every environment variable (see also [`.env.example`](.env.example))

## About the author

I'm **Mykyta Bozhenko**, a Python backend engineer working with FastAPI, PostgreSQL and Docker, plus Next.js on the frontend. I built this platform end to end: data model, API, bot, dashboard and deployment.

🌐 [mykytabozhenko.site](https://mykytabozhenko.site) · 💻 [GitHub](https://github.com/pipinovi4)

## License

Released under the [MIT License](LICENSE).
