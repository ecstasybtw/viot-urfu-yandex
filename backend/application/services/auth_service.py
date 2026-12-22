from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.exceptions.auth import InvalidTokenError, AuthorizationError
from application.schemas.auth import AccessTokenResponse, TokenType, CurrentUser
from infrastructure.security.utils_jwt import create_access_token, decode_jwt


class AuthService:
    def __init__(self, uow: UnitOfWorkProtocol) -> None:
        self.uow = uow

    async def refresh_access_token(self, refresh_token: str) -> AccessTokenResponse:
        claims = decode_jwt(refresh_token, expected_type=TokenType.REFRESH)
        github_id = int(claims.sub)

        async with self.uow as uow:
            user = await uow.user_repository.get_by_github_id(github_id)

            if user is None:
                raise InvalidTokenError('Invalid refresh token')

        access_token = create_access_token(github_id=github_id)

        return AccessTokenResponse(
            access_token=access_token,
            token_type='Bearer'
        )

    async def get_current_user(self, access_token: str) -> CurrentUser:
        claims = decode_jwt(
            token=access_token,
            expected_type=TokenType.ACCESS
        )

        if not claims:
            raise InvalidTokenError('Received token is invalid.')

        github_id = int(claims.sub)

        async with self.uow as uow:
            user = await uow.user_repository.get_by_github_id(github_id)

            if not user:
                raise AuthorizationError("User not found.")

            return CurrentUser(
                github_id=user.github_id,
                login=user.login
            )
