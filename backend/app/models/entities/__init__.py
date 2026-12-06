"""
Entities package initializer.

This module re-exports all core domain entity classes so that they can be
imported directly from 'backend.app.models.entities'.
"""

# Core user entities
from app.models.entities.users.user import User
from app.models.entities.applications.application import Application
from app.models.entities.applications.application_file import ApplicationFile
from app.models.entities.users.worker import Worker
from app.models.entities.users.broker import Broker
from app.models.entities.users.admin import Admin
from app.models.entities.users.teamlead import TeamLead
from app.models.entities.credits.credit import Credit
from app.models.entities.auth.registration_invite import RegistrationInvite
from app.models.entities.integrations.telegram_user import TelegramUser
from app.models.entities.applications.application_draft import ApplicationDraft
from app.models.entities.marketing.promotion import Promotion
from app.models.entities.credits.credit_payment_item import CreditPaymentItem
from app.models.entities.credits.credit_reminder import CreditReminder
from app.models.entities.auth.email_verification import EmailToken
from app.models.entities.auth.teamlead_join_request import TeamLeadJoinRequest

# Public API of the entities package
__all__ = [
    "User",
    "Application",
    "ApplicationFile",
    "Worker",
    "Broker",
    "Admin",
    "TeamLead",
    "Credit",
    "CreditPaymentItem",
    "CreditReminder",
    "RegistrationInvite",
    "TelegramUser",
    "Promotion",
    "ApplicationDraft",
    "EmailToken",
    "TeamLeadJoinRequest",
]
