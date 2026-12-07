"""AWS S3 image storage utilities with explicit local disk fallback for dev."""

from __future__ import annotations

import uuid
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.utils.image_utils import validate_image_upload


class StorageService:
    """Handles secure upload, signed URL generation, byte retrieval, and deletion."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._s3_client = None

    @property
    def s3_client(self):
        if self._s3_client is None:
            self._s3_client = boto3.client(
                "s3",
                region_name=self.settings.AWS_REGION,
                aws_access_key_id=self.settings.AWS_ACCESS_KEY_ID or None,
                aws_secret_access_key=self.settings.AWS_SECRET_ACCESS_KEY or None,
            )
        return self._s3_client

    def upload_bytes(self, content: bytes, folder: str, content_type: str = "image/jpeg") -> tuple[str, str]:
        ext = validate_image_upload(content, content_type)
        key = f"{folder.strip('/')}/{uuid.uuid4().hex}{ext}"

        if self.settings.STORAGE_BACKEND.lower() == "local":
            base_dir = Path(self.settings.LOCAL_STORAGE_DIR)
            target = base_dir / key
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            url = f"{self.settings.PUBLIC_BASE_URL.rstrip('/')}/media/{key}"
            return key, url

        if not self.settings.S3_BUCKET_NAME:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="S3_BUCKET_NAME is not configured.",
            )

        try:
            self.s3_client.put_object(
                Bucket=self.settings.S3_BUCKET_NAME,
                Key=key,
                Body=content,
                ContentType=content_type,
                ServerSideEncryption="AES256",
            )
        except (BotoCoreError, ClientError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to upload image to AWS S3: {exc}",
            ) from exc

        return key, self.get_access_url(key)

    def get_access_url(self, key: str, expires_in: int = 3600) -> str:
        if self.settings.STORAGE_BACKEND.lower() == "local":
            return f"{self.settings.PUBLIC_BASE_URL.rstrip('/')}/media/{key}"
        try:
            return self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.settings.S3_BUCKET_NAME, "Key": key},
                ExpiresIn=expires_in,
            )
        except (BotoCoreError, ClientError):
            return f"https://{self.settings.S3_BUCKET_NAME}.s3.{self.settings.AWS_REGION}.amazonaws.com/{key}"

    def read_bytes(self, key: str) -> bytes:
        if self.settings.STORAGE_BACKEND.lower() == "local":
            target = Path(self.settings.LOCAL_STORAGE_DIR) / key
            if not target.exists():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Stored image file was not found.",
                )
            return target.read_bytes()
        try:
            response = self.s3_client.get_object(Bucket=self.settings.S3_BUCKET_NAME, Key=key)
            return response["Body"].read()
        except (BotoCoreError, ClientError) as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Failed to retrieve image from AWS S3: {exc}",
            ) from exc

    def delete_object(self, key: str) -> None:
        if not key:
            return
        if self.settings.STORAGE_BACKEND.lower() == "local":
            target = Path(self.settings.LOCAL_STORAGE_DIR) / key
            if target.exists():
                target.unlink()
            return
        try:
            self.s3_client.delete_object(Bucket=self.settings.S3_BUCKET_NAME, Key=key)
        except (BotoCoreError, ClientError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to delete image from AWS S3: {exc}",
            ) from exc


storage_service = StorageService()
