import json
import redis.asyncio as redis
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    redis_url: str = "redis://redis:6379"

settings = Settings()
redis_client = redis.from_url(settings.redis_url)

async def push_review_job(job_data: dict):
    await redis_client.rpush("review_jobs", json.dumps(job_data))
