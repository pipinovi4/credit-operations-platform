import enum

class EmailTokenType(str, enum.Enum):
    VERIFY_EMAIL = "verify_email"
    CHANGE_EMAIL = "change_email"
    PASSWORD_RESET = "password_reset"


__all__ = ["EmailTokenType"]