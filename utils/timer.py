import time
import functools
import inspect


def timeit(label=None):
    """Decorator to measure execution time for sync or async functions."""

    def decorator(func):
        if inspect.iscoroutinefunction(func):

            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                start = time.perf_counter()
                try:
                    return await func(*args, **kwargs)
                finally:
                    elapsed = time.perf_counter() - start
                    print(
                        f"⏱️ {label or func.__name__} executed in {elapsed:.4f} seconds"
                    )

            return async_wrapper

        else:

            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                start = time.perf_counter()
                try:
                    return func(*args, **kwargs)
                finally:
                    elapsed = time.perf_counter() - start
                    print(
                        f"⏱️ {label or func.__name__} executed in {elapsed:.4f} seconds"
                    )

            return sync_wrapper

    return decorator
