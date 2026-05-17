import asyncio
from functools import wraps
from typing import Callable, Type


def retry_async(
    retries: int = 3,
    delay: float = 1.0,
    exceptions: tuple[Type[BaseException], ...] = (Exception,),
):
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(retries):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_error = exc
                    if attempt == retries - 1:
                        raise
                    await asyncio.sleep(delay * (attempt + 1))
            raise last_error

        return wrapper

    return decorator
