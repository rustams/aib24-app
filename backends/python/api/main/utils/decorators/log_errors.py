import logging
from functools import wraps
from http import HTTPStatus

from django.http import JsonResponse

logger = logging.getLogger("main.errors")


def log_errors(message: str):
    def inner(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                response = func(*args, **kwargs)
            except Exception as exc:
                logger.exception("Unhandled error in %s", message)
                return JsonResponse({"error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
            else:
                return response
        return wrapper
    return inner
