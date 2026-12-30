"""Mil clientes a tamaño real: gente de lejos y sin cara, la caja roja que es «tu producto», el jamón, el farol, el biombo de papel y la tienda japonesa. Todo en metros.

  gente(v, en, gira)     una persona (10 maneras de ir vestida, mira a +y). Comparten malla: mil cuestan lo que diez
  sentada(...)           alguien sentado en una silla
  regalo(lado)           la caja roja con su lazo
  jamon(alto)            un jamón colgado de su cuerda, con el corte a la vista (el origen, en la punta de abajo)
  tienda(abre)           la tienda japonesa: tejado de tejas, cortinilla roja, faroles y dos puertas correderas de papel
"""
import numpy as np

from piezas import archivo as A, laton as Z
from piezas.archivo import Pieza, lin, pinta, obra, suave
from piezas.laton import _una, _grafo
from piezas.munecos import padre, pega
from taller import *

ROJO = "#B8231A"
PIEL = "#A97C5C"
TELAS = ("#1D1A18", "#2B2723", "#3D362E", "#22272E", "#4C433A", "#5E5446", "#2F2A33", "#181716", "#6E6150", "#34383A")


# ── gente ──────────────────────────────────────────────────────────────
def tela():
    return _una("tela", lambda nombre: pinta(nombre, None, .88))


def tubo(p, a, b, r0, r1, m, tinte, n=12, estira=1.0):
    """Un cilindro que va de `a` a `b`."""
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat("Z", "Y")
    L = (b - a).length
    V = [a + q @ Vector((r * math.cos(t), r * estira * math.sin(t), z)) for r, z in ((r0 * .6, -r0 * .35), (r0, 0), (r1, L), (r1 * .6, L + r1 * .35)) for t in [2 * math.pi * i / n for i in range(n)]]
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))]
    p.mete([v[:] for v in V], F, m, tinte, True)


def _cabeza(p, m, z=0, pelo="#15100C", largo=False, gorro=None, n=18):
    p.torno([(.05, 1.44 + z), (.047, 1.60 + z)], (0, 0, 0), m, lin(PIEL), n=n)
    p.torno([(.01, 1.535 + z), (.052, 1.55 + z), (.074, 1.60 + z), (.078, 1.65 + z), (.070, 1.70 + z), (.043, 1.735 + z), (.01, 1.75 + z)], (0, .006, 0), m, lin(PIEL), n=n, estira=(.92, 1.08))
    b = 1.40 if largo else 1.565
    p.torno([(.01, b + z), (.060, b + .012 + z), (.080, 1.60 + z), (.087, 1.66 + z), (.080, 1.715 + z), (.052, 1.757 + z), (.01, 1.772 + z)], (0, -.020, 0), m, lin(pelo), n=n, estira=(.95, 1.05))
    if gorro:
        p.torno([(.01, 1.690 + z), (.150, 1.693 + z), (.155, 1.704 + z), (.097, 1.713 + z), (.090, 1.79 + z), (.062, 1.812 + z), (.01, 1.803 + z)], (0, -.004, 0), m, lin(gorro), n=n)


