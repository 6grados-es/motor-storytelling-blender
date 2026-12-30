"""El bot de papel: un muñeco articulado de cartón al que se le ponen, en azul, las seis piezas (boca, cerebro, ojos, mano, piernas y campana), y las cosas de su tienda de ropa.

Se dibuja en unidades de medio milímetro. Con escala 1, el busto mide lo que una persona de papel (4,6 cm). Mira a −y.
"""
from types import SimpleNamespace

from taller import *
from piezas import gente_papel as G
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, Pieza, _canto, _hecha, _mezcla, arco, aro, cartulina, contornos, cuelga, junta, losa, mancha, ovalo, pon, quita, rizo, tubo, vacio
import numpy as np

VIVO, HONDO, CARTON = "#1F5FD6", "#123C8E", "#8C6A45"
K, H = .0005, 1.5  # metros por unidad de dibujo, y lo que sube cada piso de cartulina
corte = lambda f, desde=None, hasta=None: lambda X, Y: np.maximum(f(X, Y), np.maximum(-9e9 if desde is None else desde - Y, -9e9 if hasta is None else Y - hasta))


def malla(nombre, capas, caja=(-36, -36, 36, 50), paso=.4, k=K, plano="frente", fino=0, comba=None):
    """Láminas pegadas unas sobre otras: capas = [(color, piso, forma[, "tinta"])…]. Se hace una vez y se comparte."""
    def hace():
        q = Pieza(plano)
        for color, piso, f, *t in capas:
            ps = [c.tolist() for c in contornos(f, caja, paso, .05, .8)]
            if t:
                q.tinta(ps, -piso * H, cartulina(color, .02, .5))
            else:
                q.lamina(ps, -(piso + 1) * H, -piso * H, cartulina(color, .04), _canto(color), bisel=.16, fino=fino)
        return q.malla(nombre, k, comba)
    return _hecha(("botp", nombre, k), hace)


def lam(nombre, capas, en=(0, 0, 0), gira=(0, 0, 0), **k):
    return obj(nombre, malla(nombre, capas, **k), None, en, gira)


def tachuela(en, r=1.7):
    """El encuadernador de latón que une dos piezas de un muñeco articulado."""
    return obj("tachuela", G._torno("tachuela%.2f" % r, [(0, 0), (r * K, 0), (r * K * 1.02, .3 * K), (r * K * .8, .8 * K), (r * K * .4, 1.1 * K), (0, 1.2 * K)], G.metal("#D0A558", .3, .1), 28), None, en, (90, 0, 0))


# ── el bot ─────────────────────────────────────────────────────────────
OJO, BOCA, HOMBRO, CADERA = (11.5, 18.6), (0, 7), (25.5, 34), (10.5, 3)


