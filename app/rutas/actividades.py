"""Rutas REST para la gestión de actividades del curso."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.servicios import actividades as servicio_actividades
from app.servicios.actividades import ActividadEntrada, ActividadLectura

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])

SesionDep = Annotated[Session, Depends(obtener_sesion)]


@router.get("", response_model=list[ActividadLectura])
def listar_actividades(sesion: SesionDep, buscar: str | None = None):
    """Lista las actividades ordenadas por `orden`, con filtro opcional por título."""
    return servicio_actividades.listar_actividades(sesion, buscar=buscar)


@router.get("/{actividad_id}", response_model=ActividadLectura)
def obtener_actividad(actividad_id: int, sesion: SesionDep):
    """Devuelve una actividad por su identificador."""
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("", response_model=ActividadLectura, status_code=status.HTTP_201_CREATED)
def crear_actividad(datos: ActividadEntrada, sesion: SesionDep):
    """Crea una nueva actividad con al menos cinco preguntas."""
    return servicio_actividades.crear_actividad(sesion, datos)


@router.put("/{actividad_id}", response_model=ActividadLectura)
def actualizar_actividad(
    actividad_id: int,
    datos: ActividadEntrada,
    sesion: SesionDep,
):
    """Reemplaza los datos y preguntas de una actividad existente."""
    actividad = servicio_actividades.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(actividad_id: int, sesion: SesionDep) -> Response:
    """Elimina una actividad y sus preguntas."""
    eliminada = servicio_actividades.eliminar_actividad(sesion, actividad_id)
    if not eliminada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
