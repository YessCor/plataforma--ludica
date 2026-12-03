"""Regla de negocio de la mecánica Estrellas."""

from sqlmodel import Session, select

from app.modelos import Intento

UMBRAL_TRES_ESTRELLAS = 100
UMBRAL_DOS_ESTRELLAS = 70


def estrellas_por_intento(aciertos: int, total: int) -> int:
    """Calcula las estrellas ganadas (1 a 3) según el porcentaje de aciertos."""
    if total <= 0:
        return 1
    porcentaje = (aciertos * 100) / total
    if porcentaje >= UMBRAL_TRES_ESTRELLAS:
        return 3
    if porcentaje >= UMBRAL_DOS_ESTRELLAS:
        return 2
    return 1


def estrellas_por_actividad(sesion: Session, nino_id: int) -> dict[int, int]:
    """Devuelve el mejor resultado en estrellas por cada actividad jugada."""
    intentos = sesion.exec(
        select(Intento).where(Intento.nino_id == nino_id)
    ).all()
    mejores: dict[int, int] = {}
    for intento in intentos:
        estrellas = estrellas_por_intento(intento.aciertos, intento.total)
        anterior = mejores.get(intento.actividad_id, 0)
        if estrellas > anterior:
            mejores[intento.actividad_id] = estrellas
    return mejores


def total_estrellas(sesion: Session, nino_id: int) -> int:
    """Suma las mejores estrellas obtenidas por el niño en cada actividad."""
    return sum(estrellas_por_actividad(sesion, nino_id).values())


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Hook ejecutado tras guardar un intento; en Estrellas no requiere acción."""
    _ = (sesion, nino_id)


def progreso(sesion: Session, nino_id: int) -> dict:
    """Devuelve el estado de progreso en estrellas para el niño."""
    mejores = estrellas_por_actividad(sesion, nino_id)
    return {
        "estrellas": {str(actividad_id): valor for actividad_id, valor in mejores.items()},
        "total": sum(mejores.values()),
    }
