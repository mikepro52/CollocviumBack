import pytest
import time
from app.cache import MemoryCache

def test_cache_set_get():
    cache = MemoryCache(maxsize=10, ttl=2)
    cache.set("key1", {"data": "value1"})
    result = cache.get("key1")
    assert result == {"data": "value1"}
    assert cache.stats["hits"] == 1
    assert cache.stats["sets"] == 1

def test_cache_miss():
    cache = MemoryCache(maxsize=10, ttl=2)
    result = cache.get("nonexistent")
    assert result is None
    assert cache.stats["misses"] == 1

def test_cache_ttl():
    cache = MemoryCache(maxsize=10, ttl=1)
    cache.set("temp", "data")
    time.sleep(1.5)
    result = cache.get("temp")
    assert result is None

def test_cache_delete():
    cache = MemoryCache(maxsize=10, ttl=2)
    cache.set("key1", "value1")
    assert cache.delete("key1") is True
    assert cache.get("key1") is None
    assert cache.delete("nonexistent") is False
    assert cache.stats["deletes"] == 1

def test_cache_delete_pattern():
    cache = MemoryCache(maxsize=10, ttl=2)
    cache.set("task_1", "data1")
    cache.set("task_2", "data2")
    cache.set("user_1", "data3")
    deleted = cache.delete_pattern("task_")
    assert deleted == 2
    assert cache.get("task_1") is None
    assert cache.get("task_2") is None
    assert cache.get("user_1") is not None

def test_cache_clear():
    cache = MemoryCache(maxsize=10, ttl=2)
    for i in range(5):
        cache.set(f"key{i}", f"value{i}")
    assert len(cache.cache) == 5
    cleared = cache.clear()
    assert cleared == 5
    assert len(cache.cache) == 0

def test_cache_maxsize():
    cache = MemoryCache(maxsize=3, ttl=10)
    cache.set("key1", "val1")
    cache.set("key2", "val2")
    cache.set("key3", "val3")
    cache.set("key4", "val4")
    assert len(cache.cache) == 3

def test_cache_stats():
    cache = MemoryCache(maxsize=10, ttl=2)
    cache.set("key1", "val1")
    cache.get("key1")
    cache.get("key1")
    cache.get("key2")
    cache.delete("key1")
    stats = cache.get_stats()
    assert stats["hits"] == 2
    assert stats["misses"] == 1
    assert stats["sets"] == 1
    assert stats["deletes"] == 1
    assert stats["size"] == 0
    assert stats["maxsize"] == 10
    assert "hit_ratio" in stats

def test_cache_ping():
    cache = MemoryCache()
    assert cache.ping() is True

def test_cache_info():
    cache = MemoryCache(maxsize=100, ttl=300)
    cache.set("test", "data")
    info = cache.info()
    assert info["type"] == "memory"
    assert info["implementation"] == "TTLCache"
    assert info["maxsize"] == 100
    assert info["ttl_seconds"] == 300
    assert info["current_size"] == 1
    assert "stats" in info