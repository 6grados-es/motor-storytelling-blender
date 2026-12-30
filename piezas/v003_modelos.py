"""Los cuatro modelos, en papel: el chaval del monopatín, la estudiante de toga, el que ya trabaja y el sabio de la barba. Y sus cosas: tokens, herramientas, birretes, billetes y láminas con hueco.

El color vivo es el naranja, y hay más cuanto más gasta cada uno: una gorra, una estola, una corbata y un cajón, y el sabio entero.
Las siluetas se dibujan como las de gente_papel (un adulto mide 100) y se guardan junto al vídeo, no en datos/.
"""
import hashlib
import json

from taller import *
from piezas import gente_papel as G
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, GRUESO, Pieza, _brazo, _canto, _cara, _comba, _hecha, _paso, _perfil, _pie, _pierna, _pisos, arco, aro, cartulina, contornos, cuelga, junta, losa, mancha, ovalo, pon, quita, tubo, vacio
import numpy as np

NARANJA, BRASA, NOCHE = "#E25A12", "#A83A0A", "#2A2522"
FICHA = "#DE5C06"  # el mismo naranja, un punto más dorado: con mucha luz el otro se va al rosa
PELO, PIEL, GRIS = "#4A3626", "#EBCFA6", "#8C8377"
GUARDA = CASA / "videos/vertical-t1-003/siluetas.json"


# dibujos ───────────────────────────────────────────────────────────────
def haiku():
    """Quince años, de perfil, agachado en su monopatín, con la gorra del revés."""
    cu = [_perfil(8, 78, 1.18, -6), tubo((3, 70, 3), (0, 65, 4)), tubo((-6, 40, 5.6), (8, 33, 4.6), (4, 17, 3)), tubo((4, 15, 2.8), (10, 13.4, 2.2)), tubo((-7, 40, 5.6), (-13, 28, 4.4), (-17, 17, 3)), tubo((-17, 15, 2.8), (-11, 13.4, 2.2)),
          *_brazo((-2, 62), (-14, 60), (-25, 68), r=(3.6, 3, 2.2)), *_brazo((3, 61), (15, 55), (27, 60), r=(3.6, 3, 2.2))]
    su = [mancha((-7, 65), (-1, 69.6), (6, 66), (8, 57), (5, 44), (1, 37), (-9, 37), (-12, 44), (-10, 56)), tubo((-2, 62, 3.9), (-14, 60, 3.5), (-21, 65, 3)), mancha((-9, 68), (-4, 73.6), (2, 71), (3, 66), (-3, 63.6), (-8, 64.6))]
    br = [tubo((3, 61, 3.9), (15, 55, 3.4), (22.6, 58, 2.9))]
    pa = [tubo((-6, 40, 5.8), (8, 33, 5), (4.4, 20, 4)), tubo((-7, 40, 5.8), (-13, 28, 4.8), (-16.6, 20, 4))]
    go = [mancha((14.4, 82.6), (12.6, 87.6), (6.6, 90.4), (-.6, 87.6), (-3, 81.6), (-9.6, 78.4), (-9.2, 75.6), (-1.6, 78), (6, 81.4))]
    ta = [tubo((-30, 11.4, 1.5), (-24, 8.6, 1.6), (18, 8.6, 1.6), (25, 11.4, 1.5))]
    ru = [ovalo(-19, 3.8, 3.9), ovalo(13.6, 3.8, 3.9)]
    return 1, cu + ta + ru + [tubo((-19, 4, 1.4), (-19, 9, 1.8)), tubo((13.6, 4, 1.4), (13.6, 9, 1.8))], [("#5B5148", pa), (TOSTADO, su), (KRAFT, br), (NARANJA, go), (PELO, ta), (HUESO, ru)]


def _birrete(x, y, k=1.0):
    return [pon(mancha((-15, 3, 1), (0, 8.4, 1), (15, 3, 1), (0, -2.4, 1)), x, y, k), pon(mancha((-6.4, 1.6, 1), (6.4, 1.6, 1), (6, -5), (0, -6.6), (-6, -5)), x, y, k)]