def bot(en=(0, 0, 0), gira=0, escala=1.0, boca=False, cerebro=False, ojos=False, mano=False, piernas=False, campana=False):
    """El muñeco. Lo que no se le pide, le falta: los ojos y la boca son agujeros. Devuelve sus partes, que se mueven sueltas: raiz, cabeza, tapa, seso, boca, ojo (2), pupila (2), brazo (2: izquierda y derecha de la imagen), codo (2), pierna (2), campana."""
    u = lambda x, z, piso=0.0: (x * K, -piso * H * K, z * K)
    b = SimpleNamespace(p=vacio("bot", en, gira))
    b.p.scale = (escala,) * 3
    b.raiz = vacio("raiz", (0, 0, (30 if piernas else 0) * K))
    pecho = quita(losa(0, 21, 31, 25, 3), *[losa(0, y, 17, 1.9, .9) for y in (27, 22.6, 18.2)])
    cuelga(b.raiz, lam("torso", [(KRAFT, 0, losa(0, 20.5, 45, 41, 6)), (HUESO, 1, pecho), (CARTON, 1, junta([ovalo(-19, 5, 1.2), ovalo(19, 5, 1.2), ovalo(-19, 36.6, 1.2), ovalo(19, 36.6, 1.2)])), (TOSTADO, 0, losa(0, 5.4, 26, 2.4, 1), "tinta")]),
           lam("cuello", [(CARTON, -1.2, losa(0, 43, 13, 10, 1.5))]))
    c = b.cabeza = vacio("cabeza", u(0, 44))
    todo = losa(0, 19, 56, 38, 8)
    hueco = [ovalo(s * OJO[0], OJO[1], 5) for s in (-1, 1)] + [losa(*BOCA, 23, 3, 1.4)]
    cuelga(c, lam("cara", [("#17130F", -1.4, corte(losa(0, 13.5, 47, 26, 5), hasta=26)), (KRAFT, 0, quita(corte(todo, hasta=27.4), *hueco)), (HUESO, 1, quita(losa(0, 13.6, 47, 24.4, 4.5), *hueco)),
                           (CARTON, 0, junta([losa(30.4, 14, 4.4, 13, 2)])), (CARTON, 0, junta([losa(-30.4, 14, 4.4, 13, 2)]))]))
    b.tapa = vacio("tapa", u(27, 28))
    cuelga(b.tapa, lam("tapa", [(KRAFT, 0, pon(corte(todo, 28.1), -27, -28)), (CARTON, -1, junta([tubo((-27, 7, 1.1), (-27, 18, 1)), losa(-27, 10.4, 9, 2.6, 1)])), (TOSTADO, 0, ovalo(-27, 20, 3.3))], caja=(-62, -6, 8, 30)))
    cuelga(c, b.tapa)
    if cerebro:
        b.seso = vacio("seso", u(0, 28, -2.2))
        surcos = [arco(-9, 9, 4.6, 200, 20, .55), arco(-3.6, 3.4, 4, 100, -40, .55), arco(8.6, 9.6, 4.4, 170, -20, .55), arco(12.4, 2.4, 3.4, 150, 10, .55), arco(-14, 1.4, 3.4, 160, 10, .55), tubo((.4, 15.6, .6), (-.8, 11, .6), (.8, 6.6, .6), (0, -2, .6))]
        cuelga(b.seso, lam("seso", [(VIVO, 0, junta([rizo(-9, 4.6, 12.6, 11.4, 9, .34), rizo(9, 4.6, 12.6, 11.4, 9, .34), losa(0, 0, 30, 12, 3)], 2)), (HONDO, 1, junta(surcos, .2), "tinta")]))
        cuelga(c, b.seso)
        b.tapa.location.z += 13.6 * K
    if boca:
        b.boca = vacio("boca", u(*BOCA, 2.1))
        d = lambda g: pon(mancha((-12.4 + g, 3.4 - g * .8, 1), (12.4 - g, 3.4 - g * .8, 1), (10.4 - g, -2.4), (5.4 - g * .4, -5.8 + g * .8), (0, -6.8 + g), (-5.4 + g * .4, -5.8 + g * .8), (-10.4 + g, -2.4)), 0, 0, .9)
        cuelga(b.boca, lam("boca", [(VIVO, 0, d(0)), ("#17130F", 1, d(1.9), "tinta"), (HUESO, 1, corte(d(2.3), .1)), ("#6F9BEA", 1, lambda X, Y: np.maximum(d(2.2)(X, Y), ovalo(0, -6.4, 6, 3.2)(X, Y)), "tinta")], paso=.25))
        cuelga(c, b.boca)
    if ojos:
        b.ojo, b.pupila = [], []
        for s in (-1, 1):
            o, pu = vacio("ojo", u(s * OJO[0], OJO[1], 2.1)), vacio("pupila", (0, -2 * H * K, 0))
            cuelga(pu, lam("pupila", [("#17130F", 0, ovalo(0, 0, 2.5)), (HUESO, 1, ovalo(.9, .9, .75), "tinta")], paso=.2))
            cuelga(o, lam("ojo", [(VIVO, 0, ovalo(0, 0, 6.5)), (HUESO, 1, ovalo(0, 0, 5))], paso=.25), pu)
            b.ojo.append(o), b.pupila.append(pu)
            cuelga(c, o)
    b.brazo, b.codo, b.campana = [], [], None
    for s in (-1, 1):
        a, co = vacio("brazo", u(s * HOMBRO[0], HOMBRO[1], 1.4)), vacio("codo", u(0, -16, 1))
        azul = mano and s > 0 or campana and s < 0
        cuelga(a, lam("alto", [(CARTON, 0, tubo((0, 0, 4.4), (0, -16, 3.7)))]), tachuela(u(0, 0, 1)), co)
        garra = quita(ovalo(0, -17.6, 6), tubo((0, -19.6, 2.1), (0, -28, 3)))
        cuelga(co, lam("bajo", [(KRAFT, 0, tubo((0, 0, 3.7), (0, -13, 3)))]), lam("garra-azul" if azul else "garra", [(VIVO if azul else TOSTADO, 1, garra)]), tachuela(u(0, 0, 1)))
        a.rotation_euler.y, co.rotation_euler.y = math.radians(-s * 9), math.radians(-s * 4)
        if campana and s < 0:
            b.campana = vacio("campana", u(0, -21, 2.4))
            cuelga(b.campana, lam("campana", [(CARTON, 0, tubo((0, 5, 1.7), (0, -6, 1.7))), (VIVO, 1, mancha((-3, -5), (3, -5), (6.6, -10), (7.6, -18), (11.6, -22.4, 1), (-11.6, -22.4, 1), (-7.6, -18), (-6.6, -10))), (HONDO, 1, losa(0, -20.6, 17.6, 1.1, .5), "tinta"), (CARTON, 0, ovalo(0, -24, 2.7))]))
            cuelga(co, b.campana)
        b.brazo.append(a), b.codo.append(co)
        cuelga(b.raiz, a)
    b.pierna = []
    for s in (-1, 1) if piernas else ():
        l = vacio("pierna", u(s * CADERA[0], CADERA[1], -1.6))
        cuelga(l, lam("pierna", [(VIVO, 0, tubo((0, 0, 4.8), (0, -28, 4))), (HONDO, 1, junta([mancha((-5, -24.4, 1), (5, -24.4, 1), (6.4, -28.6), (11, -30.4), (11.4, -33, 1), (-5.4, -33, 1))]))]), tachuela(u(0, 0, 1)))
        b.pierna.append(l)
        cuelga(b.raiz, l)
    cuelga(b.raiz, c)
    cuelga(b.p, b.raiz)
    return b


