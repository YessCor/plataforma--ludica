"""Carga inicial idempotente de datos para el curso de Matemáticas (Estrellas)."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

_DATOS_ACTIVIDADES: list[dict] = [
    {
        "titulo": "Sumas y restas en el juego",
        "descripcion": "Practica sumas, restas y números faltantes con retos rápidos.",
        "orden": 1,
        "preguntas": [
            {
                "enunciado": "¿Cuánto es 8 + 6?",
                "opciones": ["12", "14", "16"],
                "respuesta_correcta": "14",
            },
            {
                "enunciado": "¿Cuánto es 15 - 7?",
                "opciones": ["6", "8", "9", "10"],
                "respuesta_correcta": "8",
            },
            {
                "enunciado": "Completa el número que falta: 15 - ? = 9",
                "opciones": ["4", "6", "7"],
                "respuesta_correcta": "6",
            },
            {
                "enunciado": "¿Cuánto es 24 + 13?",
                "opciones": ["35", "37", "39", "41"],
                "respuesta_correcta": "37",
            },
            {
                "enunciado": "Tenías 19 lápices y prestaste 5. ¿Cuántos te quedan?",
                "opciones": ["12", "14", "15"],
                "respuesta_correcta": "14",
            },
        ],
    },
    {
        "titulo": "Multiplicaciones estrella",
        "descripcion": "Resuelve multiplicaciones básicas para ganar tus estrellas.",
        "orden": 2,
        "preguntas": [
            {
                "enunciado": "¿Cuánto es 3 x 4?",
                "opciones": ["7", "12", "14"],
                "respuesta_correcta": "12",
            },
            {
                "enunciado": "¿Cuánto es 7 x 8?",
                "opciones": ["48", "54", "56", "64"],
                "respuesta_correcta": "56",
            },
            {
                "enunciado": "¿Cuánto es 6 x 5?",
                "opciones": ["25", "30", "35"],
                "respuesta_correcta": "30",
            },
            {
                "enunciado": (
                    "En una caja hay 4 filas con 6 galletas en cada fila. "
                    "¿Cuántas galletas hay?"
                ),
                "opciones": ["20", "24", "28", "30"],
                "respuesta_correcta": "24",
            },
            {
                "enunciado": "¿Cuánto es 9 x 3?",
                "opciones": ["18", "24", "27"],
                "respuesta_correcta": "27",
            },
        ],
    },
    {
        "titulo": "Retos de reparto y tienda",
        "descripcion": "Aplica operaciones básicas en problemas cortos de la vida diaria.",
        "orden": 3,
        "preguntas": [
            {
                "enunciado": (
                    "Ana tiene 12 dulces y los reparte por igual entre 3 amigos. "
                    "¿Cuántos recibe cada uno?"
                ),
                "opciones": ["3", "4", "6"],
                "respuesta_correcta": "4",
            },
            {
                "enunciado": (
                    "Un jugo cuesta 20 monedas y una manzana cuesta 15 monedas. "
                    "¿Cuánto cuestan juntos?"
                ),
                "opciones": ["30", "35", "40", "45"],
                "respuesta_correcta": "35",
            },
            {
                "enunciado": (
                    "Si pagas un cuaderno de 18 monedas con un billete de 50 monedas, "
                    "¿cuánto cambio recibes?"
                ),
                "opciones": ["22", "32", "34", "38"],
                "respuesta_correcta": "32",
            },
            {
                "enunciado": (
                    "Hay 20 estrellas para repartir entre 4 equipos por igual. "
                    "¿Cuántas estrellas recibe cada equipo?"
                ),
                "opciones": ["4", "5", "6"],
                "respuesta_correcta": "5",
            },
            {
                "enunciado": (
                    "Un jugador juntó 9 monedas el lunes y el doble el martes. "
                    "¿Cuántas monedas juntó el martes?"
                ),
                "opciones": ["11", "16", "18", "20"],
                "respuesta_correcta": "18",
            },
        ],
    },
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta los datos iniciales de Matemáticas si aún no existe ninguna clase."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Matemáticas - Estrellas", codigo="MAT101")
    sesion.add(clase)
    sesion.flush()

    ninos = [
        Nino(alias="Zorro Veloz", avatar="zorro", clase_id=clase.id),
        Nino(alias="Búho Sabio", avatar="buho", clase_id=clase.id),
        Nino(alias="Delfín Azul", avatar="delfin", clase_id=clase.id),
    ]
    sesion.add_all(ninos)

    for datos_actividad in _DATOS_ACTIVIDADES:
        actividad = Actividad(
            titulo=datos_actividad["titulo"],
            descripcion=datos_actividad["descripcion"],
            orden=datos_actividad["orden"],
        )
        sesion.add(actividad)
        sesion.flush()

        for datos_pregunta in datos_actividad["preguntas"]:
            pregunta = Pregunta(
                enunciado=datos_pregunta["enunciado"],
                opciones=list(datos_pregunta["opciones"]),
                respuesta_correcta=datos_pregunta["respuesta_correcta"],
                actividad_id=actividad.id,
            )
            sesion.add(pregunta)

    sesion.commit()


def cargar_docente_inicial(sesion: Session) -> None:
    """Crea el usuario docente inicial si existe DOCENTE_CONTRASENA y no hay docentes."""
    contrasena = os.getenv("DOCENTE_CONTRASENA")
    if not contrasena:
        return
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
