"""Endpoints de salud para las probes de Kubernetes y los healthchecks."""
import logging

from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

logger = logging.getLogger(__name__)


@require_GET
def live(request):
    """Liveness: el proceso responde. No toca dependencias externas.

    Si comprobara la base de datos, una caída de PostgreSQL haría que Kubernetes
    reiniciara todos los Pods de la API, que no tienen la culpa.
    """
    return JsonResponse({"status": "ok"})


@require_GET
def ready(request):
    """Readiness: la app puede atender peticiones porque llega a la base de datos."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        logger.warning("readiness check failed: database unavailable", exc_info=True)
        return JsonResponse(
            {"status": "unavailable", "checks": {"database": "error"}}, status=503
        )
    return JsonResponse({"status": "ok", "checks": {"database": "ok"}})
