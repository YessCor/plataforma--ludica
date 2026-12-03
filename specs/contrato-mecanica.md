# Contrato de la mecánica: Estrellas

Las reglas, con sus valores, están en la sección Regla de la mecánica de specs/respuestas-cliente.md. Este contrato fija los nombres que usan la prueba tests/aceptacion/test_mecanica_estrellas.py y el resto del código.

## Modelos nuevos

Ninguno. Las estrellas se calculan a partir de los intentos.

## Funciones de app/servicios/mecanica.py

- `estrellas_por_intento(aciertos, total) -> int`: 3 con 100 %, 2 de 70 % a 99 %, 1 con menos de 70 %.
- `estrellas_por_actividad(sesion, nino_id) -> dict[int, int]`: para cada actividad que el niño ha jugado, su mejor resultado. La clave es el id de la actividad.
- `total_estrellas(sesion, nino_id) -> int`: suma de las mejores estrellas de cada actividad.
- `al_registrar_intento(sesion, nino_id) -> None`: no hace nada.
- `progreso(sesion, nino_id) -> dict`: devuelve `{"estrellas": {"1": 2}, "total": 2}`. Las claves de `estrellas` son el id de la actividad como texto, porque JSON solo admite claves de texto.

## Endpoint

GET /api/progreso responde 200 con el resultado de `progreso` para el niño de la sesión, o 401 sin sesión.

## Pantallas

- /juego muestra el total de estrellas del niño y, junto a cada actividad, sus mejores estrellas con el símbolo ★.
- Al terminar una actividad, la pantalla muestra las estrellas ganadas en ese intento.