def _toga(gorro):
    """La estudiante: toga abierta, estola naranja y el diploma en alto."""
    cu = [_cara(0, 88, .99), tubo((0, 81, 2.4), (0, 76, 3)), tubo((-3.8, 8, 2.4), (-4.4, 2.6, 2.4), (-6.6, 1.8, 2)), tubo((3.8, 8, 2.4), (4.4, 2.6, 2.4), (6.6, 1.8, 2)), *_brazo((9, 73), (18, 80), (21, 95), r=(3, 2.6, 2)), *_brazo((-9, 73), (-15, 60), (-14.4, 48), r=(3, 2.6, 2))]
    pe = [mancha((0, 97.4), (6.2, 95), (8, 87), (8.6, 77), (6.4, 71), (-6.6, 71), (-8.8, 77), (-8, 87), (-6.2, 95))]
    ros = [mancha((0, 93.4), (3.6, 91.6), (4.4, 87), (3.4, 82.4), (1.9, 80.2), (2, 75.6), (-2, 75.6), (-1.9, 80.2), (-3.4, 82.4), (-4.4, 87), (-3.6, 91.6))]
    to = [mancha((-9.6, 75), (-3.6, 78), (3.6, 78), (9.6, 75), (9.6, 62), (12, 40), (16, 9, 1), (6, 6.8), (0, 7.6), (-6, 6.8), (-16, 9, 1), (-12, 40), (-9.6, 62))]
    ma = [mancha((7.4, 75.6), (12, 78.4), (18, 84), (22.8, 86, 1), (25.6, 76, 1), (18, 69), (9, 65)), mancha((-7.4, 75.6), (-12, 72), (-16.4, 62), (-20, 51, 1), (-10.4, 48.4, 1), (-9, 60))]
    es = [mancha((-6.4, 76.6), (-2.2, 78), (-1.6, 70), (-3, 34, 1), (-5.4, 31, 1), (-7.8, 34, 1)), mancha((6.4, 76.6), (2.2, 78), (1.6, 70), (3, 34, 1), (5.4, 31, 1), (7.8, 34, 1))]
    di = [tubo((12.6, 96.6, 2.5), (31.6, 101.4, 2.5))]
    la = [tubo((21.2, 96.4, 1.1), (20, 101, 1.1))]
    ca = [("#5B5148", to), ("#6E6257", ma), (PELO, pe), (PIEL, ros), (NARANJA, es), (HUESO, di), (NARANJA, la)]
    return .95, cu, ca + ([(NOCHE, _birrete(0, 97)), (NARANJA, [tubo((0, 100, .6), (11.4, 98.6, .6), (12, 90.4, .7)), ovalo(12, 88.6, 1.5, 2.4)])] if gorro else [])


def sonnet():
    return _toga(True)


def sonnet_sin():
    return _toga(False)


def _oficina(arriba):
    """El que ya trabaja: camisa remangada, corbata naranja y barba corta."""
    cu = [_cara(0, 91, 1.02), tubo((0, 84, 3), (0, 79, 3.8)), *(pa := [*_pierna(-4.6, -6, -7.4, (5.8, 4.4, 3.2), 49, -1), *_pierna(4.6, 6, 7.4, (5.8, 4.4, 3.2), 49, 1)])]
    if arriba:
        b = [_brazo((-10, 74.6), (-20, 65), (-27, 78), r=(3.7, 3.1, 2.3), mano=2.3), _brazo((10, 74.6), (20, 65), (27, 78), r=(3.7, 3.1, 2.3), mano=2.3)]
        ma = [tubo((-10, 74.6, 4), (-20, 65, 3.6), (-22.4, 69.4, 3.5)), tubo((10, 74.6, 4), (20, 65, 3.6), (22.4, 69.4, 3.5))]
        mt = []
    else:
        b = [_brazo((-10, 74.6), (-14.6, 62), (-15, 48), r=(3.7, 3.1, 2.3)), _brazo((10, 74.6), (19, 66), (9, 60), r=(3.7, 3.1, 2.3))]
        ma = [tubo((-10, 74.6, 4), (-14.4, 62, 3.5)), tubo((10, 74.6, 4), (19, 66, 3.5), (16, 64, 3.4))]
        mt = [(KRAFT, [mancha((-24, 44, 1), (-7, 44, 1), (-6.6, 30, 1), (-24.6, 30, 1)), aro(-15.4, 45.4, 2.8, .8)])]
    ca = [mancha((-11.6, 77.4), (-5, 81.4), (5, 81.4), (11.6, 77.4), (10.4, 66), (9.4, 49, 1), (0, 47.8), (-9.4, 49, 1), (-10.4, 66))]
    co = [mancha((-1.8, 80.4), (1.8, 80.4), (1.4, 77.4), (2.8, 58), (0, 54, 1), (-2.8, 58), (-1.4, 77.4))]
    ba = [mancha((-5.5, 90), (-5, 85.6), (-2.8, 82.6), (0, 81.6), (2.8, 82.6), (5, 85.6), (5.5, 90), (4, 87.4), (0, 88), (-4, 87.4))]
    pe = [mancha((-5.8, 92), (-6.4, 98), (-2, 101.4), (4, 101), (6.6, 97), (5.8, 92), (4.4, 96), (-2, 97), (-4.8, 95.4))]
    ci = [tubo((-8.8, 49.4, 1.2), (8.8, 49.4, 1.2))]
    return 1.03, cu + b[0] + b[1], [G._pantalon(pa[0], pa[2], bajo=4)[0:0] or ("#5B5148", G._pantalon(pa[0], pa[2], bajo=4)[1]), (HUESO, ca), (HUESO, ma), (PELO, ci), (NARANJA, co), (PELO, ba), (PELO, pe)] + mt


