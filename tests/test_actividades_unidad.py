"""Pruebas de unidad e integración para modelos, carga inicial y CRUD de actividades."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

import app.main as modulo_main
from app.datos_iniciales import cargar_datos_iniciales
from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Clase, Nino, Pregunta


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
    """Cliente de pruebas FastAPI con la sesión apuntando a la BD en memoria."""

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


def test_cargar_datos_iniciales_es_idempotente(sesion: Session):
    cargar_datos_iniciales(sesion)
    cargar_datos_iniciales(sesion)

    clases = sesion.exec(select(Clase)).all()
    ninos = sesion.exec(select(Nino)).all()
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    preguntas = sesion.exec(select(Pregunta)).all()

    assert len(clases) == 1
    assert len(clases[0].codigo) == 6
    assert len(ninos) == 3
    assert len(actividades) == 3
    assert len(preguntas) == 15

    for actividad in actividades:
        assert len(actividad.preguntas) == 5
        for pregunta in actividad.preguntas:
            assert 3 <= len(pregunta.opciones) <= 4
            assert pregunta.respuesta_correcta in pregunta.opciones


def test_crud_actividades_completo(cliente: TestClient, sesion: Session):
    # Crear dos actividades en orden inverso para verificar ordenamiento al listar
    payload_2 = {
        "titulo": "Multiplicaciones divertidas",
        "descripcion": "Tablas del 2 al 5",
        "orden": 2,
        "preguntas": _crear_preguntas_validas(5, "Multi"),
    }
    payload_1 = {
        "titulo": "Sumas iniciales",
        "descripcion": "Sumas hasta 20",
        "orden": 1,
        "preguntas": _crear_preguntas_validas(5, "Suma"),
    }

    resp_2 = cliente.post("/api/actividades", json=payload_2)
    resp_1 = cliente.post("/api/actividades", json=payload_1)

    assert resp_2.status_code == 201
    assert resp_1.status_code == 201
    creada_1 = resp_1.json()
    creada_2 = resp_2.json()
    assert isinstance(creada_1["id"], int)
    assert all(isinstance(p["id"], int) for p in creada_1["preguntas"])

    # Listar ordenadas por campo orden
    resp_lista = cliente.get("/api/actividades")
    assert resp_lista.status_code == 200
    lista = resp_lista.json()
    assert [a["titulo"] for a in lista] == [
        "Sumas iniciales",
        "Multiplicaciones divertidas",
    ]
    assert len(lista[0]["preguntas"]) == 5

    # Consultar por id
    resp_detalle = cliente.get(f"/api/actividades/{creada_1['id']}")
    assert resp_detalle.status_code == 200
    assert resp_detalle.json()["titulo"] == "Sumas iniciales"

    # Actualizar reemplazando datos y preguntas
    payload_actualizado = {
        "titulo": "Sumas avanzadas",
        "descripcion": "Actualizada",
        "orden": 3,
        "preguntas": _crear_preguntas_validas(5, "Nueva"),
    }
    resp_put = cliente.put(f"/api/actividades/{creada_1['id']}", json=payload_actualizado)
    assert resp_put.status_code == 200
    actualizada = resp_put.json()
    assert actualizada["titulo"] == "Sumas avanzadas"
    assert actualizada["descripcion"] == "Actualizada"
    assert actualizada["orden"] == 3
    assert len(actualizada["preguntas"]) == 5
    assert actualizada["preguntas"][0]["enunciado"].startswith("Nueva 1:")

    preguntas_bd = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == creada_1["id"])
    ).all()
    assert len(preguntas_bd) == 5

    # Eliminar actividad y sus preguntas
    resp_delete = cliente.delete(f"/api/actividades/{creada_2['id']}")
    assert resp_delete.status_code == 204
    assert cliente.get(f"/api/actividades/{creada_2['id']}").status_code == 404
    preguntas_restantes = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == creada_2["id"])
    ).all()
    assert preguntas_restantes == []


def test_actividades_no_encontradas_responden_404(cliente: TestClient):
    payload = {
        "titulo": "Actividad inexistente",
        "descripcion": "",
        "orden": 1,
        "preguntas": _crear_preguntas_validas(5),
    }
    assert cliente.get("/api/actividades/9999").status_code == 404
    assert cliente.put("/api/actividades/9999", json=payload).status_code == 404
    assert cliente.delete("/api/actividades/9999").status_code == 404


@pytest.mark.parametrize(
    "payload_invalido",
    [
        {
            "titulo": "",
            "orden": 1,
            "preguntas": _crear_preguntas_validas(5),
        },
        {
            "titulo": "   ",
            "orden": 1,
            "preguntas": _crear_preguntas_validas(5),
        },
        {
            "titulo": "Pocas preguntas",
            "orden": 1,
            "preguntas": _crear_preguntas_validas(4),
        },
        {
            "titulo": "Pocas opciones",
            "orden": 1,
            "preguntas": [
                {
                    "enunciado": "¿Cuánto es 1 + 1?",
                    "opciones": ["1", "2"],
                    "respuesta_correcta": "2",
                },
                *_crear_preguntas_validas(4),
            ],
        },
        {
            "titulo": "Demasiadas opciones",
            "orden": 1,
            "preguntas": [
                {
                    "enunciado": "¿Cuánto es 1 + 1?",
                    "opciones": ["1", "2", "3", "4", "5"],
                    "respuesta_correcta": "2",
                },
                *_crear_preguntas_validas(4),
            ],
        },
        {
            "titulo": "Respuesta fuera de opciones",
            "orden": 1,
            "preguntas": [
                {
                    "enunciado": "¿Cuánto es 1 + 1?",
                    "opciones": ["1", "3", "4"],
                    "respuesta_correcta": "2",
                },
                *_crear_preguntas_validas(4),
            ],
        },
    ],
)
def test_validaciones_actividades_responden_422(cliente: TestClient, payload_invalido: dict):
    respuesta = cliente.post("/api/actividades", json=payload_invalido)
    assert respuesta.status_code == 422


def test_lifespan_crea_tablas_y_carga_datos_iniciales(tmp_path, monkeypatch):
    ruta_bd = tmp_path / "prueba_lifespan.db"
    motor_temporal = create_engine(
        f"sqlite:///{ruta_bd}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr("app.db.motor", motor_temporal)
    monkeypatch.setattr(modulo_main, "motor", motor_temporal)
    monkeypatch.setattr(
        modulo_main,
        "crear_tablas",
        lambda: SQLModel.metadata.create_all(motor_temporal),
    )

    with TestClient(app) as cliente_lifespan:
        respuesta = cliente_lifespan.get("/salud")
        assert respuesta.status_code == 200

    with Session(motor_temporal) as sesion:
        assert len(sesion.exec(select(Clase)).all()) == 1
        assert len(sesion.exec(select(Nino)).all()) == 3
        assert len(sesion.exec(select(Actividad)).all()) == 3
        assert len(sesion.exec(select(Pregunta)).all()) == 15

    motor_temporal.dispose()
