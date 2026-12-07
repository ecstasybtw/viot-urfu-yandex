from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pydantic import ValidationError

from application.exceptions.auth import InvalidTokenError, InvalidTokenTypeError, TokenExpiredError
from application.schemas.auth import TokenClaims, TokenPair, TokenType
from config import settings


def _create_token(github_id: int, token_type: TokenType, lifetime: timedelta) -> str:
    now = datetime.now(timezone.utc)
    claims = TokenClaims(
        sub=str(github_id),
        type=token_type,
        iat=int(now.timestamp()),
        exp=int((now + lifetime).timestamp()),
        jti=str(uuid4()),
    )
    return jwt.encode(
        claims.model_dump(mode='json'),
        settings.jwt_private_key_path.read_bytes(),
        algorithm=settings.jwt_algorithm,
    )


def create_access_token(github_id: int) -> str:
    return _create_token(
        github_id, TokenType.ACCESS,
        timedelta(minutes=settings.jwt_access_token_expire_minutes),
    )


def create_refresh_token(github_id: int) -> str:
    return _create_token(
        github_id, TokenType.REFRESH,
        timedelta(days=settings.jwt_refresh_token_expire_days),
    )


def create_token_pair(github_id: int) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(github_id),
        refresh_token=create_refresh_token(github_id),
    )


def decode_jwt(token: str, *, expected_type: TokenType) -> TokenClaims:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_public_key_path.read_bytes(),
            algorithms=[settings.jwt_algorithm],
            options={'require': ['sub', 'type', 'iat', 'exp', 'jti']},
        )
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError('Token has expired') from None
    except jwt.InvalidTokenError:
        raise InvalidTokenError('Invalid token') from None

    try:
        claims = TokenClaims.model_validate(payload)
    except ValidationError:
        raise InvalidTokenError('Invalid token claims') from None

    if claims.type != expected_type:
        raise InvalidTokenTypeError('Unexpected token type')
    return claims
