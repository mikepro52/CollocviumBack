from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..database import get_db
from ..cache import cache
from ..logger import log

router = APIRouter()


@router.get("/")
def health_check(db: Session = Depends(get_db)):
    log.info("Health check requested")

    try:
        db.execute(text("SELECT 1"))
        db_status = "healthy"
        log.debug("Database connection OK")
    except Exception as e:
        db_status = "unhealthy"
        log.error(f"Database connection failed: {e}")

    try:
        cache_status = "healthy" if cache.ping() else "unhealthy"
        cache_info = cache.info()
        log.debug(f"Cache status: {cache_status}")
    except Exception as e:
        cache_status = "unhealthy"
        cache_info = {"error": str(e)}
        log.error(f"Cache check failed: {e}")

    return {
        "status": "ok",
        "database": db_status,
        "cache": {
            "status": cache_status,
            "type": cache_info.get('type', 'unknown'),
            "size": cache_info.get('current_size', 0),
            "maxsize": cache_info.get('maxsize', 0)
        }
    }


@router.get("/cache-stats")
def get_cache_stats():
    log.info("Cache statistics requested")
    stats = cache.get_stats()

    return {
        "cache_statistics": stats,
        "cache_info": cache.info()
    }


@router.post("/cache-clear")
def clear_cache():
    log.warning("Cache clear requested")
    cleared = cache.clear()

    return {
        "message": "Cache cleared successfully",
        "items_cleared": cleared
    }


@router.get("/metrics")
def get_metrics():
    log.info("Metrics requested")

    cache_stats = cache.get_stats()

    return {
        "requests_served": 0,
        "cache": {
            "hits": cache_stats['hits'],
            "misses": cache_stats['misses'],
            "hit_ratio": round(cache_stats['hit_ratio'] * 100, 2),
            "size": cache_stats['size'],
            "sets": cache_stats['sets'],
            "deletes": cache_stats['deletes']
        }
    }