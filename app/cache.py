from cachetools import TTLCache
from typing import Any, Optional
from .logger import log


class MemoryCache:
    def __init__(self, maxsize: int = 1000, ttl: int = 300):
        self.cache = TTLCache(maxsize=maxsize, ttl=ttl)
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }
        log.info(f"✅ In-memory cache initialized (maxsize={maxsize}, ttl={ttl}s)")

    def set(self, key: str, value: Any, expire: int = None):
        try:
            self.cache[key] = value
            self.stats['sets'] += 1
            log.debug(f"Cache SET: {key} (size: {len(self.cache)}/{self.cache.maxsize})")
        except Exception as e:
            log.error(f"Error setting cache for key {key}: {e}")

    def get(self, key: str) -> Optional[Any]:
        try:
            value = self.cache.get(key)
            if value is not None:
                self.stats['hits'] += 1
                log.debug(f"Cache HIT: {key}")
                return value
            else:
                self.stats['misses'] += 1
                log.debug(f"Cache MISS: {key}")
                return None
        except Exception as e:
            log.error(f"Error getting cache for key {key}: {e}")
            return None

    def delete(self, key: str) -> bool:
        try:
            if key in self.cache:
                del self.cache[key]
                self.stats['deletes'] += 1
                log.debug(f"Cache DELETE: {key}")
                return True
            return False
        except Exception as e:
            log.error(f"Error deleting cache for key {key}: {e}")
            return False

    def delete_pattern(self, pattern: str) -> int:
        try:
            keys_to_delete = []
            for key in list(self.cache.keys()):
                if pattern in str(key):
                    keys_to_delete.append(key)

            for key in keys_to_delete:
                del self.cache[key]

            count = len(keys_to_delete)
            if count > 0:
                self.stats['deletes'] += count
                log.debug(f"Cache DELETE PATTERN: '{pattern}' - {count} keys deleted")

            return count
        except Exception as e:
            log.error(f"Error deleting cache pattern '{pattern}': {e}")
            return 0

    def clear(self) -> int:
        try:
            count = len(self.cache)
            self.cache.clear()
            log.info(f"Cache CLEARED: {count} items removed")
            return count
        except Exception as e:
            log.error(f"Error clearing cache: {e}")
            return 0

    def get_stats(self) -> dict:
        stats = self.stats.copy()
        stats.update({
            'size': len(self.cache),
            'maxsize': self.cache.maxsize,
            'ttl': self.cache.ttl,
            'hit_ratio': (self.stats['hits'] / (self.stats['hits'] + self.stats['misses']))
            if (self.stats['hits'] + self.stats['misses']) > 0 else 0
        })
        return stats

    def ping(self) -> bool:
        return True

    def info(self) -> dict:
        return {
            'type': 'memory',
            'implementation': 'TTLCache',
            'maxsize': self.cache.maxsize,
            'ttl_seconds': self.cache.ttl,
            'current_size': len(self.cache),
            'stats': self.get_stats()
        }


cache = MemoryCache(maxsize=1000, ttl=300)