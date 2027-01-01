import asyncio
from contextlib import closing

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from application.exceptions.report import ReportStorageError


class S3ReportStorage:
    def __init__(self, bucket: str | None, endpoint_url: str) -> None:
        self.bucket = bucket
        self.endpoint_url = endpoint_url

    def _client(self):
        return boto3.session.Session().client(
            's3', endpoint_url=self.endpoint_url, region_name='ru-central1',
            config=Config(
                signature_version='s3v4', connect_timeout=3, read_timeout=15,
                retries={'total_max_attempts': 1},
                request_checksum_calculation='when_required',
                response_checksum_validation='when_required',
            ),
        )

    async def upload_csv(self, key: str, content: bytes) -> None:
        await asyncio.to_thread(self._upload_csv, key, content)

    def _upload_csv(self, key: str, content: bytes) -> None:
        if not self.bucket:
            raise ReportStorageError('Report bucket is not configured')
        try:
            with closing(self._client()) as client:
                client.put_object(
                    Bucket=self.bucket, Key=key, Body=content,
                    ContentType='text/csv; charset=utf-8',
                    ContentDisposition='attachment',
                )
        except (BotoCoreError, ClientError) as exc:
            raise ReportStorageError('Could not upload report') from exc

    async def get_download_url(self, key: str, expires_in: int) -> str:
        return await asyncio.to_thread(self._get_download_url, key, expires_in)

    def _get_download_url(self, key: str, expires_in: int) -> str:
        if not self.bucket:
            raise ReportStorageError('Report bucket is not configured')
        try:
            with closing(self._client()) as client:
                return client.generate_presigned_url(
                    'get_object', Params={'Bucket': self.bucket, 'Key': key},
                    ExpiresIn=expires_in,
                )
        except (BotoCoreError, ClientError) as exc:
            raise ReportStorageError('Could not sign report download URL') from exc
