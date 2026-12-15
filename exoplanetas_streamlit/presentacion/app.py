"""Presentación del proyecto final · Exoplanetas · ¿planeta o impostor?

Diapositivas interactivas en Streamlit. Correr con:
    pip install -r requirements.txt
    streamlit run app.py
Recorrido principal de 11 diapositivas (13 minutos) y anexos para preguntas; el guion está en
guion.md. Navegación: barra lateral, botones Anterior / Siguiente o las teclas RePág / AvPág (las que envía un control
de presentaciones).
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import figuras as F
import fisica as fz

st.set_page_config(page_title="Exoplanetas · ¿planeta o impostor?", page_icon="🪐", layout="wide",
                   initial_sidebar_state="expanded")

AQUI = Path(__file__).parent
FIG = AQUI / "fig"


def coma(x, dec=1):
    """Número con coma decimal y punto de miles, como en el documento."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def imagen(nombre, pie):
    ruta = FIG / nombre
    if ruta.exists():
        st.image(str(ruta), caption=pie, width="stretch")


@st.cache_resource(show_spinner=False, max_entries=200)
def figura(nombre, *args, **kwargs):
    """Construye una figura de figuras.py una sola vez por combinación de controles."""
    return getattr(F, nombre)(*args, **kwargs)


def grafica(fig, clave):
    st.plotly_chart(fig, key=clave, theme=None, config={"displayModeBar": False})


def guion(texto):
    """El guion ya no se muestra en la app: está solo en guion.md."""
    return


def nota_simulada():
    st.caption("Animación ilustrativa: curvas simuladas con la física del tránsito (Seager y Mallén-Ornelas, 2003), "
               "no son datos de Kepler. Las escalas se exageran para que se vean.")


st.markdown("""
<style>
  .block-container {padding-top: 1.4rem; padding-bottom: 1rem; max-width: 1500px;}
  h1 {font-size: 2.3rem !important;}
  .grande {font-size: 1.35rem; line-height: 1.55;}
  .cifra {font-size: 3.0rem; font-weight: 700; line-height: 1.1;}
  .cifra-pie {color: #8892A6; font-size: 0.95rem;}
  .rojo {color: #FF6B6B;} .verde {color: #69DB7C;} .amarillo {color: #FFD43B;} .azul {color: #4FC3F7;}
  div[data-testid="stMetricValue"] {font-size: 2.1rem;}
  .seccion {color: #4FC3F7; font-size: 0.95rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase;}
  .titular {font-size: 3.6rem; font-weight: 800; line-height: 1.1; margin: 0.3rem 0 0.8rem 0;}
  .tarjeta, .paso {border: 1px solid #2A3040; border-radius: 14px; padding: 1.1rem 1rem; background: #151A26;
                   min-height: 11rem;}
  .paso {min-height: 8.5rem; text-align: center;}
  .t-icono {font-size: 2.2rem;} .t-titulo {font-size: 1.45rem; font-weight: 700; margin: 0.3rem 0;}
  .t-detalle {color: #A8B0C2; font-size: 1.0rem; line-height: 1.35;}
  .p-num {font-size: 2.2rem; font-weight: 800; color: #4FC3F7;} .p-titulo {font-size: 1.15rem; font-weight: 700;}
  .objetivo {font-size: 1.5rem; line-height: 1.5; border-left: 5px solid #FFD43B; padding: 0.6rem 1.2rem;
             background: #151A26; border-radius: 6px;}
</style>
""", unsafe_allow_html=True)


def cifra(valor, pie, clase="azul"):
    st.markdown(f'<div class="cifra {clase}">{valor}</div><div class="cifra-pie">{pie}</div>',
                unsafe_allow_html=True)


# =========================================================================== diapositivas
def d_transito():
    st.title("Anexo · El tránsito con sus ecuaciones")
    t1, t2, t3 = st.tabs(["🔭 El tránsito de cerca", "🪐 El sistema visto desde arriba", "☀️ ¿Y nuestro Sistema Solar?"])
    with t1:
        c1, c2 = st.columns([1, 3.2])
        with c1:
            st.markdown("**Mueve los controles**")
            rp = st.slider("Radio del planeta (radios terrestres)", 0.5, 20.0, 6.0, 0.5,
                           help="Estrella como el Sol. La Tierra mide 1; Neptuno, 3,9; Júpiter, 11,2.")
            periodo = st.slider("Periodo (días)", 1.0, 100.0, 10.0, 0.5)
            b = st.slider("Parámetro de impacto b", 0.0, 1.2, 0.3, 0.05,
                          help="Qué tan lejos del centro de la estrella cruza el planeta, en radios estelares. "
                               "Cerca de 1, el tránsito es rasante.")
            k = rp * fz.R_TIERRA_SOBRE_R_SOL
            a_r = fz.a_sobre_r(periodo)
        fig, t_h, prof = figura("fig_transito", k, b, periodo, a_r)
        with c2:
            if t_h == 0:
                st.warning("Con ese parámetro de impacto el planeta no pasa por delante de la estrella: no hay "
                           "tránsito y Kepler no ve nada.")
            grafica(fig, "transito")
        e1, e2, e3 = st.columns(3)
        with e1:
            st.latex(r"\delta \approx k^2 = \left(\frac{R_p}{R_\ast}\right)^2")
            st.markdown(f"k = {coma(k, 4)} → δ ≈ **{coma(k ** 2 * 1e6, 0)} ppm**")
        with e2:
            st.latex(r"T \approx \frac{P}{\pi}\,\frac{R_\ast}{a}\sqrt{(1+k)^2-b^2}")
            st.markdown(f"a/R* = {coma(a_r, 1)} → T ≈ **{coma(t_h, 1)} horas**")
        with e3:
            st.latex(r"\rho_\ast=\frac{3\pi}{G P^2}\left(\frac{a}{R_\ast}\right)^3")
            st.markdown(f"La curva sola fija la densidad de la estrella: **{coma(fz.rho_desde_transito(periodo, a_r), 2)}"
                        " g/cm³** (la del Sol)")
        nota_simulada()
        st.caption("Las ecuaciones son las de la formulación del proyecto: órbita circular y sin oscurecimiento hacia "
                   "el borde (la animación sí lo incluye, por eso el fondo de la curva es redondeado).")
    with t2:
        grafica(figura("fig_sistema", [dict(nombre="planeta", periodo=5.0, radio_dibujo=1.0, a_r=5.0, k=0.1,
                                    color="#4FC3F7", t0=1.5)], 16.0), "sistema1")
        st.markdown("Cada vez que el planeta cruza la **línea de visión** hacia Kepler (franja azul), el brillo cae. "
                    "Las caídas se repiten con el **periodo** orbital. Durante el tránsito la animación va en cámara lenta.")
        nota_simulada()
    with t3:
        filas = []
        for nombre, r_tierra, p_dias, a_ua in [("Mercurio", 0.383, 87.97, 0.387), ("Venus", 0.950, 224.7, 0.723),
                                               ("Tierra", 1.0, 365.25, 1.0), ("Marte", 0.532, 687.0, 1.524),
                                               ("Júpiter", 10.97, 4332.6, 5.203)]:
            kk = r_tierra * fz.R_TIERRA_SOBRE_R_SOL
            ar = a_ua * 215.03
            filas.append({"planeta": nombre, "radio (R⊕)": coma(r_tierra, 2), "periodo (días)": coma(p_dias, 0),
                          "profundidad δ (ppm)": coma(kk ** 2 * 1e6, 0),
                          "duración T (horas)": coma(fz.duracion_horas(p_dias, ar, kk, 0.0), 1),
                          "probabilidad de que el tránsito se vea": f"{coma(100 / ar, 2)} %"})
        st.markdown("Si un astrónomo lejano mirara al **Sol** con un Kepler, y estuviera justo en el plano de las órbitas:")
        st.dataframe(pd.DataFrame(filas), hide_index=True)
        st.markdown("""
- La Tierra tapa apenas **84 partes por millón** durante unas **13 horas, una vez al año**. Por eso Kepler necesitó
  cuatro años de brillo medido con una precisión enorme.
- Júpiter tapa cerca del **1 %**: una señal fácil, pero las estrellas binarias producen caídas mucho mayores.
- La última columna es R*/a: la mayoría de los sistemas no están alineados con nosotros y nunca muestran tránsitos.
""")
        st.caption("Valores calculados con las fórmulas de la diapositiva (órbita circular, b = 0, estrella como el Sol).")
    guion("""
- Tres números describen el tránsito: profundidad (qué tan grande es el planeta frente a la estrella),
  duración (qué tan rápido cruza) y periodo (cada cuánto vuelve).
- Mostrar en vivo: subir el radio a 20 R⊕ (la caída se vuelve enorme), subir b a 1,1 (tránsito rasante, en V).
- La tercera ecuación es clave para los impostores: la curva de luz sola dice qué tan densa es la estrella.
""")