def opus():
    return _oficina(False)


def opus_arriba():
    return _oficina(True)


def fable():
    """El sabio: túnica naranja hasta el suelo, barba larga, gafas redondas, bastón y un libro."""
    cu = [_cara(0, 92, 1.04), *_brazo((-10, 73), (-20, 62), (-24.6, 70), r=(4, 3.4, 2.4), mano=2.5), *_brazo((10, 73), (18, 60), (10, 55), r=(4, 3.4, 2.4), mano=2.5)]
    tu = [mancha((-12, 77), (-5, 82), (5, 82), (12, 77), (12.4, 60), (15, 34), (21, 1, 1), (8, 0), (-8, 0), (-21, 1, 1), (-15, 34), (-12.4, 60))]
    ma = [mancha((-9, 78), (-15, 73), (-21, 67), (-26, 63.6, 1), (-23, 50, 1), (-14, 52), (-8.6, 62)), mancha((9, 78), (15, 72), (21, 60), (19, 47, 1), (9.4, 47.6, 1), (8, 62))]
    pl = [tubo((-2, 40, .7), (-5.4, 3, .9)), tubo((5, 40, .7), (10.4, 3, .9)), tubo((-8.4, 42, .6), (-13, 3, .8))]
    ci = [tubo((-11.6, 46, 1.7), (0, 43.6, 1.7), (11.6, 46, 1.7))]
    ba = [mancha((-6, 91), (-7.2, 82), (-6.6, 70), (-3, 58), (0, 50, 1), (3.4, 58), (6.8, 70), (7.2, 82), (6, 91), (3.6, 87.6), (0, 88.8), (-3.6, 87.6))]
    pe = [quita(mancha((0, 100.6), (5, 99), (7.6, 94), (8.8, 86), (7, 80), (5.4, 88), (4.4, 95), (0, 97), (-4.4, 95), (-5.4, 88), (-7, 80), (-8.8, 86), (-7.6, 94), (-5, 99)), ovalo(0, 91, 4.4, 5.6))]
    ga = [aro(-2.9, 92, 2.1, .72), aro(2.9, 92, 2.1, .72)]
    bs = [tubo((-27, 0, 1.2), (-26, 60, 1.15), (-26.4, 100, 1.3)), aro(-26.4, 108, 7, 1.3), ovalo(-26.4, 108, 2.6)]
    li = [mancha((2, 60, 1), (18, 62, 1), (19, 47, 1), (3, 45, 1))]
    return 1.05, cu + bs, [(NARANJA, tu), (BRASA, pl), ("#C94C0C", ma), (KRAFT, ci), (HUESO, ba), (HUESO, pe), (TINTA, ga), (PELO, bs), (HUESO, li)]


