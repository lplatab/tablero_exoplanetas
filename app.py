"""Presentación del proyecto final · Exoplanetas · ¿planeta o impostor?

Diapositivas interactivas en Streamlit. Correr con:
    pip install -r requirements.txt
    streamlit run app.py
Navegación: barra lateral, botones Anterior / Siguiente o las teclas RePág / AvPág (las que envía un control
de presentaciones).
"""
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
    with st.expander("🗒️ Guion para exponer"):
        st.markdown(texto)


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
</style>
""", unsafe_allow_html=True)


def cifra(valor, pie, clase="azul"):
    st.markdown(f'<div class="cifra {clase}">{valor}</div><div class="cifra-pie">{pie}</div>',
                unsafe_allow_html=True)


# =========================================================================== diapositivas
def d_portada():
    st.markdown("### Proyecto final · Taller en Ciencia de Datos y Aprendizaje Automático")
    st.title("¿Planeta o impostor? 20 noches de telescopio para 1.977 candidatos de Kepler")
    c1, c2 = st.columns([1.15, 1])
    with c1:
        st.markdown("""
<div class="grande">
Kepler no ve planetas. Ve <b>estrellas que pierden un poco de brillo</b> cada cierto tiempo.<br><br>
Muchas cosas distintas de un planeta producen caídas parecidas. Un comité tiene
<b class="amarillo">20 noches de telescopio</b> y debe decidir <b>a qué candidatos apuntar</b>.<br><br>
<b>La pregunta:</b> ¿cómo ordenar los candidatos para desperdiciar el menor número de noches en impostores?
</div>""", unsafe_allow_html=True)
        st.markdown("")
        st.markdown("**Luis Alberto Plata Bonilla** · Especialización en Estadística, énfasis en Ciencia de Datos · "
                    "UNAL sede Manizales · 2026-II  \nProf. Carlos Manuel Orrego Franco")
    with c2:
        grafica(figura("fig_sistema", [dict(nombre="", periodo=4.0, radio_dibujo=1.0, a_r=4.5, k=0.11, color="#4FC3F7",
                                    t0=1.0)], 12.0, titulo_curva="Una estrella que pierde brillo"), "portada")
        nota_simulada()
    st.markdown("**Hoja de ruta:** por qué importa → el tránsito → cómo se detecta → los impostores → los datos → predecir → "
                "explicar → ¿hay fuga? → decidir las 20 noches → riesgos → qué sigue")
    guion("""
- Empezar con la idea central: Kepler mide brillo, no ve planetas.
- La decisión es concreta: 20 noches. Cada noche gastada en un impostor es una noche perdida.
- La métrica de decisión es cuántos falsos positivos quedan entre los 20 primeros de la lista.
- Pulsar ▶ en la animación mientras se habla: el punto amarillo marca el brillo en cada momento.
""")


def d_justificacion():
    st.title("Justificación y objetivo")
    c1, c2 = st.columns([1.25, 1])
    with c1:
        st.subheader("¿Por qué este problema?")
        st.markdown("""
<div class="grande">
<b>En la práctica:</b> una lista bien ordenada <b class="amarillo">ahorra noches de telescopio</b>, y una
probabilidad calibrada le dice al comité <b>cuántas noches puede esperar perder</b>.<br><br>
<b>En estadística:</b> reúne en un caso real cuatro dificultades que en los cursos se ven por separado.
</div>""", unsafe_allow_html=True)
        st.markdown("""
1. **Fuga de información:** `koi_score` y las banderas `koi_fpflag_*` salen de la misma revisión que produjo
   la etiqueta. Con ellas el acierto sería casi perfecto e inútil para un candidato nuevo.
2. **Observaciones dependientes:** 938 estrellas tienen más de un KOI y comparten sus parámetros; partir por
   fila sobreestimaría el desempeño.
