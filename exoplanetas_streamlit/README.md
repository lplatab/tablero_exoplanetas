# Exoplanetas: ¿a qué candidatos de Kepler apuntar el telescopio?

Proyecto final del Taller en Ciencia de Datos y Aprendizaje Automático (Especialización en Estadística, UNAL Manizales, 2026-II).
Autor: Luis Alberto Plata Bonilla.

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lplatab/Portafolio_Taller_CD_ML/blob/main/exoplanetas/PL_p04_exoplanetas.ipynb)

## La decisión
Hay 20 noches de telescopio y 1.977 candidatos de Kepler sin veredicto. El cuaderno entrena un clasificador que separa planetas confirmados de falsos positivos y entrega una lista ordenada de 20 candidatos. La métrica de decisión es cuántos falsos positivos quedan entre los 20 primeros.

## Datos
Tabla KOI acumulada del NASA Exoplanet Archive (DOI [10.26133/NEA4](https://doi.org/10.26133/NEA4)), consultada el 14 de diciembre de 2026 (2026-12-15 02:59 UTC). El cuaderno la descarga al ejecutarse; la celda 2.1b compara la descarga con la de referencia (9.564 filas, MD5) y avisa si NASA la actualizó.

## Resultado
- Gradient boosting con 27 variables físicas, partición 60/20/20 por estrella (semilla 2026).
- AUC en prueba 0,994 y 0 falsos positivos entre los 20 primeros de prueba.
- Prueba de fuga: con la etiqueta barajada el AUC cae a 0,51.
- La sección 5 revisa los riesgos: el modelo reproduce casi al Robovetter, por lo que el 0 de prueba no se traslada a los candidatos.

## Cómo ejecutarlo
- **Cuaderno:** ábrelo en Colab con el botón de arriba y usa "Ejecutar todo". Tarda unos 5 minutos y necesita internet.
- **Tablero:** desde esta carpeta, `pip install -r requirements.txt` y luego `streamlit run tablero.py`. Lee `ranking_candidatos.csv`, que guarda la celda 4.1.
- **Presentación:** `cd presentacion`, `pip install -r requirements.txt` y `streamlit run app.py`. Se navega con AvPág y RePág; el interruptor "Recorrido corto" deja la versión de 15 minutos.

## En vivo (Streamlit Community Cloud)
- Tablero: *por publicar*
- Presentación: *por publicar*

Para publicar cada uno: en share.streamlit.io, *Create app*, repositorio `lplatab/Portafolio_Taller_CD_ML`, rama `main` y archivo principal `exoplanetas/tablero.py` (tablero) o `exoplanetas/presentacion/app.py` (presentación).

## Archivos
- `PL_p04_exoplanetas.ipynb`: cuaderno con salidas.
- `tablero.py`: tablero en Streamlit para elegir las noches.
- `ranking_candidatos.csv`: lista ordenada de candidatos (la usan el tablero y la presentación).
- `requirements.txt`: versiones usadas.
- `presentacion/`: diapositivas interactivas en Streamlit (tránsitos y falsos positivos animados).
