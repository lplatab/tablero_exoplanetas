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

## Las 12 diapositivas
0. Portada y la pregunta de las 20 noches.
- Justificación y objetivo (con la metodología en una línea).
1. El tránsito: vista desde la Tierra con controles (radio, periodo, impacto) y las tres ecuaciones; el sistema
   visto desde arriba; cuánto taparían los planetas del Sistema Solar.
2. Cómo se detecta: de Kepler a la publicación, y cómo se encuentra el periodo plegando la curva.
3. Los impostores, animados: binaria eclipsante, binaria de fondo (imagen de diferencia y centroide), densidad
   incoherente y sistemas múltiples, cada uno con su cifra de la formulación.
4. Los datos: la tabla KOI, columnas que filtran la respuesta, las 27 variables y la partición por estrella.
5. Predecir: modelos, línea base, calibración.
6. Explicar: importancia por familias y dependencia parcial.
7. Prueba de fuga.
8. Decidir: la lista de 20 noches y el tablero (`tablero.py`) integrado.
9. Riesgos: Robovetter, señal sobre ruido, metalicidad, K06132.01.
10. Qué sigue y conclusiones.

**Recorrido corto (15 minutos):** el interruptor de la barra lateral, o `?corto=1` en la dirección, deja 8
diapositivas en el orden que sugirió la coordinación de la especialización: portada, justificación y objetivo, el
tránsito, los impostores, los datos, predecir, decidir y conclusiones.

Cada diapositiva tiene un desplegable **Guion para exponer** con los puntos clave.

## Datos
- Las cifras salen del cuaderno `PL_p04_exoplanetas.ipynb`, del documento del trabajo final y de la formulación
  matemática del profesor Orrego.
- Las animaciones son **simuladas** con la física del tránsito (Seager y Mallén-Ornelas, 2003); no son curvas de Kepler.
- El tablero interactivo (diapositiva 8) lee `ranking_candidatos.csv` si está en esta carpeta o en la carpeta de
  arriba (la del cuaderno); si no, ofrece subirlo. Sin el archivo, la lista de 20 se muestra igual.

## Publicarla en Streamlit Community Cloud
1. Subir esta carpeta al repositorio (por ejemplo, `exoplanetas/presentacion/`).
2. En share.streamlit.io: *New app* → repositorio → *Main file path* `exoplanetas/presentacion/app.py`.
3. El tema oscuro está en `.streamlit/config.toml`. Si la nube no lo toma desde la subcarpeta, copiar ese archivo a
   `.streamlit/config.toml` en la raíz del repositorio. Las gráficas se ven bien con cualquiera de los dos temas.

## Archivos
- `app.py`: las diapositivas y la navegación.
- `figuras.py`: animaciones y gráficas (Plotly).
- `fisica.py`: física simplificada del tránsito para las simulaciones.
- `fig/`: figuras del cuaderno.
- `requirements.txt`: versiones probadas (Python 3.13, Streamlit 1.68, Plotly 7.2).
