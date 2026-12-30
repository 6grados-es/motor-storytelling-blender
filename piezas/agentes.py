"""Los agentes de IA, dichos y vistos tal cual, en madera o en papel (111 y 116, 27-12-2026). Un agente es un claudito haciendo el trabajo que se dice, y «el portátil» es un portátil.

Cada vídeo hace en su escenas.py:  from piezas.agentes import *  y  mundo("madera")  o  mundo("papel")
Un solo color vivo, el naranja de Claude. Lo de atrás y la persona, sin color fuerte.
"""
import json
import math
import random
from pathlib import Path

import numpy as np
from taller import *
from piezas import atrezzo as A, v111_cuerda as V
from piezas.claudito import *
from piezas.claudito import M as MUNDO
from piezas.cuatro import sacude
from piezas.laton import _graba, _una, alambre
from piezas.munecos import padre, pega
from piezas.v111_cuerda import brazo, cabeza, marcha, rad, sentado, surge
from piezas.vbot_automata import _blando, _va, arco, bota, mueve

sen, cos = math.sin, math.cos
LOGOS = json.loads((Path(__file__).parent / "datos/logos.json").read_text())
es_papel = lambda: MUNDO["cual"] == "papel"


# ── el sitio ───────────────────────────────────────────────────────────
def escenario(hacia=(0, 0, .04), lado=-1, semilla=2, luz=1.0, estante=.50, gira=5):
    x, y, z = hacia
    if not es_papel():
        V.noche(hacia, luz=1.35 * luz, lado=lado, gira=gira, estante=estante, semilla=semilla)
        return V.cara((x, y, z + .01), .6, lado)
    from piezas.gente_papel import cartulina
    r = random.Random(semilla)
    caja("suelo", (4, 3, .002), cartulina("#2B5563", .0), (x, y + .6, -.002), r=0)
    for i, (d, h, col) in enumerate(((.34, .055, "#234754"), (.46, .110, "#1C3A45"), (.60, .175, "#152D37"))):  # colinas recortadas, cada vez más oscuras
        f = [r.uniform(0, 6) for _ in range(3)]
        p = [(u, h + .018 * sen(9 * u + f[0]) + .012 * sen(21 * u + f[1])) for u in np.linspace(-.9, .9, 120)]
        recorte("colina", [[(-.9, 0), (.9, 0)] + p[::-1]], .0014, cartulina(col, .0), (x, y + d, 0), (90, 0, 0), .0002)
    caja("pared", (5, .01, 2), cartulina("#0E2028", .0), (x, y + .95, 0), r=0)
    foco((x + lado * .40, y - .24, z + .34), (x, y, z), 7.4 * luz, .14, 4900, nombre="principal")
    foco((x - lado * .30, y + .30, z + .40), (x, y + .02, z), 3.4 * luz, .22, 6600, nombre="contra")
    foco((x - lado * .10, y - .60, z + .16), (x, y, z), 1.5 * luz, .30, 5400, nombre="relleno")
    ambiente(fuerza=.05)


# ── tú ─────────────────────────────────────────────────────────────────
def _tu_papel(en, gira, alto):
    """Tú, de cartulina doblada: cajitas, con los mismos mandos que el de madera."""
    q = V.pintada
    piel, pelo, ropa, pan, zap = q("#E8BE95"), q("#35231A"), q("#EFE6D2"), q("#3B4450"), q("#2A211C")
    p, e, h, k = padre("tu", en, gira), padre("entero"), padre("cabeza", (0, 0, .0430)), alto / .069
    p.scale = (k,) * 3
    pega(p, e), pega(e, h)
    b = lambda pa, n, tam, mat, en: pega(pa, caja(n, tam, mat, en, r=.00018))
    b(e, "torso", (.0215, .0125, .0235), ropa, (0, 0, .0185)), b(e, "cinto", (.0219, .0129, .0030), zap, (0, 0, .0172)), b(e, "cuello", (.0070, .0070, .004), piel, (0, 0, .0410))
    for s in (-1, 1):
        b(e, "solapa", (.0052, .0010, .0040), q("#FFFDF6"), (s * .0032, -.0066, .0378))
    b(h, "cara", (.0205, .0175, .0195), piel, (0, 0, .0006)), b(h, "pelo", (.0217, .0187, .0062), pelo, (0, .0004, .0166)), b(h, "nuca", (.0217, .0060, .0130), pelo, (0, .0066, .0070)), b(h, "tupe", (.0140, .0040, .0040), pelo, (.0020, -.0088, .0190))
    b(h, "barba", (.0211, .0180, .0052), pelo, (0, -.0002, .0002)), b(h, "boca", (.0060, .0006, .0012), q("#F3D9C4"), (0, -.0094, .0036))
    for s in (-1, 1):  # las gafas y los ojos
        b(h, "ojo", (.0020, .0006, .0030), zap, (s * .0050, -.0090, .0094)), b(h, "ceja", (.0052, .0007, .0010), pelo, (s * .0050, -.0090, .0144))
    for s, l in ((-1, "i"), (1, "d")):
        z, m = padre("pierna" + l, (s * .0056, 0, .0186)), padre("hombro" + l, (s * .0133, 0, .0392))
        b(z, "pierna", (.0086, .0095, .0165), pan, (0, 0, -.0165)), b(z, "zapato", (.0092, .0140, .0036), zap, (0, -.0020, -.0186))
        b(m, "manga", (.0060, .0078, .0165), ropa, (0, 0, -.0160)), b(m, "mano", (.0052, .0060, .0046), piel, (0, 0, -.0204))
        pega(p, z), pega(e, m)
        m.rotation_euler = (rad(-6), rad(-s * 8), 0)
        p["pierna" + l], p["hombro" + l] = z, m
    p["entero"], p["cabeza"], p["k"] = e, h, k
    return p


def tu(en=(0, 0, 0), gira=0, alto=.066):
    return _tu_papel(en, gira, alto) if es_papel() else V.figura("jefe", en, gira, alto)


# ── los logos y lo que va en la pantalla ───────────────────────────────
def logo(cual, mide=.020, grueso=None):
    """El logo de verdad, de pie y mirando a −y, en el material del vídeo. El origen, en su centro."""
    p, g, r = padre("logo-" + cual), grueso or (.0016 if es_papel() else .0040) * mide / .020, .00012 if es_papel() else .0004
    f = lambda n, forma, m, gr, mat, y: pega(p, recorte(n, [[(a * m, b * m) for a, b in q] for q in forma], gr, mat, (0, y, 0), (90, 0, 0), min(r, gr / 4)))
    if cual == "claude":
        f("sol", LOGOS["claude"], mide * 1.05, g, V.pintada("#D9633E"), 0)
    else:
        f("ficha", [redondo(1, 1, .24)], mide, g, V.pintada("#3E8F84" if cual == "chatgpt" else "#181818"), 0)
        f("dibujo", LOGOS[cual], mide * .68, g * .6, V.pintada("#F4ECDC"), -g * .75)
    return p


