"""El coloso: un bot de piedra de nueve metros sentado en su trono, con seis huecos en el pecho para sus seis piezas. Mira a −y. Metros de verdad.

  coloso(en, piezas=6, …)   lo construye y devuelve sus grupos: trono, piernas, torso, brazo1, brazo2, cabeza, tapa; y luz de cada pieza, ojos y boca
"""
import numpy as np

from taller import *
from piezas import archivo as Ar, cerebro as Ce, pasillos as Ps
from piezas.munecos import padre, pega

NARANJA = "#FF4E06"
LUZ = (1, .27, .035)
HUECOS = [(x, z) for z in (5.86, 5.05, 4.24) for x in (-.62, .62)]  # el centro de cada hueco del pecho
FRENTE_PECHO = -.85


def roca():
    return Ps._una("roca", lambda: Ar.obra("roca", "marble_01", 2.6, .60, .55, (.55, .9), .016))


def roca2():
    return Ps._una("roca2", lambda: Ar.obra("roca2", "marble_01", 1.9, .36, .55, (.5, .85), .016))


def bronce():
    return Ps._una("bronce-bot", lambda: liso("#6A5236", .34, 1.0, mancha=.35, grano=25))


def hueco():
    return Ps._una("hueco-bot", lambda: liso("#0C0A08", .9))


def _suave(v):
    """Pasado de .9, la cámara lava el naranja y sale rosa: se frena ahí. La luz de verdad la dan los `punto`."""
    return v if v < .9 else .9 + (v - .9) * .11


def lumbre(nombre, fuerza=0.0, base="#5A2A12", color=NARANJA, rugoso=.35):
    """Lo que se enciende: apagado es un esmalte naranja sucio."""
    m = liso(base, rugoso, mancha=.15, grano=30, nombre=nombre)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb(color), _suave(fuerza)
    m.cycles.emission_sampling = "NONE"
    return m


def prende(m, *claves):
    """La fuerza de una lumbre a lo largo del tiempo: (segundo, fuerza)."""
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in claves:
        s.default_value = _suave(v)
        s.keyframe_insert("default_value", frame=1 + t * FPS)


def punto(en, w, tam=.3, p=None, claves=()):
    """Una bombilla naranja que alumbra y no se ve."""
    l = D.lights.new("punto", "POINT")
    l.energy, l.color, l.shadow_soft_size = w, LUZ, tam
    o = D.objects.new("punto", l)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.visible_camera, o.visible_glossy = en, False, False
    if p:
        o.parent = p
    for t, v in claves:
        l.energy = v
        l.keyframe_insert("energy", frame=1 + t * FPS)
    return o


def sillar_(p, tam, en, m=None, r=.10, gira=(0, 0, 0)):
    """Un bloque con los cantos comidos, colgado de `p`."""
    o = caja("bloque", tam, m or roca(), en, gira, r=r)
    b = o.modifiers["bisel"]
    b.segments, b.harden_normals = 4, True
    for f in o.data.polygons:
        f.use_smooth = True
    pega(p, o)
    return o


def cubo(m, lado=.54):
    """Una pieza del bot: un cubo naranja con muescas en los cantos."""
    p = padre("pieza")
    o = caja("cubo", (lado,) * 3, m, (0, 0, -lado / 2), r=.05)
    o.modifiers["bisel"].segments = 4
    pega(p, o)
    for s in (-1, 1):
        for e in (-1, 1):
            pega(p, caja("muesca", (lado * .22, lado * 1.06, lado * .16), m, (e * lado * .24, 0, s * lado * .53 - lado * .08), r=.02))
    return p


