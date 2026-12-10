from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.exceptions.auth import InvalidTokenError
from application.schemas.auth import AccessTokenResponse, TokenType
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