def _palo(a, b, w, g, mat):
    """Un trazo recto en el plano de la pantalla."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    o = caja("trazo", (d + w * .8, g, w), mat, r=min(w, g) * .2)
    o.location, o.rotation_euler.y = ((a[0] + b[0]) / 2 + sen(math.atan2(b[1] - a[1], b[0] - a[0])) * w / 2, 0, (a[1] + b[1]) / 2 - cos(math.atan2(b[1] - a[1], b[0] - a[0])) * w / 2), -math.atan2(b[1] - a[1], b[0] - a[0])
    return o


def icono(cual, mide, mat, g=.0010):
    """codigo </>, chat (bocadillo) o lista. De pie, centrado, mira a −y."""
    p, m = padre("icono-" + cual), mide
    if cual == "codigo":
        w = m * .17
        for q in ([(-.42, .30), (-.78, 0), (-.42, -.30)], [(.42, .30), (.78, 0), (.42, -.30)], [(.15, .42), (-.15, -.42)]):
            for a, b in zip(q, q[1:]):
                pega(p, _palo((a[0] * m, a[1] * m), (b[0] * m, b[1] * m), w, g, mat))
    elif cual == "chat":
        q = [(x * m, y * m + m * .08) for x, y in redondo(1.25, .80, .26, 6)]
        pega(p, recorte("globo", [q], g, mat, gira=(90, 0, 0), r=g * .15), recorte("rabo", [[(-.38 * m, -.28 * m), (-.05 * m, -.28 * m), (-.40 * m, -.62 * m)]], g, mat, gira=(90, 0, 0), r=g * .15))
    else:
        for i in (-1, 0, 1):
            pega(p, _palo((-.6 * m, i * .3 * m), (.6 * m, i * .3 * m), m * .13, g, mat))
    return p


def _luce(mat, cuanto):
    """El mismo material, dando un poco de luz: es una pantalla."""
    m = D.materials.get(mat.name + "-luce") or mat.copy()
    m.name = mat.name + "-luce"
    b = m.node_tree.nodes["Principled BSDF"]
    e = b.inputs["Base Color"]
    if e.is_linked:
        m.node_tree.links.new(e.links[0].from_socket, b.inputs["Emission Color"])
    else:
        b.inputs["Emission Color"].default_value = e.default_value
    b.inputs["Emission Strength"].default_value = cuanto
    return m


def portatil(en=(0, 0, 0), gira=0, ancho=.150, fondo=.092, alto=.100, cae=10, luz=1.0):
    """Un portátil del material del vídeo. p["pant"]: el centro de la pantalla (x a la derecha, z arriba, hacia −y sale): ahí se pega lo que se ve. p["pw"], p["ph"]: lo que mide."""
    p, g = padre("portatil", en, gira), .0062
    cuerpo, tecla, filo = V.nogal(), V.haya(), V.laton("laton", .6)
    pega(p, caja("base", (ancho, fondo, g), cuerpo, r=.0014), caja("canto", (ancho + .0012, fondo + .0012, .0013), filo, (0, 0, g * .4), r=.0004))
    nx, ny = 11, 4
    px, py, me = ancho * .88 / nx, fondo * .50 / ny, None
    for j in range(ny):
        for i in range(nx):
            if me is None:
                o = caja("tecla", (px * .84, py * .82, .0020), tecla, r=.0004)
                me = o.data
            else:
                o = bisel(obj("tecla", me), .0004)
            o.location, o.parent = ((i - (nx - 1) / 2) * px, fondo * .5 - .018 - (j + .5) * py, g), p
    pega(p, caja("raton", (ancho * .28, fondo * .22, .0006), tecla, (0, -fondo * .35, g), r=.0002))
    t = padre("tapa", (0, fondo / 2 - .004, g))
    t.rotation_euler.x = rad(-cae)
    pw, ph = ancho * .925, alto * .865
    pega(t, caja("tapa-m", (ancho, .0050, alto), cuerpo, (0, .0025, 0), r=.0014), caja("marco", (ancho * .955, .0014, alto * .915), filo, (0, -.0004, alto * .042), r=.0004))
    pega(t, caja("pantalla", (pw, .0012, ph), _luce(V.pintada("#F2E4C6"), .30 * luz), (0, -.0010, alto * .067), r=.0002))
    s = padre("pant", (0, -.0017, alto * .067 + ph / 2))
    pega(t, s), pega(p, t)
    f = foco((0, -.008, alto * .5), (0, -.3, alto * .1), .30 * luz, ancho * .8, 4000, alto * .7, "luz-pantalla")
    f.visible_camera = f.visible_glossy = False
    f.parent = t
    p["pant"], p["pw"], p["ph"], p["tapa"], p["fondo"], p["g"] = s, pw, ph, t, fondo, g
    return p


def app(p, activa="chat", c=None, t=None):
    """La app de Claude abierta en la pantalla: a la izquierda la lista, arriba las tres pestañas y abajo donde se escribe. Con `c` y `t`, la pestaña del código se pulsa en el segundo `t` y se queda encendida. Devuelve dónde está su centro."""
    s, w, h = p["pant"], p["pw"], p["ph"]
    pon = lambda o, x, z, y=0: (setattr(o, "parent", s), setattr(o, "location", (x, y, z)))[0] or o
    claro, medio, hondo = V.pintada("#FBF3E1"), V.pintada("#DCC8A0"), V.pintada("#6B5742")
    ca = lambda x0, x1, z0, z1, m, g=.0010, y=0, r=.0002: pon(recorte("ui", [redondo(x1 - x0, z1 - z0, min(x1 - x0, z1 - z0) * .22, 5)], g, m, gira=(90, 0, 0), r=r), (x0 + x1) / 2, (z0 + z1) / 2, y - g / 2)
    a = -w / 2 + w * .025
    ca(a, a + w * .22, -h * .46, h * .46, medio)
    l = pon(logo("claude", h * .15, .0012), a + w * .11, h * .33, -.0018)
    for i in range(4):
        ca(a + w * .03, a + w * (.19 - .03 * (i % 2)), h * (.14 - .13 * i), h * (.18 - .13 * i), hondo, .0006, -.0010, .0001)
    ca(a + w * .27, w / 2 - w * .03, -h * .42, -h * .25, claro)  # donde se escribe
    pon(torno("enviar", [(0, 0), (h * .055, 0), (h * .055, .0014), (0, .0016)], V.pintada(NARANJA), vueltas=32, gira=(90, 0, 0)), w * .41, -h * .335, -.0010)
    X, bw, bh = (w * -.115, w * .125, w * .365), w * .20, h * .22
    centro = None
    for q, x in zip(("chat", "lista", "codigo"), X):
        b = padre("pestana-" + q)
        pon(b, x, h * .31)
        on = q == "codigo"
        g = .0052 if on else .0022
        m = V.pintada(NARANJA) if on and (activa == "codigo" or t is not None) else claro
        pega(b, recorte("boton", [redondo(bw, bh, bh * .30, 8)], g, m, (0, -g / 2, 0), (90, 0, 0), .0005))
        i = icono(q, bh * .42, V.pintada("#FFF6E6") if m is not claro else hondo, .0012)
        i.location.y = -g - .0004
        pega(b, i)
        if on:
            centro = (x, h * .31, g)
            if t is not None:
                hondo_ = lambda s_: _blando((s_ - t + .05) / .06) * (1 - .45 * _blando((s_ - t - .14) / .16))
                mueve(b, c, lambda s_: (x, .0040 * hondo_(s_), h * .31))
    return centro


def en_pantalla(p, x=0, z=0, y=0):
    """Ese punto de la pantalla, en el mundo."""
    bpy.context.view_layer.update()
    return np.array(p["pant"].matrix_world @ Vector((x, y, z)))


MANO = [(7, 23.6), (7.6, 25.2), (9, 25.8), (10.4, 25.2), (11, 23.6), (11, 15.4), (12.2, 16.3), (14, 16.2), (15, 15), (16.3, 15.5), (18, 15.1), (18.8, 13.9), (20.4, 14), (21.9, 13.2), (22.4, 11.6), (22.4, 7), (20.6, 3), (20.2, 0), (9, 0), (8, 3), (3.4, 8.6), (1.9, 11.4), (2.9, 13), (4.8, 12.6), (7, 10)]


def mano(alto=.040):
    """La manita del ratón. El origen, en la punta del dedo; está de pie y mira a −y."""
    p, k, g = padre("mano"), alto / 26, .0016 if es_papel() else .0046
    q = [((x - 9) * k, (y - 25.8) * k) for x, y in MANO]
    pega(p, recorte("filo", [[(x * 1.05, y * 1.04 + .0008) for x, y in q]], g * .7, V.pintada("#2A1D15"), (0, .0006 + g * .4, 0), (90, 0, 0), .0002), recorte("mano-m", [q], g, V.pintada("#F7ECD6"), (0, 0, 0), (90, 0, 0), .0002 if es_papel() else .0008))
    for x in (11.2, 15, 18.8):
        pega(p, caja("dedo", (.7 * k, .0006, 5 * k), V.pintada("#2A1D15"), ((x - 9) * k, -g / 2 - .0001, (5 - 25.8) * k), r=0))
    return p


def signo(alto=.018, mat=None):
    """Una interrogación gorda. El origen, abajo."""
    p, r, m = padre("signo"), alto * .085, mat or V.pintada(NARANJA)
    q = [(alto * .24 * cos(a), 0, alto * .74 + alto * .24 * sen(a)) for a in np.linspace(math.pi * .95, -math.pi * .30, 22)] + [(alto * .02, 0, alto * .40), (0, 0, alto * .28)]
    pega(p, alambre("gancho", q, r, m), A.bola("punto", r * 1.35, m, (0, 0, r * 1.3)))
    return p


def globo(color, ancho, dentro, lado=1):
    """Un bocadillo de pie: el origen, la punta del rabito. dentro: pregunta, renglones o lio."""
    p, h = V.bocadillo(color, ancho, False, lado), ancho * .66
    z0, m = ancho * .17, V.pintada("#FFF6E6" if color == NARANJA else "#3A2A1E")
    if dentro == "pregunta":
        s = signo(h * .72, m)
        s.location = (0, -.0030, z0 + h * .14)
        pega(p, s)
    elif dentro == "renglones":
        for i, w in enumerate((.62, .50, .34)):
            pega(p, caja("renglon", (ancho * w, .0010, h * .09), m, (-ancho * (.62 - w) / 2, -.0026, z0 + h * (.68 - .22 * i)), r=.0002))
    else:
        r = random.Random(4)
        q = [(ancho * .30 * sen(2.3 * u + 1) * (1 - .1 * sen(7 * u)), -.0030 - .0006 * sen(5 * u), z0 + h * .5 + h * .31 * sen(3.7 * u + .4)) for u in np.linspace(0, 11, 150)]
        pega(p, alambre("lio", q, ancho * .017, m))
    return p


def carga(que, i=0):
    """Lo que llevan encima de la cabeza. El origen, abajo en el centro."""
    p = padre("carga")
    if que == "sobre":
        o = obj("sobre", V.malla_sobre())
        o.rotation_euler, o.location = (rad(80), 0, 0), (0, 0, .0125)
        pega(p, o)
    elif que == "papel":
        for j in range(5):
            o = V.papelito(.036, .028, (i + j) % 4)
            o.location, o.rotation_euler.z = (0, 0, .0006 + .0011 * j), rad(5 * (j - 2) + 8 * i)
            pega(p, o)
    elif que == "sello":
        s = V.sello(1.5)
        pega(p, s)
    else:  # caja
        pega(p, caja("paquete", (.030, .022, .017), V.haya(), r=.0008), caja("cinta", (.0060, .0224, .0174), V.nogal(), r=.0002))
    return p


def lleva(o, c, que, i=0, v=10):
    """Los dos brazos arriba y la carga encima, dando botes."""
    for l in "id":
        brazo(o, c, l, lambda t: (166 + 4 * sen(v * t + i), 4))
    h = carga(que, i)
    h.parent = o["entero"]
    mueve(h, c, lambda t: (0, 0, .0418 + .0012 * abs(sen(v * t + i))), lambda t: (2 * sen(v * t + i), 3 * sen(v * .5 * t + i), 6 * sen(3 * t + i)))
    return h


def saluda(o, c, t0, v=13, i=0):
    """Brazos arriba, saludando, desde t0."""
    for l, e in (("i", 0), ("d", 1.3)):
        brazo(o, c, l, lambda t, e=e: (8 + (138 + 16 * sen(v * t + i + e)) * _blando((t - t0) / .18), 8 + 16 * _blando((t - t0) / .18)))


def sale(o, c, desde, hasta, t0, dura=.34, alto=.030, gira=0, fin=1.0, mas=None):
    """Sale de la pantalla: crece mientras salta de `desde` a `hasta` y rebota al caer. `mas(t)` → (metros, grados): lo que hace el cuerpo después, sumado al rebote."""
    f, k = arco(desde, hasta, t0, t0 + dura, alto), o["k"]
    pisa = lambda t: math.exp(-9 * max(0, t - t0 - dura)) * sen(26 * max(0, t - t0 - dura))
    mueve(o, c, lambda t: f(t) + (0, 0, .004 * abs(sen(7.5 * (t - t0 - dura))) * (t > t0 + dura) * fin), lambda t: (0, 0, gira(t) if callable(gira) else gira))
    bota_ = lambda t: (-14 * sen(math.pi * min(1, max(0, (t - t0) / dura))) + 9 * pisa(t), 4 * sen(8 * t + hasta[0] * 90), 0)
    if mas:
        mueve(o["entero"], c, lambda t: mas(t)[0], lambda t: np.array(bota_(t), float) + mas(t)[1])
    else:
        mueve(o["entero"], c, None, bota_)
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    _graba(o, -1 / FPS, scale=[(k * max(.02, _blando((t - t0 + .05) / (dura * .75))),) * 3 for t in T])


# ══ las escenas ════════════════════════════════════════════════════════
def descarga(c):
    """«Bájate Claude o ChatGPT al portátil»: los dos logos bajan y se meten en la pantalla, cada uno cuando se nombra; se quedan dentro, de icono."""
    escenario((0, 0, .06), semilla=4, gira=6)
    p = portatil((.006, .012, 0), -4, .150, .092, .104)
    s = p["pant"]
    tc, tg = c.en("Claude", si_no=.45), c.en("ChatGPT", si_no=1.05)
    for q, x, x0, t in (("claude", -.032, -.036, tc), ("chatgpt", .032, .040, tg)):
        hueco = recorte("hueco", [redondo(.043, .043, .011)], .0010, V.pintada("#DCC8A0"), (x, -.0006, .004), (90, 0, 0), .0002)
        pega(s, hueco)
        l = logo(q, .040)
        fin, ini = en_pantalla(p, x, .004, -.0030), np.array([x0 * 1.02, -.050, .166])
        a, b = t - .10, t + .26
        f = arco(ini, fin, a, b, .012)
        en = lambda u, a=a, b=b: _blando((u - a) / (b - a))
        bot = lambda u, b=b: math.exp(-9 * max(0, u - b)) * sen(24 * max(0, u - b))
        mueve(l, c, lambda u, f=f, a=a: f(u) + (0, 0, .0030 * sen(3.4 * u + a) * (1 - en(u))), lambda u, en=en, x=x: ((-10 + 0 * u) * en(u), 200 * sen(math.pi * en(u)) * 0 + 5 * sen(3 * u + x * 90) * (1 - en(u)), -4 * en(u) + 34 * sen(math.pi * en(u))))
        k = lambda u, en=en, bot=bot: (1.30 - .42 * en(u)) * (1 + .13 * bot(u))
        T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
        _graba(l, -1 / FPS, scale=[(k(u),) * 3 for u in T])
        # la barra de descarga, que se llena al entrar
        pega(s, recorte("via", [redondo(.043, .0056, .0028)], .0010, V.pintada("#DCC8A0"), (x, -.0006, -.028), (90, 0, 0), .0002))
        z = padre("barra", (x - .0215, -.0016, -.028))
        pega(z, recorte("barra-m", [[(a_ + .0215, b_) for a_, b_ in redondo(.043, .0056, .0028)]], .0012, V.pintada(NARANJA if q == "claude" else "#3E8F84"), gira=(90, 0, 0), r=.0002))
        pega(s, z)
        _graba(z, -1 / FPS, scale=[(max(.02, _blando((u - b + .10) / .42)), 1, 1) for u in T])
    j = tu((-.046, -.074, 0), 32, .052)
    mira = lambda u: _blando((u - tc + .05) / .3)
    mueve(j, c, lambda u: (-.046, -.074, .006 * abs(sen(8 * u)) * (u > tg + .2)), lambda u: (0, 0, 150 + 4 * sen(3 * u)))
    for l, e in (("i", 0), ("d", 1.2)):
        brazo(j, c, l, lambda u, e=e: (150 - 62 * mira(u) + 60 * _blando((u - tg - .15) / .2) + 8 * sen(9 * u + e), 16))
    cabeza(j, c, lambda u: (-24 + 20 * mira(u), 0, 5 * sen(3 * u)))
    k = recorrido(c, (0, (-.026, -.480, .128), (-.002, 0, .092), (0, 0, .09)), (tg + .2, (.004, -.440, .112), (.001, 0, .078), (0, .03, .06)), (c.dura, (.016, -.415, .104), (.003, 0, .073), (0, .03, .06)), lente=47, f=8)
    sacude(k, (tc + .26, .0013), (tg + .26, .0013))


def pestana(c):
    """«Pulsa la pestaña de código»: la app en la pantalla del portátil, la manita baja al botón </>, lo hunde y se enciende."""
    escenario((0, 0, .06), semilla=9, gira=-6)
    p = portatil((0, .010, 0), 0, .150, .092, .104, 8)
    t = c.en("pulsa", si_no=.80) + .22
    x, z, g = app(p, "chat", c, t)
    e = recorte("tapa-boton", [redondo(p["pw"] * .19, p["ph"] * .205, p["ph"] * .06, 8)], .0008, V.pintada("#FBF3E1"), gira=(90, 0, 0), r=.0002)  # antes de pulsarlo es claro como los otros
    i = icono("codigo", p["ph"] * .22 * .42, V.pintada("#6B5742"), .0012)
    q = padre("apagado")
    i.location.y = -.0012
    pega(q, e, i), pega(p["pant"], q)
    mueve(q, c, lambda u: (x, -g - .0011 if u < t else .03, z) if u < t + .02 else (x, .05, z))
    m = mano(.052)
    fin = en_pantalla(p, x + .001, z - .004, -g - .0040)
    f = arco(fin + (.040, -.075, -.062), fin, t - .52, t - .03, .0)
    toca = lambda u: _blando((u - t + .05) / .06) * (1 - _blando((u - t - .12) / .14))
    mueve(m, c, lambda u: f(u) + np.array([.004, -.012, -.004]) * (1 - toca(u)) * (1 - .55 * _blando((u - t - .1) / .5)) + (0, .0040 * toca(u), .0008 * sen(5 * u)), lambda u: (-12 + 8 * toca(u), 0, -8 + 3 * sen(2 * u)))
    for j in range(8):  # las chispas del clic, de lo mismo que el botón
        a = 2 * math.pi * (j + .5) / 8
        o = caja("chispa", (.0022, .0014, .0075), V.pintada(NARANJA), r=.0002)
        c0 = en_pantalla(p, x, z, -g - .001)
        r_ = lambda u: .0145 + .020 * _blando((u - t) / .26)
        mueve(o, c, lambda u, a=a: c0 + (r_(u) * 1.25 * cos(a), -.002, r_(u) * sen(a)), lambda u, a=a: (0, 90 - math.degrees(a), 0))
        surge(o, c, (0, 0), (t - .01, 0), (t + .04, 1), (t + .20, .9), (t + .34, 0), (c.dura, 0))
    C = en_pantalla(p, x * .55, z * .62)
    k = recorrido(c, (0, (-.030, -.420, .096), (0, 0, .066), (0, .03, .07)), (t, (.012, -.262, .094), tuple(C), tuple(en_pantalla(p, x, z))), (c.dura, (.020, -.228, .096), tuple(C + (.004, 0, .003)), tuple(en_pantalla(p, x, z))), lente=50, f=9)
    sacude(k, (t, .0011))


def zona(c):
    """«Ya estás en la zona de agentes»: el mismo portátil con la pestaña del código encendida, y de la pantalla empiezan a salir los clauditos."""
    escenario((0, 0, .05), semilla=9, gira=4)
    p = portatil((0, .030, 0), 0, .150, .092, .104, 8)
    app(p, "codigo")
    S = [((-.030, -.052, 0), -.30, 14), ((.034, -.046, 0), -.10, -16), ((.002, -.082, 0), .10, 2), ((-.056, -.018, 0), .28, 22), ((.060, -.012, 0), .42, -22), ((-.016, .012, .0082), .58, 6), ((.024, .010, .0082), .74, -6)]
    for i, (h, t0, g) in enumerate(S):
        o = claudito((0, 0, 0), g, .031, "feliz" if i % 3 == 1 else "normal")
        sale(o, c, en_pantalla(p, h[0] * .55, -.012, -.004), h, t0, .34, .036, g)
        saluda(o, c, t0 + .10, 13, i)
        caja_(o, c, lambda t, i=i: (4 * sen(7 * t + i), 0, 5 * sen(5 * t + i)))
        parpadea(o, c, i * .4)
    recorrido(c, (0, (.022, -.440, .100), (0, 0, .062), (0, -.03, .04)), (c.dura, (-.006, -.375, .106), (0, 0, .054), (0, -.05, .03)), lente=46, f=9)


def micro(c):
    """«Enciende el micro»: lo enciendes, se prende el piloto y le hablas; tres clauditos te escuchan con la boca abierta."""
    escenario((0, 0, .05), lado=1, semilla=6, gira=8)
    t = c.en("enciende", si_no=.75) + .12
    m = V.microfono((.010, .006, 0), -34, .100)
    m["luz"].data.color = rgb("#FF8A4A")[:3]
    V.piloto(m, (0, 0), (t - .02, 0), (t + .05, 1.5), (t + .20, .9), (c.dura, 1.1))
    caja("tarima", (.036, .036, .022), V.nogal(), (-.046, -.004, 0), (0, 0, 8), r=.0012)
    j = tu((-.046, -.004, .022), 62, .062)
    en = lambda s: _blando((s - t + .30) / .26) * (1 - _blando((s - t - .06) / .18))
    ha = lambda s: _blando((s - t - .18) / .2)
    mueve(j, c, lambda s: (-.046, -.004, .022), lambda s: (0, 0, 62 - 6 * en(s) + 4 * sen(5 * s) * ha(s)))
    mueve(j["entero"], c, None, lambda s: (4 + 26 * en(s) + 7 * sen(9 * s) * ha(s), 0, 0))
    brazo(j, c, "d", lambda s: (14 + 62 * en(s) + (60 + 34 * sen(10 * s)) * ha(s), 10 + 14 * ha(s)))
    brazo(j, c, "i", lambda s: (10 + 22 * en(s) + (52 + 36 * sen(10 * s + 2)) * ha(s), 12 + 16 * ha(s)))
    cabeza(j, c, lambda s: (-8 + 26 * en(s) + 9 * sen(14 * s) * ha(s), 0, 7 * sen(6 * s) * ha(s)))
    mueve(m["capsula"], c, None, lambda s: (8 + 1.6 * sen(40 * s) * math.exp(-6 * max(0, s - t)) * (s > t), 0, 0))
    for i, (x, y, g, a) in enumerate(((.052, -.020, -34, .031), (.066, .026, -40, .031), (.018, -.058, -20, .026))):
        o = claudito((x, y, 0), g, a, "sorpresa" if i == 0 else "normal")
        sube = lambda s, i=i: _blando((s - t - .08 * i) / .2)
        mueve(o, c, lambda s, x=x, y=y, i=i: (x, y, .005 * abs(sen(9 * (s - t))) * (s > t + .08 * i) * math.exp(-2.5 * max(0, s - t))), lambda s, g=g, i=i: (0, 0, g + 5 * sen(3 * s + i)))
        caja_(o, c, lambda s, i=i, sube=sube: (-10 * sube(s) + 3 * sen(6 * s + i), 0, 9 * sen(4 * s + i) * sube(s)))
        for l in "id":
            brazo(o, c, l, lambda s, i=i, sube=sube: (10 + 34 * sube(s) + 6 * sen(8 * s + i), 14))
        parpadea(o, c, .5 * i)
    recorrido(c, (0, (.040, -.335, .056), (.004, 0, .062), (-.02, -.01, .06)), (c.dura, (-.010, -.322, .070), (.006, 0, .060), (0, -.01, .06)), lente=44, f=8)


def facturas(c):
    """«No sé si es tema de facturas»: dos torres de facturas que se te vienen encima, y tú en medio, aguantándolas."""
    escenario((0, 0, .06), semilla=13, gira=-8, estante=.55)
    r = random.Random(6)
    for s in (-1, 1):
        N, dz = 74, .00175
        for i in range(N):
            o = V.papelito(.052, .068, i % 4)
            z0, u = .0008 + dz * i, i / N
            x0, y0, g0 = s * .052 + r.uniform(-.0022, .0022), .012 + r.uniform(-.003, .003), r.gauss(0, 4) + s * 9
            va = lambda t, x0=x0, y0=y0, z0=z0, u=u, s=s: (x0 - s * u ** 1.8 * (.017 + .010 * sen(3.4 * t + s) + .006 * t), y0 + .004 * u * u * sen(2.7 * t), z0)
            if i > N - 6:
                t0, fin, va0 = .25 + .22 * (N - 1 - i) + (.1 if s > 0 else 0), (s * r.uniform(.044, .062), -.058 - .012 * r.random(), .0010), va
                va = lambda t, va0=va0, t0=t0, fin=fin, s=s: (lambda w: tuple(np.array(va0(min(t, t0))) * (1 - w) + np.array(fin) * w + np.array([-s * .010 * sen(9 * w), -.03 * sen(math.pi * w), .012 * sen(math.pi * w)])))(min(1, max(0, (t - t0) / .75)))
                mueve(o, c, va, lambda t, t0=t0, g0=g0, s=s: (lambda w: (24 * sen(7 * w) * (1 - w), s * 40 * sen(math.pi * w) * (1 - w * .4), g0 + s * 50 * w))(min(1, max(0, (t - t0) / .75))))
            else:
                mueve(o, c, va, lambda t, g0=g0, u=u, s=s: (0, -s * u * (7 + 4 * sen(3.4 * t + s)), g0))
    j = tu((0, -.030, 0), 0, .062)
    mueve(j, c, lambda t: (.0045 * sen(3.4 * t), -.030, 0), lambda t: (0, 5 * sen(3.4 * t + .4), 6 * sen(5 * t)))
    for l, e in (("i", 0), ("d", 1.5)):
        brazo(j, c, l, lambda t, e=e: (5 + 5 * sen(9 * t + e), 92 + 8 * sen(7 * t + e)))
    cabeza(j, c, lambda t: (-12 + 5 * sen(6 * t), 26 * sen(3.4 * t), 5 * sen(5 * t)))
    recorrido(c, (0, (-.035, -.350, .058), (0, 0, .070), (0, -.03, .05)), (c.dura, (.012, -.315, .072), (0, 0, .071), (0, -.03, .05)), lente=43, f=6.3)


def correos(c):
    """«Que te revise los correos»: los sobres salen del portátil a chorro; un claudito los caza al vuelo, otro los mira con lupa y otro se los lleva."""
    escenario((0, 0, .04), lado=1, semilla=15, gira=10)
    p = portatil((-.006, .052, 0), 6, .140, .086, .098, 10)
    r = random.Random(5)
    for i in range(22):
        o = obj("sobre", V.malla_sobre())
        t0, a = -.75 + .098 * i, en_pantalla(p, r.uniform(-.030, .030), r.uniform(-.020, .024), .004)
        fin = np.array([r.uniform(-.080, .076), r.uniform(-.075, -.020), .0008 + .0009 * i])
        f, w = arco(a, fin, t0, t0 + .62, r.uniform(.030, .062)), np.array([r.choice((-1, 1)) * 360, 0, r.uniform(-120, 120)])
        g0 = r.uniform(-40, 40)
        mueve(o, c, f, lambda t, t0=t0, w=w, g0=g0: (lambda u: (90 * (1 - u) * 0 + w[0] * u, 0, g0 + w[2] * u))(min(1, max(0, (t - t0) / .62))))
        surge(o, c, (-.1, 0 if t0 > 0 else 1), (t0, 0 if t0 > 0 else 1), (max(t0, 0) + .10, 1), (c.dura, 1))
    # el que caza
    o = claudito((-.044, -.026, 0), 10, .036, "feliz")
    mueve(o, c, lambda t: (-.044 + .010 * sen(5 * t), -.026, .012 * abs(sen(6.5 * t))), lambda t: (0, 0, 14 + 10 * sen(5 * t)))
    for l, e in (("i", 0), ("d", 1.6)):
        brazo(o, c, l, lambda t, e=e: (138 + 24 * sen(13 * t + e), 20))
    caja_(o, c, lambda t: (-9 + 4 * sen(6.5 * t), 0, 6 * sen(5 * t)))
    # el que los revisa, con lupa
    q = claudito((.034, -.044, 0), 8, .038)
    brazo(q, c, "i", lambda t: (74 + 5 * sen(9 * t), 4)), brazo(q, c, "d", lambda t: (100 + 4 * sen(6 * t), -6))
    caja_(q, c, lambda t: (6 + 4 * sen(9 * t), 0, 6 * sen(4 * t)))
    parpadea(q, c, .3)
    s = obj("sobre-mano", V.malla_sobre())
    s.parent, s.scale = q["entero"], (.95,) * 3
    mueve(s, c, lambda t: (-.0200, -.0215, .0170 + .0015 * sen(9 * t)), lambda t: (66, 0, 6 + 4 * sen(7 * t)))
    l = V.lupa(.0066, .013)
    l.parent = q["entero"]
    mueve(l, c, lambda t: (.0088 + .0008 * sen(6 * t), -.0165 - .0010 * sen(3 * t), .0285), lambda t: (0, -24, 0))
    # y el que se los lleva
    z = claudito((0, 0, 0), 60, .029)
    marcha(z, c, lambda t: (.070 - .050 * t, -.006 - .004 * t, 0), lambda t: -78, 5, brazos=False)
    lleva(z, c, "sobre", 2)
    recorrido(c, (0, (.052, -.345, .130), (-.002, 0, .046), (0, -.03, .035)), (c.dura, (.018, -.312, .112), (-.002, 0, .044), (0, -.03, .035)), lente=43, f=8)


def equivoca(c):
    """«Aquí es donde la gente se equivoca»: se lo pides hecho un lío y el claudito no entiende nada, le sale una interrogación y se cae de espaldas."""
    escenario((0, 0, .05), semilla=17, gira=-4)
    j = tu((-.040, 0, 0), 50, .066)
    mueve(j, c, lambda t: (-.040, 0, 0), lambda t: (0, 0, 50 + 5 * sen(5 * t)))
    mueve(j["entero"], c, None, lambda t: (7 + 5 * sen(9 * t), 0, 0))
    for l, e in (("i", 0), ("d", 2.1)):
        brazo(j, c, l, lambda t, e=e: (66 + 44 * sen(10 * t + e), 16 + 10 * sen(7 * t + e)))
    cabeza(j, c, lambda t: (5 * sen(13 * t), 0, 6 * sen(6 * t)))
    b = globo("#EBD9B4", .058, "lio")
    mueve(b, c, lambda t: (-.022, .004, .073 + .0014 * sen(6 * t)), lambda t: (0, 4 * sen(5 * t), 4))
    surge(b, c, (0, .55), (.16, 1.08), (.24, 1), (c.dura, 1))
    o = claudito((.034, -.006, 0), -26, .038, "sorpresa")
    tc = 1.02
    cae = lambda t: min(1, max(0, (t - tc) / .30)) ** 1.8
    reb = lambda t: math.exp(-7 * max(0, t - tc - .30)) * sen(24 * max(0, t - tc - .30))
    mueve(o, c, lambda t: (.034 + .004 * cae(t), -.006 + .016 * cae(t), .0102 * cae(t) + .0004), lambda t: (-88 * cae(t) + 6 * reb(t), (9 * sen(8 * t)) * (1 - cae(t)), -26))
    for l, e in (("i", 0), ("d", 1.7)):
        brazo(o, c, l, lambda t, e=e: (100 + 30 * sen(9 * t + e) + 40 * cae(t), 26))
        s_ = -1 if l == "i" else 1
        mueve(o["pierna" + l], c, None, lambda t, s_=s_: (s_ * 26 * sen(17 * t) * cae(t), 0, 0))
    for i, (x, z, t0, h) in enumerate(((.032, .050, .22, .026), (.054, .045, .44, .019), (.012, .044, .62, .016))):
        s = signo(h)
        mueve(s, c, lambda t, x=x, z=z, i=i: (x, -.004, z + .003 * sen(5 * t + i) + .010 * cae(t)), lambda t, i=i: (0, 14 * sen(4 * t + 2 * i), -10))
        surge(s, c, (0, 0), (t0, 0), (t0 + .10, 1.2), (t0 + .18, 1), (c.dura, 1))
    k = recorrido(c, (0, (-.030, -.330, .070), (.002, 0, .058), (0, 0, .05)), (c.dura, (.020, -.325, .080), (.004, 0, .054), (0, 0, .05)), lente=43, f=7)
    sacude(k, (tc + .30, .0018))


def entrevista(c):
    """«Pídele que te haga una entrevista»: el claudito pregunta con su libreta, tú respondes. Pregunta en naranja, respuesta en claro."""
    escenario((0, 0, .05), semilla=11, gira=6, luz=.92)
    V.torno("mesita", [(0, 0), (.0110, 0), (.0116, .0012), (.0040, .0040), (.0030, .0160), (.0046, .0200), (.0195, .0212), (.0200, .0226), (.0195, .0238), (0, .0240)], V.nogal(), (0, .006, 0))
    m = V.microfono((0, .004, .0238), 0, .030)
    m["luz"].data.color = rgb("#FF8A4A")[:3]
    V.piloto(m, (0, 1), w=.01)
    x, k = .044, .064 / .069
    habla = lambda t: max(_blando((t - .05) / .1) * (1 - _blando((t - 1.25) / .2)), _blando((t - 1.70) / .12) * (1 - _blando((t - 2.20) / .15)))
    dice = lambda t: _blando((t - 2.26) / .12)
    # él
    caja("banco", (.034, .026, .0260), V.nogal(), (-x, .004, 0), (0, 0, 32), r=.0012)
    o = claudito((-x, .004, .0260), 32, .036)
    mueve(o, c, lambda t: (-x, .004, .0260), lambda t: (0, 0, 32 + 3 * sen(3 * t)))
    caja_(o, c, lambda t: (4 + 6 * sen(11 * t) * habla(t), 0, 5 * sen(4 * t)))
    parpadea(o, c, .6)
    brazo(o, c, "i", lambda t: (72, -10)), brazo(o, c, "d", lambda t: (78 + 9 * sen(17 * t), -14 + 8 * sen(12 * t)))
    l = padre("libreta")
    l.parent = o["entero"]
    pega(l, caja("pasta", (.0215, .0270, .0016), V.pintada("#3A2A1E"), r=.0005), caja("hojas", (.0198, .0250, .0014), V.pintada("#FBF3E1"), (0, 0, .0014), r=.0003))
    for i in range(5):
        pega(l, caja("renglon", (.014 - .004 * (i % 2), .0008, .0003), V.pintada("#6B5742"), (-.0008, .0085 - .0042 * i, .0027), r=0))
    l.location, l.rotation_euler = (-.0045, -.0225, .0235), (rad(36), 0, 0)
    z = padre("lapiz")
    z.parent = o["entero"]
    pega(z, V.torno("mina", [(0, 0), (.0006, .0012), (.0017, .0048)], V.tinta(), vueltas=12), V.torno("lapiz-m", [(.0017, .0048), (.0017, .0270), (0, .0272)], V.pintada("#E8C26A"), vueltas=6))
    mueve(z, c, lambda t: (.0030 + .0036 * sen(9 * t), -.0235 + .0012 * sen(23 * t), .0268), lambda t: (-26, 24 + 5 * sen(17 * t), 0))
    # tú
    caja("banco", (.028, .026, .0220), V.nogal(), (x, .006, 0), (0, 0, -56), r=.0012)
    j = sentado(tu((x, .004, .0220 - .0128 * k), -56, .064), c, 5)
    mueve(j, c, lambda t: (x, .004, .0220 - .0128 * k), lambda t: (0, 0, -56 + 3 * sen(3 * t)))
    mueve(j["entero"], c, None, lambda t: (4 + 8 * dice(t) + 4 * sen(8 * t) * dice(t), 0, 0))
    cabeza(j, c, lambda t: (6 * sen(11 * t) * dice(t) + 2 * sen(3 * t), 0, 6 * sen(5 * t) * dice(t) + 5 * sen(2 * t)))
    brazo(j, c, "d", lambda t: (30 + (55 + 26 * sen(10 * t)) * dice(t), 10 + 10 * dice(t)))
    brazo(j, c, "i", lambda t: (34 + (40 + 26 * sen(10 * t + 2)) * dice(t), 8 + 10 * dice(t)))
    for s, col, d, q in ((-1, NARANJA, "pregunta", ((0, .4), (.12, 1.1), (.20, 1), (c.dura, 1))), (1, "#EBD9B4", "renglones", ((0, 0), (2.20, 0), (2.34, 1.12), (2.42, 1), (c.dura, 1)))):
        b = globo(col, .046, d, -s)
        surge(b, c, *q)
        mueve(b, c, lambda t, s=s: (s * .032, .006, .080 + .0012 * sen(5 * t + s)), lambda t, s=s: (0, 3 * sen(6 * t + s), s * -6))
    recorrido(c, (0, (-.012, -.330, .074), (-.004, 0, .062), (-.03, 0, .05)), (1.5, (.004, -.345, .078), (0, 0, .062), (-.02, 0, .05)), (c.dura, (.014, -.335, .080), (.002, 0, .062), (0, 0, .05)), lente=43, f=8)


def monta(c):
    """«Pides que te monte el agente»: dos clauditos montan a otro. Patas, caja, brazos y ojos saltan a su sitio, y se pone a trabajar."""
    escenario((0, 0, .04), lado=1, semilla=21, gira=5)
    V.torno("peana", [(0, 0), (.0330, 0), (.0342, .0016), (.0338, .0066), (.0315, .0080), (0, .0080)], V.nogal())
    V.torno("aro", [(.0336, .0022), (.0348, .0026), (.0346, .0050), (.0335, .0054)], V.laton("laton", .6))
    z0 = .0080
    o = claudito((0, 0, z0), 0, .046)
    K, t_, F = o["k"], o["cabeza"], 1.34
    cu = next(q for q in t_.children if q.name.startswith("cuerpo-m"))
    P = [(o["piernai"], (-.066, -.034, .010), (0, 90, 30), .20), (o["piernad"], (.062, -.044, .010), (0, -90, -30), .36), (cu, (.004, -.060, .070), (40, 0, 60), .64), (o["hombroi"], (-.075, -.020, .030), (0, 160, 0), .86), (o["hombrod"], (.075, -.020, .030), (0, -160, 0), 1.00), (o["ojos"][0], (-.030, -.075, .080), (0, 0, 180), 1.16), (o["ojos"][1], (.030, -.075, .080), (0, 0, -180), 1.28)]
    for q, d, g, t1 in P:
        fin, gf = np.array(q.location, float), np.degrees(np.array(q.rotation_euler, float))
        ini = np.array(d) / K - (0, 0, 0 if q in (o["piernai"], o["piernad"]) else 5 * U)
        f, t0 = arco(ini, fin, t1 - .34, t1, .016 / K), t1 - .34
        ga = lambda t, g=np.array(g, float), gf=gf, t0=t0, t1=t1: gf + g * (1 - _blando((t - t0) / (t1 - t0)))
        if q in (o["hombroi"], o["hombrod"]):
            s, g0 = (-1 if q is o["hombroi"] else 1), ga
            ga = lambda t, g0=g0, s=s: np.array(g0(t)) + (-(150 + 14 * sen(15 * t)) * _blando((t - F - .10) / .2), s * 18 * _blando((t - F - .10) / .2), 0)
        mueve(q, c, f, ga)
        if q in o["ojos"]:
            surge(q, c, (0, 0), (t0, 0), (t0 + .06, 1), (c.dura, 1))
    golpe = lambda t: sum(2.6 * math.exp(-14 * (t - q)) * sen(46 * (t - q)) for q in (.64, .86, 1.0, 1.28) if t > q)
    mueve(o, c, lambda t: (0, 0, z0 + .014 * abs(sen(8 * (t - F - .12))) * (t > F + .12) * math.exp(-1.0 * max(0, t - F - .12))), lambda t: (0, golpe(t), 4 * sen(3 * t)))
    for i, (x, y, g) in enumerate(((-.058, -.004, 52), (.058, -.004, -52))):  # los que montan
        h = claudito((x, y, 0), g, .034)
        mueve(h, c, lambda t, x=x, y=y, i=i: (x, y, .004 * abs(sen(9 * t + i))), lambda t, g=g, i=i: (0, 0, g + 6 * sen(4 * t + i)))
        mueve(h["entero"], c, None, lambda t, i=i: (6 + 6 * sen(11 * t + i), 0, 0))
        for l, e in (("i", 0), ("d", 1.4)):
            brazo(h, c, l, lambda t, e=e, i=i: (96 + 34 * sen(11 * t + e + i), 6))
        parpadea(h, c, .7 * i)
        w = padre("llave-inglesa")  # cada uno con su herramienta
        w.parent = h["hombrod" if i == 0 else "hombroi"]
        pega(w, caja("mango", (.0040, .0040, .0190), V.haya(), r=.0005), caja("cabeza-martillo", (.0130, .0070, .0070), V.laton("laton", .6), (0, 0, .0175), r=.0008))
        w.location, w.rotation_euler = ((.0024 if i == 0 else -.0024), -.0010, -.0120), (rad(-92), 0, 0)
    recorrido(c, (0, (-.040, -.345, .110), (0, 0, .044), (0, -.02, .03)), (F, (-.012, -.320, .086), (0, 0, .044), (0, -.01, .04)), (c.dura, (.006, -.300, .074), (0, 0, .044), (0, -.01, .04)), lente=46, f=7)


def vigila(c):
    """«La primera vez la vigilas tú»: el claudito trabaja en su mesa y tú lo sigues con una lupa más grande que tú."""
    escenario((0, 0, .04), lado=1, semilla=23, gira=-7)
    n = V.nogal()
    caja("mesa-trabajo", (.062, .032, .0040), n, (.018, -.022, .0140), r=.0010)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        caja("pata-mesa", (.0040, .0040, .0142), n, (.018 + a * .027, -.022 + b * .0125, 0), r=.0006)
    T = .46
    baja = lambda t: (.5 + .5 * cos(2 * math.pi * t / T)) ** 1.6
    o = claudito((.018, .012, 0), 0, .046)
    mueve(o, c, lambda t: (.018, .012, 0), lambda t: (0, 0, 2 * sen(3 * t)))
    mueve(o["entero"], c, None, lambda t: (3 + 7 * baja(t), 0, 0))
    caja_(o, c, lambda t: (2 + 3 * baja(t), 0, 3 * sen(4 * t)))
    parpadea(o, c, .8)
    brazo(o, c, "d", lambda t: (92 - 24 * baja(t), -18)), brazo(o, c, "i", lambda t: (70, -14))
    s = V.sello(.85)
    mueve(s, c, lambda t: (.0215, -.0225, .0190 + .0085 * (1 - baja(t))), lambda t: (0, 0, 0))
    for i in range(5):
        h = V.papelito(.026, .019, i)
        h.location, h.rotation_euler.z = (.0215 + .0004 * i, -.0225, .0182 + .0002 * i), rad(3 * (i - 2))
    j = tu((-.036, -.036, 0), 48, .066)
    asoma = lambda t: sen(2.4 * t)
    mueve(j, c, lambda t: (-.036 + .003 * asoma(t), -.036, 0), lambda t: (0, 0, 48 + 5 * asoma(t)))
    mueve(j["entero"], c, None, lambda t: (13 + 5 * asoma(t), 0, 0))
    brazo(j, c, "d", lambda t: (74 + 4 * asoma(t), 2)), brazo(j, c, "i", lambda t: (72 + 4 * asoma(t), -8))
    cabeza(j, c, lambda t: (6 + 5 * sen(5 * t), 0, 7 * sen(3 * t)))
    l = V.lupa(.0225, .030)
    mueve(l, c, lambda t: (.0135 + .0035 * asoma(t), -.0580, .0540 + .0015 * sen(3 * t)), lambda t: (-6, 30, 6))
    recorrido(c, (0, (.060, -.275, .096), (-.001, 0, .045), (.01, -.03, .045)), (1.25, (.026, -.276, .090), (-.001, 0, .046), (.01, -.03, .045)), (c.dura, (.004, -.268, .086), (-.001, 0, .046), (.01, -.03, .045)), lente=43, f=7)


def automatico(c):
    """«Ya puede hacerlo en automático»: la cadena va sola, cuatro clauditos sellan a la vez y tú, detrás, con los pies en alto."""
    escenario((0, 0, .04), semilla=25, gira=3, estante=.56)
    X, paso, T, n = (-.0675, -.0225, .0225, .0675), .045, .52, V.nogal()
    ys, zt = -.034, .0165
    caja("cinta", (.60, .038, .0030), V.pintada("#3A3632"), (0, ys, zt - .0030), r=.0008)
    for s in (-1, 1):
        caja("larguero", (.60, .0040, .0090), n, (0, ys + s * .0210, zt - .0065), r=.0008)
    for i in range(7):
        for s in (-1, 1):
            caja("pata-cinta", (.0050, .0050, zt - .007), n, (-.27 + .09 * i, ys + s * .0210, 0), r=.0006)
    for i in range(13):
        torno("rodillo", [(0, -.0010), (.0052, -.0010), (.0056, 0), (.0056, .0022), (0, .0024)], V.laton("laton", .6), (-.27 + .045 * i, ys - .0230, zt - .0085), 32, (90, 0, 0))
    golpe = lambda t: (t + .18) % T
    abajo = lambda t: (lambda u: _blando(1 - u / .14) if u < .14 else _blando((u - T + .13) / .11))(golpe(t))
    corre_ = lambda t: math.floor((t + .18) / T) + _blando((golpe(t) - .15) / .24)
    for i in range(12):
        x0 = X[3] - paso * i + paso * 2
        h = padre("hoja", (x0, ys, zt))
        pega(h, V.papelito(.033, .030, i % 4))
        mueve(h, c, lambda t, x0=x0: (x0 + paso * corre_(t), ys, zt + .0003), lambda t, i=i: (0, 0, (-2, 1.5, 3)[i % 3]))
        lejos = round((X[0] - x0) / paso)
        m = torno("marca", [(0, .00092), (.0062, .00090), (.0062, .0004)], V.pintada(NARANJA), vueltas=32)
        m.parent, tt = h, lejos * T - .18
        mueve(m, c, lambda t, tt=tt: (0, 0, 0 if t >= tt else -.004))
    for i, x in enumerate(X):
        o = claudito((x, .003, 0), 0, .0325, "feliz" if i == 2 else "normal")
        mueve(o, c, lambda t, x=x: (x, .003, 0), lambda t, i=i: (0, 2.5 * sen(2 * math.pi * t / T + .6), 0))
        mueve(o["entero"], c, None, lambda t: (2 + 9 * abajo(t), 0, 0))
        caja_(o, c, lambda t, i=i: (3 * abajo(t), 0, 4 * sen(2 * math.pi * t / T / 2)))
        for l in "id":
            brazo(o, c, l, lambda t: (100 - 28 * abajo(t), -22))
        parpadea(o, c, .37 * i)
        s = V.sello(.82)
        mueve(s, c, lambda t, x=x: (x + .001, ys + .008, zt + .0008 + .0095 * (1 - abajo(t))), lambda t: (-10 * (1 - abajo(t)), 0, 0))
    caja("cajon-siesta", (.050, .036, .054), n, (.030, .092, 0), (0, 0, -14), r=.0016)
    j = sentado(tu((.030, .088, .054 - .0125 * .93), -22, .064), c, 9)
    mueve(j, c, lambda t: (.030, .088, .054 - .0125 * .93), lambda t: (0, 0, -22))
    mueve(j["entero"], c, None, lambda t: (-20 + 2 * sen(2 * t), 0, 0))
    for l in "id":
        brazo(j, c, l, lambda t: (214, 6 + 3 * sen(2 * t)))
    cabeza(j, c, lambda t: (8, 0, 6 * sen(2.2 * t)))
    k = recorrido(c, (0, (-.150, -.275, .150), (-.014, .004, .052), (-.035, -.01, .040)), (c.dura, (-.080, -.305, .142), (-.004, .004, .054), (-.01, -.01, .040)), lente=42, f=11)
    sacude(k, *[(q * T - .18, .0007) for q in range(1, 6) if q * T - .18 < c.dura])


def llama(c):
    """«Si tiene cualquier pregunta, te llame»: el claudito al teléfono, con su interrogación; el tuyo suena a saltos hasta que lo coges."""
    escenario((0, 0, .04), semilla=27, gira=5)
    tl, n = c.en("llame", si_no=1.15), V.nogal()
    for x in (-.021, .022):
        torno("velador", [(0, 0), (.0100, 0), (.0104, .0012), (.0036, .0034), (.0028, .0200), (.0044, .0240), (.0150, .0250), (.0155, .0262), (.0150, .0272), (0, .0274)], n, (x, -.020, 0))
    a, b = V.telefono((-.021, -.020, .0274), 40, .044), V.telefono((.022, -.020, .0274), -40, .044)
    ring = lambda t: (1 if (t % .62) < .40 else 0) * (1 - _blando((t - tl + .05) / .06))
    mueve(b, c, lambda t: (.022, -.020, .0274 + .0042 * abs(sen(34 * t)) * ring(t)), lambda t: (0, 9 * sen(47 * t) * ring(t), -40))
    pts = [(-.021 + .043 * u, -.020 + .006 * sen(3 * u) - .0135 * sen(math.pi * u), .0282 - .0270 * sen(math.pi * u) ** .6) for u in np.linspace(0, 1, 50)]
    alambre("hilo", [(x, y, max(.0010, z)) for x, y, z in pts], .0009, V.pintada(NARANJA))
    caja("tarima", (.040, .034, .0200), n, (-.054, .000, 0), (0, 0, 20), r=.0012)
    o = claudito((-.054, .000, .0200), 20, .040)
    mueve(o, c, lambda t: (-.054, .000, .0200), lambda t: (0, 3 * sen(3 * t), 20 + 4 * sen(4 * t)))
    caja_(o, c, lambda t: (4 + 5 * sen(9 * t), 0, 7 + 4 * sen(5 * t)))
    parpadea(o, c, .5)
    brazo(o, c, "i", lambda t: (150, 14)), brazo(o, c, "d", lambda t: (72 + 26 * sen(8 * t), 12))
    s = signo(.024)
    mueve(s, c, lambda t: (-.056, -.002, .071 + .002 * sen(5 * t)), lambda t: (0, 12 * sen(4 * t), 14))
    j = tu((.052, -.002, 0), -44, .066)
    cj = lambda t: _blando((t - tl + .26) / .22)
    sal = lambda t: math.exp(-7 * max(0, t - .12)) * (t > .12)
    mueve(j, c, lambda t: (.052, -.002, .010 * abs(sen(9 * (t - .12))) * sal(t)), lambda t: (0, 2 * sen(4 * t), -44 + 26 * (1 - _blando((t - .15) / .25))))
    mueve(j["entero"], c, None, lambda t: (3 + 8 * sen(math.pi * cj(t)), 0, 0))
    cabeza(j, c, lambda t: (3, 0, -10 * cj(t) + 3 * sen(5 * t)))
    brazo(j, c, "d", lambda t: (18 + 132 * cj(t), 14 + 20 * cj(t))), brazo(j, c, "i", lambda t: (20 + 20 * sen(6 * t) * (1 - cj(t)), 14))
    for p, q, e in ((a, o, -1), (b, j, 1)):
        u, w = p["auricular"], padre("auri")
        for m in list(u.children):
            m.parent = w
        w.scale = (.044 / .046 * 1.15,) * 3
        if e < 0:  # el suyo, pegado al lado de la caja
            w.parent = q["cabeza"]
            mueve(w, c, lambda t: (-.0262, -.0030, .0215), lambda t: (10, 78, 0))
        else:
            g, g1 = q["k"], rad(-44)
            A0 = np.array([.022 - .0105 * cos(rad(-40)) * .95, -.020 - .0105 * sen(rad(-40)) * .95, .0274 + .0253])
            r0 = np.array([.0155, -.0020, .0525]) * g
            A1 = np.array([.052 + r0[0] * cos(g1) - r0[1] * sen(g1), -.002 + r0[0] * sen(g1) + r0[1] * cos(g1), r0[2] + .001])
            mueve(w, c, lambda t: A0 + (A1 - A0) * cj(t) + (0, -.010 * sen(math.pi * cj(t)), .004 * abs(sen(34 * t)) * ring(t) + .012 * sen(math.pi * cj(t))), lambda t: (10 * cj(t), -74 * cj(t), 0))
    recorrido(c, (0, (.040, -.330, .064), (-.001, 0, .054), (0, -.01, .05)), (c.dura, (-.012, -.326, .080), (-.001, 0, .054), (0, -.01, .05)), lente=43, f=8)


def accion(c):
    """«Claude o ChatGPT, puesto en acción para hacer tareas»: del portátil sale una fila de clauditos, cada uno con su tarea encima de la cabeza, y vienen hacia nosotros."""
    escenario((0, 0, .05), semilla=29, gira=5, estante=.60)
    y0 = .062
    p = portatil((0, y0, 0), 0, .176, .104, .116, 9)
    for q, x in (("claude", -.034), ("chatgpt", .034)):
        l = logo(q, .036)
        l.location, l.parent = (x, -.0016, .020), p["pant"]
        mueve(l, c, lambda t, x=x: (x, -.0016, .020 + .0010 * sen(5 * t + x * 80)), lambda t, x=x: (0, 5 * sen(3 * t + x * 60), 0))
    zt, borde, v = p["g"] + .002, y0 - .052, .098
    y1 = y0 + .036
    L = [(-.052, -1.35, "sobre"), (.044, -1.05, "sello"), (-.006, -.78, "papel"), (.058, -.42, "caja"), (-.050, -.22, "papel"), (.010, .02, "sobre"), (.052, .34, "papel"), (-.040, .50, "caja"), (.004, .86, "sello"), (-.052, 1.15, "sobre"), (.046, 1.35, "papel")]
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    for i, (x, t0, que) in enumerate(L):
        o = claudito((x, y1, zt), 0, .032, "feliz" if i % 4 == 2 else "normal")

        def va(t, x=x, t0=t0):
            y = y1 - v * max(0, t - t0)
            u = _blando((borde + .004 - y) / .016)
            return (x * (1 + .55 * max(0, (y1 - y) / .20)), y, zt * (1 - u) + .006 * sen(math.pi * u))
        marcha(o, c, va, lambda t, i=i: 9 * sen(2 * t + i), 5.2, i * 1.3, 1.0, brazos=False)
        lleva(o, c, que, i)
        caja_(o, c, lambda t, i=i: (2 * sen(10 * t + i), 0, 4 * sen(5 * t + i)))
        parpadea(o, c, .3 * i)
        _graba(o, -1 / FPS, scale=[(o["k"] * max(.02, _blando((t - t0) / .26)),) * 3 for t in T])
    recorrido(c, (0, (.040, -.400, .092), (0, 0, .062), (0, -.05, .04)), (c.dura, (-.016, -.372, .106), (0, 0, .058), (0, -.06, .04)), lente=42, f=10)


def humano(c):
    """«Desde el lado humano»: tú y tu claudito, mano a mano. Te agachas y chocáis."""
    escenario((0, 0, .04), semilla=31, gira=-4)
    n = V.nogal()
    caja("tarima", (.046, .038, .0180), n, (.030, 0, 0), (0, 0, -14), r=.0012)
    j, o = tu((-.031, 0, 0), 66, .070), claudito((.030, 0, .0180), -24, .042, "feliz")
    t1 = .34
    ch = lambda t: _blando((t - t1 + .24) / .22)
    reb = lambda t: math.exp(-6 * max(0, t - t1)) * sen(22 * max(0, t - t1))
    mueve(j, c, lambda t: (-.031, 0, 0), lambda t: (0, 0, 66 + 3 * sen(3 * t)))
    mueve(j["entero"], c, None, lambda t: (3 + 4 * ch(t) + 3 * reb(t), 0, 0))
    cabeza(j, c, lambda t: (4 + 4 * sen(5 * t), 0, 5 * sen(4 * t)))
    brazo(j, c, "d", lambda t: (30 + 80 * ch(t) - 8 * reb(t), -6)), brazo(j, c, "i", lambda t: (12 + 8 * sen(5 * t), 14))
    mueve(o, c, lambda t: (.030, 0, .0180 + .008 * abs(sen(8 * (t - t1))) * (t > t1) * math.exp(-1.2 * max(0, t - t1))), lambda t: (0, 0, -24 + 3 * sen(3 * t)))
    caja_(o, c, lambda t: (-6 + 5 * reb(t), 0, 5 * sen(5 * t)))
    brazo(o, c, "i", lambda t: (12, 20 + 72 * ch(t) + 8 * reb(t))), brazo(o, c, "d", lambda t: (20 + 130 * _blando((t - t1) / .2) + 12 * sen(12 * t), 16))
    recorrido(c, (0, (.030, -.300, .066), (.001, 0, .052), (0, -.01, .045)), (c.dura, (.004, -.276, .062), (.001, 0, .051), (0, -.01, .045)), lente=46, f=7)


def tiempo(c):
    """«Estás perdiendo mucho tiempo»: dentro del reloj, y en vez de arena te caen relojes encima."""
    escenario((0, 0, .12), semilla=2, gira=7, luz=1.1, estante=.60)
    V.reloj_gigante()
    foco((-.16, -.40, .13), (0, 0, .08), .9, .10, 4300, nombre="cara")
    foco((.10, .26, .34), (0, 0, .14), 1.6, .16, 3300, nombre="tras-cristal")
    x, y, d = -.018, -.030, 1.55
    hunde = lambda t: .034 * _blando((t + d - .2) / 3.4)
    j = tu((x, y, .030), 6, .084)
    mueve(j, c, lambda t: (x + .0006 * sen(9 * t), y, .030 - hunde(t)), lambda t: (0, 3.5 * sen(8.5 * t), 6 + 5 * sen(3.1 * t)))
    brazo(j, c, "i", lambda t: (150 + 16 * sen(11 * t), 34 + 12 * sen(9 * t + 1))), brazo(j, c, "d", lambda t: (146 + 18 * sen(10 * t + 2), 36 + 12 * sen(12 * t)))
    cabeza(j, c, lambda t: (-14 + 8 * sen(4 * t), 12 * sen(2.6 * t + .5), 6 * sen(5 * t)))
    V.relojitos(c, hunde, (x, y), Path(__file__).parent / "datos/reloj-tiempo.npz", k=.084 / .069)
    recorrido(c, (0, (.030, -.560, .175), (0, 0, .100), (-.012, -.043, .08)), (c.dura, (.006, -.440, .145), (-.006, 0, .064), (-.016, -.045, .07)), lente=46, f=8)


def trabajan(c):
    """«¿Tienes agentes que te hagan trabajo?»: la mesa entera llena de clauditos trabajando a la vez para ti: teclean a saltos, sellan, cargan, llaman y cazan correos. Tú, arriba, con los pies en alto."""
    escenario((0, 0, .05), semilla=3, gira=4, estante=.62, luz=1.08)
    p = portatil((0, .040, 0), 0, .170, .104, .108, 12)
    app(p, "codigo")
    g = p["g"] + .002
    for i, (x, y) in enumerate(((-.050, .032), (0, .024), (.050, .032))):  # los que teclean, a saltos
        o = claudito((x, y, g), 0, .033, "feliz" if i == 1 else "normal")
        w = lambda t, i=i: abs(sen(7.4 * t + 1.7 * i))
        mueve(o, c, lambda t, x=x, y=y, i=i, w=w: (x + .008 * sen(3.7 * t + i), y, g + .014 * w(t)), lambda t, i=i: (0, 5 * sen(7.4 * t + i), 12 * sen(3 * t + 2 * i)))
        for l, e in (("i", 0), ("d", 1.5)):
            brazo(o, c, l, lambda t, e=e, i=i: (64 + 60 * sen(14 * t + e + i), 14))
        parpadea(o, c, .4 * i)
    for i, (x, y, gi) in enumerate(((-.066, -.030, 12), (.066, -.028, -12))):  # los que sellan
        caja("mesita", (.034, .024, .0120), V.nogal(), (x, y - .016, 0), (0, 0, gi), r=.0008)
        o = claudito((x - .004 * (1 if i else -1), y + .012, 0), gi, .035)
        T = .42
        baja = lambda t, i=i: (.5 + .5 * cos(2 * math.pi * (t + .2 * i) / T)) ** 1.6
        mueve(o["entero"], c, None, lambda t, baja=baja: (3 + 8 * baja(t), 0, 0))
        for l in "id":
            brazo(o, c, l, lambda t, baja=baja: (102 - 30 * baja(t), -20))
        parpadea(o, c, 1 + .3 * i)
        for j in range(3):
            h = V.papelito(.026, .018, j)
            h.location, h.rotation_euler.z = (x, y - .016, .0124 + .0004 * j), rad(gi + 4 * j)
        s = V.sello(.8)
        mueve(s, c, lambda t, x=x, y=y, baja=baja: (x, y - .015, .0135 + .0100 * (1 - baja(t))), lambda t: (0, 0, 0))
    for i, (x0, y, v, que) in enumerate(((-.180, -.086, .072, "papel"), (-.112, -.090, .072, "sobre"), (-.044, -.086, .072, "caja"), (.024, -.090, .072, "papel"))):  # los que van y vienen cargados
        o = claudito((x0, y, 0), 0, .034, "feliz" if i == 1 else "normal")
        marcha(o, c, lambda t, x0=x0, y=y, v=v: (x0 + v * t, y + .002 * sen(4 * t), 0), 90 - 52, 5.4, i * 1.1, brazos=False)
        lleva(o, c, que, i)
        parpadea(o, c, .5 * i)
    for i in range(7):  # y los correos, que salen de la pantalla a las manos del que está arriba
        o = obj("sobre", V.malla_sobre())
        t0 = -.5 + .46 * i
        f = arco(en_pantalla(p, -.050 + .016 * i, .010, -.002), np.array([-.070 + .023 * i, -.030, .0010 + .0005 * i]), t0, t0 + .7, .050)
        mueve(o, c, f, lambda t, t0=t0, i=i: (360 * min(1, max(0, (t - t0) / .7)), 0, 30 * sen(i)))
        surge(o, c, (-.1, 0 if t0 > 0 else 1), (t0, 0 if t0 > 0 else 1), (max(t0, 0) + .10, 1), (c.dura, 1))
    # tú, tumbado encima de la tapa
    top = en_pantalla(p, 0, p["ph"] / 2 + .006, .004)
    j = sentado(tu(tuple(top - (0, 0, .0128 * .058 / .069)), 0, .058), c, 12)
    mueve(j, c, lambda t: tuple(top - (0, 0, .0128 * .058 / .069) + (.026, 0, .0004 * sen(3 * t))), lambda t: (0, 0, -16))
    mueve(j["entero"], c, None, lambda t: (-12 + 3 * sen(2 * t), 0, 0))
    for l in "id":
        brazo(j, c, l, lambda t: (206, 8 + 4 * sen(2.4 * t)))
    cabeza(j, c, lambda t: (10, 0, 7 * sen(2.2 * t)))
    recorrido(c, (0, (.034, -.500, .190), (0, 0, .070), (0, -.02, .04)), (c.dura, (-.014, -.450, .176), (0, 0, .064), (0, -.03, .04)), lente=44, f=12)


def botones(c):
    """«¿Que los agentes son cuatro clics?»: cuatro botones gordos; tú vas saltando de uno a otro y, a cada clic, de su caja sale disparado un claudito."""
    escenario((0, 0, .04), semilla=5, gira=-5, estante=.46)
    X = (-.063, -.021, .021, .063)
    ult = c.en("cuatro", si_no=1.86)
    Tc = [-.18, .50, 1.18, ult]
    caja("escalon", (.190, .056, .030), V.oscuro(), (0, .020, 0), r=.0014)
    for i, (x, t) in enumerate(zip(X, Tc)):
        b = V.boton((x, -.036, 0))
        V.pulsa(b, c, t)
        k = V.caja_sorpresa((x, .018, .030), .039, .030)
        mueve(k["tapa"], c, None, lambda s, t=t: (-(118 * bota((s - t - .03) / .55) if s > t + .03 else 0), 0, 0))
        mueve(k, c, None, lambda s, t=t: (0, 2.2 * math.exp(-9 * max(0, s - t)) * sen(48 * (s - t)) if s > t else 0, 0))
        o = claudito((x, .018, -.05), 0, .032, "feliz" if i % 2 else "normal")
        sube = lambda s, t=t: bota((s - t - .04) / .60) if s > t + .04 else 0
        mueve(o, c, lambda s, x=x, f=sube: (x, .018, .024 + .044 * f(s)), lambda s, i=i, t=t: (0, 5 * sen(7 * s + i) * (s > t + .4), 0))
        for l, e in (("i", 1), ("d", -1)):
            brazo(o, c, l, lambda s, t=t, e=e, i=i: (20 + (140 + 14 * sen(12 * s + i + e)) * _blando((s - t - .10) / .18), 0 + 14 * _blando((s - t - .10) / .2)))
        parpadea(o, c, .4 * i)
        m = V.muelle(.0085, .030, 6, .0011, "laton")
        m.location = (x, .018, 0)
        mueve(m, c, lambda s, x=x: (x, .018, .0305))
        _graba(m, -1 / FPS, scale=[(1, 1, max(.05, .02 + 1.26 * sube(n / FPS))) for n in range(-1, round(c.dura * FPS) + 3)])
    j, alto = tu((X[0], -.036, .015), 0, .055), .0151

    def va(t):
        P = [(X[0] - .046, -.050, .0)] + [(x, -.036, alto) for x in X]
        K = [Tc[0] - .36] + Tc
        for q in range(4):
            if t < K[q + 1]:
                return arco(P[q], P[q + 1], K[q + 1] - .34, K[q + 1], .034)(t)
        return np.array(P[4], float)
    hondo = lambda t: max(_blando((t - q + .03) / .05) * (1 - _blando((t - q - .16) / .14)) for q in Tc)
    aire = lambda t: max(sen(math.pi * min(1, max(0, (t - q + .34) / .34))) for q in Tc)
    mueve(j, c, lambda t: va(t) - (0, 0, .0052 * hondo(t)), lambda t: (0, 0, 14 * sen(3 * t)))
    mueve(j["entero"], c, None, lambda t: (-8 * aire(t) + 5 * hondo(t), 5 * aire(t), 0))
    fin = lambda t: _blando((t - Tc[3] - .08) / .16)
    for l in "id":
        brazo(j, c, l, lambda t: (20 + 95 * aire(t) + 140 * fin(t), 14 + 34 * aire(t) + 30 * fin(t)))
        s = -1 if l == "i" else 1
        mueve(j["pierna" + l], c, None, lambda t, s=s: (s * 34 * aire(t), 0, 0))
    k = recorrido(c, (0, (-.040, -.420, .130), (-.012, 0, .074), (-.05, -.02, .06)), (Tc[2], (-.006, -.440, .138), (-.004, 0, .076), (0, -.02, .06)), (c.dura, (.012, -.455, .135), (0, 0, .076), (.02, -.02, .06)), lente=46, f=10)
    sacude(k, *[(t, .0016) for t in Tc if t > 0])
