# Taller 9: producto mínimo viable
Curso: Matemáticas. Mecánica: Estrellas.

## Entrada del niño
**Objetivo:** Implementar la entrada del niño: el niño escribe el código de la clase, elige su alias en la lista de niños de esa clase y elige uno de los 6 avatares; la aplicación guarda el avatar y abre una sesión.
**Herramienta y modelo:** Antigravity con el modelo Gemini 4 Hydrogen (Medium).
**Prompt:**
```markdown
## Rol
Actúa como desarrollador web con experiencia en FastAPI, Jinja2 y sesiones de Starlette.

## Objetivo
Implementar la entrada del niño: el niño escribe el código de la clase, elige su alias en la lista de niños de esa clase y elige uno de los 6 avatares; la aplicación guarda el avatar y abre una sesión.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/respuestas-cliente.md, app/main.py, app/modelos/__init__.py, app/rutas/paginas.py, app/templates/base.html, app/static/estilos.css, tests/aceptacion/conftest.py y tests/aceptacion/test_ingreso_nino.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.
Contrato:
- La sesión se maneja con SessionMiddleware de Starlette, registrado en app/main.py con secret_key igual a os.getenv("SECRET_KEY") o, si la variable no existe, una clave temporal generada con secrets.token_urlsafe(32).
- GET /api/clases/{codigo}/ninos: 200 con [{"id", "alias", "avatar"}] de los niños de la clase, ordenados por id, o 404 si el código no existe.
- POST /api/ingreso con {"codigo", "nino_id", "avatar"}: guarda el avatar del niño, guarda nino_id en request.session y responde 200 con {"id", "alias", "avatar"}. Responde 422 si el avatar no es colibri, tortuga, delfin, jaguar, buho o rana, y 404 si la clase no existe o el niño no pertenece a ella.
- GET /api/yo: 200 con {"id", "alias", "avatar"} del niño de la sesión, o 401 sin sesión.
- POST /api/salida: 204 y borra nino_id de la sesión.
- GET /entrar: página con un formulario que pide el código en un campo name="codigo" y lleva a /entrar/{codigo}, con el código convertido a mayúsculas.
- GET /entrar/{codigo}: página con los alias de la clase como opciones y los 6 avatares como imágenes /static/avatares/{avatar}.svg. Al enviarla, POST /entrar/{codigo} guarda el avatar, abre la sesión y redirige con 303 a /juego. Si el código no existe, se muestra de nuevo el formulario de /entrar con un aviso.

## Restricciones
- La función nino_actual, que lee la sesión y responde 401 si no hay niño, va en un archivo nuevo app/rutas/dependencias.py, junto con la dependencia de la sesión de base de datos SesionDep = Annotated[Session, Depends(obtener_sesion)], con obtener_sesion importada de app.db, porque las pruebas reemplazan esa función. Ambas dependencias se usan con Annotated.
- La lógica va en app/servicios/ninos.py; las rutas de la API van en app/rutas/ninos.py con tags=["Niños"]; las páginas van en app/rutas/paginas.py y sus plantillas en app/templates, extendiendo base.html y usando las clases de estilos.css.
- Las páginas obtienen la sesión de base de datos con la misma dependencia de la API, para que las pruebas usen su base de datos en memoria.
- Los campos de formulario se reciben con Annotated, por ejemplo Annotated[int, Form()] o Annotated[str, Form()], que es la forma recomendada por FastAPI y evita el aviso B008 de Ruff.
- No modifiques ningún archivo de la carpeta tests ni requirements.txt.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Con la clase de la carga inicial, cuyo código es MAT101, POST /api/ingreso con {"codigo": "MAT101", "nino_id": 2, "avatar": "jaguar"} responde 200 con {"id": 2, "alias": "Búho Sabio", "avatar": "jaguar"}, y después GET /api/yo responde lo mismo.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_ingreso_nino.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.
```
**Resultado:** Se implementó en 1 intento: pasaron las 30 pruebas (incluidas las 10 de `tests/aceptacion/test_ingreso_nino.py`). Solo se ajustó el orden de importaciones en `app/main.py` para cumplir con la regla `I001` de Ruff.
