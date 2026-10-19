from typing import Any

from pydantic import BaseModel, Field


class EmailEvent(BaseModel):
    """NATS email event. Prefer `template` + `context`; `type` is the fallback key."""

    type: str | None = None
    template: str | None = None
    to: str | None = None
    email: str | None = None
    subject: str | None = None
    context: dict[str, Any] | None = None

    # legacy / flat fields still published by the API
    username: str | None = None
    organizationName: str | None = None
    inviteCode: str | None = None
    projectName: str | None = None
    workspaceName: str | None = None
    invitedBy: str | None = None
    projectId: str | None = None

    model_config = {"extra": "allow"}

    def recipient(self) -> str | None:
        return self.to or self.email