def malla(v, bolsa=False, rojo=False):
    """La persona número v (0 a 9), de 1,75."""
    nom = f"gente{v}{bolsa}{rojo}"
    if nom in D.meshes:
        return D.meshes[nom]
    p, m, z = Pieza(nom), tela(), random.Random(v * 7 + 3)
    co = lin(ROJO, 1.15) if rojo else lin(TELAS[v % 10], 1.0)
    osc = lin("#141210")
    falda = v in (1, 4, 7) or rojo
    corto = v in (2, 5, 8)  # chaqueta corta y pantalón
    w = {3: 1.10, 6: .93, 9: 1.18}.get(v, 1.0)
    bajo = .82 if corto else (.34 if falda else .46)
    vuelo = .255 if falda else .212
    perfil = [(.03, bajo - .01), (vuelo if not corto else .185, bajo)] + ([] if corto else [(.5 * (vuelo + .178), .78)]) + [(.174, 1.02), (.172, 1.12), (.196, 1.30), (.200, 1.39), (.158, 1.452), (.085, 1.49), (.058, 1.515), (.02, 1.52)]
    p.torno([(r * w, h) for r, h in perfil], (0, 0, 0), m, co, n=22, estira=(1, .64))
    for s in (-1, 1):
        k = z.uniform(-.05, .05) * s
        tubo(p, (s * .185 * w, 0, 1.40), (s * .235 * w, .02 + k, 1.12), .056, .050, m, co)
        tubo(p, (s * .235 * w, .02 + k, 1.12), (s * .235 * w, .075 + k * 1.6, .86), .048, .038, m, co)
        tubo(p, (s * .235 * w, .078 + k * 1.6, .85), (s * .232 * w, .085 + k * 1.6, .77), .034, .026, m, lin(PIEL), n=8)
        d = .035 * s * (1 if v % 2 else -1)
        tubo(p, (s * .088, 0, .88), (s * .092, d, .07), .078 if corto else .066, .048, m, lin("#26231F") if corto else osc)
        p.caja((.085, .26, .065), (s * .094, d + .045, 0), m, osc, r=.02)
    _cabeza(p, m, 0, ("#15100C", "#1E1510", "#4A453F", "#0F0C0A")[v % 4], largo=v in (1, 4), gorro={3: "#2A241D", 8: "#5A4C3A"}.get(v), n=18)
    if v == 7:  # moño
        p.torno([(.005, -.035), (.032, -.02), (.038, 0), (.030, .024), (.005, .036)], (0, -.085, 1.735), m, lin("#15100C"), n=12)
    if bolsa:  # la compra, bien roja
        p.caja((.13, .36, .38), (.30, .10, .36), m, lin(ROJO, 1.5), r=.012)
        for y in (.0, .20):
            tubo(p, (.30, y, .73), (.265, .085, .80), .007, .007, m, lin("#E9DCC4"), n=6)
    return p.malla(55)


def gente(v, en=(0, 0, 0), gira=0, alto=None, bolsa=False, rojo=False, p=None):
    v %= 10
    o = obj("gente", malla(v, bolsa, rojo), None, en, (0, 0, gira))
    a = alto or (1.75, 1.66, 1.78, 1.80, 1.62, 1.72, 1.84, 1.60, 1.70, 1.76)[v]
    o.scale = (a / 1.75,) * 3
    if p:
        o.parent = p
    return o


def sentada(en=(0, 0, 0), gira=0, color="#1D1A18", v=0, silla=True):
    """Alguien sentado, mira a +y. El origen, en el suelo bajo su asiento."""
    p, m, co = Pieza("sentada"), tela(), lin(color, 1.1 if color == ROJO else 1)
    z = -.44
    p.torno([(.03, .47), (.19, .48), (.195, .56), (.175, .68), (.180, .80), (.200, .92), (.200, .98), (.158, 1.02), (.085, 1.055), (.058, 1.08), (.02, 1.085)], (0, 0, 0), m, co, n=26, estira=(1, .66))
    _cabeza(p, m, z, "#15100C", largo=v == 1, n=26)
    for s in (-1, 1):
        tubo(p, (s * .10, .02, .55), (s * .115, .43, .565), .092, .066, m, co, 18)
        tubo(p, (s * .115, .44, .55), (s * .115, .47, .09), .058, .044, m, lin("#191613"), 16)
        p.caja((.09, .27, .07), (s * .115, .52, 0), m, lin("#0F0D0C"), r=.02)
        tubo(p, (s * .190, .0, .95), (s * .235, .06, .70), .056, .050, m, co, 16)
        tubo(p, (s * .235, .06, .70), (s * .12, .30, .67), .048, .038, m, co, 16)
        tubo(p, (s * .12, .30, .67), (s * .085, .37, .665), .034, .026, m, lin(PIEL), 10)
    e = padre("sentada", en, gira)
    pega(e, obj("sentada", p.malla(50), None))
    if silla:
        q, w = Pieza("silla"), madera()
        q.caja((.46, .46, .05), (0, .02, .42), w, r=.012)
        for a in (-.2, .2):
            for b in (-.18, .22):
                q.caja((.045, .045, .42), (a, b, 0), w, r=.006)
            q.caja((.045, .045, .56), (a, -.20, .46), w, r=.006, gira=(5, 0, 0))
        for h in (.62, .78, .92):
            q.caja((.42, .025, .07), (0, -.21 - (h - .46) * .09, h), w, r=.006)
        pega(e, obj("silla", q.malla(), None))
    return e


