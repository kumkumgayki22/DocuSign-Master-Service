import io
from typing import Optional
from minio import Minio
from minio.error import S3Error

from app.core.config import settings
from app.core.logging import logger


class MinIOStorageService:
    """Wrapper service for managing document storage using MinIO Object Storage."""

    def __init__(self) -> None:
        self._client: Optional[Minio] = None

    def _get_client(self) -> Minio:
        """Lazy initialization of MinIO client."""
        if self._client is None:
            endpoint = settings.MINIO_ENDPOINT.replace("http://", "").replace("https://", "")
            self._client = Minio(
                endpoint=endpoint,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE,
            )
        return self._client

    def ensure_bucket_exists(self, bucket_name: Optional[str] = None) -> bool:
        """Ensures specified bucket exists in MinIO, creating it if necessary."""
        target_bucket = bucket_name or settings.MINIO_BUCKET_NAME
        client = self._get_client()
        try:
            if not client.bucket_exists(target_bucket):
                client.make_bucket(target_bucket)
                logger.info(f"Created MinIO bucket '{target_bucket}'.")
            return True
        except Exception as exc:
            logger.error(f"Failed to verify or create MinIO bucket '{target_bucket}': {exc}")
            return False

    def upload_document(
        self,
        object_name: str,
        content: bytes,
        content_type: str = "application/pdf",
        bucket_name: Optional[str] = None
    ) -> Optional[str]:
        """Uploads document bytes to MinIO object storage."""
        target_bucket = bucket_name or settings.MINIO_BUCKET_NAME
        client = self._get_client()

        try:
            self.ensure_bucket_exists(target_bucket)
            data_stream = io.BytesIO(content)
            client.put_object(
                bucket_name=target_bucket,
                object_name=object_name,
                data=data_stream,
                length=len(content),
                content_type=content_type
            )
            logger.info(f"Successfully stored object '{object_name}' in bucket '{target_bucket}'.")
            return f"{target_bucket}/{object_name}"
        except Exception as exc:
            logger.error(f"Failed to upload object '{object_name}' to MinIO: {exc}")
            return None


# Global singleton instance
minio_storage_service = MinIOStorageService()
