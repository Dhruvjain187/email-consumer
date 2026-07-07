from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    # nats conf
    nats_url:str="nats://localhost:4222"
    stream_name:str="EMAIL"
    consumer_name:str="email-consumer"
    subject:str="email.send"

    # email service
    email_service_url:str="http://localhost:8000/api/v1/send-email"

    # consumer
    fetch_batch_size:int=5
    # max_concurrency:int=3
    # fetch_timeout:int=5
    max_retry_attempts:int=3
    worker_threads: int = 3
    batch_timeout: int = 20

    # http
    request_timeout:int=10

    # jetstream consumer
    ack_wait_seconds: int = 30
    max_redeliveries: int = 5
    max_ack_pending: int = 1000

    model_config=SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings=Settings()