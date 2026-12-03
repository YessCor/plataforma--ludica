"""Pruebas de aceptación: el niño resuelve una actividad y sabe de inmediato si acertó.

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

import pytest
from sqlmodel import select

from app.modelos import Actividad, Intento, Pregunta


def actividad_y_preguntas(sesion):
    actividad = sesion.exec(select(Actividad)).one()
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad.id).order_by(Pregunta.id)
    ).all()
    return actividad, preguntas


def test_jugar_entrega_las_preguntas_sin_las_respuestas(cliente_nino, sesion):
    actividad, _ = actividad_y_preguntas(sesion)
    respuesta = cliente_nino.get(f"/api/actividades/{actividad.id}/jugar")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["titulo"] == "Actividad de prueba"
    assert len(datos["preguntas"]) == 5
    for pregunta in datos["preguntas"]:
        assert set(pregunta) == {"id", "enunciado", "opciones"}
    assert "respuesta_correcta" not in respuesta.text


def test_jugar_sin_ingreso_responde_401(cliente, sesion, clase):
    actividad, _ = actividad_y_preguntas(sesion)
    assert cliente.get(f"/api/actividades/{actividad.id}/jugar").status_code == 401


def test_jugar_actividad_inexistente_responde_404(cliente_nino):
    assert cliente_nino.get("/api/actividades/9999/jugar").status_code == 404


@pytest.mark.parametrize("respuesta_dada, correcta", [("B", True), ("A", False)])
def test_retroalimentacion_inmediata(cliente_nino, sesion, respuesta_dada, correcta):
    actividad, preguntas = actividad_y_preguntas(sesion)
    respuesta = cliente_nino.post(
        f"/api/actividades/{actividad.id}/respuestas",
        json={"pregunta_id": preguntas[0].id, "respuesta": respuesta_dada},
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {"correcta": correcta, "respuesta_correcta": "B"}


def test_pregunta_de_otra_actividad_responde_404(cliente_nino, sesion):
    actividad, _ = actividad_y_preguntas(sesion)
    respuesta = cliente_nino.post(
        f"/api/actividades/{actividad.id}/respuestas",
        json={"pregunta_id": 9999, "respuesta": "B"},
    )
    assert respuesta.status_code == 404


def test_registrar_intento(cliente_nino, sesion):
    actividad, _ = actividad_y_preguntas(sesion)
    respuesta = cliente_nino.post(
        "/api/intentos",
        json={"actividad_id": actividad.id, "aciertos": 4, "total": 5, "duracion_segundos": 75},
    )
    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["aciertos"] == 4
    assert datos["total"] == 5
    assert datos["porcentaje"] == 80
    intento = sesion.exec(select(Intento)).one()
    assert intento.duracion_segundos == 75
    assert intento.nino_id == cliente_nino.get("/api/yo").json()["id"]


def test_intento_sin_ingreso_responde_401(cliente, sesion, clase):
    actividad, _ = actividad_y_preguntas(sesion)
    respuesta = cliente.post(
        "/api/intentos",
        json={"actividad_id": actividad.id, "aciertos": 4, "total": 5, "duracion_segundos": 75},
    )
    assert respuesta.status_code == 401


@pytest.mark.parametrize(
    "datos",
    [
        {"aciertos": 6, "total": 5, "duracion_segundos": 10},
        {"aciertos": -1, "total": 5, "duracion_segundos": 10},
        {"aciertos": 0, "total": 0, "duracion_segundos": 10},
        {"aciertos": 3, "total": 5, "duracion_segundos": -1},
    ],
    ids=["mas_aciertos_que_total", "aciertos_negativos", "total_cero", "duracion_negativa"],
)
def test_intento_invalido_responde_422(cliente_nino, sesion, datos):
    actividad, _ = actividad_y_preguntas(sesion)
    respuesta = cliente_nino.post("/api/intentos", json={"actividad_id": actividad.id, **datos})
    assert respuesta.status_code == 422


def test_intento_de_actividad_inexistente_responde_404(cliente_nino):
    respuesta = cliente_nino.post(
        "/api/intentos",
        json={"actividad_id": 9999, "aciertos": 1, "total": 5, "duracion_segundos": 10},
    )
    assert respuesta.status_code == 404


def test_pagina_de_juego_sin_ingreso_redirige_a_entrar(cliente, clase):
    respuesta = cliente.get("/juego", follow_redirects=False)
    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/entrar"


def test_pagina_de_juego_con_ingreso(cliente_nino):
    respuesta = cliente_nino.get("/juego")
    assert respuesta.status_code == 200
    assert "Actividad de prueba" in respuesta.text
