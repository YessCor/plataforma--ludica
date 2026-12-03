"""Pruebas de aceptación: el docente consulta el progreso de cada niño.

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from datetime import datetime

from sqlmodel import select

from app.modelos import Actividad, Intento, Nino


def preparar_intentos(sesion):
    colibri = sesion.exec(select(Nino).where(Nino.alias == "Colibrí")).one()
    actividad = sesion.exec(select(Actividad)).one()
    otra = Actividad(titulo="Otra actividad", orden=2)
    sesion.add(otra)
    sesion.flush()
    for actividad_id, aciertos, segundos in [
        (actividad.id, 3, 60),
        (actividad.id, 5, 40),
        (otra.id, 4, 50),
    ]:
        sesion.add(
            Intento(
                nino_id=colibri.id,
                actividad_id=actividad_id,
                aciertos=aciertos,
                total=5,
                duracion_segundos=segundos,
                fecha=datetime(2026, 11, 20, 10, 0),
            )
        )
    sesion.commit()


def test_reporte_requiere_ingreso_del_docente(cliente, clase):
    assert cliente.get("/api/reporte").status_code == 401


def test_reporte_de_progreso_por_nino(cliente_docente, sesion, clase):
    preparar_intentos(sesion)
    respuesta = cliente_docente.get("/api/reporte")
    assert respuesta.status_code == 200
    filas = respuesta.json()
    assert [fila["alias"] for fila in filas] == ["Colibrí", "Tortuga"]
    colibri, tortuga = filas
    assert colibri["intentos"] == 3
    assert colibri["actividades_completadas"] == 2
    assert colibri["tiempo_juego_segundos"] == 150
    assert tortuga["intentos"] == 0
    assert tortuga["actividades_completadas"] == 0
    assert tortuga["tiempo_juego_segundos"] == 0
    assert {"nino_id", "alias", "avatar"} <= set(colibri)


def test_filtro_por_alias(cliente_docente, sesion, clase):
    preparar_intentos(sesion)
    respuesta = cliente_docente.get("/api/reporte", params={"alias": "tort"})
    assert respuesta.status_code == 200
    assert [fila["alias"] for fila in respuesta.json()] == ["Tortuga"]


def test_reporte_sin_ingreso_redirige_al_ingreso_del_docente(cliente):
    respuesta = cliente.get("/docente/reporte", follow_redirects=False)
    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/docente/ingreso"


def test_pagina_de_reporte_con_ingreso(cliente_docente, clase):
    respuesta = cliente_docente.get("/docente/reporte")
    assert respuesta.status_code == 200
    assert "Colibrí" in respuesta.text