3. **Poblaciones distintas:** los candidatos tienen señales más débiles que los objetos ya etiquetados.
4. **La métrica que importa** no es la exactitud sino cuántos falsos positivos quedan en la cabeza de la lista:
   obliga a pensar en ordenamiento y calibración.
""")
    with c2:
        st.subheader("Objetivo general")
        st.info("Construir y evaluar un modelo estadístico que estime la probabilidad de que un objeto de interés "
                "de Kepler sea un falso positivo, y usarlo para proponer, con su incertidumbre, la asignación de "
                "20 noches de telescopio entre los candidatos pendientes.")
        st.subheader("Metodología, en una línea")
        st.markdown("""
- Partición 60/20/20 **por estrella** y 27 variables físicas, sin las columnas que filtran la respuesta.
- **Regresión logística, bosque aleatorio y gradient boosting**, afinados con validación cruzada agrupada por estrella.
- **Importancia por permutación** y dependencia parcial para explicar.
- **Calibración de Platt** y costo de cada error para decidir.
""")
        st.caption("Datos: NASA Exoplanet Archive, tabla KOI cumulative (DOI 10.26133/NEA4): 9.564 KOI, 153 columnas.")
    guion("""
- Esta es la diapositiva que el comité pidió destacar: dedicarle cerca de un minuto y medio.
- Decir en una frase por qué lo escogí (motivación personal, por ejemplo como ingeniero electrónico que trabaja con
  señales medidas por un instrumento). Esa frase es mía y no está escrita en la diapositiva.
