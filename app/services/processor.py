from typing import Any

from app.clients.email_client import EmailClient
from app.logger import get_logger

logger=get_logger(__name__)


class Processor:
    def __init__(self,email_client:EmailClient):
        self.email_client=email_client

    def process(self,payload:dict[str,Any])->bool:
        try:
            api_payload = {
                key: value
                for key, value in payload.items()
                if key != "type"
            }

            self.email_client.send(api_payload)
            logger.info("Email processed successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to process email event:{e}")
            return False
