"""
Auth Route Factory

This file assembles all auth-related routes (login + register)
into the FastAPI application using reusable handler generators.

Supports:
    - Lazy imports (for performance and dependency optimization)
    - Per-role login/register paths

Exported Callables:
- create_login_router()
- create_register_router()

To mount:
    app.include_router(create_login_router(), prefix="/auth/login", tags=["Auth"])
    app.include_router(create_register_router(), prefix="/auth/register", tags=["Auth"])
"""

from app.routes.auth.reset_password import reset_password_router, reset_password_verification_router
from app.routes.auth.change_email import change_email_verification_router, change_email_router
from app.routes.auth.register import invite_register_router, email_verification_router
from app.routes.auth.login import login_router

# Explicit module exports
__all__ = [
    "login_router",
    "invite_register_router",
    "email_verification_router",
    "change_email_router", "change_email_verification_router",
    "reset_password_router", "reset_password_verification_router",
]
