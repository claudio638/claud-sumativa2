"""
clientes/middleware.py
SecurityHeadersMiddleware: agrega CSP, X-Content-Type-Options, etc.
RateLimitMiddleware: limita 20 POST/min por IP.
"""
import logging
import time
from collections import defaultdict
from threading import Lock
from django.http import HttpResponseForbidden

logger = logging.getLogger("clientes.security")

_rate_store: dict = defaultdict(list)
_rate_lock  = Lock()
MAX_REQUESTS = 20
WINDOW_SECS  = 60


class SecurityHeadersMiddleware:
    """Agrega headers HTTP de seguridad a todas las respuestas."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        csp = (
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net; "
            "style-src 'self' https://cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none';"
        )
        response["Content-Security-Policy"] = csp
        response["X-Content-Type-Options"]   = "nosniff"
        response["Referrer-Policy"]          = "strict-origin-when-cross-origin"
        response["Permissions-Policy"]       = "geolocation=(), microphone=(), camera=()"
        return response


class RateLimitMiddleware:
    """20 POST/min por IP. Bloquea si supera el límite."""

    def __init__(self, get_response):
        self.get_response = get_response

    def _get_ip(self, request) -> str:
        x_fwd = request.META.get("HTTP_X_FORWARDED_FOR")
        return x_fwd.split(",")[0].strip() if x_fwd else request.META.get("REMOTE_ADDR", "unknown")

    def __call__(self, request):
        if request.method == "POST" and not request.path.startswith("/admin/"):
            ip  = self._get_ip(request)
            now = time.time()
            with _rate_lock:
                _rate_store[ip] = [t for t in _rate_store[ip] if now - t < WINDOW_SECS]
                if len(_rate_store[ip]) >= MAX_REQUESTS:
                    logger.warning("Rate limit excedido | IP: %s | path: %s", ip, request.path)
                    return HttpResponseForbidden("Demasiadas solicitudes. Intenta en unos minutos.")
                _rate_store[ip].append(now)
        return self.get_response(request)
