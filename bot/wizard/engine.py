from __future__ import annotations
from typing import Optional, Any, Tuple

from wizard.queue import (
    SmartQueue,
    QueueError,
    InvalidNavigationError,
    BranchConfigError,
)
from wizard.step import Step
from locales import translate as t, L10N
from core.logger import log


class WizardEngine:
    """High-level dialog controller."""

    def __init__(
        self,
        *,
        country: str,
        lang: str,
        base_steps: list[Step],
        debug: bool = False
    ):
        self.country = country
        self.lang = lang
        self.debug = debug
        self.base_steps = base_steps

        try:
            self.queue = SmartQueue(base_steps, country=country)
        except Exception as e:
            log.error(f"[Wizard] Fatal init error: {e}", exc_info=True)
            raise

        log.info(f"[Wizard] Initialized (country={country}, lang={lang})")
        log.debug(f"[Wizard] Steps initialized: {[s.key for s in self.queue.steps]}")

    # -------------------------------------------------------------
    # SERIALIZE / RESTORE
    # -------------------------------------------------------------
    def serialize(self) -> dict[str, Any]:
        queue_snapshot = self.queue.snapshot()
        return {
            "lang": self.lang,
            "country": self.country,
            "current_step": queue_snapshot.get("current"),
            "current_index": queue_snapshot.get("index", 0),
            "data": queue_snapshot.get("answers", {}),
            "queue_state": {
                "inserted_by_parent": queue_snapshot.get("inserted_by_parent", {}),
                "steps": queue_snapshot.get("steps", []),
            },
        }

    @classmethod
    def from_snapshot(
        cls,
        *,
        snapshot: dict[str, Any],
        base_steps: list[Step],
        debug: bool = False,
    ) -> "WizardEngine":
        lang = snapshot.get("lang") or "en"
        country = snapshot.get("country") or "US"
        data = snapshot.get("data") or {}
        current_index = snapshot.get("current_index", 0)

        engine = cls(
            country=country,
            lang=lang,
            base_steps=base_steps,
            debug=debug,
        )

        try:
            queue_state = snapshot.get("queue_state") or {}
            saved_step_keys = queue_state.get("steps") or []
            saved_inserted = queue_state.get("inserted_by_parent") or {}

            if saved_step_keys:
                base_by_key = {s.key: s for s in engine.base_steps}
                restored_steps = []

                for key in saved_step_keys:
                    original = base_by_key.get(key)
                    if original is not None:
                        restored_steps.append(original)
                    else:
                        restored_steps.append(Step(key=key))

                engine.queue.steps = restored_steps

            engine.queue._inserted_by_parent = dict(saved_inserted)
            engine.queue.answers = dict(data or {})
            engine._restore_index(current_index)
        except Exception as e:
            log.error(f"[Wizard] Restore from snapshot failed: {e}", exc_info=True)
            raise

        return engine

    def _restore_answers(self, data: dict[str, Any]) -> None:
        """
        Replays saved answers in insertion order to rebuild dynamic branches.
        """
        if not data:
            return

        for key, value in data.items():
            if not isinstance(value, dict):
                log.warning(f"[Wizard] Skip malformed answer for key={key}: not a dict")
                continue

            canonical = value.get("canonical")
            display = value.get("display")

            try:
                self.queue.set_answer(key, canonical, display)
            except Exception as e:
                log.error(f"[Wizard] Failed to restore answer key={key}: {e}", exc_info=True)
                raise

    def _restore_index(self, current_index: int) -> None:
        try:
            if not self.queue.steps:
                self.queue.index = 0
                return

            if current_index < 0:
                current_index = 0

            if current_index >= len(self.queue.steps):
                current_index = max(0, len(self.queue.steps) - 1)

            self.queue.index = current_index
            log.info(f"[Wizard] Restored queue index={self.queue.index}")

        except Exception as e:
            log.error(f"[Wizard] Failed to restore queue index: {e}", exc_info=True)
            raise

    # -------------------------------------------------------------
    # CURRENT STEP
    # -------------------------------------------------------------
    def current_step(self) -> Optional[Step]:
        try:
            step = self.queue.current()
            log.debug(f"[Wizard] current_step → {step.key if step else None}")
            return step
        except QueueError as e:
            log.error(f"[Wizard] current_step ERROR: {e}")
            return None

    # -------------------------------------------------------------
    # NEXT STEP
    # -------------------------------------------------------------
    def next_step(self) -> Tuple[bool, Optional[Step], str]:
        try:
            step = self.queue.next()
            log.debug(f"[Wizard] next_step → {step.key if step else None}")
            return True, step, "ok"

        except InvalidNavigationError as e:
            log.warning(f"[Wizard] Invalid next navigation: {e}")
            return False, None, "navigation_error"

        except QueueError as e:
            log.error(f"[Wizard] next_step queue error: {e}")
            return False, None, "queue_error"

        except Exception as e:
            log.error(f"[Wizard] next_step fatal error: {e}", exc_info=True)
            return False, None, "fatal_error"

    # -------------------------------------------------------------
    # PREVIOUS STEP
    # -------------------------------------------------------------
    def prev_step(self) -> Tuple[bool, Optional[Step], str]:
        try:
            step = self.queue.previous()
            log.debug(f"[Wizard] prev_step → {step.key if step else None}")
            return True, step, "ok"

        except InvalidNavigationError as e:
            log.warning(f"[Wizard] Invalid previous navigation: {e}")
            return False, None, "navigation_error"

        except QueueError as e:
            log.error(f"[Wizard] prev_step queue error: {e}")
            return False, None, "queue_error"

        except Exception as e:
            log.error(f"[Wizard] prev_step fatal error: {e}", exc_info=True)
            return False, None, "fatal_error"

    # -------------------------------------------------------------
    # PROCESS ANSWER
    # -------------------------------------------------------------
    def process_answer(self, key: str, raw_value, display_value: str) -> Tuple[bool, str]:
        try:
            log.debug(f"[Wizard] process_answer key={key} raw={raw_value}")

            if isinstance(raw_value, (dict, list)):
                normalized = raw_value
            else:
                normalized = self._normalize_answer(raw_value)

            self.queue.set_answer(key, normalized, display_value)
            return True, "ok"

        except BranchConfigError as e:
            log.error(f"[Wizard] Branch error for key={key}: {e}")
            return False, "branch_error"

        except QueueError as e:
            log.error(f"[Wizard] QueueError for key={key}: {e}")
            return False, "queue_error"

        except Exception as e:
            log.error(f"[Wizard] Fatal process_answer error: {e}", exc_info=True)
            return False, "fatal_error"

    # -------------------------------------------------------------
    # VALIDATE INPUT
    # -------------------------------------------------------------
    async def validate_input(self, step_key: str, raw_value):
        log.debug(f"[Wizard] validate_input step={step_key} type={type(raw_value)}")

        locale = L10N.get(self.lang, {})
        steps = locale.get("steps", {})
        by_country = locale.get("steps_by_country", {}).get(self.country, {})
        cfg = by_country.get(step_key, {}) or steps.get(step_key, {})

        validator_key = cfg.get("validator")

        ok_type, type_error = self._check_expected_type(cfg, raw_value)
        if not ok_type:
            return False, "", type_error

        if isinstance(raw_value, (dict, list)):
            from services.validators import VALIDATOR_REGISTRY
            validator = VALIDATOR_REGISTRY.get(validator_key)

            if not validator:
                return True, raw_value, "Document"

            try:
                ok, result = await validator(raw_value)
            except Exception as e:
                log.error(f"[Wizard] File validator error: {e}", exc_info=True)
                return False, "", "File error"

            if not ok:
                return False, "", cfg.get("validator_error") or result

            canonical = raw_value
            display = "Document" if isinstance(raw_value, dict) else f"{len(raw_value)} files"
            return True, canonical, display

        raw_norm = self._normalize_answer(raw_value)

        quick = cfg.get("quick") or []
        raw_norm = self._resolve_button_key(raw_norm, quick)

        if not validator_key:
            return True, raw_norm, raw_norm

        from services.validators import VALIDATOR_REGISTRY
        validator = VALIDATOR_REGISTRY.get(validator_key)

        if not validator:
            return False, "", f"Missing validator '{validator_key}'"

        if validator_key == "enum":
            allowed = [btn.get("key") for btn in quick]

            try:
                ok, result = await validator(raw_norm, allowed)
            except Exception as e:
                log.error(f"[Wizard] Enum validator error: {e}", exc_info=True)
                return False, "", "Validation error"
        else:
            try:
                ok, result = await validator(raw_norm)
            except Exception as e:
                log.error(f"[Wizard] Validator error: {e}", exc_info=True)
                return False, "", "Validation error"

        if not ok:
            return False, "", cfg.get("validator_error") or result

        canonical = result
        display = canonical

        for btn in quick:
            if btn.get("key") == canonical:
                display = btn.get("text", canonical)
                break

        return True, canonical, display

    # -------------------------------------------------------------
    # UNIFIED STEP CONFIG RESOLVER
    # -------------------------------------------------------------
    def get_step_cfg(self, step_key: str) -> dict:
        locale = L10N.get(self.lang, {})
        steps = locale.get("steps", {})
        by_country = locale.get("steps_by_country", {}).get(self.country, {})
        cfg = by_country.get(step_key, {}) or steps.get(step_key, {}) or {}

        if not isinstance(cfg, dict):
            return {}

        return cfg

    # -------------------------------------------------------------
    # TYPE CHECK
    # -------------------------------------------------------------
    @staticmethod
    def _check_expected_type(step_cfg: dict, raw_value: Any) -> Tuple[bool, str]:
        expected = step_cfg.get("expected_type", "text")

        if expected == "any":
            return True, ""

        if expected == "file":
            if isinstance(raw_value, dict):
                return True, ""
            if isinstance(raw_value, list) and all(isinstance(x, dict) for x in raw_value):
                return True, ""
            return False, step_cfg.get("validator_error", "Attach a document.")

        if expected == "text":
            if raw_value is None:
                return True, ""
            return isinstance(raw_value, str), step_cfg.get("validator_error", "Enter text.")

        return True, ""

    # -------------------------------------------------------------
    # NORMALIZER — FILE SAFE
    # -------------------------------------------------------------
    def _normalize_answer(self, answer: str) -> Any:
        try:
            if not isinstance(answer, str):
                return answer

            local_yes = t(self.lang, "common.yes").lower()
            local_no = t(self.lang, "common.no").lower()

            a = answer.lower().strip()

            if a == local_yes:
                return "Yes"
            if a == local_no:
                return "No"

            return answer

        except Exception as e:
            log.error(f"[Wizard] normalize_answer error: {e}", exc_info=False)
            return answer

    @staticmethod
    def _resolve_button_key(raw: str, quick: list[dict]) -> str:
        if not quick:
            return raw
        for btn in quick:
            if raw == btn.get("text"):
                return btn.get("key")
        return raw

    # -------------------------------------------------------------
    # FINISHED?
    # -------------------------------------------------------------
    def is_finished(self) -> bool:
        return self.queue.is_finished()