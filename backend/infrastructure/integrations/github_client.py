from json import JSONDecodeError
from urllib.parse import urlencode

import httpx
from pydantic import BaseModel, Field, SecretStr, ValidationError

from application.exceptions.github import (
    GitHubConnectionError,
    GitHubHTTPError,
    GitHubOAuthError,
    GitHubResponseError,
    GitHubTimeoutError,
)
from application.schemas.github import GitHubTokenResponse, GitHubUserResponse
from config import settings


class _OAuthErrorResponse(BaseModel):
    error: str = Field(min_length=1)


class GitHubClient:
    def __init__(self, httpx_client: httpx.AsyncClient) -> None:
        self.httpx_client = httpx_client

    @staticmethod
    def build_authorization_url(state: str) -> str:
        params = {
            'client_id': settings.github_client_id,
            'redirect_uri': settings.github_callback_uri,
            'state': state,
            'scope': '',
        }
        return f'{settings.github_authorize_url}?{urlencode(params)}'

    @staticmethod
    def _build_headers(access_token: SecretStr | None = None) -> dict[str, str]:
        headers = {'Accept': 'application/json'}
        if access_token is not None:
            headers.update({
                'Accept': 'application/vnd.github+json',
                'Authorization': f'Bearer {access_token.get_secret_value()}',
                'X-GitHub-Api-Version': settings.github_api_version,
            })
        return headers

    async def _request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str],
        data: dict[str, str] | None = None,
    ) -> httpx.Response:
        try:
            response = await self.httpx_client.request(
                method, url, headers=headers, data=data,
                timeout=settings.github_http_timeout, follow_redirects=False,
            )
        except httpx.TimeoutException as exc:
            raise GitHubTimeoutError('GitHub request timed out') from exc
        except httpx.RequestError as exc:
            raise GitHubConnectionError('Could not connect to GitHub') from exc

        if response.status_code != 200:
            raise GitHubHTTPError(response.status_code)
        return response

    async def exchange_code(
        self, code: str, *, code_verifier: str | None = None
    ) -> GitHubTokenResponse:
        data = {
            'client_id': settings.github_client_id,
            'client_secret': settings.github_client_secret.get_secret_value(),
            'code': code,
            'redirect_uri': settings.github_callback_uri,
        }
        if code_verifier is not None:
            data['code_verifier'] = code_verifier

        response = await self._request(
            'POST', settings.github_token_url, headers=self._build_headers(), data=data
        )
        try:
            payload = response.json()
        except (JSONDecodeError, UnicodeDecodeError):
            raise GitHubResponseError('Invalid JSON in GitHub token response') from None

        if isinstance(payload, dict) and 'error' in payload:
            try:
                error = _OAuthErrorResponse.model_validate(payload)
            except ValidationError:
                raise GitHubResponseError('Invalid GitHub OAuth error response') from None
            raise GitHubOAuthError(error.error)

        try:
            return GitHubTokenResponse.model_validate(payload)
        except ValidationError:
            # Validation errors can contain the token response; do not expose them.
            raise GitHubResponseError('Invalid GitHub token response') from None

    async def get_user(self, access_token: SecretStr) -> GitHubUserResponse:
        response = await self._request(
            'GET',
            settings.github_user_url,
            headers=self._build_headers(access_token),
        )
        try:
            return GitHubUserResponse.model_validate_json(response.content)
        except ValidationError:
            raise GitHubResponseError('Invalid GitHub user response') from None