@st.cache_data
def _curva_deteccion():
    t, flujo = fz.curva_ruidosa()
    periodos = np.linspace(1.5, 15.0, 2500)
    return t, flujo, periodos, fz.periodograma(t, flujo, periodos)


def d_deteccion():
    st.title("Anexo · Cómo se detecta un exoplaneta")
    etapa = st.select_slider("Etapa del proceso", options=list(range(len(F.ETAPAS))), value=3,
                             format_func=lambda i: F.ETAPAS[i][0])
    grafica(figura("fig_proceso", etapa), "proceso")
    explicaciones = [
        "El telescopio espacial **Kepler** midió de forma continua el brillo de unas **150.000 estrellas** entre "
        "2009 y 2013 (Borucki y cols., 2010).",
        "Para cada estrella queda una **curva de luz**: su brillo en función del tiempo. Un tránsito de una Tierra "
        "es una caída de 84 ppm escondida entre el ruido.",
        "El pipeline busca caídas **periódicas** (abajo se ve cómo) y guarda las significativas como **TCE** "
        "(*Threshold Crossing Event*).",
        "Los TCE que parecen tránsitos se convierten en **KOI** (*Kepler Object of Interest*). La tabla del proyecto "
        "tiene **9.564 KOI** con los parámetros de su ajuste.",
        "El **Robovetter** revisa cada KOI de forma automática con pruebas como las de los impostores "
        "(centroide, pares e impares, forma en V) y lo marca como candidato o falso positivo (Thompson y cols., 2018).",
        "Los que pasan la revisión y no tienen veredicto final son **candidatos**: **1.977** en la tabla. "
        "Sobre ellos se decide a cuáles dar las 20 noches.",
        "Para **validar** se comparan con los escenarios de impostor (vespa, TRICERATOPS) y se hacen observaciones "
        "de seguimiento: imágenes de alta resolución y espectroscopía (velocidad radial).",
        "Si todo cuadra, el planeta se **confirma y se publica**. La tabla tiene **2.748** confirmados y **4.839** "
        "falsos positivos.",
    ]
    st.info(explicaciones[etapa])

    st.subheader("¿Cómo se encuentra una señal escondida en el ruido? Plegando la curva")
    t, flujo, periodos, potencia = _curva_deteccion()
    real = 6.3
    c1, c2 = st.columns([1.25, 1])
    with c1:
        grafica(figura("fig_curva_cruda", t, flujo), "cruda")
        p_prueba = st.slider("Periodo de prueba (días): búscale el que hace aparecer el tránsito", 2.0, 12.0, 4.0, 0.01)
    with c2:
        grafica(figura("fig_plegada", t, flujo, p_prueba, real), "plegada")
    if st.toggle("Mostrar la búsqueda automática (periodograma)"):
        grafica(figura("fig_periodograma", periodos, potencia, real), "periodograma")
        st.markdown(f"El máximo cae en **P ≈ {coma(periodos[potencia.argmax()], 2)} días**: el periodo con el que se "
                    "simuló la señal (6,30). También aparecen ecos en la mitad y el doble.")
    nota_simulada()
    guion("""
- Recorrer el diagrama con el control de arriba. Insistir en que la tabla del proyecto empieza en los KOI
  y que el modelo trabaja entre el Robovetter y la validación: no confirma planetas, prioriza.
- En la curva cruda no se ve nada. Mover el periodo de prueba hasta 6,30: el tránsito aparece al plegar.
- Con un periodo equivocado los tránsitos caen en fases distintas y se borran al promediar.
""")


def d_datos():
    st.title("Anexo · Los datos en detalle")
    t1, t2, t3, t4, t5 = st.tabs(["📋 La tabla", "🚫 Columnas que filtran la respuesta", "🧪 Las 27 variables",
                                  "✂️ Partición por estrella", "🔎 Exploración"])
    with t1:
        c1, c2 = st.columns([1.2, 1])
        with c1:
            grafica(figura("fig_clases"), "clases")
        with c2:
            st.markdown("""
- Fuente: **NASA Exoplanet Archive**, tabla *Kepler Objects of Interest — cumulative* (DOI 10.26133/NEA4).
- **9.564 KOI** (filas) y **153 columnas**. Cada fila es una señal periódica en la curva de luz de una estrella.
- Los KOI vienen de **8.214 estrellas**; **938** tienen más de un KOI (una llega a 7).
- Con respuesta: **7.587** (confirmados y falsos positivos). Los **1.977** candidatos se apartan para la decisión.
- El **63,8 %** de los etiquetados son falsos positivos: decir siempre «falso positivo» ya acierta 2 de cada 3 veces,
  así que la exactitud sola dice poco.
""")
            st.latex(r"\mathcal{D}=\{(x_i,y_i,s_i)\}_{i=1}^{7587},\quad y_i=\begin{cases}1&\text{falso positivo}\\0&\text{confirmado}\end{cases}")
    with t2:
        st.markdown("Una columna está **prohibida** cuando se calculó con la respuesta o con la misma revisión que la produjo.")
        st.dataframe(pd.DataFrame({
            " ": ["Con nombre de planeta (kepler_name)", "Promedio de koi_score", "Alguna bandera koi_fpflag_* encendida",
                  "koi_pdisposition = CANDIDATE (KOI)", "koi_pdisposition = FALSE POSITIVE (KOI)"],
            "Candidato": ["0,000", "0,798", "0,002", "1.977", "0"],
            "Confirmado": ["0,999", "0,960", "0,007", "2.739", "9"],
            "Falso positivo": ["0,000", "0,038", "0,980", "1", "4.838"]}), hide_index=True)
        st.markdown("**La trampa que no estaba en la lista:** la procedencia del ajuste y el dato faltante también delatan la clase.")
        st.dataframe(pd.DataFrame({
            "Grupo": ["koi_parm_prov = q1_q16_koi", "koi_parm_prov = q1_q17_dr24_koi", "koi_parm_prov = q1_q17_dr25_koi",
                      "Radio (koi_prad) disponible", "Radio (koi_prad) faltante"],
            "KOI": ["681", "229", "6.677", "7.328", "259"],
            "% falsos positivos": ["98,2", "97,8", "59,1", "62,5", "99,2"]}), hide_index=True)
        st.markdown("Por eso quedaron fuera: las columnas prohibidas (`koi_score`, `koi_fpflag_*`, `koi_pdisposition`, "
                    "`koi_comment`, `kepler_name`), los identificadores y la procedencia del catálogo, **todas las "
                    "columnas de error** (una sola, `koi_steff_err2`, llega a AUC 0,78) y los indicadores de faltante. "
                    "Eso es **historia del catálogo, no física**.")
    with t3:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown("**Tránsito (17)**")
            st.markdown("periodo, duración, profundidad, Rp/R*, radio, impacto, inclinación, a/R*, semieje, "
                        "temperatura de equilibrio, insolación, densidad del ajuste, señal sobre ruido, número de "
                        "tránsitos, evento único máximo, evento múltiple máximo (MES), prueba de pares e impares")
        with c2:
            st.markdown("**Estrella (6)**")
            st.markdown("temperatura, gravedad superficial, metalicidad, radio, masa, brillo en la banda de Kepler")
        with c3:
            st.markdown("**Centroide (3)**")
            st.markdown("`koi_fwm_stat_sig` (significancia del corrimiento), `koi_dicco_msky` (frente a fuera del "
                        "tránsito), `koi_dikco_msky` (frente a la posición del catálogo)")
        with c4:
            st.markdown("**Sistema (1)**")
            st.markdown("`koi_count`: número de KOI en la misma estrella. Coincide en el 100 % de las filas con el "
                        "conteo real, así que no filtra la respuesta.")
        st.markdown("Faltantes: en promedio 5,0 % por variable, imputados con la **mediana del entrenamiento** dentro de "
                    "cada modelo. La regresión logística recibe 18 variables con log(1 + x) y todas estandarizadas.")
    with t4:
        c1, c2 = st.columns([2.2, 1])
        with c2:
            modo = st.radio("¿Cómo partir?", ["Por fila (al azar)", "Por estrella (GroupShuffleSplit)"], index=0)
        fig, partidas = figura("fig_particion", modo.startswith("Por estrella"))
        with c1:
            grafica(fig, "particion")
        with c2:
            if partidas:
                st.error(f"{partidas} estrellas quedaron repartidas entre dos partes (recuadros rojos). Sus KOI comparten "
                         "radio, temperatura y densidad: el modelo vería en prueba estrellas que ya conoce.")
            else:
                st.success("Ninguna estrella quedó en dos partes: la prueba mide estrellas que el modelo nunca vio.")
            st.caption("Ilustración con estrellas simuladas.")
        st.markdown("**En el proyecto:** 60/20/20 por `kepid`, semilla 2026 → **4.563** entrenamiento, **1.496** "
                    "validación y **1.528** prueba (63,1 %, 66,4 % y 63,4 % de falsos positivos). Se verificó que "
                    "ninguna estrella quedó en dos partes. Los hiperparámetros se eligieron con **GroupKFold** de 5 "
                    "pliegues por estrella dentro del entrenamiento.")
    with t5:
        imagen("c07_1.png", "Histogramas por clase de log10 del periodo, del radio y de la señal sobre ruido "
                            "(azul: confirmados; rojo: falsos positivos).")
        imagen("c09_1.png", "Izquierda: AUC de cada variable sola. Derecha: % de falsos positivos según cuántos KOI "
                            "tiene la estrella. Ninguna variable sola pasa de 0,76.")
    guion("""
- Las columnas prohibidas acertarían casi perfecto, pero no servirían para un candidato nuevo.
- La procedencia DR25 y el radio faltante son una trampa: separan por cómo se catalogó, no por lo que se midió.
- Partición: cambiar entre «por fila» y «por estrella» para mostrar el problema.
""")