def usuario():
    """Tú, de espaldas o de frente: sudadera clara y las manos a la cabeza."""
    cu = [_cara(0, 90.6, 1.02), tubo((0, 84, 2.8), (0, 79, 3.6)), *(pa := [*_pierna(-4.6, -5.6, -7, (5.6, 4.2, 3), 49, -1), *_pierna(4.6, 5.6, 7, (5.6, 4.2, 3), 49, 1)]), *_brazo((-10, 74), (-20, 82), (-8, 94), r=(3.6, 3, 2.2)), *_brazo((10, 74), (20, 82), (8, 94), r=(3.6, 3, 2.2))]
    su = [mancha((-11.4, 77), (-5, 81.4), (5, 81.4), (11.4, 77), (10.6, 66), (10, 47.6, 1), (0, 46), (-10, 47.6, 1), (-10.6, 66)), tubo((-10, 74, 4), (-20, 82, 3.4), (-14, 88, 2.9)), tubo((10, 74, 4), (20, 82, 3.4), (14, 88, 2.9))]
    pe = [mancha((-5.8, 91), (-6.6, 97), (-2, 101), (4, 100.4), (6.6, 96), (5.8, 91), (4, 95), (-2, 95.6), (-4.6, 94))]
    return 1, cu, [("#5B5148", G._pantalon(pa[0], pa[2], bajo=4)[1]), (CREMA, su), (PELO, pe)]


def salto():
    """Tú, en el aire: una zancada enorme, los brazos arriba y la mochila."""
    cu = [_perfil(10, 82, 1.04, -10), tubo((6, 75, 2.8), (3, 70, 3.6)), tubo((-1, 44, 5.6), (17, 45, 4.2), (32, 34, 2.9)), tubo((33, 32, 2.7), (38.6, 36, 2)), tubo((-2, 44, 5.6), (-18, 36, 4.2), (-33, 42, 2.9)), tubo((-35, 43, 2.6), (-38, 37.6, 2)),
          *_brazo((3, 68), (15, 76), (24, 89), r=(3.5, 2.9, 2.1)), *_brazo((1, 68), (-11, 74), (-19, 86), r=(3.5, 2.9, 2.1))]
    pa = [tubo((-1, 44, 5.8), (17, 45, 4.6), (28, 37, 3.6)), tubo((-2, 44, 5.8), (-18, 36, 4.6), (-28.6, 40, 3.6))]
    su = [mancha((-3, 71), (3, 74.6), (8, 71), (8.6, 60), (5, 44, 1), (-7, 42, 1), (-6, 58)), tubo((3, 68, 3.8), (15, 76, 3.3), (20.6, 84, 2.8))]
    mo = [mancha((-3, 72), (-9, 75), (-15, 71), (-16.6, 60), (-14, 50), (-7.6, 49.6), (-4.4, 58))]
    pe = [mancha((15.6, 86.4), (12, 91), (5, 91.4), (1.4, 86.6), (1.8, 80), (4.2, 77), (5.4, 81), (7, 85), (11, 85.8))]
    return 1, cu, [("#5B5148", pa), (CREMA, su), (KRAFT, mo), (PELO, pe)]


def llave():
    return 1, [], [(TOSTADO, [quita(junta([tubo((0, 12, 4.4), (0, 48, 4.4)), ovalo(0, 56, 11.4), ovalo(0, 6, 7.4)]), mancha((-5, 72, 1), (5, 72, 1), (5, 55, 1), (0, 52, 1), (-5, 55, 1)), ovalo(0, 6, 3.4))])]


def lapiz():
    return 1, [], [(KRAFT, [mancha((-5, 6, 1), (5, 6, 1), (5, 50, 1), (0, 64, 1), (-5, 50, 1))]), (NARANJA, [losa(0, 30, 10, 34, .2)]), (TINTA, [mancha((-1.8, 59, 1), (1.8, 59, 1), (0, 64, 1))])]


def rueda():
    return 1, [], [(HUESO, [quita(junta([ovalo(0, 32, 19)] + [tubo((19 * math.cos(a), 32 + 19 * math.sin(a), 4), (24 * math.cos(a), 32 + 24 * math.sin(a), 3)) for a in [math.pi * i / 4 for i in range(8)]], .8), ovalo(0, 32, 8))])]


def martillo():
    return 1, [], [(KRAFT, [tubo((0, 4, 3.6), (0, 50, 3))]), (GRIS, [mancha((-16, 60, 1), (12, 61, 1), (20, 54), (12, 50, 1), (-16, 49, 1))])]


def bombilla():
    return 1, [], [(NARANJA, [junta([ovalo(0, 44, 17), mancha((-9, 34, 1), (9, 34, 1), (7, 18, 1), (-7, 18, 1))], 2)]), (GRIS, [losa(0, 14, 14, 4, 1), losa(0, 8.6, 12, 4, 1), losa(0, 3.6, 8, 3, 1)])]


