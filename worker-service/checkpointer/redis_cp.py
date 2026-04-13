import json
import redis.asyncio as redis
from typing import Optional

class DummyRedisCheckpointer:
    # Basic implementation since standard LangGraph BaseCheckpointSaver requires complex types
    def __init__(self, redis_url: str):
        self.redis_client = redis.from_url(redis_url)

    async def get_state(self, thread_id: str) -> Optional[dict]:
        data = await self.redis_client.get(f"checkpoint:{thread_id}")
        if data:
            return json.loads(data)
        return None

    async def save_state(self, thread_id: str, state: dict) -> None:
        await self.redis_client.set(f"checkpoint:{thread_id}", json.dumps(state))
