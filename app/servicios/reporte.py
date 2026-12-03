"""Lógica de negocio para el reporte de progreso del docente."""

from pydantic import BaseModel
from sqlmodel import Session, select

from app.modelos import Intento, Nino


class FilaReporte(BaseModel):
    """Resumen de progreso de un niño para el reporte del docente."""

    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int


def obtener_reporte(sesion: Session, alias: str | None = None) -> list[FilaReporte]:
    """Calcula el progreso de cada niño ordenado por alias, con filtro opcional."""
    ninos = list(sesion.exec(select(Nino).order_by(Nino.alias)).all())
    if alias is not None and alias.strip():
        filtro = alias.strip().lower()
        ninos = [nino for nino in ninos if filtro in nino.alias.lower()]

    filas: list[FilaReporte] = []
    for nino in ninos:
        intentos = list(
            sesion.exec(select(Intento).where(Intento.nino_id == nino.id)).all()
        )
        actividades_completadas = len({intento.actividad_id for intento in intentos})
        tiempo_juego_segundos = sum(intento.duracion_segundos for intento in intentos)
        filas.append(
            FilaReporte(
                nino_id=nino.id,
                alias=nino.alias,
                avatar=nino.avatar,
                intentos=len(intentos),
                actividades_completadas=actividades_completadas,
                tiempo_juego_segundos=tiempo_juego_segundos,
            )
        )
    return filas
