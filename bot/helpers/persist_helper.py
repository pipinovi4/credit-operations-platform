# services/application_flow/persist_helpers.py
from services.application_flow.application_session_state import ApplicationSessionState

async def persist_session(update, context) -> None:
    session = ApplicationSessionState()
    await session.persist(update, context)