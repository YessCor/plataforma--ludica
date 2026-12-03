"""Reglas de negocio y esquemas de validación para las actividades."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, delete, select

from app.modelos import Actividad, Pregunta


class PreguntaEntrada(BaseModel):
    """Esquema de entrada y validación para una pregunta de opción múltiple."""

    enunciado: str
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @field_validator("enunciado", "respuesta_correcta")
    @classmethod
    def validar_texto_no_vacio(cls, valor: str) -> str:
        texto = valor.strip()
        if not texto:
            raise ValueError("El campo no puede estar vacío.")
        return texto

    @field_validator("opciones")
    @classmethod
    def validar_opciones_no_vacias(cls, opciones: list[str]) -> list[str]:
        limpias = [opcion.strip() for opcion in opciones]
        if any(not opcion for opcion in limpias):
            raise ValueError("Ninguna opción puede estar vacía.")
        return limpias

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaEntrada":
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class ActividadEntrada(BaseModel):
    """Esquema de entrada y validación para crear o actualizar una actividad."""

    titulo: str
    descripcion: str = ""
    orden: int
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, valor: str) -> str:
        titulo = valor.strip()
        if not titulo:
            raise ValueError("El título no puede estar vacío.")
        return titulo


class PreguntaLectura(BaseModel):
    """Esquema de salida para una pregunta."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str
    actividad_id: int


class ActividadLectura(BaseModel):
    """Esquema de salida para una actividad con sus preguntas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaLectura]


def _registrar_preguntas(
    sesion: Session,
    actividad_id: int,
    preguntas: list[PreguntaEntrada],
) -> None:
    """Agrega las preguntas de entrada asociadas a una actividad."""
    for datos_pregunta in preguntas:
        sesion.add(
            Pregunta(
                enunciado=datos_pregunta.enunciado,
                opciones=list(datos_pregunta.opciones),
                respuesta_correcta=datos_pregunta.respuesta_correcta,
                actividad_id=actividad_id,
            )
        )


def listar_actividades(
    sesion: Session,
    buscar: str | None = None,
) -> list[Actividad]:
    """Devuelve todas las actividades ordenadas por `orden`, con filtro opcional."""
    consulta = select(Actividad).options(selectinload(Actividad.preguntas))
    if buscar is not None and buscar.strip():
        consulta = consulta.where(col(Actividad.titulo).ilike(f"%{buscar.strip()}%"))
    consulta = consulta.order_by(Actividad.orden, Actividad.id)
    return list(sesion.exec(consulta).all())


def obtener_actividad(sesion: Session, actividad_id: int) -> Actividad | None:
    """Busca una actividad por su id, incluyendo sus preguntas."""
    consulta = (
        select(Actividad)
        .where(Actividad.id == actividad_id)
        .options(selectinload(Actividad.preguntas))
    )
    return sesion.exec(consulta).first()


def crear_actividad(sesion: Session, datos: ActividadEntrada) -> Actividad:
    """Crea una actividad nueva junto con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()

    _registrar_preguntas(sesion, actividad.id, datos.preguntas)
    sesion.commit()
    return obtener_actividad(sesion, actividad.id)


def actualizar_actividad(
    sesion: Session,
    actividad_id: int,
    datos: ActividadEntrada,
) -> Actividad | None:
    """Reemplaza título, descripción, orden y preguntas de una actividad existente."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden

    sesion.exec(delete(Pregunta).where(Pregunta.actividad_id == actividad_id))
    _registrar_preguntas(sesion, actividad_id, datos.preguntas)

    sesion.add(actividad)
    sesion.commit()
    sesion.expire(actividad)
    return obtener_actividad(sesion, actividad_id)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y sus preguntas. Devuelve False si no existe."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    sesion.delete(actividad)
    sesion.commit()
    return True
