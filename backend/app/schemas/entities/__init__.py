"""
Entity schemas package initializer.

This module re-exports the core Pydantic schemas for each user role/entity in the system.
Use it to import all entity-level schemas from a single access point.
"""

# Admin schema — full-access user with system-wide control
from app.schemas.entities.users.admin_schema import AdminSchema
from app.schemas.entities.credits.credit_schema import CreditSchema
from app.schemas.entities.users.teamlead_schema import TeamLeadSchema

# User schema — base representation of any system user
from app.schemas.entities.users.user_schema import UserSchema

# Application schema — end user submitting applications
from app.schemas.entities.applications.application_schema import ApplicationSchema

# Worker schema — internal employee managing application applications
from app.schemas.entities.users.worker_schema import WorkerSchema

# Broker schema — external partner referring and tracking applications
from app.schemas.entities.users.broker_schema import BrokerSchema

# ApplicationFile schema
from app.schemas.entities.applications.application_schema import ApplicationSchema

# TelegarmUser schema
from app.schemas.entities.integrations.telegram_user_schema import TelegramUserSchema

# ─────────────────────────────────────
# Unified forward-ref rebuild
# ─────────────────────────────────────
for schema in (AdminSchema, ApplicationSchema, WorkerSchema, BrokerSchema, UserSchema, CreditSchema):
    for attr_name in dir(schema):
        attr = getattr(schema, attr_name)
        if hasattr(attr, "model_rebuild"):
            attr.model_rebuild()


# Public API of the entity schemas package
__all__ = [
    "AdminSchema",
    "ApplicationSchema",
    "WorkerSchema",
    "BrokerSchema",
    "UserSchema",
    "ApplicationSchema",
    "TelegramUserSchema",
    "TeamLeadSchema",
]
