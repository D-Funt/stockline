"""Identificador de petición y log de acceso."""
import contextvars
import logging
import re
import time
import uuid

REQUEST_ID_HEADER = "X-Request-ID"

# Solo se acepta el identificador que manda el cliente si tiene un formato seguro.
# Así nadie puede meter saltos de línea u otros caracteres en nuestros logs.
_VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{1,128}$")

# Valor por petición, accesible desde cualquier punto del código (y seguro con hilos).
request_id_var = contextvars.ContextVar("request_id", default="-")

access_logger = logging.getLogger("stockline.request")


class RequestIDMiddleware:
    """Asigna un identificador a cada petición, lo devuelve y registra la petición."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.headers.get(REQUEST_ID_HEADER, "")
        request_id = incoming if _VALID_REQUEST_ID.match(incoming) else uuid.uuid4().hex
        request.request_id = request_id
        token = request_id_var.set(request_id)
        start = time.monotonic()
        try:
            response = self.get_response(request)
            response[REQUEST_ID_HEADER] = request_id
            access_logger.info(
                "request completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.path,
                    "status_code": response.status_code,
                    "duration_ms": round((time.monotonic() - start) * 1000, 2),
                },
            )
            return response
        finally:
            request_id_var.reset(token)


class ExceptionsOnlyFilter(logging.Filter):
    """Filtro para "django.request": deja pasar solo los registros con excepción.

    Django registra en "django.request" cada respuesta 4xx/5xx. Si no hay excepción,
    esa línea repite lo que ya dice el log de acceso y además sale sin request_id,
    porque Django la escribe después de que termine nuestro middleware.
    Los errores no controlados sí traen la traza y se registran dentro de la petición.
    """

    def filter(self, record):
        return bool(record.exc_info)


class RequestIDFilter(logging.Filter):
    """Filtro de logging: añade `request_id` a todos los registros.

    Fuera de una petición (comandos de gestión, arranque) vale "-".
    """

    def filter(self, record):
        if not hasattr(record, "request_id"):
            record.request_id = request_id_var.get()
        return True
