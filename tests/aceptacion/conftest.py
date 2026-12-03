"""Configuración compartida de las pruebas de aceptación (versión del taller 9).

Cada prueba usa una base de datos nueva en memoria, sin tocar plataforma.db.
Este archivo no se modifica.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app

USUARIO_DOCENTE = "docente"
CONTRASENA_DOCENTE = "clave-de-prueba-123"


@pytest.fixture
def sesion():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)
    with Session(motor) as sesion:
        yield sesion


@pytest.fixture
def cliente(sesion):
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def clase(sesion):
    """Una clase con dos niños y una actividad de 5 preguntas."""
    from app.modelos import Actividad, Clase, Nino, Pregunta

    clase = Clase(nombre="Clase de prueba", codigo="ABC123")
    sesion.add(clase)
    sesion.flush()
    sesion.add(Nino(alias="Colibrí", avatar="colibri", clase_id=clase.id))
    sesion.add(Nino(alias="Tortuga", avatar="tortuga", clase_id=clase.id))
    actividad = Actividad(titulo="Actividad de prueba", orden=1)
    sesion.add(actividad)
    sesion.flush()
    for numero in range(1, 6):
        sesion.add(
            Pregunta(
                enunciado=f"Pregunta {numero}",
                opciones=["A", "B", "C"],
                respuesta_correcta="B",
                actividad_id=actividad.id,
            )
        )
    sesion.commit()
    return clase


@pytest.fixture
def cliente_nino(cliente, sesion, clase):
    """Cliente con un niño que ya entró a la plataforma."""
    from sqlmodel import select

    from app.modelos import Nino

    nino = sesion.exec(select(Nino).where(Nino.alias == "Colibrí")).one()
    respuesta = cliente.post(
        "/api/ingreso", json={"codigo": "ABC123", "nino_id": nino.id, "avatar": "rana"}
    )
    assert respuesta.status_code == 200
    return cliente


@pytest.fixture
def cliente_docente(cliente, sesion):
    """Cliente con el docente autenticado."""
    from app.servicios.docentes import crear_docente

    crear_docente(sesion, USUARIO_DOCENTE, CONTRASENA_DOCENTE)
    respuesta = cliente.post(
        "/api/docente/ingreso",
        json={"usuario": USUARIO_DOCENTE, "contrasena": CONTRASENA_DOCENTE},
    )
    assert respuesta.status_code == 200
    return cliente
