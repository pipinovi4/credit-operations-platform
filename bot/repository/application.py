from .base import BaseAPI
from typing import List, Dict, Any

class ApplicationRepository(BaseAPI):

    async def create(self, telegram_id: int, data: dict, access_code: str | None):
        payload = {
            "telegram_id": telegram_id,
            "data": data,
            "access_code": access_code
        }
        return await self.request("POST", "api/entities/application/", json=payload)

    async def patch(self, application_id, data: dict):
        payload = {
            "application_id": application_id,
            "data": data
        }
        return await self.request("PATCH", f"api/entities/application/{application_id}", json=payload)


    async def get(self, app_id: str):
        return await self.request("GET", f"api/entities/application/{app_id}")


    async def fetch_my_applications(
        self,
        telegram_id: int,
        include_deleted: bool = False
    ) -> List[Dict[str, Any]]:

        return await self.request(
            "GET",
            f"api/entities/application/bot/{telegram_id}",
            params={
                "include_deleted": str(include_deleted).lower()
            }
        )