def madera():
    return _una("madera-oscura", lambda nombre: obra(nombre, "smoked_walnut_veneer", 1.4, .5, .8, (.3, .55), .002))


# ── la caja roja: tu producto ──────────────────────────────────────────
def regalo(lado=.5, en=(0, 0, 0), gira=0):
    p = Pieza("regalo")
    r = _una("rojo", lambda nombre: liso(ROJO, .42, relieve=.12, grano=60, mancha=.10, barniz=.15, nombre=nombre))
    c = _una("cinta", lambda nombre: liso("#E8D9BC", .38, nombre=nombre))
    p.caja((.94, .94, .78), (0, 0, 0), r, r=.02)
    p.caja((1.0, 1.0, .20), (0, 0, .76), r, r=.025)
    for a, b in ((1.012, .13), (.13, 1.012)):
        p.caja((a - .055, b - (.055 if b > .5 else 0), .77), (0, 0, .002), c, r=.004)
        p.caja((a, b, .205), (0, 0, .759), c, r=.004)
    n = 26
    for k in range(4):  # las lazadas
        g, w = math.radians(45 + 90 * k), .065
        V = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            x, h = .19 * (1 - math.cos(t)), .965 + .015 + .13 * math.sin(t) * (.35 + .65 * (1 - math.cos(t)) / 2) + .09 * (1 - math.cos(t)) / 2
            for e in (-1, 1):
                y = e * w * (.35 + .65 * (1 - math.cos(t)) / 2)
                V.append((x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), h))
        p.mete(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c, suave=True)
    p.torno([(.01, .95), (.055, .965), (.065, 1.0), (.05, 1.035), (.01, 1.045)], (0, 0, 0), c, n=16)
    e = padre("regalo", en, gira)
    pega(e, obj("regalo", p.malla(40), None))
    e.scale = (lado,) * 3
    return e


