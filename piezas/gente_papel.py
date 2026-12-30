"""Gente de cartulina recortada a mano, y su mundo: multitudes que se levantan, hilos rojos, bocadillos, perros disfrazados, la tienda, fichas, el espejo negro y las estrellas.

Todo en metros. Una persona mide 0,045. Las siluetas se dibujan aquí mismo, con tubos y manchas, en un papel donde un adulto mide 100 (los pies en y = 0).
Lo que cae y se amontona está simulado una vez y guardado en piezas/datos/*.npz.
"""
from taller import *
import numpy as np

DATOS = Path(__file__).resolve().parent / "datos"
CREMA, HUESO, TOSTADO, KRAFT = "#EEDDBD", "#F5EAD3", "#DDC59C", "#B98F62"
ROJO, TINTA = "#B3261E", "#2B211A"


# ── dibujar: cada forma es una distancia (dentro, negativa) ────────────
def tubo(*p):
    """Un miembro: puntos (x, y, radio) unidos."""
    def f(X, Y):
        d = np.full(X.shape, 1e9)
        for (ax, ay, ar), (bx, by, br) in zip(p, p[1:] if len(p) > 1 else p):
            vx, vy = bx - ax, by - ay
            t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(X - ax - t * vx, Y - ay - t * vy) - (ar + (br - ar) * t))
        return d
    return f


def curva(p, n=7):
    """Curva suave y cerrada que pasa por los puntos. Un punto (x, y, 1) es una esquina."""
    q, k = [], len(p)
    for i in range(k):
        a, b, c, d = (p[(i + j) % k] for j in (-1, 0, 1, 2))
        s0 = (0, 0) if len(b) > 2 else ((c[0] - a[0]) / 2, (c[1] - a[1]) / 2)
        s1 = (0, 0) if len(c) > 2 else ((d[0] - b[0]) / 2, (d[1] - b[1]) / 2)
        for j in range(n):
            t = j / n
            h = (2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, 3 * t * t - 2 * t ** 3, t ** 3 - t * t)
            q.append(tuple(h[0] * b[e] + h[1] * s0[e] + h[2] * c[e] + h[3] * s1[e] for e in (0, 1)))
    return q


def mancha(*p):
    """Una forma cerrada de contorno suave."""
    q = curva(p)

    def f(X, Y):
        d, w = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            vx, vy = bx - ax, by - ay
            t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
            d = np.minimum(d, (X - ax - t * vx) ** 2 + (Y - ay - t * vy) ** 2)
            if ay != by:
                w ^= ((ay > Y) != (by > Y)) & (X < vx * (Y - ay) / vy + ax)
        return np.where(w, -1, 1) * np.sqrt(d)
    return f


def ovalo(x, y, rx, ry=None, gira=0):
    ry, c, s = ry or rx, math.cos(math.radians(gira)), math.sin(math.radians(gira))

    def f(X, Y):
        u, v = c * (X - x) + s * (Y - y), -s * (X - x) + c * (Y - y)
        a, b = np.hypot(u / rx, v / ry), np.hypot(u / rx ** 2, v / ry ** 2)
        return a * (a - 1) / (b + 1e-9)
    return f


def aro(x, y, r, g):
    return lambda X, Y: np.abs(np.hypot(X - x, Y - y) - r) - g


def quita(a, *b):
    return lambda X, Y: np.maximum(a(X, Y), -np.minimum.reduce([q(X, Y) for q in b]))


def pon(f, x=0, y=0, k=1, gira=0, espejo=False):
    """La misma forma en otro sitio, tamaño o postura."""
    c, s, m = math.cos(math.radians(gira)), math.sin(math.radians(gira)), -1 if espejo else 1
    return lambda X, Y: k * f(m * (c * (X - x) + s * (Y - y)) / k, (-s * (X - x) + c * (Y - y)) / k)


def junta(fs, k=1.1):
    """Unión con los rincones redondeados, como los deja una tijera."""
    def f(X, Y):
        d = fs[0](X, Y)
        for g in fs[1:]:
            e = g(X, Y)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.minimum(d, e) - h * h * k / 4
        return d
    return f


def contornos(f, caja, paso=.45, fino=.07, minimo=2.5):
    """Recorre el borde de una forma y lo devuelve en polígonos (los agujeros también), con las rectas cortas que deja una tijera."""
    x0, y0, x1, y1 = caja
    xs, ys = np.arange(x0, x1 + paso, paso), np.arange(y0, y1 + paso, paso)
    X, Y = np.meshgrid(xs, ys)
    V = f(X, Y)
    V[np.abs(V) < 1e-6] = 1e-6
    V[[0, -1]] = 9  # que ningún contorno quede abierto
    V[:, [0, -1]] = 9
    S = V < 0
    u = S[:-1, :-1].astype(int) + S[:-1, 1:] + S[1:, 1:] + S[1:, :-1]
    sig = {}

    def cruce(i, j, i2, j2):
        a, b = V[i, j], V[i2, j2]
        t = a / (a - b)
        return (xs[j] + t * (xs[j2] - xs[j]), ys[i] + t * (ys[i2] - ys[i]))
    P = {}
    for i, j in np.argwhere((u > 0) & (u < 4)):
        e = [(i, j, i, j + 1), (i, j + 1, i + 1, j + 1), (i + 1, j, i + 1, j + 1), (i, j, i + 1, j)]
        q = [S[i, j], S[i, j + 1], S[i + 1, j + 1], S[i + 1, j]]
        sal = [k for k in range(4) if q[k] and not q[(k + 1) % 4]]
        ent = [k for k in range(4) if not q[k] and q[(k + 1) % 4]]
        for a in sal:  # de cada salida a la entrada anterior, con lo de dentro a la izquierda
            b = next(k % 4 for k in range(a - 1, a - 5, -1) if k % 4 in ent)
            sig[e[a]] = e[b]
            P[e[a]], P[e[b]] = cruce(*e[a]), cruce(*e[b])
    sale = []
    while sig:
        a = o = next(iter(sig))
        c = []
        while a in sig:
            c.append(P[a])
            a = sig.pop(a)
        c = np.array(c)
        ar = .5 * abs(np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]))
        if len(c) > 5 and ar > minimo:
            sale.append(_afina(c, fino))
    return sorted(sale, key=lambda c: -np.ptp(c[:, 1]))


def _afina(c, tol):
    """Douglas y Peucker sobre un contorno cerrado."""
    k = int(np.argmax(np.hypot(*(c - c[0]).T)))
    vivo = np.zeros(len(c) + 1, bool)
    c2 = np.vstack([c, c[:1]])
    vivo[[0, k, -1]] = True
    pila = [(0, k), (k, len(c))]
    while pila:
        a, b = pila.pop()
        if b - a < 2:
            continue
        v, w = c2[b] - c2[a], c2[a + 1:b] - c2[a]
        d = np.abs(v[0] * w[:, 1] - v[1] * w[:, 0]) / (np.hypot(*v) + 1e-9)
        m = int(np.argmax(d))
        if d[m] > tol:
            vivo[a + 1 + m] = True
            pila += [(a, a + 1 + m), (a + 1 + m, b)]
    return c2[:-1][vivo[:-1]]


# ── la gente ───────────────────────────────────────────────────────────
def _cara(x, y, k=1.0, gira=0):
    """Cabeza de frente, con sus orejas."""
    return pon(junta([mancha((0, 7), (4.1, 5.3), (5.2, .8), (4.5, -3.4), (2.1, -6.6), (-2.1, -6.6), (-4.5, -3.4), (-5.2, .8), (-4.1, 5.3)), ovalo(5.3, -.4, 1, 1.7), ovalo(-5.3, -.4, 1, 1.7)], .5), x, y, k, gira)


def _perfil(x, y, k=1.0, gira=0, izq=False):
    """Cabeza de perfil: frente, nariz, labios y barbilla. Mira a la derecha."""
    return pon(mancha((.3, 7), (4, 5.6), (5.5, 2.6), (5.3, 1), (7.5, -1.5, 1), (5.9, -2.2), (6.3, -3.2), (5.7, -4.1), (6, -5), (4.9, -6.8), (1.8, -6.3), (-2, -5.4), (-5, -4), (-6.4, .2), (-4.6, 5.2)), x, y, k, gira, izq)


def _pierna(cx, rx, tx, r=(5.2, 3.6, 2.5), alto=50, pie=1, rod=27, bota=0):
    """Una pierna de frente: cadera, rodilla, tobillo y zapato (hacia `pie`)."""
    return [tubo((cx, alto, r[0]), (rx, rod, r[1]), (tx, 6, r[2] + bota)), tubo((tx, 2.6, 2.6), (tx + pie * 3.4, 1.7, 1.9))]


def _paso(*p, r=(5.6, 4, 2.6), pie=(5.5, 0), talon=2.2):
    """Una pierna de perfil: tres puntos y la punta del pie."""
    (a, b), (c, d), (e, f) = p
    return [tubo((a, b, r[0]), (c, d, r[1]), (e, f, r[2])), tubo((e - .4, f - 3, talon), (e + pie[0], f - 3.6 + pie[1], 1.7))]


def _pantalon(*piernas, bajo=7, alto=54):
    """La capa del pantalón: las piernas sin los zapatos."""
    f = junta(list(piernas))
    return 5, [lambda X, Y: np.maximum(f(X, Y), np.maximum(bajo + .14 * np.abs(X) - Y, Y - alto))]


def _brazo(*p, r=(3.3, 2.7, 1.9), mano=2.0):
    q = [(x, y, r[min(i, 2)]) for i, (x, y) in enumerate(p)]
    x, y = p[-1]
    a, b = p[-2]
    n = math.hypot(x - a, y - b) + 1e-6
    return [tubo(*q), tubo((x, y, mano * .85), (x + 2.4 * (x - a) / n, y + 2.4 * (y - b) / n, mano * .8))]


# Cada persona: alto respecto a un adulto, el cuerpo, y las capas pegadas encima (tono, formas). Tono: 0 crema, 1 hueso, 2 tostado, 3 kraft, 4 tinta, 5 arena (pantalones).
def nina():
    cu = [_cara(0, 82, 1.42), tubo((0, 73, 2.6), (0, 68, 3)), *_pierna(-4.6, -4.8, -5, (3.4, 3, 2.3), 32, -1, 20), *_pierna(4.6, 4.8, 5.2, (3.4, 3, 2.3), 32, 1, 20),
          *_brazo((-7, 66), (-12.5, 54), (-15, 43), r=(3, 2.5, 2)), *_brazo((7, 66), (13.5, 57), (17.5, 47), r=(3, 2.5, 2))]
    ves = [mancha((-7.6, 69), (-3, 71), (3, 71), (7.6, 69), (7, 60), (7.4, 54), (12, 40), (15.5, 28.5, 1), (8, 27), (0, 26.4), (-8, 27), (-15.5, 28.5, 1), (-12, 40), (-7.4, 54), (-7, 60))]
    pelo = [mancha((0, 93.6), (6.6, 90.8), (8.6, 83), (7.6, 77), (5.5, 82), (-1, 87.5), (-6, 82), (-7.6, 77), (-8.6, 83), (-6.6, 90.8)),
            tubo((8, 86, 2), (12.5, 86.5, 3.5), (15.5, 79, 3.7), (15.2, 70.5, 1.2)), tubo((-8, 86, 2), (-12.5, 86.5, 3.5), (-15.5, 79, 3.7), (-15.2, 70.5, 1.2))]
    oso = [ovalo(20.4, 35.5, 4.6, 5.6), ovalo(19.4, 43.6, 3.9, 3.5), ovalo(16.6, 46.4, 1.5), ovalo(22.4, 46.2, 1.5), tubo((23.8, 38, 1.7), (26.4, 35, 1.6)), tubo((18, 31, 1.9), (16.8, 27.5, 1.9)), tubo((22.6, 31, 1.9), (23.6, 27.3, 1.9))]
    return .66, cu, [(2, ves), (3, pelo), (3, oso)]


def mochila():
    cu = [_perfil(3.2, 91.2, 1, -3), tubo((.4, 84, 3), (-.8, 79, 3.6)), *(pa := [*_paso((0, 49), (6.8, 28), (9.6, 7)), *_paso((-.6, 49), (-3.6, 28), (-14.4, 12), pie=(4.2, -4.6))])]
    ch = [mancha((-5.6, 80), (-1, 82.6), (4, 80), (6.4, 72), (6.2, 60), (6.4, 48), (0, 46.6), (-6.4, 48), (-6.4, 62), (-7, 72))]
    mo = [mancha((-5.4, 80.5), (-10, 82), (-14.6, 78), (-16, 68), (-15.4, 59), (-11, 57), (-5.6, 58.5)), tubo((-15, 66, 2), (-17, 62.5, 2)), tubo((-9.8, 81, 1), (-9.2, 84.6, .9), (-7, 83.5, .9))]
    br = _brazo((-.6, 75.5), (-2.4, 62.5), (6, 67.5), r=(3.5, 2.9, 2.1))
    pe = [mancha((7.6, 97), (4.6, 99.8), (-1, 100), (-4.6, 96.6), (-4.4, 90), (-2.4, 86.6), (-.4, 89), (.8, 93.4), (4, 94.6), (8.6, 95.2))]
    return 1, cu, [_pantalon(pa[0], pa[2], bajo=6), (0, ch), (3, mo), (2, br), (3, pe)]


def bolso():
    cu = [_cara(-.8, 91.5, .97, 3), tubo((-.6, 84.5, 2.1), (0, 80, 2.8)), *_pierna(-3.4, -4.6, -6.4, (4, 3.2, 2.2), 34, -1, 22, .3), *_pierna(3.4, 3.8, 3.2, (4, 3.2, 2.2), 34, 1, 22, .3),
          *_brazo((8.6, 76.5), (13.6, 65.5), (10.4, 55.5), r=(3.1, 2.6, 1.9)), *_brazo((-8.6, 76.5), (-12.6, 64), (-15.4, 52), r=(3.1, 2.6, 1.9))]
    ab = [mancha((-9.6, 78.6), (-4, 81.2), (4, 81.2), (9.6, 78.6), (8.4, 70), (6.8, 63.5), (9, 52), (12.2, 31.5, 1), (5, 29.4), (.6, 29.8, 1), (-.6, 29.6, 1), (-6, 29.4), (-12.6, 31.5, 1), (-9.2, 52), (-6.8, 63.5), (-8.4, 70))]
    pe = [mancha((-1, 100.6), (5.6, 98.4), (7.4, 91), (8.8, 82), (9.4, 74), (5.6, 72.6), (4.6, 80), (4.4, 90), (1, 95.4), (-4.6, 92), (-5.8, 82), (-7.6, 73), (-11.4, 74.4), (-9.6, 83), (-8.4, 92), (-6.6, 98.4))]
    bo = [mancha((9.6, 53, 1), (20.6, 51.6, 1), (22, 38.6), (15.4, 37), (9.4, 39.6)), tubo((8.8, 78.6, .7), (11.6, 53, .7)), tubo((9.8, 78.2, .7), (18.6, 52, .7))]
    return .95, cu, [(2, ab), (3, pe), (0, bo)]


def mono():
    cu = [_cara(0, 91.4, .97), ovalo(.6, 101.8, 4.4, 3.9), tubo((0, 84.5, 2), (0, 79.6, 2.6)), *_brazo((8.4, 76.4), (17.6, 66.5), (8.6, 58), r=(3, 2.5, 1.8)), *_brazo((-8.4, 76.4), (-11, 64), (-11.4, 51), r=(3, 2.5, 1.8)),
          tubo((-4, 6, 2.2), (-5.6, 1.8, 2)), tubo((4, 6, 2.2), (6, 1.8, 2))]
    bl = [mancha((-9, 78.2), (-3.4, 80.8), (3.4, 80.8), (9, 78.2), (7.6, 70), (6.1, 62.6), (7, 57), (0, 55.6), (-7, 57), (-6.1, 62.6), (-7.6, 70))]
    fa = [mancha((-6.4, 60.4), (0, 59.4), (6.4, 60.4), (9.2, 50), (10.6, 32), (12.8, 8.6, 1), (6, 6.4), (-1, 7.4), (-7, 6.2), (-12.4, 8.6, 1), (-10.6, 32), (-9.2, 50))]
    pe = [mancha((0, 98.9), (4.6, 97.2), (6, 91.6), (4.9, 92.8), (1.4, 95.3), (-2.4, 95.2), (-5, 92.4), (-6, 91.6), (-4.6, 97.2)), ovalo(.6, 101.8, 4.2, 3.7)]
    return .96, cu, [(1, bl), (2, fa), (3, pe)]


def baston():
    cu = [_perfil(8.6, 80.5, 1, -9), tubo((4.4, 74.5, 3), (.6, 70.6, 4)), *(pa := [*_paso((-2, 40), (2.4, 22), (1.4, 7), r=(5.4, 4, 2.9)), *_paso((-4, 40), (-5, 22), (-8.6, 7), r=(5.4, 4, 2.9))])]
    ch = [mancha((-6, 69.6), (0, 73.8), (5.4, 70), (7, 62), (6.6, 52), (5, 41), (0, 37), (-8.4, 38), (-10, 48), (-10.6, 58))]
    br = _brazo((-1.2, 66), (.6, 52.6), (13, 46.4), r=(3.6, 3, 2.1))
    ga = [mancha((14.4, 84.2, 1), (9, 88.6), (3, 88.8), (.4, 84.6), (2.6, 81.8), (8, 83.4))]
    ba = [tubo((10.8, 47.4, 1), (13.4, 49, 1), (16, 47.6, 1), (16.4, 44, .9), (18.4, 0, .8))]
    return .96, cu + ba, [_pantalon(pa[0], pa[2], bajo=5), (2, ch), (0, br), (3, ga), (3, ba)]


def embarazada():
    cu = [_perfil(1.4, 91.4, .97), tubo((-.6, 84.4, 2.5), (-1.4, 79.6, 3)), *_paso((.6, 32), (2.4, 24), (2, 7), r=(4.2, 3.5, 2.3)), *_paso((-2, 32), (-3.4, 24), (-6.6, 7), r=(4.2, 3.5, 2.3))]
    ve = [mancha((-4.8, 78.8), (-1.4, 81.6), (2.4, 79.6), (5.8, 73.6), (6.2, 69.4), (10.6, 64.6), (13.4, 58.4), (11.8, 51.6), (7.8, 45), (8, 34), (8.6, 25.6, 1), (0, 24.2), (-8.8, 25.6, 1), (-8.4, 38), (-8.6, 48.6), (-5.6, 57.6), (-4.6, 65), (-6, 72.6))]
    br = _brazo((-1.8, 75), (-4, 62.6), (6.8, 57), r=(3.1, 2.6, 1.9))
    pe = [mancha((6, 97), (2.4, 99.2), (-3, 98.4), (-6.4, 93.4), (-5.6, 87.4), (-2.8, 86), (-1.4, 90.4), (1.6, 94), (6.2, 94.8)), tubo((-5.6, 95, 2.2), (-9.4, 90, 2.8), (-9, 82, 2.4), (-10.6, 75.6, .7))]
    return .95, cu, [(1, ve), (0, br), (3, pe)]


