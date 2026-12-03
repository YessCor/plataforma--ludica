"""Pruebas de aceptación: mecánica Estrellas (anexo A.2 de las respuestas del cliente).

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

import pytest
from sqlmodel import select

from app.modelos import Actividad, Intento, Nino
from app.servicios.mecanica import (
    estrellas_por_actividad,
    estrellas_por_intento,
    total_estrellas,
)


def preparar(sesion):
    sesion.add(Actividad(titulo="Segunda", orden=2))
    sesion.commit()
    actividades = {a.orden: a.id for a in sesion.exec(select(Actividad)).all()}
    ninos = {n.alias: n.id for n in sesion.exec(select(Nino)).all()}
    return actividades, ninos


def intento(sesion, nino_id, actividad_id, aciertos, total=5):
    sesion.add(
        Intento(
            nino_id=nino_id,
            actividad_id=actividad_id,
            aciertos=aciertos,
            total=total,
            duracion_segundos=30,
        )
    )
    sesion.commit()


@pytest.mark.parametrize(
    "aciertos, total, estrellas",
    [(5, 5, 3), (4, 5, 2), (7, 10, 2), (69, 100, 1), (3, 5, 1), (0, 5, 1)],
    ids=["100", "80", "70_justo", "69", "60", "0"],
)
def test_estrellas_por_intento(aciertos, total, estrellas):
    assert estrellas_por_intento(aciertos, total) == estrellas


def test_se_conserva_el_mejor_resultado(sesion, clase):
    actividades, ninos = preparar(sesion)
    for aciertos in (3, 5, 4):
        intento(sesion, ninos["Colibrí"], actividades[1], aciertos)
    assert estrellas_por_actividad(sesion, ninos["Colibrí"]) == {actividades[1]: 3}


def test_total_es_la_suma_de_las_mejores(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[1], 5)
    intento(sesion, ninos["Colibrí"], actividades[2], 4)
    intento(sesion, ninos["Tortuga"], actividades[2], 5)
    assert total_estrellas(sesion, ninos["Colibrí"]) == 5


def test_sin_intentos_no_hay_estrellas(sesion, clase):
    _, ninos = preparar(sesion)
    assert estrellas_por_actividad(sesion, ninos["Colibrí"]) == {}
    assert total_estrellas(sesion, ninos["Colibrí"]) == 0


def test_progreso_en_la_api(cliente_nino, sesion):
    actividades, _ = preparar(sesion)
    assert cliente_nino.get("/api/progreso").json() == {"estrellas": {}, "total": 0}
    cliente_nino.post(
        "/api/intentos",
        json={"actividad_id": actividades[1], "aciertos": 4, "total": 5, "duracion_segundos": 30},
    )
    assert cliente_nino.get("/api/progreso").json() == {
        "estrellas": {str(actividades[1]): 2},
        "total": 2,
    }


def test_progreso_sin_ingreso_responde_401(cliente, clase):
    assert cliente.get("/api/progreso").status_code == 401
