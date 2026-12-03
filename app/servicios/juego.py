"""Lógica de negocio para jugar actividades y registrar intentos."""

from datetime import datetime

from pydantic import BaseModel, Field, model_validator
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.modelos import Actividad, Intento, Pregunta
from app.servicios.fechas import ahora_colombia


class PreguntaJuegoLectura(BaseModel):
    """Pregunta entregada al navegador sin la respuesta correcta."""

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJuegoLectura(BaseModel):
    """Actividad lista para jugarse sin exponer respuestas correctas."""

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJuegoLectura]


class RespuestaEntrada(BaseModel):
    """Respuesta enviada por el niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class RespuestaResultado(BaseModel):
    """Retroalimentación inmediata calculada por el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoEntrada(BaseModel):
    """Datos del intento completado enviados por el navegador."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos_no_superan_total(self) -> "IntentoEntrada":
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden ser mayores que el total.")
        return self


class IntentoLectura(BaseModel):
    """Representación del intento guardado con su porcentaje."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime


def obtener_actividad_para_jugar(
    sesion: Session,
    actividad_id: int,
) -> ActividadJuegoLectura | None:
    """Devuelve la actividad y sus preguntas ordenadas sin respuesta correcta."""
    consulta = (
        select(Actividad)
        .where(Actividad.id == actividad_id)
        .options(selectinload(Actividad.preguntas))
    )
    actividad = sesion.exec(consulta).first()
    if actividad is None:
        return None
    preguntas_ordenadas = sorted(actividad.preguntas, key=lambda p: p.id or 0)
    return ActividadJuegoLectura(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[
            PreguntaJuegoLectura(
                id=pregunta.id,
                enunciado=pregunta.enunciado,
                opciones=list(pregunta.opciones),
            )
            for pregunta in preguntas_ordenadas
        ],
    )


def evaluar_respuesta(
    sesion: Session,
    actividad_id: int,
    pregunta_id: int,
    respuesta: str,
) -> RespuestaResultado | None:
    """Verifica si la respuesta es correcta para una pregunta de la actividad."""
    pregunta = sesion.get(Pregunta, pregunta_id)
    if pregunta is None or pregunta.actividad_id != actividad_id:
        return None
    return RespuestaResultado(
        correcta=respuesta == pregunta.respuesta_correcta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def registrar_intento(
    sesion: Session,
    nino_id: int,
    datos: IntentoEntrada,
) -> IntentoLectura | None:
    """Guarda el intento del niño con fecha de Colombia y devuelve su resumen."""
    actividad = sesion.get(Actividad, datos.actividad_id)
    if actividad is None:
        return None
    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    porcentaje = round(intento.aciertos * 100 / intento.total)
    return IntentoLectura(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=porcentaje,
        fecha=intento.fecha,
    )