def llega(o, t, dura, de=(0, 0, 0), gira=(0, 0, 0), pasa=.06):
    """`o` viene de lejos (`de`, en metros desde su sitio, y girado) y encaja en el suyo en `t + dura`, pasándose un pelo."""
    p, r = Vector(o.location), o.rotation_euler.copy()
    for u, k in ((0, 1), (.74, -pasa), (1, 0)):
        clave(o, t + dura * u, location=p + Vector(de) * k, rotation_euler=[a + math.radians(g) * k for a, g in zip(r, gira)])
    ritmo(o, "SINE", "EASE_IN_OUT")
    return o


def claves(o, canal, *q, modo="SINE"):
    """Claves de un solo canal: "x", "y", "z" (giro en grados sobre su postura de ahora) o "alto" (escala en z)."""
    r = o.rotation_euler.copy()
    for t, v in q:
        if canal == "alto":
            clave(o, t, scale=(1, 1, v))
        else:
            e = r.copy()
            setattr(e, canal, getattr(r, canal) + math.radians(v))
            clave(o, t, rotation_euler=e)
    ritmo(o, modo, "EASE_IN_OUT")
    return o


def habla(b, t0, t1, semilla=1):
    """La boca se mueve de `t0` a `t1`."""
    r, q, t = random.Random(semilla), [(t0 - .02, 1)], t0 + .06
    while t < t1:
        q.append((t, r.uniform(.28, .5) if len(q) % 2 else r.uniform(.95, 1.25)))
        t += r.uniform(.075, .12)
    return claves(b.boca, "alto", *q, (t, 1))


