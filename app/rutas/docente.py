"""Rutas REST para la autenticación del docente y el reporte de progreso."""

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel

from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte
from app.servicios.reporte import FilaReporte

router = APIRouter(prefix="/api", tags=["Docente"])


class DocenteIngresoEntrada(BaseModel):
    """Credenciales para iniciar sesión como docente."""

    usuario: str
    contrasena: str


class DocenteLectura(BaseModel):
    """Respuesta pública tras iniciar sesión como docente."""

    usuario: str


@router.post("/docente/ingreso", response_model=DocenteLectura)
def ingresar_docente(
    datos: DocenteIngresoEntrada,
    request: Request,
    sesion: SesionDep,
):
    """Autentica al docente y guarda su identificador en la sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteLectura(usuario=docente.usuario)


@router.post("/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request) -> Response:
    """Cierra la sesión del docente actual."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reporte", response_model=list[FilaReporte])
def obtener_reporte(
    _docente: DocenteDep,
    sesion: SesionDep,
    alias: str | None = None,
):
    """Devuelve el resumen de progreso por niño, con filtro opcional por alias."""
    return servicio_reporte.obtener_reporte(sesion, alias=alias)
