# app/services/email_mailgun_service.py

import httpx
import asyncio
import json
import os
import re
from typing import Optional, Dict

from app.core.settings import settings

import logging

logger = logging.getLogger(__name__)


class EmailMailgunService:
    def __init__(self):
        self.api_key = settings.MAILGUN_API_KEY
        self.domain = settings.MAILGUN_DOMAIN
        self.base_url = settings.MAILGUN_BASE_URL
        # EMAIL_BACKEND=console writes emails to the log instead of sending them
        # (used by the local demo, where no Mailgun account is configured).
        self.console = os.getenv("EMAIL_BACKEND", "mailgun").lower() == "console"

    @staticmethod
    def _log_email(data: dict) -> None:
        body = data.get("text") or re.sub(r"<[^>]+>", " ", data.get("html", ""))
        body = re.sub(r"\s+", " ", body).strip()
        variables = data.get("h:X-Mailgun-Variables")
        logger.warning(
            "[console email] to=%s subject=%r%s body=%s",
            ", ".join(data.get("to", [])),
            data.get("subject"),
            f" template={data['template']} variables={variables}" if "template" in data else "",
            body[:2000],
        )

    async def _send(self, data: dict):
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{self.base_url}/v3/{self.domain}/messages",
                auth=("api", self.api_key),
                data=data,
            )

            logger.info("Mailgun responded with status %s", response.status_code)

            if response.status_code >= 400:
                raise Exception(f"Mailgun error: {response.text}")

            return response

    async def _send_with_retry(self, data: dict, retries: int = 3):
        if self.console:
            self._log_email(data)
            return None
        for attempt in range(retries):
            try:
                return await self._send(data)
            except Exception:
                if attempt == retries - 1:
                    raise
                await asyncio.sleep(1)

    async def send_email(
            self,
            *,
            to: str,
            subject: str,
            text: Optional[str] = None,
            html: Optional[str] = None,
            tag: Optional[str] = None,
    ):
        data = {
            "from": settings.MAILGUN_FROM,
            "to": [to],
            "subject": subject,
        }

        if text:
            data["text"] = text

        if html:
            data["html"] = html

        if tag:
            data["o:tag"] = tag

        return await self._send_with_retry(data)

    async def send_template(
            self,
            *,
            to: str,
            template: str,
            subject: str,
            variables: Dict,
            tag: Optional[str] = None,
    ):
        data = {
            "from": settings.MAILGUN_FROM,
            "to": [to],
            "subject": subject,
            "template": template,
            "h:X-Mailgun-Variables": json.dumps(variables),  # 🔥 FIX
        }

        if tag:
            data["o:tag"] = tag

        return await self._send_with_retry(data)