def coloso(en=(0, 8, 0), piezas=0, ojos=0.0, boca="reja", con_tapa=True, cerebro=False, gira=0):
    """`piezas`: cuántas lleva ya puestas y encendidas. `ojos`: fuerza. boca: reja o abierta. cerebro: con el cerebro a la vista en vez de la tapa."""
    q = dict(todo=padre("coloso", en, gira))
    centros = dict(trono=(0, 1, 2), piernas=(0, -1.5, 2.4), torso=(0, .35, 5), brazo1=(-1.95, -.3, 4.6), brazo2=(1.95, -.3, 4.6), cabeza=(0, .3, 7.6), tapa=(0, .3, 8.6))
    g = {}
    for n, c in centros.items():
        g[n] = padre(n, c)
        g[n].parent = q["todo"]
        q[n] = g[n]
        g[n]["casa"] = [float(x) for x in c]
    C = lambda n, en_: tuple(a - b for a, b in zip(en_, centros[n]))
    b = lambda n, tam, e, m=None, r=.10, gi=(0, 0, 0): sillar_(g[n], tam, C(n, e), m, r, gi)

    def t(n, perfil, e, m=None, gi=(0, 0, 0), v=64):
        o = torno("pieza-torno", perfil, m or bronce(), C(n, e), v, gi)
        pega(g[n], o)
        return o
    R, R2, B = roca(), roca2(), bronce()
    # el trono
    b("trono", (5.6, 6.2, .5), (0, -.3, 0), R2, .06)
    b("trono", (4.9, 5.6, .5), (0, -.3, .5), R2, .06)
    b("trono", (3.4, 2.8, 1.9), (0, .6, 1.0), R2, .05)
    b("trono", (4.1, .9, 6.5), (0, 1.75, 1.0), R2, .10)
    b("trono", (4.6, 1.15, .40), (0, 1.75, 7.4), R2, .08)
    for s in (-1, 1):
        b("trono", (.80, 3.1, 2.1), (s * 1.95, -.1, 1.0), R2, .06)
        b("trono", (.95, 3.3, .45), (s * 1.95, -.15, 3.1), R2, .08)
        # las piernas
        b("piernas", (1.10, 2.7, 1.0), (s * .74, -.95, 2.9), r=.16)
        b("piernas", (1.0, 1.0, 1.85), (s * .74, -1.80, 1.5), r=.14)
        b("piernas", (1.15, 1.75, .62), (s * .74, -2.15, 1.0), r=.14)
        t("piernas", [(0, -.60), (.30, -.60), (.36, -.54), (.36, .54), (.30, .60), (0, .60)], (s * .74, -1.85, 3.40), gi=(0, 90, 0))
        # los brazos
        n = "brazo1" if s < 0 else "brazo2"
        t(n, [(max(.001, .56 * math.sin(math.pi * i / 16)), -.56 * math.cos(math.pi * i / 16)) for i in range(17)], (s * 1.80, .35, 5.95))
        b(n, (.85, .95, 1.75), (s * 1.98, .30, 4.05), r=.14)
        t(n, [(0, -.47), (.30, -.47), (.34, -.42), (.34, .42), (.30, .47), (0, .47)], (s * 1.98, .25, 4.0), gi=(0, 90, 0))
        b(n, (.80, 2.2, .72), (s * 1.98, -.85, 3.56), r=.13)
        b(n, (.95, .75, .50), (s * 1.98, -2.02, 3.56), r=.12)
        for k in (-1, 0, 1):
            b(n, (.26, .62, .28), (s * 1.98 + k * .31, -2.52, 3.50), r=.07, gi=(28, 0, 0))
    # el tronco, con sus seis huecos
    b("torso", (2.3, 1.5, .6), (0, .35, 3.4), B, .08)
    b("torso", (3.0, 1.75, 2.65), (0, .40, 3.78), r=.18)
    l = .33
    hs = [[(x - l, z - 5.05 - l), (x + l, z - 5.05 - l), (x + l, z - 5.05 + l), (x - l, z - 5.05 + l)] for x, z in HUECOS]
    pecho = recorte("pecho", [redondo(2.62, 2.55, .16), *hs], .36, R, C("torso", (0, FRENTE_PECHO + .18, 5.05)), (90, 0, 0), r=.03)
    pega(g["torso"], pecho)
    pega(g["torso"], caja("fondo-pecho", (2.3, .03, 2.3), hueco(), C("torso", (0, FRENTE_PECHO + .34, 3.9)), r=0))
    for x, z in HUECOS:
        pega(g["torso"], recorte("aro-hueco", [redondo(.80, .80, .06, 4), redondo(.67, .67, .03, 4)], .05, B, C("torso", (x, FRENTE_PECHO - .01, z)), (90, 0, 0), r=.012))
    q["cubos"], q["lumbres"], q["puntos"] = [], [], []
    for i, (x, z) in enumerate(HUECOS):
        m = lumbre(f"pieza{i}", 2.4 if i < piezas else 0)
        k = cubo(m)
        k.parent, k.location = g["torso"], C("torso", (x, FRENTE_PECHO + .12, z))
        k["casa"] = tuple(k.location)
        if i >= piezas:
            for o in k.children:
                o.hide_render = True
        q["cubos"].append(k)
        q["lumbres"].append(m)
    if piezas:
        q["puntos"].append(punto(C("torso", (0, -2.0, 5.05)), 60 * piezas, .5, g["torso"]))
    # la cabeza
    t("cabeza", [(0, 0), (.62, 0), (.66, .05), (.56, .12), (.66, .19), (.56, .26), (.66, .33), (.62, .40), (0, .40)], (0, .35, 6.38))
    b("cabeza", (2.60, 2.0, 1.80), (0, .30, 6.75), r=.26)
    pega(g["cabeza"], recorte("cara", [redondo(2.12, 1.32, .22)], .10, R2, C("cabeza", (0, -.72, 7.66)), (90, 0, 0), r=.03))
    q["ojos"] = lumbre("ojos", ojos, "#2A130A")
    for s in (-1, 1):
        t("cabeza", [(.33, 0), (.43, 0), (.45, .04), (.45, .15), (.40, .20), (.34, .18), (.33, .10)], (s * .56, -.76, 7.84), gi=(90, 0, 0))
        t("cabeza", [(0, .13), (.12, .125), (.24, .10), (.335, .04), (.335, 0), (0, 0)], (s * .56, -.76, 7.84), q["ojos"], (90, 0, 0))
        t("cabeza", [(0, -.16), (.38, -.16), (.44, -.10), (.44, .08), (.30, .14), (.24, .22), (0, .22)], (s * 1.36, .30, 7.65), gi=(0, 90 * s, 0))
        t("cabeza", [(.05, 0), (.045, 1.15), (0, 1.16)], (s * 1.46, .30, 7.95))
        t("cabeza", [(max(.001, .13 * math.sin(math.pi * i / 12)), -.13 * math.cos(math.pi * i / 12)) for i in range(13)], (s * 1.46, .30, 9.18), q["ojos"])
    q["boca"] = lumbre("boca", 0, "#120A06")
    if boca == "reja":
        pega(g["cabeza"], caja("boca", (1.24, .04, .26), q["boca"], C("cabeza", (0, -.79, 7.06)), r=.01))
        for i in range(8):
            pega(g["cabeza"], caja("reja", (.05, .08, .30), B, C("cabeza", (-.56 + .16 * i, -.80, 7.04)), r=.015))
    else:
        pega(g["cabeza"], caja("boca", (1.30, .04, .56), q["boca"], C("cabeza", (0, -.79, 6.84)), r=.02))
        pega(g["cabeza"], recorte("labio", [redondo(1.50, .74, .16), redondo(1.28, .54, .10)], .16, B, C("cabeza", (0, -.80, 7.12)), (90, 0, 0), r=.03))
    if cerebro:
        t("cabeza", [(1.02, 0), (1.12, .02), (1.14, .14), (1.06, .22), (.96, .20), (.94, .0)], (0, .30, 8.50), v=96)
        q["cerebro"] = c = Ce.cerebro(C("cabeza", (0, .30, 8.52)), 0, 1.95)
        c.parent = g["cabeza"]
        q["masa"] = lumbre("masa-gris", 0, "#8A3A14", rugoso=.28)
        for o in c["masa"].children:
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(q["masa"])
    elif con_tapa:
        b("tapa", (2.1, 1.55, .26), (0, .30, 8.50), R2, .10)
        b("tapa", (1.4, .95, .18), (0, .30, 8.74), R2, .07)
    return q


