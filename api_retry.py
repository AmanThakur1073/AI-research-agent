import time

import httpx
from google.genai import errors
from run_metrics import track_call, count_retry


def retry_call(operation, is_retryable, max_attempts=3, provider="api"):
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive.")

    for attempt in range(max_attempts):
        try:
            with track_call(provider):
                return operation()
        except Exception as error:
            if attempt == max_attempts - 1 or not is_retryable(error):
                raise
            count_retry(provider)
            delay = 2 ** (attempt + 1)
            print(f"Temporary API failure. Retrying in {delay}s...")
            time.sleep(delay)


def is_temporary_gemini_error(error):
    return (
        isinstance(error, httpx.TimeoutException)
        or isinstance(error, errors.APIError)
        and error.code in (429, 500, 502, 503, 504)
    )


def retry_gemini_call(operation, **kwargs):
    return retry_call(
        lambda: operation(**kwargs),
        is_temporary_gemini_error,
        provider="gemini",
    )
