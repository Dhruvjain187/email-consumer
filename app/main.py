import asyncio
import signal

from app.clients.nats_client import NATSClient
from app.consumer.consumer import Consumer
from app.logger import get_logger

logger=get_logger(__name__)

async def main():
    nats_client=NATSClient()
    await nats_client.connect()

    consumer=Consumer(nats_client)

    loop=asyncio.get_running_loop()

    for sig in (signal.SIGINT,signal.SIGTERM):
        loop.add_signal_handler(
            sig,
            lambda:asyncio.create_task(consumer.stop())
        )
    
    try:
        await consumer.start()
    finally:
        await nats_client.close()
        logger.info("Application stopped")

if __name__=="__main__":
    asyncio.run(main())