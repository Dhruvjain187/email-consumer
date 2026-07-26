import requests
from requests.adapters import HTTPAdapter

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

    def send(self, payload: dict) -> None:
        response=self.session.post(
            settings.email_service_url,
            json=payload,
            timeout=settings.request_timeout,
        )

        response.raise_for_status()

    def close(self) -> None:
        self.session.close()
