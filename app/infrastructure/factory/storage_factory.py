import os
from fastapi import Depends
from app.storage.base import IStorageProvider
from app.storage.s3 import S3StorageProvider
from app.storage.cloudinary import CloudinaryStorage
from app.storage.local import LocalStorageProvider
from app.domain.services.image_service import ImageService
from app.core.config import Settings
from dotenv import load_dotenv


load_dotenv()

def get_storage_config() -> str:
    # Defaults to local if STORAGE_TYPE environment variable is not explicitly set
    settings = Settings()
    return settings.STORAGE_TYPE

#Storage Factory / Dependency Provider
def get_storage_provider(config:str = Depends(get_storage_config)) -> IStorageProvider:
    if config == "s3":
        return S3StorageProvider(
            bucket_name=os.getenv("AWS_BUCKET_NAME"),
            region=os.getenv("AWS_REGION"),
            aws_access_key=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )
    if config == "cloudinary":
        return CloudinaryStorage(
            cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
            api_key=os.getenv("CLOUDINARY_API_KEY"),
            api_secret=os.getenv("CLOUDINARY_API_SECRET")
        )
    
    # Defaults to local disk storage for dev/testing
    if config == "local" or config == "testing":
        return LocalStorageProvider()


def get_image_service(
    storage: IStorageProvider = Depends(get_storage_provider)
) -> ImageService:
    return ImageService(storage_provider=storage)