def ruedas():
    cu = [_perfil(2.6, 72, 1, -2), tubo((-.2, 65, 2.8), (-1.2, 60, 3.4)), tubo((-3, 32, 5.6), (14.6, 34, 4.3), (18.4, 11, 2.8)), tubo((18, 7.6, 2.4), (24, 6.6, 1.9))]
    ro = [aro(-4, 17.6, 16.6, 1.25), aro(-4, 17.6, 13, .5), ovalo(-4, 17.6, 2.4), *[tubo((-4, 17.6, .42), (-4 + 16 * math.cos(a), 17.6 + 16 * math.sin(a), .42)) for a in [math.radians(18 + 36 * i) for i in range(10)]]]
    si = [tubo((-11.6, 26, 1.2), (-12.6, 56, 1.2), (-17, 57, 1.3)), tubo((-11, 28, 1.5), (13, 28.6, 1.5), (19, 5.4, 1.1), (26, 4.4, 1.1)), quita(ovalo(15.6, 5, 5, 5), ovalo(15.6, 5, 2.6)), tubo((15.6, 5, 1), (13, 27, 1)), tubo((-10, 41, 1.2), (7, 41, 1.2), (8.4, 29, 1.1))]
    ch = [mancha((-6.8, 60), (-1.6, 63.6), (3.6, 60.4), (5.6, 50), (5.4, 34), (-2, 29), (-9.4, 32), (-9.6, 48))]
    br = _brazo((-2.2, 56), (-7.6, 44), (3.4, 36.6), r=(3.5, 2.9, 2))
    pe = [mancha((7.4, 77.4), (3, 80.4), (-2.8, 79), (-5, 73), (-3.6, 67), (-1, 68.6), (-.2, 73.4), (3.6, 75.2), (7.8, 75.4))]
    return 1, cu + si + ro, [(2, ch), (3, pe), (0, br), (3, ro)]


def sombrero():
    cu = [_cara(0, 90.4), tubo((0, 83.5, 2.8), (0, 79, 3.6)), *_pierna(-4, -4.8, -5.4, (4.6, 3.8, 2.8), 32, -1), *_pierna(4, 4.8, 5.6, (4.6, 3.8, 2.8), 32, 1),
          *_brazo((-10.4, 75.6), (-13.8, 62), (-13.6, 48.6), r=(3.7, 3.2, 2.4)), *_brazo((10.4, 75.6), (14.2, 62), (14.6, 48.6), r=(3.7, 3.2, 2.4))]
    ab = [mancha((-11.6, 77.8), (-4.6, 81.2), (4.6, 81.2), (11.6, 77.8), (10.4, 66), (9.4, 58), (11, 42), (12.6, 22.6, 1), (6, 20.6), (.8, 21.6, 1), (.2, 52, 1), (-.4, 21.4, 1), (-6, 20.6), (-12.6, 22.6, 1), (-11, 42), (-9.4, 58), (-10.4, 66))]
    so = [mancha((-10.6, 95.4), (-5.6, 95), (0, 94.4), (5.6, 95), (10.6, 95.4), (9, 97.2), (6, 97.6), (5.2, 103.6), (2, 105), (0, 104.2), (-2, 105), (-5.2, 103.6), (-6, 97.6), (-9, 97.2))]
    ma = [mancha((8.6, 44.6, 1), (22, 44.6, 1), (22.6, 31.6, 1), (8.2, 31.6, 1)), aro(15.2, 45.6, 2.6, .7)]
    bu = [mancha((-5, 83), (0, 81.2), (5, 83), (5.6, 79.6), (0, 77.4), (-5.6, 79.6)), tubo((2, 79, 1.9), (3.6, 64, 2.2))]
    return 1.02, cu, [(2, ab), (0, bu), (3, so), (3, ma)]


def cruzados():
    cu = [_cara(0, 91, 1.03), tubo((0, 84, 3.2), (0, 79, 4)), *(pa := [*_pierna(-4.6, -5.4, -6.6, (5.6, 4.3, 3.1), 49, -1), *_pierna(4.6, 5.4, 6.6, (5.6, 4.3, 3.1), 49, 1)])]
    ca = [mancha((-13, 77), (-5, 81.6), (5, 81.6), (13, 77), (15.4, 69), (14, 62.6), (9.6, 60), (9, 48.6, 1), (0, 47.2), (-9, 48.6, 1), (-9.6, 60), (-14, 62.6), (-15.4, 69))]
    br = [tubo((-13, 72, 3.6), (-12.6, 64.4, 3.3), (5.6, 68, 2.5), (8.6, 70.4, 1.9)), tubo((13, 72, 3.6), (12.8, 64, 3.3), (-5, 63.4, 2.6))]
    ba = [mancha((-5.5, 90.6), (-5, 85.4), (-2.8, 81.4), (0, 80), (2.8, 81.4), (5, 85.4), (5.5, 90.6), (4, 87.2), (0, 87.8), (-4, 87.2))]
    pe = [mancha((-5.7, 93), (-6, 97.8), (-2, 100.6), (3.6, 100.4), (6.2, 97), (5.7, 93), (4.6, 96), (-1, 96.8), (-4.8, 95.8))]
    return 1.03, cu, [_pantalon(pa[0], pa[2], bajo=4), (1, ca), (2, br), (3, ba), (3, pe)]


def movil():
    cu = [_perfil(-3.4, 90.4, .97, 14, True), tubo((-.4, 84.2, 2.4), (1, 79.4, 3)), *(pa := [*_paso((.4, 49), (-3.6, 28), (-4.6, 7), r=(5.4, 3.7, 2.3), pie=(-5.4, 0)), *_paso((1.6, 49), (4.8, 28), (7.4, 7), r=(5.4, 3.7, 2.3), pie=(-5, 0))])]
    ch = [mancha((4.8, 78.8), (1, 81.4), (-3, 79), (-5.6, 72), (-4.6, 63), (-5.8, 50, 1), (0, 48.4), (7.6, 50, 1), (5, 62), (5.6, 71))]
    br = _brazo((1.4, 75.2), (3, 62.4), (-9.4, 68), r=(3.1, 2.6, 1.8))
    te = [tubo((-13.2, 67.4, 1.1), (-10.8, 75.4, 1.1))]
    pe = [mancha((-8, 96), (-4, 98.6), (1.6, 97.2), (3.8, 91.8), (2.6, 86.4), (.2, 85.8), (-1.4, 90), (-4.4, 93.2), (-8.4, 93.8)), tubo((2.6, 94.4, 2.4), (7.4, 90, 3.2), (8.4, 80, 3), (6.4, 71, .8))]
    return .95, cu + te, [_pantalon(pa[0], pa[2]), (2, ch), (4, te), (0, br), (3, pe)]


def gorra():
    cu = [_cara(0, 91, 1, -3), tubo((0, 84, 2.8), (0, 79, 3.4)), *(pn := [*_pierna(-4.4, -5.8, -7.4, (5.6, 4.4, 3.2), 49, -1), *_pierna(4.4, 5, 5.4, (5.6, 4.4, 3.2), 49, 1)]), tubo((11, 74, 3.6), (15.4, 62.6, 3.2), (17.6, 53, 2.2))]
    su = [mancha((-11, 77.4), (-6, 81.8), (0, 80), (6, 81.8), (11, 77.4), (10, 66), (9.6, 50), (6, 47.4), (-6, 47.4), (-9.6, 50), (-10, 66)), tubo((-11, 73.6, 3.6), (-14, 62.6, 3.3), (-7, 55.6, 2.6)), mancha((-6.4, 83), (0, 80.6), (6.4, 83), (5.6, 77.6), (0, 74), (-5.6, 77.6))]
    bl = [mancha((-5.4, 61, 1), (5.4, 61, 1), (7.8, 53), (6.6, 50.4, 1), (-6.6, 50.4, 1), (-7.8, 53))]
    go = [mancha((-6, 93.6), (-5.6, 98.4), (0, 101), (5.4, 98.6), (6.2, 94.6), (11.8, 93), (12.4, 91.4), (6, 91.8), (0, 93.4))]
    pa = [tubo((21.4, 70, 3.1), (20.4, 60, 3.4), (19, 40, 3.4), (17.2, 31, 3.1)), ovalo(25, 62.4, 1.7), ovalo(23.2, 38, 1.7)]
    return .98, cu + pa, [_pantalon(pn[0], pn[2], bajo=4), (2, su), (0, bl), (3, go), (3, pa)]


def hombros():
    cu = [_cara(0, 90.6, 1), tubo((0, 84, 3), (0, 79, 3.8)), *(pa := [*_pierna(-4.4, -5.2, -6, (5.6, 4.2, 3), 49, -1), *_pierna(4.4, 5.2, 6.2, (5.6, 4.2, 3), 49, 1)]),
          _cara(.8, 123.4, .92, -5), tubo((.4, 117, 2.2), (0, 112, 2.8)), *_brazo((-5, 110), (-10.6, 118), (-15.4, 127), r=(2.4, 2, 1.5), mano=1.7), *_brazo((5, 110), (11, 116.6), (17.4, 122.4), r=(2.4, 2, 1.5), mano=1.7)]
    ca = [mancha((-12.2, 77.6), (-5, 81.6), (5, 81.6), (12.2, 77.6), (10.4, 66), (9, 49, 1), (0, 47.6), (-9, 49, 1), (-10.4, 66)), tubo((-11.4, 74.6, 3.6), (-18.4, 71.6, 3), (-10.4, 82, 2.4)), tubo((11.4, 74.6, 3.6), (18.4, 71.6, 3), (10.4, 82, 2.4))]
    ni = [mancha((-6, 112.4), (0, 115), (6, 112.4), (6.4, 104), (7.6, 98.4), (0, 99.6), (-7.6, 98.4), (-6.4, 104))]
    pi = [tubo((-5.4, 100, 3.3), (-8.6, 91, 2.6), (-7.4, 79.6, 2.1), (-7, 75.4, 2.3)), tubo((5.4, 100, 3.3), (8.6, 91, 2.6), (7.4, 79.6, 2.1), (7, 75.4, 2.3))]
    pe = [mancha((.8, 131), (5.4, 128.6), (6.8, 123.4), (4.6, 126), (-1, 127.4), (-4.2, 124.6), (-5.2, 121.6), (-5.4, 127.2)), tubo((5.6, 128, 1.6), (9.4, 128.4, 2.6), (11.4, 123.6, 1.2)), tubo((-4.4, 129, 1.6), (-8, 130.6, 2.6), (-10.6, 126.6, 1.2))]
    return 1, cu, [_pantalon(pa[0], pa[2], bajo=4), (2, ca), (0, pi), (1, ni), (3, pe)]


def afro():
    cu = [ovalo(0, 92.4, 12, 11.2), _cara(0, 90.4, .95), tubo((0, 84, 2), (0, 79, 2.6)), *_brazo((8.4, 76.4), (17.2, 70), (20.4, 84.6), r=(3, 2.5, 1.8)), *_brazo((-8.4, 76.4), (-12.4, 64), (-13.4, 51.4), r=(3, 2.5, 1.8)),
          tubo((21, 86, 1.7), (20, 91.4, .85)), tubo((21, 86, 1.7), (22.4, 91.8, .85)), tubo((21, 86, 1.7), (24.4, 90.6, .85)), tubo((21, 86, 1.6), (18, 88.4, .8))]
    mo = [mancha((-8.6, 78), (-4.4, 80.4), (0, 74), (4.4, 80.4), (8.6, 78), (7.4, 70), (6, 62.4), (8.6, 51), (8.6, 40), (10.2, 22), (13.4, 4.6, 1), (3.6, 3.6, 1), (2, 24), (0, 43), (-2, 24), (-3.6, 3.6, 1), (-13.4, 4.6, 1), (-10.2, 22), (-8.6, 40), (-8.6, 51), (-6, 62.4), (-7.4, 70))]
    pe = [quita(ovalo(0, 92.4, 11.9, 11.1), mancha((0, 95.6), (3.8, 94.4), (4.8, 90.6), (4.2, 87), (2, 82), (3, 78), (-3, 78), (-2, 82), (-4.2, 87), (-4.8, 90.6), (-3.8, 94.4)))]
    ci = [tubo((-5.8, 62.4, 1.1), (5.8, 62.4, 1.1))]
    return .97, cu + [tubo((-7, 2, 2), (-10, 1.6, 1.7)), tubo((7, 2, 2), (10, 1.6, 1.7))], [(2, mo), (3, pe), (0, ci)]


def panuelo():
    cu = [_cara(0, 91, .95), tubo((-3.6, 5, 2.3), (-6, 1.8, 2)), tubo((3.6, 5, 2.3), (6, 1.8, 2))]
    ve = [mancha((-9.6, 77), (0, 81), (9.6, 77), (9, 62), (10.4, 40), (13.4, 7.4, 1), (0, 4.8), (-13.4, 7.4, 1), (-10.4, 40), (-9, 62)), tubo((-9.4, 74.4, 3.4), (-13, 62.4, 3.2), (-3, 57.6, 2.6)), tubo((9.4, 74.4, 3.4), (13, 62.4, 3.2), (4, 58.6, 2.6))]
    pa = [quita(mancha((0, 99.8), (5.8, 97.4), (7.6, 90), (7.4, 82), (11, 75.6), (6, 69.4), (-1, 66.4), (-7.6, 69.6), (-11, 75.8), (-7.4, 82), (-7.6, 90), (-5.8, 97.4)), ovalo(0, 90.4, 4, 5.4))]
    li = [mancha((-7, 66.4, 1), (4.6, 68.6, 1), (6.6, 54.6, 1), (-5, 52.4, 1))]
    ma = [tubo((8.6, 58, 2.7), (4.4, 59.4, 1.9), (2.4, 60.6, 1.2)), tubo((-8.6, 57.4, 2.7), (-4.4, 58, 1.9), (-2, 58.6, 1.2))]
    return .95, cu, [(2, ve), (1, pa), (3, li), (0, ma)]


def paseaperro():
    cu = [_perfil(-3, 91.4, 1.02, 0, True), tubo((0, 84.4, 3), (.8, 79.4, 3.8)), *(pa := [*_paso((0, 49), (-6.4, 28), (-8, 7), r=(5.8, 4.2, 2.9), pie=(-5.6, 0)), *_paso((.8, 49), (3.6, 28), (13, 11), r=(5.8, 4.2, 2.9), pie=(-4.4, -4.2))])]
    ch = [mancha((6, 79.4), (1, 82), (-4.6, 79.6), (-7, 71), (-6.6, 58), (-7.6, 45.6, 1), (0, 44), (8, 45.6, 1), (7, 60), (7.6, 72))]
    br = _brazo((1, 75.4), (4.6, 62.6), (-8.4, 56.4), r=(3.6, 3, 2.1))
    pe = [mancha((-8.6, 95.6), (-6.4, 100), (0, 100.6), (4, 96.6), (4, 89.6), (1.8, 87), (.2, 89.4), (-1.4, 93.8), (-5.4, 94.8)), mancha((-8.8, 87.6), (-9, 84.6), (-5, 82.8), (-.6, 86.2), (0, 90), (-3.4, 87.8), (-6.4, 88.6))]
    co = [tubo((-10.4, 55.4, .5), (-19, 36, .45), (-26.4, 22.6, .5))]
    pr = [tubo((-19.6, 15, 4.4), (-10, 14.6, 3.8)), tubo((-21.6, 17, 3.4), (-26, 22.6, 2.5)), ovalo(-27.4, 25, 3.8, 3.1), tubo((-29, 24.4, 2.2), (-33, 23, 1.5)), tubo((-25.4, 27, 1.7), (-23.6, 21.6, 1.8)), tubo((-21.4, 12, 1.8), (-22.6, 1.6, 1.3), (-24, 1.2, 1.2)), tubo((-18, 12, 1.8), (-17.6, 1.6, 1.3), (-19, 1.2, 1.2)), tubo((-9.4, 13, 2.4), (-8, 7, 1.7), (-9.4, 1.6, 1.3), (-10.8, 1.2, 1.2)), tubo((-12.4, 12.6, 2.2), (-12.6, 1.6, 1.3), (-14, 1.2, 1.2)), tubo((-7, 16.6, 1.5), (-3, 21.6, 1.1), (-2.6, 25, .7))]
    return 1.02, cu + co + pr, [_pantalon(pa[0], pa[2], bajo=5.5), (2, ch), (0, br), (3, pe), (3, pr)]


def corre():
    cu = [_perfil(4.6, 84, 1.4, -4), tubo((1, 74.6, 3), (-.8, 69.4, 3.6)), tubo((-1.6, 45, 5.2), (12.6, 37.6, 4), (10.4, 20, 2.9)), tubo((10.4, 17, 2.6), (17, 17.4, 2)), tubo((-2.4, 45, 5.2), (-9.6, 27, 3.9), (-23, 23.6, 2.8)), tubo((-25.4, 23, 2.6), (-26, 16.6, 2)),
          *_brazo((-3, 65), (-15, 62), (-20, 72), r=(3.4, 2.8, 2.1))]
    ca = [mancha((-6.4, 68), (-1, 72), (4.6, 69), (6.8, 59), (4.6, 47, 1), (-2, 44), (-8, 45.6, 1), (-7.2, 57))]
    pa = [mancha((-7.6, 47.6), (-1, 45.6), (4.6, 48), (15, 42.4), (15.4, 34.4, 1), (8.6, 33.4, 1), (2, 38), (-6, 26, 1), (-14, 29.4, 1), (-9.6, 40))]
    br = _brazo((.6, 65), (8, 54.6), (18.4, 60), r=(3.5, 2.9, 2.1))
    pe = [mancha((11, 92.6), (6.4, 96), (-1.6, 95), (-6, 88.6), (-5.6, 80), (-3, 78.6), (-1, 83.6), (1.6, 88), (6.6, 89.4), (11.6, 90)), tubo((-4, 92, 1.2), (-7.6, 93.6, .8)), tubo((-1, 95, 1.2), (-4, 97.6, .8))]
    return .62, cu, [(1, ca), (2, pa), (0, br), (3, pe)]


def abuela():
    cu = [_perfil(6.6, 78.6, .98, -8), tubo((3, 73, 2.6), (0, 69.6, 3.4)), *_paso((0, 24), (1.6, 18), (2, 7), r=(3.6, 3.3, 2.6)), *_paso((-4, 24), (-5, 18), (-7, 7), r=(3.6, 3.3, 2.6)), ovalo(-1.6, 86, 3.6, 3.3)]
    ab = [mancha((-6.2, 68.6), (0, 72.6), (5, 69), (7.6, 61), (7.6, 50), (9, 36), (9.8, 21, 1), (0, 19.4), (-11.4, 21, 1), (-10.6, 36), (-10.4, 50), (-10.4, 60))]
    ch = [mancha((-6.6, 69.6), (0, 73.4), (5.6, 69.6), (8.6, 58.6), (4, 52), (-2, 47, 1), (-8, 52), (-11.4, 58))]
    br = _brazo((-3, 65), (-8.4, 53), (-14.6, 45), r=(3.4, 2.8, 2))
    pe = [mancha((11.8, 83.4), (8, 86.4), (2, 85.8), (-.4, 80.4), (1.6, 75), (3.6, 77), (4.6, 81), (8.4, 82.4)), ovalo(-1.4, 85.8, 3.5, 3.2)]
    ca = [mancha((-26.6, 37, 1), (-17.4, 38.6, 1), (-15.6, 10, 1), (-25, 9, 1)), tubo((-17, 36, .8), (-14.6, 47, .8), (-18, 48, .9)), quita(ovalo(-24.6, 5, 5, 5), ovalo(-24.6, 5, 2.4)), tubo((-16.4, 11, .9), (-14.6, 1.2, .9)), mancha((-27.4, 38.6), (-22, 41.6), (-16.8, 39.8), (-17, 35.4, 1), (-27, 33.8, 1))]
    return .94, cu + ca, [(2, ab), (0, ch), (0, br), (3, pe), (3, ca)]


def guitarra():
    ca = [_cara(-.6, 91, .98, 4), tubo((-.4, 84, 2.4), (0, 79, 3))]
    fu = [quita(junta([tubo((7, 82, 2.6), (12.6, 106.6, 2.8), (13.4, 110, 3.6)), mancha((10, 84), (-1, 80), (-9.4, 74), (-11.6, 64), (-14.6, 52), (-6.6, 42.6), (4, 44), (9.4, 54), (8.6, 66), (12, 76))]), *ca)]
    cu = [*ca, *(pa := [*_pierna(-3.8, -4.4, -4.6, (5.2, 3.8, 2.7), 49, -1), *_pierna(3.8, 5.4, 7.6, (5.2, 3.8, 2.7), 49, 1)]), *_brazo((9.6, 75.4), (13.8, 63.4), (13, 51), r=(3.2, 2.7, 2)), *fu]
    ch = [mancha((-10.4, 77.6), (-4, 81), (4, 81), (10.4, 77.6), (9, 66), (8.4, 51, 1), (.6, 50, 1), (0, 76, 1), (-.6, 50, 1), (-8.4, 51, 1), (-9, 66)), tubo((-9.6, 74.6, 3.3), (-14.4, 64.6, 2.8), (-6.6, 70.6, 2.2))]
    pe = [mancha((-.6, 99.6), (4.4, 97.8), (6, 92.6), (5.8, 86), (4.4, 90.6), (2.6, 95), (-2.4, 95), (-5, 91), (-6, 85.6), (-7, 91), (-5.8, 97.4))]
    co = [tubo((-6.4, 79.6, 1.1), (6.6, 56, 1.1))]
    return .98, cu, [_pantalon(pa[0], pa[2], bajo=5), (3, fu), (2, ch), (0, co), (3, pe)]


