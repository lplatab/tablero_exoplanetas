"""Física simplificada del tránsito para las animaciones de la presentación.

Todo lo que se dibuja con estas funciones es ilustrativo: curvas simuladas con las relaciones
de Seager y Mallén-Ornelas (2003) que usa la formulación del proyecto, no datos de Kepler.
"""
import numpy as np

G = 6.674e-11          # m^3 kg^-1 s^-2
DIA = 86400.0          # s
RHO_SOL = 1.41         # g/cm^3, densidad media del Sol
R_TIERRA_SOBRE_R_SOL = 1 / 109.1

# Oscurecimiento hacia el borde (cuadrático), valores típicos de una estrella como el Sol en la banda de Kepler.
U1, U2 = 0.40, 0.26


def intensidad(r, u1=U1, u2=U2):
    """Brillo relativo del disco estelar a una distancia r (en radios estelares) del centro."""
    r = np.clip(np.asarray(r, dtype=float), 0, 1)
    mu = np.sqrt(1 - r ** 2)
    return 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2


def flujo_total(u1=U1, u2=U2):
    """Flujo total del disco de radio 1 con el oscurecimiento hacia el borde."""
    return np.pi * (1 - u1 / 3 - u2 / 6)


def area_solapada(d, r1, r2):
    """Área de la intersección de dos discos de radios r1 y r2 cuyos centros están a distancia d."""
    d = np.atleast_1d(np.asarray(d, dtype=float))
    area = np.zeros_like(d)
    lejos = d >= r1 + r2
    dentro = d <= abs(r1 - r2)
    area[dentro] = np.pi * min(r1, r2) ** 2
    parcial = ~(lejos | dentro)
    dp = d[parcial]
    a1 = r1 ** 2 * np.arccos(np.clip((dp ** 2 + r1 ** 2 - r2 ** 2) / (2 * dp * r1), -1, 1))
    a2 = r2 ** 2 * np.arccos(np.clip((dp ** 2 + r2 ** 2 - r1 ** 2) / (2 * dp * r2), -1, 1))
    a3 = 0.5 * np.sqrt(np.clip((-dp + r1 + r2) * (dp + r1 - r2) * (dp - r1 + r2) * (dp + r1 + r2), 0, None))
    area[parcial] = a1 + a2 - a3
    return area


def caida_por_planeta(d, k):
    """Fracción de luz que tapa un disco oscuro de radio k a distancia d del centro de la estrella.

    Aproximación de planeta pequeño: área tapada por el brillo local de la estrella.
    """
    d = np.atleast_1d(np.asarray(d, dtype=float))
    area = area_solapada(d, 1.0, k)
    return area * intensidad(np.minimum(d, 1.0)) / flujo_total()


def a_sobre_r(periodo_dias, rho_estrella=RHO_SOL):
    """a/R* a partir del periodo y la densidad estelar (tercera ecuación de la formulación, despejada)."""
    rho = rho_estrella * 1000.0  # kg/m^3
    p = periodo_dias * DIA
    return (G * rho * p ** 2 / (3 * np.pi)) ** (1 / 3)


def rho_desde_transito(periodo_dias, a_r):
    """Densidad estelar (g/cm^3) que implica la curva de luz: rho = 3π/(G P²) (a/R*)³."""
    p = periodo_dias * DIA
    return 3 * np.pi / (G * p ** 2) * a_r ** 3 / 1000.0


def duracion_horas(periodo_dias, a_r, k, b):
    """Duración total del tránsito: T ≈ (P/π)(R*/a)·sqrt((1+k)² − b²)."""
    arg = (1 + k) ** 2 - b ** 2
    if arg <= 0:
        return 0.0
    return periodo_dias * 24 / np.pi / a_r * np.sqrt(arg)


def a_sobre_r_desde_duracion(periodo_dias, t_horas, k, b):
    """Despeja a/R* de la fórmula de la duración."""
    return periodo_dias * 24 / (np.pi * t_horas) * np.sqrt(max((1 + k) ** 2 - b ** 2, 1e-9))


def circulo(cx, cy, r, n=60):
    """Puntos de un círculo cerrado, para dibujarlo como polígono relleno."""
    t = np.linspace(0, 2 * np.pi, n)
    return cx + r * np.cos(t), cy + r * np.sin(t)


def tiempos_con_camara_lenta(t_fin, dt, ventanas, factor=6):
    """Rejilla de tiempos uniforme, más densa (cámara lenta) dentro de las ventanas dadas.

    ventanas: lista de (inicio, fin). Devuelve tiempos crecientes.
    """
    t = [0.0]
    while t[-1] < t_fin:
        ahora = t[-1]
        lento = any(a <= ahora <= b for a, b in ventanas)
        t.append(ahora + (dt / factor if lento else dt))
    return np.array(t)


def curva_ruidosa(semilla=7, dias=90.0, cadencia_h=0.5, periodo=6.3, profundidad_ppm=450.0,
                  duracion_h=3.2, ruido_ppm=320.0, t0=1.7):
    """Curva de luz simulada: tránsitos de caja suavizada enterrados en ruido blanco."""
    rng = np.random.default_rng(semilla)
    t = np.arange(0, dias, cadencia_h / 24)
    fase = ((t - t0 + 0.5 * periodo) % periodo) - 0.5 * periodo   # días desde el centro del tránsito
    medio = duracion_h / 24 / 2
    borde = 0.25 * medio
    forma = np.clip((medio + borde - np.abs(fase)) / (2 * borde), 0, 1)
    flujo = 1 - profundidad_ppm * 1e-6 * forma + rng.normal(0, ruido_ppm * 1e-6, t.size)
    return t, flujo


def plegar(t, flujo, periodo, t0=1.7, n_bins=90):
    """Pliega la curva con un periodo de prueba y la promedia por intervalos de fase."""
    fase = ((t - t0) / periodo + 0.5) % 1 - 0.5
    bordes = np.linspace(-0.5, 0.5, n_bins + 1)
    idx = np.clip(np.digitize(fase, bordes) - 1, 0, n_bins - 1)
    suma = np.bincount(idx, weights=flujo, minlength=n_bins)
    cuenta = np.bincount(idx, minlength=n_bins)
    medio = np.where(cuenta > 0, suma / np.maximum(cuenta, 1), np.nan)
    centros = 0.5 * (bordes[:-1] + bordes[1:])
    return fase, centros, medio


def periodograma(t, flujo, periodos, n_bins=150):
    """Búsqueda de caja muy simple: para cada periodo, la caída del intervalo de fase más bajo.

    Prueba todas las fases de inicio (t0 libre) a través del promedio por intervalos.
    """
    potencia = np.empty(periodos.size)
    media = flujo.mean()
    for i, p in enumerate(periodos):
        fase = (t / p) % 1
        idx = np.minimum((fase * n_bins).astype(int), n_bins - 1)
        suma = np.bincount(idx, weights=flujo - media, minlength=n_bins)
        cuenta = np.bincount(idx, minlength=n_bins)
        # ventana de 2 intervalos, circular, ponderada por el número de puntos
        s2 = suma + np.roll(suma, -1)
        c2 = cuenta + np.roll(cuenta, -1)
        senal = -s2 / np.sqrt(np.maximum(c2, 1))
        potencia[i] = senal.max()
    return potencia
