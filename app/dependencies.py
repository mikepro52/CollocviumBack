from fastapi import HTTPException, Request
from functools import wraps
from .logger import log
from .cache import cache


class RateLimiter:
    def __init__(self, times: int = 10, seconds: int = 60):
        self.times = times
        self.seconds = seconds
        self.cache_key_prefix = "rate_limit:"

    def __call__(self, func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            client_ip = request.client.host
            endpoint = request.url.path
            key = f"{self.cache_key_prefix}{client_ip}:{endpoint}"

            current = cache.get(key)
            if current is None:
                current = 0

            if current >= self.times:
                log.warning(f"⛔ Rate limit exceeded for {client_ip} on {endpoint} ({current}/{self.times})")
                raise HTTPException(
                    status_code=429,
                    detail=f"Too many requests. Limit: {self.times} per {self.seconds} seconds"
                )

            cache.set(key, current + 1, expire=self.seconds)

            response = await func(request, *args, **kwargs)
            response.headers["X-RateLimit-Limit"] = str(self.times)
            response.headers["X-RateLimit-Remaining"] = str(self.times - current - 1)
            response.headers["X-RateLimit-Reset"] = str(self.seconds)

            log.debug(f"Rate limit: {client_ip} -> {endpoint} ({current + 1}/{self.times})")
            return response

        return wrapper


rate_limiter_default = RateLimiter(times=100, seconds=60)
rate_limiter_auth = RateLimiter(times=5, seconds=60)