def sentada():
    """De perfil, sentada, contando algo con la mano. El asiento queda en y = 27."""
    cu = [_perfil(1.6, 73.6, .97, 1), tubo((-.6, 66.6, 2.5), (-1.6, 62, 3)), tubo((-3.4, 32.4, 5.4), (15.4, 32, 4), (16.4, 7.4, 2.4)), tubo((16.2, 3.6, 2.3), (22.4, 2.2, 1.8)), tubo((-2, 32.4, 5), (14, 30.4, 3.8), (10, 8, 2.4)), tubo((9.8, 3.8, 2.3), (15.6, 2.2, 1.8))]
    ch = [mancha((-6, 61.6), (-1.6, 64.4), (3, 61.6), (5.4, 54), (4.2, 44), (4.6, 31, 1), (-4, 27.4), (-9.6, 31), (-7, 44))]
    br = _brazo((-1.6, 57.6), (-1, 44.6), (11.6, 50), r=(3, 2.6, 1.8)) + [tubo((13, 51, 1.5), (17, 54, .8))]
    pe = [mancha((6.4, 79.2), (2.8, 81.6), (-3, 80.6), (-6.2, 75.6), (-6.6, 67), (-7.4, 59.6), (-3.6, 58.4), (-2.6, 66), (-1, 72.6), (2, 76.2), (6.6, 77))]
    return .95, cu, [(2, ch), (0, br), (3, pe)]


def teclea():
    """De perfil, sentado, con las manos en un teclado que esté a y = 43. El asiento queda en y = 27."""
    cu = [_perfil(4.2, 72.4, 1, -10), tubo((1, 65.6, 2.8), (-1, 61, 3.6)), tubo((-3.4, 32.6, 5.8), (15, 32.4, 4.3), (17.4, 7.4, 2.7)), tubo((17, 3.6, 2.4), (23.6, 2.2, 1.9)), tubo((-2, 32.4, 5), (12, 30.4, 3.8), (6, 8.4, 2.5)), tubo((5.6, 4, 2.3), (11, 2.2, 1.8))]
    ch = [mancha((-6, 61), (-1, 64), (4, 61), (6, 53), (5, 43), (5, 31, 1), (-4, 27.4), (-10, 31), (-8.6, 46))]
    br = _brazo((-1, 57), (1, 45), (15.4, 45.4), r=(3.4, 2.8, 2)) 
    pe = [mancha((9.8, 76.6), (6, 80), (-.4, 79.8), (-3.6, 74), (-2.4, 67.4), (0, 68.8), (1.4, 73.4), (5, 75), (9.8, 74.8))]
    return 1, cu, [(2, ch), (0, br), (3, pe)]


GENTE = [nina, mochila, bolso, mono, baston, embarazada, ruedas, sombrero, cruzados, movil, gorra, hombros, afro, panuelo, paseaperro, corre, abuela, guitarra]
SENTADAS = [sentada, teclea]


def _de_pie(f):
    """La silueta entera, con una tira de suelo que junta los pies, y las capas de encima."""
    k, cuerpo, capas = f()
    todo = junta(cuerpo + [s for _, c in capas for s in c])
    caja = (-40, -3, 34, 136) if f in (hombros, paseaperro) else (-34, -3, 34, 118)
    x = np.arange(caja[0], caja[2])
    d = todo(x, np.full(x.shape, 1.6))
    pisa = x[d < .6] if (d < .6).any() else np.array([-9., 9.])
    suelo = lambda X, Y: np.maximum(np.maximum(pisa.min() - .5 - X, X - pisa.max() - .5), np.maximum(Y - 1.5, -Y))
    if f is corre:  # quien no pisa lleva un puntal
        todo = junta([todo, tubo((2, 34, 1.6), (1, 0, 2.2))], .8)
    sil = lambda X, Y: np.maximum(np.minimum(todo(X, Y), suelo(X, Y)), -Y)
    return k, _pisos([(0, [sil])] + capas, caja)


def _pisos(capas, caja, paso=.45):
    """De formas a contornos. Cada capa sube un piso sobre las que tapa: [(tono, piso, [polígonos])…]. La primera es la base (piso 0)."""
    sale, vistas = [], []
    X, Y = np.meshgrid(np.arange(caja[0], caja[2], .9), np.arange(caja[1], caja[3], .9))
    for i, (tono, formas, *piso) in enumerate(capas):
        f = junta(formas) if i else formas[0]
        p = piso[0] if piso else None
        g = (lambda X, Y, f=f: np.maximum(f(X, Y) + .22, .3 - Y)) if i and p is None else f
        v = g(X, Y) < -.3
        if p is None:
            p = 1 + max([q for w, q in vistas if (w & v).sum() > 2] or [0]) if i else 0
        if i and not piso:
            vistas.append((v, p))
        sale.append((tono, p, contornos(g, caja, paso, minimo=1.2 if i else 2.5)))
    return sale


# ── los perros ─────────────────────────────────────────────────────────
def rizo(x, y, rx, ry=None, n=11, r=.3, gira=0):
    """Una bola de pelo rizado: contorno de ondas."""
    ry = ry or rx
    c = [ovalo(x + rx * (1 - r * .6) * math.cos(a) , y + ry * (1 - r * .6) * math.sin(a), r * (rx + ry) / 2 * 1.02) for a in [2 * math.pi * (i + .3) / n for i in range(n)]]
    return junta([ovalo(x, y, rx * .86, ry * .86)] + c, .5)


def crece(f, r):
    return lambda X, Y: f(X, Y) - r


def corta(a, b):
    return lambda X, Y: np.maximum(a(X, Y), b(X, Y))


def bandas(x, paso, ancho, gira=0):
    c, s = math.cos(math.radians(gira)), math.sin(math.radians(gira))
    return lambda X, Y: np.abs((c * X + s * Y - x) % paso - paso / 2) - ancho / 2


def salchicha():
    """Miran a la derecha y miden unos 100 de largo. Devuelven el dibujo y dónde está cada cosa, para vestirlos."""
    tronco = [mancha((34, 43), (20, 43.6), (0, 41.6), (-22, 43), (-34, 40), (-39, 31), (-35, 21), (-20, 18.4), (0, 19), (18, 16), (32, 17), (38, 26), (39, 36)), tubo((32, 35, 9.6), (43, 52, 7.4))]
    cabeza = [ovalo(47.4, 57, 8.6, 7.8, -10), tubo((52, 55.4, 5.2), (66, 51, 3)), ovalo(68.4, 52.4, 2.1, 1.8)]
    patas = [tubo((29, 23, 7), (32, 11, 4.2), (30, 3.4, 3.4), (34.6, 2.4, 2.7)), tubo((-29, 27, 9.4), (-27, 14, 4.8), (-32, 3.6, 3.3), (-27.4, 2.4, 2.7))]
    return dict(k=.62, color="#9C5F3A", tronco=tronco, cabeza=cabeza, patas=patas, cola=[tubo((-36, 37, 3.2), (-47, 43, 2), (-56, 53, .9))],
                lejos=[tubo((22, 23, 6), (20.4, 11, 3.8), (19, 3.4, 3.2), (23.6, 2.4, 2.6)), tubo((-20, 25, 8), (-16.6, 13, 4.2), (-20.6, 3.6, 3), (-16, 2.4, 2.6))],
                capas=[("#7A4326", [mancha((41.4, 63), (47, 62), (47.6, 53), (45, 42), (39.4, 38), (35.6, 44), (37.4, 55))]), ("#C89666", [tubo((58, 50.6, 2.4), (65, 49.6, 1.8)), ovalo(53.6, 62.4, 1.5, 1)]), (TINTA, [ovalo(53, 59.2, 1.35), ovalo(68.8, 52.8, 1.9, 1.6)])],
                nariz=(68.8, 52.8), copa=(45, 64.4, -10), cuello=(38, 46, 57, 9.6), lomo=[(40, 63), (33, 47), (18, 44), (0, 42), (-20, 43), (-34, 40)], cara=ovalo(57, 55.6, 11, 9.6), alas=(6, 40), arnes=20)


def bulldog():
    tronco = [mancha((32, 52), (10, 51), (-14, 51.6), (-30, 48), (-36.6, 37), (-33, 26), (-16, 24), (6, 20), (24, 15), (37, 20), (41, 34), (39, 46))]
    cabeza = [mancha((30, 76), (43, 78.6), (53, 74.6), (57, 66), (58, 58), (60.6, 50), (57, 43.4), (47, 40.6), (35, 42), (26.6, 50), (25, 64))]
    patas = [tubo((29, 32, 9.6), (34.6, 16, 6), (31, 5, 4.8), (37.4, 3.4, 3.6)), tubo((-25, 36, 11.6), (-21, 19, 6.6), (-26.4, 5.4, 4.6), (-20, 3.4, 3.6))]
    return dict(k=.6, color="#E6D8BF", tronco=tronco, cabeza=cabeza, patas=patas, cola=[tubo((-35, 44, 2.8), (-39.6, 47.4, 1.8))],
                lejos=[tubo((17, 30, 8.6), (13, 16, 5.6), (12, 5, 4.4), (18.4, 3.4, 3.4)), tubo((-13, 34, 9.4), (-9, 18, 5.6), (-12.6, 5, 4.2), (-6.4, 3.4, 3.4))],
                capas=[("#A9794E", [mancha((29.6, 76), (40, 78.6), (50, 75), (51, 67), (45, 61), (36, 64), (27, 62)), corta(tronco[0], mancha((-6, 56), (-34, 54), (-40, 38), (-26, 36), (-10, 40)))]), ("#8A5C39", [mancha((27.4, 74), (30.6, 81.6), (37.6, 79), (36, 70.6), (30.4, 68))]),
                       (HUESO, [mancha((48, 60), (56.6, 60), (60, 51), (57, 44), (48, 41.8), (42.4, 47), (43.4, 55))]), (TINTA, [ovalo(46.4, 66.6, 1.7), ovalo(56.6, 62.6, 2.8, 2.3), tubo((46, 47.4, .35), (52, 49.6, .4), (59, 48.6, .35))]), (HUESO, [mancha((53.4, 49, 1), (56.2, 48.8, 1), (54.9, 52.4, 1))])],
                nariz=(56.6, 62.6), copa=(38, 77.6, -6), cuello=(28, 48, 30, 15), lomo=[(30, 77), (24, 58), (10, 51.6), (-10, 52), (-26, 50), (-36, 42)], cara=ovalo(50, 59, 12.6, 16.6), alas=(0, 48), arnes=24)


def caniche():
    tronco = [rizo(15, 50, 15.4, 16.4, 13, .28), tubo((8, 48, 10.6), (-18, 47, 7.6)), rizo(-20, 45, 9.6, 9.6, 9, .3), tubo((22, 58, 7.4), (30, 74, 5.8))]
    cabeza = [ovalo(33, 79.4, 6.8, 6.2), tubo((37, 78.4, 4), (50, 75.4, 2.3)), ovalo(51.8, 76.8, 1.8, 1.5), rizo(30.6, 88.4, 9.4, 8.6, 10, .32)]
    patas = [tubo((19, 40, 5), (21, 22, 2.7), (20.6, 4, 2.4), (25, 2.2, 2.1)), rizo(20.8, 12, 5.6, 6, 8, .34), tubo((-20, 42, 7), (-14, 28, 3.6), (-25, 14, 2.5), (-24, 3.6, 2.3), (-19.6, 2.2, 2.1)), rizo(-24.4, 12, 5.6, 6, 8, .34)]
    return dict(k=.62, color="#D8AE86", tronco=tronco, cabeza=cabeza, patas=patas, cola=[tubo((-26, 51, 2), (-34, 64, 1.7)), rizo(-36.4, 69.6, 7, 7, 9, .32)],
                lejos=[tubo((11, 40, 5), (10, 22, 2.6), (8, 4, 2.3), (12.4, 2.2, 2)), rizo(8.6, 12, 5.2, 5.6, 8, .34), tubo((-13, 42, 6), (-6, 28, 3.2), (-13, 14, 2.4), (-12, 3.6, 2.2), (-7.6, 2.2, 2)), rizo(-12.6, 12, 5.2, 5.6, 8, .34)],
                capas=[("#C2906A", [rizo(24.4, 74.6, 5.8, 10, 10, .3)]), ("#E5C3A0", [rizo(30.4, 88.2, 8, 7.2, 10, .32), rizo(15, 50, 13, 14, 13, .28)]), (TINTA, [ovalo(37.6, 80.8, 1.25), ovalo(52, 77, 1.8, 1.5)])],
                nariz=(52, 77), copa=(30, 96, 8), cuello=(26, 62, 62, 8.4), lomo=[(24, 92), (20, 70), (4, 62), (-8, 55), (-20, 55), (-29, 48)], cara=ovalo(43, 78, 9.6, 8.6), alas=(0, 55), arnes=30)


