import asyncio
import orjson
from nats.aio.client import Client

NATS_URL = "nats://localhost:4222"
SUBJECT = "email.send"


async def main():
    nc = Client()
    await nc.connect(NATS_URL)

    # Project invite (matches API publish shape)
    payload = {
        "type": "project-invite",
        "template": "project-invite",
        "to": "user@example.com",
        "email": "user@example.com",
        "username": "jane",
        "projectName": "project-1s",
        "workspaceName": "Acme Inc",
        "invitedBy": "dhruv.jain",
        "projectId": "proj-123",
        "context": {
            "username": "jane",
            "email": "user@example.com",
            "project_name": "project-1s",
            "workspace_name": "Acme Inc",
            "invited_by": "dhruv.jain",
            "project_url": "http://localhost:3000/projects/proj-123",
        },
    }

    await nc.publish(SUBJECT, orjson.dumps(payload))
    print("Published project-invite")

    await nc.flush()
    await nc.close()


if __name__ == "__main__":
    asyncio.run(main())
