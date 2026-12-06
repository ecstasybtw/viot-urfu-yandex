from pathlib import Path
from urllib.parse import urlsplit
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra='ignore')
    ydb_endpoint: str
    ydb_database: str
    ydb_anonymous_credentials: bool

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
