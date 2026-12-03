## Estado actual
MVP completo, versión 1.0.0.
Repositorio publicado en GitHub con el CI en verde y todas las funcionalidades del MVP implementadas: entrada del niño con sesión firmada, pantalla de juego con retroalimentación en el servidor, mecánica Estrellas (`app/servicios/mecanica.py`), acceso del docente con PBKDF2-SHA256 y protección de actividades, reporte de progreso y documentación `README.md`.

## Decisiones
| Fecha | Decisión | Motivo |
| --- | --- | --- |
| AAAA-MM-DD | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-10 | Exponer la versión mediante GET /api/version y tomarla de proyecto.VERSION | Mantener una única fuente de versión y comprobar la respuesta con una prueba automatizada |
| 2026-12-01 | Separar rutas (`app/rutas/actividades.py`) y lógica (`app/servicios/actividades.py`) con validación Pydantic (`422`) | Mantener responsabilidades claras, facilitar pruebas y validar campos, cantidad de preguntas y opciones |
| 2026-12-01 | Guardar `Pregunta.opciones` como `JSON` y hacer idempotente `cargar_datos_iniciales` | Soportar listas de opciones en SQLModel y evitar registros duplicados al reiniciar o redesplegar |
| 2026-12-02 | Manejar sesiones con `SessionMiddleware` y `SECRET_KEY` en variable de entorno | Permitir que el servidor identifique al niño y al docente mediante cookies firmadas sin exponer secretos |
| 2026-12-02 | Revisar cada respuesta en el servidor y guardar `Intento.fecha` en hora de Colombia (`sa_column=Column(DateTime)`) | Evitar que el navegador conozca la respuesta correcta por adelantado y asegurar fechas consistentes en Render |
| 2026-12-02 | Almacenar la contraseña del docente con PBKDF2-SHA256 (600 000 iteraciones y sal de 16 bytes) leída desde `DOCENTE_CONTRASENA` | Proteger credenciales sin dependencias externas ni contraseñas en el repositorio |

## Siguiente paso
Realizar las actividades extra opcionales (columna de mecánica en el reporte y exportación a CSV) o mantener la versión 1.0 en producción.