- La metodología solo se menciona: los detalles están en el documento y en el cuaderno.
""")


def d_transito():
    st.title("1 · El tránsito: un planeta que tapa un poco de su estrella")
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
    st.title("2 · Cómo se detecta un exoplaneta")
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


def d_impostores():
    st.title("3 · Los impostores: qué más puede hacer caer el brillo")
    st.markdown("Cada impostor rompe las leyes del tránsito de una manera reconocible, y esa violación queda en una "
                "columna de la tabla. Las cifras salen de los KOI etiquetados (formulación del proyecto).")
    t1, t2, t3, t4 = st.tabs(["🌗 Binaria eclipsante", "✨ Binaria de fondo (contaminación)",
                              "⚖️ Densidad incoherente", "🪐🪐 Sistemas múltiples (huella inversa)"])
    with t1:
        c1, c2 = st.columns([3, 1.1])
        with c2:
            b_bin = st.slider("Parámetro de impacto de la compañera", 0.0, 1.5, 0.3, 0.05,
                              help="Con valores altos el eclipse es rasante y la caída toma forma de V.")
        fig, (p1, p2) = figura("fig_binaria", b=b_bin)
        with c1:
            grafica(fig, "binaria")
        with c2:
            st.markdown(f"Eclipse primario: **{coma(p1, 1)} %**  \nEclipse secundario: **{coma(p2, 1)} %**")
            st.markdown("Un planeta de ese tamaño tendría k = √δ ≈ "
                        f"**{coma(np.sqrt(max(p1, 0) / 100), 2)}**: demasiado grande.")
        a, b, c = st.columns(3)
        with a:
            cifra("99,7 %", "de los 1.365 KOI con k = Rp/R* > 0,3 son falsos positivos", "rojo")
        with b:
            cifra("98,9 %", "de los KOI con radio mayor que 15 R⊕ (28,5 % de los etiquetados) son falsos positivos",
                  "rojo")
        with c:
            st.markdown("**Cómo se delata:** tapa una fracción enorme del disco, el eclipse es en **V** (b alto) y, si "
                        "el algoritmo toma los dos eclipses como tránsitos de un mismo «planeta», los **pares y los "
                        "impares tienen profundidades distintas** (`koi_bin_oedp_sig`).")
        nota_simulada()
    with t2:
        fig, d_obs, desplaz, f_bg, prof_bg = figura("fig_fondo")
        grafica(fig, "fondo")
        a, b, c = st.columns(3)
        with a:
            st.latex(r"\delta_{\text{obs}}=\delta\,\frac{F_{\text{fondo}}}{F_{\text{total}}}")
            st.markdown(f"Aquí: un eclipse de {coma(100 * prof_bg, 0)} % en una estrella que aporta "
                        f"{coma(100 * f_bg / (1 + f_bg), 1)} % de la luz se ve como una caída de **{coma(d_obs, 1)} %**: "
                        "parece un planeta.")
        with b:
            cifra("93,1 %", "de los 2.623 KOI con desplazamiento del centroide (koi_dikco_msky) mayor que 1″ son "
                            "falsos positivos", "rojo")
        with c:
            st.markdown("**Cómo se delata:** la imagen de diferencia (fuera del tránsito menos dentro) muestra **de "
                        "dónde sale la luz que falta**. Si ese punto no coincide con la estrella del catálogo (✕ azul), "
                        "el **centroide se movió** (Bryson y cols., 2013).")
        nota_simulada()
    with t3:
        c1, c2 = st.columns([3, 1.1])
        with c2:
            t_esp = fz.duracion_horas(20.0, fz.a_sobre_r(20.0), 0.02, 0.0)
            t_obs = st.slider("Duración observada del tránsito (horas)", float(round(t_esp, 1)), 25.0,
                              float(round(2.6 * t_esp, 1)), 0.1)
            factor = t_obs / t_esp
            rho_cat = fz.RHO_SOL
            rho_tr = rho_cat / factor ** 3
            st.markdown(f"Periodo: 20 días. El catálogo dice que la estrella es como el Sol (**{coma(rho_cat, 2)} g/cm³**), "
                        f"así que el tránsito debería durar **{coma(t_esp, 1)} h**.")
            st.markdown(f"Con {coma(t_obs, 1)} h, la curva de luz implica **{coma(rho_tr, 3)} g/cm³**: "
                        f"**{coma(rho_cat / rho_tr, 1)} veces** menos densa.")
            if rho_cat / rho_tr > 10:
                st.error("Difieren en más de un orden de magnitud: sospechoso.")
            else:
                st.success("Diferencia menor que un orden de magnitud.")
        with c1:
            grafica(figura("fig_densidad", factor), "densidad")
        a, b = st.columns([1, 2])
        with a:
            cifra("86,3 %", "de los 1.961 KOI cuya densidad del tránsito y la del catálogo difieren en más de un orden "
                            "de magnitud son falsos positivos", "rojo")
        with b:
            st.markdown("**Cómo se delata:** con el periodo y la duración, la tercera ecuación del tránsito da la densidad "
                        "de la estrella (`koi_srho`). Si la señal viene de **otra estrella**, esa densidad no coincide con "
                        "la de los parámetros estelares del catálogo.")
        nota_simulada()
    with t4:
        grafica(figura("fig_sistema", [
            dict(nombre="b", periodo=3.0, radio_dibujo=0.8, a_r=4.0, k=0.08, color="#4FC3F7", t0=0.8),
            dict(nombre="c", periodo=5.5, radio_dibujo=1.25, a_r=6.0, k=0.12, color="#69DB7C", t0=2.0),
            dict(nombre="d", periodo=10.0, radio_dibujo=1.75, a_r=9.0, k=0.06, color="#DA77F2", t0=4.0)],
            20.0, titulo_curva="Tres juegos de tránsitos en la misma estrella", dt=20 / 170), "multiple")
        a, b, c = st.columns(3)
        with a:
            cifra("19,1 %", "de falsos positivos entre los KOI de estrellas con más de un KOI (koi_count > 1)", "verde")
        with b:
            cifra("77,8 %", "de falsos positivos entre los KOI solitarios", "rojo")
        with c:
            st.markdown("**La huella inversa:** es muy difícil que varios impostores independientes coincidan en la misma "
                        "estrella con periodos distintos. Casi todos los candidatos en sistemas múltiples son planetas "
                        "(Lissauer y cols., 2012).")
        nota_simulada()
    guion("""
