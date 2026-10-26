import asyncio
import cloudinary
import cloudinary.uploader

from fastapi import UploadFile
from app.storage.base import IStorageProvider


class CloudinaryStorage(IStorageProvider):

    def __init__(
        self,
        cloud_name: str,
        api_key: str,
        api_secret: str,
    ):
        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )

    async def upload(
        self,
        file: UploadFile,
        *,
        folder: str,
        filename: str,
    ) -> dict:

        result = await asyncio.to_thread(
            cloudinary.uploader.upload,
            file.file,
            folder=folder,
            public_id=filename.rsplit(".", 1)[0],
            resource_type="image",
        )

        return {
            "url": result.get("secure_url"),
            "identifier": result.get("public_id"),
            "provider": "cloudinary",
        }

    async def delete(
        self,
        identifier: str,
    ) -> None:

        await asyncio.to_thread(
            cloudinary.uploader.destroy,
            identifier,
            resource_type="image",
        )

    async def update(
        self,
        file: UploadFile,
        *,
        folder: str,
        filename: str,
        old_file_key: str | None = None,
    ) -> dict:

        if old_file_key:
            await self.delete(old_file_key)

        return await self.upload(
            file=file,
            folder=folder,
            filename=filename,
        )