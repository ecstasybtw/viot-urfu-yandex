class GitHubClientError(Exception):
    pass


class GitHubTimeoutError(GitHubClientError):
    pass


class GitHubConnectionError(GitHubClientError):
    pass


class GitHubResponseError(GitHubClientError):
    pass


class GitHubHTTPError(GitHubClientError):
    def __init__(self, status_code: int) -> None:
        self.status_code = status_code
        super().__init__(f'GitHub returned HTTP {status_code}')


class GitHubOAuthError(GitHubClientError):
    def __init__(self, error: str) -> None:
        self.error = error
        super().__init__('GitHub rejected the OAuth token request')
