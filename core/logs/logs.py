import logging
from django.http import HttpRequest
request_id_key = "HTTP_X_REQUEST_ID"

def get_request_id(request: HttpRequest) -> str:
    return request.META.get(request_id_key, "") if request is not None else ""


def log_info(message: str, request: HttpRequest = None, args: list = None):
    if args is None:
        args = []
    logger = logging.getLogger("api_logging")
    args.insert(0, get_request_id(request))
    message = "[%s] " + message
    logger.info(message, *args)


def log_warning(message: str, request: HttpRequest = None, args: list = None):
    if args is None:
        args = []
    logger = logging.getLogger("api_logging")
    args.insert(0, get_request_id(request))
    message = "[%s] " + message
    logger.warning(message, *args)


def log_error(message: str, request: HttpRequest = None, args: list = None):
    if args is None:
        args = []
    logger = logging.getLogger("api_logging")
    args.insert(0, get_request_id(request))
    message = "[%s] " + message
    logger.error(message, *args)