# ── el jamón ───────────────────────────────────────────────────────────
def _mat_jamon(nombre="jamon"):
    """Corteza curada, con el corte delante: carne roja con sus vetas y su borde de tocino. La pezuña, negra."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("TexCoord", sale=3)
    x, y, z = pon("SeparateXYZ", o).node.outputs
    n = pon("TexNoise", o, Scale=9, Detail=5, Roughness=.6)
    f = pon("TexNoise", o, Scale=60, Detail=4, Roughness=.7)
    a = cuenta("DIVIDE", x, .108)
    b = cuenta("DIVIDE", cuenta("SUBTRACT", z, .27), .185)
    d = cuenta("SQRT", cuenta("ADD", cuenta("MULTIPLY", a, a), cuenta("MULTIPLY", b, b)))
    d = cuenta("ADD", d, tramo(n, .3, .7, -.07, .07))
    delante = cuenta("LESS_THAN", y, -.01)
    dentro = cuenta("MULTIPLY", tramo(d, .84, .80), delante)
    grasa = cuenta("MULTIPLY", tramo(d, 1.04, 1.0), delante)
    veta = pon("TexNoise", pon("VectorMath", o, (26, 26, 7), aj=dict(operation="MULTIPLY")), Scale=1, Detail=3, Distortion=.8)
    carne = tinte(tramo(veta, .54, .62), rgb("#8E1712"), rgb("#D98B78"))
    corteza = tinte(tramo(n, .32, .68), rgb("#6B3A17"), rgb("#B9792F"))
    corteza = tinte(tramo(f, .45, .7, 0, .35), corteza, rgb("#3E2110"))
    c = tinte(grasa, corteza, rgb("#EBD3A6"))
    c = tinte(dentro, c, carne)
    c = tinte(tramo(z, .775, .785), c, rgb("#0E0B0A"))
    return final(Base_Color=c, Roughness=tramo(f, .3, .7, .30, .52), Normal=pon("Bump", Strength=.35, Distance=.004, Height=cuenta("ADD", n, cuenta("MULTIPLY", f, .3))))


def _malla_jamon():
    if "jamon" in D.meshes:
        return D.meshes["jamon"]
    S = [(0, .012, 0), (.012, .060, 0), (.04, .098, .002), (.10, .134, .004), (.17, .152, .006), (.24, .156, .006), (.31, .146, .004), (.38, .122, 0), (.45, .092, -.006), (.52, .066, -.012), (.59, .049, -.014), (.66, .040, -.012), (.72, .037, -.008), (.755, .043, -.004), (.78, .040, 0), (.80, .038, .004), (.84, .036, .010), (.862, .024, .014), (.866, .004, .014)]
    n, V = 40, []
    for z, r, cx in S:
        for i in range(n):
            t = 2 * math.pi * i / n
            y = .74 * r * math.sin(t)
            if y < 0:  # el corte es más plano
                y *= .86
            V.append((cx + r * math.cos(t), y, z))
    p = Pieza("jamon")
    p.mete(V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(S) - 1) for i in range(n)], _una("jamon", _mat_jamon), suave=True)
    me = p.malla(70)
    return me


def jamon(alto=.86, en=(0, 0, 0), gira=0, cuerda=2.0, p=None):
    """Cuelga: `en` es donde está atada la cuerda, y de ahí baja `cuerda` metros hasta la pezuña. Así se columpia girando el padre."""
    k = alto / .866
    e = padre("jamon", en, gira)
    o = obj("jamon", _malla_jamon(), None, (0, 0, -cuerda - alto))
    o.scale = (k,) * 3
    q = Pieza("cuerda")
    c = _una("canamo", lambda nombre: liso("#B99A66", .9, relieve=.5, grano=300, nombre=nombre))
    r = .006 * max(1, k * .8)
    q.torno([(r, -cuerda - .10 * k), (r, 0)], (0, 0, 0), c, n=8)
    q.torno([(.040 * k, -cuerda - .175 * k), (.048 * k, -cuerda - .165 * k), (.048 * k, -cuerda - .150 * k), (.040 * k, -cuerda - .140 * k)], (0, 0, 0), c, n=16)
    pega(e, o, obj("cuerda", q.malla(), None))
    if p:
        e.parent = p
    return e


def mece(e, c, grados=2.5, fase=0.0, vel=2.2, eje=1):
    for n in range(-1, round(c.dura * FPS) + 3, 3):
        t = n / FPS
        r = [e.rotation_euler.x, e.rotation_euler.y, e.rotation_euler.z]
        r[eje] = math.radians(grados) * math.sin(vel * t + fase)
        clave(e, t, rotation_euler=r)
    return e


# ── Japón ──────────────────────────────────────────────────────────────
def papel_luz(nombre="papel-luz", color="#FFDDAA", fuerza=.62):
    """Papel de arroz con luz detrás: fibras, manchas y más vivo por el centro."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("NewGeometry")
    n = pon("TexNoise", o, Scale=1.1, Detail=3)
    f = pon("TexNoise", pon("VectorMath", o, (60, 60, 9), aj=dict(operation="MULTIPLY")), Scale=1, Detail=4)
    z = pon("SeparateXYZ", o).node.outputs[2]
    s = cuenta("MULTIPLY", cuenta("MULTIPLY", tramo(n, .3, .7, .55, 1.05), tramo(f, .3, .7, .88, 1.04)), cuenta("MULTIPLY", tramo(z, 0, 1.4, .55, 1), fuerza))
    return final(Base_Color=rgb("#D8C6A4"), Roughness=.9, Emission_Color=rgb(color), Emission_Strength=s)


def laca():
    return _una("laca", lambda nombre: obra(nombre, "smoked_walnut_veneer", 1.6, .34, .7, (.22, .45), .0015))