PERSONAS = dict(haiku=haiku, sonnet=sonnet, sonnet_sin=sonnet_sin, opus=opus, opus_arriba=opus_arriba, fable=fable, usuario=usuario, salto=salto)
COSAS = dict(llave=llave, lapiz=lapiz, rueda=rueda, martillo=martillo, bombilla=bombilla)
CAJA = (-46, -3, 46, 122)


def silueta(n):
    """La forma entera de una persona o cosa, sin capas."""
    _, cu, ca = {**PERSONAS, **COSAS}[n]()
    f = junta(cu + [s for _, c in ca for s in c])
    if n in COSAS or n == "salto":
        return f
    x = np.arange(CAJA[0], CAJA[2])
    pisa = x[f(x, np.full(x.shape, 1.6)) < .6]
    a, b = (pisa.min(), pisa.max()) if len(pisa) else (-9., 9.)
    return lambda X, Y: np.maximum(np.minimum(f(X, Y), np.maximum(np.maximum(a - .5 - X, X - b - .5), np.maximum(Y - 1.5, -Y))), -Y)


def _calcula(n):
    k, _, ca = {**PERSONAS, **COSAS}[n]()
    return [k, [[t, p, [np.round(x, 3).tolist() for x in q]] for t, p, q in _pisos([(CREMA, [silueta(n)])] + ca, CAJA)]]
# fin de los dibujos ────────────────────────────────────────────────────


_ya = {}


def dibujo(n):
    if not _ya:
        _ya["huella"] = hashlib.md5(Path(__file__).read_text().split("# fin de los dibujos")[0].encode()).hexdigest()
        g = json.loads(GUARDA.read_text()) if GUARDA.exists() else {}
        _ya.update(g if g.get("huella") == _ya["huella"] else {})
    if n not in _ya:
        _ya[n] = _calcula(n)
        GUARDA.write_text(json.dumps(_ya))
    return _ya[n]


def _malla(n, color=None):
    def hace():
        k, capas = dibujo(n)
        q = Pieza()
        for i, (t, piso, polis) in enumerate(capas):
            c = color or (PIEL if not i else t)
            y = -GRUESO / 2 - .85 * piso
            q.lamina(polis, y, GRUESO / 2 if not piso else y + .5, cartulina(c), _canto(c), fino=5 if not piso else 6)
            if piso:
                q.lamina(polis, -y - .5, -y, cartulina(c), _canto(c), fino=6)
        x = np.vstack([np.array(p) for p in capas[0][2]])
        x = x[x[:, 1] < .5][:, 0] if n in PERSONAS and n != "salto" else np.array([-5., 5.])
        return q.malla(n, k * .00045, _comba((n, 1), .8)), (x.min() * k, x.max() * k)
    return _hecha(("v003", n, color), hace)


def modelo(n, en=(0, 0, 0), gira=0, alto=.045, pie="pestaña", color=None):
    """Uno de los cuatro, de pie. Como `persona`: su lámina es `G.figura(p)`, así que valen `levanta` y `trota`."""
    me, (x0, x1) = _malla(n, color)
    p = vacio(n, en, gira)
    o = obj("figura", me, None, (0, 0, .0001), (-.6, 0, 0))
    o.scale = (alto / .045,) * 3
    cuelga(p, o)
    if pie:
        q = obj("pie", _pie(pie, x0, x1, color or {"fable": NARANJA}.get(n, KRAFT)))
        q.scale = o.scale
        cuelga(p, q)
    p["alto"] = dibujo(n)[0] * alto
    return p


def cosa(n, en=(0, 0, 0), alto=.014):
    """Una herramienta recortada, con su origen en el centro."""
    p = vacio(n, en)
    o = obj("figura", _malla(n)[0], None, (0, 0, -.5 * alto))
    o.scale = (alto / (64 * .00045),) * 3
    return cuelga(p, o)


# tokens, birretes, billetes ────────────────────────────────────────────
def _token(r=.0046, color=FICHA):
    """Un token: disco de cartulina gruesa con su aro en relieve. Tumbado, centrado en su base."""
    def hace():
        q, claro = Pieza("suelo"), G._mezcla(color, "#FFB030", .28)
        disco = lambda R, n=40: [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]
        q.lamina([disco(10)], -2.0, 0, cartulina(color, .07), cartulina(claro, .05), bisel=.25)
        q.lamina([disco(8.2), disco(6.6)[::-1]], -2.5, -2.0, cartulina(claro, .05), cartulina(claro, .05), bisel=.12, espalda=False)
        q.lamina([disco(3)], -2.5, -2.0, cartulina(claro, .05), cartulina(claro, .05), bisel=.12, espalda=False)
        return q.malla("token", r / 10)
    return _hecha(("token", r, color), hace)


