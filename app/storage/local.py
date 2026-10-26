import os
import shutil
from typing import Optional
from fastapi import UploadFile
from app.storage.base import IStorageProvider

class LocalStorageProvider(IStorageProvider):

    def __init__(self, base_dir: str = "media", base_url: str = "http://localhost:8000/media"):
        self.base_dir = base_dir
        self.base_url = base_url
        os.makedirs(self.base_dir, exist_ok=True)

    async def upload(self, file: UploadFile, destination: str, folder: str ,filename: str) -> dict:
        identifier = os.path.join(folder, filename)
        file_path = os.path.join(self.base_dir, identifier)
        os.makedirs(
            os.path.dirname(file_path),
            exist_ok=True,
        )

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        url = f"{self.base_url}/{identifier.replace(os.sep, '/')}"

        return {
            "url": url,
            "identifier": identifier,
            "provider": "local",
        }
    
    async def upload(
            self,
            file: UploadFile,
            *,
            folder: str,
            filename: str,
        ) -> dict:

        identifier = os.path.join(folder, filename)
        file_path = os.path.join(self.base_dir, identifier)

        os.makedirs(
            os.path.dirname(file_path),
            exist_ok=True,
        )

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        url = f"{self.base_url}/{identifier.replace(os.sep, '/')}"

        return {
            "url": url,
            "identifier": identifier,
            "provider": "local",
        }

    async def delete(
        self,
        identifier: str,
    ) -> None:

        file_path = os.path.join(
            self.base_dir,
            identifier,
        )

        if os.path.exists(file_path):
            os.remove(file_path)

    async def update(
            self,
            file: UploadFile,
            *,
            folder: str,
            filename: str,
            old_file_key: Optional[str] = None,
        ) -> dict:

        if old_file_key:
            await self.delete(old_file_key)

        return await self.upload(
            file=file,
            folder=folder,
            filename=filename,
        )