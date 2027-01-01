class InvalidTokenError(Exception):
    pass


class TokenExpiredError(InvalidTokenError):
    pass


class InvalidTokenTypeError(InvalidTokenError):
    pass


class InvalidOAuthStateError(Exception):
    pass


class OAuthStateExpiredError(InvalidOAuthStateError):
    pass


class OAuthAttemptNotFoundError(InvalidOAuthStateError):
    pass


class AuthorizationError(Exception):
    pass
