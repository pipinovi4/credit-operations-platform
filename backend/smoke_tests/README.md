# Baseline smoke tests

This directory contains a small, independently runnable baseline for representative project boundaries. It is intentionally outside `backend/tests/` so pytest does not load the incomplete legacy `backend/tests/conftest.py`.

## Covered

- full FastAPI application import and representative route composition;
- in-process FastAPI GET, POST, validation, 404, authentication, and role authorization;
- JWT, password hashing, Pydantic validation, role/status contracts, and model properties;
- payment-reminder payload and routing contracts;
- mocked S3 upload, deletion, and presigning;
- Telegram locale lookup, country mapping, wizard filtering, and validators.

RabbitMQ publishing semantics are checked through stable payload/routing contracts; S3 is replaced with a fake client. No PostgreSQL, RabbitMQ, MinIO, Mailgun, Telegram, or network connection is used.

## Run

From `backend/`:

```bash
pytest smoke_tests -v
```

If the execution environment has a pytest output-capture problem, use:

```bash
pytest smoke_tests -v -s
```

Optional lint:

```bash
ruff check smoke_tests
```

This suite is not comprehensive. It does not exercise application lifespan startup, real infrastructure, migrations, full login/registration flows, scheduled jobs, Telegram polling, email delivery, frontend behavior, or every API router.

## Legacy-suite distinction

The historical suite is not a clean baseline because its conftest imports missing `app.main` and `app.db.init_test_db` modules. Many files containing tests also do not match pytest's default `test_*.py` filename pattern. This smoke suite does not repair or depend on those files.
