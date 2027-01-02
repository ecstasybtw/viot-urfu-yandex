from typing import Protocol


class ReportStorageProtocol(Protocol):
    async def upload_csv(self, key: str, content: bytes) -> None:
        ...

    async def get_download_url(self, key: str, expires_in: int) -> str:
        ...