def anda_bot(b, t0, t1, hasta, paso=.24, abre=24):
    """Camina con sus piernas azules hasta `hasta` (x, y)."""
    A, n = Vector(b.p.location), max(2, round((t1 - t0) / paso))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        s = (-1) ** i * (0 if i == n else 1)
        for j, l in enumerate(b.pierna):
            clave(l, t, rotation_euler=(0, math.radians(s * abre * (1 if j else -1)), 0))
        for j, a in enumerate(b.brazo):
            clave(a, t, rotation_euler=(0, math.radians(s * abre * .7 * (-1 if j else 1) + (9 if j == 0 else -9)), 0))
        clave(b.raiz, t, location=(0, 0, (30 - (0 if i == n else 2.2)) * K), rotation_euler=(0, math.radians(2.4 * s), 0))
        clave(b.p, t, location=A.lerp(Vector((*hasta, A.z)), i / n))
    for o in (*b.pierna, *b.brazo, b.raiz):
        ritmo(o, "SINE", "EASE_IN_OUT")
    ritmo(b.p, "LINEAR")


# ── la ropa ────────────────────────────────────────────────────────────
VESTIDO = mancha((-4.5, 29, 1), (0, 20.5), (4.5, 29, 1), (9, 28.5, 1), (16.5, 19.5, 1), (11.6, 15.4, 1), (8.6, 17.5, 1), (7.4, 3, 1), (13, -10), (20.5, -27, 1), (10, -29.4), (0, -30), (-10, -29.4), (-20.5, -27, 1), (-13, -10), (-7.4, 3, 1), (-8.6, 17.5, 1), (-11.6, 15.4, 1), (-16.5, 19.5, 1), (-9, 28.5, 1))


def capas_vestido(color=VIVO, piso=0, k=1.0, x=0, y=0):
    osc = _mezcla(color, "#000000", .32)
    f = lambda q: pon(q, x, y, k)
    return [(color, piso, f(VESTIDO)), (osc, piso + 1, f(losa(0, 3, 15.6, 3.4, .8))), *[(osc, piso + 1, f(tubo((a, -2, .5), (a * 2.1, -26, .5))), "tinta") for a in (-4.4, 0, 4.4)]]


def vestido(en=(0, 0, 0), gira=0, color=VIVO, k=K, percha=False):
    """Un vestido de cartulina, de 60 unidades de alto, con su centro en `en`."""
    p = vacio("vestido", en, gira)
    if percha:
        cuelga(p, lam("percha", [("#6E4A30", -1, junta([tubo((-12, 26.5, 1.1), (0, 32, 1.2), (12, 26.5, 1.1)), tubo((0, 32, .7), (0, 36, .7)), arco(0, 39, 3, -90, 150, .7)], .4))], k=k))
    return cuelga(p, lam("vestido" + color, capas_vestido(color), k=k))


def maniqui(en=(0, 0, 0), gira=0, color=VIVO, k=K):
    """El vestido en su pie de madera."""
    p = vestido(en, gira, color, k)
    p.location.z += 52 * k
    m = G._veta("#8A5B3A", "z")
    o = G._palo("pie", (0, .001, -51 * k), (0, .001, 31 * k), 1.1 * k, m)
    t = G._torno("base-maniqui%.5f" % k, [(0, 0), (12 * k, 0), (12.4 * k, .6 * k), (11.4 * k, 1.8 * k), (2 * k, 2.6 * k), (0, 2.6 * k)], m, 48)
    return cuelga(p, o, obj("base", t, None, (0, .001, -52 * k)), obj("bola", G._torno("bola-maniqui%.5f" % k, [(0, 30 * k), (2 * k, 30.4 * k), (2.6 * k, 32.4 * k), (1.8 * k, 34.4 * k), (0, 35 * k)], m, 24), None, (0, .001, 0)))


