from urllib.parse import urlsplit

from fastapi import APIRouter, Cookie, Depends, Query, Response
from fastapi.responses import JSONResponse, RedirectResponse

from application.exceptions.auth import InvalidOAuthStateError
from application.exceptions.github import GitHubClientError, GitHubOAuthError, GitHubTimeoutError
from application.schemas.auth import TokenPair
from application.services.github_oauth_service import GitHubOAuthService
from config import settings
from presentation.api.dependencies.github_oauth_dependencies import get_github_oauth_service


router = APIRouter(prefix='/api/auth/github', tags=['GitHub OAuth'])
STATE_COOKIE = 'github_oauth_state'
COOKIE_PATH = '/api/auth/github'
COOKIE_SECURE = urlsplit(settings.github_callback_uri).scheme == 'https'


def finish_callback(response: Response) -> Response:
    response.delete_cookie(
        STATE_COOKIE, path=COOKIE_PATH, secure=COOKIE_SECURE,
        httponly=True, samesite='lax',
    )
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Referrer-Policy'] = 'no-referrer'
    return response


def callback_error(status_code: int, detail: str) -> Response:
    return finish_callback(JSONResponse(status_code=status_code, content={'detail': detail}))


@router.get('/login', response_class=RedirectResponse)
async def login(
    service: GitHubOAuthService = Depends(get_github_oauth_service),
) -> RedirectResponse:
    authorization_url, state = await service.start_login()
    response = RedirectResponse(authorization_url, status_code=302)
    response.set_cookie(
        STATE_COOKIE, state, max_age=600, path=COOKIE_PATH,
        secure=COOKIE_SECURE, httponly=True, samesite='lax',
    )
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Referrer-Policy'] = 'no-referrer'
    return response


@router.get(
    '/callback',
    response_model=TokenPair,
    responses={
        400: {'description': 'Invalid or rejected OAuth attempt'},
        502: {'description': 'GitHub integration error'},
        504: {'description': 'GitHub request timed out'},
    },
)
async def callback(
    response: Response,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    cookie_state: str | None = Cookie(default=None, alias=STATE_COOKIE),
    service: GitHubOAuthService = Depends(get_github_oauth_service),
) -> TokenPair | Response:
    if error is not None:
        return callback_error(400, 'GitHub authorization was not completed')
    if not code:
        return callback_error(400, 'Missing authorization code')

    try:
        tokens = await service.handle_callback(code=code, state=state, cookie_state=cookie_state)
    except InvalidOAuthStateError:
        return callback_error(400, 'Invalid or expired OAuth state')
    except GitHubTimeoutError:
        return callback_error(504, 'GitHub request timed out')
    except GitHubOAuthError as exc:
        if exc.error in {'bad_verification_code', 'access_denied', 'unverified_user_email'}:
            return callback_error(400, 'GitHub rejected the authorization attempt')
        return callback_error(502, 'GitHub token exchange failed')
    except GitHubClientError:
        return callback_error(502, 'Could not complete the request to GitHub')

    finish_callback(response)
    return tokens
