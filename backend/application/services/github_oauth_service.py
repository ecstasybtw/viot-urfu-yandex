import datetime
import secrets
from hashlib import sha256

from application.interfaces.integrations.github_client_protocol import GitHubClientProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from infrastructure.db.models.oauth_attempt import OAuthAttempt
from infrastructure.db.models.user import User
from infrastructure.security.utils_jwt import create_token_pair
from application.schemas.auth import TokenPair
from application.exceptions.auth import (
    InvalidOAuthStateError,
    OAuthAttemptNotFoundError,
    OAuthStateExpiredError,
)


class GitHubOAuthService:
    def __init__(
        self,
        client: GitHubClientProtocol,
        uow: UnitOfWorkProtocol
    ) -> None:
        self.client = client
        self.uow = uow

    async def start_login(self) -> tuple[str, str]:
        state = secrets.token_urlsafe(32)
        state_hash = sha256(state.encode()).hexdigest()

        async with self.uow as uow:

            created_at=datetime.datetime.now(datetime.UTC)

            attempt = OAuthAttempt(
                state_hash=state_hash,
                created_at=created_at,
                expires_at=created_at + datetime.timedelta(minutes=10)
            )

            await uow.oauth_attempt_repository.add(attempt)

            await uow.commit()

        link = self.client.build_authorization_url(
            state = state
        )

        return link, state

    async def handle_callback(
        self, code: str, state: str | None, cookie_state: str | None
    ) -> TokenPair:
        if not state or not cookie_state:
            raise InvalidOAuthStateError("Missing OAuth state")

        if not secrets.compare_digest(
            state.encode("utf-8"),
            cookie_state.encode("utf-8"),
        ):
            raise InvalidOAuthStateError("OAuth state mismatch")

        state_hash = sha256(state.encode()).hexdigest()

        async with self.uow as uow:
            attempt = await uow.oauth_attempt_repository.get_by_state_hash(state_hash)

            if attempt is None:
                raise OAuthAttemptNotFoundError('Attempt with that state does not exist.')

            if attempt.expires_at <= datetime.datetime.now(datetime.UTC):
                raise OAuthStateExpiredError('This attempt has expired.')

            await uow.oauth_attempt_repository.delete(attempt)
            await uow.commit()

        token = await self.client.exchange_code(code)
        profile = await self.client.get_user(token.access_token)

        async with self.uow as uow:
            user = await uow.user_repository.get_by_github_id(profile.id)
            if user is None:
                user = User(
                    github_id=profile.id,
                    login=profile.login,
                    avatar_url=profile.avatar_url,
                    name=profile.name,
                )
                await uow.user_repository.add_user(user)
            else:
                user.login = profile.login
                user.avatar_url = profile.avatar_url
                user.name = profile.name

            await uow.commit()

        return create_token_pair(profile.id)