def polaroid(en=(0, 0, 0), gira=0, k=K, color=VIVO):
    """La foto del vestido: marco de cartulina y el vestido recortado dentro. 46 x 56 unidades, por su centro."""
    p = vacio("polaroid", en, gira)
    return cuelga(p, lam("polaroid" + color, [(HUESO, 0, losa(0, 0, 46, 56, 1.4)), ("#A88F68", 1, losa(0, 4.4, 39, 40, .5), "tinta"), *capas_vestido(color, 1, .6, 0, 4)], k=k))


def coche(en=(0, 0, 0), gira=0, k=K, color=VIVO):
    """Un coche de cartulina, de perfil y con cuerpo: 88 unidades de largo."""
    p = vacio("coche", en, gira)
    sil = mancha((-43, 9, 1), (-44, 17), (-39, 22.5), (-25, 24.5), (-15, 35.5), (-6, 38), (10, 38), (19, 35), (28, 24.6), (40, 22), (44, 17), (43.4, 9, 1))
    r = [ovalo(x, 9, 9.4) for x in (-25, 26)]
    vent = [mancha((-19, 25.2, 1), (-11.6, 33.4), (-1.6, 34.6, 1), (-1.6, 25.2, 1)), mancha((1.6, 25.2, 1), (1.6, 34.6, 1), (10, 34.4), (16, 32), (21.6, 25.2, 1))]
    lado = lam("coche" + color, [(color, 0, quita(sil, *r, *vent)), (HUESO, 1, junta([losa(39.6, 17.6, 3.4, 3.4, 1.4)])), (_mezcla(color, "#000000", .3), 1, junta([tubo((-14, 12.6, .8), (15, 12.6, .8)), tubo((4, 21.4, .7), (8, 21.4, .7))], .2), "tinta")], caja=(-48, -2, 48, 42), k=k)
    otro = lam("coche" + color, [], k=k, en=(0, 26 * k, 0))
    cuelga(p, lado, otro, caja("bajos", (86 * k, 24 * k, 8.6 * k), cartulina(color), (0, 13 * k, 13.6 * k), r=1.2 * k), caja("techo", (26 * k, 25 * k, 1.6 * k), cartulina(color), (2 * k, 13 * k, 36 * k), r=.5 * k),
           caja("dentro", (44 * k, 10 * k, 13 * k), cartulina(TINTA), (0, 13 * k, 21.5 * k), r=1 * k))
    for x in (-25, 26):
        for y in (-1.4, 27.4):
            cuelga(p, lam("rueda", [(TINTA, 0, ovalo(0, 0, 8.4)), (TOSTADO, 1, ovalo(0, 0, 4.2)), (CARTON, 2, ovalo(0, 0, 1.3))], k=k, en=(x * k, y * k, 8.6 * k)))
    return p


def percha_laton(en):
    def hace():
        f = junta([tubo((-15, -4, 1.3), (0, 3, 1.4), (15, -4, 1.3), (-15, -4, 1.3)), tubo((0, 3, 1), (0, 6, 1)), arco(0, 8.6, 2.7, -90, 150, 1)], .5)
        return Pieza().lamina([c.tolist() for c in contornos(f, (-20, -8, 20, 14), .2, .03)], -1.2, 0, G.metal("#D9AE57", .42, .1), bisel=.25).malla("percha-laton", .00085)
    return obj("percha-laton", _hecha("percha-laton", hace), None, en)


def tienda_ropa(en=(0, 0, 0), gira=0, pintura="#3A4048", rojo=VIVO, color=VIVO, **k):
    """La tienda de siempre, pero de ropa: un maniquí en el escaparate y una percha de latón donde estaba el hueso."""
    p = G.tienda(en, gira, None, pintura=pintura, rojo=rojo, **k)
    for o in [o for o in p.children if o.name.startswith("hueso")]:
        D.objects.remove(o)
    m = maniqui((-.0215, .026, .0375), -8, color, .00046)
    return cuelga(p, percha_laton((0, -.0042, .1155)), m)


