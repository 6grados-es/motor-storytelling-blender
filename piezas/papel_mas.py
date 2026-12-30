"""Más papel: la guirnalda de muñecos cogidos de la mano, el confeti, los bocadillos malos, el disco de GitHub, los libros y las fichas que lo tapan todo."""
from taller import *
from piezas import gente_papel as G
from piezas.gente_papel import CREMA, HUESO, KRAFT, ROJO, TINTA, TOSTADO, Pieza, _canto, _hecha, aro, cartulina, contornos, cuelga, junta, mancha, ovalo, pon, quita, tubo, vacio
import numpy as np

# ── bocadillos que no gustan (se añaden a los de siempre) ──────────────
G.DIBUJOS.update(
    aspa=lambda: (ROJO, [tubo((-6.4, -6.4, 2.3), (6.4, 6.4, 2.3)), tubo((-6.4, 6.4, 2.3), (6.4, -6.4, 2.3))]),
    abajo=lambda: (TINTA, [mancha((-3.4, 7.6, 1), (5.6, 8), (8.6, 6.4), (9.4, 2.2), (8.8, -1.6), (6, -3), (1.8, -2.6), (2.6, -6.4), (1.8, -10), (-1, -9.6), (-1.6, -6), (-4.2, -1.2, 1)), mancha((-9.6, 7.8, 1), (-5.4, 7.8, 1), (-5.4, -2.2, 1), (-9.6, -2.2, 1))]),
    rayo=lambda: (ROJO, [mancha((1.6, 9.6, 1), (-6.4, -1.4, 1), (-.8, -1.2, 1), (-2.6, -9.8, 1), (6.4, 1.6, 1), (.9, 1.6, 1), (4.6, 9.6, 1))]))
MALOS = [("redondo", "aspa"), ("cuadro", "abajo"), ("nube", "rayo"), ("ovalo", "aspa"), ("redondo", "abajo"), ("ovalo", "rayo"), ("cuadro", "aspa"), ("nube", "abajo"), ("redondo", None), ("ovalo", "abajo"), ("cuadro", "rayo"), ("redondo", "rayo")]


def lluvia_mala(en=(0, 0, 0), t=0.0, ritmo=1.0, n=None, gira=0):
    """La avalancha, solo con aspas, rayos y pulgares hacia abajo."""
    m = [G._bocadillo(f, d, {5: ROJO, 8: ROJO, 10: "#E0CDA6"}.get(i)) for i, (f, d) in enumerate(MALOS)]
    return G._reproduce("avalancha", m, en, gira, t, ritmo, n)


# ── la guirnalda ───────────────────────────────────────────────────────
def _muneco(falda):
    """Medio dibujo y su reflejo: un muñeco de guirnalda de 66 x 100, con las manos cortadas en el doblez."""
    a = [ovalo(0, 88, 9.6, 10.6), tubo((0, 80, 3.4), (0, 72, 5))]
    for s in (-1, 1):
        a.append(tubo((s * 6, 70, 5), (s * 20, 62, 3.9), (s * 35, 66, 3.9)))
        a += [tubo((s * 5.6, 40, 5.6), (s * 8.4, 20, 4.8), (s * 9.4, 4, 4)), tubo((s * 9, 3, 3), (s * 13.4, 2.4, 2.4))]
    a.append(mancha((-9, 74), (9, 74), (8, 56), (21, 24, 1), (0, 21), (-21, 24, 1), (-8, 56)) if falda else mancha((-9.6, 74), (9.6, 74), (9, 54), (11, 36, 1), (0, 35), (-11, 36, 1), (-9, 54)))
    f = junta(a, 3)
    return lambda X, Y: np.maximum(f(X, Y), np.abs(X) - 33)


def guirnalda(n=9, en=(0, 0, 0), gira=0, ancho=.030, t0=0.0, t1=1.0, cerrada=84, abierta=16, roja=None):
    """`n` muñecos de papel unidos por las manos, doblados como un acordeón, que se abren de `t0` a `t1`. `roja`: cuál va en rojo."""
    p, k = vacio("guirnalda", en, gira), ancho / 66
    os = []
    for i in range(n):
        def hace(i=i):
            q, c = Pieza(), ROJO if i == roja else CREMA
            q.lamina([z.tolist() for z in contornos(_muneco(i % 2 == 0), (-36, -2, 36, 102), .4, .05)], -.5, .5, cartulina(c, .03), _canto(c), bisel=.16, fino=7)
            return q.malla("muneco", .001)
        o = obj("muneco", _hecha(("guirnalda", i % 2 == 0, i == roja), hace))
        o.scale = (k * 1000,) * 3
        cuelga(p, o)
        os.append(o)
    a, b = round(1 + t0 * FPS), round(1 + t1 * FPS)
    for f in range(0, b + 40):
        u = min(1, max(0, (f - a) / max(1, b - a)))
        u = 1 - (1 - u) ** 2.6
        th = math.radians(cerrada + (abierta - cerrada) * u + .35 * math.sin(f * .37))
        w = ancho
        x0 = -n * w * math.cos(th) / 2
        for i, o in enumerate(os):
            s = 1 if i % 2 == 0 else -1
            o.location = (x0 + (i + .5) * w * math.cos(th), w * math.sin(th) * (.5 - .5), 0)
            o.rotation_euler = (0, 0, s * th)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    for o in os:
        ritmo(o, "LINEAR")
    return p


