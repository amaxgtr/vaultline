"""
Vaultline Retry Utilities
Exponential backoff and jitter for resilient external calls.

Owner: platform-team
Churn: LOW
"""

import random
import time
import logging
from functools import wraps
from typing import Tuple, Type

logger = logging.getLogger(__name__)


def exponential_backoff(attempt: int, base: float = 0.5, max_wait: float = 30.0) -> float:
    """
    Calculate wait time with full jitter.
    attempt=0 → ~0.25-0.5s, attempt=1 → ~0.5-1s, etc.
    """
    wait = min(base * (2 ** attempt), max_wait)
    return random.uniform(0, wait)


def retry(
    exceptions: Tuple[Type[Exception], ...],
    max_attempts: int = 3,
    base_delay: float = 0.5,
):
    """
    Decorator for automatic retry with exponential backoff.

    Usage:
        @retry(exceptions=(GatewayTimeoutError,), max_attempts=3)
        def call_gateway():
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts - 1:
                        raise
                    wait = exponential_backoff(attempt, base_delay)
                    logger.warning(
                        f"Attempt {attempt+1}/{max_attempts} failed: {e}. "
                        f"Retrying in {wait:.2f}s"
                    )
                    time.sleep(wait)
        return wrapper
    return decorator
