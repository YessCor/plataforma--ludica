"""Rutas REST para jugar actividades y registrar intentos."""

from fastapi import APIRouter, HTTPException, status

from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica
from app.servicios.juego import (
    ActividadJuegoLectura,
    IntentoEntrada,
    IntentoLectura,
    RespuestaEntrada,
    RespuestaResultado,
)

router = APIRouter(prefix="/api", tags=["Juego"])


@router.get("/actividades/{actividad_id}/jugar", response_model=ActividadJuegoLectura)
def obtener_actividad_para_jugar(
    actividad_id: int,
    _nino: NinoDep,
    sesion: SesionDep,
):
    """Entrega la actividad con sus preguntas sin la respuesta correcta."""
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("/actividades/{actividad_id}/respuestas", response_model=RespuestaResultado)
def revisar_respuesta(
    actividad_id: int,
    datos: RespuestaEntrada,
    _nino: NinoDep,
    sesion: SesionDep,
):
    """Evalúa una respuesta del niño y devuelve retroalimentación inmediata."""
    resultado = servicio_juego.evaluar_respuesta(
        sesion,
        actividad_id,
        datos.pregunta_id,
        datos.respuesta,
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada en esta actividad.",
        )
    return resultado


@router.post("/intentos", response_model=IntentoLectura, status_code=status.HTTP_201_CREATED)
def registrar_intento(
    datos: IntentoEntrada,
    nino: NinoDep,
    sesion: SesionDep,
):
    """Registra el intento completado por el niño autenticado."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep):
    """Devuelve el progreso de la mecánica Estrellas para el niño en sesión."""
    return servicio_mecanica.progreso(sesion, nino.id)
