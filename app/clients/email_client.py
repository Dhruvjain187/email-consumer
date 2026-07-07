import requests
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from tenacity import retry,stop_after_attempt,wait_fixed

from app.config import settings

class EmailClient:
    def __init__(self):
        self.session=requests.Session()

        adapter=HTTPAdapter(
            pool_connections=settings.worker_threads,
            pool_maxsize=settings.worker_threads
        )

        self.session.mount("http://",adapter)
        self.session.mount("https://",adapter)

    # @retry(
    #     stop=stop_after_attempt(settings.max_retry_attempts),
    #     wait=wait_fixed(2),
    #     reraise=True
    # )
    # async def send(self,payload:dict)->None:
    #     response=await self.client.post(
    #         settings.email_service_url,
    #         json=payload
    #     )

    #     response.raise_for_status()

    # def send(self, payload: dict) -> None:
    #     response=self.session.post(
    #         settings.email_service_url,
    #         json=payload,
    #         timeout=settings.request_timeout,
    #     )

    #     response.raise_for_status()

    def send(self, payload: dict) -> None:
        print(f"[{time.strftime('%H:%M:%S')}] Processing: {payload}")
        time.sleep(5)

        # if payload["id"] == 3:
        #     print(f"[{time.strftime('%H:%M:%S')}] Simulating slow API (31s)...")
        #     time.sleep(31)
        # else:
        #     time.sleep(5)

        print(f"[{time.strftime('%H:%M:%S')}] Completed: {payload}")

    def close(self) -> None:
        self.session.close()