def biombo(p, w, h, x=0, y=0, z=0, nx=3, nz=6, zocalo=.0, g=.035, papel_=None):
    """Una hoja de papel y listones, de cara a −y, con el centro de su base en (x, y, z). Se mete en la pieza `p`."""
    a, b = laca(), papel_ or _una("papel-luz", papel_luz)
    p.caja((w - .04, .006, h - .04), (x, y + .012, z + .02), b)
    for s in (-1, 1):
        p.caja((.06, g + .012, h), (x + s * (w / 2 - .03), y, z), a, r=.004)
    for q in (0, h - .07):
        p.caja((w, g + .012, .07), (x, y, z + q), a, r=.004)
    if zocalo:
        p.caja((w - .1, g, zocalo), (x, y, z + .05), a, r=.004)
    for i in range(1, nx):
        p.caja((.016, g * .8, h - .1 - zocalo), (x - w / 2 + w * i / nx, y - .004, z + .05 + zocalo), a)
    for j in range(1, nz):
        p.caja((w - .1, g * .8, .016), (x, y - .004, z + zocalo + (h - zocalo) * j / nz), a)


def farol(en=(0, 0, 0), k=1.0, p=None):
    """Un farol de papel rojo, con sus varillas y sus dos tapas negras. `en`: de dónde cuelga."""
    if "farol" not in D.meshes:
        q = Pieza("farol")
        r = _una("farol-rojo", lambda nombre: pinta(nombre, brilla="#D5291B", fuerza=1.5, borde=.35))
        n = 15
        S = []
        for i in range(n):
            t = i / (n - 1)
            a = .10 + .115 * math.sin(math.pi * t) ** .55
            S += [(a, -.62 + .44 * t), (a - .010, -.62 + .44 * (t + .5 / n))]
        q.torno(S, (0, 0, 0), r, n=26)
        for h0, h1 in ((-.66, -.615), (-.175, -.13)):
            q.torno([(.10, h0), (.115, h0 + .008), (.115, h1 - .008), (.10, h1)], (0, 0, 0), laca(), n=26)
        q.torno([(.006, -.135), (.006, 0)], (0, 0, 0), laca(), n=6)
        q.malla(35)
    o = obj("farol", D.meshes["farol"], None, en)
    o.scale = (k,) * 3
    if p:
        o.parent = p
    return o


