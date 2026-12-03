"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/actividades", response_class=HTMLResponse)
def actividades(request: Request, sesion: SesionDep):
    """Muestra el listado de actividades disponibles."""
    lista_actividades = servicio_actividades.listar_actividades(sesion)
    return plantillas.TemplateResponse(
        request,
        "actividades.html",
        {
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "actividades": lista_actividades,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request, error: str | None = None):
    """Muestra el formulario para escribir el código de la clase."""
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"error": error},
    )


@router.post("/entrar")
def enviar_codigo(codigo: Annotated[str, Form()]):
    """Normaliza el código de la clase y redirige a la selección de alias."""
    codigo_normalizado = codigo.strip().upper()
    return RedirectResponse(
        url=f"/entrar/{codigo_normalizado}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir_nino(request: Request, codigo: str, sesion: SesionDep):
    """Muestra los alias de la clase y los avatares disponibles."""
    codigo_normalizado = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo_normalizado)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": f"No encontramos una clase con el código {codigo_normalizado}."},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            "codigo": codigo_normalizado,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES,
            "error": None,
        },
    )
@router.post("/entrar/{codigo}")
def elegir_nino(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Guarda el avatar elegido, abre la sesión del niño y redirige a /juego."""
    codigo_normalizado = codigo.strip().upper()
    if avatar not in servicio_ninos.AVATARES:
        ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo_normalizado) or []
        return plantillas.TemplateResponse(
            request,
            "elegir.html",
            {
                "codigo": codigo_normalizado,
                "ninos": ninos,
                "avatares": servicio_ninos.AVATARES,
                "error": "Elige un avatar válido.",
            },
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        )
    nino = servicio_ninos.ingresar_nino(sesion, codigo_normalizado, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": "No fue posible ingresar con esa clase o alias."},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    """Devuelve el niño de la sesión actual si existe en la base de datos."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        return None
    return sesion.get(Nino, nino_id)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra el saludo del niño y la lista de actividades en orden."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_actividades.listar_actividades(sesion)
    progreso = servicio_mecanica.progreso(sesion, nino.id)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {"nino": nino, "actividades": actividades, "progreso": progreso},
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(request: Request, actividad_id: int, sesion: SesionDep):
    """Muestra la pantalla interactiva para responder una actividad."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir_juego(request: Request):
    """Cierra la sesión del niño y redirige a /entrar."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_docente_ingreso(request: Request):
    """Muestra el formulario de ingreso del docente."""
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"error": None},
    )


@router.post("/docente/ingreso")
def ingresar_docente_pagina(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Autentica al docente desde el formulario HTML y redirige al reporte."""
    docente = servicio_docentes.autenticar(sesion, usuario, contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"error": "Usuario o contraseña incorrectos."},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(url="/docente/reporte", status_code=status.HTTP_303_SEE_OTHER)


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Docente | None:
    """Devuelve el docente de la sesión actual si existe en la base de datos."""
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        return None
    return sesion.get(Docente, docente_id)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_docente_reporte(
    request: Request,
    sesion: SesionDep,
    alias: str | None = None,
):
    """Muestra la tabla de progreso de los niños con filtro por alias."""
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    filas = servicio_reporte.obtener_reporte(sesion, alias=alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {"filas": filas, "alias": alias or ""},
    )


@router.post("/docente/salir")
def salir_docente_pagina(request: Request):
    """Cierra la sesión del docente y redirige a /docente/ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
