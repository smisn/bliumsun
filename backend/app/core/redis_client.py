import redis.asyncio as redis
import json
from typing import Optional, Any
from app.core.config import settings


class RedisClient:
    def __init__(self):
        self.client: Optional[redis.Redis] = None

    async def init(self):
        self.client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=20
        )

    async def close(self):
        if self.client:
            await self.client.close()

    async def get(self, key: str) -> Optional[str]:
        return await self.client.get(key)

    async def set(self, key: str, value: Any, expire: int = None):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self.client.set(key, value, ex=expire)

    async def setex(self, key: str, expire: int, value: Any):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self.client.setex(key, expire, value)

    async def delete(self, key: str):
        await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        return await self.client.exists(key) > 0

    async def set_lock(self, key: str, timeout: int = 10) -> bool:
        """设置分布式锁"""
        return await self.client.set(f"lock:{key}", "locked", nx=True, ex=timeout)

    async def release_lock(self, key: str):
        await self.client.delete(f"lock:{key}")

    async def zincrby(self, key: str, amount: int, member: str):
        await self.client.zincrby(key, amount, member)

    async def zrevrange(self, key: str, start: int, end: int, withscores: bool = False):
        return await self.client.zrevrange(key, start, end, withscores=withscores)


redis_client = RedisClient()