import os
from pathlib import Path

# ─── BASE ─────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent

# ─── SEGURIDAD ────────────────────────────────────────────────────────────────
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "clave-local-insegura-solo-desarrollo")
DEBUG      = os.environ.get("DJANGO_DEBUG", "True") == "True"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

# ─── APLICACIONES ─────────────────────────────────────────────────────────────
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "clientes",
]

# ─── MIDDLEWARE ───────────────────────────────────────────────────────────────
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "clientes.middleware.SecurityHeadersMiddleware",
    "clientes.middleware.RateLimitMiddleware",
]

ROOT_URLCONF = "mi_proyecto.urls"

# ─── TEMPLATES ────────────────────────────────────────────────────────────────
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
            "autoescape": True,  # protección XSS automática en todos los templates
        },
    },
]

WSGI_APPLICATION = "mi_proyecto.wsgi.application"

# ─── BASE DE DATOS ─────────────────────────────────────────────────────────────
# PostgreSQL en Oracle Cloud vía túnel SSH (Bastion Host)
# En el EC2 declarar:
#   export DB_HOST=127.0.0.1   (apunta al túnel local)
#   export DB_PORT=5433         (puerto del túnel SSH)
DATABASES = {
    "default": {
        "ENGINE":   "django.db.backends.postgresql",
        "NAME":     os.environ.get("DB_NAME"),
        "USER":     os.environ.get("DB_USER"),
        "PASSWORD": os.environ.get("DB_PASSWORD"),
        "HOST":     os.environ.get("DB_HOST", "127.0.0.1"),
        "PORT":     os.environ.get("DB_PORT", "5432"),
        "OPTIONS": {
            "sslmode":         "require",   # cifra la conexión al pasar por internet
            "connect_timeout": 10,          # aborta si Oracle no responde en 10s
        },
        "CONN_MAX_AGE": 60,                 # reutiliza conexiones 60s (reduce latencia multicloud)
    }
}

# ─── VALIDACIÓN DE CONTRASEÑAS ─────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ─── INTERNACIONALIZACIÓN ─────────────────────────────────────────────────────
LANGUAGE_CODE = "es-cl"
TIME_ZONE     = "America/Santiago"
USE_I18N = True
USE_TZ   = True

# ─── ARCHIVOS ESTÁTICOS Y MEDIA ───────────────────────────────────────────────
STATIC_URL      = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT     = BASE_DIR / "staticfiles"
MEDIA_URL  = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ─── MENSAJES (Bootstrap alert tags) ──────────────────────────────────────────
from django.contrib.messages import constants as message_constants  # noqa
MESSAGE_TAGS = {
    message_constants.DEBUG:   "secondary",
    message_constants.INFO:    "info",
    message_constants.SUCCESS: "success",
    message_constants.WARNING: "warning",
    message_constants.ERROR:   "danger",
}

# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE DE SEGURIDAD
# ═══════════════════════════════════════════════════════════════════════════════

# Cookies
SESSION_COOKIE_HTTPONLY  = True
SESSION_COOKIE_SAMESITE  = "Lax"
SESSION_COOKIE_SECURE    = not DEBUG
CSRF_COOKIE_SAMESITE     = "Lax"
CSRF_COOKIE_SECURE       = not DEBUG

# Anti-Clickjacking
X_FRAME_OPTIONS = "DENY"

# HSTS (fuerza HTTPS en producción)
SECURE_HSTS_SECONDS            = 0 if DEBUG else 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD            = not DEBUG
SECURE_SSL_REDIRECT            = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF    = True

# ─── LOGGING de seguridad ──────────────────────────────────────────────────────
_log_dir = BASE_DIR / "logs"
_log_dir.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "security_file": {
            "level": "WARNING",
            "class": "logging.FileHandler",
            "filename": str(_log_dir / "security.log"),
            "formatter": "verbose",
        },
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "loggers": {
        "django.security":  {"handlers": ["security_file", "console"], "level": "WARNING", "propagate": False},
        "clientes.security": {"handlers": ["security_file", "console"], "level": "WARNING", "propagate": False},
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
