from application.exceptions.github_sync import RepositoryNotFoundError
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol


async def require_tracked_repository(
    uow: UnitOfWorkProtocol, user_id: int, repository_id: int,
) -> None:
    if await uow.repository_tracking_repository.get(user_id, repository_id) is None:
        raise RepositoryTrackingNotFoundError('Repository tracking not found')
    if await uow.repository_repository.get_by_github_id(repository_id) is None:
        raise RepositoryNotFoundError('Tracked repository does not exist')
