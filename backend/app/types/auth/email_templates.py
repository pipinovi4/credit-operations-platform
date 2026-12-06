from enum import Enum

class EmailTemplates(str, Enum):
    VERIFY_EMAIL = "email-verification"
    CHANGE_EMAIL = "email-change-verification"
    PASSWORD_RESET = "password-reset-code"
    CREDIT_REMINDER = "credit-reminder"


__all__ = ["EmailTemplates"]