def d_predecir():
    st.title("Anexo · Los tres modelos en detalle")
    t1, t2, t3 = st.tabs(["🏁 Comparación", "🎯 Calibración", "⚙️ Hiperparámetros y métricas"])
    with t1:
        c1, c2 = st.columns(2)
        with c1:
            grafica(figura("fig_barras", ["Regresión logística", "Bosque aleatorio", "Gradient boosting", "Línea base: radio"],
                                 [0.984, 0.993, 0.995, 0.658], [F.TENUE, F.TENUE, F.CURVA, F.ROJO],
                                 "AUC en validación (1.496 KOI)", rango=[0.5, 1.04], linea=(0.85, "meta: 0,85")),
                    "auc")
        with c2:
            grafica(figura("fig_barras", ["Modelo (prueba)", "Línea base: menor radio", "Al azar (promedio)"],
                                 [0, 18, 12.7], [F.VERDE, F.ROJO, F.TENUE],
                                 "Noches perdidas entre las 20 primeras (prueba)", rango=[0, 21], formato="{:.1f}",
                                 linea=(2, "meta: ≤ 2"), pos_linea="top left"), "fp20")
        a, b, c, d = st.columns(4)
        with a:
            cifra("0,994", "AUC en prueba (1.528 KOI, mirada una sola vez)")
        with b:
            cifra("0", "falsos positivos entre los 20 primeros de prueba", "verde")
        with c:
            cifra("0,025", "puntuación de Brier calibrada (0,026 sin calibrar)")
        with d:
            cifra("96,8 %", "exactitud en prueba con umbral 0,5 (mayoritaria: 63,4 %)")
        st.markdown("Elegido: **gradient boosting** (mejor AUC en validación). Sin `koi_count` el AUC pasa de 0,995 a "
                    "0,994: el resultado no depende de esa variable. Los tres modelos dejan 0 falsos positivos entre "
                    "sus 20 primeros: la métrica de las 20 noches no los distingue.")
        imagen("c14_1.png", "Falsos positivos acumulados al recorrer la lista de validación.")
    with t2:
        c1, c2 = st.columns([1.3, 1])
        with c1:
            grafica(figura("fig_calibracion"), "calibracion")
        with c2:
            st.markdown("Si el comité va a leer la probabilidad como probabilidad, tiene que estar **calibrada**: entre los "
                        "objetos con P(planeta) ≈ 0,7, cerca del 70 % debe ser planeta.")
            st.markdown("Se usó el **método de Platt** ajustado en validación: una regresión logística sobre el puntaje "
                        "del modelo.")
            st.latex(r"\text{Brier}=\frac1n\sum_i(\hat p_i-y_i)^2")
            st.markdown("En prueba: **0,026 → 0,025**. Los puntos están cerca de la diagonal en todos los tramos.")
    with t3:
        st.dataframe(pd.DataFrame({
            "Modelo": ["Regresión logística (L2)", "Bosque aleatorio (300 árboles)", "Gradient boosting (300 iteraciones)"],
            "Rejilla": ["C ∈ {0,01; 0,1; 1; 10}", "hojas mínimas ∈ {1, 5}; variables por nodo ∈ {√p, 0,5p}",
                        "tasa ∈ {0,03; 0,1}; hojas máximas ∈ {15, 31}; penalización L2 ∈ {0, 1}"],
            "Elegido": ["C = 10", "1; √p", "0,1; 15; 0"],
            "AUC en CV (entren.)": ["0,987", "0,996", "0,997"],
            "AUC validación": ["0,984", "0,993", "0,995"],
            "PR-AUC (planetas)": ["0,969", "0,987", "0,992"]}), hide_index=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**AUC**: probabilidad de que un falso positivo al azar reciba un puntaje mayor que un confirmado "
                        "al azar. No depende del umbral ni del desbalance.")
            st.latex(r"\text{AUC}=P\big(\hat p(X)>\hat p(X')\mid Y=1,\ Y'=0\big)")
        with c2:
            st.markdown("**La métrica de la decisión** solo mira la cabeza de la lista:")
            st.latex(r"\text{noches perdidas}=k\,(1-\text{Prec@}k),\quad k=20")
    guion("""
- La línea base del radio es débil: AUC 0,658 y 18 de 20 noches perdidas (los radios minúsculos también son ruido).
- El AUC de validación cruzada y el de validación son casi iguales: no hay señales de sobreajuste.
- La prueba se miró una sola vez, con el modelo ya elegido.
""")


