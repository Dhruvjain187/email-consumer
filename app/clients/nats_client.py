from nats.aio.client import Client
from nats.js import JetStreamContext
from app.config import settings
from nats.js.errors import NotFoundError
from app.config import settings
from nats.js.api import ConsumerConfig, AckPolicy

class NATSClient:
    def __init__(self):
        self.nc=Client()
        self.js:JetStreamContext|None=None

    async def connect(self)->None:
        await self.nc.connect(settings.nats_url)
        self.js=self.nc.jetstream()
        await self.ensure_consumer()

    async def ensure_consumer(self)->None:
        try:
            await self.js.consumer_info(
                settings.stream_name,
                settings.consumer_name
            )
        except NotFoundError:
            await self.js.add_consumer(
                stream=settings.stream_name,
                config=ConsumerConfig(
                    durable_name=settings.consumer_name,
                    filter_subject=settings.subject,
                    ack_policy=AckPolicy.EXPLICIT,
                    ack_wait=settings.ack_wait_seconds,
                    max_deliver=settings.max_redeliveries,
                    max_ack_pending=settings.max_ack_pending,
                )
            )

    async def get_pull_subscription(self):
        return await self.js.pull_subscribe(
            subject=settings.subject,
            durable=settings.consumer_name
        )

    async def close(self)->None:
        if self.nc.is_connected:
            await self.nc.close()