import uuid
import asyncio
from typing import List
from urllib.parse import urlparse
from typing import Optional
from fastapi import UploadFile, HTTPException, status
from app.storage.base import IStorageProvider
import logging

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

class ImageService:
    def __init__(self, storage_provider: IStorageProvider):
        self.storage = storage_provider

    def _validate_file(self, file: UploadFile) -> None:
        if file.content_type not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type"
            )
        
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds the 5MB limit."
            )
        # try:
        #     image = Image.open(file.file)
        #     image.verify()
        # except (UnidentifiedImageError, OSError):
        #     raise HTTPException(
        #         status_code=400,
        #         detail="Invalid image file.",
        #     )
        # finally:
        #     file.file.seek(0)

    async def upload_images(self, files: List[UploadFile], folder: str = "uploads") -> List[dict]:
        """Validates and uploads multiple files concurrently."""
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No files provided for upload."
            )
         # Validate all files before starting any uploads
        for file in files:
            self._validate_file(file)

        # Generate unique filename to avoid collisions
        async def upload_single(file:UploadFile) -> str:
            extension = (
                file.filename.rsplit(".", 1)[-1].lower()
                if file.filename and "." in file.filename
                else "jpg"
            )

            filename = (
                f"{uuid.uuid4().hex}.{extension}"
            )

            return await self.storage.upload(file, filename=filename, folder=folder)

        image_results_list = await asyncio.gather(*(upload_single(f) for f in files),return_exceptions=True)
        return image_results_list
    
    async def update_image(
        self, 
        file: UploadFile, 
        old_identifier: Optional[str] = None, 
        folder: str = "uploads"
    ) -> dict:
        self._validate_file(file)

        extension = (
        file.filename.rsplit(".", 1)[-1].lower()
        if file.filename and "." in file.filename
        else "jpg"
    )

        filename = f"{uuid.uuid4().hex}.{extension}"

        result = await self.storage.upload(
            file,
            folder=folder,
            filename=filename,
        )

        if old_identifier:
            try:
                await self.storage.delete(
                    old_identifier
                )
            except Exception:
                logger.warning(
                    "Image upload failed due to network or something went wrong", exc_info=True
                )

        return result
    
    async def delete_images(self,uploaded: List[dict]) -> None:
        for img in uploaded:
            try:
                await self.storage.delete(img.get("identifier"))
            except Exception:
                logger.warning(
                    "Could not delete orphaned image %s", img.get("identifier"), exc_info=True
                )
                
    