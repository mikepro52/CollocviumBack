import pytest

def test_health_check(client):
    response = client.get("/health/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "database" in data
    assert "cache" in data
    assert data["cache"]["type"] == "memory"

def test_cache_stats(client):
    response = client.get("/health/cache-stats")
    assert response.status_code == 200
    data = response.json()
    assert "cache_statistics" in data
    assert "cache_info" in data
    stats = data["cache_statistics"]
    assert "hits" in stats
    assert "misses" in stats
    assert "size" in stats

def test_clear_cache(client):
    response = client.post("/health/cache-clear")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "items_cleared" in data

def test_metrics(client):
    response = client.get("/health/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "requests_served" in data
    assert "cache" in data
    cache_data = data["cache"]
    assert "hits" in cache_data
    assert "misses" in cache_data
    assert "hit_ratio" in cache_data