GORDO = .25  # el grueso de un token, en radios


def token(en=(0, 0, 0), gira=(0, 0, 0), r=.0046, color=FICHA):
    return obj("token", _token(r, color), None, en, gira)


def montones(xy, n, r=.0046, t=None, cada=.03, cae=.010, semilla=1, z0=0.0):
    """Una torre de `n` tokens. Con `t`, van cayendo uno encima de otro desde ese segundo, cada `cada`."""
    a, p = random.Random(semilla), vacio("torre", (*xy, z0))
    for i in range(n):
        o = token((a.uniform(-.1, .1) * r, a.uniform(-.1, .1) * r, i * r * GORDO * 1.04), (0, 0, a.uniform(0, 360)), r)
        o.parent = p
        u = None if t is None else t + i * cada
        if u is not None and u > -.12:
            x, y, z = o.location
            clave(o, u, location=(x, y, z + cae))
            clave(o, u + .12, location=(x, y, z))
            ritmo(o, "QUAD", "EASE_IN")
            if u > 0:
                clave(o, 0, hide_render=True)
                clave(o, u, hide_render=False)
    return p


def birrete(en=(0, 0, 0), k=.0145):
    """El gorro suelto, con volumen, para lanzarlo al aire. `k`: el lado."""
    p = vacio("birrete", en)
    ne = cartulina("#4A403A")
    c = caja("tapa", (k, k, .0004), ne, (0, 0, .0036 * k / .0145), (0, 0, 45), r=.0001)
    b = obj("copa", G._torno("copa%.4f" % k, [(k * .30, 0), (k * .33, 0), (k * .33, k * .25), (k * .30, k * .25)], ne, 28))
    h = G.hilo([(0, 0, k * .28), (k * .3, 0, k * .285), (k * .60, 0, k * .27), (k * .64, 0, k * .02)], .0005, NARANJA, 0, nombre="borla")
    return cuelga(p, c, b, h)


def _billete(color="#DDE0C4"):
    """Un billete sin letras: marco, óvalo y dos esquinas."""
    def hace():
        q = Pieza()
        q.lamina([[(-21, 1), (21, 1), (21, 21), (-21, 21)]], -.25, .25, cartulina(color, .06), _canto(color), bisel=.08, fino=5)
        t = cartulina(NARANJA, .04)
        for s in (-1, 1):  # impreso por las dos caras
            y = -.25 if s < 0 else .34
            q.tinta([c.tolist() for c in contornos(quita(losa(0, 11, 39, 17.4, 1), losa(0, 11, 37.4, 15.8, .8)), (-22, 0, 22, 22), .3, .03)], y, t)
            q.tinta([c.tolist() for g in (aro(0, 11, 5, .8), ovalo(0, 11, 2.4), ovalo(-14, 11, 2), ovalo(14, 11, 2)) for c in contornos(g, (-20, 2, 20, 20), .25, .03)], y, t)
        return q.malla("billete", .00055, lambda v: G._abarquilla(v, .004))
    return _hecha(("billete", color), hace)


# láminas con hueco ─────────────────────────────────────────────────────
def lamina_hueca(n, en=(0, 0, 0), alto=.12, color=CREMA, ancho=250, arriba=200, abajo=90, centro=55, grueso=1.4):
    """Una hoja enorme con la silueta de `n` recortada. `en`: el centro del hueco. Se ve lo de detrás a través de la persona."""
    def hace():
        f = pon(silueta(n), 0, 0)
        X0 = ancho / 2
        g = quita(losa(0, (arriba - abajo) / 2 + centro, ancho, arriba + abajo, 1), f)
        q = Pieza()
        q.lamina([c.tolist() for c in contornos(g, (-X0 - 4, centro - abajo - 4, X0 + 4, centro + arriba + 4), .8, .06)], -grueso / 2, grueso / 2, cartulina(color, .02), cartulina(G._mezcla(color, HUESO, .25), .02), bisel=.2, fino=16)
        return q.malla("hoja", .001, lambda v: v - np.array([0, 0, centro]))
    o = obj("hoja", _hecha(("hueca", n, color, centro), hace), None, en)
    o.scale = (alto / .1,) * 3
    return o
