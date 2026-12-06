import os
from pydantic_settings import BaseSettings
from pydantic import EmailStr
from typing import Optional


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")


class Settings(BaseSettings):
    # ─────────────────────────────
    # 📌 DATABASE
    # ─────────────────────────────
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str
    DB_MODE: Optional[str] = None

    SQLALCHEMY_POOL_PRE_PING: Optional[bool] = None
    SQLALCHEMY_POOL_SIZE: Optional[int] = None
    SQLALCHEMY_MAX_OVERFLOW: Optional[int] = None
    SQLALCHEMY_POOL_TIMEOUT: Optional[int] = None

    # ─────────────────────────────
    # 🔐 JWT
    # ─────────────────────────────
    JWT_SECRET: str
    JWT_ALGO: str
    ACCESS_EXPIRE_SECONDS: int
    REFRESH_EXPIRE_SECONDS: int
    REGISTRATION_EXPIRE_SECONDS: int

    # ─────────────────────────────
    # 📧 Email (Mailgun)
    # ─────────────────────────────
    MAILGUN_API_KEY: str
    MAILGUN_DOMAIN: str
    MAILGUN_BASE_URL: str
    MAILGUN_FROM: str

    # ─────────────────────────────
    # 🌐 URLs
    # ─────────────────────────────
    FRONTEND_URL: str
    BACKEND_URL: str
    ALLOWED_ORIGINS: str
    NEXT_PUBLIC_API_URL: Optional[str] = None

    # ─────────────────────────────
    # 🤖 TELEGRAM BOT
    # ─────────────────────────────
    TELEGRAM_BOT_TOKEN: str
    ABOUT_FILE_ID: Optional[str] = None
    TELEGRAM_BOT_SUPPORT_USERNAME: Optional[str] = None

    BOT_SECRET_HEADER: Optional[str] = None
    BOT_SECRET_ENV: Optional[str] = None

    # ─────────────────────────────
    # 🐇 RabbitMQ
    # ─────────────────────────────
    RABBITMQ_HOST: str
    RABBITMQ_PORT: int
    RABBITMQ_USER: str
    RABBITMQ_PASS: str
    RABBITMQ_QUEUE: str
    RABBITMQ_URL:str

    # ─────────────────────────────
    # 🗂️ S3 / MinIO
    # ─────────────────────────────
    S3_ENDPOINT: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_BUCKET: str
    S3_PUBLIC_URL: str

    # ─────────────────────────────
    # 🔗 COMPUTED
    # ─────────────────────────────
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    class Config:
        env_file = ENV_PATH
        env_file_encoding = "utf-8"
        extra = "ignore"   # ← ignore unexpected extra values


settings = Settings()
