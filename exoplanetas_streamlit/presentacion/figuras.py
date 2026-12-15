"""Figuras y animaciones (Plotly) de la presentación. Todas las curvas son simuladas e ilustrativas."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import fisica as fz

# ---------------------------------------------------------------- estilo
FONDO = "#0B1020"   # fondo propio: las gráficas se leen igual con el tema claro u oscuro
TEXTO = "#E8ECF4"
TENUE = "#8892A6"
CURVA = "#4FC3F7"
ROJO = "#FF6B6B"
VERDE = "#69DB7C"
AMARILLO = "#FFD43B"
PLANETA = "#1B1F2A"
BORDE_PLANETA = "#C9D1E0"
CAPAS_ESTRELLA = ["#7A3E00", "#B85C00", "#E07B00", "#F59F00", "#FAB005", "#FCC419", "#FFE066", "#FFF3BF"]
CAPAS_NARANJA = ["#5C1F00", "#8A2E00", "#B23A00", "#D9480F", "#F76707", "#FF922B", "#FFA94D"]


def _estilo(fig, alto=460):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor=FONDO, plot_bgcolor=FONDO, height=alto,
        font=dict(color=TEXTO, size=14), margin=dict(l=10, r=10, t=50, b=10), showlegend=False,
        separators=",.")
    for a in fig.layout.annotations:          # títulos de las subgráficas
        if a.yref == "paper" and a.y == 1.0 and a.yanchor == "bottom":
            a.font = dict(size=13, color=TEXTO)
    return fig


def _controles(n_frames, ms=60, etiquetas=None, mostrar_deslizador=False, y_botones=-0.2):
    """Botones de reproducir/pausar y deslizador para recorrer la animación."""
    botones = dict(
        type="buttons", direction="left", showactive=False, x=0.0, y=y_botones, xanchor="left", yanchor="top",
        pad=dict(r=10, t=0), bgcolor="#2B3245", font=dict(color=TEXTO),
        buttons=[
            dict(label="▶ Reproducir", method="animate",
                 args=[None, dict(frame=dict(duration=ms, redraw=True), transition=dict(duration=0),
                                  fromcurrent=True, mode="immediate")]),
            dict(label="❚❚ Pausa", method="animate",
                 args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate",
                                    transition=dict(duration=0))]),
            dict(label="↺ Reiniciar", method="animate",
                 args=[["0"], dict(frame=dict(duration=0, redraw=True), mode="immediate",
                                   transition=dict(duration=0))]),
        ])
    menus = [botones]
    sliders = []
    if mostrar_deslizador:
        pasos = [dict(method="animate", label=(etiquetas[i] if etiquetas else ""),
                      args=[[str(i)], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                           transition=dict(duration=0))])
                 for i in range(n_frames)]
        sliders = [dict(active=0, steps=pasos, x=0.22, len=0.78, y=y_botones + 0.02, yanchor="top",
                        pad=dict(t=0, b=0), currentvalue=dict(visible=False), tickcolor=FONDO,
                        font=dict(color=FONDO), bgcolor="#2B3245", activebgcolor=CURVA)]
    return menus, sliders


def _poligono(cx, cy, r, color, borde=None, n=60, nombre=None):
    x, y = fz.circulo(cx, cy, r, n)
    return go.Scatter(x=x, y=y, mode="lines", fill="toself", fillcolor=color,
                      line=dict(color=borde or color, width=1 if borde else 0), hoverinfo="skip", name=nombre)


def _interpolar(capas, n=18):
    """Más anillos intermedios entre los colores dados, para que el degradado se vea suave."""
    rgb = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in capas], dtype=float)
    pos = np.linspace(0, 1, len(capas))
    nuevo = np.linspace(0, 1, n)
    mezcla = np.column_stack([np.interp(nuevo, pos, rgb[:, j]) for j in range(3)])
    return ["#%02X%02X%02X" % tuple(int(round(v)) for v in fila) for fila in mezcla]


def _estrella(cx, cy, r, capas=CAPAS_ESTRELLA, xref=None):
    """Disco estelar con oscurecimiento hacia el borde, dibujado como anillos concéntricos."""
    capas = _interpolar(capas)
    n = len(capas)
    return [_poligono(cx, cy, r * (1 - i / n), c) for i, c in enumerate(capas)]


def _ejes_cielo(fig, fila, col, rango):
    fig.update_xaxes(range=rango[0], visible=False, row=fila, col=col)
    fig.update_yaxes(range=rango[1], visible=False, scaleanchor=f"x{'' if (fila, col) == (1, 1) else col}",
                     scaleratio=1, row=fila, col=col)


# ================================================================ 1. sistema visto desde arriba
def fig_sistema(planetas, dias, b=0.0, titulo_curva="Curva de luz que mide Kepler", dt=None, alto=470, compacto=False):
    """Planetas en órbita vistos desde arriba, con la curva de luz sincronizada.

    planetas: lista de dict con nombre, periodo (días), radio_dibujo (órbita en el dibujo), a_r (para la luz),
    k (Rp/R*), color, t0 (día del primer tránsito).
    """
    dt = dt or dias / 160
    ventanas = []
    for p in planetas:
        medio = fz.duracion_horas(p["periodo"], p["a_r"], p["k"], b) / 24 / 2 * 1.5
        n = 0
        while p["t0"] + n * p["periodo"] - medio < dias:
            c = p["t0"] + n * p["periodo"]
            ventanas.append((c - medio, c + medio))
            n += 1
    t = fz.tiempos_con_camara_lenta(dias, dt, ventanas, factor=5)

    # curva de luz fina (para el trazo de fondo) y en los tiempos de los cuadros
    def flujo(tt):
        caida = np.zeros_like(tt)
        for p in planetas:
            th = 2 * np.pi * (tt - p["t0"]) / p["periodo"]
            x = p["a_r"] * np.sin(th)
            d = np.sqrt(x ** 2 + b ** 2)
            delante = np.cos(th) > 0
            caida += np.where(delante, fz.caida_por_planeta(d, p["k"]), 0)
        return 100 * (1 - caida)

    tf = np.linspace(0, dias, 3000)
    tf = np.union1d(tf, t)
    ff = flujo(tf)
    t = np.round(t, 4)
    fq = np.round(flujo(t), 4)

    # compacto: para columnas angostas (portada); separa más los paneles y pone el % en las marcas del eje
    fig = make_subplots(rows=1, cols=2, column_widths=([0.38, 0.62] if compacto else [0.36, 0.64]), horizontal_spacing=0.17 if compacto else 0.1,
                        subplot_titles=(("Desde arriba" if compacto else "Vista desde arriba"), titulo_curva))
    # línea de visión hacia la Tierra
    r_est = 0.32
    rmax = max(p["radio_dibujo"] for p in planetas) + 0.35
    fig.add_trace(go.Scatter(x=[-r_est, r_est, r_est, -r_est, -r_est], y=[0, 0, -rmax, -rmax, 0], fill="toself", mode="lines",
                             fillcolor="rgba(79,195,247,0.10)", line=dict(width=0), hoverinfo="skip"), 1, 1)
    for p in planetas:
        x, y = fz.circulo(0, 0, p["radio_dibujo"], 120)
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color=p["color"], width=1, dash="dot"),
                                 opacity=0.6, hoverinfo="skip"), 1, 1)
    for tr in _estrella(0, 0, r_est):
        fig.add_trace(tr, 1, 1)
    i_planetas = len(fig.data)

    def pos(tt):
        xs, ys = [], []
        for p in planetas:
            th = 2 * np.pi * (tt - p["t0"]) / p["periodo"]
            xs.append(p["radio_dibujo"] * np.sin(th))
            ys.append(-p["radio_dibujo"] * np.cos(th))
        return xs, ys

    xs, ys = pos(t[0])
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers+text", text=[p["nombre"] for p in planetas],
                             textposition="top center", textfont=dict(color=TEXTO, size=12),
                             marker=dict(size=[10 + 60 * p["k"] for p in planetas],
                                         color=[p["color"] for p in planetas],
                                         line=dict(color="white", width=1)), hoverinfo="skip"), 1, 1)
    fig.add_annotation(x=0, y=-rmax - 0.02, yanchor="top", text="↓ hacia la Tierra<br>(dibujo sin escala)", showarrow=False,
                       font=dict(color=CURVA, size=12), row=1, col=1)

    # curva de luz
    fig.add_trace(go.Scatter(x=tf, y=ff, mode="lines", line=dict(color=TENUE, width=1), opacity=0.35,
                             hoverinfo="skip"), 1, 2)
    i_curva = len(fig.data)
    fig.add_trace(go.Scatter(x=t[:1], y=fq[:1], mode="lines", line=dict(color=CURVA, width=2.5),
                             hoverinfo="skip"), 1, 2)
    fig.add_trace(go.Scatter(x=t[:1], y=fq[:1], mode="markers", marker=dict(color=AMARILLO, size=11),
                             hoverinfo="skip"), 1, 2)

    frames = []
    for i, ti in enumerate(t):
        xs, ys = pos(ti)
        frames.append(go.Frame(name=str(i), traces=[i_planetas, i_curva, i_curva + 1], data=[
            go.Scatter(x=xs, y=ys),
            go.Scatter(x=t[:i + 1], y=fq[:i + 1]),
            go.Scatter(x=[ti], y=[fq[i]]),
        ]))
    fig.frames = frames

    fig.update_xaxes(range=[-rmax, rmax], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-rmax - 0.55, rmax], visible=False, scaleanchor="x", scaleratio=1, row=1, col=1)
    piso = ff.min()
    fig.update_xaxes(title_text="tiempo (días)", range=[0, dias], row=1, col=2, gridcolor="#2A3040")
    fig.update_yaxes(title_text=None if compacto else "brillo (%)", ticksuffix=" %" if compacto else None,
                     range=[piso - 0.25 * (100 - piso) - 0.05, 100.15], row=1, col=2, gridcolor="#2A3040")
    menus, sliders = _controles(len(frames), ms=45)
    _estilo(fig, alto)
    fig.update_layout(updatemenus=menus, sliders=sliders, margin=dict(l=10, r=10, t=50, b=95))
    return fig


# ================================================================ 2. el tránsito de cerca
def fig_transito(k, b, periodo, a_r, n=70, alto=440):
    """Vista desde la Tierra del disco estelar y la curva de luz del tránsito, en horas."""
    t_horas = fz.duracion_horas(periodo, a_r, k, b)
    mitad = max(t_horas, 1.0) * 0.85
    th = np.linspace(-mitad, mitad, n)                      # horas desde el centro del tránsito
    fase = 2 * np.pi * th / (periodo * 24)
    x = a_r * np.sin(fase)
    d = np.sqrt(x ** 2 + b ** 2)
    tf = np.linspace(-mitad, mitad, 600)
    df = np.sqrt((a_r * np.sin(2 * np.pi * tf / (periodo * 24))) ** 2 + b ** 2)
    ff = 1e6 * fz.caida_por_planeta(df, k)                  # caída en ppm
    fq = 1e6 * fz.caida_por_planeta(d, k)

    fig = make_subplots(rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.07,
                        subplot_titles=("Lo que vería un telescopio enorme<br>desde la Tierra",
                                        "Lo que mide Kepler:<br>el brillo total de la estrella"))
    for tr in _estrella(0, 0, 1):
        fig.add_trace(tr, 1, 1)
    # trayectoria del planeta
    fig.add_trace(go.Scatter(x=[-1.7, 1.7], y=[b, b], mode="lines", line=dict(color=TENUE, dash="dot", width=1),
                             hoverinfo="skip"), 1, 1)
    i_pl = len(fig.data)
    px, py = fz.circulo(x[0], b, k, 50)
    fig.add_trace(go.Scatter(x=px, y=py, mode="lines", fill="toself", fillcolor=PLANETA,
                             line=dict(color=BORDE_PLANETA, width=1), hoverinfo="skip"), 1, 1)

    fig.add_trace(go.Scatter(x=tf, y=-ff, mode="lines", line=dict(color=TENUE, width=1), opacity=0.35,
                             hoverinfo="skip"), 1, 2)
    i_c = len(fig.data)
    fig.add_trace(go.Scatter(x=th[:1], y=-fq[:1], mode="lines", line=dict(color=CURVA, width=3),
                             hoverinfo="skip"), 1, 2)
    fig.add_trace(go.Scatter(x=th[:1], y=-fq[:1], mode="markers", marker=dict(color=AMARILLO, size=12),
                             hoverinfo="skip"), 1, 2)

    frames = []
    for i in range(n):
        px, py = fz.circulo(x[i], b, k, 50)
        frames.append(go.Frame(name=str(i), traces=[i_pl, i_c, i_c + 1], data=[
            go.Scatter(x=px, y=py), go.Scatter(x=th[:i + 1], y=-fq[:i + 1]),
            go.Scatter(x=[th[i]], y=[-fq[i]])]))
    fig.frames = frames

    prof = ff.max()
    if prof > 0:
        fig.add_annotation(x=0, y=-prof, ax=0, ay=0, xref="x2", yref="y2", axref="x2", ayref="y2",
                           showarrow=True, arrowhead=2, arrowcolor=ROJO, arrowwidth=2)
        fig.add_annotation(x=0.04 * mitad, y=-prof / 2, xref="x2", yref="y2", xanchor="left", showarrow=False,
                           text=f"profundidad δ ≈ {prof:,.0f} ppm".replace(",", "."), font=dict(color=ROJO))
        fig.add_annotation(x=-t_horas / 2, y=prof * 0.12, ax=t_horas / 2, ay=prof * 0.12, xref="x2", yref="y2",
                           axref="x2", ayref="y2", showarrow=True, arrowhead=2, arrowside="end+start",
                           arrowcolor=VERDE, arrowwidth=2)
        fig.add_annotation(x=0, y=prof * 0.22, xref="x2", yref="y2", showarrow=False,
                           text=f"duración T ≈ {t_horas:.1f} h".replace(".", ","), font=dict(color=VERDE))

    fig.update_xaxes(range=[-1.75, 1.75], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-1.35, 1.35], visible=False, scaleanchor="x", scaleratio=1, row=1, col=1)
    fig.update_xaxes(title_text="horas desde la mitad del tránsito", range=[-mitad, mitad], row=1, col=2,
                     gridcolor="#2A3040")
    tope = max(prof, 50)
    fig.update_yaxes(title_text="cambio de brillo (ppm)", range=[-1.15 * tope, 0.35 * tope], row=1, col=2,
                     gridcolor="#2A3040")
    menus, sliders = _controles(n, ms=55)
    _estilo(fig, alto)
    fig.update_layout(updatemenus=menus, sliders=sliders, margin=dict(l=10, r=10, t=50, b=95))
    return fig, t_horas, prof


# ================================================================ 3. detección: plegar la curva
def fig_curva_cruda(t, flujo):
    fig = go.Figure(go.Scattergl(x=t, y=(flujo - 1) * 1e6, mode="markers",
                                 marker=dict(size=3, color=CURVA, opacity=0.55), hoverinfo="skip"))
    fig.update_xaxes(title_text="tiempo (días)", gridcolor="#2A3040")
    fig.update_yaxes(title_text="brillo (ppm)", range=[-1600, 1300], gridcolor="#2A3040")
    fig.update_layout(title="90 días de brillo de una estrella (simulado): ¿ves los tránsitos?")
    return _estilo(fig, 300)


def fig_plegada(t, flujo, periodo, real):
    fase, centros, medio = fz.plegar(t, flujo, periodo)
    fig = go.Figure()
    fig.add_trace(go.Scattergl(x=fase * periodo * 24, y=(flujo - 1) * 1e6, mode="markers",
                               marker=dict(size=3, color=TENUE, opacity=0.35), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=centros * periodo * 24, y=(medio - 1) * 1e6, mode="lines+markers",
                             line=dict(color=AMARILLO if abs(periodo - real) < 0.02 else CURVA, width=3),
                             marker=dict(size=5), hoverinfo="skip"))
    fig.update_xaxes(title_text="horas desde el centro supuesto", range=[-periodo * 12, periodo * 12],
                     gridcolor="#2A3040")
    fig.update_yaxes(title_text="brillo (ppm)", range=[-900, 600], gridcolor="#2A3040")
    fig.update_layout(title=f"Curva plegada con periodo de prueba P = {periodo:.2f} días".replace(".", ","))
    return _estilo(fig, 340)


def fig_periodograma(periodos, potencia, real):
    fig = go.Figure(go.Scatter(x=periodos, y=potencia / potencia.max(), mode="lines", line=dict(color=CURVA)))
    for m, nombre in [(1, "periodo real"), (0.5, "P/2"), (2, "2P")]:
        if periodos.min() <= real * m <= periodos.max():
            fig.add_vline(x=real * m, line=dict(color=AMARILLO if m == 1 else TENUE, dash="dot"),
                          annotation_text=nombre, annotation_font_color=AMARILLO if m == 1 else TENUE)
    fig.update_xaxes(title_text="periodo de prueba (días)", gridcolor="#2A3040")
    fig.update_yaxes(title_text="fuerza de la señal (relativa)", gridcolor="#2A3040")
    fig.update_layout(title="Búsqueda automática: probar miles de periodos")
    return _estilo(fig, 320)


ETAPAS = [
    ("Kepler mide", "≈150.000 estrellas\n2009–2013"),
    ("Curva de luz", "brillo vs. tiempo\ncada 30 min"),
    ("TCE", "caída periódica\nsignificativa"),
    ("KOI", "objeto de interés\n9.564 en la tabla"),
    ("Robovetter", "revisión\nautomática"),
    ("Candidato", "1.977 sin\nveredicto"),
    ("Validación", "vespa / TRICERATOPS\n+ seguimiento"),
    ("Planeta", "publicación\n2.748 confirmados"),
]


def fig_proceso(activa):
    """Diagrama de flujo del proceso de detección, con la etapa activa resaltada."""
    fig = go.Figure()
    n = len(ETAPAS)
    for i, (nombre, detalle) in enumerate(ETAPAS):
        x0 = i * 1.25
        color = AMARILLO if i == activa else ("#2B3245" if i > activa else "#36507A")
        fig.add_shape(type="rect", x0=x0, x1=x0 + 1.05, y0=0, y1=1, fillcolor=color,
                      line=dict(color=CURVA if i == activa else "#4A5570", width=2), layer="below")
        fig.add_annotation(x=x0 + 0.525, y=0.68, text=f"<b>{nombre}</b>", showarrow=False,
                           font=dict(color="#111" if i == activa else TEXTO, size=14))
        fig.add_annotation(x=x0 + 0.525, y=0.3, text=detalle.replace("\n", "<br>"), showarrow=False,
                           font=dict(color="#222" if i == activa else TENUE, size=11))
        if i < n - 1:
            fig.add_annotation(x=x0 + 1.22, y=0.5, ax=x0 + 1.07, ay=0.5, xref="x", yref="y", axref="x", ayref="y",
                               showarrow=True, arrowhead=2, arrowcolor=TENUE)
    # dónde entra este trabajo
    fig.add_shape(type="rect", x0=5 * 1.25 - 0.4, x1=6 * 1.25 + 1.3, y0=-0.55, y1=-0.12,
                  fillcolor="rgba(105,219,124,0.15)", line=dict(color=VERDE, dash="dot"))
    fig.add_annotation(x=5.5 * 1.25 + 0.55, y=-0.33, showarrow=False, font=dict(color=VERDE, size=12),
                       text="aquí entra este trabajo: ordenar candidatos para las 20 noches")
    fig.update_xaxes(visible=False, range=[-0.1, n * 1.25])
    fig.update_yaxes(visible=False, range=[-0.65, 1.1])
    return _estilo(fig, 230)


# ================================================================ 4. impostores
def fig_binaria(b=0.3, r_b=0.62, brillo_b=0.45, a_r=3.2, periodo=2.0, alto=470):
    """Binaria eclipsante: dos estrellas, eclipse primario profundo y secundario menos profundo."""
    dias = 2 * periodo
    # ventanas de cámara lenta en los cuatro eclipses
    medio = periodo / np.pi * (1 + r_b) / a_r / 2 * 1.4
    ventanas = [(c - medio, c + medio) for c in np.arange(0.25 * periodo, dias + 0.1, 0.5 * periodo)]
    t = fz.tiempos_con_camara_lenta(dias, dias / 110, ventanas, factor=4)

    f_a = fz.flujo_total()
    f_b = brillo_b * r_b ** 2 * fz.flujo_total()

    def estado(tt):
        th = 2 * np.pi * (tt - 0.25 * periodo) / periodo
        x = a_r * np.sin(th)
        y = b * np.cos(th)
        d = np.sqrt(x ** 2 + y ** 2)
        delante = np.cos(th) > 0           # la compañera pasa por delante de la estrella principal
        tapada_a = fz.area_solapada(d, 1.0, r_b) * fz.intensidad(np.minimum(d, 1.0))
        tapada_b = fz.area_solapada(d, 1.0, r_b) * brillo_b * (1 - fz.U1 / 3 - fz.U2 / 6)
        perdida = np.where(delante, tapada_a, tapada_b)
        return x, y, delante, 100 * (f_a + f_b - perdida) / (f_a + f_b)

    tf = np.linspace(0, dias, 2500)
    _, _, _, ff = estado(tf)
    t = np.round(t, 4)
    xq, yq, dq, fq = estado(t)
    fq = np.round(fq, 4)

    fig = make_subplots(rows=1, cols=2, column_widths=[0.4, 0.6], horizontal_spacing=0.07,
                        subplot_titles=("Dos estrellas que se eclipsan", "Curva de luz: eclipses alternos"))
    i_atras = len(fig.data)
    fig.add_trace(go.Scatter(x=[], y=[], mode="lines", fill="toself", fillcolor="#F76707",
                             line=dict(color="#FFA94D", width=1), hoverinfo="skip"), 1, 1)
    for tr in _estrella(0, 0, 1):
        fig.add_trace(tr, 1, 1)
    i_delante = len(fig.data)
    fig.add_trace(go.Scatter(x=[], y=[], mode="lines", fill="toself", fillcolor="#F76707",
                             line=dict(color="#FFA94D", width=1), hoverinfo="skip"), 1, 1)
    fig.add_trace(go.Scatter(x=tf, y=ff, mode="lines", line=dict(color=TENUE, width=1), opacity=0.35,
                             hoverinfo="skip"), 1, 2)
    i_c = len(fig.data)
    fig.add_trace(go.Scatter(x=t[:1], y=fq[:1], mode="lines", line=dict(color=CURVA, width=2.5),
                             hoverinfo="skip"), 1, 2)
    fig.add_trace(go.Scatter(x=t[:1], y=fq[:1], mode="markers", marker=dict(color=AMARILLO, size=11),
                             hoverinfo="skip"), 1, 2)

    frames = []
    for i in range(t.size):
        cx, cy = fz.circulo(xq[i], yq[i], r_b, 50)
        vacio = dict(x=[], y=[])
        atras = vacio if dq[i] else dict(x=cx, y=cy)
        delante = dict(x=cx, y=cy) if dq[i] else vacio
        frames.append(go.Frame(name=str(i), traces=[i_atras, i_delante, i_c, i_c + 1], data=[
            go.Scatter(**atras), go.Scatter(**delante), go.Scatter(x=t[:i + 1], y=fq[:i + 1]),
            go.Scatter(x=[t[i]], y=[fq[i]])]))
    fig.frames = frames

    # etiquetas de eclipses: el algoritmo los numera como tránsitos 1, 2, 3, 4 de un "planeta" de periodo P/2
    for j, c in enumerate(np.arange(0.25 * periodo, dias, 0.5 * periodo)):
        _, _, _, f_c = estado(np.array([c]))
        fig.add_annotation(x=c, y=f_c[0], yshift=-14, showarrow=False, xref="x2", yref="y2",
                           text=f"{j + 1} ({'impar' if j % 2 == 0 else 'par'})",
                           font=dict(color=ROJO if j % 2 == 0 else AMARILLO, size=12))
    fig.update_xaxes(range=[-a_r - 0.9, a_r + 0.9], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-2.2, 2.2], visible=False, scaleanchor="x", scaleratio=1, row=1, col=1)
    piso = ff.min()
    fig.update_xaxes(title_text="tiempo (días)", range=[0, dias], row=1, col=2, gridcolor="#2A3040")
    fig.update_yaxes(title_text="brillo total (%)", range=[piso - 6, 102], row=1, col=2, gridcolor="#2A3040")
    menus, sliders = _controles(len(frames), ms=55)
    _estilo(fig, alto)
    fig.update_layout(updatemenus=menus, sliders=sliders, margin=dict(l=10, r=10, t=50, b=95))
    profundidades = [100 - ff[(tf > c - 0.1) & (tf < c + 0.1)].min() for c in (0.25 * periodo, 0.75 * periodo)]
    return fig, profundidades


def _imagen_psf(fuentes, n_pix=7, tam_pix=4.0, sigma=2.0):
    """Imagen en píxeles (como la de Kepler, ~4″ por píxel) de varias fuentes puntuales."""
    from math import erf
    bordes = (np.arange(n_pix + 1) - n_pix / 2) * tam_pix
    v_erf = np.vectorize(erf)
    img = np.zeros((n_pix, n_pix))
    for x0, y0, f in fuentes:
        fx = np.diff(0.5 * (1 + v_erf((bordes - x0) / (np.sqrt(2) * sigma))))
        fy = np.diff(0.5 * (1 + v_erf((bordes - y0) / (np.sqrt(2) * sigma))))
        img += f * np.outer(fy, fx)
    centros = 0.5 * (bordes[:-1] + bordes[1:])
    return img, centros


def fig_fondo(alto=470):
    """Binaria de fondo: el eclipse diluido y la imagen de diferencia que delata a la fuente."""
    pos_bg = (6.0, 4.0)
    f_bg = 0.03
    prof_bg = 0.5
    n = 60
    th = np.linspace(-4.5, 4.5, n)                  # horas
    def eclipse(h):
        return prof_bg * np.clip((2.2 - np.abs(h)) / 1.0, 0, 1)
    fuera, centros = _imagen_psf([(0, 0, 1.0), (*pos_bg, f_bg)])
    imgs, difs, flujo = [], [], []
    for h in th:
        img, _ = _imagen_psf([(0, 0, 1.0), (*pos_bg, f_bg * (1 - eclipse(h)))])
        imgs.append(img)
        difs.append(fuera - img)
        flujo.append(100 * img.sum() / fuera.sum())
    flujo = np.array(flujo)
    zmax_dif = max(d.max() for d in difs)

    fig = make_subplots(rows=1, cols=3, column_widths=[0.3, 0.3, 0.4], horizontal_spacing=0.09,
                        subplot_titles=("Imagen de Kepler<br>(píxeles de ~4″)", "Diferencia:<br>fuera − dentro del tránsito",
                                        "Curva de luz<br>(toda la imagen)"))
    fig.add_trace(go.Heatmap(z=imgs[0], x=centros, y=centros, colorscale="Inferno", zmin=0, zmax=fuera.max(),
                             showscale=False, hoverinfo="skip"), 1, 1)
    fig.add_trace(go.Heatmap(z=difs[0], x=centros, y=centros, colorscale="Viridis", zmin=0, zmax=zmax_dif,
                             showscale=False, hoverinfo="skip"), 1, 2)
    for col in (1, 2):
        fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", marker=dict(symbol="x-thin", size=16,
                                 line=dict(color=CURVA, width=3)), hoverinfo="skip"), 1, col)
        fig.add_trace(go.Scatter(x=[pos_bg[0]], y=[pos_bg[1]], mode="markers",
                                 marker=dict(symbol="circle-open", size=18, line=dict(color=ROJO, width=2)),
                                 hoverinfo="skip"), 1, col)
    fig.add_trace(go.Scatter(x=th, y=flujo, mode="lines", line=dict(color=TENUE, width=1), opacity=0.35,
                             hoverinfo="skip"), 1, 3)
    i_c = len(fig.data)
    fig.add_trace(go.Scatter(x=th[:1], y=flujo[:1], mode="lines", line=dict(color=CURVA, width=3),
                             hoverinfo="skip"), 1, 3)
    fig.add_trace(go.Scatter(x=th[:1], y=flujo[:1], mode="markers", marker=dict(color=AMARILLO, size=11),
                             hoverinfo="skip"), 1, 3)
    frames = [go.Frame(name=str(i), traces=[0, 1, i_c, i_c + 1], data=[
        go.Heatmap(z=imgs[i]), go.Heatmap(z=difs[i]), go.Scatter(x=th[:i + 1], y=flujo[:i + 1]),
        go.Scatter(x=[th[i]], y=[flujo[i]])]) for i in range(n)]
    fig.frames = frames
    desplaz = float(np.hypot(*pos_bg))
    fig.add_annotation(x=0, y=0, ax=pos_bg[0], ay=pos_bg[1], xref="x2", yref="y2", axref="x2", ayref="y2",
                       showarrow=True, arrowhead=0, arrowcolor=ROJO, arrowwidth=2)
    fig.add_annotation(x=0, y=-centros[-1] - 0.5, xref="x2", yref="y2", showarrow=False,
                       text=f"desplazamiento ≈ {desplaz:.1f}″".replace(".", ","), font=dict(color=ROJO, size=12))
    lado = centros[-1] + 2
    fig.add_annotation(x=0, y=-3.2, xref="x", yref="y", text="estrella observada", showarrow=False,
                       font=dict(color=CURVA, size=11))
    fig.add_annotation(x=pos_bg[0], y=pos_bg[1] + 3.0, xref="x", yref="y", text="binaria de fondo",
                       showarrow=False, font=dict(color=ROJO, size=11))
    for col in (1, 2):
        fig.update_xaxes(range=[-lado, lado], showticklabels=False, showgrid=False, zeroline=False, row=1, col=col)
        fig.update_yaxes(range=[-lado, lado], showticklabels=False, showgrid=False, zeroline=False, row=1, col=col,
                         scaleanchor="x" if col == 1 else "x2", scaleratio=1)
    fig.update_xaxes(title_text="horas", row=1, col=3, gridcolor="#2A3040")
    fig.update_yaxes(title_text="brillo medido (%)", range=[flujo.min() - 0.6, 100.3], row=1, col=3,
                     gridcolor="#2A3040")
    menus, sliders = _controles(n, ms=70)
    _estilo(fig, alto)
    fig.update_layout(updatemenus=menus, sliders=sliders, margin=dict(l=10, r=10, t=50, b=95))
    return fig, 100 - flujo.min(), desplaz, f_bg, prof_bg


def fig_densidad(factor_radio, k=0.1, n=70, alto=430):
    """Mismo periodo, misma órbita, dos estrellas: la del catálogo y una más grande (menos densa).

    El planeta tarda más en cruzar la estrella grande: la duración delata una densidad distinta.
    """
    r_cat, r_obs = 1.0, factor_radio
    a = 12.0                                    # radio de la órbita en radios solares (igual para ambas)
    v = 1.0                                     # velocidad en radios solares por unidad de tiempo
    t_fin = r_obs * (1 + k) * 1.25
    t = np.linspace(-t_fin, t_fin, n)
    tf = np.linspace(-t_fin, t_fin, 500)
    sep = r_cat + r_obs + 0.9
    c1, c2 = -sep / 2 - 0.2, sep / 2

    def caida(tt, r):
        d = np.abs(v * tt) / r
        return 100 * (1 - fz.caida_por_planeta(d, k))

    f1, f2 = caida(tf, r_cat), caida(tf, r_obs)
    q1, q2 = caida(t, r_cat), caida(t, r_obs)
    fig = make_subplots(rows=1, cols=2, column_widths=[0.5, 0.5], horizontal_spacing=0.07,
                        subplot_titles=("Misma órbita y mismo periodo,<br>dos estrellas posibles",
                                        "Duración esperada<br>frente a la observada"))
    for tr in _estrella(c1, 0, r_cat):
        fig.add_trace(tr, 1, 1)
    for tr in _estrella(c2, 0, r_obs, CAPAS_NARANJA):
        fig.add_trace(tr, 1, 1)
    i_p = len(fig.data)
    for c, r in ((c1, r_cat), (c2, r_obs)):
        px, py = fz.circulo(c + v * t[0], 0, k * r, 40)
        fig.add_trace(go.Scatter(x=px, y=py, mode="lines", fill="toself", fillcolor=PLANETA,
                                 line=dict(color=BORDE_PLANETA, width=1), hoverinfo="skip"), 1, 1)
    fig.add_annotation(x=c1, y=-r_obs - 0.35, text="estrella del catálogo<br>(como el Sol)", showarrow=False,
                       font=dict(color=AMARILLO, size=12), row=1, col=1)
    fig.add_annotation(x=c2, y=-r_obs - 0.35, text="estrella que haría<br>la curva observada", showarrow=False,
                       font=dict(color="#FF922B", size=12), row=1, col=1)
    fig.add_trace(go.Scatter(x=tf, y=f1, mode="lines", line=dict(color=AMARILLO, width=1.5, dash="dot"),
                             opacity=0.6, hoverinfo="skip"), 1, 2)
    fig.add_trace(go.Scatter(x=tf, y=f2, mode="lines", line=dict(color="#FF922B", width=1.5, dash="dot"),
                             opacity=0.6, hoverinfo="skip"), 1, 2)
    i_c = len(fig.data)
    fig.add_trace(go.Scatter(x=t[:1], y=q1[:1], mode="lines", line=dict(color=AMARILLO, width=3),
                             hoverinfo="skip"), 1, 2)
    fig.add_trace(go.Scatter(x=t[:1], y=q2[:1], mode="lines", line=dict(color="#FF922B", width=3),
                             hoverinfo="skip"), 1, 2)
    frames = []
    for i in range(n):
        datos = []
        for c, r in ((c1, r_cat), (c2, r_obs)):
            px, py = fz.circulo(c + v * t[i], 0, k * r, 40)
            datos.append(go.Scatter(x=px, y=py))
        datos += [go.Scatter(x=t[:i + 1], y=q1[:i + 1]), go.Scatter(x=t[:i + 1], y=q2[:i + 1])]
        frames.append(go.Frame(name=str(i), traces=[i_p, i_p + 1, i_c, i_c + 1], data=datos))
    fig.frames = frames
    lim = sep / 2 + r_obs + 0.4
    fig.update_xaxes(range=[-lim, lim], visible=False, row=1, col=1)
    fig.update_yaxes(range=[-r_obs - 0.8, r_obs + 0.4], visible=False, scaleanchor="x", scaleratio=1, row=1, col=1)
    fig.update_xaxes(title_text="tiempo (unidades arbitrarias)", row=1, col=2, gridcolor="#2A3040")
    fig.update_yaxes(title_text="brillo (%)", row=1, col=2, gridcolor="#2A3040",
                     range=[min(f1.min(), f2.min()) - 0.2, 100.1])
    menus, sliders = _controles(n, ms=60)
    _estilo(fig, alto)
    fig.update_layout(updatemenus=menus, sliders=sliders, margin=dict(l=10, r=10, t=50, b=95))
    return fig


# ================================================================ 5. datos
def fig_clases():
    clases = ["Falso positivo", "Confirmado", "Candidato"]
    valores = [4839, 2748, 1977]
    colores = [ROJO, VERDE, AMARILLO]
    fig = go.Figure(go.Bar(x=clases, y=valores, marker_color=colores,
                           text=[f"{v:,}".replace(",", ".") for v in valores], textposition="outside"))
    fig.update_yaxes(range=[0, 5600], title_text="KOI", gridcolor="#2A3040")
    fig.update_layout(title="Disposición final de los 9.564 KOI")
    return _estilo(fig, 330)


def fig_particion(por_estrella, semilla=3):
    """Ilustración (simulada) de por qué se parte por estrella y no por fila."""
    rng = np.random.default_rng(semilla)
    n_est = 24
    n_koi = rng.choice([1, 1, 1, 1, 2, 2, 3, 4], size=n_est)
    filas = [(s, j) for s in range(n_est) for j in range(n_koi[s])]
    nombres = np.array(["entrenamiento", "validación", "prueba"])
    if por_estrella:
        asign_est = rng.choice(3, size=n_est, p=[0.6, 0.2, 0.2])
        asign = np.array([asign_est[s] for s, _ in filas])
    else:
        asign = rng.choice(3, size=len(filas), p=[0.6, 0.2, 0.2])
    colores = {0: CURVA, 1: AMARILLO, 2: ROJO}
    fig = go.Figure()
    for g in range(3):
        m = asign == g
        fig.add_trace(go.Scatter(x=[filas[i][0] for i in np.where(m)[0]], y=[filas[i][1] for i in np.where(m)[0]],
                                 mode="markers", name=nombres[g],
                                 marker=dict(size=18, color=colores[g], line=dict(color="white", width=1))))
    partidas = [s for s in range(n_est) if len({asign[i] for i, (ss, _) in enumerate(filas) if ss == s}) > 1]
    for s in partidas:
        fig.add_shape(type="rect", x0=s - 0.45, x1=s + 0.45, y0=-0.6, y1=n_koi[s] - 0.4,
                      line=dict(color=ROJO, width=2, dash="dot"))
    fig.update_xaxes(title_text="estrella (cada columna es una estrella)", showticklabels=False, showgrid=False)
    fig.update_yaxes(title_text="KOI de esa estrella", showticklabels=False, showgrid=False, range=[-0.8, 4])
    _estilo(fig, 300)
    fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, x=0))
    return fig, len(partidas)


# ================================================================ 6–9. resultados (cifras del cuaderno)
def fig_barras(etiquetas, valores, colores, titulo, rango=None, formato="{:.3f}", alto=340, linea=None,
               errores=None, pos_linea="top right"):
    texto = [formato.format(v).replace(".", ",") for v in valores]
    # con barras de error el número va encima del error para que no se crucen
    barra = go.Bar(x=etiquetas, y=valores, marker_color=colores, text=texto,
                   textposition="outside" if errores is None else "none")
    if errores is not None:
        barra.error_y = dict(type="data", symmetric=False, array=[e[1] for e in errores],
                             arrayminus=[e[0] for e in errores], color=TEXTO)
    fig = go.Figure(barra)
    if errores is not None:
        for x, v, t, e in zip(etiquetas, valores, texto, errores):
            fig.add_annotation(x=x, y=v + e[1], text=t, showarrow=False, yanchor="bottom", yshift=4,
                               font=dict(color=TEXTO))
    if linea:
        fig.add_hline(y=linea[0], line=dict(color=TENUE, dash="dot"), annotation_text=linea[1],
                      annotation_font_color=TENUE, annotation_position=pos_linea)
    fig.update_yaxes(range=rango, gridcolor="#2A3040")
    fig.update_layout(title=titulo)
    return _estilo(fig, alto)


def fig_calibracion():
    tramos = ["[0; 0,1]", "(0,1; 0,5]", "(0,5; 0,9]", "(0,9; 0,99]", "(0,99; 1]"]
    modelo = [0.6, 24.7, 74.1, 96.8, 99.6]
    real = [1.0, 17.0, 65.1, 95.5, 99.4]
    koi = [908, 47, 63, 155, 355]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=TENUE, dash="dot"),
                             name="calibración perfecta"))
    fig.add_trace(go.Scatter(x=modelo, y=real, mode="markers+lines+text", name="modelo (prueba)",
                             text=[f"{n} KOI" for n in koi], textposition="bottom right",
                             marker=dict(size=[8 + n ** 0.5 / 1.5 for n in koi], color=CURVA),
                             line=dict(color=CURVA)))
    fig.update_xaxes(title_text="probabilidad media que da el modelo (%)", range=[-3, 103], gridcolor="#2A3040")
    fig.update_yaxes(title_text="% que realmente fue planeta", range=[-3, 103], gridcolor="#2A3040")
    _estilo(fig, 380)
    fig.update_layout(title="Calibración de Platt: ¿la probabilidad dice la verdad?", showlegend=True,
                      legend=dict(x=0.02, y=0.98))
    return fig


def fig_snr():
    bandas = ["≤ 8,8", "8,8 a 11,0", "11,0 a 15,1", "> 15,1"]
    auc = [0.983, 0.979, 0.976, 0.996]
    koi = [104, 94, 156, 1115]
    fp20 = [17, 8, 1, 0]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("AUC en prueba<br>por banda de señal sobre ruido",
                                                        "Falsos positivos entre los 20 primeros<br>de cada banda"))
    fig.add_trace(go.Bar(x=bandas, y=auc, marker_color=[TENUE, TENUE, CURVA, CURVA],
                         text=[f"{a:.3f}".replace(".", ",") + f"<br>({n} KOI)" for a, n in zip(auc, koi)],
                         textposition="outside"), 1, 1)
    fig.add_trace(go.Bar(x=bandas, y=fp20, marker_color=[ROJO, ROJO, AMARILLO, VERDE], text=fp20,
                         textposition="outside"), 1, 2)
    fig.update_yaxes(range=[0.95, 1.003], row=1, col=1, gridcolor="#2A3040")
    fig.update_yaxes(range=[0, 21], row=1, col=2, gridcolor="#2A3040")
    for col in (1, 2):
        fig.update_xaxes(title_text="señal sobre ruido (cuartiles de los candidatos)", row=1, col=col)
    return _estilo(fig, 380)


LISTA_20 = [
    (1, "K01338.02", 0.999, 1.66, 42.04, "pocos tránsitos (30)", 1),
    (2, "K03936.01", 0.999, 2.98, 141.61, "centroide (fuera de tránsito)", 3),
    (3, "K01972.01", 0.999, 2.88, 17.79, "centroide (fuera de tránsito)", 4),
    (4, "K01628.03", 0.999, 1.76, 37.84, "pocos tránsitos (38)", 9),
    (5, "K01590.01", 0.998, 1.93, 12.89, "pocos tránsitos (82)", 2),
    (6, "K04149.01", 0.998, 1.71, 9.55, "centroide (fuera de tránsito)", 8),
    (7, "K04442.01", 0.998, 2.53, 13.95, "pocos tránsitos (76)", 16),
    (8, "K01856.01", 0.998, 4.33, 46.30, "pocos tránsitos (31)", 5),
    (9, "K06132.01", 0.998, 13.00, 33.32, "centroide (fuera de tránsito)", 25),
    (10, "K02220.04", 0.998, 1.60, 7.66, "5 KOI en la estrella", 12),
    (11, "K00350.01", 0.998, 2.02, 12.99, "centroide (fuera de tránsito)", 7),
    (12, "K01681.01", 0.998, 1.41, 6.94, "4 KOI en la estrella", 19),
    (13, "K01573.02", 0.998, 1.38, 7.14, "centroide (fuera de tránsito)", 13),
    (14, "K02531.01", 0.998, 1.96, 17.70, "pocos tránsitos (51)", 11),
    (15, "K03341.01", 0.998, 2.13, 27.10, "pocos tránsitos (52)", 21),
    (16, "K00298.02", 0.998, 1.62, 57.38, "pocos tránsitos (23)", 111),
    (17, "K04431.01", 0.997, 0.97, 19.57, "pocos tránsitos (67)", 36),
    (18, "K04245.01", 0.997, 1.76, 24.67, "pocos tránsitos (53)", 27),
    (19, "K02560.01", 0.997, 1.68, 18.12, "pocos tránsitos (48)", 6),
    (20, "K02550.01", 0.997, 1.98, 18.02, "pocos tránsitos (75)", 14),
]


def fig_radios_lista():
    """Radio de los 20 elegidos frente a la Tierra, Neptuno y Júpiter."""
    puestos = [f[0] for f in LISTA_20]
    radios = [f[3] for f in LISTA_20]
    colores = [VERDE if p <= 8 else (ROJO if p == 9 else AMARILLO) for p in puestos]
    fig = go.Figure(go.Bar(x=puestos, y=radios, marker_color=colores, hovertext=[f[1] for f in LISTA_20],
                           hoverinfo="text+y"))
    fig.add_annotation(x=9, y=13.0, text="K06132.01", showarrow=False, yshift=12, font=dict(color=ROJO))
    for r, nombre in [(1, "Tierra"), (3.9, "Neptuno"), (11.2, "Júpiter")]:
        # el nombre va fuera del área de las barras, a la derecha, para que ninguna barra lo tape
        fig.add_hline(y=r, line=dict(color=TENUE, dash="dot"))
        fig.add_annotation(xref="paper", x=1.01, xanchor="left", y=r, text=nombre, showarrow=False,
                           font=dict(color=TENUE, size=12))
    fig.update_xaxes(title_text="puesto en la lista (verde: 1–8 estables; amarillo: 10–20 casi empatados)",
                     dtick=1)
    fig.update_yaxes(title_text="radio (R⊕)", range=[0, 19], gridcolor="#2A3040")
    fig.update_layout(title="Tamaño de los 20 candidatos elegidos")
    _estilo(fig, 380)
    fig.update_layout(margin=dict(r=75))
    return fig