def _cresta(lomo, alto=9, n=9, dentro=5):
    """Placas de dinosaurio a lo largo del lomo."""
    p = np.array(curva([(*q, ) for q in lomo] , 8)[:8 * (len(lomo) - 1)] + [lomo[-1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    sale = []
    for i in range(n):
        a, b = [np.array([np.interp(x, s, p[:, 0]), np.interp(x, s, p[:, 1])]) for x in ((i + .02) / n * s[-1], (i + .98) / n * s[-1])]
        t = (b - a) / np.hypot(*(b - a))
        m = np.array([t[1], -t[0]])
        m = m if m[1] > -.2 else -m
        h = alto * (.62 + .5 * math.sin(math.pi * (i + .7) / n))
        c = (a + b) / 2 + m * h + t * h * .22
        a, b = a - m * dentro, b - m * dentro
        sale.append(mancha((*a, 1), (*(a + m * dentro * 1.1), ), (*c, 1), (*(b + m * dentro * 1.1), ), (*b, 1)))
    return sale


def viste(p, disfraz):
    """Las capas de un disfraz sobre un perro: (detrás, encima)."""
    tr, ca, pa = junta(p["tronco"]), junta(p["cabeza"]), junta(p["patas"] + p["lejos"])
    cx, cy, ga, cr = p["cuello"]
    hx, hy, hg = p["copa"]
    ax, ay = p["alas"]
    if disfraz == "dinosaurio":
        ver, osc = "#5F7F46", "#C9973A"
        L = p["lomo"]
        x, y = L[-1]
        cola = tubo((x + 8, y - 8, 11), (x - 8, y - 9, 7.4), (x - 22, y - 5, 4), (x - 34, y + 4, .9))
        traje = quita(junta([crece(tr, 1.7), crece(ca, 2), cola, corta(crece(pa, 1.7), lambda X, Y: p["arnes"] * .55 - Y)], 3), p["cara"], pon(p["cara"], 9, 1), pon(p["cara"], 18, 2))
        dientes = [mancha((*q[0], 1), (*q[1], 1), (*q[2], 1)) for q in _dientes(p["cara"])]
        lunares = [corta(ovalo(a, b, r), crece(tr, -1)) for a, b, r in [(x + 14, y - 5, 3.2), (x + 26, y - 10, 2.4), (x + 38, y - 4, 3.4), (x + 50, y - 10, 2.6), (x + 19, y - 16, 2)]]
        traje = junta([traje, _visera(p["cara"])], 2)
        q = _borde(p["cara"], [30])[0][0]
        lunares.append(ovalo(*(q * 1.0 + (3.4, 6)), .9))
        return [(osc, _cresta(L + [(x - 14, y - 1), (x - 26, y + 1)], 9.5, 11))], [(ver, [traje]), (HUESO, dientes), ("#7E9C5C", lunares)]
    if disfraz == "capa":
        l = cx - p["lomo"][-1][0]
        u, v = p["lomo"][-1]
        capa = mancha((cx + cr * .5, cy + 5), (cx - 4, cy + cr * .75), (cx - l * .4, v + 13), (cx - l * .8, v + 13.4), (u - 12, v + 20), (u - 27, v + 17, 1), (u - 23, v + 9), (u - 26, v, 1), (u - 17, v - 3), (u - 13, v - 10, 1), (u + l * .3, v - 7), (cx - l * .36, v - 9), (cx - 4, cy - cr * .9), (cx + cr * .4, cy - cr * .7))
        o = ((cx + u) / 2 - 7, v + 2.4)
        pliegue = [mancha((cx - l * .34, v + 9), (u + 2, v + 10.6), (u - 18, v + 13), (u + 2, v + 8.6)), mancha((cx - l * .3, v - 4), (u + 4, v - 1.6), (u - 14, v + 1), (u + 4, v - 3.4))]
        nx, ny = p["nariz"]
        ojo = p["capas"][-1 if p["k"] != .6 else 3][1][0]
        return [], [(ROJO, [capa, corta(tubo((cx - 6, cy + cr * .8, 2.4), (cx + cr * .75, cy - cr * .5, 2.4)), crece(junta([tr, ca]), .8))]), ("#8E1B16", pliegue), ("#E3B24A", [ovalo(cx + 1, cy + 1.4, 2.8)]), (HUESO, [hueso(*o, .82, 6)])]
    if disfraz == "abeja":
        am, ne = "#DDA42B", "#2A2320"
        t = corta(crece(tr, 1.5), lambda X, Y: X - (cx - 1) - .45 * (Y - cy))
        ant = [tubo((hx - 3, hy - 2, .7), (hx - 8, hy + 9, .65), (hx - 5, hy + 15, .65)), ovalo(hx - 4.6, hy + 16.4, 2.5), tubo((hx + 2, hy - 2, .7), (hx + 3, hy + 10, .65), (hx + 7.4, hy + 14, .65)), ovalo(hx + 8.6, hy + 15, 2.5)]
        u, v = p["lomo"][-1]
        return [(HUESO, [ovalo(ax - 9, ay + 17, 9, 18, 24)]), (am, ant), ("#8A5B3A", [mancha((u + 4, v + 2, 1), (u - 14, v - 9, 1), (u + 4, v - 16, 1))])], [(am, [t]), (ne, [corta(corta(crece(tr, 1.4), t), bandas(cx, 15, 7, 8))]), (HUESO, [mancha((ax + 2, ay - 6), (ax + 7, ay + 12), (ax + 3, ay + 27), (ax - 6, ay + 29), (ax - 10, ay + 14), (ax - 5, ay - 2))])]
    if disfraz == "payaso":
        az, a = "#3F6E78", math.radians(ga)
        t = corta(crece(tr, 1.5), lambda X, Y: X - cx - .3 * (Y - cy))
        lun = [ovalo(cx - 12 - 11 * i, cy - 6 - 9 * (i % 2) - i, 2.7) for i in range(6)]
        n = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
        gola = lambda r, d: junta([ovalo(cx + n[0] * j * cr * .3 * r + d * math.cos(a), cy + n[1] * j * cr * .3 * r + d * math.sin(a), 4.2, 3.4, ga) for j in range(-4, 5)], .5)
        c, s = math.cos(math.radians(hg)), math.sin(math.radians(hg))
        h = lambda u, v: (hx + c * u - s * v, hy + s * u + c * v)
        gorro = mancha((*h(-7.4, -2.5), 1), h(0, -3.6), (*h(7.4, -2.5), 1), (*h(1, 22), 1))
        return [], [(az, [t]), (HUESO, [corta(l, crece(tr, -.4)) for l in lun]), (ROJO, [gola(1.12, 1.5)]), (HUESO, [gola(.92, -1.6)]), (HUESO, [gorro]), (ROJO, [corta(gorro, bandas(0, 9, 4, 62 + hg)), ovalo(*h(1, 22.6), 3.4), ovalo(*p["nariz"], 3.1)])]
    return [], [(ROJO, [corta(tubo((cx + math.cos(math.radians(ga + 90)) * cr, cy + math.sin(math.radians(ga + 90)) * cr, 1.7), (cx - math.cos(math.radians(ga + 90)) * cr, cy - math.sin(math.radians(ga + 90)) * cr, 1.7)), crece(junta([tr, ca]), .5))])]


def _borde(forma, grados):
    """Los puntos del borde de una forma vistos desde su centro en esos ángulos, y el centro."""
    q = contornos(forma, (0, 20, 90, 110), 1, .02)[0]
    c = q.mean(0)
    an = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0])
    o = np.argsort(an)
    return [np.array([np.interp(math.radians(x), an[o], q[o, j]) for j in (0, 1)]) for x in grados], c


def _dientes(cara):
    """Dientes de la capucha: triángulos hacia dentro por el borde de arriba de la cara."""
    sale = []
    for g in range(48, 150, 20):
        (a, b, m), c = _borde(cara, (g - 8, g + 8, g))
        sale.append((a * 1.04 - c * .04, b * 1.04 - c * .04, m * .66 + c * .34))
    return sale


def _visera(cara):
    """El morro del dinosaurio, por encima de los ojos, con su nariz levantada."""
    q, c = _borde(cara, range(165, 25, -14))
    q = [c + (p - c) * 1.22 for p in q]
    return quita(junta([tubo(*[(*p, 4.6) for p in q]), ovalo(*(q[-1] + (0, 2.4)), 4.2, 3.8)], 2), cara)


def hueso(x, y, k=1, gira=0):
    return pon(junta([tubo((-7, 0, 1.9), (7, 0, 1.9)), ovalo(-8, 2.2, 2.7), ovalo(-8, -2.2, 2.7), ovalo(8, 2.2, 2.7), ovalo(8, -2.2, 2.7)], 1), x, y, k, gira)


RAZAS = dict(salchicha=salchicha, bulldog=bulldog, caniche=caniche)


def _perro(raza, disfraz):
    p = RAZAS[raza]()
    det, enc = viste(p, disfraz)
    caja = (-90, -3, 80, 125)
    cu = junta(p["tronco"] + p["cabeza"] + p["patas"] + (p["cola"] if disfraz != "dinosaurio" else []), 1.6)
    q = [(p["color"], [lambda X, Y: np.maximum(cu(X, Y), -Y)])] + [(c, f, -1) for c, f in det] + [("lejos", p["lejos"], -2 if det else -1)] + p["capas"] + enc
    if disfraz == "dinosaurio":  # la capucha va antes que la cara, y tapa las orejas
        q = [x for x in q if x not in p["capas"]] + [(c, [corta(g, crece(junta([p["cara"], pon(p["cara"], 9, 1), pon(p["cara"], 18, 2)]), -.8)) for g in f]) for c, f in p["capas"]]
    sale = _pisos(q, caja)
    if disfraz == "dinosaurio":  # fuera las astillas que deja el recorte de la capucha alrededor del hocico
        mide = lambda c: abs(np.sum(np.array(c)[:, 0] * np.roll(np.array(c)[:, 1], -1) - np.roll(np.array(c)[:, 0], -1) * np.array(c)[:, 1])) / 2
        sale = [(t, k, [x for x in cs if t != "#5F7F46" or mide(x) > 30]) for t, k, cs in sale]
    return p["k"], sale


# ── bocadillos y fichas ────────────────────────────────────────────────
def losa(x, y, w, h, r=1.0):
    """Un rectángulo de esquinas redondas, por su centro."""
    def f(X, Y):
        a, b = np.abs(X - x) - w / 2 + r, np.abs(Y - y) - h / 2 + r
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    return f


def arco(x, y, r, a, b, g, n=14):
    return tubo(*[(x + r * math.cos(math.radians(a + (b - a) * i / n)), y + r * math.sin(math.radians(a + (b - a) * i / n)), g) for i in range(n + 1)])


def estrella5(x, y, r, dentro=.46, gira=0):
    p = [(r * (1 if i % 2 == 0 else dentro) * math.sin(math.pi * i / 5), r * (1 if i % 2 == 0 else dentro) * math.cos(math.pi * i / 5), 1) for i in range(10)]
    return pon(mancha(*p[::-1]), x, y, 1, gira)


# Lo que lleva impreso un bocadillo, centrado en (0, 0) y de unos 20 de ancho: (color, formas).
DIBUJOS = dict(
    corazon=lambda: (ROJO, [mancha((0, -8.4, 1), (7.4, -1.4), (9.2, 4), (5, 7.8), (0, 4.4, 1), (-5, 7.8), (-9.2, 4), (-7.4, -1.4))]),
    moneda=lambda: ("#B07A24", [aro(0, 0, 8.4, .85), arco(1.2, 0, 4, 48, 312, .95), tubo((-5, 1.2, .7), (1.4, 1.2, .7)), tubo((-5, -1.2, .7), (1, -1.2, .7))]),
    hueso=lambda: ("#8A6237", [hueso(0, 0, 1.05, 14)]),
    pregunta=lambda: (TINTA, [arco(0, 4, 4.2, 175, -45, 1.35), tubo((2.8, .8, 1.35), (.3, -1.6, 1.35), (0, -4, 1.35)), ovalo(0, -8.2, 1.65)]),
    texto=lambda: ("#4C423A", [tubo((-11, 5, 1), (10, 5, 1)), tubo((-11, 0, 1), (11.6, 0, 1)), tubo((-11, -5, 1), (3.4, -5, 1))]),
    corto=lambda: ("#4C423A", [tubo((-10, 2.8, 1), (9, 2.8, 1)), tubo((-10, -2.8, 1), (2.6, -2.8, 1))]),
    huella=lambda: ("#6B4A2E", [mancha((0, 1.4), (4.6, -1.6), (5.4, -5.4), (2.4, -6.8), (0, -6), (-2.4, -6.8), (-5.4, -5.4), (-4.6, -1.6)), ovalo(-6.8, 1.6, 1.8, 2.6, 24), ovalo(-2.6, 5.2, 1.9, 2.8, 8), ovalo(2.6, 5.2, 1.9, 2.8, -8), ovalo(6.8, 1.6, 1.8, 2.6, -24)]),
    estrella=lambda: ("#B07A24", [estrella5(0, 0, 9.4)]))
GLOBOS = dict(
    redondo=([losa(0, 24, 44, 28, 9.5), mancha((-14, 14), (-3, 13), (-8, 6), (-11.4, 0, 1), (-13, 7))], (0, 24)),
    ovalo=([ovalo(0, 26, 23, 15.5), mancha((3, 15), (13, 16), (12.4, 8), (14, 0, 1), (7, 7))], (0, 26)),
    nube=([rizo(0, 26, 22, 14, 12, .36), mancha((-9, 15), (2, 15), (-3.4, 7), (-7.6, 0, 1), (-7.4, 8))], (0, 26)),
    cuadro=([losa(0, 23, 40, 30, 2.2), mancha((2, 9), (12, 9), (9.4, 5), (10.6, 0, 1), (5, 5))], (0, 23)))


def _globo(forma, dibuja):
    """Un bocadillo con la punta en y = 0. Las capas −9 son tinta."""
    formas, (x, y) = GLOBOS[forma]
    q = [(0, [junta(formas, 2.5)])]
    if dibuja:
        c, f = DIBUJOS[dibuja]()
        q.append((c, [pon(junta(f, .4), x, y, 1.12)], -9))
    return 1, _pisos(q, (-32, -3, 32, 50), .3)


def _ficha(i):
    """Una ficha de cliente de 74 x 46: marco, busto recortado y rayitas."""
    _, cuerpo, capas = GENTE[i]()
    copa, k = {0: 94, 3: 106, 4: 89, 6: 80.5, 7: 105, 12: 104, 15: 97, 16: 90}.get(i, 100.5), {0: .62, 3: .8, 7: .8, 12: .74, 15: .66}.get(i, .86)
    x = {4: -6, 6: -1.5, 16: -4, 15: -3, 5: 0, 9: 2, 14: 1}.get(i, 0)
    marco = losa(-21, 0, 24, 34, 1.5)
    va = lambda f: corta(pon(junta(f), -21 + x * k, 13.6 - copa * k, k), crece(marco, -1.1))
    r = random.Random(i)
    raya = lambda y, l, g=1.15: tubo((-3, y, g), (-3 + l, y, g))
    q = [("#EFE5D1", [losa(0, 0, 74, 46, 2.4)]), ("#CDB48C", [marco], -9), (CREMA, [va(cuerpo + [s for _, c in capas for s in c])], 1)]
    q += [("#A67C50" if t == 3 else "#D9C4A0" if t in (1, 2) else CREMA, [va(f)], 2) for t, f in capas if t in (1, 2, 3)]
    q += [("#3E342B", [raya(12.6, r.uniform(18, 29), 1.7)], -9), ("#8D8071", [raya(5.4 - 5.4 * j, r.uniform(14, 34)) for j in range(3)], -9), (ROJO if i % 3 == 0 else "#B07A24", [ovalo(-1.6 + 6 * j, -14, 1.9) for j in range(r.randint(2, 5))], -9)]
    return 1, _pisos(q, (-42, -28, 42, 28), .32)


# fin del dibujo ────────────────────────────────────────────────────────
_dibujos = {}


def dibujo(quien, *mas):
    """Contornos ya calculados: (alto, [(tono, piso, [polígonos])…]). `quien`: número de persona, una función de SENTADAS, o "perro", raza, disfraz. Se guardan en datos/siluetas.json."""
    import hashlib
    import json
    f = GENTE[quien % len(GENTE)] if isinstance(quien, int) else quien
    n = "-".join([f if isinstance(f, str) else f.__name__, *map(str, mas)])
    a = DATOS / "siluetas.json"
    if not _dibujos:
        _dibujos["huella"] = hashlib.md5(Path(__file__).read_text().split("# fin del dibujo")[0].encode()).hexdigest()
        if a.exists():
            g = json.loads(a.read_text())
            _dibujos.update(g if g["huella"] == _dibujos["huella"] else {})
    if n not in _dibujos:
        k, c = {"perro": _perro, "globo": _globo, "ficha": _ficha}[f](*mas) if isinstance(f, str) else _de_pie(f)
        _dibujos[n] = [k, [[t, p, [np.round(x, 3).tolist() for x in q]] for t, p, q in c]]
        a.write_text(json.dumps(_dibujos))
    return _dibujos[n]


# ── de papel a objeto ──────────────────────────────────────────────────
from mathutils.geometry import delaunay_2d_cdt  # noqa: E402

GRUESO = 1.15  # la cartulina, en unidades de dibujo: medio milímetro en una persona de 4,5 cm
_mat = {}


def _mezcla(a, b, t):
    q = [round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(q)


def cartulina(color=CREMA, varia=.05, fibra=1.0, brillo=.88):
    """Cartulina de cerca: grano, pelusa y motas. Cada objeto que la usa sale con un tono un poco distinto (`varia`). La misma para el mismo color."""
    q = (color, varia, fibra, brillo)
    if q in _mat:
        return _mat[q]
    m = _mat[q] = D.materials.new("cartulina-" + color)
    m.use_nodes = True
    t = m.node_tree
    N, L, b = t.nodes, t.links, t.nodes["Principled BSDF"]
    c, ob, suma = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeVectorMath")
    L.new(c.outputs["Object"], suma.inputs[0])
    L.new(ob.outputs["Random"], suma.inputs[1])

    def ruido(escala, detalle, aspero=.6, tuerce=0):
        r = N.new("ShaderNodeTexNoise")
        for k, v in zip(("Scale", "Detail", "Roughness", "Distortion"), (escala, detalle, aspero, tuerce)):
            r.inputs[k].default_value = v
        L.new(suma.outputs[0], r.inputs["Vector"])
        return r.outputs[0]

    def escala(x, a, z, a2, z2):
        r = N.new("ShaderNodeMapRange")
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, z, a2, z2)):
            r.inputs[k].default_value = v
        L.new(x, r.inputs["Value"])
        return r.outputs[0]

    def mates(op, a, z):
        r = N.new("ShaderNodeMath")
        r.operation = op
        for i, x in enumerate((a, z)):
            if isinstance(x, (int, float)):
                r.inputs[i].default_value = x
            else:
                L.new(x, r.inputs[i])
        return r.outputs[0]
    grano, nube = ruido(2300, 4, .65), ruido(95, 3)
    pelo = mates("MULTIPLY", escala(mates("ABSOLUTE", mates("SUBTRACT", ruido(520, 0, .5, .8), .5), 0), 0, .011, 1, 0), escala(ruido(170, 1), .5, .6, 0, 1))  # fibras sueltas: las curvas de nivel de un ruido
    v = mates("MULTIPLY", escala(nube, .3, .7, .94, 1.03), escala(grano, .25, .75, .93, 1.05))
    v = mates("MULTIPLY", v, escala(ob.outputs["Random"], 0, 1, 1 - varia, 1 + varia * .5))
    v = mates("MULTIPLY", v, escala(pelo, 0, 1, 1, .88))
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Color"].default_value = rgb(color)
    L.new(v, h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value, b.inputs["Sheen Weight"].default_value = brillo, .22, .1
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .5 * fibra, .00016
    L.new(mates("ADD", grano, mates("MULTIPLY", pelo, .35)), z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def _canto(color):
    """El corte deja ver el alma de la cartulina, más clara."""
    return cartulina(_mezcla(color, HUESO, .38), .03, 1.6)


class Pieza:
    """Va juntando láminas de cartulina en una sola malla. `plano`: "frente" (de pie, la cara buena mira a −y), "lado" (de pie, mira a −x) o "suelo" (tumbada, mira arriba)."""

    def __init__(self, plano="frente"):
        self.plano = plano
        self.v, self.f, self.m, self.mats, self.n = [], [], [], [], 0

    def mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _mete(self, v, f, m):
        self.v.append(np.asarray(v, float))
        self.f += [tuple(int(i) + self.n for i in q) for q in f]
        self.m += [m] * len(f)
        self.n += len(v)

    def _pon(self, q, d):
        u, v, d = q[:, 0], q[:, 1], np.full(len(q), d)
        return np.stack(dict(frente=(u, d, v), lado=(d, -u, v), suelo=(u, v, -d))[self.plano], 1)

    def lamina(self, polis, delante, detras, cara, canto=None, bisel=.17, fino=0, espalda=True):
        """Una lámina con sus agujeros, de y = `delante` a y = `detras`, y el canto un pelo redondeado. `fino`: malla cada tantas unidades, para poder combarla."""
        ps = [np.asarray(p, float) for p in polis]
        if fino:
            ps = [np.vstack([a + (b - a) * np.arange(k)[:, None] / k for a, b in zip(p, np.roll(p, -1, 0)) for k in [max(1, math.ceil(math.dist(a, b) / fino))]]) for p in ps]
        cara, canto = self.mat(cara), self.mat(canto or cara)
        dentro = []
        for p in ps:
            t = np.roll(p, -1, 0) - p
            t /= np.hypot(*t.T)[:, None] + 1e-9
            m = np.stack([-t[:, 1], t[:, 0]], 1)
            m = m + np.roll(m, 1, 0)
            m /= np.maximum(np.hypot(*m.T), .9)[:, None]
            dentro.append(p + m * bisel)
        co, ed = [], []
        for p in dentro:
            k = len(co)
            co += [tuple(q) for q in p]
            ed += [(k + i, k + (i + 1) % len(p)) for i in range(len(p))]
        if fino:
            a, b = np.min(np.vstack(ps), 0), np.max(np.vstack(ps), 0)
            g = np.stack(np.meshgrid(np.arange(a[0], b[0], fino) + .37, np.arange(a[1], b[1], fino) + .41), -1).reshape(-1, 2)
            co += [tuple(q) for q in g[self._en(g, ps)]]
        ve, _, tr, *_ = delaunay_2d_cdt([Vector(q) for q in co], ed, [], 0, 1e-5)
        ve, tr = np.array([tuple(q) for q in ve]), np.array([q for q in tr if len(q) == 3])
        a, b, c = ve[tr[:, 0]], ve[tr[:, 1]], ve[tr[:, 2]]
        gira = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        tr = np.where((gira < 0)[:, None], tr[:, ::-1], tr)[(np.abs(gira) > 1e-7) & self._en((a + b + c) / 3, dentro)]
        h = self._pon
        self._mete(h(ve, delante), tr, cara)
        if espalda:
            self._mete(h(ve, detras), tr[:, ::-1], cara)
        for p, q in zip(ps, dentro):
            n = len(p)
            an = [h(q, delante), h(p, delante + bisel), h(p, detras - bisel), h(q, detras)][:4 if espalda else 3]
            fs = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(an) - 1) for i in range(n)]
            self._mete(np.vstack(an), fs, canto)
        return self

    @staticmethod
    def _en(g, ps):
        w = np.zeros(len(g), bool)
        for p in ps:
            q = np.roll(p, -1, 0)
            for i in range(0, len(g), 4000):
                x, y = g[i:i + 4000, 0:1], g[i:i + 4000, 1:2]
                with np.errstate(divide="ignore", invalid="ignore"):
                    w[i:i + 4000] ^= (((p[:, 1] > y) != (q[:, 1] > y)) & (x < (q[:, 0] - p[:, 0]) * (y - p[:, 1]) / (q[:, 1] - p[:, 1]) + p[:, 0])).sum(1) % 2 == 1
        return w

    def tinta(self, polis, delante, mat):
        """Algo impreso: una cara sin canto, pegada a la de debajo."""
        return self.lamina(polis, delante - .06, delante, mat, bisel=.03, fino=2.3, espalda=False)

    def malla(self, nombre, k=1.0, comba=None, liso=True):
        """La malla, a escala `k`. `comba`: función (v) → v para doblar la lámina antes de escalar."""
        v = np.vstack(self.v)
        if comba:
            v = comba(v)
        me = D.meshes.new(nombre)
        me.from_pydata((v * k).tolist(), [], self.f)
        me.polygons.foreach_set("material_index", self.m)
        for m in self.mats:
            me.materials.append(m)
        if liso:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(32))
        me.update()
        return me


def _comba(semilla, fuerza=1.0, alto=100):
    """El papel nunca está plano: un poco abarquillado, y más por arriba."""
    r = random.Random(str(semilla))
    a, b, c, e = r.choice((-1, 1)) * r.uniform(.7, 1.3), r.uniform(-1.5, 1.5), r.uniform(0, 6), r.uniform(-.35, .35)

    def f(v):
        z = np.clip(v[:, 2] / alto, 0, 1.3)
        s = z * z * (3 - 2 * np.minimum(z, 1))
        v[:, 1] += fuerza * s * (a * ((v[:, 0] / 13) ** 2 - .4) + b * z + e * v[:, 0] / 6 + .3 * np.sin(v[:, 0] * .22 + v[:, 2] * .09 + c))
        return v
    return f


def vacio(nombre, en=(0, 0, 0), gira=0):
    e = D.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = .005
    e.location, e.rotation_euler = en, (0, 0, math.radians(gira))
    return e


def cuelga(padre, *os):
    for o in os:
        o.parent = padre
    return padre


def _color(t, tonos):
    return t if isinstance(t, str) else tonos[t]


TONOS = {"suave": (CREMA, "#F6ECD8", "#DCC498", "#B98E5E", "#4A3B2F", "#CDB892"), "blanco": (CREMA, "#F2E5CC", "#EBD9B8", "#E4CFAA", "#CDB48A", "#E8D5B2")}
_mallas = {}


def _hecha(clave, hace):
    if clave not in _mallas:
        _mallas[clave] = hace()
    return _mallas[clave]