- Binaria eclipsante: mover el impacto a 1,3 para mostrar el eclipse en V. Señalar que los eclipses 1 y 3
  son más profundos que el 2 y el 4.
- Binaria de fondo: la caída se diluye y parece un planeta; la imagen de diferencia delata de dónde sale la luz.
- Densidad: misma órbita, la estrella grande y poco densa hace un tránsito más largo.
- Sistemas múltiples: el único rasgo que empuja hacia «planeta».
""")


def d_datos():
    st.title("4 · Los datos: la tabla KOI de la NASA")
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
    st.title("5 · Predecir: tres modelos frente a la línea base")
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
                                 linea=(2, "meta: ≤ 2")), "fp20")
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
    st.title("6 · Explicar: qué delata a un falso positivo")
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
    st.title("7 · ¿Un AUC de 0,995 es demasiado bueno? La prueba de fuga")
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
    st.title("8 · Decidir: la lista de 20 noches")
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
    st.title("9 · Riesgos: qué tan en serio tomar el 0 de la prueba")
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
                    "que comparar los escenarios de impostor con la curva de luz completa (siguiente diapositiva).")
    guion("""
- El riesgo principal: la etiqueta y el Robovetter son casi lo mismo, y el modelo los imita.
- Los candidatos tienen señal más débil, pero la lista de 20 vive en la zona de señal donde la prueba es representativa.
- Error corregido en el camino: una primera revisión decía que se mantenían los 15 primeros al quitar la metalicidad;
  la tabla de la celda 5.2 mostró que solo los 8 primeros son estables.
""")


def d_futuro():
    st.title("10 · Qué sigue y conclusiones")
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


DIAPOSITIVAS = [
    ("Portada y pregunta", d_portada),
    ("Justificación y objetivo", d_justificacion),
    ("1 · El tránsito", d_transito),
    ("2 · Cómo se detecta", d_deteccion),
    ("3 · Los impostores", d_impostores),
    ("4 · Los datos", d_datos),
    ("5 · Predecir", d_predecir),
    ("6 · Explicar", d_explicar),
    ("7 · Prueba de fuga", d_fuga),
    ("8 · Decidir: 20 noches", d_decidir),
    ("9 · Riesgos", d_riesgos),
    ("10 · Qué sigue", d_futuro),
]
# Recorrido corto para la presentación del Trabajo Final ante el comité (máximo 15 minutos con preguntas):
# título, justificación y objetivo, el fenómeno, datos y fuente, hallazgos, decisión y conclusiones.
CORTO = ["Portada y pregunta", "Justificación y objetivo", "1 · El tránsito", "3 · Los impostores", "4 · Los datos",
         "5 · Predecir", "8 · Decidir: 20 noches", "10 · Qué sigue"]


def activas():
    if st.session_state.get("corto", False):
        return [d for d in DIAPOSITIVAS if d[0] in CORTO]
    return DIAPOSITIVAS


# =========================================================================== navegación
if "i" not in st.session_state:
    if st.query_params.get("corto") == "1":
        st.session_state.corto = True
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
    """Al cambiar de recorrido se queda en la misma diapositiva si existe en el nuevo; si no, en la anterior que sí."""
    actual = st.session_state.get("actual", DIAPOSITIVAS[0][0])
    nombres = [d[0] for d in activas()]
    orden = [d[0] for d in DIAPOSITIVAS]
    previas = [n for n in orden[:orden.index(actual) + 1] if n in nombres] if actual in orden else []
    _ir(nombres.index(previas[-1]) if previas else 0)


with st.sidebar:
    st.markdown("## 🪐 Exoplanetas")
    st.toggle("Recorrido corto (15 min, comité)", key="corto", on_change=_cambiar_recorrido,
              help="Deja 8 diapositivas en el orden que sugirió la coordinación: título, justificación, objetivo, "
                   "metodología mencionada, datos y fuente, hallazgos, conclusiones y trabajos futuros.")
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
