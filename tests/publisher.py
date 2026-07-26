import asyncio
import orjson
from nats.aio.client import Client

NATS_URL = "nats://localhost:4222"
SUBJECT = "email.send"


async def main():
    nc = Client()
    await nc.connect(NATS_URL)

    for i in range(1, 101):
        payload = {
            "id": i,
            "to": f"user{i}@example.com",
            "subject": f"Test Email {i}",
            "body": f"This is test email #{i}",
        }

        await nc.publish(
            SUBJECT,
            orjson.dumps(payload),
        )

        print(f"Published message {i}")

    await nc.flush()
    await nc.close()


if __name__ == "__main__":
    asyncio.run(main())