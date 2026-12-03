# Plataforma lúdica de cursos para niños

## Descripción

Aplicación web educativa orientada al curso de **Matemáticas** con la mecánica de juego **Estrellas**. Permite que los estudiantes ingresen con el código de su clase, elijan un alias y un avatar, y resuelvan actividades de opción múltiple con retroalimentación inmediata, mientras el docente gestiona el contenido y consulta el progreso de cada participante.

## Funcionalidades

- **H1. Gestión de actividades:** El docente autenticado puede crear, consultar, actualizar y eliminar actividades con preguntas de opción múltiple.
- **H2. Carga inicial:** La plataforma inicia de forma idempotente con la clase inicial, tres estudiantes de ejemplo y tres actividades del curso de Matemáticas.
- **H3. Entrada del niño:** El estudiante ingresa mediante el código de su clase, selecciona su alias y elige uno de seis avatares para abrir su sesión.
- **H4. Pantalla de juego:** El estudiante responde las preguntas una a una, recibe retroalimentación inmediata calculada en el servidor y registra su intento con duración y hora de Colombia.
- **H5. Regla de la mecánica Estrellas:** Cada intento otorga entre 1 y 3 estrellas según el porcentaje de aciertos, conservando el mejor resultado por actividad y el total acumulado.
- **H6. Reporte de progreso:** El docente autenticado consulta por cada estudiante los intentos realizados, las actividades completadas y el tiempo total de juego, con filtro por alias.

## Requisitos

- Python 3.11 o superior.
- Git.

## Ejecución local

1. Crear y activar el entorno virtual en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Instalar las dependencias del proyecto:

```powershell
pip install -r requirements-dev.txt
```

3. Definir las variables de entorno para firmar sesiones y crear el usuario docente inicial:

```powershell
$env:SECRET_KEY = "[clave secreta para sesiones]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

4. Iniciar el servidor de desarrollo:

```powershell
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva de la API en `http://127.0.0.1:8000/docs`.

## Pruebas

Para ejecutar la suite completa de pruebas automatizadas y la verificación de estilo:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El servicio se publica en Render mediante el archivo `render.yaml`, que genera automáticamente la variable `SECRET_KEY` y ejecuta `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Antes de desplegar, se debe configurar la variable de entorno `DOCENTE_CONTRASENA` en la pestaña *Environment* del servicio en Render. El flujo de integración continua en GitHub Actions ejecuta `pytest` y `ruff check .` en cada cambio antes de habilitar el despliegue automático.

## Dirección pública

https://plataforma-ludica-btvt.onrender.com/

## Limitaciones conocidas

- En Render la base de datos es SQLite almacenada en un disco temporal; en el plan gratuito ese disco se borra con cada despliegue y al reactivar el servicio después de una suspensión por inactividad, por lo que los intentos registrados se pierden y tanto el contenido inicial como el usuario docente se crean de nuevo al iniciar.
- El endpoint `GET /api/actividades` permanece público y expone el campo `respuesta_correcta` para compatibilidad con la gestión inicial de actividades.
- El conteo de `aciertos` de cada intento es enviado por el navegador al finalizar la actividad y el servidor valida únicamente que los valores sean consistentes.
