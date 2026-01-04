import time
from fastapi import Request
from .logger import log


async def log_requests_middleware(request: Request, call_next):
    start_time = time.time()

    log.info(f"→ {request.method} {request.url.path} from {request.client.host}")

    try:
        response = await call_next(request)
        process_time = time.time() - start_time

        log.info(f"← {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")

        response.headers["X-Process-Time"] = str(process_time)

        return response
    except Exception as e:
        process_time = time.time() - start_time
        log.error(f"✗ {request.method} {request.url.path} - Error: {str(e)} - Time: {process_time:.3f}s")
        raise