def d_explicar():
    st.title("Anexo · Qué delata a un falso positivo")
    c1, c2 = st.columns([1, 1.1])
    with c1:
        grafica(figura("fig_barras", ["Forma y tamaño<br>del tránsito (8)", "Centroide (3)", "Calidad de la<br>detección (5)",
                              "Sistema (1)", "Estrella (6)", "Órbita y<br>energía (4)"],
                             [0.125, 0.090, 0.028, 0.003, 0.003, 0.001],
                             [F.CURVA, F.CURVA, F.TENUE, F.TENUE, F.TENUE, F.TENUE],
                             "Caída del AUC al desordenar cada familia (validación)", rango=[0, 0.145], alto=380),
                "familias")
    with c2:
        st.markdown("""
<div class="grande">
Las dos familias que dominan son <b>exactamente las dos huellas de la teoría</b>:<br>
• <b class="azul">forma y tamaño del tránsito</b> → la binaria eclipsante (tránsito grande y rasante)<br>
• <b class="azul">centroide</b> → la binaria de fondo (la luz se corre durante el tránsito)
</div>""", unsafe_allow_html=True)
        st.dataframe(pd.DataFrame({
            "Variable": ["Desplazamiento del centroide (KIC)", "Evento múltiple máximo (MES)", "Radio del planeta",
                         "KOI en la misma estrella", "Señal sobre ruido", "Desplazamiento del centroide (fuera de tránsito)"],
            "Caída de AUC": ["0,030", "0,012", "0,011", "0,003", "0,003", "0,002"],
            "Zona más limpia": ["0,33″ a 0,5″", "34,2 a 63,6", "2,62 a 3,68 R⊕", "2 a 3", "30,4 a 43,9", "0,18″ a 0,3″"],
            "% FP en esa zona": ["22", "31", "27", "4", "38", "26"]}), hide_index=True)
    st.markdown("**Dependencia parcial:** el centroide tiene un umbral claro (por encima de 1″ la tasa de falsos positivos "
                "pasa del 90 %); el radio también (por encima de ~20 R⊕ casi todo es falso positivo). El MES y la señal "
                "sobre ruido tienen forma de **U**: muy bajos son ruido, muy altos son eclipses de estrellas.")
    with st.expander("Ver las figuras del cuaderno (importancia y dependencia parcial)"):
        imagen("c16_1.png", "Caída del AUC al desordenar cada variable y cada familia.")
        imagen("c16_2.png", "Tasa real de falsos positivos por decil (puntos) y dependencia parcial del modelo (línea).")
    guion("""
- Importancia por permutación: se desordena una variable (o una familia completa) y se mide cuánto cae el AUC.
- Se agrupan por familias porque las variables del centroide llevan casi la misma información: si se desordena
  una sola, las otras la cubren.
- Esto conecta el modelo con la física de la diapositiva de los impostores.
""")


def d_fuga():
    st.title("Anexo · La prueba de fuga")
    c1, c2 = st.columns([1.3, 1])
    with c1:
        grafica(figura("fig_barras", ["Completo<br>(27 variables)", "Sin centroide<br>(24)", "8 rasgos físicos<br>básicos",
                              "Etiqueta barajada<br>(5 semillas)"],
                             [0.995, 0.983, 0.970, 0.509], [F.CURVA, F.CURVA, F.CURVA, F.ROJO],
                             "AUC en validación del mismo modelo con cambios controlados", rango=[0.4, 1.06],
                             linea=(0.658, "línea base del radio: 0,658"), alto=420,
                             errores=[(0, 0), (0, 0), (0, 0), (0.509 - 0.475, 0.545 - 0.509)]), "fuga")
    with c2:
        st.markdown("""
- **Etiqueta barajada → 0,509** (de 0,475 a 0,545): sin la respuesta verdadera el modelo no ordena mejor que una
  moneda. La partición, la imputación y la evaluación **no le pasan la respuesta**.
- **Sin las 3 columnas del centroide → 0,983**: el centroide ayuda, pero el modelo no depende de él.
- **Solo 8 rasgos físicos → 0,970**: periodo, duración, profundidad, Rp/R*, radio, impacto, señal sobre ruido y radio
  de la estrella. Casi toda la separación sale de **la física de la señal**.
""")
        st.warning("Lo que esta prueba **no** descarta: barajar la etiqueta revisa el código, no las columnas. Las medidas "
                   "físicas son las mismas con las que el Robovetter decidió la etiqueta (ver riesgos).")
    guion("""
- Un resultado tan bueno merece desconfianza: antes de modelar esperaba 0,90.
- La etiqueta barajada es el control negativo: si el código filtrara la respuesta, el AUC seguiría alto.
""")


@st.cache_data
def _leer_ranking(origen):
    tabla = pd.read_csv(origen)
    faltan = {"kepoi_name", "kepid", "koi_prad", "koi_period", "puntaje", "P(planeta)"} - set(tabla.columns)
    if faltan:
        raise ValueError(f"Al archivo le faltan columnas: {', '.join(sorted(faltan))}")
    return tabla.sort_values("puntaje", ascending=False, kind="stable").reset_index(drop=True)


def _tablero():
    """El tablero de tablero.py (sección 4.4), dentro de la presentación."""
    archivo = next((p for p in (AQUI / "ranking_candidatos.csv", AQUI.parent / "ranking_candidatos.csv")
                    if p.exists()), None)
    if archivo is not None:
        ranking = _leer_ranking(archivo)
    else:
        subido = st.file_uploader("No encontré ranking_candidatos.csv junto a la presentación. Súbelo aquí "
                                  "(lo guarda la celda 4.1 del cuaderno):", type="csv")
        if subido is None:
            st.info("Sin el archivo, la lista de arriba muestra el resultado del cuaderno.")
            return
        try:
            ranking = _leer_ranking(subido)
        except ValueError as e:
            st.error(str(e))
            return
    c1, c2, c3 = st.columns(3)
    with c1:
        noches = st.slider("Noches de telescopio", 5, 100, 20, 1)
    with c2:
        radio_max = st.slider("Radio máximo del candidato (R⊕)", 1.0, 30.0, 30.0, 0.5,
                              help="Por encima de ~10 radios terrestres muchas señales son binarias eclipsantes.")
    with c3:
        una = st.checkbox("Una sola noche por estrella", value=True)
    elegibles = ranking[ranking["koi_prad"].fillna(0) <= radio_max]
    if una:
        elegibles = elegibles.drop_duplicates("kepid", keep="first")
    lista = elegibles.head(noches).copy()
    lista.insert(0, "noche", range(1, len(lista) + 1))
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Noches asignadas", len(lista))
    m2.metric("Planetas esperados", coma(lista["P(planeta)"].sum(), 1))
    m3.metric("Noches perdidas esperadas", coma((1 - lista["P(planeta)"]).sum(), 2))
    m4.metric("Candidatos en total", coma(len(ranking), 0))
    st.dataframe(lista[["noche", "kepoi_name", "P(planeta)", "koi_prad", "koi_period", "kepid"]]
                 .rename(columns={"kepoi_name": "candidato", "koi_prad": "radio (R⊕)", "koi_period": "periodo (días)",
                                  "kepid": "estrella"})
                 .round({"P(planeta)": 3, "radio (R⊕)": 2, "periodo (días)": 2}), hide_index=True)
    curva = pd.DataFrame({"noches": range(1, min(len(elegibles), 200) + 1)})
    curva["noches perdidas esperadas"] = (1 - elegibles["P(planeta)"].head(len(curva))).cumsum().to_numpy()
    st.line_chart(curva, x="noches", y="noches perdidas esperadas")
    st.caption("Las noches perdidas esperadas son optimistas: los candidatos tienen señales más débiles que los objetos "
               "con los que se midió el modelo.")


