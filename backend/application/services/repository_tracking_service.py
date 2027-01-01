from application.exceptions.github_sync import PrivateRepositoryNotSupportedError, RepositoryNotFoundError
from application.exceptions.repository import RepositoryAlreadyTrackedError, RepositoryTrackingNotFoundError
from application.interfaces.integrations.github_client_protocol import GitHubClientProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.repository import (
    RepositoryTrackingCreate,
    RepositoryTrackingResponse,
    RepositoryTrackingUpdate,
)
from infrastructure.db.models import Repository, RepositoryTracking


class RepositoryTrackingService:
    def __init__(self, client: GitHubClientProtocol, uow: UnitOfWorkProtocol) -> None:
        self.client = client
        self.uow = uow

    async def add_tracking(
        self, user_id: int, data: RepositoryTrackingCreate,
    ) -> RepositoryTrackingResponse:
        remote = await self.client.get_repository(data.owner, data.repo)
        if remote.private:
            raise PrivateRepositoryNotSupportedError('Only public repositories are supported')

        async with self.uow as uow:
            tracking = await uow.repository_tracking_repository.get(user_id, remote.id)
            if tracking is not None:
                raise RepositoryAlreadyTrackedError('Repository is already tracked by this user')

            repository = await uow.repository_repository.get_by_github_id(remote.id)
            if repository is None:
                repository = Repository(
                    github_id=remote.id,
                    owner_login=remote.owner.login,
                    name=remote.name,
                    full_name=remote.full_name,
                    description=remote.description,
                    html_url=remote.html_url,
                    is_private=remote.private,
                    is_archived=remote.archived,
                    default_branch=remote.default_branch,
                    stars_count=remote.stargazers_count,
                    forks_count=remote.forks_count,
                    created_at=remote.created_at,
                    updated_at=remote.updated_at,
                    last_synced_at=None,
                )
                await uow.repository_repository.add(repository)

            tracking = RepositoryTracking(user_id=user_id, repository_id=repository.github_id)
            await uow.repository_tracking_repository.add(tracking)
            result = self._to_response(repository, tracking)
            await uow.commit()
            return result

    async def list_tracking(self, user_id: int) -> list[RepositoryTrackingResponse]:
        async with self.uow as uow:
            trackings = await uow.repository_tracking_repository.list_by_user_id(user_id)
            repositories = {
                repository.github_id: repository
                for repository in await uow.repository_repository.get_by_github_ids(
                    [tracking.repository_id for tracking in trackings]
                )
            }
            result: list[RepositoryTrackingResponse] = []
            for tracking in trackings:
                repository = repositories.get(tracking.repository_id)
                if repository is None:
                    raise RepositoryNotFoundError('Tracked repository does not exist')
                result.append(self._to_response(repository, tracking))
            return result

    async def get_tracking(self, user_id: int, repository_id: int) -> RepositoryTrackingResponse:
        async with self.uow as uow:
            tracking = await uow.repository_tracking_repository.get(user_id, repository_id)
            if tracking is None:
                raise RepositoryTrackingNotFoundError('Repository tracking does not exist')
            repository = await uow.repository_repository.get_by_github_id(repository_id)
            if repository is None:
                raise RepositoryNotFoundError('Tracked repository does not exist')
            return self._to_response(repository, tracking)

    async def delete_tracking(self, user_id: int, repository_id: int) -> None:
        async with self.uow as uow:
            tracking = await uow.repository_tracking_repository.get(user_id, repository_id)
            if tracking is None:
                raise RepositoryTrackingNotFoundError('Repository tracking does not exist')
            await uow.repository_tracking_repository.delete(tracking)
            await uow.commit()

    async def update_tracking(
        self, user_id: int, repository_id: int, data: RepositoryTrackingUpdate,
    ) -> RepositoryTrackingResponse:
        async with self.uow as uow:
            tracking = await uow.repository_tracking_repository.get(user_id, repository_id)
            if tracking is None:
                raise RepositoryTrackingNotFoundError('Repository tracking does not exist')
            repository = await uow.repository_repository.get_by_github_id(repository_id)
            if repository is None:
                raise RepositoryNotFoundError('Tracked repository does not exist')
            settings = dict(tracking.settings)
            for field, value in data.model_dump(exclude_unset=True).items():
                if value is None:
                    settings.pop(field, None)
                else:
                    settings[field] = value
            tracking.settings = settings
            result = self._to_response(repository, tracking)
            await uow.commit()
            return result

    @staticmethod
    def _to_response(repository: Repository, tracking: RepositoryTracking) -> RepositoryTrackingResponse:
        return RepositoryTrackingResponse.model_validate({
            'repository_id': repository.github_id,
            'owner': repository.owner_login,
            'repo': repository.name,
            'html_url': repository.html_url,
            'created_at': tracking.created_at,
            'last_synced_at': repository.last_synced_at,
            'alias': tracking.settings.get('alias'),
            'note': tracking.settings.get('note'),
        })
