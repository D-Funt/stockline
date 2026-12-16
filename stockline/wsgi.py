"""Punto de entrada WSGI para el servidor de aplicaciones (gunicorn u otro)."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "stockline.settings")

application = get_wsgi_application()
