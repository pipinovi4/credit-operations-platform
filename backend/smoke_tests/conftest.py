from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest


BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = BACKEND_ROOT.parent
BOT_ROOT = REPOSITORY_ROOT / "bot"

# Import the backend as production containers do, without reading real credentials.
sys.path.insert(0, str(BACKEND_ROOT))
sys.path.append(str(BOT_ROOT))

SAFE_TEST_ENV = {
    "DB_USER": "smoke_user",
    "DB_PASSWORD": "smoke_password",
    "DB_HOST": "127.0.0.1",
    "DB_PORT": "65432",
    "DB_NAME": "smoke_database",
    "DB_MODE": "disable",
    "SQLALCHEMY_POOL_PRE_PING": "false",
    "SQLALCHEMY_POOL_SIZE": "1",
    "SQLALCHEMY_MAX_OVERFLOW": "0",
    "SQLALCHEMY_POOL_TIMEOUT": "1",
    "JWT_SECRET": "smoke-suite-only-secret",
    "JWT_ALGO": "HS256",
    "ACCESS_EXPIRE_SECONDS": "900",
    "REFRESH_EXPIRE_SECONDS": "3600",
    "REGISTRATION_EXPIRE_SECONDS": "3600",
    "MAILGUN_API_KEY": "test-only-key",
    "MAILGUN_DOMAIN": "example.invalid",
    "MAILGUN_BASE_URL": "https://example.invalid",
    "MAILGUN_FROM": "noreply@example.invalid",
    "FRONTEND_URL": "http://testserver",
    "BACKEND_URL": "http://testserver",
    "ALLOWED_ORIGINS": "http://testserver",
    "TELEGRAM_BOT_TOKEN": "000000000:test-only-token",
    "RABBITMQ_HOST": "127.0.0.1",
    "RABBITMQ_PORT": "5672",
    "RABBITMQ_USER": "smoke",
    "RABBITMQ_PASS": "smoke",
    "RABBITMQ_QUEUE": "telegram.notifications",
    "RABBITMQ_URL": "amqp://smoke:smoke@127.0.0.1:5672/",
    "S3_ENDPOINT": "http://127.0.0.1:9000",
    "S3_ACCESS_KEY": "smoke-access",
    "S3_SECRET_KEY": "smoke-secret",
    "S3_BUCKET": "smoke-bucket",
    "S3_PUBLIC_URL": "http://test-storage.invalid",
}

for key, value in SAFE_TEST_ENV.items():
    os.environ[key] = value


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"
