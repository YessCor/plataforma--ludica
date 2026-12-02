## Estado actual
Repositorio publicado en GitHub con el CI en verde.
Página de inicio, /salud y /docs funcionando en https://plataforma-ludica-abcd.onrender.com.
Completadas las actividades del Taller 8 para el curso de Matemáticas y la mecánica Estrellas: especificación del MVP (`specs/spec.md`), modelo de datos SQLModel y diagrama ER (`specs/plan.md`), pruebas de aceptación, API CRUD de actividades (`/api/actividades`) y carga inicial idempotente (`app/datos_iniciales.py`), con pruebas y Ruff pasando.
## Decisiones
| Fecha | Decisión | Motivo |
| --- | --- | --- |
| AAAA-MM-DD | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-10 | Exponer la versión mediante GET /api/version y tomarla de proyecto.VERSION | Mantener una única fuente de versión y comprobar la respuesta con una prueba automatizada |
| 2026-12-01 | Separar rutas (`app/rutas/actividades.py`) y lógica (`app/servicios/actividades.py`) con validación Pydantic (`422`) | Mantener responsabilidades claras, facilitar pruebas y validar campos, cantidad de preguntas y opciones |
| 2026-12-01 | Guardar `Pregunta.opciones` como `JSON` y hacer idempotente `cargar_datos_iniciales` | Soportar listas de opciones en SQLModel y evitar registros duplicados al reiniciar o redesplegar |
## Siguiente paso
Avanzar al Taller 9: entrada del niño (código de clase, alias y avatar), pantalla de juego y aplicación de la regla de la mecánica Estrellas.