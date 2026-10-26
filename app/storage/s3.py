import asyncio
import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile

from app.core.exceptions.exception import AppException
from app.storage.base import IStorageProvider


class S3StorageProvider(IStorageProvider):

    def __init__(
        self,
        bucket_name: str,
        region: str,
        aws_access_key: str,
        aws_secret_key: str,
    ):
        self.bucket_name = bucket_name
        self.region = region

        self.s3_client = boto3.client(
            "s3",
            region_name=region,
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
        )

    async def upload(
        self,
        file: UploadFile,
        *,
        folder: str,
        filename: str,
    ) -> dict:

        key = f"{folder.rstrip('/')}/{filename}"

        try:
            await asyncio.to_thread(
                self.s3_client.upload_fileobj,
                file.file,
                self.bucket_name,
                key,
                ExtraArgs={
                    "ContentType": file.content_type or "application/octet-stream"
                },
            )

        except ClientError as exc:
            raise AppException(
                status_code=500,
                error_code="STORAGE_UPLOAD_FAILED",
                message="Failed to upload image to S3",
            ) from exc

        url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{key}"

        return {
            "url": url,
            "identifier": key,
            "provider": "s3",
        }

    async def delete(
        self,
        identifier: str,
    ) -> None:

        try:
            await asyncio.to_thread(
                self.s3_client.delete_object,
                Bucket=self.bucket_name,
                Key=identifier,
            )

        except ClientError as exc:
            raise AppException(
                status_code=500,
                error_code="STORAGE_DELETE_FAILED",
                message="Failed to delete image from S3",
            ) from exc
        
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