def d_decidir():
    st.title("Anexo · La lista completa y el costo de equivocarse")
    t1, t2, t3 = st.tabs(["🗓️ La lista recomendada", "🎛️ Tablero interactivo", "💸 El costo de equivocarse"])
    with t1:
        c1, c2 = st.columns([1.25, 1])
        with c1:
            tabla = pd.DataFrame(F.LISTA_20, columns=["puesto", "KOI", "P(planeta)", "radio (R⊕)", "periodo (días)",
                                                      "razón principal", "puesto sin koi_smet"])
            tabla["P(planeta)"] = tabla["P(planeta)"].map(lambda v: coma(v, 3))
            tabla["radio (R⊕)"] = tabla["radio (R⊕)"].map(lambda v: coma(v, 2))
            tabla["periodo (días)"] = tabla["periodo (días)"].map(lambda v: coma(v, 2))

            def resaltar(fila):
                if fila["puesto"] <= 8:
                    return ["background-color: rgba(105,219,124,0.14)"] * len(fila)
                if fila["puesto"] == 9:
                    return ["background-color: rgba(255,107,107,0.22)"] * len(fila)
                return [""] * len(fila)
            st.dataframe(tabla.style.apply(resaltar, axis=1), hide_index=True, height=740)
        with c2:
            grafica(figura("fig_radios_lista"), "radios")
            st.markdown("""
**La regla para el comité:** ordenar los candidatos de mayor a menor probabilidad calibrada de ser planeta y dar una
noche a cada uno de los 20 primeros. Los 20 están en **estrellas distintas**.

- 🟩 **Puestos 1 a 8: estables.** No cambian al quitar la metalicidad.
- 🟨 **Puestos 9 a 20: casi empatados** (P de 0,9980 a 0,9973). Un cambio pequeño del modelo los reordena.
- 🟥 **K06132.01 (puesto 9): 13 R⊕**, tamaño de Júpiter. Se parece a un planeta, pero puede ser una enana marrón:
  necesita **velocidad radial**. Puesto frágil.
""")
            st.caption("«Pocos tránsitos» refleja sobre todo periodos largos y no prueba por sí solo que sea un planeta.")
    with t2:
        _tablero()
    with t3:
        c1, c2 = st.columns([1, 1.2])
        with c1:
            st.dataframe(pd.DataFrame({
                "Estrategia": ["Modelo", "Línea base: menor radio", "Al azar", "Modelo, sobre la lista real"],
                "Dónde se mide": ["prueba (dato real)", "prueba (dato real)", "prueba (promedio)", "candidatos (esperado)"],
                "Noches perdidas": ["0", "18", "12,7", "0,04"]}), hide_index=True)
            st.markdown("**La otra dirección:** sumando las probabilidades calibradas se esperan unos **683 planetas "
                        "reales** entre los 1.977 candidatos. Con 20 noches se confirman como mucho 20: unos **663** "
                        "quedan para después.")
        with c2:
            imagen("c18_1.png", "(a) Noches perdidas según el presupuesto. (b) Impostores aceptados frente a planetas "
                                "descartados si se usara un umbral.")
    st.success("**En tres frases.** 1) Dar las 20 noches a los 20 primeros de la lista del gradient boosting, en ese orden. "
               "2) Con estrellas que nunca vio separó con AUC 0,994 y no dejó falsos positivos entre sus 20 primeros; por "
               "tamaño se habrían perdido 18 noches y al azar unas 13. 3) Confío en el orden, no en perder cero noches: "
               "cambiaría la recomendación si las primeras observaciones muestran varios falsos positivos o si K06132.01 "
               "resulta ser una enana marrón o una binaria.")
    guion("""
- La razón de cada puesto: se reemplaza cada variable del candidato por la mediana del entrenamiento y se mide
  cuánto baja su puntaje.
- En el tablero se puede mover el número de noches, el radio máximo y si se permite más de una noche por estrella.
- Un tope de 15 o 22 R⊕ no cambia la lista; solo un tope de 10 R⊕ saca a K06132.01 (entra K01934.01).
""")


def d_riesgos():
    st.title("Anexo · Riesgos: qué tan en serio tomar el 0 de la prueba")
    t1, t2, t3, t4, t5 = st.tabs(["🤖 ¿Imita al Robovetter?", "📶 Señal más débil", "🧪 Metalicidad",
                                  "🔭 K06132.01", "❓ Qué significa la probabilidad"])
    with t1:
        c1, c2 = st.columns([1, 1.2])
        with c1:
            st.dataframe(pd.DataFrame({
                "Veredicto final": ["Falso positivo", "Planeta", "Planeta"],
                "El Robovetter dice": ["falso positivo", "falso positivo", "planeta"],
                "Modelo: falso positivo": ["938", "1", "16"],
                "Modelo: planeta": ["31", "0", "542"]}), hide_index=True)
            st.caption("Prueba, 1.528 KOI. koi_pdisposition sigue prohibida: solo se compara, no entra al modelo.")
        with c2:
            cifra("96,9 %", "de coincidencia entre el modelo y el Robovetter en prueba", "amarillo")
            st.markdown("""
- En los 7.587 etiquetados, el veredicto final y el Robovetter **solo difieren en 10 casos**: acertar la etiqueta es
  casi lo mismo que imitar al Robovetter.
- El único error del Robovetter en prueba (K00129.01) el modelo **lo repite**.
- El modelo es una **versión simplificada del Robovetter** hecha con medidas físicas, no una mejora.
- Los **1.977 candidatos pasaron todos el Robovetter**: el 0 de prueba **no se traslada** a la lista real.
""")
    with t2:
        grafica(figura("fig_snr"), "snr")
        a, b, c = st.columns(3)
        with a:
            cifra("11,0 vs 30,8", "señal sobre ruido mediana: candidatos frente a prueba", "amarillo")
        with b:
            cifra("21,4", "mediana de la lista de 20 (mínimo 13,2): zona donde la prueba sí es representativa", "verde")
        with c:
            st.markdown("Si se le da a la prueba la misma mezcla de señal sobre ruido que tienen los candidatos, el AUC "
                        "queda en **0,989** y el Brier sube a **0,032**. De los 20 elegidos, 16 están en la banda mayor "
                        "que 15,1 y 4 entre 11 y 15,1; **ninguno por debajo de 11**.")
    with t3:
        st.markdown("""
- La metalicidad (`koi_smet`) separa sola con **AUC 0,717**: más de lo que la física haría esperar.
- **No es el 0,00 por defecto**: sin ese valor separa igual (0,720), y dentro de la fuente DR25 también (0,720).
- Sin ella el AUC no cambia: diferencia **−0,0004**, intervalo del 95 % por bootstrap de estrellas
  **[−0,0009; +0,0001]**, que incluye el cero. Importancia por permutación pequeña (puesto 8 de 27).
- **Decisión:** se mantiene y se reporta como análisis de sensibilidad. Pero la lista sí se mueve: se mantienen 15 de 20
  y los **8 primeros son estables**.
- Queda abierto si es física (las estrellas con planetas tienden a ser más ricas en metales) o la forma en que se midió
  a los confirmados.
""")
    with t4:
        c1, c2 = st.columns([1.1, 1])
        with c1:
            st.dataframe(pd.DataFrame({
                "Variable": ["Radio del planeta (R⊕)", "Parámetro de impacto", "Desplazamiento del centroide (fuera de tránsito, ″)",
                             "KOI en la misma estrella", "Señal sobre ruido", "Radio de la estrella (R☉)"],
                "K06132.01": ["13,00", "0,069", "0,25", "3", "84,5", "1,65"],
                "Mediana confirmados": ["2,15", "0,406", "0,26", "2", "28,8", "0,96"],
                "Mediana falsos positivos": ["8,86", "0,667", "1,66", "1", "33,7", "1,01"]}), hide_index=True)
        with c2:
            st.markdown("""
Fuera del radio, **se parece a un planeta**: tránsito central, centroide quieto, tres KOI en la estrella y señal fuerte.

La banda de 10 a 15 R⊕ tiene 61 % de falsos positivos y 56 planetas confirmados, y el modelo es honesto en ella.

Pero una **enana marrón** o una estrella pequeña tienen casi el radio de Júpiter: solo la **masa medida con velocidad
radial** las distingue. Se deja en la lista **con esa advertencia**.
""")
    with t5:
        st.error("La probabilidad del modelo es la probabilidad de que el objeto reciba la etiqueta de falso positivo **en el "
                 "catálogo**, no la probabilidad astrofísica de que la señal la produzca algo distinto de un planeta.")
        st.markdown("Por eso la lista **prioriza** el tiempo de telescopio, pero **no valida** ningún planeta. Para validar hay "
                    "que comparar los escenarios de impostor con la curva de luz completa (anexo de trabajo futuro).")
    guion("""
- El riesgo principal: la etiqueta y el Robovetter son casi lo mismo, y el modelo los imita.
- Los candidatos tienen señal más débil, pero la lista de 20 vive en la zona de señal donde la prueba es representativa.
- Error corregido en el camino: una primera revisión decía que se mantenían los 15 primeros al quitar la metalicidad;
  la tabla de la celda 5.2 mostró que solo los 8 primeros son estables.
""")


