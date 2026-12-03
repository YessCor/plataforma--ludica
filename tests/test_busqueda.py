"""Pruebas de búsqueda para el endpoint GET /api/actividades."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.db import obtener_sesion
from app.main import app


def _crear_preguntas_validas(cantidad: int = 5, prefijo: str = "Pregunta") -> list[dict]:
    """Construye preguntas válidas de prueba con 3 opciones."""
    return [
        {
            "enunciado": f"{prefijo} {indice}: ¿Cuánto es {indice} + 1?",
            "opciones": [str(indice), str(indice + 1), str(indice + 2)],
            "respuesta_correcta": str(indice + 1),
        }
        for indice in range(1, cantidad + 1)
    ]


@pytest.fixture(name="motor_prueba")
def fixture_motor_prueba():
    """Motor SQLite en memoria aislado para cada prueba."""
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
    """Cliente HTTP de FastAPI con la sesión de prueba inyectada."""

    def _obtener_sesion_prueba():
        with Session(motor_prueba) as sesion:
            yield sesion

    from app.servicios.docentes import crear_docente

    with Session(motor_prueba) as sesion:
        crear_docente(sesion, "docente", "clave-prueba")

    app.dependency_overrides[obtener_sesion] = _obtener_sesion_prueba
    cliente_prueba = TestClient(app)
    cliente_prueba.post(
        "/api/docente/ingreso",
        json={"usuario": "docente", "contrasena": "clave-prueba"},
    )
    yield cliente_prueba
    app.dependency_overrides.clear()


def _poblar_actividades(cliente: TestClient) -> None:
    """Crea un conjunto base de actividades para probar la búsqueda."""
    actividades = [
        {
            "titulo": "Sumas divertidas",
            "descripcion": "Práctica de sumas básicas",
            "orden": 1,
            "preguntas": _crear_preguntas_validas(prefijo="Suma"),
        },
        {
            "titulo": "Restas mágicas",
            "descripcion": "Práctica de restas",
            "orden": 2,
            "preguntas": _crear_preguntas_validas(prefijo="Resta"),
        },
        {
            "titulo": "Suma con estrellas",
            "descripcion": "Reto de sumas",
            "orden": 3,
            "preguntas": _crear_preguntas_validas(prefijo="Estrella"),
        },
    ]
    for datos in actividades:
        respuesta = cliente.post("/api/actividades", json=datos)
        assert respuesta.status_code == 201


def test_listar_actividades_sin_buscar_devuelve_todas(cliente: TestClient) -> None:
    """Sin el parámetro buscar, devuelve todas las actividades ordenadas."""
    _poblar_actividades(cliente)

    respuesta = cliente.get("/api/actividades")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert [item["titulo"] for item in datos] == [
        "Sumas divertidas",
        "Restas mágicas",
        "Suma con estrellas",
    ]


def test_listar_actividades_con_buscar_insensible_a_mayusculas(cliente: TestClient) -> None:
    """Filtra actividades cuyo título contiene el texto sin distinguir mayúsculas."""
    _poblar_actividades(cliente)

    respuesta = cliente.get("/api/actividades", params={"buscar": "SUMA"})

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert [item["titulo"] for item in datos] == [
        "Sumas divertidas",
        "Suma con estrellas",
    ]


def test_listar_actividades_con_buscar_sin_coincidencias(cliente: TestClient) -> None:
    """Devuelve lista vacía cuando ninguna actividad coincide con buscar."""
    _poblar_actividades(cliente)

    respuesta = cliente.get("/api/actividades", params={"buscar": "multiplicacion"})

    assert respuesta.status_code == 200
    assert respuesta.json() == []
