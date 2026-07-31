from typing import Optional
import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application Settings managed via Pydantic Settings."""

    # General App Config
    APP_NAME: str = "DocuSign Master Service"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # PostgreSQL Database Config
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres_password"
    POSTGRES_DB: str = "docusign_db"

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # MinIO Storage Config
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "docusign-documents"
    MINIO_SECURE: bool = False

    # DocuSign API & Authentication Config
    DOCUSIGN_BASE_PATH: str = "https://demo.docusign.net/restapi"
    DOCUSIGN_OAUTH_HOST: str = "account-d.docusign.com"
    DOCUSIGN_ACCOUNT_ID: Optional[str] = None
    DOCUSIGN_CLIENT_ID: Optional[str] = None
    DOCUSIGN_IMPERSONATED_USER_ID: Optional[str] = None
    DOCUSIGN_PRIVATE_KEY_PATH: Optional[str] = "./config/docusign_private.key"
    DOCUSIGN_PRIVATE_KEY: Optional[str] = None
    DOCUSIGN_CONNECT_HMAC_SECRET: Optional[str] = None

    # Client API Authorization Key
    API_SERVICE_KEY: Optional[str] = "dev-secret-api-key-12345"

    def get_docusign_private_key(self) -> Optional[str]:
        """Returns the raw RSA private key string from env variable or file path."""
        if self.DOCUSIGN_PRIVATE_KEY and self.DOCUSIGN_PRIVATE_KEY.strip():
            return self.DOCUSIGN_PRIVATE_KEY.strip().replace("\\n", "\n")
        
        if self.DOCUSIGN_PRIVATE_KEY_PATH and os.path.exists(self.DOCUSIGN_PRIVATE_KEY_PATH):
            with open(self.DOCUSIGN_PRIVATE_KEY_PATH, "r", encoding="utf-8") as f:
                return f.read().strip()
        
        return None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