def en_multitud():
    """Mete el maniquí en el cajón de siluetas, solo en memoria, para que `multitud` lo reparta por cientos."""
    G.dibujo(9)  # así el cajón ya está leído y no se escribe nada en el disco
    f = botp_maniqui
    s, w = f.__name__, lambda q: pon(q, 0, 62, 1.12)
    pie = [tubo((0, 40, 1.5), (0, 2, 1.5)), mancha((-11, 0, 1), (11, 0, 1), (9, 2.6), (0, 4), (-9, 2.6))]
    caja_ = (-34, -3, 34, 118)
    base = lambda X, Y: np.maximum(junta([w(VESTIDO), *pie, ovalo(0, 98, 3)], .8)(X, Y), -Y)
    P = lambda q: [np.round(c, 3).tolist() for c in contornos(q, caja_, .5, .06, 1)]
    G._dibujos[s] = [1, [[0, 0, P(base)], [2, 1, P(w(corte(VESTIDO, hasta=2.4)))], [3, 2, P(w(losa(0, 3, 15.4, 3.4, .8)))]]]
    return f


def botp_maniqui():
    """Solo da nombre a la silueta (ver en_multitud)."""


# ── la lengua: el menú que sale por la boca ────────────────────────────
UNO = junta([tubo((-3.6, 4, 1.3), (0, 7, 1.4)), tubo((0, 7, 1.5), (0, -7, 1.5)), tubo((-3.8, -7, 1.3), (3.8, -7, 1.3))], .4)
DOS = junta([arco(0, 3.1, 4, 170, -35, 1.45), tubo((3.28, .8, 1.45), (-4, -7, 1.45)), tubo((-4, -7, 1.35), (4.6, -7, 1.35))], .4)


class Lengua:
    """Una tira de papel con el menú impreso (1, 2, 1, 2…) que sale por la boca y corre por la mesa hacia la cámara. `saca(t, metros)` dice cuánta hay fuera."""

    def __init__(self, camino, filas=8, k=K, orden=(1, 2), paso=27):
        P = [Vector(q) for q in camino]
        for _ in range(4):  # esquinas redondeadas
            P = [P[0]] + [v for a, z in zip(P, P[1:]) for v in (a.lerp(z, .25), a.lerp(z, .75))] + [P[-1]]
        self.P, self.k, self.paso = P, k, paso
        self.s = [0]
        for a, z in zip(P, P[1:]):
            self.s.append(self.s[-1] + (z - a).length)
        c = D.curves.new("camino", "CURVE")
        c.dimensions, c.twist_mode, c.use_path, c.use_deform_bounds, c.use_stretch = "3D", "Z_UP", True, False, False
        s = c.splines.new("POLY")
        s.points.add(len(P) - 1)
        for q, v in zip(s.points, P):
            q.co = (*v, 1)
        self.camino = obj("camino", c)
        L = filas * paso + 6
        capas = [(CREMA, 0, lambda X, Y: np.maximum(losa(0, L / 2, 21, L, 3)(X, Y), -Y))]
        for i in range(filas):
            y = 6 + paso * (i + .4)
            d = UNO if orden[i % len(orden)] == 1 else DOS
            capas += [(VIVO, 1, pon(d, -4.4, y, 1.05), "tinta"), (TINTA, 1, junta([tubo((2.4, y + 3, .8), (8, y + 3, .8)), tubo((2.4, y - 1, .8), (7, y - 1, .8))], .2), "tinta"), (CARTON, 1, junta([tubo((x, y + paso / 2, .3), (x + 1.6, y + paso / 2, .3)) for x in range(-9, 9, 4)], .1), "tinta")]
        gira = lambda v: np.stack([-v[:, 1], v[:, 0], v[:, 2] - H * .5], 1)
        q = Pieza("suelo")
        for color, piso, f, *t in capas:
            ps = [x.tolist() for x in contornos(f, (-14, -2, 14, L + 2), .4, .05, .3)]
            if t:
                q.tinta(ps, -.55, cartulina(color, .02, .5))
            else:
                q.lamina(ps, -.5, 0, cartulina(color, .04), _canto(color), bisel=.1, fino=2.2)
        self.o = obj("lengua", q.malla("lengua", k, gira))
        m = self.o.modifiers.new("camino", "CURVE")
        m.object, m.deform_axis = self.camino, "POS_X"

    def hasta(self, y):
        """Cuánto camino hay de la boca a la altura `y` de la mesa."""
        return next((s for s, p in zip(self.s, self.P) if p.y <= y), self.s[-1])

    def fila(self, i, y):
        """Cuánta tira hay que sacar para que la fila `i` (la 0 sale primero) quede en `y`."""
        return self.hasta(y) + (6 + self.paso * (i + .4)) * self.k

    def saca(self, *q, modo="SINE"):
        for t, m in q:
            clave(self.o, t, location=(m, 0, 0))
        ritmo(self.o, modo, "EASE_IN_OUT")
        return self


