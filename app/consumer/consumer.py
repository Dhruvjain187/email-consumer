import orjson
import asyncio
from nats.aio.msg import Msg
from app.clients.nats_client import NATSClient
from app.clients.email_client import EmailClient
from app.config import settings
from app.logger import get_logger
from app.services.processor import Processor
from concurrent.futures import ThreadPoolExecutor,as_completed
from nats.errors import TimeoutError
import time

logger=get_logger(__name__)


class Consumer:
    def __init__(self,nats_client:NATSClient):
        self.nats_client=nats_client
        self.email_client=EmailClient()
        self.processor=Processor(self.email_client)
        self.running=False
        self.executor=ThreadPoolExecutor(
            max_workers=settings.worker_threads,
            thread_name_prefix="email-worker"
        )


    async def start(self)->None:
        self.running=True

        subscription=await self.nats_client.get_pull_subscription()

        logger.info("Email consumer started")

        while self.running:
            try:
                batch=[]
                start_time=time.time()
                poll = 0
                while(
                    self.running and
                    len(batch)<settings.fetch_batch_size
                    and (time.time()-start_time)<settings.batch_timeout
                ):
                    poll += 1
                    print(f"Poll #{poll} at {time.strftime('%H:%M:%S')}")
                    try:
                        messages=await subscription.fetch(
                            batch=1,
                            timeout=1
                        )

                        print(f"Fetched {len(messages)}")

                        for m in messages:
                            print(
                                f"Poll #{poll}: "
                                f"Stream={m.metadata.sequence.stream} "
                                f"Delivered={m.metadata.num_delivered}"
                            )

                        batch.extend(messages)
                    except TimeoutError:
                        if not self.running:
                            break
                        continue

                if not batch:
                    continue

                future_map = {}

                for msg in batch:
                    payload = orjson.loads(msg.data)
                    meta = msg.metadata
                    print(
                        f"StreamSeq={meta.sequence.stream}, "
                        f"ConsumerSeq={meta.sequence.consumer}, "
                        f"NumDelivered={meta.num_delivered}, "
                        f"reply={msg.reply}, "
                        f"type={payload.get('type')}, "
                        f"email={payload.get('email')}"
                    )

                    future = self.executor.submit(
                        self.process_message_sync,
                        payload
                    )

                    future_map[future] = (msg, payload)

                for future in as_completed(future_map):
                    msg, payload = future_map[future]

                    try:
                        success = future.result()
                    except Exception as e:
                        logger.error(f"Worker failed: {e}")
                        success = False

                    label = payload.get("email") or payload.get("type") or "unknown"

                    if success:
                        try:
                            print(f"[{time.strftime('%H:%M:%S')}] ACK START {label}")
                            # await msg.ack()
                            await msg.ack_sync(timeout=5)
                            print(f"[{time.strftime('%H:%M:%S')}] ACK SUCCESS {label}")
                        except Exception as e:
                            logger.exception(f"ACK FAILED for {label}: {e}")
                    else:
                        print(f"[{time.strftime('%H:%M:%S')}] NAK {label}")
                        await msg.nak()

            except Exception as e:
                logger.error(f"Consumer error: {e}")

    def process_message_sync(self,payload:dict)->bool:
        try:
            return self.processor.process(payload)

        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            return False

    async def stop(self)->None:
        self.running=False
        self.executor.shutdown(wait=True)
        self.email_client.close()
        logger.info("Stopping email consumer")