def _tinte(color, tonos):
    """Con `color`, toda la persona es de ese color, y las capas, de sus vecinos."""
    if color is None:
        return TONOS[tonos]
    return color, _mezcla(color, "#FFFFFF", .14), _mezcla(color, "#000000", .16), _mezcla(color, "#000000", .5), "#2B211A", _mezcla(color, "#000000", .28)


def _figura(quien, color=None, tonos="suave", semilla=0, fuerza=1.0):
    """La malla de una persona (compartida). También cuánto pisa: x0 y x1."""
    f = GENTE[quien % len(GENTE)] if isinstance(quien, int) else quien

    def hace():
        k, capas = dibujo(f)
        q, to = Pieza(), _tinte(color, tonos)
        for t, piso, polis in capas:
            c = _color(t, to)
            y = -GRUESO / 2 - .85 * piso
            q.lamina(polis, y, GRUESO / 2 if not piso else y + .5, cartulina(c), _canto(c), fino=5 if not piso else 6)
            if piso and t != 4:
                q.lamina(polis, -y - .5, -y, cartulina(c), _canto(c), fino=6)
        x = np.vstack([np.array(p) for p in capas[0][2]])
        x = x[x[:, 1] < .5][:, 0]
        return q.malla("persona-" + f.__name__, k * .00045, _comba((f.__name__, semilla), fuerza)), (x.min() * k, x.max() * k)
    return _hecha(("persona", f, color, tonos, semilla), hace)


def _pie(cual, x0, x1, color):
    """Con qué se aguanta: "pestaña" (doblada hacia atrás), "delante" (la misma, hacia la cámara) o "peana" (dos medias lunas cruzadas)."""
    def hace():
        c = color or CREMA
        if cual == "peana":
            q = Pieza("lado")
            for x in (x0 + (x1 - x0) * .16, x1 - (x1 - x0) * .16):
                q.lamina([curva([(-8, 0, 1), (8, 0, 1), (7.4, 2.6), (3.4, 5), (0, 5.6), (-3.4, 5), (-7.4, 2.6)], 4)], x - GRUESO / 2, x + GRUESO / 2, cartulina(c), _canto(c))
        else:
            s = 1 if cual == "pestaña" else -1
            t = curva([(x0, 0, 1), (x1, 0, 1), (x1 - .4, 7), (x1 - 2, 9), (x0 + 2, 9), (x0 + .4, 7)], 4)
            q = Pieza("suelo").lamina([[(x, y * s) for x, y in t][::s]], -GRUESO * .8, 0, cartulina(c), _canto(c))
        return q.malla("pie", .00045)
    return _hecha(("pie", cual, round(x0, 1), round(x1, 1), color), hace)


def persona(i, en=(0, 0, 0), gira=0, color=None, alto=.045, pie="pestaña", tonos="suave", semilla=None):
    """Una persona de cartulina, de pie. `i`: 0 a 17 (ver GENTE) o el nombre ("embarazada"). `alto`: lo que mediría un adulto; cada cual guarda su proporción.

    Mira a la cámara (−y). `color`: toda de ese color. `pie`: "pestaña", "delante", "peana" o None. Devuelve un padre vacío; `figura(p)` es la lámina (se tumba girando en x)."""
    if isinstance(i, str):
        i = next(k for k, f in enumerate(GENTE + SENTADAS) if f.__name__ == i)
    f = (GENTE + SENTADAS)[i] if i >= len(GENTE) else GENTE[i]
    me, (x0, x1) = _figura(f, color, tonos)
    r = random.Random(f"{i}{semilla}{en}")
    p = vacio("persona-" + f.__name__, en, gira + r.uniform(-1.5, 1.5))
    o = obj("figura", me, None, (0, 0, .0001), (r.uniform(-1.6, .4), r.uniform(-.7, .7), 0))
    o.scale = (alto / .045,) * 3
    cuelga(p, o)
    if pie:
        q = obj("pie", _pie(pie, x0, x1, color))
        q.scale = o.scale
        cuelga(p, q)
    p["alto"] = dibujo(f)[0] * alto
    return p


def figura(p):
    """La lámina de una persona, un perro o un bocadillo: lo que gira para tumbarse o levantarse."""
    return next(o for o in p.children if o.name.startswith("figura"))


def levanta(p, t, dura=.55, desde=-88, pasa=7):
    """Se levanta del suelo desde el segundo `t`, girando por los pies, se pasa un poco y se asienta."""
    o = figura(p)
    a, (_, y, z) = o.rotation_euler.x, o.rotation_euler
    for u, g in ((0, math.radians(desde)), (.62, a + math.radians(pasa)), (.84, a - math.radians(pasa * .35)), (1, a)):
        clave(o, t + dura * u, rotation_euler=(g, y, z))
    ritmo(o, "SINE", "EASE_IN_OUT")
    return p


# ── la multitud ────────────────────────────────────────────────────────
class _Nodos:
    """Un árbol de nodos de geometría escrito como cuentas."""

    def __init__(self, nombre):
        self.t = D.node_groups.new(nombre, "GeometryNodeTree")
        for d in ("INPUT", "OUTPUT"):
            self.t.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
        self.e, self.s = self.n("NodeGroupInput"), self.n("NodeGroupOutput")

    def n(self, tipo, **k):
        q = self.t.nodes.new(tipo)
        for a, v in k.items():
            setattr(q, a, v)
        return q

    def une(self, a, b):
        self.t.links.new(a, b)

    def m(self, op, *a):
        q = self.n("ShaderNodeMath", operation=op)
        for i, x in enumerate(a):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                self.une(x, q.inputs[i])
        return q.outputs[0]

    def dato(self, nombre, tipo="FLOAT"):
        q = self.n("GeometryNodeInputNamedAttribute", data_type=tipo)
        q.inputs["Name"].default_value = nombre
        return next(o for o in q.outputs if o.enabled and o.name == "Attribute")


def sitios(n, zona, separa=.6, hueco=(), semilla=1):
    """`n` sitios repartidos sin pisarse en el rectángulo `zona` = (x0, y0, x1, y1). `hueco`: círculos (x, y, radio) que se dejan libres."""
    r = np.random.default_rng(semilla)
    x0, y0, x1, y1 = zona
    a = math.sqrt((x1 - x0) * (y1 - y0) / n * 1.1547)
    for _ in range(9):
        P = np.array([(x + (j % 2) * a / 2, y) for j, y in enumerate(np.arange(y0, y1, a * .866)) for x in np.arange(x0, x1, a)])
        P += r.uniform(-1, 1, P.shape) * a * (1 - separa) * .8
        for hx, hy, hr in hueco:
            P = P[np.hypot(P[:, 0] - hx, P[:, 1] - hy) > hr]
        if len(P) >= n:
            break
        a *= .97
    return P[np.sort(r.permutation(len(P))[:n])]


def multitud(n=600, zona=(-.4, 0, .4, .8), ola=None, desde=None, tumba=None, puntos=None, quienes=None, gira=0, abre=22, alto=.045, color=None, tonos="suave", hueco=(), semilla=1, pies=True, sube=.55):
    """Cientos o miles de personas de cartulina en un solo objeto (se monta en un segundo).

    `ola` = (t0, t1): se levantan del suelo entre esos segundos, primero las más cercanas a `desde` = (x, y); sin `ola`, ya están de pie. `tumba` = (t0, t1): vuelven a caer.
    `gira`: hacia dónde miran, en grados, y `abre` lo que varía. `hueco` = [(x, y, radio)] para dejar sitio a alguien. `quienes`: qué siluetas (números)."""
    P = np.array(puntos, float)[:, :2] if puntos is not None else sitios(n, zona, hueco=hueco, semilla=semilla)
    n, r = len(P), np.random.default_rng(semilla + 7)
    q = [GENTE.index(f) for f in GENTE] if quienes is None else list(quienes)
    grupo, abajo = D.collections.new("gente"), D.collections.new("pies")
    for j, i in enumerate(q):
        me, (x0, x1) = _figura(i, color, tonos)
        grupo.objects.link(D.objects.new(f"{j:02d}-gente", me))
        abajo.objects.link(D.objects.new(f"{j:02d}-pies", _pie("pestaña", x0, x1, color)))
    me = D.meshes.new("multitud")
    me.from_pydata([(x, y, 0) for x, y in P], [], [])
    d = np.hypot(*(P - (desde if desde is not None else (P[:, 0].mean(), P[:, 1].min()))).T)
    d = d / (d.max() + 1e-9)
    cuando = lambda v: np.full(n, -9.) if v is None else v[0] + (v[1] - v[0]) * np.clip(d + r.normal(0, .035, n), 0, 1.05)
    qu = r.integers(0, len(q), n)
    for i in range(1, n):  # que no se repita con el de al lado
        if qu[i] == qu[i - 1]:
            qu[i] = (qu[i] + 1 + r.integers(0, max(1, len(q) - 1))) % len(q)
    for nom, tipo, v in (("quien", "INT", qu), ("giro", "FLOAT", np.radians(gira + r.normal(0, abre / 2, n))), ("tam", "FLOAT", alto / .045 * r.uniform(.94, 1.05, n)),
                         ("cuando", "FLOAT", cuando(ola)), ("cae", "FLOAT", cuando(tumba) if tumba else np.full(n, 1e6)), ("lean", "FLOAT", np.radians(r.normal(-1, 1.6, n))),
                         ("llano", "FLOAT", np.radians(-r.uniform(84, 88.5, n)))):
        me.attributes.new(nom, tipo, "POINT").data.foreach_set("value", v.astype("i4" if tipo == "INT" else "f4"))
    o = obj("multitud", me)
    g = _Nodos("multitud")
    t = g.m("SUBTRACT", g.n("GeometryNodeInputSceneTime").outputs["Seconds"], 1 / FPS)

    def muelle(cu):  # 0 → 1 con un poco de rebote
        u = g.m("DIVIDE", g.m("MAXIMUM", g.m("SUBTRACT", t, g.dato(cu)), 0), sube / .55)
        v = g.m("DIVIDE", g.m("MULTIPLY", u, u), g.m("ADD", u, .16))
        return g.m("SUBTRACT", 1, g.m("MULTIPLY", g.m("EXPONENT", g.m("MULTIPLY", v, -10)), g.m("COSINE", g.m("MULTIPLY", v, 12))))
    s = g.m("MULTIPLY", muelle("cuando"), g.m("SUBTRACT", 1, g.m("MINIMUM", muelle("cae"), 1)))
    s = g.m("MAXIMUM", s, 0)
    ang = g.m("ADD", g.m("MULTIPLY", g.dato("llano"), g.m("SUBTRACT", 1, s)), g.m("MULTIPLY", g.dato("lean"), s))
    junta_ = g.n("GeometryNodeJoinGeometry")
    for col, x in ((grupo, ang), (abajo, 0.0)) if pies else ((grupo, ang),):
        ci, ins, ro = g.n("GeometryNodeCollectionInfo"), g.n("GeometryNodeInstanceOnPoints"), g.n("ShaderNodeCombineXYZ")
        ci.inputs["Collection"].default_value = col
        ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True
        if not isinstance(x, float):
            g.une(x, ro.inputs[0])
        g.une(g.dato("giro"), ro.inputs[2])
        g.une(g.e.outputs[0], ins.inputs["Points"])
        g.une(ci.outputs[0], ins.inputs["Instance"])
        ins.inputs["Pick Instance"].default_value = True
        g.une(g.dato("quien", "INT"), ins.inputs["Instance Index"])
        g.une(ro.outputs[0], ins.inputs["Rotation"])
        g.une(g.dato("tam"), ins.inputs["Scale"])
        g.une(ins.outputs[0], junta_.inputs[0])
    g.une(junta_.outputs[0], g.s.inputs[0])
    o.modifiers.new("multitud", "NODES").node_group = g.t
    return o


# ── cosas pequeñas de metal, hilo y madera ─────────────────────────────
def metal(color="#C9A04E", rugoso=.3, manchas=.14):
    """Latón, acero o cobre con su uso: zonas más mates y rayitas."""
    q = ("metal", color, rugoso, manchas)
    if q in _mat:
        return _mat[q]
    m = _mat[q] = liso(color, rugoso, 1, .12, 900, nombre="metal")
    N, L, b = m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
    c, r, e = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMapRange")
    ob, su = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeVectorMath")
    r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = 160, 6
    e.inputs["From Min"].default_value, e.inputs["From Max"].default_value, e.inputs["To Min"].default_value, e.inputs["To Max"].default_value = .35, .7, max(.05, rugoso - manchas), rugoso + manchas
    L.new(c.outputs["Object"], su.inputs[0])
    L.new(ob.outputs["Random"], su.inputs[1])
    L.new(su.outputs[0], r.inputs["Vector"])
    L.new(r.outputs[0], e.inputs["Value"])
    L.new(e.outputs[0], b.inputs["Roughness"])
    return m


def _torno(clave_, perfil, mat, vueltas=32):
    """Una malla de torno compartida."""
    def hace():
        o = torno(clave_, perfil, mat, vueltas=vueltas)
        me = o.data
        D.objects.remove(o)
        return me
    return _hecha(("torno", clave_), hace)


def hilo(puntos, grosor=.0004, color=ROJO, cae=.05, t=None, dura=.5, nombre="hilo"):
    """Hilo retorcido que pasa por `puntos` (x, y, z) y cuelga un poco entre uno y otro (`cae`, parte de la distancia). Con `t`, se tiende desde ese segundo."""
    P = [Vector(p) for p in puntos]
    q = []
    for a, b in zip(P, P[1:]):
        l = (b - a).length
        n = max(3, int(l / (grosor * .55)))
        q += [a.lerp(b, i / n) - Vector((0, 0, 4 * cae * l * (i / n) * (1 - i / n))) for i in range(n)]
    q.append(P[-1])

    def seccion():
        c = D.curves.new("cabo", "CURVE")
        c.dimensions = "2D"
        s = c.splines.new("POLY")
        s.points.add(17)
        for i, p in enumerate(s.points):
            a = 2 * math.pi * i / 18
            g = grosor * (.86 + .2 * abs(math.cos(1.5 * a)))
            p.co = (g * math.cos(a), g * math.sin(a), 0, 1)
        s.use_cyclic_u = True
        o = D.objects.new("cabo", c)
        return o
    c = D.curves.new(nombre, "CURVE")
    c.dimensions, c.bevel_mode, c.bevel_object, c.use_fill_caps = "3D", "OBJECT", _hecha(("cabo", grosor), seccion), True
    s = c.splines.new("POLY")
    s.points.add(len(q) - 1)
    for i, (p, v) in enumerate(zip(s.points, q)):
        p.co, p.tilt = (*v, 1), i * .42
    k = ("hebra", color)
    if k not in _mat:
        _mat[k] = liso(color, .82, 0, .5, 5200, .25, nombre="hebra")
        _mat[k].node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .5
    o = obj(nombre, c, _mat[k])
    if t is not None:
        clave(c, t, bevel_factor_end=0)
        clave(c, t + dura, bevel_factor_end=1)
        ritmo(c, "SINE", "EASE_IN_OUT")
        for u, h in ((-1, True), (t, False)):
            clave(o, max(0, u), hide_render=h)
        ritmo(o, "CONSTANT")
    return o


def alfiler(en, color=ROJO, alto=.012, cae=None, hebra=None, nudo=.0065):
    """Alfiler de cabeza de bola clavado en `en`. `hebra`: color del hilo que lleva enrollado a la altura `nudo`. Devuelve su padre."""
    r = random.Random(str(en))
    p = vacio("alfiler", en, r.uniform(0, 360))
    p.rotation_euler.x = math.radians(cae if cae is not None else r.uniform(-7, 7))
    b = .0013
    k = ("esmalte", color)
    if k not in _mat:
        _mat[k] = liso(color, .22, 0, .04, 700, .08, .7, nombre="esmalte")
    cuelga(p, obj("aguja", _torno("aguja%.4f" % alto, [(0, -.002), (.00019, 0), (.00021, alto), (0, alto)], metal("#C9CCD0", .2, .06), 12)),
           obj("bola", _torno("bola" + color + "%.4f" % alto, [(b * math.sin(a), alto + b * .8 - b * math.cos(a)) for a in [math.pi * i / 20 for i in range(21)]], _mat[k])))
    if hebra:
        g = .0004
        cuelga(p, hilo([((.00021 + g) * math.cos(i * .5), (.00021 + g) * math.sin(i * .5), nudo - .0009 + .0006 * i * .5 / (2 * math.pi)) for i in range(38)], g, hebra, 0, nombre="nudo"))
    return p


