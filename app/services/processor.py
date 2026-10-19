from typing import Any
from urllib.parse import quote

from app.clients.email_client import EmailClient
from app.config import settings
from app.logger import get_logger
from app.models.event import EmailEvent

logger = get_logger(__name__)


class Processor:
    def __init__(self, email_client: EmailClient):
        self.email_client = email_client

    def process(self, payload: dict[str, Any]) -> bool:
        try:
            event = EmailEvent.model_validate(payload)
            api_payload = self._build_send_payload(event)
            self.email_client.send(api_payload)
            logger.info(
                "Email processed successfully template=%s to=%s",
                api_payload["template"],
                api_payload["to"],
            )
            return True
        except Exception as e:
            logger.error(f"Failed to process email event:{e}")
            return False

    def _build_send_payload(self, event: EmailEvent) -> dict[str, Any]:
        to = event.recipient()
        if not to:
            raise ValueError("Missing recipient (`to` or `email`)")

        template = event.template
        if not template and event.type:
            template = settings.event_template_map.get(event.type)

        if not template:
            raise ValueError(
                f"No template resolved for event type={event.type!r}. "
                "Set `template` on the event or add it to EVENT_TEMPLATE_MAP."
            )

        context = self._build_context(event, template)

        api_payload: dict[str, Any] = {
            "to": to,
            "template": template,
            "context": context,
        }

        if event.subject:
            api_payload["subject"] = event.subject

        return api_payload

    def _build_context(
        self,
        event: EmailEvent,
        template: str,
    ) -> dict[str, Any]:
        context: dict[str, Any] = dict(event.context or {})

        # Fill gaps from flat event fields (backwards compatible)
        if "username" not in context and event.username:
            context["username"] = event.username

        if "email" not in context:
            context["email"] = event.recipient()

        if template == "invite":
            if "organization_name" not in context and event.organizationName:
                context["organization_name"] = event.organizationName

            if "join_url" not in context:
                invite_code = (
                    context.get("invite_code")
                    or event.inviteCode
                )
                if invite_code:
                    context["join_url"] = (
                        f"{settings.frontend_url.rstrip('/')}"
                        f"/invite?token={quote(str(invite_code), safe='')}"
                    )

        if template == "project-invite":
            if "project_name" not in context and event.projectName:
                context["project_name"] = event.projectName

            if "workspace_name" not in context and event.workspaceName:
                context["workspace_name"] = event.workspaceName

            if "invited_by" not in context and event.invitedBy:
                context["invited_by"] = event.invitedBy

            if "project_url" not in context and event.projectId:
                context["project_url"] = (
                    f"{settings.frontend_url.rstrip('/')}"
                    f"/projects/{event.projectId}"
                )

        return context