def tijera(n=6, L=.020, en=(0, 0, 0), claves_=((0, 80), (1, 60)), color=CREMA):
    """Un brazo extensible de tiras cruzadas que nace en `en` y crece hacia +x. `claves_`: (segundo, grados de las tiras). Devuelve (padre, punta): lo que se cuelgue de la punta va con ella."""
    p, u = vacio("tijera", en), L / K
    tiras, clavos = [], []
    for i in range(n):
        for s in (1, -1):
            o = lam("tira", [(color, 0, tubo((-u / 2, 0, 2.1), (u / 2, 0, 2.1)))], (0, -.0009 if s > 0 else 0, 0))
            tiras.append((o, i, s))
            cuelga(p, o)
        clavos.append((tachuela((0, 0, 0), 1.3), i))
        cuelga(p, clavos[-1][0])
    punta = vacio("punta")
    cuelga(p, punta)
    a, z = math.floor(claves_[0][0] * FPS), math.ceil(claves_[-1][0] * FPS)
    for f in range(a, z + 1):
        t = f / FPS
        i = max([j for j, q in enumerate(claves_) if q[0] <= t] or [0])
        A, B = claves_[i], claves_[min(i + 1, len(claves_) - 1)]
        w = 0 if B[0] <= A[0] else (t - A[0]) / (B[0] - A[0])
        th = math.radians(A[1] + (B[1] - A[1]) * w * w * (3 - 2 * w))
        an = L * math.cos(th)
        for o, i, s in tiras:
            clave(o, t, location=((i + .5) * an, o.location.y, 0), rotation_euler=(0, s * th, 0))
        for o, i in clavos:
            clave(o, t, location=((i + .5) * an, -.0024, 0))
        clave(punta, t, location=(n * an, -.001, 0))
    for o in [o for o, *_ in tiras + clavos] + [punta]:
        ritmo(o, "LINEAR")
    return p, punta


# ── la guirnalda: dos dependientas y ocho bots ─────────────────────────
def _bot_guirnalda():
    q = [losa(0, 86, 30, 22, 5), tubo((0, 96, 1.2), (0, 104, 1.2)), ovalo(0, 105, 2.4), losa(0, 73, 8, 8, 1), losa(0, 54, 27, 34, 4), losa(-7, 20, 8.6, 40, 2), losa(7, 20, 8.6, 40, 2), losa(-9, 2.6, 13, 5.2, 1.6), losa(9, 2.6, 13, 5.2, 1.6)]
    for s in (-1, 1):
        q.append(tubo((s * 12, 66, 3.8), (s * 22, 60, 3.6), (s * 35, 66, 3.9)))
    f = quita(junta(q, 1.6), ovalo(-6.6, 88, 2.7), ovalo(6.6, 88, 2.7), mancha((-6.6, 82, 1), (6.6, 82, 1), (4.4, 78.6), (0, 77.4), (-4.4, 78.6)), losa(0, 60, 14, 1.6, .7), losa(0, 55.6, 14, 1.6, .7))
    return lambda X, Y: np.maximum(np.maximum(f(X, Y), np.abs(X) - 33), -Y)


