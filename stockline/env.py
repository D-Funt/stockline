"""Lectura de la configuración desde variables de entorno (12-factor)."""
import os

from django.core.exceptions import ImproperlyConfigured

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off", ""}


def env_str(name, default=None, *, required=False):
    """Devuelve la variable `name`. Si es obligatoria y falta, la app no arranca."""
    value = os.environ.get(name)
    if value is None or value == "":
        if required:
            raise ImproperlyConfigured(f"Falta la variable de entorno obligatoria {name}")
        return default
    return value


def env_bool(name, default=False):
    """Interpreta true/false, 1/0, yes/no, on/off. Cualquier otro valor es un error."""
    value = os.environ.get(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in _TRUE:
        return True
    if normalized in _FALSE:
        return False
    raise ImproperlyConfigured(f"{name} debe ser true o false, no {value!r}")


def env_list(name, default=None):
    """Lista separada por comas, sin espacios ni elementos vacíos."""
    value = os.environ.get(name)
    if value is None:
        return list(default or [])
    return [item.strip() for item in value.split(",") if item.strip()]


def env_int(name, default):
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        raise ImproperlyConfigured(f"{name} debe ser un número entero, no {value!r}") from None
