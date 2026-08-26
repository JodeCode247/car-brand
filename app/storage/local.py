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

    async def upload(self, file: UploadFile, destination: str, folder: str = None) -> str:
        file_path = os.path.join(self.base_dir, destination)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # Write file stream to local disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        return f"{self.base_url}/{destination}"

    async def delete(self, file_path_or_key: str) -> bool:
        file_path = os.path.join(self.base_dir, file_path_or_key)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    
    async def update(
        self, 
        file: UploadFile, 
        destination: str, 
        old_file_key: Optional[str] = None
    ) -> str:
        if old_file_key:
            await self.delete(old_file_key)

        return await self.upload(file, destination)