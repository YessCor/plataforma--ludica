"""Pruebas de aceptación: el docente entra con usuario y contraseña, y la gestión queda protegida.

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from sqlmodel import select

from app.modelos import Docente
from app.servicios.docentes import autenticar, crear_docente
from app.servicios.seguridad import generar_hash, verificar_contrasena

ACTIVIDAD = {
    "titulo": "Actividad protegida",
    "orden": 1,
    "preguntas": [
        {"enunciado": f"P{n}", "opciones": ["A", "B", "C"], "respuesta_correcta": "A"}
        for n in range(1, 6)
    ],
}


def test_la_contrasena_no_se_guarda_en_texto_plano(sesion):
    crear_docente(sesion, "docente", "mi-clave-segura")
    docente = sesion.exec(select(Docente)).one()
    assert docente.usuario == "docente"
    assert "mi-clave-segura" not in docente.hash_contrasena


def test_dos_hash_de_la_misma_contrasena_son_distintos():
    assert generar_hash("mi-clave-segura") != generar_hash("mi-clave-segura")


def test_verificar_contrasena():
    hash_guardado = generar_hash("mi-clave-segura")
    assert verificar_contrasena("mi-clave-segura", hash_guardado)
    assert not verificar_contrasena("otra-clave", hash_guardado)


def test_autenticar(sesion):
    crear_docente(sesion, "docente", "mi-clave-segura")
    assert autenticar(sesion, "docente", "mi-clave-segura").usuario == "docente"
    assert autenticar(sesion, "docente", "otra-clave") is None
    assert autenticar(sesion, "nadie", "mi-clave-segura") is None


def test_ingreso_con_datos_correctos(cliente, sesion):
    crear_docente(sesion, "docente", "mi-clave-segura")
    respuesta = cliente.post(
        "/api/docente/ingreso", json={"usuario": "docente", "contrasena": "mi-clave-segura"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {"usuario": "docente"}


def test_ingreso_con_contrasena_incorrecta_responde_401(cliente, sesion):
    crear_docente(sesion, "docente", "mi-clave-segura")
    respuesta = cliente.post(
        "/api/docente/ingreso", json={"usuario": "docente", "contrasena": "otra-clave"}
    )
    assert respuesta.status_code == 401


def test_sin_ingreso_no_se_pueden_gestionar_actividades(cliente):
    assert cliente.post("/api/actividades", json=ACTIVIDAD).status_code == 401
    assert cliente.put("/api/actividades/1", json=ACTIVIDAD).status_code == 401
    assert cliente.delete("/api/actividades/1").status_code == 401


def test_listar_actividades_no_requiere_ingreso(cliente):
    assert cliente.get("/api/actividades").status_code == 200


def test_con_ingreso_se_puede_crear_una_actividad(cliente_docente):
    assert cliente_docente.post("/api/actividades", json=ACTIVIDAD).status_code == 201


def test_salida_del_docente(cliente_docente):
    assert cliente_docente.post("/api/docente/salida").status_code == 204
    assert cliente_docente.post("/api/actividades", json=ACTIVIDAD).status_code == 401


def test_un_nino_no_puede_gestionar_actividades(cliente_nino):
    assert cliente_nino.post("/api/actividades", json=ACTIVIDAD).status_code == 401


def test_pagina_de_ingreso_del_docente(cliente):
    respuesta = cliente.get("/docente/ingreso")
    assert respuesta.status_code == 200
    assert 'name="usuario"' in respuesta.text
