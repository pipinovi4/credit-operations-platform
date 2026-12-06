from .base import BaseAPI
from typing import List, Tuple

UploadTuple = Tuple[str, bytes, str]


class FileRepository(BaseAPI):

    async def upload(
        self,
        application_id: str,
        field_name: str,
        files: List[UploadTuple],
    ):
        form = {
            "application_id": application_id,
            "field_name": field_name
        }

        multipart = [
            ("files", (filename, content, content_type))
            for filename, content, content_type in files
        ]

        return await self.request(
            "POST",
            "api/entities/files/upload",
            files=multipart,
            data=form
        )

    # async def delete(self, urls: list[str]):
    #     return await self.request("DELETE", "api/files/delete", json={"urls": urls})
