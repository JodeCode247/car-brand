from abc import ABC, abstractmethod
from fastapi import UploadFile
from typing import Optional

class IStorageProvider(ABC):

    @abstractmethod
    async def upload(
        self,
        file: UploadFile,
        *,
        folder: str,
        filename: str,
    ) -> dict:
        raise NotImplementedError
    
    @abstractmethod
    async def delete(
        self,
        identifier: str,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def update(self, file: UploadFile, destination: str, old_file_key: Optional[str] = None) -> str:
        """
        Updates a file in the storage provider.
        If old_file_key is provided, it deletes the old file before uploading the new one.
        Returns the public URL or relative file path of the updated file.
        """
        pass