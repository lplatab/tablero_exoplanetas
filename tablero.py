"""Tablero del proyecto final · Exoplanetas (4.4).

Muestra la lista de candidatos que sale de la sección 4.1 del cuaderno y deja cambiar
el número de noches, el radio máximo y si se permite más de una noche por estrella.

Cómo correrlo:
    pip install streamlit pandas
    streamlit run tablero.py
El archivo ranking_candidatos.csv (lo guarda la celda 4.1) debe estar en la misma carpeta.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Exoplanetas · 20 noches", layout="wide")
st.title("¿A qué candidatos les damos las noches de telescopio?")
st.caption("Proyecto final · Taller en Ciencia de Datos y Aprendizaje Automático · UNAL Manizales 2026-II. "
           "Datos: NASA Exoplanet Archive, tabla KOI cumulative (DOI 10.26133/NEA4).")

# --- Datos ---------------------------------------------------------------------------------------
ARCHIVO = Path(__file__).with_name("ranking_candidatos.csv")


@st.cache_data
def leer(origen):
    tabla = pd.read_csv(origen)
    faltan = {"kepoi_name", "kepid", "koi_prad", "koi_period", "puntaje", "P(planeta)"} - set(tabla.columns)
    if faltan:
        raise ValueError(f"Al archivo le faltan columnas: {', '.join(sorted(faltan))}")
    return tabla.sort_values("puntaje", ascending=False, kind="stable").reset_index(drop=True)


if ARCHIVO.exists():
    ranking = leer(ARCHIVO)
else:
    subido = st.file_uploader("No encontré ranking_candidatos.csv junto al tablero. Súbelo aquí:", type="csv")
    if subido is None:
        st.stop()
    ranking = leer(subido)

# --- Opciones ------------------------------------------------------------------------------------
with st.sidebar:
    st.header("Opciones")
    noches = st.slider("Noches de telescopio", min_value=5, max_value=100, value=20, step=1)
    radio_max = st.slider("Radio máximo del candidato (radios terrestres)", 1.0, 30.0, 30.0, 0.5,
                          help="Por encima de ~10 radios terrestres muchas señales son binarias eclipsantes.")
    una_por_estrella = st.checkbox("Una sola noche por estrella", value=True,
                                   help="Si una estrella tiene varios candidatos, solo entra el mejor puntuado.")

elegibles = ranking[ranking["koi_prad"].fillna(0) <= radio_max]
if una_por_estrella:
    elegibles = elegibles.drop_duplicates("kepid", keep="first")
lista = elegibles.head(noches).copy()
lista.insert(0, "noche", range(1, len(lista) + 1))

# --- Resumen ------------------------------------------------------------------------------------
esperados_fp = (1 - lista["P(planeta)"]).sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Noches asignadas", len(lista))
c2.metric("Planetas esperados", f"{lista['P(planeta)'].sum():.1f}")
c3.metric("Noches perdidas esperadas", f"{esperados_fp:.1f}")
c4.metric("Candidatos en total", f"{len(ranking):,}".replace(",", "."))
st.warning("Las noches perdidas esperadas son optimistas: los candidatos tienen señales más débiles que los objetos "
           "con los que se midió el modelo (señal sobre ruido mediana 11 frente a 30).")

# --- La lista -----------------------------------------------------------------------------------
st.subheader(f"La lista de {len(lista)} noches")
st.dataframe(
    lista[["noche", "kepoi_name", "P(planeta)", "koi_prad", "koi_period", "kepid"]]
    .rename(columns={"kepoi_name": "candidato", "koi_prad": "radio (R⊕)", "koi_period": "periodo (días)",
                     "kepid": "estrella"})
    .round({"P(planeta)": 3, "radio (R⊕)": 2, "periodo (días)": 2}),
    hide_index=True)

# --- Cuánto se pierde si cambia el presupuesto --------------------------------------------------
st.subheader("Si el presupuesto crece, ¿cuántas noches se pierden?")
curva = pd.DataFrame({"noches": range(1, min(len(elegibles), 200) + 1)})
curva["noches perdidas esperadas"] = (1 - elegibles["P(planeta)"].head(len(curva))).cumsum().to_numpy()
st.line_chart(curva, x="noches", y="noches perdidas esperadas")

# --- Cómo se midió el modelo (resultados del cuaderno) -----------------------------------------
with st.expander("¿Qué tan bueno es el modelo? (resultados del cuaderno, 3.2)"):
    st.table(pd.DataFrame({
        "AUC en validación": [0.984, 0.993, 0.995, 0.658],
        "falsos positivos en los 20 primeros (validación)": [0, 0, 0, 18]},
        index=["Regresión logística", "Bosque aleatorio", "Gradient boosting (elegido)", "Línea base: radio"]))
    st.markdown("En **prueba** (1.528 objetos de estrellas que el modelo no vio), el Gradient boosting logró "
                "**AUC 0,994** y **0 falsos positivos** entre sus 20 primeros. Escoger los 20 de menor radio "
                "habría dado 18, y escoger al azar, unos 13.")
    st.markdown("Lo que más delata a un falso positivo: la **forma y el tamaño del tránsito** y el **centroide** "
                "(si la luz se corre durante el tránsito, la señal viene de otra estrella).")
