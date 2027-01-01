from datetime import datetime

from pydantic import BaseModel


class AnalyticsSnapshotResponse(BaseModel):
    sync_task_id: str
    repository_id: int
    created_at: datetime
    open_pr_count: int
    merged_pr_count: int
    closed_unmerged_pr_count: int
    reviews_count: int
    reviewed_pr_count: int
    open_issue_count: int
    closed_issue_count: int
    commented_issue_count: int
    stars_count: int
    forks_count: int
    reviewed_pr_ratio: float | None
    average_reviews_per_pr: float | None
    commented_issue_ratio: float | None
