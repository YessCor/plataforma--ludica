"""Utilidades de fecha y hora en zona horaria de Colombia (UTC-5)."""

from datetime import date, datetime, timedelta, timezone

ZONA_COLOMBIA = timezone(timedelta(hours=-5))


def ahora_colombia() -> datetime:
    """Devuelve la fecha y hora actual de Colombia sin zona horaria."""
    return datetime.now(ZONA_COLOMBIA).replace(tzinfo=None)


def hoy_colombia() -> date:
    """Devuelve la fecha actual de Colombia."""
    return ahora_colombia().date()
