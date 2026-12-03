"""Modelos de datos SQLModel para el curso de Matemáticas con mecánica Estrellas."""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, Relationship, SQLModel

from app.servicios.fechas import ahora_colombia


class Clase(SQLModel, table=True):
    """Grupo escolar identificado por un código de 6 caracteres."""

    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(max_length=6, unique=True, index=True)

    ninos: list["Nino"] = Relationship(back_populates="clase")


class Nino(SQLModel, table=True):
    """Estudiante identificado por su alias y avatar dentro de una clase."""

    id: int | None = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")

    clase: Clase | None = Relationship(back_populates="ninos")
    intentos: list["Intento"] = Relationship(back_populates="nino")


class Actividad(SQLModel, table=True):
    """Actividad de matemáticas compuesta por preguntas de opción múltiple."""

    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = Field(default="")
    orden: int

    preguntas: list["Pregunta"] = Relationship(
        back_populates="actividad",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    intentos: list["Intento"] = Relationship(back_populates="actividad")


class Pregunta(SQLModel, table=True):
    """Pregunta de opción múltiple perteneciente a una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    enunciado: str
    opciones: list[str] = Field(sa_column=Column(JSON, nullable=False))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")

    actividad: Actividad | None = Relationship(back_populates="preguntas")


class Intento(SQLModel, table=True):
    """Registro de un intento completado por un niño en una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(
        default_factory=ahora_colombia,
        sa_column=Column(DateTime, nullable=False),
    )

    nino: Nino | None = Relationship(back_populates="intentos")
    actividad: Actividad | None = Relationship(back_populates="intentos")


class Docente(SQLModel, table=True):
    """Usuario docente con credenciales almacenadas mediante hash seguro."""

    id: int | None = Field(default=None, primary_key=True)
    usuario: str = Field(unique=True, index=True)
    hash_contrasena: str


__all__ = ["Clase", "Nino", "Actividad", "Pregunta", "Intento", "Docente"]
