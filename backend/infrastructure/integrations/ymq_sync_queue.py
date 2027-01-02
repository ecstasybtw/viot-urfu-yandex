import asyncio
from contextlib import closing

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from application.exceptions.github_sync import SyncQueueUnavailableError
from pydantic import BaseModel


class YmqSyncQueue:
    def __init__(self, queue_url: str | None, endpoint_url: str) -> None:
        self.queue_url = queue_url
        self.endpoint_url = endpoint_url

    async def publish(self, message: BaseModel) -> None:
        if not self.queue_url:
            raise SyncQueueUnavailableError('Queue is not configured')
        await asyncio.to_thread(self._send, self.queue_url, message.model_dump_json())

    def _send(self, queue_url: str, body: str) -> None:
        try:
            with closing(boto3.session.Session().client(
                'sqs', endpoint_url=self.endpoint_url, region_name='ru-central1',
                config=Config(connect_timeout=3, read_timeout=5, retries={'total_max_attempts': 1}),
            )) as client:
                client.send_message(QueueUrl=queue_url, MessageBody=body)
        except (BotoCoreError, ClientError) as exc:
            raise SyncQueueUnavailableError('Could not publish queue message') from exc
