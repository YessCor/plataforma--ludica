(() => {
  const panel = document.getElementById("panel-juego");
  if (!panel) return;

  const actividadId = Number(panel.dataset.actividadId);
  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  const inicioMs = Date.now();

  function limpiar(elemento) {
    while (elemento.firstChild) {
      elemento.removeChild(elemento.firstChild);
    }
  }

  function mostrarPregunta() {
    limpiar(panel);
    const pregunta = preguntas[indice];

    const progreso = document.createElement("p");
    progreso.className = "subtitulo";
    progreso.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    panel.appendChild(progreso);

    const enunciado = document.createElement("h2");
    enunciado.textContent = pregunta.enunciado;
    panel.appendChild(enunciado);

    const lista = document.createElement("div");
    lista.className = "enlaces";

    const retro = document.createElement("p");
    retro.className = "retroalimentacion";
    retro.hidden = true;

    const btnSiguiente = document.createElement("button");
    btnSiguiente.type = "button";
    btnSiguiente.className = "boton boton-principal";
    btnSiguiente.textContent =
      indice + 1 < preguntas.length ? "Siguiente pregunta" : "Finalizar";
    btnSiguiente.hidden = true;
    btnSiguiente.addEventListener("click", () => {
      indice += 1;
      if (indice < preguntas.length) {
        mostrarPregunta();
      } else {
        finalizarActividad();
      }
    });

    pregunta.opciones.forEach((opcion) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "boton";
      btn.textContent = opcion;
      btn.addEventListener("click", async () => {
        Array.from(lista.querySelectorAll("button")).forEach((b) => {
          b.disabled = true;
        });
        const resp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ pregunta_id: pregunta.id, respuesta: opcion }),
        });
        const resultado = await resp.json();
        retro.hidden = false;
        if (resultado.correcta) {
          aciertos += 1;
          retro.className = "retroalimentacion retro-ok";
          retro.textContent = "¡Muy bien!";
        } else {
          retro.className = "retroalimentacion retro-error";
          retro.textContent = `La respuesta correcta era: ${resultado.respuesta_correcta}`;
        }
        btnSiguiente.hidden = false;
      });
      lista.appendChild(btn);
    });

    panel.appendChild(lista);
    panel.appendChild(retro);
    panel.appendChild(btnSiguiente);
  }

  async function finalizarActividad() {
    limpiar(panel);
    const duracionSegundos = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracionSegundos,
      }),
    });
    const intento = await resp.json();

    const titulo = document.createElement("h2");
    titulo.textContent = "¡Actividad completada!";
    const resumen = document.createElement("p");
    resumen.textContent = `Obtuviste ${intento.aciertos} de ${intento.total} aciertos (${intento.porcentaje}%).`;

    const estrellasGanadas =
      intento.porcentaje >= 100 ? 3 : intento.porcentaje >= 70 ? 2 : 1;
    const estrellasEl = document.createElement("p");
    estrellasEl.className = "retroalimentacion retro-ok";
    estrellasEl.textContent = `Estrellas ganadas en este intento: ${"★".repeat(estrellasGanadas)} (${estrellasGanadas})`;

    panel.appendChild(titulo);
    panel.appendChild(resumen);
    panel.appendChild(estrellasEl);
  }

  async function iniciar() {
    const resp = await fetch(`/api/actividades/${actividadId}/jugar`);
    if (!resp.ok) {
      panel.textContent = "No se pudo cargar la actividad.";
      return;
    }
    const datos = await resp.json();
    preguntas = datos.preguntas || [];
    if (preguntas.length === 0) {
      panel.textContent = "Esta actividad no tiene preguntas.";
      return;
    }
    mostrarPregunta();
  }

  iniciar();
})();
