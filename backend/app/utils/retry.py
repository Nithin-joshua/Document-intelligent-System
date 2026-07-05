import time
import asyncio
import logging
from functools import wraps
import httpx

logger = logging.getLogger("ap_automation.retry")


def _describe_exception(exc: Exception) -> str:
    """Render exceptions with enough context to debug transient API failures."""
    parts = [exc.__class__.__name__]

    message = str(exc).strip()
    if message:
        parts.append(message)

    request = getattr(exc, "request", None)
    if request is not None:
        parts.append(f"{request.method} {request.url}")

    response = getattr(exc, "response", None)
    if response is not None:
        parts.append(f"status={response.status_code}")
        try:
            body = response.text.strip()
        except Exception:
            body = ""
        if body:
            compact_body = " ".join(body.split())
            parts.append(f"body={compact_body[:300]}")

    return " | ".join(parts)

def retry_async(retries: int = 3, delay: float = 1.0, backoff: float = 2.0, exceptions=(httpx.HTTPError, Exception)):
    """
    Decorator to retry asynchronous functions using exponential backoff.
    Specifies special early-exit exceptions for non-transient HTTP status errors.
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            m_delay = delay
            for attempt in range(1, retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    # If it's a status error, fail fast for bad requests, unauthorized, etc., except rate limits
                    if isinstance(e, httpx.HTTPStatusError):
                        status_code = e.response.status_code
                        if status_code >= 400 and status_code < 500 and status_code != 429:
                            logger.error(
                                "Non-transient HTTP error %s. Aborting retries. %s",
                                status_code,
                                _describe_exception(e),
                            )
                            raise e
                    
                    if attempt == retries:
                        logger.error(
                            "Failed after %s attempts. Final error: %s",
                            retries,
                            _describe_exception(e),
                        )
                        raise e
                    
                    logger.warning(
                        "Attempt %s failed: %s. Retrying in %.2f seconds...",
                        attempt,
                        _describe_exception(e),
                        m_delay,
                    )
                    await asyncio.sleep(m_delay)
                    m_delay *= backoff
            return await func(*args, **kwargs)
        return wrapper
    return decorator
