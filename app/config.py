import json
from typing import Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # nats
    nats_url: str = "nats://localhost:4222"
    stream_name: str = "EMAIL"
    consumer_name: str = "email-consumer"
    subject: str = "email.send"

    # email service — general templated send endpoint
    email_service_url: str = "http://localhost:3002/api/v1/email/send"

    # used when building join_url for workspace invites
    frontend_url: str = "http://localhost:3000"

    # maps NATS event `type` → mail-service template name
    # override via env JSON, e.g.
    # EVENT_TEMPLATE_MAP={"invite-user":"invite","project-invite":"project-invite"}
    event_template_map: dict[str, str] = {
        "invite-user": "invite",
        "project-invite": "project-invite",
    }

    # consumer
    fetch_batch_size: int = 5
    max_retry_attempts: int = 3
    worker_threads: int = 3
    batch_timeout: int = 20

    # http
    request_timeout: int = 10

    # jetstream consumer
    ack_wait_seconds: int = 30
    max_redeliveries: int = 5
    max_ack_pending: int = 1000

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @field_validator("event_template_map", mode="before")
    @classmethod
    def parse_event_template_map(cls, value: Any) -> dict[str, str]:
        if value is None or value == "":
            return {
                "invite-user": "invite",
                "project-invite": "project-invite",
            }

        if isinstance(value, dict):
            return {str(k): str(v) for k, v in value.items()}

        if isinstance(value, str):
            parsed = json.loads(value)
            if not isinstance(parsed, dict):
                raise ValueError("EVENT_TEMPLATE_MAP must be a JSON object")
            return {str(k): str(v) for k, v in parsed.items()}

        raise ValueError("EVENT_TEMPLATE_MAP must be a JSON object or dict")


settings = Settings()
