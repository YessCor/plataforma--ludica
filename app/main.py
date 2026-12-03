"""Punto de entrada de la aplicación FastAPI."""

import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session
from starlette.middleware.sessions import SessionMiddleware

from app import proyecto
from app.datos_iniciales import cargar_datos_iniciales, cargar_docente_inicial
from app.db import crear_tablas, motor
from app.rutas import actividades, api, docente, juego, ninos, paginas

CARPETA_APP = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inicializa la base de datos y carga el contenido inicial al arrancar."""
    crear_tablas()
    with Session(motor) as sesion:
        cargar_datos_iniciales(sesion)
        cargar_docente_inicial(sesion)
    yield


app = FastAPI(
    title="Plataforma lúdica de cursos para niños",
    description=f"Proyecto de {proyecto.APRENDIZ}: {proyecto.CURSO} con {proyecto.MECANICA}.",
    version=proyecto.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY") or secrets.token_urlsafe(32),
)
app.mount("/static", StaticFiles(directory=CARPETA_APP / "static"), name="static")
app.include_router(paginas.router)
app.include_router(api.router)
app.include_router(actividades.router)
app.include_router(ninos.router)
app.include_router(juego.router)
app.include_router(docente.router)