def red(puntos, enlaces=None, t=None, cada=.05, dura=.35, color=ROJO, alto=.012, nudo=.0065, vecinos=2):
    """Red social: un alfiler en cada punto (x, y) y un hilo por enlace (i, j). Sin `enlaces`, cada uno con sus `vecinos` más cercanos y unos cuantos largos.

    Con `t`, los hilos se tienden uno detrás de otro, cada `cada` segundos. Devuelve (alfileres, hilos)."""
    P = [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in puntos]
    if enlaces is None:
        d = lambda a, b: math.dist(P[a][:2], P[b][:2])
        e = {tuple(sorted((i, j))) for i in range(len(P)) for j in sorted((j for j in range(len(P)) if j != i), key=lambda j: d(i, j))[:vecinos]}
        r = random.Random(4)
        e |= {tuple(sorted(r.sample(range(len(P)), 2))) for _ in range(len(P) // 3)}
        enlaces = sorted(e, key=lambda q: min(d(0, q[0]), d(0, q[1])))
    al = [alfiler(p, color, alto, random.Random(i).uniform(-4, 4), color, nudo) for i, p in enumerate(P)]
    alza = lambda i, j: (P[i][0], P[i][1], P[i][2] + nudo - .0004 + .0005 * ((i * 7 + j * 3) % 4) / 3)
    return al, [hilo([alza(i, j), alza(j, i)], color=color, cae=.035, t=None if t is None else t + cada * k, dura=dura) for k, (i, j) in enumerate(enlaces)]


# ── los bocadillos ─────────────────────────────────────────────────────
def _bocadillo(forma, dibuja, color=None):
    """La malla de un bocadillo de 44 x 40 unidades, con la punta en el origen y la cara a −y (compartida)."""
    def hace():
        q, c0 = Pieza(), color or CREMA
        for t, piso, polis in dibujo("globo", forma, dibuja)[1]:
            if piso == -9:
                if polis:
                    q.tinta(polis, -.5, cartulina(t if color is None else HUESO, .02, .5, .7))
            else:
                q.lamina(polis, -.5, .5, cartulina(c0, .09), _canto(c0), bisel=.2, fino=6)
        return q.malla("bocadillo", .0005, lambda v: _abarquilla(v))
    return _hecha(("bocadillo", forma, dibuja, color), hace)


def _abarquilla(v, f=.0016):
    v[:, 1] += f * v[:, 0] ** 2
    return v


def bocadillo(dibuja="corazon", forma="redondo", en=(0, 0, 0), gira=0, ancho=.022, color=None):
    """Un bocadillo suelto de cartulina. `dibuja`: corazon, moneda, hueso, pregunta, texto, corto, huella, estrella o None. `forma`: redondo, ovalo, nube, cuadro. Su origen es la punta."""
    o = obj("bocadillo", _bocadillo(forma, dibuja, color), None, en, (0, 0, gira))
    o.scale = (ancho / .022,) * 3
    return o


def globo(en=(0, 0, 0), dibuja="corazon", forma="redondo", alto=.05, ancho=.022, gira=0, color=None):
    """Un bocadillo sobre un alambre que nace detrás de una persona: la punta queda a `alto`. Para que salte sobre su cabeza, `salta(globo, t)`. Pon `en` 5 mm por detrás de la persona."""
    p = vacio("globo", en, gira)
    r = random.Random(f"{en}{dibuja}{forma}")
    f = vacio("figura")
    b = bocadillo(dibuja, forma, (0, -.0004, alto), r.uniform(-7, 7), ancho, color)
    b.rotation_euler.y = math.radians(r.uniform(-5, 5))
    x = {"redondo": -.0055, "ovalo": .0066, "nube": -.0035, "cuadro": .0052}[forma] * ancho / .022
    c = D.curves.new("alambre", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .00028, 3
    s = c.splines.new("BEZIER")
    z = [(0, 0, 0), (x * .3 + r.uniform(-.001, .001), .0007, alto * .55), (x * .8, .0005, alto + ancho * .55)]
    s.bezier_points.add(len(z) - 1)
    for q, v in zip(s.bezier_points, z):
        q.co, q.handle_left_type, q.handle_right_type = v, "AUTO", "AUTO"
    a = obj("alambre", c, metal("#B9BCC0", .3, .08))
    cuelga(f, b, a)
    cuelga(p, f, obj("disco", _torno("disco", [(0, 0), (.0034, 0), (.0035, .0003), (.0034, .0006), (0, .0006)], cartulina(TOSTADO), 28)))
    return p


def salta(p, t, dura=.75):
    """El bocadillo salta desde detrás de la persona, tumbado en la mesa, se pasa y tiembla hasta quedarse quieto."""
    f = figura(p)
    r = random.Random(p.name)
    for u, g in ((0, -89), (.3, 14), (.47, -8), (.64, 4), (.82, -1.6), (1, 0)):
        clave(f, t + dura * u, rotation_euler=(math.radians(g), 0, math.radians(g * .12 * r.choice((-1, 1)))))
    ritmo(f, "SINE", "EASE_IN_OUT")
    return p


# ── lo que cae: se simula una vez y se guarda ──────────────────────────
VARIOS = [("redondo", "corazon"), ("ovalo", "texto"), ("nube", "hueso"), ("cuadro", "texto"), ("redondo", "corto"), ("ovalo", "moneda"), ("cuadro", "pregunta"), ("redondo", None), ("nube", "huella"), ("ovalo", "corto"), ("cuadro", "estrella"), ("redondo", "texto")]


def _simula(nombre, mallas, n, sale, topes, fotos, peso=3.0, bota=.05, roza=.6, frena=.12, escala=100.0, sub=24):
    """Deja caer `n` cuerpos con el motor de física y guarda por dónde pasan. `sale(i, r)` → (posición, giro, tamaño, fotograma en que se suelta). Va a escala 100 porque el motor no sabe de milímetros."""
    s = bpy.context.scene
    bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.substeps_per_frame, w.solver_iterations = sub, 20
    s.gravity = (0, 0, -peso * escala)
    w.point_cache.frame_start, w.point_cache.frame_end = 1, fotos
    r = random.Random(5)
    cuerpos, tipo, tam = [], [], []
    chicas = []
    for me in mallas:
        q = me.copy()
        v = np.empty(len(q.vertices) * 3, "f4")
        q.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        c = (v.max(0) + v.min(0)) / 2
        chicas.append((q, c))
        q.vertices.foreach_set("co", ((v - c) * escala).ravel())
        q.update()

    def cuerpo(o, tipo_, forma):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.rigidbody.object_add(type=tipo_)
        o.select_set(False)
        b = o.rigid_body
        b.collision_shape, b.use_margin, b.collision_margin, b.friction, b.restitution = forma, True, .012, roza, bota
        return b
    for tam_, en in [((4, 4, .5), (0, 0, -.5)), *topes]:  # la caja de Bullet se centra en el origen del objeto
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=escala)
        bmesh.ops.scale(b, vec=tam_, verts=b.verts)
        me = D.meshes.new("tope")
        b.to_mesh(me)
        cuerpo(obj("tope", me, None, [x * escala for x in (en[0], en[1], en[2] + tam_[2] / 2)]), "PASSIVE", "BOX")
    for i in range(n):
        k = i % len(mallas)
        en, gi, ta, f = sale(i, r)
        o = obj("cae", chicas[k][0], None, [x * escala for x in en], gi)
        o.scale = (ta,) * 3
        b = cuerpo(o, "ACTIVE", "CONVEX_HULL")
        b.mass, b.linear_damping, b.angular_damping = .2, frena, .25
        b.kinematic = True
        b.keyframe_insert("kinematic", frame=1)
        b.kinematic = False
        b.keyframe_insert("kinematic", frame=max(2, f))
        cuerpos.append(o)
        tipo.append(k)
        tam.append(ta)
    L, Q = np.zeros((fotos, n, 3), "f4"), np.zeros((fotos, n, 4), "f4")
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(fotos):
        s.frame_set(f + 1)
        for i, o in enumerate(cuerpos):
            m = o.evaluated_get(dg).matrix_world
            q = m.to_quaternion()
            L[f, i], Q[f, i] = np.array(m.translation) / escala, q
    for f in range(1, fotos):  # que el giro no dé saltos de signo
        Q[f] *= np.where((Q[f] * Q[f - 1]).sum(1, keepdims=True) < 0, -1, 1)
    np.savez_compressed(DATOS / f"{nombre}.npz", lugar=L.astype("f4"), giro=np.round(Q * 32000).astype("i2"), tipo=tipo, tam=tam, centro=np.array([c for _, c in chicas]))
    print("GUARDADO", nombre, L.shape, "quietos al final:", int((np.abs(L[-1] - L[-6]).max(1) < 1e-4).sum()), flush=True)
    camara((0, -40, 20), (0, 0, 0))


def _reproduce(nombre, mallas, en, gira, t, ritmo_=1.0, n=None, nombre_obj="suelto"):
    """Vuelve a montar una caída guardada, con sus fotogramas clave escritos de golpe. Antes de caer, cada cosa está escondida."""
    q = np.load(DATOS / f"{nombre}.npz")
    L, Q, tipo, tam, C = q["lugar"], q["giro"] / 32000.0, q["tipo"], q["tam"], q["centro"]
    p = vacio(nombre, en, gira)
    F, N = L.shape[:2]
    acc = D.actions.new(nombre)
    tira = acc.layers.new("caida").strips.new(type="KEYFRAME")
    for i in range(min(N, n or N)):
        o = obj(nombre_obj, mallas[tipo[i] % len(mallas)])
        o.parent, o.rotation_mode, o.scale = p, "QUATERNION", (tam[i],) * 3
        w, v = Q[:, i, :1], Q[:, i, 1:]
        g = -C[tipo[i]] * tam[i]  # de su centro a su origen
        l = L[:, i] + g + 2 * np.cross(v, np.cross(v, g) + w * g)
        mueve = np.abs(np.diff(L[:, i], axis=0)).max(1) + np.abs(np.diff(Q[:, i], axis=0)).max(1) * .02 > 2e-5
        k = np.flatnonzero(mueve)
        if t is None or not len(k):
            o.location, o.rotation_quaternion = l[-1], Q[-1, i]
            continue
        a, b = max(0, k[0]), min(F, k[-1] + 2)
        fr = 1 + t * FPS + np.arange(a, b) / ritmo_
        ranura = acc.slots.new(id_type="OBJECT", name=o.name)
        bolsa = tira.channelbag(ranura, ensure=True)
        for ruta, datos in (("location", l), ("rotation_quaternion", Q[:, i])):
            for e in range(datos.shape[1]):
                c = bolsa.fcurves.new(ruta, index=e)
                c.keyframe_points.add(b - a)
                c.keyframe_points.foreach_set("co", np.stack([fr, datos[a:b, e]], 1).ravel())
                c.keyframe_points.foreach_set("interpolation", [1] * (b - a))
                c.update()
        c = bolsa.fcurves.new("hide_render")
        c.keyframe_points.add(2)
        c.keyframe_points.foreach_set("co", [fr[0] - 1, 1, fr[0], 0])
        c.keyframe_points.foreach_set("interpolation", [0, 0])
        ad = o.animation_data_create()
        ad.action, ad.action_slot = acc, ranura
    return p


def simula_avalancha(c, n=340):
    """340 bocadillos caen y se amontonan alrededor de una persona (que se queda en medio, en el origen)."""
    def sale(i, r):
        a, d = r.uniform(0, 2 * math.pi), .012 + .058 * r.random() ** .7
        return (d * 1.15 * math.cos(a), d * math.sin(a) + .004, .17 + .02 * r.random()), (r.uniform(-60, 60), r.uniform(-60, 60), r.uniform(0, 360)), r.choice((.62, .75, .85, 1, 1, 1.15)), 2 + int(150 * (i / n) ** .8)
    _simula("avalancha", [_bocadillo(*q) for q in VARIOS], n, sale, [((.024, .006, .045), (0, 0, 0))], 210)


def avalancha(en=(0, 0, 0), t=0.0, gira=0, ritmo=1.0, n=None, colores=True):
    """La avalancha de bocadillos: 340 caen durante 5 segundos y dejan un montón de unos 15 cm alrededor de `en`, donde cabe una persona. `t=None`: ya caídos. `ritmo`: 2 = el doble de rápido."""
    m = [_bocadillo(f, d, {3: "#D9C6A2", 7: "#C7563F", 9: "#E4D6BC"}.get(i) if colores else None) for i, (f, d) in enumerate(VARIOS)]
    return _reproduce("avalancha", m, en, gira, t, ritmo, n)


def _estrella(radio=.0075):
    """Estrella maciza de cinco puntas con aristas, en el suelo (la cara mira arriba)."""
    def hace():
        b = bmesh.new()
        for i in range(10):
            a, r = math.pi / 2 + math.pi * i / 5, radio * (1 if i % 2 == 0 else .47)
            b.verts.new((r * math.cos(a), r * math.sin(a), .00035))
            b.verts.new((r * math.cos(a), r * math.sin(a), -.00035))
        v = list(b.verts)
        u, d = b.verts.new((0, 0, radio * .2)), b.verts.new((0, 0, -radio * .2))
        for i in range(10):
            j = (i + 1) % 10
            b.faces.new((v[2 * i], v[2 * j], u))
            b.faces.new((v[2 * j + 1], v[2 * i + 1], d))
            b.faces.new((v[2 * i + 1], v[2 * j + 1], v[2 * j], v[2 * i]))
        bmesh.ops.bevel(b, geom=list(b.edges), offset=radio * .035, segments=2, profile=.6, affect="EDGES")
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        me = D.meshes.new("estrella")
        b.to_mesh(me)
        me.materials.append(metal("#C99B45", .27, .13))
        for f in me.polygons:
            f.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(24))
        return me
    return _hecha(("estrella", radio), hace)


def estrella(en=(0, 0, 0), gira=(0, 0, 0), radio=.0075):
    """Una estrella de latón suelta, tumbada. `gira` en grados."""
    return obj("estrella", _estrella(radio), None, en, gira)


def simula_estrellas(c, n=150):
    def sale(i, r):
        a, d = r.uniform(0, 2 * math.pi), .03 * r.random() ** .6
        return (d * math.cos(a), d * math.sin(a), .16 + .02 * r.random()), (r.uniform(0, 360), r.uniform(0, 360), r.uniform(0, 360)), r.choice((.8, 1, 1, 1.2)), 2 + int(95 * i / n)
    _simula("estrellas", [_estrella()], n, sale, [], 160, peso=3.2, bota=.12, roza=.5, frena=.1, sub=60)


def estrellas(en=(0, 0, 0), t=0.0, gira=0, ritmo=1.0, n=None):
    """150 estrellas de latón que caen en 3 segundos y se amontonan (unos 10 cm). `n=5` para las cinco de una reseña. `t=None`: ya caídas."""
    return _reproduce("estrellas", [_estrella()], en, gira, t, ritmo, n)


# ── fichas de cliente ──────────────────────────────────────────────────
def ficha(i=0, en=(0, 0, 0), gira=0, de_pie=False):
    """Una ficha de cliente de 37 x 23 mm: su busto recortado y rayitas. `i`: qué persona. Tumbada en la mesa, o de pie."""
    i = [j for j in range(18) if j != 11][i % 17]

    def hace():
        q = Pieza("suelo")
        for t, piso, polis in dibujo("ficha", i)[1]:
            c = _color(t, TONOS["suave"])
            if not polis:
                continue
            if piso == -9:
                q.tinta(polis, -.85, cartulina(c, .02, .4))
            elif piso == 0:
                q.lamina(polis, -.85, 0, cartulina(c, .06), _canto(c), bisel=.2)
            else:
                q.lamina(polis, -.95 - .42 * piso, -.9, cartulina(c, .03), _canto(c), bisel=.1, espalda=False)
        return q.malla("ficha", .0005)
    return obj("ficha", _hecha(("ficha", i), hace), None, en, (90 if de_pie else 0, 0, gira))


def fichas(filas=5, columnas=3, en=(0, 0, 0), t=0.0, cada=.07, paso=(.0405, .0268), gira=0, desorden=1.0, semilla=3):
    """Fichas que caen de una en una y forman una cuadrícula centrada en `en`. Cada una cae en 0,35 s: toca con una esquina y se aplana. `t=None`: ya puestas. Devuelve (padre, fichas)."""
    p, r, fs = vacio("fichas", en, gira), random.Random(semilla), []
    orden = [(f, c) for f in range(filas) for c in range(columnas)]
    r.shuffle(orden)
    for k, (f, c) in enumerate(orden):
        x, y = (c - (columnas - 1) / 2) * paso[0], ((filas - 1) / 2 - f) * paso[1]
        x, y, g = x + r.uniform(-.0006, .0006) * desorden, y + r.uniform(-.0006, .0006) * desorden, math.radians(r.uniform(-1.8, 1.8) * desorden)
        o = ficha(f * columnas + c + semilla, (x, y, 0))
        o.rotation_euler.z = g
        o.parent = p
        if t is not None:
            a = t + cada * k
            u, v, z = r.uniform(-.3, .3), r.uniform(-.35, .35), r.uniform(-.25, .25)
            dx, dy = r.uniform(-.008, .008), r.uniform(-.008, .008)
            clave(o, a, location=(x + dx, y + dy, .16), rotation_euler=(u, v, g + z))
            clave(o, a + .24, location=(x + dx * .06, y + dy * .06, .0022), rotation_euler=(u * .3, v * .3, g + z * .08))
            clave(o, a + .31, location=(x, y, .0004), rotation_euler=(-u * .05, -v * .05, g))
            clave(o, a + .37, location=(x, y, 0), rotation_euler=(0, 0, g))
            for q in curvas(o.animation_data.action):
                for h, w in zip(q.keyframe_points, (("QUAD", "EASE_IN"), ("SINE", "EASE_OUT"), ("SINE", "EASE_IN_OUT"), ("LINEAR", "EASE_IN"))):
                    h.interpolation, h.easing = w
            clave(o, 0, hide_render=a > .05)
            clave(o, a, hide_render=False)
            next(q for q in curvas(o.animation_data.action) if q.data_path == "hide_render").keyframe_points[0].interpolation = "CONSTANT"
        fs.append(o)
    return p, fs


# ── los perros ─────────────────────────────────────────────────────────
def perro(raza="salchicha", disfraz="dinosaurio", en=(0, 0, 0), gira=0, largo=.055, izquierda=False, pie="peana"):
    """Un perro de cartulina en capas. `raza`: salchicha, bulldog o caniche. `disfraz`: dinosaurio, capa, abeja, payaso o "collar" (sin disfraz). Mira a la derecha, o a la `izquierda`.

    `largo`: del hocico a la cola en un salchicha (los otros guardan su proporción; el salchicha mide de alto la mitad). Devuelve su padre; `figura(p)` es el perro."""
    k, capas = dibujo("perro", raza, disfraz)

    def hace():
        q, base = Pieza(), capas[0][0]
        for t, piso, polis in capas:
            c = _mezcla(base, "#1E1712", .4) if t == "lejos" else t if isinstance(t, str) else CREMA
            if not polis:
                continue
            y = -GRUESO / 2 - .8 * piso if piso > 0 else GRUESO / 2 + (.5 + 1.5 * (-piso - 1)) if piso else -GRUESO / 2
            q.lamina(polis, y, y + (.72 if piso > 0 else GRUESO * .9), cartulina(c, .02), _canto(c), fino=6 if piso else 5)
        x = np.vstack([np.array(p) for p in capas[0][2]])
        x = x[x[:, 1] < 1.5][:, 0]
        return q.malla("perro", .001, _comba((raza, disfraz), .8, 80)), (x.min(), x.max())
    me, (x0, x1) = _hecha(("perro", raza, disfraz), hace)
    p = vacio("perro-" + raza, en, gira)
    o = obj("figura", me, None, (0, 0, .0001))
    e = largo * k / .62 / .1
    o.scale = (-e if izquierda else e, e, e)
    cuelga(p, o)
    if pie:
        q = obj("pie", _pie(pie, x0 + 4, x1 - 8, KRAFT))
        q.scale = (o.scale.x / .45, e / .45 * .8, e / .45 * .8)
        cuelga(p, q)
    return p


def trota(p, t0, t1, hasta, paso=.26, bote=.0035):
    """El perro (o una persona) va a saltitos hasta `hasta` = (x, y), como si alguien lo moviera con la mano."""
    a = Vector(p.location)
    n = max(1, round((t1 - t0) / paso))
    for i in range(n + 1):
        u = i / n
        u = u * u * (3 - 2 * u)
        q = a.lerp(Vector((hasta[0], hasta[1], a.z)), u)
        clave(p, t0 + (t1 - t0) * i / n, location=q)
        if i < n:
            v = (i + .5) / n
            v = v * v * (3 - 2 * v)
            clave(p, t0 + (t1 - t0) * (i + .5) / n, location=a.lerp(Vector((hasta[0], hasta[1], a.z)), v) + Vector((0, 0, bote)))
    ritmo(p, "SINE", "EASE_IN_OUT")
    return p


# ── la tienda ──────────────────────────────────────────────────────────
def _veta(color="#C79E6B", eje="x", mide=.13):
    """Madera de maqueta: el grano de una chapa fotografiada, teñido de `color`, a lo largo de `eje`. `mide`: metros que cubre la foto (cuanto menos, más fina la veta)."""
    k = ("veta", color, eje, mide)
    if k in _mat:
        return _mat[k]
    m = _mat[k] = D.materials.new("veta-%s-%s" % (color, eje))
    m.use_nodes = True
    N, L, b = m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
    c, ob, sep, com, h, z = [N.new("ShaderNode" + x) for x in ("TexCoord", "ObjectInfo", "SeparateXYZ", "CombineXYZ", "HueSaturation", "Bump")]
    L.new(c.outputs["Object"], sep.inputs[0])

    def cuenta(op, a, b_):
        q = N.new("ShaderNodeMath")
        q.operation = op
        for e, v in zip(q.inputs, (a, b_)):
            if isinstance(v, (int, float)):
                e.default_value = v
            else:
                L.new(v, e)
        return q.outputs[0]
    e = "xyz".index(eje)
    a, o1, o2 = sep.outputs[e], *[sep.outputs[i] for i in range(3) if i != e]
    L.new(cuenta("ADD", cuenta("DIVIDE", a, mide), ob.outputs["Random"]), com.inputs[0])
    L.new(cuenta("ADD", cuenta("DIVIDE", cuenta("ADD", o1, o2), mide), cuenta("MULTIPLY", ob.outputs["Random"], 7.3)), com.inputs[1])
    f = N.new("ShaderNodeTexImage")
    f.image = D.images.load(str(ACT / "texturas" / "black_walnut_veneer_01" / "color.jpg"), check_existing=True)
    L.new(com.outputs[0], f.inputs[0])
    q = N.new("ShaderNodeMapRange")
    for n, v in zip(("From Min", "From Max", "To Min", "To Max"), (.24, .46, .52, 1.22)):
        q.inputs[n].default_value = v
    L.new(f.outputs[0], q.inputs["Value"])
    h.inputs["Color"].default_value = rgb(color)
    L.new(q.outputs[0], h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .58, .35
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .5, .00025
    L.new(f.outputs[0], z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def _marco(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _toldo(ancho, sale, arriba, baja, franjas, colores, onda=.0065):
    """Toldo de tiras de cartulina: cae desde la pared, se comba y acaba en ondas."""
    camino = [(-sale * v, arriba - (arriba - baja) * v - .0022 * math.sin(math.pi * v)) for v in [i / 9 for i in range(10)]] + [(-sale - .0004, baja - .0012), (-sale - .0005, baja - onda * .5)]
    os = []
    for i in range(franjas):
        x0, x1 = -ancho / 2 + ancho * i / franjas, -ancho / 2 + ancho * (i + 1) / franjas
        v, f = [(x, y, z) for y, z in camino for x in (x0 + .00012, x1 - .00012)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(camino) - 1)]
        k, r = len(v), (x1 - x0) / 2 - .00012
        y, z = camino[-1]
        v += [((x0 + x1) / 2 + r * math.cos(a), y - .0001, z - r * .9 * math.sin(a)) for a in [math.pi * j / 12 for j in range(1, 12)]]
        f.append((k - 2, k - 1, *range(k, k + 11)))
        me = D.meshes.new("franja")
        me.from_pydata(v, [], f)
        o = obj("franja", me, cartulina(colores[i % 2], .03))
        for q in me.polygons:
            q.use_smooth = True
        s = o.modifiers.new("grueso", "SOLIDIFY")
        s.thickness, s.offset = .00055, 0
        os.append(bisel(o, .00012, 2))
    return os


_luces = {}


def tienda(en=(0, 0, 0), gira=0, vestido=("salchicha", "dinosaurio"), encendida=True, pintura="#33504C", rojo=ROJO):
    """La tienda en miniatura, de cartón y madera: 19 cm de ancho, 14 de alto y 9 de fondo, con toldo a rayas y un perro disfrazado en el escaparate. Sin rótulo: un hueso de latón.

    Las luces de dentro, con `enciende(p, t)`. Mira a −y y la fachada está en y = 0."""
    p = vacio("tienda", en, gira)
    os = []
    def pon_(*q):
        os.extend(q)
        return q[0]
    W, H, F, S = .15, .134, .058, .008  # ancho, alto, fondo y suelo
    clara, osc, kraft, pared = _veta("#C79E6B"), _veta("#6E4A30"), cartulina(KRAFT, .04), cartulina(pintura, .02, 1.3, .75)
    clz = _veta("#C79E6B", "z")
    pon_(caja("base", (W + .036, F + .044, S), osc, (0, F / 2 - .012, 0), r=.0009))
    pon_(caja("escalon", (.036, .012, .003), clara, (.046, -.006, S), (0, 0, .8), .0005))
    vx0, vx1, vz0, vz1, px0, px1, pz1 = -.066, .021, .034, .0905, .031, .061, .0905
    fuera, ven, pue = _marco(-W / 2, S, W / 2, H), _marco(vx0, vz0, vx1, vz1)[::-1], _marco(px0, S + .003, px1, pz1)[::-1]
    q = Pieza()
    m = 1000.0
    mm = lambda c: [(x * m, y * m) for x, y in c]
    q.lamina([mm(c) for c in (fuera, ven, pue)], 0, .6, pared, _canto(pintura), .12)
    q.lamina([mm(c) for c in (fuera, ven, pue)], .75, 1.2, kraft, _canto(KRAFT), .1)
    q.lamina([mm(c) for c in (fuera, ven, pue)], 3.4, 3.9, kraft, _canto(KRAFT), .1)
    pon_(obj("fachada", q.malla("fachada", .001)))
    # el canto del cartón ondulado, que se ve por arriba
    n = 300
    v = [(-W / 2 + .001 + (W - .002) * i / n, .0023 + .00105 * math.sin(i / n * W / .0042 * 2 * math.pi), z) for z in (H - .012, H - .0004) for i in range(n + 1)]
    me = D.meshes.new("onda")
    me.from_pydata(v, [], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])
    pon_(suaviza(obj("onda", me, kraft)))
    # paredes, techo, suelo y fondo de dentro
    crema = cartulina("#E9E0CF", .02)
    for t, e in (((.003, F - .004, H - S - .01), (-W / 2 + .0016, F / 2 + .002, S)), ((.003, F - .004, H - S - .01), (W / 2 - .0016, F / 2 + .002, S)), ((W, .003, H - S - .01), (0, F, S)), ((W, F, .003), (0, F / 2 + .002, H - .0135))):
        pon_(caja("carton", t, kraft, e, r=.0004))
    pon_(caja("papel", (W - .008, .0006, .096), crema, (0, F - .0025, S)))
    pon_(caja("tarima", (.093, F - .01, vz0 - S - .001), clara, (-.0225, F / 2 + .001, S), r=.0005))
    pon_(caja("biombo", (.0012, F - .012, .09), crema, (.0262, F / 2 + .001, S)))
    # zócalo con dos cuarterones y marcos de madera
    for x in (-.0445, -.0005):
        pon_(caja("cuarteron", (.037, .0012, .0155), pared, (x, -.0006, S + .005), r=.0005), caja("junquillo", (.031, .0008, .0095), cartulina(_mezcla(pintura, "#FFFFFF", .1), .02), (x, -.0014, S + .008), r=.0003))
    def marco(x0, z0, x1, z1, a, y=-.0008, g=.0032):
        for t, e, w in (((x1 - x0 + 2 * a, g, a), ((x0 + x1) / 2, y, z0 - a), clara), ((x1 - x0 + 2 * a, g, a), ((x0 + x1) / 2, y, z1), clara), ((a, g, z1 - z0), (x0 - a / 2, y, z0), clz), ((a, g, z1 - z0), (x1 + a / 2, y, z0), clz)):
            pon_(caja("marco", t, w, e, r=.00035))
    marco(vx0, vz0, vx1, vz1, .0032)
    marco(px0, S + .003, px1, pz1, .003)
    pon_(caja("alfeizar", (vx1 - vx0 + .013, .0075, .0022), clara, ((vx0 + vx1) / 2, -.0028, vz0 - .0053), r=.0005))
    for x in (vx0 + (vx1 - vx0) * .5,):
        pon_(caja("parteluz", (.0014, .0016, .0125), clz, (x, .0006, vz1 - .0125), r=.0003))
    pon_(caja("travesano", (vx1 - vx0, .0018, .0014), clara, ((vx0 + vx1) / 2, .0006, vz1 - .0138), r=.0003))
    # la puerta, entornada
    pu = vacio("puerta", (px0 + .0006, .002, S + .003), 0)
    pu.rotation_euler.z = math.radians(9)
    w, h = px1 - px0 - .0012, pz1 - S - .0036
    for t, e, w_ in (((w, .0022, .019), (w / 2, 0, .0004), clara), ((w, .0022, .004), (w / 2, 0, h - .004), clara), ((.0036, .0022, h), (.0018, 0, .0002), clz), ((.0036, .0022, h), (w - .0018, 0, .0002), clz)):
        cuelga(pu, caja("hoja", t, w_, e, r=.0003))
    vid = _mat.setdefault("vidrio", cristal("#F4FAF6", .02))
    cuelga(pu, caja("vidrio", (w - .006, .0004, h - .022), vid, (w / 2, 0, .019), r=.00005))
    cuelga(pu, obj("pomo", _torno("pomo", [(0, 0), (.0004, 0), (.0004, .0012), (.0011, .0017), (.0012, .0024), (.0007, .003), (0, .0031)], metal(), 24), None, (w - .0019, -.001, .034), (90, 0, 0)))
    pon_(pu)
    pon_(caja("cristal", (vx1 - vx0, .0005, vz1 - vz0), vid, ((vx0 + vx1) / 2, .0012, vz0), r=.00005))
    # friso con su hueso de latón, cornisa y pilastras
    pon_(caja("friso", (W + .002, .0042, .021), clara, (0, -.0018, .1055), r=.0006), caja("cornisa", (W + .008, .009, .0032), clara, (0, -.0022, .1268), r=.0007), caja("listel", (W + .004, .006, .0018), clara, (0, -.002, .1037), r=.0005))
    hu = Pieza().lamina([c.tolist() for c in contornos(hueso(0, 0, 1), (-14, -8, 14, 8), .2, .02)], -1.1, 0, metal("#D9AE57", .42, .1), bisel=.25)
    o = pon_(obj("hueso", hu.malla("hueso-laton", .00098), None, (0, -.0039, .1163), (0, -5, 0)))
    pon_(*[caja("pilastra", (.006, .0042, .0975), clz, (x, -.0018, S), r=.0006) for x in (-W / 2 + .003, W / 2 - .003)])
    # toldo y sus varillas
    pon_(*_toldo(W - .006, .034, .1022, .0872, 13, (rojo, HUESO)))
    for x in (-W / 2 + .0055, W / 2 - .0055):
        c = D.curves.new("varilla", "CURVE")
        c.dimensions, c.bevel_depth = "3D", .0004
        l = c.splines.new("POLY")
        l.points.add(1)
        l.points[0].co, l.points[1].co = (x, -.002, .0815, 1), (x, -.0332, .0864, 1)
        pon_(obj("varilla", c, metal()))
    # el escaparate: peana con el perro, cajas, banderines y bombillas
    x = (vx0 + vx1) / 2
    pon_(obj("peana", _torno("peana", [(0, 0), (.0225, 0), (.023, .0005), (.023, .0044), (.0223, .005), (0, .005)], _veta("#8A5B3A"), 64), None, (x + .001, .026, vz0 - .001)))
    if vestido:
        largo = {"salchicha": .05, "bulldog": .044, "caniche": .036}[vestido[0]]
        pon_(perro(*vestido, en=(x + .0045, .0225, vz0 + .004), gira=-4, largo=largo))
    for t, e, g, c in (((.013, .011, .009), (vx0 + .0085, .045, vz0 - .001), 9, "#C9973A"), ((.01, .009, .007), (vx0 + .0092, .0445, vz0 + .008), -14, rojo), ((.012, .01, .0125), (vx1 - .0085, .046, vz0 - .001), -8, "#6F8A72")):
        pon_(caja("cajita", t, cartulina(c, .03), e, (0, 0, g), .0004), caja("lazo", (t[0] * .16, t[1] * 1.03, t[2] * 1.03), cartulina(HUESO), e, (0, 0, g), .0002))
    ba = Pieza()
    for i in range(9):
        a = i / 8
        ba.lamina([[(74 * (a - .5) - 3.3, -5.5 * 4 * a * (1 - a)), (74 * (a - .5), -5.5 * 4 * a * (1 - a) - 7.4), (74 * (a - .5) + 3.3, -5.5 * 4 * a * (1 - a))]], 0, .45, *(lambda c: (cartulina(c, .02), _canto(c)))((rojo, HUESO, "#C9973A")[i % 3]), bisel=.08)
    pon_(obj("banderines", ba.malla("banderines", .001), None, (x, .008, vz1 - .001)))
    bom = _mat.setdefault(("bombilla", p.name), liso("#FFE2B0", .3, nombre="bombilla"))
    bb = bom.node_tree.nodes["Principled BSDF"]
    bb.inputs["Emission Color"].default_value = (1, .62, .3, 1)
    for i, bx in enumerate((x - .027, x, x + .027, (px0 + px1) / 2)):
        z = vz1 - .004 - .0025 * (i % 2)
        pon_(obj("bombilla", _torno("bombilla", [(0, -.0024), (.0011, -.0021), (.0019, -.0011), (.0021, 0), (.0017, .0012), (.0009, .0024), (.0008, .0034), (0, .0034)], bom, 24), None, (bx, .032, z)),
             hilo([(bx, .032, z + .003), (bx, .032, H - .014)], .0002, "#2B2723", 0))
    lz = []
    for x_, y_, w, a in ((x, .03, .3, .07), ((px0 + px1) / 2, .034, .14, .02)):
        l = foco((x_, y_, H - .016), (x_, y_, S), w, a, 3500, .03 if a > .05 else None, "luz-tienda")
        pon_(l)
        lz.append((l.data, "energy", w))
    l = foco((x, .006, vz1 - .001), (x, .03, vz0 + .012), .11, .06, 3700, .006, "luz-tienda")
    pon_(l)
    lz += [(l.data, "energy", .11), (bb.inputs["Emission Strength"], "default_value", 26)]
    for a, b, v in lz:
        setattr(a, b, v if encendida else 0)
    _luces[p.name] = lz
    return cuelga(p, *os)


def enciende(p, t, dura=.4):
    """Las luces de la tienda se encienden en el segundo `t`, con un parpadeo de bombilla."""
    for a, b, v in _luces[p.name]:
        for u, w in ((0, 0), (.12, .7), (.22, .15), (.45, .8), (1, 1)):
            setattr(a, b, v * w)
            a.keyframe_insert(b, frame=1 + (t + dura * u) * FPS)
        setattr(a, b, 0)
        a.keyframe_insert(b, frame=0)
    return p


# ── el espejo negro ────────────────────────────────────────────────────
def _negro(refleja=.42):
    """Cristal negro que refleja `refleja` de la luz de frente, y mucho más de lado."""
    k = ("negro", refleja)
    if k not in _mat:
        m = _mat[k] = liso("#050607", .012, nombre="cristal-negro")
        n = (1 + math.sqrt(refleja)) / (1 - math.sqrt(refleja))
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["IOR"].default_value = n
    return _mat[k]


def espejo(en=(0, 0, 0), gira=0, alto=.155, ancho=.078, refleja=.42, inclina=0):
    """Una losa de cristal negro de pie, del tamaño de un móvil grande (15,5 x 7,8 cm, 8 mm de canto), que refleja de verdad. La cara está en y = 0 y mira a −y. Para romperla, `rompe(p, t)`."""
    p = vacio("espejo", en, gira)
    p.rotation_euler.x = math.radians(inclina)
    o = recorte("losa", [redondo(ancho, alto, .0095, 28)], .008, liso("#0A0B0D", .24, nombre="canto-negro"), (0, .004, alto / 2), (90, 0, 0), .0011)
    o.data.bevel_resolution = 5
    c = Pieza().lamina([[(x * 1000, y * 1000) for x, y in redondo(ancho - .0021, alto - .0021, .0085, 28)]], 0, .3, _negro(refleja), bisel=.04, espalda=False)
    cuelga(o, obj("losa-cara", c.malla("losa-cara", .001), None, (0, 0, .00401), (-90, 0, 0)))
    p["alto"], p["ancho"], p["refleja"] = alto, ancho, refleja
    return cuelga(p, o)


def rompe(p, t=None, fuerza=1.0, semilla=2):
    """Una grieta cruza el espejo en el segundo `t` (o ya está): la cara se parte en trozos que quedan un poco girados, y cada uno refleja por su lado."""
    W, H, r = p["ancho"] * 1000, p["alto"] * 1000, random.Random(semilla)
    losa_ = next(o for o in p.children if o.name.startswith("losa"))
    # la grieta grande baja de arriba a la izquierda hacia abajo a la derecha, y tiene dos ramas
    def quebrada(a, b, n, amp):
        q = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        l = math.dist(a, b)
        u = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
        return [q[0]] + [(x + u[0] * (w := r.uniform(-amp, amp)), y + u[1] * w) for x, y in q[1:-1]] + [q[-1]]
    g = quebrada((-W * .34, H + 4), (W * .3, -4), 11, 4.2)
    r1 = quebrada(g[4], (W * .5 + 5, H * .71), 5, 3)
    r2 = quebrada(g[7], (-W * .5 - 5, H * .2), 5, 3)
    todo = losa(0, H / 2, W - .3, H - .3, 9.3)
    lado = lambda pts, cierre: mancha(*[(x, y, 1) for x, y in list(pts) + cierre])
    izq = lado(g, [(-W, -9), (-W, H + 9)])
    ar1 = lado(list(g[:5]) + r1[1:], [(W, H * .71), (W, H + 9)])
    ab2 = lado(list(g[7:]), [(-W, -9), (-W, H * .2)] + r2[::-1][:-1])
    fuera = lambda f, s=1: (lambda X, Y: s * f(X, Y) + .09)
    y_ = lambda *f: (lambda X, Y: np.maximum.reduce([q(X, Y) for q in f]))
    trozos = [y_(todo, fuera(izq), fuera(ab2, -1)), y_(todo, fuera(izq), fuera(ab2)), y_(todo, fuera(izq, -1), fuera(ar1)), y_(todo, fuera(izq, -1), fuera(ar1, -1))]
    e = vacio("trozos")
    os = []
    for f in trozos:
        for c in contornos(f, (-W / 2 - 2, -2, W / 2 + 2, H + 2), .33, .03, 20):
            c = np.array(c)
            m = c.mean(0)
            q = Pieza().lamina([(c - m).tolist()], 0, 1.6, _negro(p["refleja"]), cristal_roto(), bisel=.14)
            o = obj("trozo", q.malla("trozo", .001), None, (m[0] / 1000, -.0001, m[1] / 1000))
            for h in o.data.polygons:
                h.use_smooth = False
            o["giro"] = [math.radians(r.choice((-1, 1)) * r.uniform(.8, 1.9) * fuerza) for _ in range(3)]
            os.append(o)
    pelos = []
    cx, cz = g[4]
    for i in range(16):  # astillas finas alrededor del golpe
        a, l = r.uniform(0, 2 * math.pi), r.uniform(4, 22)
        q = quebrada((cx, cz), (cx + l * math.cos(a), cz + l * math.sin(a)), 4, 1.2)
        k = D.curves.new("astilla", "CURVE")
        k.dimensions, k.bevel_depth = "3D", .00007
        s = k.splines.new("POLY")
        s.points.add(len(q) - 1)
        for j, (h, (x, z)) in enumerate(zip(s.points, q)):
            h.co, h.radius = (x / 1000, -.00016, z / 1000, 1), 1 - j / len(q) * .8
        pelos.append(obj("astilla", k, cristal_roto()))
    fondo = recorte("fondo", [redondo(W / 1000 - .0004, H / 1000 - .0004, .0095, 16)], .0062, liso("#030303", .5, nombre="fondo"), (0, .0048, H / 2000), (90, 0, 0), .001)
    cuelga(e, *os, *pelos, fondo)
    e.parent = p
    for o in os:
        gx, gy, gz = o["giro"]
        if t is None:
            o.rotation_euler = (gx, gy * .25, gz)
        else:
            clave(o, t, rotation_euler=(0, 0, 0))
            clave(o, t + .07, rotation_euler=(gx * 1.6, gy * .4, gz * 1.6))
            clave(o, t + .16, rotation_euler=(gx * .9, gy * .25, gz * .9))
            clave(o, t + .24, rotation_euler=(gx, gy * .25, gz))
    enteras = [losa_, *losa_.children]
    if t is None:
        for o in enteras:
            o.hide_render = True
    else:
        for o, a in [(o, False) for o in enteras] + [(o, True) for o in (*os, *pelos, fondo)]:
            for u, h in ((-1 / FPS, a), (t, not a)):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=1 + u * FPS)
            for q in curvas(o.animation_data.action):
                if q.data_path == "hide_render":
                    for h in q.keyframe_points:
                        h.interpolation = "CONSTANT"
        x, y, z = p.location
        for u, d in ((0, 0), (.04, .0011), (.09, -.0007), (.16, .0002), (.22, 0)):
            clave(p, t + u, location=(x + d, y + d * .6, z))
    return p


def cristal_roto():
    """El canto de una rotura: casi blanco, con brillo."""
    if "roto" not in _mat:
        _mat["roto"] = liso("#B9C6C9", .16, 0, .5, 1800, nombre="roto")
    return _mat["roto"]


def solo_reflejo(*os):
    """Hace que unos objetos solo existan en los espejos: ni la cámara los ve ni dan sombra."""
    for o in os:
        for q in [o, *o.children_recursive]:
            q.visible_camera = q.visible_shadow = q.visible_diffuse = False
    return os[0]


def gentio_reflejado(n=420, en=(0, 0, 0), ancho=.62, cerca=.05, lejos=.62, hueco=.03, ola=None, semilla=3, luz=1.0, **k):
    """La multitud que se ve en el espejo negro y no está en la mesa: gente mirando al espejo (a +y), desde `cerca` hasta `lejos` por delante de él, invisible para la cámara. `en`: el pie del espejo.

    Trae su propia luz, que sale de encima del espejo. `ola`: se levantan."""
    x, y, z = en
    m = multitud(n, (x - ancho / 2, y - lejos, x + ancho / 2, y - cerca), ola, (x, y), gira=180, hueco=[(x, y - .045, hueco)], semilla=semilla, **k)
    m.location.z = z
    solo_reflejo(m)
    l = foco((x - .1, y + .06, z + .34), (x, y - .22, z), 3.4 * luz, .16, 4300, nombre="luz-reflejo")
    return m


# ── una persona trabajando y otras cosas de la mesa ────────────────────
def _palo(nombre, a, b, r, mat, r2=None):
    """Un palito torneado de `a` a `b`."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    r2 = r if r2 is None else r2
    o = obj(nombre, _torno("palo%.5f%.5f%.5f%s" % (l, r, r2, mat.name), [(0, 0), (r * .8, 0), (r, r * .25), ((r + r2) / 2, l / 2), (r2, l - r2 * .25), (r2 * .8, l), (0, l)], mat, 16), None, a)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    return o


def silla(en=(0, 0, 0), gira=0, asiento=.0118):
    """Silla de madera diminuta para una persona de papel sentada (`persona("sentada", pie=None)` o "teclea" en el mismo sitio). De perfil: mira a la derecha, como ellas."""
    p, m, h = vacio("silla", en, gira), _veta("#A9764A", "z"), asiento
    a, f = .0072, .0068
    cx = -.0006
    q = [caja("asiento", (.0152, .0146, .0011), _veta("#A9764A"), (cx, 0, h - .0011), (0, 0, 0), .0004)]
    for y in (-f, f):
        q += [_palo("pata", (cx + a, y * 1.06, 0), (cx + a * .92, y * .92, h - .0008), .00055, m, .0008), _palo("pata", (cx - a * 1.16, y * 1.06, 0), (cx - a * .94, y * .92, h), .00055, m, .0008),
              _palo("respaldo", (cx - a * .94, y * .92, h - .0005), (cx - a * 1.32, y * .96, h + .0172), .0008, m, .0006), _palo("travesano", (cx - a * 1.08, y, h * .38), (cx + a, y, h * .38), .00042, m)]
    for z, g in ((h + .0148, .0032), (h + .0102, .0022), (h + .0062, .0022)):
        q.append(caja("tabla", (.0007, 2 * f * .94, g), _veta("#A9764A", "y"), (cx - a * (.94 + .38 * (z - h) / .0172), 0, z), (0, -9, 0), .00025))
    q.append(_palo("travesano", (cx, -f, h * .38), (cx, f, h * .38), .00042, m))
    return cuelga(p, *q)


def mesita(en=(0, 0, 0), gira=0, alto=.0182, largo=.021, fondo=.019):
    """Mesita de madera a la medida de "teclea": ponla en el mismo sitio que la silla y queda delante de las manos."""
    p, x = vacio("mesita", en, gira), .0088 + largo / 2
    q = [caja("tablero", (largo, fondo, .0012), _veta("#8A5B3A"), (x, 0, alto - .0012), r=.0004)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            q.append(_palo("pata", (x + sx * (largo / 2 - .0016), sy * (fondo / 2 - .0018), 0), (x + sx * (largo / 2 - .0024), sy * (fondo / 2 - .0026), alto - .001), .0005, _veta("#8A5B3A", "z"), .0009))
    return cuelga(p, *q)


def portatil(en=(0, 0, 0), gira=0, ancho=.0125, luz=.012, t=None, cara=(-.0125, -.004, .0135)):
    """Portátil diminuto abierto, con la pantalla hacia −x (hacia la persona que teclea). `luz`: vatios que echa a la cara, que está en `cara` respecto a él. `t`: segundo en que se enciende."""
    p, f = vacio("portatil", en, gira), ancho * .68
    al, te = metal("#8F9397", .38, .06), liso("#17181A", .6, nombre="teclas")
    pa = liso("#0B1116", .2, nombre="pantalla")
    N, L, b = pa.node_tree.nodes, pa.node_tree.links, pa.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (.55, .78, 1, 1)
    q = [caja("cuerpo", (f, ancho, .0006), al, (0, 0, 0), r=.00025), caja("teclas", (f * .5, ancho * .84, .00012), te, (f * .14, 0, .00054), r=.00004)]
    ta = vacio("tapa", (f / 2, 0, .0005))
    ta.rotation_euler.y = math.radians(17)
    cuelga(ta, caja("tapa", (.0005, ancho, f), al, r=.0002), caja("pantalla", (.0001, ancho * .93, f * .88), pa, (-.00028, 0, f * .06), r=.00003))
    gr = liso("#0B1116", .3, nombre="raya")
    gr.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.03, .1, .2, 1)
    for i in range(5):
        l = ancho * (.62, .4, .55, .3, .5)[i]
        cuelga(ta, caja("raya", (.00006, l, f * .06), gr, (-.00035, ancho * .4 - l / 2, f * (.8 - .14 * i)), r=.00001))
    lu = foco((-.0004, -.0032, f * .55), (0, 0, 0), luz, ancho * .8, 8200, f * .8, "luz-portatil")
    mira(lu, cara)
    cuelga(p, *q, ta, lu)
    lz = [(lu.data, "energy", luz), (b.inputs["Emission Strength"], "default_value", 3.2 * (luz / .012) ** .5), (gr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", 1.0)]
    for a, c, v in lz:
        setattr(a, c, v)
    _luces[p.name] = lz
    return enciende(p, t, .15) if t is not None else p


def etiqueta(en=(0, 0, 0), gira=0, alto=.042, texto=None, color=CREMA, cordel="#C8AE82", hebra=None, tinta=TINTA):
    """Etiqueta de precio con ojal y cordel. Su origen es el ojal, y cuelga hacia abajo en vertical, mirando a −y. `texto`: lo que se dice («19 €»), impreso; si no, tres rayitas. `hebra`: puntos por los que pasa el cordel (por defecto, un lazo hacia arriba)."""
    p, k = vacio("etiqueta", en, gira), alto / 42000
    def hace():
        q = Pieza()
        f = quita(mancha((-11, -36, 1), (11, -36, 1), (11.6, -1), (6, 6.4, 1), (-6, 6.4, 1), (-11.6, -1)), ovalo(0, 0, 1.9))
        q.lamina([c.tolist() for c in contornos(f, (-16, -40, 16, 10), .25, .04)], -.4, .4, cartulina(color), _canto(color), bisel=.14, fino=4)
        o = quita(ovalo(0, 0, 3.8), ovalo(0, 0, 1.95))
        q.lamina([c.tolist() for c in contornos(o, (-6, -6, 6, 6), .15, .02)], -.75, -.4, cartulina(KRAFT), _canto(KRAFT), bisel=.1)
        if not texto:
            q.tinta([c.tolist() for g in (tubo((-7, -13, 1.3), (6, -13, 1.3)), tubo((-7, -19, .8), (7, -19, .8)), tubo((-7, -24, .8), (2, -24, .8))) for c in contornos(g, (-12, -40, 12, 0), .2, .02, 1)], -.4, cartulina(TINTA, .02, .4))
        return q.malla("etiqueta", .001, lambda v: _abarquilla(v, .0026))
    o = obj("figura", _hecha(("etiqueta", color, bool(texto)), hace))
    o.scale = (alto / .042,) * 3
    cuelga(p, o)
    if texto:
        l = letras(texto, "/System/Library/Fonts/Supplemental/Georgia.ttf", min(.0105, .031 / max(2, len(texto))) * alto / .042, liso(tinta, .85, nombre="tinta"), (0, -.00047 * alto / .042, -.0195 * alto / .042), (90, 0, 0), .00005)
        cuelga(p, l)
    z = alto / .042
    lazo = hebra or [(.0002 * z, .0011 * z, -.0006 * z), (.0012 * z, .0004 * z, .005 * z), (.0034 * z, .0003 * z, .012 * z), (.0026 * z, 0, .021 * z), (-.0004 * z, 0, .0255 * z), (-.0032 * z, 0, .021 * z), (-.0034 * z, -.0003 * z, .012 * z), (-.001 * z, -.0008 * z, .005 * z), (0, -.0012 * z, -.0006 * z)]
    s = [Vector(v) for v in lazo]
    fino = []
    for i in range(len(s) - 1):
        a, b, c, d = s[max(0, i - 1)], s[i], s[i + 1], s[min(len(s) - 1, i + 2)]
        fino += [.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in [j / 6 for j in range(6)]]
    cuelga(p, hilo(fino + [s[-1]], .00034 * z, cordel, 0, nombre="cordel"))
    return p


def balancea(p, t, grados=16, dura=2.4, ciclo=.7):
    """Algo que cuelga (una etiqueta) se balancea desde el segundo `t` y se va parando."""
    x, _, z = p.rotation_euler
    n = int(dura / (ciclo / 2))
    for i in range(n + 1):
        clave(p, t + i * ciclo / 2, rotation_euler=(x, math.radians(grados * (1 - i / n) ** 1.6 * (-1) ** i), z))
    ritmo(p, "SINE", "EASE_IN_OUT")
    return p


def microfono(en=(0, 0, 0), gira=0, alto=.034, cubo=ROJO, inclina=38, tam=1.0):
    """Micrófono de entrevista en su pie de mesa: la cabeza queda a `alto`, inclinada hacia −x (hacia quien habla a su izquierda). `cubo`: el color del dado del mango, o None."""
    p = vacio("microfono", en, gira)
    ne = liso("#1A1B1D", .42, 0, .15, 900, nombre="negro-mate")

    def rejilla():
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=46, v_segments=27, radius=.0036 * tam)
        me = D.meshes.new("rejilla")
        b.to_mesh(me)
        me.materials.append(metal("#A7ABAE", .3, .06))
        return suaviza(D.objects.new("x", me), 180).data
    m = vacio("cabeza", (0, 0, alto))
    m.rotation_euler.y = math.radians(-inclina)
    R = .0036 * tam
    re = obj("rejilla", _hecha(("rejilla", tam), rejilla))
    w = re.modifiers.new("alambre", "WIREFRAME")
    w.thickness, w.use_even_offset = .00017 * tam, False
    cuelga(m, re, obj("espuma", _torno("espuma%.3f" % tam, [(R * .95 * math.sin(a), -R * .95 * math.cos(a)) for a in [math.pi * i / 24 for i in range(25)]], liso("#0D0D0E", .95, nombre="espuma"), 40)),
           obj("aro", _torno("aro%.3f" % tam, [(R * .99, -.0005 * tam), (R * 1.07, -.0004 * tam), (R * 1.07, .0004 * tam), (R * .99, .0005 * tam)], metal("#B7BABD", .25, .08), 48)),
           obj("mango", _torno("mango%.3f" % tam, [(0, -.0185 * tam), (.0011 * tam, -.0185 * tam), (.0013 * tam, -.018 * tam), (.0017 * tam, -.0075 * tam), (.0027 * tam, -.0036 * tam), (.0028 * tam, -.0026 * tam), (.0015 * tam, -.002 * tam)], ne, 40)))
    if cubo:
        g = .0056 * tam
        cuelga(m, caja("dado", (g, g, g), cartulina(cubo, .02), (0, 0, -.0118 * tam), (0, 0, 12), .00045 * tam))
    a = math.radians(inclina)
    c = Vector((math.sin(a) * .0125 * tam, 0, alto - math.cos(a) * .0125 * tam))
    cuelga(p, m, _palo("pie", (c.x + .0016 * tam, 0, .0016 * tam), (c.x + .0016 * tam, 0, c.z - .0008 * tam), .00062 * tam, metal("#3A3C3F", .34, .08)), _palo("pinza", (c.x + .0018 * tam, 0, c.z - .0016 * tam), c, .0011 * tam, ne),
           obj("base", _torno("base-micro%.3f" % tam, [(0, 0), (.0072 * tam, 0), (.0076 * tam, .0003 * tam), (.0075 * tam, .0011 * tam), (.006 * tam, .0017 * tam), (.0012 * tam, .0021 * tam), (.0009 * tam, .003 * tam), (0, .003 * tam)], ne, 56), None, (c.x + .0016 * tam, 0, 0)))
    return p


def plato_papel(hacia=(0, 0, .03), luz=1.0, lado=-1):
    """El plató "cemento" con una luz más, de ventana, por delante y a un lado: los recortes están de cara a la cámara y con la luz rasante de `plato()` se quedan a oscuras."""
    m = plato("cemento", luz, hacia, lado)
    x, y, z = hacia
    foco((x + lado * .42, y - .27, z + .17), (x, y + .02, z), 4.2 * luz, .1, 6000, nombre="ventana")
    return m


# ── pruebas ────────────────────────────────────────────────────────────
def prueba_varias(c):
    """Varias pruebas en una sola pasada: VARIAS="personas:0,multitud:30" (nombre y fotograma, todos distintos). Pide esos fotogramas: u = fotograma / (n − 1)."""
    import os
    import time
    import traceback
    s, casa, hechas = bpy.context.scene, {}, {}
    parte = open(DATOS.parent / "_pruebas" / "gente-parte.txt", "w")
    for q in os.environ["VARIAS"].split(","):
        n, f = q.split(":")
        if n not in hechas:
            antes, t = set(D.objects), time.time()
            try:
                globals()["prueba_" + n](c)
            except Exception:
                print(n, traceback.format_exc(), file=parte, flush=True)
            print(n, round(time.time() - t, 1), "s", file=parte, flush=True)
            col = D.collections.new(n)
            s.collection.children.link(col)
            for o in set(D.objects) - antes:
                if o.name in s.collection.objects:
                    col.objects.link(o)
                    s.collection.objects.unlink(o)
            hechas[n] = col, s.camera
        casa[int(f) + 1] = n

    import taller
    saca_una = taller.suelta

    def suelta_(sal, f=1):  # antes de cada foto, solo queda a la vista su montaje
        for n, (col, cam) in hechas.items():
            col.hide_render = n != casa[f]
            if n == casa[f]:
                s.camera = cam
        saca_una(sal, f)
    s.render.use_persistent_data = False
    taller.suelta = suelta_


def prueba_personas(c):
    plato_papel()
    for j in range(18):
        persona(j, (-.075 + .03 * (j % 6), .05 * (j // 6) - .02, 0), color=ROJO if j == 7 else None)
    camara((0, -.62, .13), (0, .02, .028), 60, 8, (0, .0, .03))


def prueba_persona(c):
    plato_papel()
    persona("bolso", (-.0165, 0, 0), -14)
    persona("embarazada", (.0165, .006, 0), -10, pie="peana")
    persona("nina", (.001, -.012, 0), -12, pie="delante")
    camara((.01, -.3, .05), (0, 0, .024), 85, 5.6, (0, -.004, .03))


def prueba_multitud(c):
    plato_papel()
    multitud(1500, (-.5, .03, .5, 1.3), ola=(.1, 1.5), hueco=[(0, .06, .035)])
    persona(8, (0, .06, 0), color=ROJO)
    camara((0, -.42, .2), (0, .12, .02), 70, 4, (0, .06, .03))


def prueba_cerca(c):
    """Para juzgar la cartulina: dos bustos muy de cerca."""
    plato_papel(hacia=(0, 0, .035))
    persona("sombrero", (-.009, 0, 0), -12)
    persona("mono", (.013, .006, 0), -16)
    camara((.01, -.17, .046), (0, 0, .036), 90, 8, (0, 0, .038))


def prueba_red(c):
    plato_papel()
    q = [(0, 0), (-.05, .02), (.045, .03), (-.03, .075), (.02, .085), (.07, .08), (-.075, .09), (-.045, -.035), (.04, -.04)]
    for i, (x, y) in enumerate(q):
        persona((i * 5 + 2) % 18, (x, y, 0), color=ROJO if i == 0 else None)
    red([(x + .004, y - .006) for x, y in q], t=0, cada=.08)
    camara((.03, -.5, .22), (0, .02, .015), 75, 5, (0, 0, .03))


def prueba_globos(c):
    plato_papel()
    for j, (i, x, y, d, f) in enumerate(((2, -.03, 0, "corazon", "redondo"), (6, .004, -.012, "hueso", "nube"), (7, .034, .006, "moneda", "ovalo"), (12, -.012, .04, "pregunta", "cuadro"), (3, .03, .05, "texto", "redondo"))):
        a = persona(i, (x, y, 0))
        salta(globo((x, y + .006, 0), d, f, a["alto"] + .004, .024), .1 + .22 * j)
    camara((0, -.5, .07), (0, .01, .036), 70, 4.5, (0, 0, .04))


def prueba_perros(c):
    plato_papel()
    perro("salchicha", "dinosaurio", (-.018, 0, 0), 6)
    perro("bulldog", "capa", (.02, .035, 0), -8)
    perro("caniche", "abeja", (-.03, .06, 0), 4)
    camara((.01, -.5, .09), (0, .015, .026), 75, 5.6, (0, .005, .02))


def prueba_perros2(c):
    plato_papel()
    perro("bulldog", "payaso", (-.02, 0, 0), 4)
    perro("caniche", "dinosaurio", (.034, .03, 0), -4, izquierda=True)
    perro("salchicha", "collar", (-.01, .07, 0), 4)
    camara((.01, -.42, .07), (0, .015, .026), 75, 5, (0, .005, .02))


def prueba_tienda(c):
    plato_papel(hacia=(0, 0, .06))
    enciende(tienda(gira=0, encendida=False), .4)
    persona("nina", (-.02, -.055, 0), 180)
    camara((-.09, -.78, .1), (0, 0, .062), 78, 5, (-.01, -.004, .06))


def prueba_tienda_cerca(c):
    plato_papel(hacia=(0, 0, .06))
    tienda()
    camara((-.06, -.42, .07), (-.022, 0, .06), 80, 5, (-.02, .01, .06))


def prueba_fichas(c):
    plato_papel()
    fichas(6, 3, t=.05, cada=.075)
    camara((0, -.2, .5), (0, -.005, 0), 70, 5.6)


def prueba_ficha(c):
    plato_papel()
    ficha(2, (0, .006, 0), 4)
    ficha(12, (-.02, -.022, 0), -7)
    camara((0, -.17, .19), (0, -.006, 0), 85, 5)


def prueba_espejo(c):
    plato_papel(hacia=(0, -.03, .05))
    espejo()
    persona("mochila", (-.012, -.045, 0), 24)
    gentio_reflejado()
    camara((.05, -.62, .19), (0, 0, .068), 70, 8, (0, .02, .05))


def prueba_grieta(c):
    plato_papel(hacia=(0, -.03, .05))
    rompe(espejo(), .3)
    persona("mochila", (-.012, -.045, 0), 24)
    gentio_reflejado()
    camara((.05, -.62, .19), (0, 0, .068), 70, 8, (0, .02, .05))


def prueba_avalancha(c):
    plato_papel()
    persona("bolso")
    avalancha(ritmo=c.dura and 210 / 30 / c.dura)
    camara((0, -.5, .16), (0, 0, .028), 70, 4.5, (0, -.01, .03))


def prueba_estrellas(c):
    plato_papel()
    estrellas(ritmo=160 / 30 / c.dura)
    camara((0, -.36, .15), (0, 0, .012), 75, 5, (0, -.015, .01))


def prueba_etiqueta(c):
    plato_papel(hacia=(0, 0, .03))
    balancea(etiqueta((-.013, 0, .046), 7, texto="19 €"), 0, 8)
    etiqueta((.022, .012, .05), -10)
    camara((0, -.34, .05), (0, 0, .036), 85, 5, (-.01, 0, .035))


def prueba_entrevista(c):
    plato_papel()
    silla((-.012, 0, 0))
    persona("sentada", (-.012, 0, 0), pie=None)
    microfono((.007, -.004, 0), alto=.027)
    camara((.03, -.3, .05), (0, 0, .02), 90, 4.5, (0, -.002, .025))


def prueba_portatil(c):
    plato_papel(luz=.1)
    silla((-.012, 0, 0))
    persona("teclea", (-.012, 0, 0), pie=None)
    mesita((-.012, 0, 0))
    portatil((.0063, 0, .0182), luz=.03)
    camara((-.02, -.27, .045), (0, 0, .02), 90, 4.5, (0, -.002, .028))
