from .base import BaseAPI

class ValidationRepository(BaseAPI):
    async def validate_access_code(self, code: str):
        return await self.request("GET", f"api/entities/application/validate-access-code/{code}")