# ── confeti ────────────────────────────────────────────────────────────
def confeti(c, n=150, zona=(-.05, -.06, .05, .08), alto=.13, t=0.0, colores=(ROJO, "#C9973A", HUESO, "#6F8A72", "#33504C"), semilla=5):
    """Papelitos que caen girando despacio desde el segundo `t`."""
    r = random.Random(semilla)
    for i in range(n):
        me = _hecha(("papelito", i % len(colores), i % 3), lambda: caja("x", ((.0021, .0021, .0001), (.0034, .0014, .0001), (.0016, .0026, .0001))[i % 3], cartulina(colores[i % len(colores)], .04), r=.00002).data)
        o = obj("papelito", me)
        x, y, v, f0 = r.uniform(zona[0], zona[2]), r.uniform(zona[1], zona[3]), r.uniform(.055, .095), r.uniform(0, 6.3)
        z0, a, g = alto * r.uniform(.35, 1.35), r.uniform(.002, .006), [r.uniform(-9, 9) for _ in range(3)]
        for k in range(0, round(c.dura * FPS) + 3):
            s = max(0, k / FPS - t)
            z = max(.0003 + i * 2e-6, z0 - v * s)
            suelo = z < .0006
            if suelo:
                s = (z0 - .0003) / v
            o.location = (x + a * math.sin(f0 + 5 * s), y + a * math.cos(f0 * 2 + 4 * s), z)
            o.rotation_euler = (0, 0, f0) if suelo else tuple(f0 + q * s for q in g)
            o.keyframe_insert("location", frame=1 + k)
            o.keyframe_insert("rotation_euler", frame=1 + k)
        ritmo(o, "LINEAR")


# ── GitHub, que él lo nombra ───────────────────────────────────────────
OCTOCAT = "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"


def trazo(d, k=1.0, cx=12, cy=12.3, pasos=9):
    """Un trazado de SVG (M, c, C, s, S, l, h, v, z) en polígonos centrados, con la y hacia arriba."""
    import re
    x, y, sale, p, ult = 0.0, 0.0, [], [], None
    for o, a in re.findall(r"([MmCcSsLlHhVvZz])([^MmCcSsLlHhVvZz]*)", d):
        q = [float(v) for v in re.findall(r"-?(?:\d+\.\d+|\.\d+|\d+)", a)]
        r, O = o.islower(), o.upper()
        if O == "Z":
            continue
        if O == "M":
            if p:
                sale.append(p)
            x, y = (x + q[0], y + q[1]) if r else (q[0], q[1])
            p, ult = [(x, y)], None
        elif O in "CS":
            m = 6 if O == "C" else 4
            for i in range(0, len(q), m):
                g = [(q[j] + (x if r else 0), q[j + 1] + (y if r else 0)) for j in range(i, i + m, 2)]
                a1 = g[0] if O == "C" else ((2 * x - ult[0], 2 * y - ult[1]) if ult else (x, y))
                a2, e = g[-2], g[-1]
                for s in range(1, pasos + 1):
                    u = s / pasos
                    p.append(tuple((1 - u) ** 3 * w0 + 3 * (1 - u) ** 2 * u * w1 + 3 * (1 - u) * u * u * w2 + u ** 3 * w3 for w0, w1, w2, w3 in zip((x, y), a1, a2, e)))
                (x, y), ult = e, a2
        else:
            for i in range(0, len(q), 2 if O == "L" else 1):
                x, y = (q[i] + (x if r else 0), q[i + 1] + (y if r else 0)) if O == "L" else (q[i] + (x if r else 0), y) if O == "H" else (x, q[i] + (y if r else 0))
                p.append((x, y))
            ult = None
    sale.append(p)
    fin = []
    for p in sale:
        z = [p[0]]
        for v in p[1:]:
            if math.dist(v, z[-1]) > .02:
                z.append(v)
        if math.dist(z[0], z[-1]) < .02:
            z.pop()
        fin.append([((u - cx) * k, (cy - v) * k) for u, v in z])
    return fin


