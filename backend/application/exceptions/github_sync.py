class GitHubSyncError(Exception):
    pass


class SyncTaskNotFoundError(GitHubSyncError):
    pass


class SyncTaskAlreadyRunningError(GitHubSyncError):
    pass


class InvalidSyncTaskStateError(GitHubSyncError):
    pass


class RepositoryNotFoundError(GitHubSyncError):
    pass


class PrivateRepositoryNotSupportedError(GitHubSyncError):
    pass


class SyncQueueUnavailableError(GitHubSyncError):
    pass
