"""Settings de Stockline.

Toda la configuración que cambia entre entornos llega por variables de entorno
(ver .env.example). No hay ficheros de settings por entorno: el mismo código y la
misma imagen sirven para desarrollo y producción.
"""
from pathlib import Path

from pythonjsonlogger.core import RESERVED_ATTRS

from stockline.env import env_bool, env_int, env_list, env_str

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Seguridad --------------------------------------------------------------
SECRET_KEY = env_str("DJANGO_SECRET_KEY", required=True)
DEBUG = env_bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")

# --- Aplicaciones -----------------------------------------------------------
# Solo lo imprescindible: sin admin, sesiones ni ficheros estáticos (no hay frontend).
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "inventory",
]

MIDDLEWARE = [
    # El primero, para que el identificador de petición exista en todo lo demás.
    "stockline.middleware.RequestIDMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "stockline.urls"
WSGI_APPLICATION = "stockline.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    },
]

# --- Base de datos ----------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env_str("POSTGRES_DB", required=True),
        "USER": env_str("POSTGRES_USER", required=True),
        "PASSWORD": env_str("POSTGRES_PASSWORD", required=True),
        "HOST": env_str("POSTGRES_HOST", default="localhost"),
        "PORT": env_str("POSTGRES_PORT", default="5432"),
        # Reutiliza conexiones y comprueba que siguen vivas antes de usarlas.
        "CONN_MAX_AGE": env_int("POSTGRES_CONN_MAX_AGE", default=60),
        "CONN_HEALTH_CHECKS": True,
        # Si PostgreSQL no contesta, fallar rápido (readiness) en vez de colgarse.
        "OPTIONS": {"connect_timeout": 3},
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Internacionalización ---------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = False
USE_TZ = True

# --- API --------------------------------------------------------------------
REST_FRAMEWORK = {
    # Solo JSON: sin la interfaz HTML navegable, que necesitaría ficheros estáticos.
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    # API pública de práctica: sin autenticación por ahora.
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
    # Evita listados sin límite que crecen con la tabla.
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
}

# --- Logs -------------------------------------------------------------------
# Una línea JSON por evento, a stdout: el runtime de contenedores la recoge y la
# muestran `docker logs` y `kubectl logs`. Nada de ficheros dentro del contenedor.
#
# Campos de cada línea: timestamp (UTC), level, logger, message y request_id.
# El log de acceso (logger "stockline.request") añade method, path, status_code
# y duration_ms. Las excepciones añaden exc_info con la traza.
LOG_LEVEL = env_str("LOG_LEVEL", default="INFO").upper()

LOGGING = {
    "version": 1,
    # No silenciar los loggers que ya existen (Django, psycopg...).
    "disable_existing_loggers": False,
    "filters": {
        "request_id": {"()": "stockline.middleware.RequestIDFilter"},
        "exceptions_only": {"()": "stockline.middleware.ExceptionsOnlyFilter"},
    },
    "formatters": {
        "json": {
            "()": "pythonjsonlogger.json.JsonFormatter",
            "fmt": "%(levelname)s %(name)s %(message)s %(request_id)s",
            "rename_fields": {"levelname": "level", "name": "logger"},
            "timestamp": True,
            # Django adjunta el objeto de la petición a algunos registros: no aporta
            # nada en JSON (sale como "<WSGIRequest ...>") y podría arrastrar datos.
            "reserved_attrs": [*RESERVED_ATTRS, "request"],
        },
    },
    "handlers": {
        "stdout": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "json",
            "filters": ["request_id"],
        },
        # Descarta registros. Sin handler, Python los sacaría igualmente por stderr.
        "discard": {"class": "logging.NullHandler"},
    },
    # Todo sale por un único handler: el del logger raíz.
    "root": {"handlers": ["stdout"], "level": LOG_LEVEL},
    "loggers": {
        # Quita los handlers por defecto de Django (consola en texto y correo a
        # ADMINS) para no duplicar líneas ni mezclar formatos.
        "django": {"handlers": [], "level": LOG_LEVEL, "propagate": True},
        # El log de acceso ya registra cada respuesta; de Django solo interesan los
        # errores no controlados, que traen la traza de la excepción.
        "django.request": {
            "handlers": [],
            "level": "ERROR",
            "filters": ["exceptions_only"],
            "propagate": True,
        },
        # Log de acceso de `runserver` (solo desarrollo): duplicaría el nuestro.
        "django.server": {"handlers": ["discard"], "propagate": False},
    },
}
