from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr, field_validator
from sqlalchemy import URL


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra='ignore')
    ydb_endpoint: str
    ydb_database: str
    ydb_anonymous_credentials: bool
    github_client_id: str = Field(min_length=1)
    github_client_secret: SecretStr = Field(min_length=1)
    github_callback_uri: str = Field(min_length=1)
    github_authorize_url: str = Field(min_length=1)
    github_token_url: str = Field(min_length=1)
    github_user_url: str = Field(min_length=1)
    github_api_url: str = Field(default='https://api.github.com', min_length=1)
    github_api_version: str = Field(min_length=1)
    github_http_timeout: float = Field(gt=0)
    github_sync_access_token: SecretStr | None = None
    sync_queue_url: str | None = Field(default=None, min_length=1)
    sync_queue_endpoint: str = 'https://message-queue.api.cloud.yandex.net'
    sync_worker_timeout: int = Field(default=240, gt=0)
    report_queue_url: str | None = Field(default=None, min_length=1)
    report_storage_bucket: str | None = Field(default=None, min_length=1)
    report_storage_endpoint: str = 'https://storage.yandexcloud.net'
    report_download_expires_in: int = Field(default=300, ge=1, le=3600)
    report_worker_timeout: int = Field(default=120, gt=0)
    jwt_private_key_path: Path | None = None
    jwt_public_key_path: Path | None = None
    jwt_private_key_pem: SecretStr | None = None
    jwt_public_key_pem: SecretStr | None = None
    jwt_algorithm: Literal['RS256']
    jwt_access_token_expire_minutes: int = Field(gt=0)
    jwt_refresh_token_expire_days: int = Field(gt=0)

    @field_validator('jwt_private_key_path', 'jwt_public_key_path')
    @classmethod
    def resolve_key_path(cls, value: Path | None) -> Path | None:
        return value if value is None or value.is_absolute() else ENV_FILE.parent / value

    def jwt_signing_key(self) -> bytes:
        if self.jwt_private_key_pem is not None:
            return self.jwt_private_key_pem.get_secret_value().encode()
        if self.jwt_private_key_path is not None:
            return self.jwt_private_key_path.read_bytes()
        raise RuntimeError('Configure JWT_PRIVATE_KEY_PEM or JWT_PRIVATE_KEY_PATH')

    def jwt_verification_key(self) -> bytes:
        if self.jwt_public_key_pem is not None:
            return self.jwt_public_key_pem.get_secret_value().encode()
        if self.jwt_public_key_path is not None:
            return self.jwt_public_key_path.read_bytes()
        raise RuntimeError('Configure JWT_PUBLIC_KEY_PEM or JWT_PUBLIC_KEY_PATH')

    @property
    def ydb_sqlalchemy_url(self) -> URL:
        endpoint = urlsplit(self.ydb_endpoint)
        if endpoint.scheme not in {'grpc', 'grpcs'} or not endpoint.hostname or not endpoint.port:
            raise ValueError('YDB_ENDPOINT must contain a grpc/grpcs scheme, host and port')

        return URL.create(
            'yql+ydb_async',
            host=endpoint.hostname,
            port=endpoint.port,
            database=self.ydb_database,
            query={'protocol': endpoint.scheme},
        )


settings = Settings()
