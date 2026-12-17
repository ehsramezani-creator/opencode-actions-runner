"""OpenCode Actions Runner dispatcher and result retrieval."""
from .client import GitHubActionsClient, RunnerError, generate_task_id

__all__ = ["GitHubActionsClient", "RunnerError", "generate_task_id"]
