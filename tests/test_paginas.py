"""Pruebas de las páginas HTML de la aplicación."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Pregunta


@pytest.fixture(name="motor_prueba")
def fixture_motor_prueba():
    """Motor SQLite en memoria aislado para las pruebas de páginas."""
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(motor)
    yield motor
    SQLModel.metadata.drop_all(motor)


@pytest.fixture(name="sesion")
def fixture_sesion(motor_prueba):
    """Sesión de base de datos ligada al motor de prueba."""
    with Session(motor_prueba) as sesion:
        yield sesion


@pytest.fixture(name="cliente")
def fixture_cliente(motor_prueba):
    """Cliente de pruebas FastAPI con la sesión apuntando a la BD en memoria."""

    def _obtener_sesion_prueba():
        with Session(motor_prueba) as sesion:
            yield sesion

    app.dependency_overrides[obtener_sesion] = _obtener_sesion_prueba
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_pagina_actividades_muestra_actividad_creada(cliente: TestClient, sesion: Session):
    actividad = Actividad(
        titulo="Fracciones con estrellas",
        descripcion="Practica mitades y cuartos.",
        orden=1,
    )
    sesion.add(actividad)
    sesion.flush()
    sesion.add(
        Pregunta(
            enunciado="¿Cuánto es la mitad de 8?",
            opciones=["2", "4", "6"],
            respuesta_correcta="4",
            actividad_id=actividad.id,
        )
    )
    sesion.commit()

    respuesta = cliente.get("/actividades")

    assert respuesta.status_code == 200
    assert "Fracciones con estrellas" in respuesta.text
    assert "Practica mitades y cuartos." in respuesta.text
    assert "1 preguntas" in respuesta.text or "1 pregunta" in respuesta.text
