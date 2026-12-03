"""Rutas REST para la entrada del niño y manejo de su sesión."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import ninos as servicio_ninos
from app.servicios.ninos import IngresoEntrada, NinoLectura

router = APIRouter(prefix="/api", tags=["Niños"])


@router.get("/clases/{codigo}/ninos", response_model=list[NinoLectura])
def listar_ninos_de_clase(codigo: str, sesion: SesionDep):
    """Lista los niños de la clase indicada ordenados por identificador."""
    ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada.",
        )
    return ninos


@router.post("/ingreso", response_model=NinoLectura)
def ingresar(datos: IngresoEntrada, request: Request, sesion: SesionDep):
    """Guarda el avatar elegido y abre la sesión del niño."""
    nino = servicio_ninos.ingresar_nino(sesion, datos.codigo, datos.nino_id, datos.avatar)
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase o niño no encontrado.",
        )
    request.session["nino_id"] = nino.id
    return nino


@router.get("/yo", response_model=NinoLectura)
def quien_soy(nino: NinoDep):
    """Devuelve los datos del niño autenticado en la sesión."""
    return nino


@router.post("/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del niño actual."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
