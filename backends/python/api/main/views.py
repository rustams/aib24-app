from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.clickjacking import xframe_options_exempt

from .utils.decorators import auth_required, log_errors, collect_request_data
from .utils import AuthorizedRequest
from .models import ApplicationInstallation

from config import load_config
import logging

__all__ = [
    "root",
    "health",
    "get_enum",
    "get_list",
    "install",
    "get_token",
    "client_log",
]

config = load_config()
client_logger = logging.getLogger("main.client")


@xframe_options_exempt
@require_GET
@log_errors("root")
@auth_required
def root(request: AuthorizedRequest):
    return JsonResponse({"message": "Python Backend is running"})


@xframe_options_exempt
@require_GET
@log_errors("health")
@auth_required
def health(request: AuthorizedRequest):
    return JsonResponse({
        "status": "healthy",
        "backend": "python",
        "timestamp": timezone.now().timestamp(),
    })


@xframe_options_exempt
@require_GET
@log_errors("get_enum")
@auth_required
def get_enum(request: AuthorizedRequest):
    options = ["option 1", "option 2", "option 3"]
    return JsonResponse(options, safe=False)


@xframe_options_exempt
@require_GET
@log_errors("get_list")
@auth_required
def get_list(request: AuthorizedRequest):
    elements = ["element 1", "element 2", "element 3"]
    return JsonResponse(elements, safe=False)


@xframe_options_exempt
@csrf_exempt
@require_POST
@log_errors("install")
@auth_required
def install(request: AuthorizedRequest):
    bitrix24_account = request.bitrix24_account

    ApplicationInstallation.objects.update_or_create(
        bitrix_24_account=bitrix24_account,
        defaults={
            "status": bitrix24_account.status,
            "portal_license_family": "",
            "application_token": bitrix24_account.application_token,
        },
    )

    return JsonResponse({"message": "Installation successful"})


@xframe_options_exempt
@csrf_exempt
@require_POST
@log_errors("get_token")
@auth_required
def get_token(request: AuthorizedRequest):
    return JsonResponse({"token": request.bitrix24_account.create_jwt_token()})


@xframe_options_exempt
@csrf_exempt
@require_POST
@log_errors("client_log")
@collect_request_data
def client_log(request):
    data = getattr(request, "data", {}) or {}
    level = str(data.get("level", "error")).lower()
    message = str(data.get("message", "frontend client error"))[:500]
    extra = {
        "source": "frontend",
        "event_type": data.get("event_type", "ui_error"),
        "url": data.get("url"),
        "user_agent": data.get("user_agent"),
        "stack": data.get("stack"),
        "meta": data.get("meta"),
        "request_id": data.get("request_id") or getattr(request, "request_id", "-"),
    }

    log_fn = client_logger.error
    if level == "warn":
        log_fn = client_logger.warning
    elif level == "info":
        log_fn = client_logger.info

    log_fn(message, extra=extra)
    return JsonResponse({"ok": True})
