from __future__ import annotations

from alembic import context
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from pathlib import Path
from dotenv import load_dotenv
import os
import sys

# ============================================================
# 🔥 PATHS / PROJECT ROOT
# ============================================================

# /app/alembic/env.py -> parents[2] = /app
project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

config = context.config

# ============================================================
# 🔥 LOAD ENV FILE (priority: ENV_FILE > .env.prod > .env)
# ============================================================

env_candidates: list[Path] = []

env_file_override = os.getenv("ENV_FILE")
if env_file_override:
    env_candidates.append(Path(env_file_override))

env_candidates += [
    project_root / ".env.prod",
    project_root / ".env",
]

loaded_env = False
for env_path in env_candidates:
    if env_path.exists():
        print(f"🔧 [alembic] Loading environment from {env_path}")
        load_dotenv(env_path, override=True)
        loaded_env = True
        break

if not loaded_env:
    print("⚠️ [alembic] No .env file found, using system environment variables")

# ============================================================
# 🔥 BUILD DATABASE URL
#   Priority: DATABASE_URL > DB_* components
# ============================================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT")
    DB_NAME = os.getenv("DB_NAME")
    DB_SSLMODE = os.getenv("DB_MODE", "require")  # good default for managed DB

    if not all([DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME]):
        print("❌ Missing DB environment variables:")
        print("DB_HOST:", DB_HOST)
        print("DB_PORT:", DB_PORT)
        print("DB_NAME:", DB_NAME)
        print("DB_USER:", DB_USER)
        raise RuntimeError("Alembic: Missing database environment variables")

    DATABASE_URL = (
        f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        f"?sslmode={DB_SSLMODE}"
    )

print("🔗 [alembic] Using DB URL host/db:",
      f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
      if os.getenv("DB_HOST") else "(from DATABASE_URL)")

config.set_main_option("sqlalchemy.url", DATABASE_URL)

# ============================================================
# 🔥 LOGGING
# ============================================================

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ============================================================
# 🔥 IMPORT MODELS SAFELY (NO named imports!)
# ============================================================
# The goal: ensure Base.metadata is populated.
# We avoid "from app.models import Application" because that can break
# if __init__.py doesn't export it.

from db.session import Base  # noqa: E402

# Import side-effects: load all model classes so they register on Base
# Choose ONE of the imports below depending on your project structure.
# 1) If app/models/__init__.py imports all entities -> use "import app.models"
# 2) If you have app/models/entities package -> use "import app.models.entities"

try:
    import app.models  # noqa: F401,E402
except Exception:
    # fallback if you keep models in entities subpackage
    import app.models.entities  # type: ignore # noqa: F401,E402

target_metadata = Base.metadata

# ============================================================
# 🔥 MIGRATIONS
# ============================================================

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section) or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