def _derecho(p):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))
    return p if a > 0 else p[::-1]


def disco_github(en=(0, 0, 0), gira=0, radio=.022, tumba=58):
    """La marca de GitHub en papel: un disco casi negro y encima, recortado en crema, el resto. `tumba`: 0 de pie, 90 tumbado en la mesa."""
    p = vacio("github", en, gira)

    def hace():
        q, R = Pieza(), 13.6
        c = [(R * math.cos(i * math.pi / 60), R * math.sin(i * math.pi / 60)) for i in range(120)]
        q.lamina([[(x * 1.09, y * 1.09) for x, y in c]], .1, 1.3, cartulina(HUESO, .02), _canto(HUESO), bisel=.12)
        q.lamina([_derecho(z) for z in trazo(OCTOCAT, 1.16)], -.75, .1, cartulina("#15181C", .02), _canto("#2A2F36"), bisel=.05)
        return q.malla("github", .001)
    o = obj("figura", _hecha("github", hace), None, (0, 0, 0), (-tumba, 0, 0))
    o.scale = (radio / 14.8 * 1000,) * 3
    return cuelga(p, o)


def libros(en=(0, 0, 0), gira=0, n=4, semilla=2):
    """Una pila de libros a la medida de una persona de papel."""
    p, r, z = vacio("libros", en, gira), random.Random(semilla), 0
    for i in range(n):
        a, f, h = r.uniform(.0115, .0135), r.uniform(.0085, .0095), r.uniform(.0017, .0028)
        c = ("#33504C", ROJO, "#C9973A", "#6E4A30", "#4C5F78")[i % 5]
        g = r.uniform(-14, 14)
        q = vacio("libro", (r.uniform(-.0008, .0008), r.uniform(-.0006, .0006), z), g)
        cuelga(q, caja("hojas", (a - .0005, f - .0004, h - .0006), cartulina(HUESO), (.0002, 0, .0003), r=.0001),
               *[caja("tapa", (a, f, .0003), cartulina(c, .02), (0, 0, k), r=.0001) for k in (0, h - .0003)], caja("lomo", (.0003, f, h), cartulina(c, .02), (-a / 2, 0, 0), r=.0001))
        cuelga(p, q)
        z += h
    return p


def tapete(c, filas=16, columnas=7, paso=(.0405, .0268), antes=10, hasta=None, gira=0, semilla=3):
    """Fichas de cliente que van tapando la mesa desde el centro: `antes` ya están puestas al empezar y la última cae en el segundo `hasta`."""
    p, r = vacio("tapete", (0, 0, 0), gira), random.Random(semilla)
    q = sorted(((f, k) for f in range(filas) for k in range(columnas)), key=lambda z: math.hypot((z[1] - (columnas - 1) / 2) * paso[0] * 1.5, (z[0] - (filas - 1) / 2) * paso[1]) + r.uniform(0, .035))
    hasta = hasta or c.dura - .4
    ya = {}
    for k, (f, col) in enumerate(q):
        x, y = (col - (columnas - 1) / 2) * paso[0] + r.uniform(-.0011, .0011), ((filas - 1) / 2 - f) * paso[1] + r.uniform(-.0009, .0009)
        cerca = {ya.get((f + a, col + b)) for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1)}
        i = r.choice([j for j in range(17) if j not in cerca] or range(17))
        ya[f, col] = i
        o, g = G.ficha(i, (x, y, 0)), math.radians(r.uniform(-3, 3))
        o.rotation_euler.z, o.parent = g, p
        u = (k - antes) / (len(q) - antes)
        t = hasta * u ** .62 if u > 0 else -1
        if t < 0:
            continue
        a, b, z = r.uniform(-.4, .4), r.uniform(-.45, .45), r.uniform(-.35, .35)
        dx, dy = r.uniform(-.012, .012), r.uniform(-.012, .012)
        t -= .24
        clave(o, t, location=(x + dx, y + dy, .20), rotation_euler=(a, b, g + z))
        clave(o, t + .24, location=(x + dx * .05, y + dy * .05, .0020), rotation_euler=(a * .25, b * .25, g + z * .06))
        clave(o, t + .32, location=(x, y, 0), rotation_euler=(0, 0, g))
        for w in curvas(o.animation_data.action):
            for h, m in zip(w.keyframe_points, (("QUAD", "EASE_IN"), ("SINE", "EASE_OUT"), ("LINEAR", "EASE_IN"))):
                h.interpolation, h.easing = m
        if t > 0:
            clave(o, 0, hide_render=True)
            clave(o, t, hide_render=False)
            next(w for w in curvas(o.animation_data.action) if w.data_path == "hide_render").keyframe_points[0].interpolation = "CONSTANT"
    return p