def d_futuro():
    st.title("Anexo · Trabajo futuro y conclusiones en detalle")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("De priorizar a validar")
        st.markdown("""
1. **Validación estadística**: con la curva de luz completa, **vespa** (Morton y cols., 2016) o **TRICERATOPS**
   (Giacalone y cols., 2021) comparan la probabilidad de planeta con la de cada impostor. Criterio habitual: validado si
   la probabilidad de falso positivo es **menor que 1 %**.
2. **Seguimiento**: imágenes de alta resolución (estrellas vecinas) y **velocidad radial** (masa), como pide K06132.01.
3. **Publicación** de la validación o la confirmación.

Extensión concreta: pasar los mejores de la lista por TRICERATOPS descargando sus curvas con `lightkurve`.
Otras: entrenar con la curva de luz (no solo con los parámetros del ajuste), buscar etiquetas independientes del
Robovetter, validación prospectiva con las primeras noches, intervalos para el puesto de cada candidato y la misión TESS.
""")
    with c2:
        st.subheader("Conclusiones")
        st.markdown("""
- **AUC 0,994 en prueba** y **0 falsos positivos** entre los 20 primeros (línea base: 18). Metas cumplidas con holgura.
- La **prueba de fuga** respalda el flujo: barajada 0,509; sin centroide 0,983; 8 rasgos físicos 0,970.
- **Las decisiones de diseño pesaron tanto como el modelo**: excluir columnas que filtran, detectar la trampa de la
  procedencia y partir por estrella.
- Lo que delata a un impostor **coincide con la física**: forma y tamaño del tránsito, y centroide.
- El modelo **imita al Robovetter** (96,9 %): el 0 de prueba no garantiza cero noches perdidas.
- **8 puestos estables**; del 9 al 20, casi empatados.
""")
        st.markdown("📓 Cuaderno: **github.com/lplatab/Portafolio_Taller_CD_ML** (carpeta `exoplanetas`)")
    st.markdown("---")
    st.markdown("<div class='grande' style='text-align:center'>Un desempeño casi perfecto no es una buena noticia "
                "hasta entender de dónde sale. <b>¡Gracias!</b></div>", unsafe_allow_html=True)
    guion("""
- Cerrar con la idea: el modelo ordena bien, pero no confirma planetas.
- Invitar a preguntas; tener a mano la diapositiva de riesgos y la de los impostores.
""")


# =========================================================================== arco principal (15 minutos)
def seccion(texto):
    st.markdown(f'<div class="seccion">{texto}</div>', unsafe_allow_html=True)


def tarjeta(icono, titulo, detalle="", clase="azul"):
    st.markdown(f'<div class="tarjeta"><div class="t-icono">{icono}</div><div class="t-titulo {clase}">{titulo}</div>'
                f'<div class="t-detalle">{detalle}</div></div>', unsafe_allow_html=True)


@st.cache_data
def _guiones(marca):
    """Lee guion.md (la misma fuente que se imprime) y lo separa por diapositiva: «## N · …»."""
    ruta = AQUI / "guion.md"
    if not ruta.exists():
        return {}
    secciones = {}
    for bloque in re.split(r"^## ", ruta.read_text(encoding="utf-8"), flags=re.M)[1:]:
        cabeza, _, cuerpo = bloque.partition("\n")
        numero = cabeza.split("·")[0].strip()
        if numero.isdigit():
            secciones[int(numero)] = (cabeza.strip(), cuerpo.strip())
    return secciones


def guion_de(numero):
    ruta = AQUI / "guion.md"
    marca = ruta.stat().st_mtime if ruta.exists() else 0
    g = _guiones(marca).get(numero)
    if g:
        guion(f"**{g[0]}**\n\n{g[1]}")


