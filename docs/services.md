# Application services

## FastAPI backend

### Startup and middleware

`backend/main.py` constructs the application, configures CORS and SlowAPI, installs access-token and WebSocket middleware, and verifies the configured storage bucket. The current access-token middleware has an empty protected-path list; authorization is primarily implemented through route dependencies in `app/permissions`.

### Router composition

`create_api_router()` mounts these groups below `/api`:

- authentication: login, invite registration, verification, email changes, and password reset;
- sessions: refresh and logout;
- entities: role CRUD, applications, files, drafts, Telegram users, validation, and team-lead joining;
- dashboards: admin, worker, broker, team lead, and credit reminders;
- analysis: metadata-driven entity analysis and WebSocket support;
- system: ping, status, route information, and dashboard endpoints.

CRUD factories combine role-specific model, schema, service, interface, and filter bundles. Dashboard services use dedicated query and pagination classes rather than a formal repository abstraction.

### Domain organization

Pydantic schemas define input/output contracts. SQLAlchemy entities define persistence. Services perform business checks, assignments, filters, pagination, and integration calls. Async sessions come from `get_async_db` or explicit service parameters.

Mixins provide UUIDs, timestamps, authentication fields, and soft deletion. Route/database decorators normalize common transaction and HTTP error behavior.

### Authentication

Login produces JWT access and refresh tokens set as secure, HTTP-only, strict same-site cookies. Refresh-token records hold hashes and session metadata. `get_current_user` decodes the access token, loads the user, rejects deleted users, and supplies `require_role`.

The shared `users` table is complemented by one-to-one admin, worker, broker, and team-lead profile tables.

### Files, email, and jobs

File routes accept multipart uploads, write bytes to S3-compatible storage, and persist metadata. UUID names avoid filename collisions; private routes can issue presigned downloads.

Mailgun-oriented services handle verification, invitations, reset, and reminder email. Static HTML templates coexist with Python-side message composition.

`payment_reminders.py` selects payments due in one or three days, creates deduplicated logs, and publishes RabbitMQ events. `admin_credit_reminder.py` sends database-backed email reminders. No Celery worker or repository-defined cron schedule exists.

## Next.js frontend

### Pages

The App Router exposes authentication, dashboard, analysis, credits, account, and logout pages. Dashboard features cover metrics, user management, invites, team-lead requests, and promotions. Credit features cover applications, credits, bank payment items, reminders, and completion workflows.

### API and state

`src/lib/http.ts` builds API URLs, sends cookies, adds correlation IDs, applies timeouts, parses FastAPI-style errors, serializes concurrent refresh attempts, retries once after refresh, and signals expired authentication.

TanStack React Query and feature hooks manage remote data. Lazy-bucket hooks provide incremental loading. Zod validates selected metadata contracts, and Recharts renders charts.

An `AuthGuard` uses a local-storage user summary for browser routing. Backend HTTP-only cookies authorize API calls. Stored role values configure navigation, API paths, forms, and dashboards.

There is no frontend localization framework; visible text is embedded in feature configuration and JSX.

## Telegram bot

### Update routing

`bot/main.py` creates a polling application with a `/start` command, callback dispatcher, non-command message dispatcher, global error handler, and startup/shutdown hooks.

The dispatcher restores `ApplicationSessionState`, removes stale UI, selects a progress/edit/review router, and routes file or text input appropriately.

### Wizard and persistence

`config/master_steps.py` defines baseline order and country restrictions. `config/branches.py` maps canonical enum and yes/no values to conditional steps. Validator services handle identifiers, dates, documents, phones, income, and enum choices.

Drafts store locale, country, mode, current step/index, answers, queue state, and Telegram UI state. Repositories communicate with FastAPI, which persists snapshots as JSONB.

### Localization

`bot/locales/core.py` owns the registry. Packages register titles, buttons, bodies, UI labels, steps, country overrides, common values, and errors. `translate(lang, dotted.key)` resolves keys, formats placeholders, and falls back to English.

Country configuration maps supported countries to default languages. Resolution uses Telegram context, then the persisted backend user, then `en`/`US`.

Supported countries are the US, Canada, the UK, Germany, France, Greece, India and the UAE, with English, German, French, Greek, Hindi and Arabic locales.

### Notifications

Startup creates an asyncpg pool and `TelegramNotificationConsumer`. The consumer sends HTML Telegram messages and updates notification logs. Rate limits and network failures are retried; forbidden/bad-request failures and exhausted retries enter the dead path.

The event contains `language_code`, although the current reminder renderer does not use it.
