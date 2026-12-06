from .admin_dashboard_router import router as admin_dashboard_router
from .worker_dashboard_router import router as worker_dashboard_router
from .broker_dashboard_router import router as broker_dashboard_router
from .team_lead_dashboard import router as team_lead_dashboard_router
from .credit_reminder import router as credit_reminder_router

__all__ = [
    "admin_dashboard_router",
    "worker_dashboard_router",
    "broker_dashboard_router",
    "team_lead_dashboard_router",
    "credit_reminder_router"
]