def corro(c, en=(0, 0, 0), n=10, ancho=.030, t0=1.4, t1=2.5, curva_=20):
    """Dos dependientas de la mano. De `t0` a `t1`, a cada lado se despliegan cuatro bots azules, hasta diez, en media luna."""
    from piezas.papel_mas import _muneco
    p, k = vacio("corro", en), ancho / 66
    os = []
    for i in range(n):
        gente = i in (n // 2 - 1, n // 2)

        def hace(i=i, gente=gente):
            q, col = Pieza(), CREMA if gente else VIVO
            f = _muneco(True) if gente else _bot_guirnalda()
            q.lamina([z.tolist() for z in contornos(f, (-36, -2, 36, 110), .4, .05)], -.5, .5, cartulina(col, .04), _canto(col), bisel=.16, fino=7)
            if gente:
                q.lamina([z.tolist() for z in contornos(lambda X, Y: np.maximum(mancha((-10, 90), (-9, 98), (0, 101.4), (9, 98), (10, 90), (8, 86), (5, 93), (-3, 94), (-8, 86))(X, Y), -Y), (-36, -2, 36, 110), .4, .05)], -1, -.5, cartulina("#7A5A3C"), None, bisel=.1)
                q.lamina([z.tolist() for z in contornos(mancha((-7, 60, 1), (7, 60, 1), (12, 34, 1), (0, 32.4), (-12, 34, 1)), (-36, -2, 36, 110), .4, .05)], -1, -.5, cartulina(TOSTADO), _canto(TOSTADO), bisel=.1)
            return q.malla("eslabon", .001)
        o = obj("eslabon", _hecha(("eslabon", gente), hace))
        o.scale = (k * 1000,) * 3
        cuelga(p, o)
        os.append(o)
    m, w = n // 2, ancho
    for f in range(0, c.n + 3):
        t = f / FPS
        def an(j):  # j: cuántos eslabones lo separan del centro
            if j == 0:
                return 14.0, 1.0
            a = t0 + .10 * (j - 1)
            u = min(1, max(0, (t - a) / (t1 - a)))
            u = 1 - (1 - u) ** 2.6
            q = 81 + 5 * math.sin(f * .33 - .5)  # antes de abrirse, el acordeón respira
            return q + (14 - q) * u, u
        for lado in (1, -1):
            x, y, rumbo = 0.0, 0.0, 0.0
            for j in range(m):
                i = m + j if lado > 0 else m - 1 - j
                th, u = an(j)
                rumbo += curva_ * u * (.5 if j == 0 else 1)
                s = 1 if i % 2 == 0 else -1
                r = math.radians(-rumbo * lado + s * th)
                dx, dy = w * math.cos(r) * lado, w * math.sin(r) * lado
                o = os[i]
                clave(o, t, location=(x + dx / 2, y + dy / 2, 0), rotation_euler=(0, 0, r))
                x, y = x + dx, y + dy
    for o in os:
        ritmo(o, "LINEAR")
    return p


def rey(en=(0, 0, 0), gira=0, k=.0008, color=VIVO):
    """Un rey de ajedrez de cartulina, dos siluetas cruzadas."""
    p = vacio("rey", en, gira)
    f = junta([mancha((-15, 0, 1), (15, 0, 1), (15, 4.4), (10.6, 8), (6.4, 15), (5, 30), (7.6, 38), (-7.6, 38), (-5, 30), (-6.4, 15), (-10.6, 8), (-15, 4.4)), losa(0, 39, 20, 3, 1.2), mancha((-6, 41, 1), (6, 41, 1), (10.4, 54, 1), (0, 57.4), (-10.4, 54, 1)), tubo((0, 57, 1.7), (0, 68, 1.7)), tubo((-4.4, 63.4, 1.7), (4.4, 63.4, 1.7))], .8)
    for g in (0, 90):
        cuelga(p, lam("rey" + color, [(color, -.5, f)], gira=(0, 0, g), caja=(-20, -2, 20, 74), k=k))
    return p
