# Presentación · ¿Planeta o impostor? (Exoplanetas de Kepler)

Diapositivas interactivas en Streamlit para la exposición del proyecto final del Taller en Ciencia de Datos y
Aprendizaje Automático (Especialización en Estadística, UNAL Manizales, 2026-II). Autor: Luis Alberto Plata Bonilla.

## Cómo correrla
```bash
pip install -r requirements.txt
streamlit run app.py
```
Se abre en el navegador. Para presentar: pantalla completa del navegador (F11) y la barra lateral se puede plegar.

**Navegación:** menú de la barra lateral, botones *Anterior* / *Siguiente* o las teclas **AvPág** y **RePág**
(las que envía un control de presentaciones). También se puede abrir directamente una diapositiva con `?d=3`
al final de la dirección (empieza en 0).

## Recorrido principal: 11 diapositivas, 13 minutos
Sigue el arco de la presentación de ANPR: pregunta → motivación → flujo → datos → resultados → el dato que dio
valor → demostración → trabajo futuro → la respuesta. Poco texto en pantalla; lo que se dice está en el guion.

1. Pregunta de investigación: ¿planeta o impostor?, 1.977 candidatos y 20 noches (animación del sistema).
2. Motivación, el tránsito: el sistema visto desde arriba y el tránsito de cerca con controles.
3. Motivación, los impostores (animados): binaria eclipsante, binaria de fondo, densidad incoherente y varios planetas.
4. Justificación y objetivo: las cuatro trampas estadísticas del caso.
5. Flujo de trabajo: siete pasos y dónde entra el modelo en el camino de un planeta.
6. Los datos: cifras grandes, las clases y la partición por fila frente a por estrella.
7. Resultados: AUC de los tres modelos y noches perdidas frente a la línea base.
8. El dato que dio valor: prueba de fuga, qué delata a un falso positivo y la coincidencia con el Robovetter.
9. Demostración: la lista de 20 noches y el tablero en vivo.
10. Trabajo futuro.
11. La respuesta: sí se puede ordenar, con dos condiciones.

**Anexos (para preguntas):** el interruptor «Mostrar anexos» de la barra lateral, o `?anexos=1` en la dirección,
agrega nueve diapositivas con el detalle: cómo se detecta, el tránsito con ecuaciones, los datos, los modelos, qué
delata a un falso positivo, la prueba de fuga, la lista completa y los costos, los riesgos y las conclusiones.

**Guion:** `guion.md` tiene lo que se dice en cada diapositiva con su tiempo (13 minutos hablados y 2 para
preguntas). La aplicación lo lee de ese mismo archivo y lo muestra en el desplegable **Guion para exponer** de cada
diapositiva principal, así que el impreso y el de pantalla siempre coinciden.

## Datos
- Las cifras salen del cuaderno `PL_p04_exoplanetas.ipynb`, del documento del trabajo final y de la formulación
  matemática del proyecto.
- Las animaciones son **simuladas** con la física del tránsito (Seager y Mallén-Ornelas, 2003); no son curvas de Kepler.
- El tablero interactivo (diapositiva 9) lee `ranking_candidatos.csv` si está en esta carpeta o en la carpeta de
  arriba (la del cuaderno); si no, ofrece subirlo. Sin el archivo, la lista de 20 se muestra igual.

## Publicarla en Streamlit Community Cloud
1. Subir esta carpeta al repositorio (por ejemplo, `exoplanetas/presentacion/`).
2. En share.streamlit.io: *New app* → repositorio → *Main file path* `exoplanetas/presentacion/app.py`.
3. El tema oscuro está en `.streamlit/config.toml`. Si la nube no lo toma desde la subcarpeta, copiar ese archivo a
   `.streamlit/config.toml` en la raíz del repositorio. Las gráficas se ven bien con cualquiera de los dos temas.

## Archivos
- `app.py`: las diapositivas y la navegación.
- `guion.md`: el guion de la exposición (la aplicación lo muestra en cada diapositiva).
- `figuras.py`: animaciones y gráficas (Plotly).
- `fisica.py`: física simplificada del tránsito para las simulaciones.
- `fig/`: figuras del cuaderno.
- `requirements.txt`: versiones probadas (Python 3.13, Streamlit 1.68, Plotly 7.2).
