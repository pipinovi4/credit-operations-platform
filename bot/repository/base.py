import logging
import os

import httpx

logger = logging.getLogger(__name__)


class BaseAPI:
    def __init__(self):
        self.base_url = os.getenv("BACKEND_URL", "http://backend:8000").rstrip("/")

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=15.0,
        )

    async def request(self, method: str, path: str, **kwargs):
        """
        path example: /api/auth/register/invite/meta/<token>
        """

        if not path.startswith("/"):
            path = "/" + path

        response = await self.client.request(method, path, **kwargs)

        logger.debug("%s %s -> %s", method, path, response.status_code)

        response.raise_for_status()

        if "application/json" in response.headers.get("content-type", ""):
            return response.json()

        return response.text

    async def close(self):
        await self.client.aclose()
