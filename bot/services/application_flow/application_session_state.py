from __future__ import annotations

from core.logger import log
from config.master_steps import MASTER_STEPS
from helpers.ui_recovery import cleanup_stale_ui_from_context
from wizard.engine import WizardEngine

from repository.application_draft import ApplicationDraftRepository
from repository.telegram_storage import TelegramStorageRepository

from helpers.application_draft_state import (
    build_draft_payload_from_context,
    hydrate_context_from_draft,
)
from helpers.wizard_state import restore_engine_from_draft


class ApplicationSessionState:
    def __init__(self, *, base_steps=None, debug: bool = True):
        self.base_steps = base_steps or MASTER_STEPS
        self.debug = debug

        self.wizard: WizardEngine | None = None
        self.panel_mode: str | None = None
        self.lang: str | None = None
        self.country: str | None = None

        log.debug(
            "[APP_SESSION][INIT] ApplicationSessionState created "
            f"debug={self.debug} base_steps_count={len(self.base_steps) if self.base_steps else 0}"
        )

    async def start_new(self, update, context) -> WizardEngine:
        telegram_id = getattr(update.effective_user, "id", None)

        log.info(
            f"[APP_SESSION][START_NEW] Starting new session for telegram_id={telegram_id}"
        )
        log.debug(
            f"[APP_SESSION][START_NEW] user_data before resolve: "
            f"keys={list(context.user_data.keys())}"
        )

        await self._resolve_application_state_parameters(update, context)

        engine = WizardEngine(
            country=self.country or "US",
            lang=self.lang or "en",
            base_steps=self.base_steps,
            debug=self.debug,
        )

        context.user_data["wizard"] = engine
        context.user_data["panel_mode"] = "progress"
        context.user_data["lang"] = self.lang or "en"
        context.user_data["country"] = self.country or "US"

        self.wizard = engine
        self.panel_mode = "progress"

        log.info(
            f"[APP_SESSION][START_NEW] New engine created for telegram_id={telegram_id} "
            f"lang={self.lang or 'en'} country={self.country or 'US'} mode=progress"
        )
        log.debug(
            f"[APP_SESSION][START_NEW] engine_state: "
            f"current_index={getattr(engine.queue, 'index', None)} "
            f"current_step={getattr(engine.queue, 'current_step_key', None)}"
        )

        await self.persist(update, context)
        return engine

    async def restore_or_start(self, update, context) -> WizardEngine:
        telegram_id = getattr(update.effective_user, "id", None)

        log.info(
            f"[APP_SESSION][RESTORE_OR_START] Enter telegram_id={telegram_id}"
        )
        log.debug(
            f"[APP_SESSION][RESTORE_OR_START] context.user_data keys={list(context.user_data.keys())}"
        )

        engine = self.get_engine(context)
        if engine is not None:
            self.wizard = engine
            self.panel_mode = context.user_data.get("panel_mode")
            self.lang = context.user_data.get("lang")
            self.country = context.user_data.get("country")

            log.info(
                f"[APP_SESSION][RESTORE_OR_START] Reusing engine from context "
                f"telegram_id={telegram_id} mode={self.panel_mode} "
                f"lang={self.lang} country={self.country}"
            )
            log.debug(
                f"[APP_SESSION][RESTORE_OR_START] context engine state: "
                f"current_index={getattr(engine.queue, 'index', None)} "
                f"current_step={getattr(engine.queue, 'current_step_key', None)}"
            )
            return engine

        log.info(
            f"[APP_SESSION][RESTORE_OR_START] No engine in context, checking remote draft "
            f"telegram_id={telegram_id}"
        )

        draft_repo = ApplicationDraftRepository()
        try:
            draft = await draft_repo.get_application_draft(telegram_id)
        except Exception:
            log.exception(
                f"[APP_SESSION][RESTORE_OR_START] Failed reading draft for telegram_id={telegram_id}"
            )
            raise
        finally:
            await draft_repo.close()

        if draft:
            log.info(
                f"[APP_SESSION][RESTORE_OR_START] Draft found for telegram_id={telegram_id}"
            )
            log.debug(
                f"[APP_SESSION][RESTORE_OR_START] draft payload: "
                f"id={draft.get('id')} "
                f"step={draft.get('current_step')} "
                f"index={draft.get('current_index')} "
                f"mode={draft.get('panel_mode')} "
                f"lang={draft.get('lang')} "
                f"country={draft.get('country')}"
            )

            hydrate_context_from_draft(context, draft)

            log.debug(
                f"[APP_SESSION][RESTORE_OR_START] hydrated ui_state keys="
                f"{list(context.user_data.keys())}"
            )

            try:
                await cleanup_stale_ui_from_context(context, update.effective_chat)
                log.info(
                    f"[APP_SESSION][RESTORE_OR_START] Stale UI cleaned for telegram_id={telegram_id}"
                )
            except Exception:
                log.exception(
                    f"[APP_SESSION][RESTORE_OR_START] Failed cleaning stale UI "
                    f"for telegram_id={telegram_id}"
                )

            engine = restore_engine_from_draft(
                draft,
                base_steps=self.base_steps,
                debug=self.debug,
            )
            context.user_data["wizard"] = engine

            self.wizard = engine
            self.panel_mode = context.user_data.get("panel_mode")
            self.lang = context.user_data.get("lang")
            self.country = context.user_data.get("country")

            log.info(
                f"[APP_SESSION][RESTORE_OR_START] Restored draft for telegram_id={telegram_id} "
                f"step={draft.get('current_step')} index={draft.get('current_index')} "
                f"mode={self.panel_mode}"
            )
            log.debug(
                f"[APP_SESSION][RESTORE_OR_START] restored context: "
                f"lang={self.lang} country={self.country} "
                f"keys={list(context.user_data.keys())}"
            )
            return engine

        log.info(
            f"[APP_SESSION][RESTORE_OR_START] No draft found, starting new session "
            f"telegram_id={telegram_id}"
        )

        await self._resolve_application_state_parameters(update, context)
        return await self.start_new(update, context)

    async def persist(self, update, context) -> None:
        telegram_id = getattr(update.effective_user, "id", None)
        engine = self.get_engine(context)

        if engine is None:
            log.warning(
                f"[APP_SESSION][PERSIST] Skipped: wizard missing in context for telegram_id={telegram_id}"
            )
            log.debug(
                f"[APP_SESSION][PERSIST] user_data keys={list(context.user_data.keys())}"
            )
            return

        payload = build_draft_payload_from_context(context, telegram_id)

        log.debug(
            f"[APP_SESSION][PERSIST] Prepared payload for telegram_id={telegram_id}: "
            f"id={payload.get('id')} "
            f"step={payload.get('current_step')} "
            f"index={payload.get('current_index')} "
            f"mode={payload.get('panel_mode')} "
            f"lang={payload.get('lang')} "
            f"panel_ids={payload.get('panel_ids')} "
            f"promopt_ids={payload.get('prompt_ids')}"
        )

        draft_repo = ApplicationDraftRepository()
        try:
            await draft_repo.upsert_application_draft(**payload)
        except Exception:
            log.exception(
                f"[APP_SESSION][PERSIST] Failed to persist draft for telegram_id={telegram_id}"
            )
            raise
        finally:
            await draft_repo.close()

        self.wizard = engine
        self.panel_mode = payload.get("panel_mode")
        self.lang = payload.get("lang")
        self.country = payload.get("country")

        log.info(
            f"[APP_SESSION][PERSIST] Draft persisted for telegram_id={telegram_id} "
            f"step={payload.get('current_step')} index={payload.get('current_index')} "
            f"mode={payload.get('panel_mode')}"
        )

    async def set_panel_mode(self, update, context, panel_mode: str) -> None:
        telegram_id = getattr(update.effective_user, "id", None)
        previous_mode = context.user_data.get("panel_mode")

        log.info(
            f"[APP_SESSION][SET_PANEL_MODE] telegram_id={telegram_id} "
            f"{previous_mode} -> {panel_mode}"
        )

        context.user_data["panel_mode"] = panel_mode
        self.panel_mode = panel_mode

        await self.persist(update, context)

    async def clear(self, update, context, delete_remote: bool = True) -> None:
        telegram_id = getattr(update.effective_user, "id", None)

        log.info(
            f"[APP_SESSION][CLEAR] Clearing session for telegram_id={telegram_id} "
            f"delete_remote={delete_remote}"
        )
        log.debug(
            f"[APP_SESSION][CLEAR] user_data before clear keys={list(context.user_data.keys())}"
        )

        context.user_data.pop("wizard", None)
        context.user_data.pop("panel_mode", None)

        self.wizard = None
        self.panel_mode = None

        if delete_remote:
            draft_repo = ApplicationDraftRepository()
            try:
                await draft_repo.delete_application_draft(telegram_id)
                log.info(
                    f"[APP_SESSION][CLEAR] Remote draft deleted for telegram_id={telegram_id}"
                )
            except Exception:
                log.exception(
                    f"[APP_SESSION][CLEAR] Failed deleting remote draft for telegram_id={telegram_id}"
                )
                raise
            finally:
                await draft_repo.close()

        log.debug(
            f"[APP_SESSION][CLEAR] user_data after clear keys={list(context.user_data.keys())}"
        )

    def get_engine(self, context) -> WizardEngine | None:
        engine = context.user_data.get("wizard")
        is_valid = isinstance(engine, WizardEngine)

        log.debug(
            f"[APP_SESSION][GET_ENGINE] wizard_exists={engine is not None} valid={is_valid}"
        )

        return engine if is_valid else None

    def require_engine(self, context) -> WizardEngine:
        engine = self.get_engine(context)
        if engine is None:
            log.error("[APP_SESSION][REQUIRE_ENGINE] WizardEngine missing in context.user_data")
            raise RuntimeError("WizardEngine is missing in context.user_data")

        log.debug("[APP_SESSION][REQUIRE_ENGINE] WizardEngine resolved successfully")
        return engine

    async def _resolve_application_state_parameters(self, update, context) -> None:
        telegram_id = getattr(update.effective_user, "id", None)

        lang = context.user_data.get("lang")
        country = context.user_data.get("country")
        panel_mode = context.user_data.get("panel_mode") or "progress"

        log.debug(
            f"[APP_SESSION][RESOLVE_PARAMS] Start telegram_id={telegram_id} "
            f"lang={lang} country={country} panel_mode={panel_mode}"
        )

        if not lang or not country:
            log.info(
                f"[APP_SESSION][RESOLVE_PARAMS] Missing lang/country in context, "
                f"loading from telegram storage telegram_id={telegram_id}"
            )

            tg_repo = TelegramStorageRepository()
            try:
                lang, country = await tg_repo.resolve_locale_with_fallback(update, context)
            except Exception:
                log.exception(
                    f"[APP_SESSION][RESOLVE_PARAMS] Failed resolving locale for telegram_id={telegram_id}"
                )
                raise
            finally:
                await tg_repo.close()

            log.debug(
                f"[APP_SESSION][RESOLVE_PARAMS] Repo resolved locale: "
                f"lang={lang} country={country}"
            )

        if not lang:
            lang = "en"
            log.warning(
                f"[APP_SESSION][RESOLVE_PARAMS] lang missing after resolve, fallback='en' "
                f"telegram_id={telegram_id}"
            )

        if not country:
            country = "US"
            log.warning(
                f"[APP_SESSION][RESOLVE_PARAMS] country missing after resolve, fallback='US' "
                f"telegram_id={telegram_id}"
            )

        context.user_data["lang"] = lang
        context.user_data["country"] = country
        context.user_data["panel_mode"] = panel_mode

        self.lang = lang
        self.country = country
        self.panel_mode = panel_mode
        self.wizard = self.get_engine(context)

        log.info(
            f"[APP_SESSION][RESOLVE_PARAMS] Final telegram_id={telegram_id} "
            f"lang={lang} country={country} panel_mode={panel_mode} "
            f"has_engine={self.wizard is not None}"
        )