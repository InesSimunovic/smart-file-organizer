"""
Exception logging decorator.

This module provides a decorator factory for logging
exceptions to a file with timestamps.
"""

from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def log_exceptions(
    log_path: Path,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator factory that logs exceptions to a file.

    Args:
        log_path: Path to the log file.

    Returns:
        A decorator that catches and logs exceptions
        while re-raising them.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        """Wrap function to catch and log exceptions."""

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            """Execute function and log any exceptions."""
            try:
                return func(*args, **kwargs)
            except Exception as exc:
                timestamp: str = datetime.now().isoformat()
                func_name: str = func.__name__
                exc_repr: str = repr(exc)
                message: str = f"{timestamp} | {func_name} | {exc_repr}\n"

                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(message)

                raise

        return wrapper

    return decorator
