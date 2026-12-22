from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import PullRequest, PullRequestReview


class PullRequestRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_repository_and_number(self, repository_id: int, number: int) -> PullRequest | None:
        statement = select(PullRequest).where(
            PullRequest.repository_id == repository_id, PullRequest.number == number,
        )
        result = await self.session.scalars(statement)
        return result.one_or_none()

    async def get_by_github_ids(self, github_ids: list[int]) -> list[PullRequest]:
        ids = list(dict.fromkeys(github_ids))
        items: list[PullRequest] = []
        for offset in range(0, len(ids), 500):
            statement = select(PullRequest).where(PullRequest.github_id.in_(ids[offset:offset + 500]))
            result = await self.session.scalars(statement)
            items.extend(result.all())
        return items

    async def list_by_repository_id(self, repository_id: int) -> list[PullRequest]:
        statement = (
            select(PullRequest)
            .where(PullRequest.repository_id == repository_id)
            .order_by(PullRequest.number, PullRequest.github_id)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add_many(self, pull_requests: list[PullRequest]) -> None:
        if pull_requests:
            self.session.add_all(pull_requests)
            await self.session.flush()

    async def list_reviews_by_pull_request_id(self, pull_request_id: int) -> list[PullRequestReview]:
        statement = (
            select(PullRequestReview)
            .where(PullRequestReview.pull_request_id == pull_request_id)
            .order_by(PullRequestReview.github_id)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add_reviews(self, reviews: list[PullRequestReview]) -> None:
        if reviews:
            self.session.add_all(reviews)
            await self.session.flush()

    async def delete_review(self, review: PullRequestReview) -> None:
        await self.session.delete(review)
        await self.session.flush()
