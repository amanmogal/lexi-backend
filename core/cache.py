import json
import time
import hashlib
from typing import Optional, Any, Dict, List
from abc import ABC, abstractmethod
import logging

from config import settings

logger = logging.getLogger("lexi-cache")


class BaseCache(ABC):
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        pass


class MockCache(BaseCache):
    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = {}
        logger.info("MockCache initialized (in-memory cache)")
    
    async def get(self, key: str) -> Optional[Any]:
        if key not in self._store:
            return None
        
        entry = self._store[key]
        if entry["expires_at"] and time.time() > entry["expires_at"]:
            del self._store[key]
            return None
        
        return entry["value"]
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        ttl = ttl or settings.CACHE_TTL_SECONDS
        expires_at = time.time() + ttl if ttl > 0 else None
        
        self._store[key] = {
            "value": value,
            "expires_at": expires_at,
            "created_at": time.time()
        }
        return True
    
    async def delete(self, key: str) -> bool:
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    async def exists(self, key: str) -> bool:
        return key in self._store
    
    async def clear(self) -> bool:
        self._store.clear()
        return True


class RedisCache(BaseCache):
    def __init__(self, redis_client):
        self._redis = redis_client
        logger.info("RedisCache initialized")
    
    async def get(self, key: str) -> Optional[Any]:
        try:
            value = await self._redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        try:
            ttl = ttl or settings.CACHE_TTL_SECONDS
            serialized = json.dumps(value, default=str)
            await self._redis.setex(key, ttl, serialized)
            return True
        except Exception as e:
            logger.error(f"Redis set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        try:
            await self._redis.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis delete error: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        try:
            return await self._redis.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis exists error: {e}")
            return False
    
    async def clear(self) -> bool:
        try:
            await self._redis.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis clear error: {e}")
            return False


class CacheService:
    _instance: Optional['CacheService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        if not settings.CACHE_ENABLED:
            self._cache = MockCache()
            logger.info("Cache disabled, using mock")
            return
        
        if settings.REDIS_URL:
            try:
                import redis.asyncio as redis
                self._redis = redis.from_url(settings.REDIS_URL)
                self._cache = RedisCache(self._redis)
                logger.info(f"Redis cache connected: {settings.REDIS_URL}")
            except Exception as e:
                logger.warning(f"Redis connection failed, using mock: {e}")
                self._cache = MockCache()
        else:
            self._cache = MockCache()
    
    @staticmethod
    def generate_key(prefix: str, *args, **kwargs) -> str:
        content = ":".join(str(a) for a in args)
        if kwargs:
            content += ":" + ":".join(f"{k}={v}" for k, v in sorted(kwargs.items()))
        hash_suffix = hashlib.md5(content.encode()).hexdigest()[:8]
        return f"{prefix}:{hash_suffix}"
    
    async def get(self, key: str) -> Optional[Any]:
        return await self._cache.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        return await self._cache.set(key, value, ttl)
    
    async def delete(self, key: str) -> bool:
        return await self._cache.delete(key)
    
    async def exists(self, key: str) -> bool:
        return await self._cache.exists(key)
    
    async def get_or_set(self, key: str, factory, ttl: int = None) -> Any:
        value = await self.get(key)
        if value is not None:
            return value
        
        value = await factory()
        await self.set(key, value, ttl)
        return value


cache_service = CacheService()


def cached(prefix: str, ttl: int = None):
    def decorator(func):
        async def wrapper(*args, **kwargs):
            key = CacheService.generate_key(prefix, *args, **kwargs)
            
            cached_result = await cache_service.get(key)
            if cached_result is not None:
                logger.debug(f"Cache hit: {key}")
                return cached_result
            
            result = await func(*args, **kwargs)
            await cache_service.set(key, result, ttl)
            logger.debug(f"Cache miss: {key}")
            return result
        return wrapper
    return decorator
