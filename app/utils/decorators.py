from functools import wraps
from app.utils.logger import logger
from app.utils.exceptions import PlannerError


def capture_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except PlannerError:
            raise
        except Exception as error:
            logger.exception("Unhandled error in %s", func.__name__)
            raise PlannerError("Internal planner error") from error

    return wrapper
