"""Configuración del motor de base de datos, creación de tablas y sesiones."""

import os
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

import app.modelos  # noqa: F401  # Registra las tablas en SQLModel.metadata

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./plataforma.db")

_argumentos_conexion = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

motor = create_engine(DATABASE_URL, connect_args=_argumentos_conexion)


def crear_tablas() -> None:
    """Crea todas las tablas definidas en los modelos SQLModel."""
    SQLModel.metadata.create_all(motor)


def obtener_sesion() -> Generator[Session, None, None]:
    """Entrega una sesión de base de datos por petición."""
    with Session(motor) as sesion:
        yield sesion