def p01_pregunta():
    seccion("01 · Pregunta de investigación")
    st.markdown("#### Proyecto final · Taller en Ciencia de Datos y Aprendizaje Automático")
    st.markdown('<div class="titular">¿Planeta o impostor?</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 1.15])
    with c1:
        a, b = st.columns(2)
        with a:
            cifra("1.977", "candidatos de Kepler", "azul")
        with b:
            cifra("20", "noches de telescopio", "amarillo")
        st.markdown('<div class="grande" style="margin-top:1.2rem">¿Cómo <b>ordenarlos</b> para no gastar noches '
                    'en <b class="rojo">impostores</b>?</div>', unsafe_allow_html=True)
        st.markdown('<div class="cifra-pie" style="margin-top:2.2rem">Luis Alberto Plata Bonilla · Especialización en '
                    'Estadística · UNAL sede Manizales · 2026-II</div>', unsafe_allow_html=True)
    with c2:
        grafica(figura("fig_sistema", [dict(nombre="", periodo=4.0, radio_dibujo=1.0, a_r=4.5, k=0.11, color="#4FC3F7",
                                            t0=1.0)], 12.0, titulo_curva="Brillo de la estrella", compacto=True),
                "portada")
        nota_simulada()
    guion_de(1)


def p02_transito():
    seccion("02 · Motivación")
    st.title("Kepler no ve planetas: ve estrellas que pierden brillo")
    t1, t2 = st.tabs(["🪐 Desde arriba", "🔭 De cerca"])
    with t1:
        c1, c2 = st.columns([3, 1])
        with c1:
            grafica(figura("fig_sistema", [dict(nombre="planeta", periodo=5.0, radio_dibujo=1.0, a_r=5.0, k=0.1,
                                                color="#4FC3F7", t0=1.5)], 16.0), "sistema1")
        with c2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            cifra("84 ppm", "lo que tapa la Tierra al Sol", "amarillo")
            st.markdown("")
            cifra("13 h", "una vez al año", "amarillo")
    with t2:
        c1, c2 = st.columns([1, 3.2])
        with c1:
            rp = st.slider("Radio del planeta (R⊕)", 0.5, 20.0, 6.0, 0.5)
            periodo = st.slider("Periodo (días)", 1.0, 100.0, 10.0, 0.5)
            b = st.slider("Impacto b", 0.0, 1.2, 0.3, 0.05, help="Cerca de 1, el tránsito es rasante.")
            k = rp * fz.R_TIERRA_SOBRE_R_SOL
            a_r = fz.a_sobre_r(periodo)
        fig, t_h, prof = figura("fig_transito", k, b, periodo, a_r)
        with c2:
            if t_h == 0:
                st.warning("Sin tránsito: el planeta no pasa por delante de la estrella.")
            grafica(fig, "transito")
        with c1:
            cifra(f"{coma(k ** 2 * 1e6, 0)} ppm", "profundidad ≈ (Rp/R*)²")
            cifra(f"{coma(t_h, 1)} h", "duración")
    nota_simulada()
    guion_de(2)


def p03_impostores():
    seccion("02 · Motivación")
    st.title("Cuatro impostores hacen lo mismo")
    t1, t2, t3, t4 = st.tabs(["🌗 Binaria eclipsante", "✨ Binaria de fondo", "⚖️ Densidad incoherente",
                              "🪐🪐 Varios planetas"])
    with t1:
        c1, c2 = st.columns([3, 1])
        with c2:
            b_bin = st.slider("Impacto de la compañera", 0.0, 1.5, 0.3, 0.05)
        fig, (p1, p2) = figura("fig_binaria", b=b_bin)
        with c1:
            grafica(fig, "binaria")
        with c2:
            cifra("99,7 %", "son falsos positivos si Rp/R* > 0,3", "rojo")
            st.markdown("**La delata:** tapa demasiado; eclipse en **V**; pares ≠ impares.")
    with t2:
        fig, *_ = figura("fig_fondo")
        c1, c2 = st.columns([3, 1])
        with c1:
            grafica(fig, "fondo")
        with c2:
            cifra("93,1 %", "son falsos positivos si el centroide se corre más de 1″", "rojo")
            st.markdown("**La delata:** la luz que falta sale de **otro punto**.")
    with t3:
        c1, c2 = st.columns([3, 1])
        with c2:
            t_esp = fz.duracion_horas(20.0, fz.a_sobre_r(20.0), 0.02, 0.0)
            t_obs = st.slider("Duración observada (h)", float(round(t_esp, 1)), 25.0, float(round(2.6 * t_esp, 1)), 0.1)
            veces = (t_obs / t_esp) ** 3
            cifra(f"{coma(veces, 1)}×", "menos densa de lo que dice el catálogo", "rojo" if veces > 10 else "verde")
        with c1:
            grafica(figura("fig_densidad", t_obs / t_esp), "densidad")
        with c2:
            cifra("86,3 %", "son falsos positivos si la densidad difiere más de 10×", "rojo")
    with t4:
        c1, c2 = st.columns([3, 1])
        with c1:
            grafica(figura("fig_sistema", [
                dict(nombre="b", periodo=3.0, radio_dibujo=0.8, a_r=4.0, k=0.08, color="#4FC3F7", t0=0.8),
                dict(nombre="c", periodo=5.5, radio_dibujo=1.25, a_r=6.0, k=0.12, color="#69DB7C", t0=2.0),
                dict(nombre="d", periodo=10.0, radio_dibujo=1.75, a_r=9.0, k=0.06, color="#DA77F2", t0=4.0)],
                20.0, titulo_curva="Tres tránsitos en la misma estrella", dt=20 / 170), "multiple")
        with c2:
            cifra("19,1 %", "falsos positivos si la estrella tiene varios KOI", "verde")
            st.markdown("")
            cifra("77,8 %", "si el KOI está solo", "rojo")
    nota_simulada()
    guion_de(3)


def p04_justificacion():
    seccion("Justificación y objetivo")
    st.title("Un caso real con cuatro trampas estadísticas")
    a, b, c, d = st.columns(4)
    with a:
        tarjeta("🚰", "Fuga", "koi_score y las banderas ya traen la respuesta", "rojo")
    with b:
        tarjeta("⭐", "938 estrellas", "con más de un KOI: no son independientes", "amarillo")
    with c:
        tarjeta("📶", "Señal más débil", "los candidatos no se parecen a los ya etiquetados", "amarillo")
    with d:
        tarjeta("🎯", "La cabeza de la lista", "importan los 20 primeros, no la exactitud", "azul")
    st.markdown("")
    st.markdown('<div class="objetivo"><b>Objetivo:</b> estimar la probabilidad de que un KOI sea un falso positivo y '
                'proponer, con su incertidumbre, a qué candidatos dar las <b class="amarillo">20 noches</b>.</div>',
                unsafe_allow_html=True)
    guion_de(4)


PASOS = [("1", "Datos", "NASA · 9.564 KOI"), ("2", "Quitar la fuga", "27 variables físicas"),
         ("3", "Partir por estrella", "60 / 20 / 20"), ("4", "Tres modelos", "logística · bosque · boosting"),
         ("5", "Explicar", "permutación"), ("6", "Calibrar", "Platt"), ("7", "Decidir", "20 noches")]


def p05_flujo():
    seccion("03 · Flujo de trabajo")
    st.title("Siete pasos, la prueba se mira una sola vez")
    for col, (n, titulo, detalle) in zip(st.columns(len(PASOS)), PASOS):
        with col:
            st.markdown(f'<div class="paso"><div class="p-num">{n}</div><div class="p-titulo">{titulo}</div>'
                        f'<div class="t-detalle">{detalle}</div></div>', unsafe_allow_html=True)
    st.markdown("")
    etapa = st.select_slider("Dónde entra el modelo en el camino de un planeta", options=list(range(len(F.ETAPAS))),
                             value=5, format_func=lambda i: F.ETAPAS[i][0])
    grafica(figura("fig_proceso", etapa), "proceso")
    guion_de(5)


def p06_datos():
    seccion("04 · Los datos")
    st.title("La tabla KOI de la NASA")
    a, b, c, d = st.columns(4)
    with a:
        cifra("9.564", "KOI · 153 columnas")
    with b:
        cifra("7.587", "con respuesta (63,8 % falsos positivos)", "rojo")
    with c:
        cifra("1.977", "candidatos para decidir", "amarillo")
    with d:
        cifra("27", "variables físicas", "verde")
    c1, c2 = st.columns([1, 1.35])
    with c1:
        grafica(figura("fig_clases"), "clases")
    with c2:
        modo = st.radio("Partir", ["Por fila", "Por estrella"], index=0, horizontal=True)
        fig, partidas = figura("fig_particion", modo == "Por estrella")
        grafica(fig, "particion")
        if partidas:
            st.error(f"{partidas} estrellas quedan en dos partes: el modelo vería en prueba estrellas que ya conoce.")
        else:
            st.success("Ninguna estrella en dos partes: la prueba mide estrellas nuevas.")
    st.caption("NASA Exoplanet Archive, tabla KOI cumulative (DOI 10.26133/NEA4). La partición del dibujo es simulada.")
    guion_de(6)


def p07_resultados():
    seccion("05 · Resultados")
    st.title("Gradient boosting: casi perfecto en prueba")
    c1, c2 = st.columns(2)
    with c1:
        grafica(figura("fig_barras", ["Regresión<br>logística", "Bosque<br>aleatorio", "Gradient<br>boosting",
                                      "Línea base:<br>radio"],
                       [0.984, 0.993, 0.995, 0.658], [F.TENUE, F.TENUE, F.CURVA, F.ROJO],
                       "AUC en validación", rango=[0.5, 1.06], linea=(0.85, "meta: 0,85")), "auc")
    with c2:
        grafica(figura("fig_barras", ["Modelo", "Línea base:<br>menor radio", "Al azar<br>(promedio)"],
                       [0, 18, 12.7], [F.VERDE, F.ROJO, F.TENUE], "Noches perdidas entre las 20 primeras (prueba)",
                       rango=[0, 21], formato="{:.1f}", linea=(2, "meta: ≤ 2"), pos_linea="top left"), "fp20")
    a, b, c = st.columns(3)
    with a:
        cifra("0,994", "AUC en prueba, con estrellas que nunca vio")
    with b:
        cifra("0 vs 18", "noches perdidas: modelo frente a ordenar por tamaño", "verde")
    with c:
        cifra("0,025", "Brier: la probabilidad está calibrada")
    guion_de(7)


def p08_dato():
    seccion("05 · El dato que dio valor")
    st.title("¿Demasiado bueno para ser cierto?")
    t1, t2, t3 = st.tabs(["🧪 ¿Hay fuga?", "🔬 ¿Qué lo delata?", "🤖 ¿A quién imita?"])
    with t1:
        c1, c2 = st.columns([1.6, 1])
        with c1:
            grafica(figura("fig_barras", ["Completo<br>(27)", "Sin centroide<br>(24)", "8 rasgos<br>físicos",
                                          "Etiqueta<br>barajada"],
                           [0.995, 0.983, 0.970, 0.509], [F.CURVA, F.CURVA, F.CURVA, F.ROJO],
                           "AUC en validación con cambios controlados", rango=[0.4, 1.08],
                           linea=(0.658, "radio: 0,658"), alto=400,
                           errores=[(0, 0), (0, 0), (0, 0), (0.509 - 0.475, 0.545 - 0.509)]), "fuga")
        with c2:
            st.markdown("<br>", unsafe_allow_html=True)
            cifra("0,509", "con la etiqueta barajada: una moneda", "rojo")
            st.markdown("")
            cifra("0,970", "con solo 8 rasgos físicos", "verde")
            st.markdown('<div class="grande" style="margin-top:1rem">No hay fuga: <b>es física</b>.</div>',
                        unsafe_allow_html=True)
    with t2:
        c1, c2 = st.columns([1.6, 1])
        with c1:
            grafica(figura("fig_barras", ["Forma y tamaño<br>del tránsito", "Centroide", "Calidad de la<br>detección",
                                          "Sistema", "Estrella", "Órbita"],
                           [0.125, 0.090, 0.028, 0.003, 0.003, 0.001],
                           [F.CURVA, F.CURVA, F.TENUE, F.TENUE, F.TENUE, F.TENUE],
                           "Caída del AUC al desordenar cada familia", rango=[0, 0.15], alto=400), "familias")
        with c2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            st.markdown('<div class="grande">🌗 <b>Forma y tamaño</b> → binaria eclipsante<br><br>'
                        '✨ <b>Centroide</b> → binaria de fondo<br><br>Lo mismo que dice la teoría.</div>',
                        unsafe_allow_html=True)
    with t3:
        a, b, c = st.columns(3)
        with a:
            cifra("96,9 %", "de coincidencia con el Robovetter de la NASA", "amarillo")
        with b:
            cifra("10", "de 7.587: los únicos casos en que la etiqueta final y el Robovetter difieren", "amarillo")
        with c:
            cifra("1.977 / 1.977", "candidatos que ya pasaron el Robovetter", "rojo")
        st.markdown("")
        st.warning("El 0 de la prueba **no se traslada** a los candidatos: el modelo **prioriza, no confirma**.")
    guion_de(8)


def p09_demo():
    seccion("06 · Demostración")
    st.title("Las 20 noches")
    t1, t2 = st.tabs(["🗓️ La lista", "🎛️ Tablero en vivo"])
    with t1:
        c1, c2 = st.columns([1.5, 1])
        with c1:
            grafica(figura("fig_radios_lista"), "radios")
        with c2:
            tabla = pd.DataFrame([(f[0], f[1], coma(f[2], 3), coma(f[3], 1)) for f in F.LISTA_20],
                                 columns=["puesto", "candidato", "P(planeta)", "radio (R⊕)"])

            def resaltar(fila):
                if fila["puesto"] <= 8:
                    return ["background-color: rgba(105,219,124,0.14)"] * len(fila)
                if fila["puesto"] == 9:
                    return ["background-color: rgba(255,107,107,0.22)"] * len(fila)
                return [""] * len(fila)
            st.dataframe(tabla.style.apply(resaltar, axis=1), hide_index=True, height=420)
        a, b, c = st.columns(3)
        with a:
            cifra("20", "estrellas distintas", "azul")
        with b:
            cifra("1 a 8", "no cambian al quitar la metalicidad", "verde")
        with c:
            cifra("13 R⊕", "K06132.01: pedir velocidad radial", "rojo")
    with t2:
        _tablero()
    guion_de(9)


def p10_futuro():
    seccion("07 · Trabajo futuro")
    st.title("De priorizar a validar")
    a, b, c, d = st.columns(4)
    with a:
        tarjeta("🧮", "Validar", "TRICERATOPS o vespa con la curva completa")
    with b:
        tarjeta("🔭", "Observar", "velocidad radial para medir la masa")
    with c:
        tarjeta("📈", "Curva de luz", "entrenar con la señal, no solo con el ajuste")
    with d:
        tarjeta("🛰️", "TESS", "llevar el método a la misión siguiente")
    guion_de(10)


def p11_respuesta():
    seccion("La respuesta")
    st.markdown('<div class="titular" style="text-align:center">Sí se puede ordenar.</div>', unsafe_allow_html=True)
    st.markdown("")
    a, b, c = st.columns(3)
    with a:
        cifra("0,994", "AUC en prueba")
    with b:
        cifra("0 vs 18", "noches perdidas frente a ordenar por tamaño", "verde")
    with c:
        cifra("20", "noches asignadas, en estrellas distintas", "amarillo")
    st.markdown("")
    st.markdown('<div class="grande" style="text-align:center">Con dos condiciones: <b>prioriza, no confirma</b> · '
                'confío en <b>el orden</b>, no en perder cero noches.</div>', unsafe_allow_html=True)
    st.markdown('<div class="titular" style="text-align:center;margin-top:2rem">¡Gracias!</div>',
                unsafe_allow_html=True)
    st.caption("Cuaderno y presentación: github.com/lplatab/Portafolio_Taller_CD_ML (carpeta exoplanetas)")
    guion_de(11)


PRINCIPALES = [
    ("1 · Pregunta de investigación", p01_pregunta),
    ("2 · Motivación: el tránsito", p02_transito),
    ("3 · Motivación: los impostores", p03_impostores),
    ("4 · Justificación y objetivo", p04_justificacion),
    ("5 · Flujo de trabajo", p05_flujo),
    ("6 · Los datos", p06_datos),
    ("7 · Resultados", p07_resultados),
    ("8 · El dato que dio valor", p08_dato),
    ("9 · Demostración", p09_demo),
    ("10 · Trabajo futuro", p10_futuro),
    ("11 · La respuesta", p11_respuesta),
]
# Para preguntas: el detalle que no cabe en 15 minutos.
ANEXOS = [
    ("Anexo · Cómo se detecta", d_deteccion),
    ("Anexo · El tránsito con ecuaciones", d_transito),
    ("Anexo · Los datos en detalle", d_datos),
    ("Anexo · Los modelos en detalle", d_predecir),
    ("Anexo · Qué delata a un falso positivo", d_explicar),
    ("Anexo · Prueba de fuga", d_fuga),
    ("Anexo · Lista completa y costos", d_decidir),
    ("Anexo · Riesgos", d_riesgos),
    ("Anexo · Conclusiones en detalle", d_futuro),
]
DIAPOSITIVAS = PRINCIPALES + ANEXOS


def activas():
    return DIAPOSITIVAS if st.session_state.get("anexos", False) else PRINCIPALES


# =========================================================================== navegación
if "i" not in st.session_state:
    if st.query_params.get("anexos") == "1":
        st.session_state.anexos = True
    try:
        st.session_state.i = min(max(int(st.query_params.get("d", 0)), 0), len(activas()) - 1)
    except ValueError:
        st.session_state.i = 0
    st.session_state.nav = st.session_state.i


def _ir(i):
    st.session_state.i = min(max(i, 0), len(activas()) - 1)
    st.session_state.nav = st.session_state.i


def _desde_menu():
    st.session_state.i = st.session_state.nav


def _cambiar_recorrido():
    """Al mostrar u ocultar los anexos se queda en la misma diapositiva si sigue; si no, vuelve a la última principal."""
    actual = st.session_state.get("actual", DIAPOSITIVAS[0][0])
    nombres = [d[0] for d in activas()]
    _ir(nombres.index(actual) if actual in nombres else len(PRINCIPALES) - 1)


with st.sidebar:
    st.markdown("## 🪐 Exoplanetas")
    st.toggle("Mostrar anexos (para preguntas)", key="anexos", on_change=_cambiar_recorrido,
              help="El recorrido principal son 11 diapositivas para 13 minutos. Los anexos traen el detalle.")
    LISTA = activas()
    N = len(LISTA)
    if st.session_state.i > N - 1:
        _ir(N - 1)
    st.radio("Diapositivas", list(range(N)), key="nav", format_func=lambda i: LISTA[i][0],
             on_change=_desde_menu)
    st.caption("Teclas: AvPág (siguiente) y RePág (anterior), como un control de presentaciones.")
    st.caption("Datos: NASA Exoplanet Archive, tabla KOI cumulative (DOI 10.26133/NEA4). Las animaciones son simuladas.")

i = st.session_state.i
st.session_state.actual = LISTA[i][0]
st.progress((i + 1) / N)
LISTA[i][1]()

st.markdown("")
a, b, c = st.columns([1, 4, 1])
with a:
    st.button("← Anterior", on_click=_ir, args=(i - 1,), disabled=i == 0, shortcut="PageUp", width="stretch")
with b:
    st.markdown(f"<div style='text-align:center;color:#8892A6;padding-top:0.4rem'>{i + 1} / {N} · "
                f"{LISTA[i][0]}</div>", unsafe_allow_html=True)
with c:
    st.button("Siguiente →", on_click=_ir, args=(i + 1,), disabled=i == N - 1, shortcut="PageDown", type="primary",
              width="stretch")