def tienda(abre=None, luz_=1.0, c=None, dentro=3):
    """Tres metros sesenta de fachada, de cara a −y. `abre`: el segundo en que se corren las puertas (None, ya abiertas)."""
    e, p, w = padre("tienda"), Pieza("tienda"), laca()
    W, H = 1.8, 2.30
    for x in (-W, -.92, .92, W):
        p.caja((.13, .13, H + .3), (x, 0, 0), w, r=.012)
    for x in (-W, W):
        p.caja((.13, .13, H + .3), (x, 1.7, 0), w, r=.012)
        p.caja((.04, 1.6, H), (x, .85, 0), w, (.8, .8, .8))
    p.caja((2 * W + .35, .17, .16), (0, -.01, H), w, r=.015)
    p.caja((2 * W + .55, .15, .13), (0, -.03, H + .30), w, r=.015)
    p.caja((2 * W + .2, 1.9, .12), (0, .80, 0), w, (.9, .9, .9), r=.01)
    for s in (-1, 1):
        biombo(p, .78, H - .14, s * 1.36, 0, .13, 3, 6, .55)
    for i in range(7):
        x = -W + (i + .5) * 2 * W / 7
        biombo(p, 2 * W / 7 - .02, .15, x, -.0, H + .155, 3, 1)
    biombo(p, 2 * W - .1, H, 0, 1.62, .12, 8, 5, 0, papel_=_una("papel-fondo", papel_luz, color="#FFDDA6", fuerza=1.1 * luz_))
    p.caja((1.9, .45, .86), (0, 1.15, .12), w, (1.3, 1.3, 1.3), r=.015)
    # el tejado
    teja = _una("teja", lambda nombre: obra(nombre, "roof_slates_02", 1.2, .55, .3, (.4, .7), .004))
    for s, g in ((1, 27), (-1, -27)):
        yc = .82 - s * .98
        p.caja((2 * W + 1.1, 2.18, .07), (0, yc, H + .92), teja, r=.01, gira=(g, 0, 0))
        for i in range(24):
            x = -W - .5 + (i + .5) * (2 * W + 1.0) / 24
            p.torno([(.048, -1.12), (.048, 1.09)], (x, yc, H + .99), teja, n=10, gira=(g - 90, 0, 0))
        p.caja((2 * W + 1.1, .10, .12), (0, .82 - s * 1.95, H + .40), w, r=.012)
    p.caja((2 * W + 1.2, .26, .24), (0, .82, H + 1.38), teja, r=.05)
    pega(e, obj("tienda", p.malla(35), None))
    # la cortinilla roja, en cuatro paños
    tr = _una("cortinilla", lambda nombre: liso(ROJO, .85, relieve=.4, grano=500, mancha=.12, nombre=nombre))
    nor = Pieza("pano")
    n, m = 10, 8
    V = [(-.215 + .43 * i / n, .030 * math.sin(i * 1.15) * (j / m), -.62 * j / m) for j in range(m + 1) for i in range(n + 1)]
    nor.mete(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], tr, suave=True)
    mp = nor.malla(80)
    for i in range(4):
        q = padre("pano", (-.66 + .44 * i, -.11, H + .02))
        pega(q, obj("pano", mp, None))
        if c:
            mece(q, c, 5, i * .9, 3.1, 0)
        q.parent = e
    for s in (-1, 1):
        f = farol((s * 1.36, -.42, H + .32), 1.15, e)
    for i in range(dentro):
        j = jamon(.80, (-.58 + .58 * i, .62, H + .2), (i - 1) * 12, .36, e)
        if c:
            mece(j, c, 1.5, i * 1.3, 2)
    # las puertas
    for s in (-1, 1):
        d = Pieza("corredera")
        biombo(d, .90, H - .14, 0, 0, 0, 4, 7, .40)
        o = obj("corredera", d.malla(35), None, (s * .45, .10 + .05 * (s > 0), .13))
        o.parent = e
        if abre is None:
            o.location.x = s * 1.34
        else:
            for k in range(0, round((c.dura + .1) * FPS)):
                t = k / FPS
                clave(o, t, location=(s * (.45 + .89 * suave(abre, abre + .42, t) + .0005 * t), o.location.y, .13))
            ritmo(o, "LINEAR")
    l = foco((0, .55, 1.9), (0, -2.6, .3), 95 * luz_, 1.4, 3500, alto=.7, nombre="dentro")
    l.visible_camera = l.visible_glossy = False
    l.parent = e
    if abre is not None:
        for t, k in ((0, 8), (abre, 8), (abre + .42, 130 * luz_)):
            l.data.energy = k
            l.data.keyframe_insert("energy", frame=1 + t * FPS)
    for s in (-1, 1):
        q = foco((s * 1.36, -.62, H - .02), (s * 1.0, -1.0, 0), 9 * luz_, .22, 2400, nombre="lumbre")
        q.visible_camera = False
        q.parent = e
    return e


# ── sembrar gente ──────────────────────────────────────────────────────
def siembra(x0, x1, y0, y1, paso, semilla=1, lejos=(), n=99999):
    """Puntos en cuadrícula, movidos cada uno un poco, como una multitud de pie. `lejos`: [(x, y, radio)] donde no hay nadie."""
    z, q = random.Random(semilla), []
    y, f = y0, 0
    while y < y1:
        x = x0 + (paso / 2 if f % 2 else 0)
        while x < x1:
            X, Y = x + z.uniform(-.2, .2) * paso, y + z.uniform(-.22, .22) * paso
            if all((X - a) ** 2 + (Y - b) ** 2 > r * r for a, b, r in lejos):
                q.append((X, Y, z.randrange(10), z.gauss(0, 9)))
            x += paso
        y += paso * .9
        f += 1
    return q[:n]


def sin_sorteo():
    """Lo que brilla se ve pero no se sortea como lámpara: con miles de luces pequeñas, la foto tarda la mitad y no hace grano."""
    for m in D.materials:
        m.cycles.emission_sampling = "NONE"
