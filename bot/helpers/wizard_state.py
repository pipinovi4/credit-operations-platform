from __future__ import annotations

from typing import Any

from wizard.engine import WizardEngine
from wizard.step import Step


def serialize_engine(engine: WizardEngine) -> dict[str, Any]:
    return engine.serialize()


def restore_engine_from_draft(
    draft: dict[str, Any],
    *,
    base_steps: list[Step],
    debug: bool = False,
) -> WizardEngine:
    return WizardEngine.from_snapshot(
        snapshot={
            "lang": draft.get("lang"),
            "country": draft.get("country"),
            "current_step": draft.get("current_step"),
            "current_index": draft.get("current_index", 0),
            "data": draft.get("data") or {},
            "queue_state": draft.get("queue_state") or {},
        },
        base_steps=base_steps,
        debug=debug,
    )