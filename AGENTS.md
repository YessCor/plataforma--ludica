# AGENTS.md
Contexto del proyecto para los agentes de IA. Léalo antes de cualquier cambio.
## Proyecto
Plataforma web lúdica de cursos para niños.
- Curso: Matemáticas | Mecánica: Estrellas
- Roles: docente y niño. El niño entra con código de clase y avatar, sin correo.
## Stack
- Python 3.11+, FastAPI, Jinja2
- SQLModel (SQLite dev / PostgreSQL prod)
- pytest con TestClient, Ruff
- GitHub Actions (CI), Render (despliegue)
## Comandos
- Instalar: pip install -r requirements-dev.txt
- Ejecutar: uvicorn app.main:app --reload
- Pruebas: pytest -v
- Estilo: 
uff check .
## Estructura
- pp/rutas/: peticiones → servicios; sin regla de negocio
- pp/servicios/: regla de negocio y pruebas propias
- pp/modelos/: tablas SQLModel
- pp/templates/ y pp/static/: interfaz y PWA
- 	ests/: pruebas; 	ests/aceptacion/: criterios de la especificación
## Convenciones
- Nombres en español, claros y completos.
- Cambios pequeños, una tarea por rama, prueba antes del código.
## Qué no hacer
- No escribir claves ni contraseñas en el código: variables de entorno.
- No instalar dependencias sin verificar que existen en pypi.org.
- No modificar ni borrar pruebas para que pasen.
- No usar datos personales reales.
- No hacer commit ni push: los hace el
desarrollador.
- Al iniciar cada sesión, leer STATE.md.
## Lecciones aprendidas
Registre aquí reglas para no repetir errores.
- Las dependencias de FastAPI se declaran con Annotated[Session, Depends(obtener_sesion)], porque Ruff rechaza Depends como valor por defecto (regla B008).
- Los archivos de 	ests/aceptacion/ son el contrato de verificación y no deben modificarse al implementar rutas, servicios o carga inicial.
- En SQLite con SQLModel, si se quiere ver la creación inicial de tablas o recrear la base local tras cambios de esquema, se debe eliminar plataforma.db antes de iniciar uvicorn y dejar echo=True solo temporalmente durante la inspección.
- La carga inicial (cargar_datos_iniciales) debe comprobar si ya existen registros en la base de datos antes de insertar para mantenerse idempotente entre reinicios y despliegues.
- Los campos datetime se declaran con sa_column=Column(DateTime) y se guardan en hora de Colombia, porque SQLModel rechaza fechas sin zona horaria en otras columnas.
- Los campos de formulario HTML se reciben con Annotated[tipo, Form()] para evitar el aviso B008 de Ruff.
- Las pruebas unitarias propias no deben compartir nombre de archivo con las pruebas de tests/aceptacion/ para evitar conflictos de importación en pytest.
