"""Small reusable helpers: a decorator and a CSV-safety function."""
import functools
import logging
import time

log = logging.getLogger("budget")


def timed(func):
    """Decorator: log how long a function took, even if it raised."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            log.info("%s took %.2f ms", func.__name__, (time.perf_counter() - start) * 1000)

    return wrapper


def csv_safe(text: str) -> str:
    """Stop spreadsheet apps from running a cell that starts like a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text