def luces(cy=8, w=1.0):
    """La luz que saca al coloso de la penumbra: de la izquierda y alta, un relleno frío y un contraluz."""
    Ps.lampara((-4.3, cy - 7.5, 9.2), (0, cy, 5.6), 1350 * w, 1.8, 4800)
    Ps.lampara((4.4, cy - 5, 3.2), (0, cy - 1, 5.2), 420 * w, 1.6, 5600)
    Ps.lampara((3.6, cy + 3.0, 11.0), (0, cy, 8.0), 800 * w, 1.4, 5200)


def globo(m, ancho=1.0, puntos=True, espejo=1):
    """Un bocadillo de mensaje, de bulto, con su pico y tres puntos."""
    w, h, r = ancho / 2, ancho * .33, ancho * .16
    c = redondo(ancho, 2 * h, r, 8)
    k = next(j for j in range(len(c)) if abs(c[j][1] + h) < 1e-6 and abs(c[(j + 1) % len(c)][1] + h) < 1e-6)
    if espejo > 0:
        med = [(-w * .62, -h), (-w * .72, -h * 1.60), (-w * .22, -h)]
    else:
        med = [(w * .22, -h), (w * .72, -h * 1.60), (w * .62, -h)]
    c = c[:k + 1] + med + c[k + 1:]
    p = padre("globo")
    pega(p, recorte("globo", [c], ancho * .20, m, gira=(90, 0, 0), r=ancho * .045))
    if puntos:
        for x in (-.24, 0, .24):
            pega(p, torno("punto-globo", [(max(.0005, ancho * .055 * math.sin(math.pi * j / 10)), -ancho * .055 * math.cos(math.pi * j / 10)) for j in range(11)], hueco(), (x * ancho, -ancho * .11, 0), 24))
    return p
