import redis.asyncio as redis
from typing import Optional

from app.core.config import settings

class RedisConnection:
    """Redis connection manager"""

    _client: Optional[redis.Redis] = None

    @classmethod
    async def get_client(cls) -> redis.Redis:
        """Get Redis client instance"""
        if cls._client is None:
            cls._client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
        return cls._client

    @classmethod
    async def close(cls):
        """Close Redis connection"""
        if cls._client is not None:
            await cls._client.close()
            cls._client = None

async def init_redis():
    """Initialize Redis connection"""
    try:
        client = await RedisConnection.get_client()
        await client.ping()
        print("Redis connection established successfully")
    except Exception as e:
        print(f"Failed to initialize Redis: {e}")
        raise