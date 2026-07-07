from typing import Any

from app.clients.email_client import EmailClient
from app.logger import get_logger

logger=get_logger(__name__)


class Processor:
    def __init__(self,email_client:EmailClient):
        self.email_client=email_client

    def process(self,payload:dict[str,Any])->bool:
        try:
            if payload["id"] == 1 and payload["id"] not in self.failed_once:
                self.failed_once.add(payload["id"])
                logger.info("Intentionally failing message 1")
                raise Exception("Intentional failure for testing")

            self.email_client.send(payload)
            logger.info("Email processed successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to process email event:{e}")
            return False