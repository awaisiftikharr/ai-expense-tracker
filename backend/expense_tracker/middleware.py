import logging
from django.http import JsonResponse

logger = logging.getLogger(__name__)


class GlobalExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception as exc:  # pragma: no cover
            logger.exception("Unhandled exception for %s", request.path)
            return JsonResponse({"detail": "Internal server error"}, status=500)
