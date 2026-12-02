"""Pruebas de aceptación: el niño entra con el código de la clase, su alias y un avatar.

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from sqlmodel import select

from app.modelos import Nino

AVATARES = ["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


def id_de(sesion, alias):
    return sesion.exec(select(Nino).where(Nino.alias == alias)).one().id


def test_lista_los_ninos_de_una_clase(cliente, clase):
    respuesta = cliente.get("/api/clases/ABC123/ninos")
    assert respuesta.status_code == 200
    ninos = respuesta.json()
    assert [nino["alias"] for nino in ninos] == ["Colibrí", "Tortuga"]
    assert set(ninos[0]) == {"id", "alias", "avatar"}


def test_codigo_de_clase_inexistente_responde_404(cliente, clase):
    assert cliente.get("/api/clases/NOEXIS/ninos").status_code == 404


def test_ingreso_guarda_el_avatar_y_abre_la_sesion(cliente, sesion, clase):
    nino_id = id_de(sesion, "Tortuga")
    respuesta = cliente.post(
        "/api/ingreso", json={"codigo": "ABC123", "nino_id": nino_id, "avatar": "jaguar"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": nino_id, "alias": "Tortuga", "avatar": "jaguar"}
    yo = cliente.get("/api/yo")
    assert yo.status_code == 200
    assert yo.json()["alias"] == "Tortuga"
    assert yo.json()["avatar"] == "jaguar"


def test_los_seis_avatares_son_validos(cliente, sesion, clase):
    nino_id = id_de(sesion, "Colibrí")
    for avatar in AVATARES:
        respuesta = cliente.post(
            "/api/ingreso", json={"codigo": "ABC123", "nino_id": nino_id, "avatar": avatar}
        )
        assert respuesta.status_code == 200


def test_avatar_desconocido_responde_422(cliente, sesion, clase):
    nino_id = id_de(sesion, "Colibrí")
    respuesta = cliente.post(
        "/api/ingreso", json={"codigo": "ABC123", "nino_id": nino_id, "avatar": "dragon"}
    )
    assert respuesta.status_code == 422


def test_nino_de_otra_clase_responde_404(cliente, sesion, clase):
    from app.modelos import Clase

    otra = Clase(nombre="Otra clase", codigo="XYZ789")
    sesion.add(otra)
    sesion.commit()
    nino_id = id_de(sesion, "Colibrí")
    respuesta = cliente.post(
        "/api/ingreso", json={"codigo": "XYZ789", "nino_id": nino_id, "avatar": "rana"}
    )
    assert respuesta.status_code == 404


def test_sin_ingreso_no_hay_nino_en_sesion(cliente, clase):
    assert cliente.get("/api/yo").status_code == 401


def test_salida_cierra_la_sesion(cliente_nino):
    assert cliente_nino.post("/api/salida").status_code == 204
    assert cliente_nino.get("/api/yo").status_code == 401


def test_pagina_de_entrada(cliente):
    respuesta = cliente.get("/entrar")
    assert respuesta.status_code == 200
    assert 'name="codigo"' in respuesta.text


def test_pagina_de_eleccion_de_alias_y_avatar(cliente, clase):
    respuesta = cliente.get("/entrar/ABC123")
    assert respuesta.status_code == 200
    assert "Colibrí" in respuesta.text
    assert "/static/avatares/jaguar.svg" in respuesta.text
