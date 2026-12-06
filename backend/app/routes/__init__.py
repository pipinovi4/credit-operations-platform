from fastapi import APIRouter


def create_api_router() -> APIRouter:
    from .auth import (
        login_router, invite_register_router,
        email_verification_router, change_email_verification_router,
        reset_password_verification_router, reset_password_router,
        change_email_router
    )
    from .entities import (
        create_crud_router,
        admin_dashboard_router,
        worker_dashboard_router,
        broker_dashboard_router,
        application_router,
        application_files_public_router,
        application_files_private_router,
        validate_access_code_router,
        create_analyze_router,
        telegram_user_router,
        application_draft_router,
        team_lead_dashboard_router,
        team_lead_join_router,
        credit_reminder_router
    )
    from .sessions import (
        refresh_router, logout_router
    )
    from .system import create_system_router

    router = APIRouter(prefix="/api")

    # test
    router.include_router(email_verification_router, prefix="/auth/register", tags=["Test"])

    # System endpoints
    router.include_router(create_system_router(), prefix="/system", tags=["System"])

    # Auth endpoints
    router.include_router(login_router, prefix="/auth/login", tags=["Auth"])
    router.include_router(invite_register_router, prefix="/auth/register", tags=["Auth"])
    router.include_router(change_email_router, prefix="/auth/change_email", tags=["Auth"])
    router.include_router(reset_password_router, prefix="/auth/password_reset", tags=["Auth"])
    router.include_router(change_email_verification_router, prefix="/auth/change_email", tags=["Auth"])
    router.include_router(reset_password_verification_router, prefix="/auth/password_reset", tags=["Auth"])

    # Session endpoints
    router.include_router(refresh_router, prefix="/session/refresh", tags=["Auth"])
    router.include_router(logout_router, prefix="/session/logout", tags=["Auth"])

    # Entity CRUD endpoints
    router.include_router(create_crud_router(), prefix="/entities", tags=["CRUD"])
    router.include_router(application_router, prefix="/entities", tags=["CRUD"])
    router.include_router(application_files_public_router, prefix="/entities", tags=["CRUD"])
    router.include_router(application_files_private_router, prefix="/entities", tags=["CRUD"])
    router.include_router(validate_access_code_router, prefix="/entities", tags=["CRUD"])
    router.include_router(telegram_user_router, prefix="/entities", tags=["Telegram"])
    router.include_router(application_draft_router, prefix="/entities", tags=["Application"])
    router.include_router(team_lead_join_router, prefix="/entities", tags=["TeamLead"])

    # Dashboard endpoints
    router.include_router(admin_dashboard_router, prefix="/dashboard/admin", tags=["Admin"])
    router.include_router(worker_dashboard_router, prefix="/dashboard/worker", tags=["Worker"])
    router.include_router(broker_dashboard_router, prefix="/dashboard/broker", tags=["Broker"])
    router.include_router(team_lead_dashboard_router, prefix="/dashboard/team_lead", tags=["TeamLead"])
    router.include_router(credit_reminder_router, prefix="/dashboard", tags=["Credit"])

    #
    router.include_router(create_analyze_router(), prefix="/analyze", tags=["Analyze"])

    return router


__all__ = ["create_api_router"]
