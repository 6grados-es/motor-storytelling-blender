"""Papel para «hackeé la app de su gimnasio»: el gimnasio desplegable de noche, su dueño con la sonrisa clavada con una chincheta, el ladrón de la linterna, los candados y todo lo que se guarda o se escapa.

Todo en metros, con la cartulina de `gente_papel`. En el edificio y los muebles, una unidad de dibujo es un milímetro; en las personas, medio.
"""
from types import SimpleNamespace

from taller import *
import numpy as np
from piezas import gente_papel as G
from piezas.botp_robot import K, claves, corte, lam, tachuela
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, Pieza, _canto, _hecha, _mezcla, _perfil, _cara, _paso, arco, aro, cartulina, contornos, cuelga, ficha, junta, losa, mancha, ovalo, pon, quita, rizo, tubo, vacio

VIVO, HONDO = "#F2B40C", "#B07A06"  # el amarillo de la linterna: lo único vivo
NOCHE, MURO, SOMBRA, MADERA = "#40577C", "#33486A", "#222D42", "#8C5E38"
MM = .001
LUZ = (1.0, .50, .022)
rad = math.radians


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def espejo(p):
    return [(-x, z) for x, z in p][::-1]


def agujero(p):
    return p[::-1]


def arcada(x0, x1, z0, z1, n=14):
    """Una ventana con arco de medio punto."""
    r, c = (x1 - x0) / 2, (x0 + x1) / 2
    return [(x0, z0), (x1, z0)] + [(c + r * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def disco(r, x=0, z=0, n=64):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def formas(f, caja_, paso=.3):
    return [c.tolist() for c in contornos(f, caja_, paso, .04, .8)]


def pz(nombre, capas, k=MM, plano="frente", en=(0, 0, 0), gira=(0, 0, 0)):
    """Láminas pegadas: capas = [(color, delante, detrás, polígonos)]; con detrás None, tinta impresa. La malla se comparte."""
    def hace():
        q = Pieza(plano)
        for c, a, z, ps in capas() if callable(capas) else capas:
            if z is None:
                q.tinta(ps, a, cartulina(c, .02, .4))
            else:
                q.lamina(ps, a, z, cartulina(c, .04), _canto(c), bisel=min(.17, (z - a) * .4))
        return q.malla(nombre, k)
    return obj(nombre, _hecha(("p114", nombre, k), hace), None, en, gira)


def esconde(o, t, antes=True):
    """`o` y lo suyo no se ven antes del segundo `t` (con antes=False, a partir de él)."""
    for q in (o, *o.children_recursive):
        clave(q, -2, hide_render=antes)
        clave(q, t, hide_render=not antes)


def pasa(o, canal, *q, modo="SINE"):
    """Claves de sitio: canal "x", "y", "z" (metros sobre donde está ahora)."""
    b = Vector(o.location)
    for t, v in q:
        d = Vector((0, 0, 0))
        setattr(d, canal, v)
        clave(o, t, location=b + d)
    ritmo(o, modo, "EASE_IN_OUT")
    return o


# ── la luz ─────────────────────────────────────────────────────────────
def vela(nombre="vela", fuerza=1.5):
    """Papel vegetal con luz detrás. Apagado es casi negro."""
    m = liso("#15181E", .7, nombre=nombre)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*LUZ, 1), fuerza
    return m


def fuerza_de(m, *q):
    """Enciende o apaga un papel vegetal: (segundo, fuerza)."""
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in q:
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)


def lampara(en, a, w, tam=.05, nombre="dentro", color=LUZ):
    """Un foco amarillo que no se ve en la foto."""
    o = foco(en, a, w, tam, 3000, nombre=nombre)
    o.data.color = color
    o.visible_camera = False
    return o


def vatios(o, *q):
    for t, v in q:
        o.data.energy = v
        o.data.keyframe_insert("energy", frame=1 + t * FPS)
    return o


def haz(en, a, w, grados=20, color=LUZ, suave=.12):
    """La linterna: un círculo de luz amarilla con el borde casi limpio."""
    l = D.lights.new("linterna", "SPOT")
    l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = w, color, rad(grados), suave, .0015
    o = obj_luz(l)
    o.location = en
    mira(o, a)
    return o


def obj_luz(l):
    o = D.objects.new(l.name, l)
    bpy.context.scene.collection.objects.link(o)
    return o


def apunta(o, *q):
    """El haz va de un punto a otro: (segundo, a dónde[, desde dónde])."""
    for t, a, *en in q:
        if en:
            o.location = en[0]
        mira(o, a)
        o.keyframe_insert("location", frame=1 + t * FPS)
        o.keyframe_insert("rotation_euler", frame=1 + t * FPS)
    ritmo(o, "SINE", "EASE_IN_OUT")
    return o


# ── el gimnasio ────────────────────────────────────────────────────────
def _levanta_pesas(x, z):
    f = junta([ovalo(0, 22, 2.7, 3.1), tubo((0, 18, 3.4), (0, 11, 2.7))] + [q for s in (-1, 1) for q in (tubo((s * .6, 11, 2.1), (s * 5, 6, 1.8), (s * 4.2, .8, 1.5)), tubo((s * 2.6, 17.6, 1.4), (s * 7.4, 20.4, 1.2), (s * 6.2, 28, 1.1)))], .5)
    b = junta([tubo((-13, 28.6, .6), (13, 28.6, .6))] + [q for s in (-1, 1) for q in (losa(s * 10.6, 28.6, 2, 10.5, .8), losa(s * 13, 28.6, 1.8, 7.4, .6))], .2)
    return pon(lambda X, Y: np.minimum(f(X, Y), b(X, Y)), x, z)


def _corredor(x, z):
    c = junta([tubo((-11, 1.4, 1.3), (9, 1.4, 1.3)), tubo((9, 1.4, 1), (11.6, 18, .8), (7.8, 19, .8))], .4)
    f = junta([ovalo(2.4, 28, 2.7, 3.1), tubo((1, 24, 2.9), (-1, 15, 2.5)), tubo((-1, 14, 2.1), (5.4, 11.6, 1.8), (3.6, 4.4, 1.3)), tubo((-1, 14, 2.1), (-4.8, 8.6, 1.8), (-10, 9.6, 1.2)), tubo((1, 23, 1.4), (5.4, 18.6, 1.2), (9, 21.6, 1)), tubo((0, 23, 1.4), (-5, 20.4, 1.2), (-6.4, 16, 1))], .5)
    return pon(lambda X, Y: np.minimum(f(X, Y), c(X, Y)), x, z)


PUERTA, ROSA = (13, 30), (84, 11)  # la puerta: medio ancho y alto recto; el óculo: altura y radio
VENTANA = (-65, -33, 15, 56)


def _media(s):
    """Media fachada, de x = −75 a 0 (o su reflejo): paredes, molduras y ventanas."""
    n, (d, h), (zr, r) = 12, PUERTA, ROSA
    ar = lambda q: [(-q * math.cos(math.pi / 2 * i / n), h + q * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    ro = lambda q: [(-q * math.sin(math.pi * i / n), zr - q * math.cos(math.pi * i / n)) for i in range(n + 1)]
    muro = [(-75, 0), (-d, 0), *ar(d), *ro(r), (0, 118), (-24, 118), (-24, 106), (-46, 106), (-46, 96), (-75, 96)]
    alt = [arcada(-64, -52, 65, 85), arcada(-44, -32, 65, 85)]
    v0, v1, w0, w1 = VENTANA
    x = [(NOCHE, 0, 2, [muro, agujero(arcada(*VENTANA)), *[agujero(q) for q in alt]]),
         (SOMBRA, -1.9, 0, [rect(-76, 0, -17, 7)]),
         (HUESO, -1.1, 0, [rect(-75, 7, -70.4, 94)]), (HUESO, -1.1, 0, [rect(-27.4, 7, -22.8, 104)]),
         (HUESO, -2.2, 0, [rect(-77, 93.6, -45.4, 98)]), (HUESO, -2.2, 0, [rect(-48, 103.8, -23.4, 108.2)]), (HUESO, -2.2, 0, [rect(-26, 115.8, 0, 120.4)]),
         (CREMA, -1.5, 0, [arcada(v0 - 2.6, v1 + 2.6, w0 - 2.6, w1 + 2.6), agujero(arcada(v0, v1, w0, w1))]), (HUESO, -3, 0, [rect(v0 - 4, w0 - 4.6, v1 + 4, w0 - 2)]),
         *[(CREMA, -1.4, 0, [arcada(a - 1.8, b + 1.8, 63.2, 86.8), agujero(arcada(a, b, 65, 85))]) for a, b in ((-64, -52), (-44, -32))],
         *[(HUESO, -2.2, 0, [rect(a - 2.6, 61.4, b + 2.6, 63.4)]) for a, b in ((-64, -52), (-44, -32))],
         (HUESO, -1.9, 0, [[(-d - 3.6, 0), (-d, 0), *ar(d), *ar(d + 3.6)[::-1]]]),
         (CREMA, -1.7, 0, [[*ro(r)[::-1], *ro(r + 3.2)]]),
         (CREMA, .3, 1.3, [rect(-65, 39.4, -33, 40.6)]), *[(CREMA, .3, 1.3, [rect(c - .5, 65, c + .5, 84.6)]) for c in (-58, -38)], *[(CREMA, .5, 1.2, [rect(a, 75, b, 76)]) for a, b in ((-64, -52), (-44, -32))]]
    if s > 0:
        x = [(c, a, z, [espejo(q) for q in ps]) for c, a, z, ps in x]
    return x


def _pesa_techo():
    q = [(HUESO, -2.6, 2.6, [rect(-24, 10.6, 24, 14.4)])]
    for s in (-1, 1):
        for x, w, h, c in ((17, 6, 25, CREMA), (23.6, 5, 19, TOSTADO), (28.6, 3.4, 11, CREMA)):
            q.append((c, -4.4, 4.4, formas(losa(s * x, 12.5, w, h, 1.8), (-34, -3, 34, 28))))
    return q + [(MURO, -1.6, 1.6, [rect(-8, -2, -5, 11)]), (MURO, -1.6, 1.6, [rect(5, -2, 8, 11)])]


def gimnasio(en=(0, 0, 0), gira=0, escala=1.0, luz=1.5, cuerpo=True, dentro=False, detras=False, gente=True):
    """El gimnasio: 15 cm de ancho y 12 de alto, más la pesa del tejado. Mira a −y y la fachada está en y = 0.

    Devuelve sus partes: p, media (izquierda y derecha: giran en z por su borde de fuera y se abre entero), hoja (las dos puertas), pesa, panal, vela (la luz de las ventanas), alza (lo que se levanta como un desplegable).
    `dentro`: detrás de la fachada hay un archivo lleno de fichas. `detras`: el archivo mira hacia atrás y no hay pared."""
    g = SimpleNamespace(p=vacio("gimnasio", en, gira), media=[], hoja=[], alza=[], lados=[])
    g.p.scale = (escala,) * 3
    v = g.vela = vela("ventana", luz)
    fr = vacio("frente")
    cuelga(g.p, fr)
    g.frente = fr
    g.alza.append(fr)
    for s in (-1, 1):
        m = vacio("media", (s * .075, 0, 0))
        d = vacio("d", (-s * .075, 0, 0))
        cuelga(fr, m), cuelga(m, d)
        cuelga(d, pz(f"media{s}", lambda s=s: _media(s)))
        for a, b, z0, z1 in ((-66, -32, 14, 57), (-65, -51, 64, 86), (-45, -31, 64, 86), (-11.6, -.05, 72, 96)):
            a, b = (a, b) if s < 0 else (-b, -a)
            cuelga(d, caja("papel-vegetal", ((b - a) * MM, .0004, (z1 - z0) * MM), v, ((a + b) / 2 * MM, .0031, z0 * MM), r=.00004))
        if gente:
            f = _levanta_pesas(-49, 15) if s < 0 else _corredor(49, 15)
            cuelga(d, pz(f"silueta{s}", lambda f=f, s=s: [("#1A2130", 1.5, 2.3, formas(f, (-68, 13, -31, 58) if s < 0 else (31, 13, 68, 58), .25))]))
        h = vacio("hoja", (s * .0127, .0004, 0))
        x = [(MADERA, 0, 1.4, [[(-12.6, .4), (-.25, .4), (-.25, 42.6), *[(-12.6 * math.sin(math.pi / 2 * i / 10), 30 + 12.6 * math.cos(math.pi / 2 * i / 10)) for i in range(1, 11)]]]),
             (_mezcla(MADERA, "#FFFFFF", .16), -.7, 0, [rect(-10.6, 4, -4, 15)]), (_mezcla(MADERA, "#FFFFFF", .16), -.7, 0, [rect(-10.6, 18, -4, 30)]), (HUESO, -2.4, 0, [rect(-2.7, 15, -1.3, 25)])]
        x = [(c, a, z, [[(px + 12.7, pz_) for px, pz_ in q] for q in ps]) for c, a, z, ps in x]
        if s > 0:
            x = [(c, a, z, [espejo(q) for q in ps]) for c, a, z, ps in x]
        cuelga(h, pz(f"hoja{s}", x))
        cuelga(d, h)
        g.media.append(m), g.hoja.append(h)
    if not dentro:
        g.hueco = caja("hueco", (.028, .0004, .046), v, (0, .0075, 0), r=.00004)
        cuelga(fr, g.hueco)
    pe = g.pesa = vacio("pesa", (0, .004, .1195))
    cuelga(pe, pz("pesa-techo", _pesa_techo))
    cuelga(g.p if dentro else fr, pe)
    if cuerpo:
        c = cartulina(MURO, .03)
        for s in (-1, 1):
            l = caja("lado", (.0016, .052, .094), c, (s * .0735, .0285, 0), r=.0002)
            cuelga(g.p, l), g.lados.append(l)
        t = caja("techo", (.150, .0535, .0016), c, (0, .0285, .094), r=.0002)
        cuelga(g.p, t), g.lados.append(t)
        if dentro:
            al = caja("remate", (.050, .0016, .024), c, (0, .0040, .0955), r=.0002)
            cuelga(g.p, al)
        if not detras:
            g.lados.append(caja("fondo", (.147, .0016, .094), c, (0, .0540, 0), r=.0002))
            cuelga(g.p, g.lados[-1])
    if dentro or detras:
        g.panal = panal()
        g.panal.location = (0, .040, 0) if dentro else (0, .020, 0)
        g.panal.rotation_euler.z = 0 if dentro else math.pi
        cuelga(g.p, g.panal)
    return g


def panal(cols=6, filas=5, luz=1.5):
    """El archivo de los clientes: una estantería de casillas con papel vegetal detrás y fichas asomando. Mira a −y."""
    p, w, h, a = vacio("panal"), 146, 92, random.Random(3)
    cw, ch = w / cols, (h - 2) / filas
    hu = [(-w / 2 + cw * i + 1.3, 1.6 + ch * j + 1.3, -w / 2 + cw * (i + 1) - 1.3, 1.6 + ch * (j + 1) - 1.3) for i in range(cols) for j in range(filas)]
    cuelga(p, pz(f"panal{cols}x{filas}", [(TOSTADO, 0, 9, [rect(-w / 2, 0, w / 2, h), *[agujero(rect(*q)) for q in hu]])]), caja("luz-panal", (w * MM, .0004, h * MM), vela("panal", luz), (0, .0093, 0), r=.00004))
    p["huecos"] = [x * MM for q in hu for x in q]
    for i, (x0, z0, x1, z1) in enumerate(hu):
        for j in range(3):
            o = ficha(i * 3 + j, ((x0 + x1) / 2 * MM + a.uniform(-.0012, .0012), .0012 + .0022 * j, z0 * MM + .0064), a.uniform(-5, 5), True)
            o.rotation_euler.y = rad(a.uniform(-5, 5))
            o.scale = (.52,) * 3
            cuelga(p, o)
    return p


def despliega(g, t, dura=.6, de=-88, otros=()):
    """El edificio se levanta de la página: cada pared por su bisagra, a la vez, con un poco de rebote."""
    q = [(0, de), (.55, 7), (.75, -3.5), (.9, 1.2), (1, 0)]
    for o in (*g.alza, *otros):
        z = o.rotation_euler.z
        for u, a in q:
            clave(o, t + dura * u, rotation_euler=(rad(a), 0, z))
        ritmo(o, "SINE", "EASE_IN_OUT")
    for o in g.lados:
        esconde(o, t + dura * .52)
    return g


# ── el libro y su noche ────────────────────────────────────────────────
LOMO = .0092  # a qué altura queda la página


def libro(en=(0, 0, 0), ancho=.25, fondo=.19, color=SOMBRA):
    """Un libro abierto y grande: tapas de noche y hojas de cartulina con su valle en el medio. Encima, z = LOMO."""
    p, W, F = vacio("libro", en), ancho / 2 / MM, fondo / 2 / MM

    def capas():
        q = [(color, -F - 4, F + 4, [rect(-W - 4, 0, W + 4, 2)])]
        for j in range(6):
            w, z = W - .7 * abs(j - 2.5) - (j * 7 % 3) * .5, 2.1 + 1.2 * j
            xs = [w * (i / 26) ** 1.7 for i in range(27)]
            f = lambda x, z=z: z - (z - 2) * .8 * math.exp(-x / 5)
            for s in (-1, 1):
                a = [(s * x, f(x)) for x in xs] + [(s * x, f(x) + 1.1) for x in xs[::-1]]
                q.append((("#E2D2B0", "#D6C49F")[j % 2], -F + (j % 3) * .4, F - (j % 2) * .5, [a if s > 0 else a[::-1]]))
        return q
    return cuelga(p, pz(f"libro{ancho}{fondo}", capas))


def horizonte(en=(0, .078, LOMO)):
    """La ciudad de noche recortada, con su luna, en la última lámina del desplegable."""
    p, r, x, q = vacio("horizonte", en), random.Random(6), -112, [(-112, 0), (112, 0)]
    pts = []
    while x < 112:
        w, h = r.uniform(12, 24), r.uniform(34, 74) + abs(x) * .10
        pts += [(x, h), (min(112, x + w), h)]
        x += w
    luna = quita(ovalo(76, 122, 12.5), ovalo(82, 126, 11))
    est = junta([G.estrella5(a, b, c, .42) for a, b, c in ((-88, 124, 4), (-66, 138, 3), (52, 140, 3.2), (98, 104, 3.4), (-98, 98, 3))], .1)
    cuelga(p, pz("horizonte", lambda: [("#2B3850", 0, 1.4, [q + pts[::-1]])]), pz("luna", lambda: [(HUESO, 0, 1.4, formas(luna, (50, 100, 100, 145))), (CREMA, 0, 1.2, formas(est, (-110, 90, 110, 150)))]))
    for a, b in ((76, 134), (-88, 128), (-66, 141), (52, 143), (98, 107), (-98, 101)):
        cuelga(p, G._palo("hebra", (a * MM, .0006, b * MM), (a * MM, .0006, .42), .00014, G.metal("#6E7176", .4, .08)))
    return p


def jardin(en=(0, -.016, LOMO), farolas=True, luz=1.6):
    """Setos y dos farolas delante de la fachada."""
    p = vacio("jardin", en)
    seto = lambda x, k, s: pon(junta([rizo(0, 5, 9, 6.4, 11, .3), rizo(9, 3.4, 6.4, 4.8, 9, .3), losa(4, 0, 22, 4, 1)], 1), x, 0, k, 0, s < 0)
    cuelga(p, pz("setos", lambda: [("#4C6355", 0, 1.3, formas(lambda X, Y: np.maximum(np.minimum(seto(-62, 1, 1)(X, Y), seto(62, 1, -1)(X, Y)), -Y), (-90, -2, 90, 16)))]))
    for s in (-1, 1) if farolas else ():
        x = s * .029
        cuelga(p, G._palo("farola", (x, -.006, 0), (x, -.006, .034), .0008, cartulina(SOMBRA)), obj("globo", G._torno("globo114", [(0, 0), (.0016, .0002), (.0034, .0022), (.0038, .0045), (.0030, .0068), (.0012, .0080), (0, .0081)], vela("farola", luz), 32), None, (x, -.006, .034)))
    return p


# ── los datos que se escapan ───────────────────────────────────────────
def vuela(os, sale, dura, suelo=LOMO, freno=2.2, cae=.34, semilla=5, paso=.09):
    """Cosas de papel que salen disparadas, se frenan en el aire y planean hasta el suelo. `sale(i, r)` → (desde, velocidad, segundo en que sale)."""
    r = random.Random(semilla)
    for i, o in enumerate(os):
        a, v, t0 = sale(i, r)
        a, v = Vector(a), Vector(v)
        g = [r.uniform(-1.7, 1.7) for _ in range(3)]
        g0 = [r.uniform(-1, 1) + math.pi / 2, r.uniform(-.8, .8), r.uniform(-1, 1)]
        t, posado, fin = 0, False, (r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(-3, 3))
        n = max(2, int((dura + .1 - t0) / paso) + 2)
        for j in range(n):
            t = paso * j
            e = (1 - math.exp(-freno * t)) / freno
            q = a + v * e + Vector((.008 * math.sin(5 * t + i) * min(1, t * 2), 0, -cae * t * t / (1 + 1.5 * t)))
            if q.z < suelo + .0012:
                q.z = suelo + .0008 + .00035 * (i % 9)
                clave(o, t0 + t, location=q, rotation_euler=fin)
                posado = True
                break
            clave(o, t0 + t, location=q, rotation_euler=[b + 3.0 * c * e * freno / 1.4 for b, c in zip(g0, g)])
        ritmo(o, "LINEAR")
        clave(o, -4, hide_render=True), clave(o, t0, hide_render=False)


def sobre(en=(0, 0, 0), gira=0, ancho=.020, de_pie=True, sello=VIVO):
    """Un sobre con su solapa y un sello redondo."""
    w, h = 20, 13
    o = pz(f"sobre{de_pie}{sello}", [(HUESO, -.5, 0, [rect(-w / 2, -h / 2, w / 2, h / 2)]), (TOSTADO, -.85, -.5, [[(-w / 2 + .3, h / 2 - .2), (0, -1.2), (w / 2 - .3, h / 2 - .2)]]), (sello, -1.25, -.85, [disco(1.9, 0, -.6, 28)])], plano="frente" if de_pie else "suelo", en=en, gira=(0, 0, gira))
    o.scale = (ancho / .020,) * 3
    return o


# ── los candados, la llave y la caja fuerte ────────────────────────────
def candado(en=(0, 0, 0), gira=0, escala=1.0):
    """Un candado de cartulina amarilla de 16 mm. Su origen es donde el arco toca de lo que cuelga. Devuelve (padre, arco)."""
    p = vacio("candado", en, gira)
    p.scale = (escala,) * 3
    ojo = junta([ovalo(0, -12.4, 1.7), tubo((0, -12.4, .8), (0, -16.4, 1.1))], .2)
    cuelga(p, pz("candado", lambda: [(VIVO, -2.4, 1.6, formas(losa(0, -13.4, 16, 12.4, 2.6), (-10, -22, 10, -4), .25)), (_mezcla(VIVO, "#FFFFFF", .22), -3.1, -2.4, formas(losa(0, -13.4, 12.6, 9, 1.8), (-10, -22, 10, -4), .25)), (TINTA, -3.1, None, formas(ojo, (-4, -20, 4, -8), .15))]))
    f = junta([arco(0, -4.4, 5, 0, 180, 1.25), tubo((-5, -4.4, 1.25), (-5, -9.6, 1.25)), tubo((5, -4.4, 1.25), (5, -8.4, 1.25))], .1)
    a = pz("arco-candado", lambda: [("#C9CCCF", -1.5, .9, formas(f, (-9, -13, 9, 4), .2))])
    cuelga(p, a)
    return p, a


def llave(en=(0, 0, 0), gira=0, escala=1.0):
    """Una llave de cartulina amarilla de 34 mm, colgada por su ojo (el origen); baja en vertical."""
    p = vacio("llave", en, gira)
    p.scale = (escala,) * 3
    f = quita(junta([ovalo(0, -4, 7), losa(0, -20, 3.2, 26, .6), losa(3.4, -31, 5, 2.6, .4), losa(2.8, -26, 4, 2.6, .4), losa(0, -12.6, 6.4, 2, .6)], .4), ovalo(0, -2.4, 3.4))
    cuelga(p, pz("llave", lambda: [(VIVO, -1, 1, formas(f, (-10, -36, 10, 6), .25))]))
    return p


def servidor(en=(0, 0, 0), gira=0, luz=1.4):
    """Un armario de servidores hecho caja fuerte: rejillas con sus luces y, en el medio, una puerta redonda. Devuelve (padre, puerta, volante, dónde está el hueco)."""
    p, w, h = vacio("servidor", en, gira), 78, 138
    z = 66
    q = [("#5B6675", 0, 4, [rect(-w / 2, 0, w / 2, h), agujero(disco(21, 0, z))]), (SOMBRA, -1.6, 0, [rect(-w / 2 - 2, 0, w / 2 + 2, 6)]), (SOMBRA, -1.6, 0, [rect(-w / 2 - 2, h - 5, w / 2 + 2, h)]), (HUESO, -1.4, 0, [disco(25, 0, z), agujero(disco(21, 0, z))])]
    for j, z0 in enumerate((11, 23, 100, 112, 124)):
        q += [("#3C4655", -1.2, 0, [rect(-34, z0, 34, z0 + 9)])] + [("#1B212B", -1.3, None, [rect(-14 + 6 * i, z0 + 2, -11 + 6 * i, z0 + 7)]) for i in range(7)]
    cuelga(p, pz("servidor", q), caja("cuerpo", (w * MM, .060, h * MM), cartulina("#4A5463", .03), (0, .0342, 0), r=.0006))
    v = vela("testigo", luz)
    for j, z0 in enumerate((11, 23, 100, 112, 124)):
        for i in range(2 + j % 2):
            cuelga(p, obj("testigo", G._torno("testigo114", [(0, 0), (.0016, 0), (.0016, .0006), (.0010, .0011), (0, .0012)], v, 20), None, ((-30 + 5 * i) * MM, -.0012, (z0 + 4.5) * MM), (90, 0, 0)))
    hu = obj("hueco", G._torno("hueco114", [(.021, 0), (.021, -.0040), (.0205, -.0041), (0, -.0041)], vela("hueco", 1.2), 64), None, (0, 0, z * MM), (90, 0, 0))
    cuelga(p, hu)
    d = vacio("puerta", (.0235, -.0016, z * MM))
    rad_ = [tubo((0, 0, 1.3), (11 * math.cos(a), 11 * math.sin(a), 1.1)) for a in [math.pi / 3 * i for i in range(6)]]
    cuelga(d, pz("puerta-redonda", lambda: [("#8D98A6", -5, 0, [[(x - 23.5, y) for x, y in disco(22.5)]]), ("#AEB7C2", -6.4, -5, [[(x - 23.5, y) for x, y in disco(17)]]), *[(HUESO, -6.2, -5, [disco(1.3, -23.5 + 19.6 * math.cos(a), 19.6 * math.sin(a), 20)]) for a in [math.pi / 4 * i for i in range(8)]]]))
    m = vacio("volante", (-.0235, -.0066, 0))
    cuelga(m, pz("volante", lambda: [(HUESO, -3.4, -1.6, formas(junta([aro(0, 0, 11.4, 1.5), *rad_, ovalo(0, 0, 3)], .8), (-15, -15, 15, 15))), (KRAFT, -1.6, 0, [disco(2.6, n=30)])]))
    cuelga(d, m)
    cuelga(p, d)
    return p, d, m, Vector((0, .002, z * MM))


def cadena(a, b, n=9, color="#C9CCCF"):
    """Eslabones de cartulina de `a` a `b` (y constante), uno de cara y otro de canto."""
    p, a, b = vacio("cadena"), Vector(a), Vector(b)
    d = (b - a) / n
    an, k = math.atan2(d.z, d.x), d.length / MM
    f = quita(losa(0, 0, k * 1.5, k * .86, k * .42), losa(0, 0, k * .86, k * .30, k * .14))
    for i in range(n):
        o = pz(f"eslabon{k:.1f}", lambda: [(color, -.7, .7, formas(f, (-k, -k, k, k), .2))], en=a + d * (i + .5))
        o.rotation_mode = "XYZ"
        o.rotation_euler = (rad(65 if i % 2 else 0), -an, 0)
        cuelga(p, o)
    return p


# ── el archivador ──────────────────────────────────────────────────────
def archivador(cols=4, filas=5, w=.036, h=.027, en=(0, 0, 0)):
    """Una pared de cajones, cada uno con sus fichas dentro. Devuelve (padre, cajones [(vacío, x, z)]): se abren llevándolos a −y."""
    p, cs, a = vacio("archivador", en), [], random.Random(4)
    W, Hh = cols * w + .008, filas * h + .008
    cuelga(p, caja("mueble", (W, .046, Hh), cartulina(SOMBRA, .03), (0, .0245, 0), r=.0008), caja("copete", (W + .008, .054, .005), cartulina(MURO, .03), (0, .021, Hh), r=.0008))
    X, Z = w / MM - 2.4, h / MM - 2.4
    fr = lambda: [(NOCHE, -2, 0, formas(losa(0, Z / 2, X, Z, 1), (-X, -2, X, Z + 2), .4)), (HUESO, -2.7, -2, [rect(-6.4, Z * .66, 6.4, Z * .66 + 4.6)]), ("#6B6056", -2.75, None, [rect(-4.4, Z * .66 + 1.9, 4.4, Z * .66 + 2.7)]), (TOSTADO, -4.6, -2, formas(quita(losa(0, Z * .44, 11, 4.4, 2), losa(0, Z * .44 - .3, 7, 1.7, .8)), (-8, 0, 8, Z), .25))]
    for j in range(filas):
        for i in range(cols):
            x, z = (i - (cols - 1) / 2) * w, .004 + j * h + .0012
            c = vacio("cajon", (x, 0, z))
            cuelga(c, pz(f"frente{w}{h}", fr), caja("fondo", ((X - 3) * MM, .040, .0012), cartulina(KRAFT, .03), (0, .0205, .001), r=.0002), *[caja("lado", (.0010, .040, Z * .62 * MM), cartulina(KRAFT, .03), (s * (X / 2 - 1.5) * MM, .0205, .001), r=.0002) for s in (-1, 1)])
            for k in range(6):
                o = ficha(i * 5 + j * 3 + k, (a.uniform(-.001, .001), .004 + .0045 * k, .0200 + a.uniform(-.001, .0014)), a.uniform(-3, 3), True)
                o.scale = (.74,) * 3
                cuelga(c, o)
            cuelga(p, c)
            cs.append((c, x, z + Z * .44 * MM))
    return p, cs


# ── el ladrón ──────────────────────────────────────────────────────────
PIEL, GORRO, RAYA = "#D3A678", "#33486A", "#33486A"


def _cabeza_ladron(x, y, k=1.32, gira=0):
    """De perfil, mirando a la derecha: gorro, antifaz y un ojo muy abierto."""
    P_ = lambda f: pon(f, x, y, k, gira)
    c = _perfil(0, 0)
    return [(PIEL, 0, P_(c)), (GORRO, 1, P_(junta([mancha((-7.4, 1.4), (-6.8, 6.6), (-2.4, 9.8), (3, 9.2), (6.2, 5.4), (6.4, 3), (0, 1.6)), ovalo(-2.6, 11, 2)], .5))), (_mezcla(GORRO, "#FFFFFF", .16), 2, P_(tubo((-7.2, 1.8, 1.4), (0, 2.2, 1.4), (6.7, 3.8, 1.4)))),
            ("#17130F", 1, P_(lambda X, Y: np.maximum(np.abs(Y + 1.1 - X * .06) - 2.1, c(X, Y) + .1))), (HUESO, 2, P_(ovalo(3.2, -.8, 1.75, 1.9))), ("#17130F", 3, P_(ovalo(4, -.8, .85)), "tinta")]


def _rayas(f, paso=6.2, g=.3):
    return lambda X, Y: np.maximum(f(X, Y) + .1, np.abs((Y - X * g) % paso - paso / 2) - paso * .24)


def _espeja(capas):
    return [(c, p, (lambda f: lambda X, Y: f(-X, Y))(f), *t) for c, p, f, *t in capas]


def ladron(pose="acecha", en=(0, 0, 0), gira=0, escala=1.0, izq=False, linterna=True):
    """El ladrón que trabaja para ti: antifaz, gorro y camiseta de rayas, de perfil. 45 mm de alto. Mira a la derecha, o a la izquierda con `izq`.

    `pose`: "acecha" (de puntillas, con un brazo que gira) o "tira" (echado hacia atrás, tirando de algo). Devuelve: p, fig (lo que se tumba), brazo (gira en y; None si tira), mano (dónde tiene la mano, en metros desde p)."""
    b, s = SimpleNamespace(p=vacio("ladron", en, gira), brazo=None), -1 if izq else 1
    b.p.scale = (escala,) * 3
    b.fig = vacio("fig")
    cuelga(b.p, b.fig)
    ropa, bota = "#2A2F38", "#17130F"
    if pose == "acecha":
        t = mancha((-10, 44), (-9.6, 56), (-5, 67), (3, 69.6), (9, 64), (7.4, 53), (3, 43, 1), (-4, 41))
        pa = junta([tubo((-3, 45, 6.8), (10, 31, 4.8), (4.6, 10, 3.2)), tubo((-4, 45, 6.8), (-9, 27, 4.8), (-21, 15, 3.2))], 1.5)
        zs = [tubo((4.4, 4.4, 3), (12, 2.4, 2.4)), tubo((-23, 13.4, 3), (-18.6, 7, 2.5))]
        at = _capa_brazo((-3, 63), (-14, 52), (-8, 41))
        q = [(HUESO, -1, at[0]), (RAYA, -.6, _rayas(at[0])), (PIEL, -1, at[1]), (bota, 0, junta(zs, .5)), (ropa, 1, pa), (HUESO, 1.6, t), (RAYA, 2, _rayas(t)), *[(c, p + .6, f, *z) for c, p, f, *z in _cabeza_ladron(8.6, 79)]]
        b.brazo = vacio("brazo", (s * 3 * K, -5.6 * K, 62 * K))
        m = tubo((0, 0, 4), (9, -5, 3.5), (18, -1, 2.8))
        r = [(HUESO, 0, m), (RAYA, .6, _rayas(m, 5.6, -2)), (PIEL, 0, tubo((19.6, -.4, 2.9), (22, .2, 2.7)))]
        if linterna:
            r += [(VIVO, 1, junta([tubo((16, .2, 2.7), (29, 1.4, 2.7)), mancha((28, -2.6, 1), (34, -5, 1), (33.2, 8.4, 1), (27.4, 5.2, 1))], .3)), (HONDO, 2, losa(31.4, 1.6, 1.2, 11, .4), "tinta"), (HUESO, 1, mancha((34, -4.8, 1), (35.6, -4.8, 1), (34.8, 8.4, 1), (33.2, 8.4, 1)))]
        cuelga(b.brazo, lam(f"brazo-ladron{s}{linterna}", _espeja(r) if izq else r, caja=(-40, -14, 40, 14), paso=.3))
        cuelga(b.fig, b.brazo)
        b.mano = Vector((s * 24 * K, 0, 62 * K))
    else:
        t = mancha((-13, 30), (-20, 44), (-24, 56), (-19, 63), (-11, 61), (-7, 51), (-2, 38), (-4, 30))
        pa = junta([tubo((-8, 33, 6.8), (6, 27, 4.8), (12, 9, 3.2)), tubo((-9, 33, 6.8), (-4, 17, 4.8), (3, 7, 3.2))], 1.5)
        zs = [tubo((12.6, 4.4, 3), (19, 5.6, 2.4)), tubo((3.4, 3.2, 3), (10, 2.4, 2.4))]
        m = tubo((-17, 57, 4), (-5, 50, 3.4), (9, 45, 2.8))
        q = [(bota, 0, junta(zs, .5)), (ropa, 1, pa), (HUESO, 1.6, t), (RAYA, 2, _rayas(t, 6.2, -.4)), *[(c, p + .6, f, *z) for c, p, f, *z in _cabeza_ladron(-17.6, 73, 1.32, 12)], (HUESO, 3, m), (RAYA, 3.4, _rayas(m, 5.6, 2)), (PIEL, 3.2, tubo((10.4, 44.6, 3), (13.4, 44, 2.8)))]
        b.mano = Vector((s * 14 * K, -.0026, 44 * K))
    cuelga(b.fig, lam(f"ladron-{pose}{s}", _espeja(q) if izq else q, caja=(-46, -2, 46, 98), paso=.35), G._palo("alambre", (-s * .003, .0014, 0), (-s * .003, .0014, .022), .0004, G.metal("#8B8F94", .35, .08)))
    return b


def _capa_brazo(a, b, c):
    return tubo((*a, 4), (*b, 3.4), (*c, 2.8)), tubo((*c, 2.9), (c[0] + 2, c[1] - 2, 2.7))


# ── el amigo, dueño del gimnasio ───────────────────────────────────────
TEZ, PELO = "#DDB083", "#4A342A"


def amigo(en=(0, 0, 0), gira=0, escala=1.0, piernas=False):
    """El dueño del gimnasio: cinta en el pelo, barba, camiseta de tirantes y una boca clavada con una chincheta, que del revés es una boca triste.

    Con escala 1, el busto mide 53 mm. Partes: raiz, cabeza, boca (gira en y), ceja, ojo, pupila, parpado (los ojos cerrados de risa), brazo, codo."""
    b = SimpleNamespace(p=vacio("amigo", en, gira), ceja=[], ojo=[], pupila=[], parpado=[], brazo=[], codo=[])
    b.p.scale = (escala,) * 3
    u = lambda x, z, q=0.0: (x * K, -q * 1.5 * K, z * K)
    al = 26 if piernas else 0
    b.raiz = vacio("raiz", (0, 0, al * K))
    os_ = _mezcla(TEZ, "#000000", .14)
    cu = mancha((-31, 37), (-22, 43.4), (-8, 45), (8, 45), (22, 43.4), (31, 37), (28, 22), (21, 9), (20, 0, 1), (-20, 0, 1), (-21, 9), (-28, 22))
    ca = quita(cu, ovalo(0, 47, 12.6, 15), ovalo(34, 35, 11.6, 17), ovalo(-34, 35, 11.6, 17))
    cuelga(b.raiz, lam("busto-amigo", [(TEZ, 0, cu), (NOCHE, 1, ca), (HUESO, 2, lambda X, Y: np.maximum(ca(X, Y) + .2, -(ca(X, Y) + 1.8)), "tinta"), (HUESO, 2, junta([losa(0, 17, 13, 1.9, .6), *[losa(s * 7.6, 17, 2.4, 9, .8) for s in (-1, 1)], *[losa(s * 10.8, 17, 2, 6, .7) for s in (-1, 1)]], .2))], caja=(-40, -2, 40, 54)))
    if piernas:
        for s in (-1, 1):
            cuelga(b.p, lam(f"pierna-amigo{s}", [(TEZ, -1, tubo((s * 10, 28, 5.6), (s * 11, 6, 3.8))), ("#2A2F38", 0, mancha((s * 1 - 9.6 + s * 9, 29, 1), (s * 1 + 9.6 + s * 9, 29, 1), (s * 11 + 8.4, 14, 1), (s * 11 - 8.4, 14, 1))), (HUESO, 0, mancha((s * 11 - 5, 6), (s * 11 + 5, 6), (s * 14 + 6, 1.4), (s * 14 + 6, 0, 1), (s * 11 - 7, 0, 1)))], caja=(-36, -2, 36, 34)))
    c = b.cabeza = vacio("cabeza", u(0, 43))
    ca = mancha((0, 59), (17, 55), (25, 41), (24.4, 24), (18, 9), (8, 3), (-8, 3), (-18, 9), (-24.4, 24), (-25, 41), (-17, 55))
    ba = quita(corte(lambda X, Y: ca(X, Y) - .5, hasta=23.4), ovalo(0, 27, 18.5, 9), ovalo(0, 15.4, 14.4, 8.6))
    pe = corte(lambda X, Y: ca(X, Y) - 1.4, desde=45.6)
    cuelga(c, lam("cabeza-amigo", [(os_, -1.4, losa(0, 0, 17, 16, 3)), (os_, -.6, junta([ovalo(-25.6, 30, 4.4, 6.4), ovalo(25.6, 30, 4.4, 6.4)])), (TEZ, 0, ca), (PELO, 1, ba), (PELO, .8, junta([pe, rizo(-10, 57, 10, 7.4, 8, .4), rizo(7, 59, 12, 8.4, 9, .4), losa(-24, 38, 3, 12, 1), losa(24, 38, 3, 12, 1)], 1)),
                                    (HUESO, 1.8, lambda X, Y: np.maximum(ca(X, Y) - 1.6, np.abs(Y - 46.4 + X * X * .003) - 3.5)), (os_, 2, ovalo(0, 24.6, 4, 4.4)), (_mezcla(TEZ, "#A33B22", .26), 1, junta([ovalo(-15.6, 22.6, 3.6, 2.6), ovalo(15.6, 22.6, 3.6, 2.6)]), "tinta")], caja=(-34, -10, 34, 72)))
    for s in (-1, 1):
        o, pu, ce, pa = vacio("ojo", u(s * 10.6, 32.4, 1)), vacio("pupila", u(0, 0, 1)), vacio("ceja", u(s * 10.8, 41, 2.4)), vacio("parpado", u(s * 10.6, 32.4, 2.6))
        cuelga(pu, lam("pupila-amigo", [("#17130F", 0, ovalo(0, 0, 2.7)), (HUESO, 1, ovalo(.9, 1, .8), "tinta")], paso=.2))
        cuelga(o, lam("ojo-amigo", [(HUESO, 0, ovalo(0, 0, 6))], paso=.25), pu)
        cuelga(ce, lam("ceja-amigo", [(PELO, 0, tubo((-5.4, -.5, 1.3), (0, .8, 1.6), (5.4, -.5, 1.3)))], paso=.25))
        cuelga(pa, lam("parpado-amigo", [(TEZ, 0, ovalo(0, 0, 6.9)), ("#17130F", 1, arco(0, -3.4, 5, 18, 162, 1.05), "tinta")], paso=.2))
        for q in (pa, *pa.children_recursive):
            q.hide_render = True
        cuelga(c, o, ce, pa)
        b.ojo.append(o), b.pupila.append(pu), b.ceja.append(ce), b.parpado.append(pa)
    b.boca = vacio("boca", u(0, 14.6, 2.2))
    d = lambda g: corte(ovalo(0, 5, 12.6 - g, 11.4 - g), hasta=5 - g * .8)
    cuelga(b.boca, lam("boca-amigo", [("#17130F", 0, d(0)), (HUESO, 1, corte(d(1), 1.6)), ("#A9584C", 1, lambda X, Y: np.maximum(d(1.2)(X, Y), ovalo(0, -5.4, 6.4, 3.6)(X, Y)))], paso=.2), tachuela(u(0, .4, 2), 1.0))
    cuelga(c, b.boca)
    for s in (-1, 1):
        a, co = vacio("brazo", u(s * 28, 36.4, 1.4)), vacio("codo", u(0, -17, 1))
        cuelga(a, lam("alto-amigo", [(TEZ, 0, tubo((0, 0, 6.6), (0, -9, 6.4), (0, -17, 5)))]), co)
        cuelga(co, lam("bajo-amigo", [(TEZ, 0, tubo((0, 0, 5), (0, -14, 3.6))), (HUESO, .6, losa(0, -12, 8.8, 4, 1)), (TEZ, 0, junta([ovalo(0, -19, 4.4, 4.8), tubo((-3, -17, 1.6), (-5, -20.6, 1.4))], 1))]))
        a.rotation_euler.y, co.rotation_euler.y = rad(-s * 12), rad(s * 4)
        cuelga(b.raiz, a)
        b.brazo.append(a), b.codo.append(co)
    cuelga(b.raiz, c), cuelga(b.p, b.raiz)
    return b


def cierra_ojos(b, si=True):
    for o, p in zip(b.ojo, b.parpado):
        for q in (o, *o.children_recursive):
            q.hide_render = si
        for q in (p, *p.children_recursive):
            q.hide_render = not si


def carcajada(b, t0, t1, ciclo=.19):
    """Se ríe: la boca se abre y se cierra, la cabeza se echa atrás y los hombros botan."""
    n, r = int((t1 - t0) / ciclo) + 1, random.Random(2)
    q = [(t0 + ciclo * i / 2, 1.12 if i % 2 == 0 else .62) for i in range(2 * n + 1)]
    claves(b.boca, "alto", *q)
    claves(b.cabeza, "y", *[(t0 + ciclo * i, (7 if i % 2 else -3) + r.uniform(-1, 1)) for i in range(n + 1)])
    pasa(b.raiz, "z", *[(t0 + ciclo * i / 2, .0011 * (i % 2)) for i in range(2 * n + 1)])
    for s, c in zip((-1, 1), b.ceja):
        pasa(c, "z", (t0, .0010), (t0 + .3, .0016), (t1, .0012))


# ── los clientes en la ducha ───────────────────────────────────────────
def en_toalla(i, en=(0, 0, 0), gira=0, escala=1.0):
    """Un cliente al que le han abierto la cortina: 0 y 2, toalla a la cintura cruzando los brazos; 1, toalla al pecho y gorro de ducha. 47 mm."""
    p = vacio("cliente", en, gira)
    p.scale = (escala,) * 3
    tez, pelo, toalla = (("#C98F62", "#33241D", HUESO), ("#E3BC93", "#7A4B2E", CREMA), ("#8A5B3F", "#1E1714", HUESO))[i % 3]
    osc = _mezcla(tez, "#000000", .16)
    cab = _cara(0, 78, 1.7)
    cu = mancha((-13.6, 63), (-5, 67), (5, 67), (13.6, 63), (12, 50), (10.6, 40), (11, 28, 1), (-11, 28, 1), (-10.6, 40), (-12, 50))
    pi = junta([q for s in (-1, 1) for q in (tubo((s * 5.4, 32, 4.4), (s * 5.8, 6, 2.8)), tubo((s * 5.8, 2.6, 2.6), (s * 9, 1.9, 1.9)))], .4)
    z1 = 60 if i % 3 == 1 else 42
    t = mancha((-13.4, z1, 1), (13.4, z1 + .6, 1), (13, 30), (14.6, 15, 1), (0, 13.8), (-14.6, 15.4, 1), (-13, 30))
    if i % 3 == 1:
        br = [tubo((-13, 60, 4), (-15, 48, 3.4), (3, 53, 2.8)), tubo((13, 60, 4), (15, 47, 3.4), (-3, 48.6, 2.8))]
        tapa = [("#9FB0C4", 2, junta([rizo(0, 87.6, 13.4, 9.6, 12, .24)], .3)), (HUESO, 2.6, tubo((-11.6, 83.6, 1.4), (0, 84.8, 1.4), (11.6, 83.6, 1.4)))]
    else:
        br = [tubo((-13, 60, 4.2), (-16, 47, 3.5), (6, 55, 2.8)), tubo((13, 60, 4.2), (16, 46, 3.5), (-6, 49.6, 2.8))]
        tapa = [(pelo, 2, mancha((-9.4, 80), (-10, 88), (-3, 92.6), (6, 92), (10.2, 86), (9.4, 80), (6.6, 85.6), (-5, 86.4)))]
    ojos = [(HUESO, 1.6, junta([ovalo(-3.7, 78.6, 2.7, 3), ovalo(3.7, 78.6, 2.7, 3)], .1)), ("#17130F", 2.6, junta([ovalo(-3.9, 78.4, 1.5), ovalo(3.3, 78.4, 1.5)], .1), "tinta"), ("#17130F", 1.6, ovalo(0, 71.4, 2, 2.6), "tinta")]
    capas = [(osc, -1, losa(0, 68, 7, 8, 1)), (tez, 0, pi), (tez, 0, cu), (toalla, 1, t), (_mezcla(toalla, "#000000", .18), 2, lambda X, Y: np.maximum(t(X, Y) + .3, np.minimum(np.abs(Y - 19) - .6, np.abs(Y - 22) - .6)), "tinta"), (tez, .6, cab), *tapa, *ojos, (tez, 2, br[0]), (osc, 3, br[1])]
    f = vacio("figura")
    cuelga(f, lam(f"en-toalla{i % 3}", capas, caja=(-24, -2, 24, 102), paso=.3))
    cuelga(p, f)
    return p, f


def cortina(x0, x1, y, z0, z1, n=17, hondo=.0034):
    """Una cortina de cartulina plisada a rayas. Su origen es el borde izquierdo: se recoge estrechándola en x."""
    L, v, f, m = x1 - x0, [], [], []
    N = n * 8
    for i in range(N + 1):
        a = i / N
        for z, h in ((z0, 1.25), (z1, .85)):
            v.append((L * a, hondo * h * math.sin(2 * math.pi * n / 2 * a), z))
    for i in range(N):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        m.append(i // 8 % 2)
    me = D.meshes.new("cortina")
    me.from_pydata(v, [], f)
    for c in (HUESO, "#8FA3BC"):
        me.materials.append(cartulina(c, .02))
    me.polygons.foreach_set("material_index", m)
    for q in me.polygons:
        q.use_smooth = True
    o = obj("cortina", me, None, (x0, y, 0))
    s = o.modifiers.new("grueso", "SOLIDIFY")
    s.thickness = .0004
    return o


def ducha(x=0, largo=.150):
    """La pared de azulejos de papel, la barra y las alcachofas."""
    p, W = vacio("ducha", (x, 0, 0)), largo / 2 / MM
    li = [rect(-W, z, W, z + .5) for z in range(8, 76, 9)] + [rect(a, 0, a + .5, 78) for a in np.arange(-W + 9, W, 9)]
    cuelga(p, pz(f"azulejos{largo}", [("#7E93AD", 0, 2, [rect(-W, 0, W, 78)]), *[("#C9D2DC", -.1 - .02 * i, None, [q]) for i, q in enumerate(li)], (HUESO, -2, 2.4, [rect(-W - 1, 78, W + 1, 81.4)])], en=(0, .030, 0)))
    cr = G.metal("#C4C8CC", .25, .06)
    for a in (-.044, 0, .044):
        cuelga(p, G._palo("tubo", (a, .027, .068), (a, .010, .072), .0008, cr), obj("alcachofa", G._torno("alcachofa", [(0, 0), (.0062, 0), (.0066, .0008), (.0050, .0026), (.0014, .0046), (0, .0048)], cr, 40), None, (a, .010, .0676)))
    cuelga(p, G._palo("barra", (-W * MM, -.010, .0745), (W * MM, -.010, .0745), .0009, cr))
    for s in (-1, 1):
        cuelga(p, G._palo("poste", (s * W * MM, -.010, 0), (s * W * MM, -.010, .076), .0011, cr))
    return p


# ── lo que lleva la app ────────────────────────────────────────────────
def calendario(en=(0, 0, 0), gira=0):
    """Un mes sin letras: cuadritos y tres días cogidos, en amarillo. 50 x 52 mm."""
    p, dias = vacio("calendario", en, gira), [(i, j) for j in range(4) for i in range(5)]
    q = [(HUESO, 0, 1.6, [rect(-25, 0, 25, 52)]), (NOCHE, -1, 0, [rect(-25, 41, 25, 52)])]
    q += [((VIVO if (i, j) in ((1, 2), (3, 1), (4, 2), (0, 0)) else TOSTADO), -1.5 if (i, j) in ((1, 2), (3, 1), (4, 2), (0, 0)) else -.7, 0, [rect(-22 + 9.1 * i, 3.4 + 9.2 * j, -22 + 9.1 * i + 7.4, 3.4 + 9.2 * j + 7.4)]) for i, j in dias]
    q += [(CREMA, -2.2, 2.6, [rect(s * 13 - 1.4, 47, s * 13 + 1.4, 56)]) for s in (-1, 1)]
    return cuelga(p, pz("calendario", q))


def reloj(en=(0, 0, 0), gira=0, r=26):
    """Un reloj de pared en su pie, sin cifras. Devuelve (padre, minutero, horario)."""
    p, z = vacio("reloj", en, gira), r + 7
    q = [(MURO, 0, 3, [disco(r, 0, z)]), (HUESO, -1, 0, [disco(r - 3, 0, z)]), (MURO, 0, 2.4, [[(-12, 0), (12, 0), (7, 10), (-7, 10)]])]
    q += [(TINTA, -1.05, None, [[(a * math.cos(t) - b * math.sin(t), z + a * math.sin(t) + b * math.cos(t)) for a, b in ((r - 8.6, -.8), (r - 4.6, -.8), (r - 4.6, .8), (r - 8.6, .8))]]) for t in [math.pi / 6 * i for i in range(12)]]
    cuelga(p, pz("reloj", q))
    os = []
    for n, l, w, y, c in (("minutero", r - 7, 1.1, 2.6, "#17130F"), ("horario", r - 13, 1.6, 1.8, VIVO)):
        a = vacio(n, (0, -y * MM, z * MM))
        cuelga(a, pz(n + "114", [(c, 0, .7, [rect(-w, -3, w, l)])]))
        cuelga(p, a)
        os.append(a)
    cuelga(p, pz("eje114", [(KRAFT, 0, 1.4, [disco(2.2, n=30)])], en=(0, -.0034, z * MM)))
    return p, *os


# ── la calle ───────────────────────────────────────────────────────────
def casa(i, en=(0, 0, 0), gira=0, escala=1.0, luz=None):
    """Una fachada de cuento con las ventanas encendidas: cinco modelos y varios colores, todos apagados. De 60 a 95 mm de alto."""
    m, c = i % 5, ("#4F6A8C", "#8C6A58", "#6F8279", "#B79A72", "#5E5A78", "#A8705A", "#7E93AD")[i % 7]
    p = vacio("casa", en, gira)
    p.scale = (escala,) * 3
    luz = luz or _hecha(("vela-calle",), lambda: vela("calle", 1.5))
    if m == 0:
        c0 = [(-25, 0), (25, 0), (25, 52), (0, 78), (-25, 52)]
        v = [arcada(-18, -5, 30, 50), arcada(5, 18, 30, 50), disco(5, 0, 59, 30), arcada(5, 18, 6, 22)]
        d = arcada(-17, -5, 0, 21)
    elif m == 1:
        c0 = [(-22, 0), (22, 0), (22, 70), (16, 70), (16, 78), (6, 78), (6, 86), (-6, 86), (-6, 78), (-16, 78), (-16, 70), (-22, 70)]
        v = [rect(a, z, a + 10, z + 14) for a in (-17, -5, 7) for z in (30, 50)] + [rect(4, 7, 17, 22)]
        d = arcada(-15, -3, 0, 22)
    elif m == 2:
        c0 = [(-30, 0), (30, 0), (30, 42), (26, 46), *[(26 * math.cos(math.pi * k / 16), 46 + 16 * math.sin(math.pi * k / 16)) for k in range(1, 16)], (-26, 46), (-30, 42)]
        v = [arcada(-26, -10, 12, 36), arcada(10, 26, 12, 36), disco(6, 0, 47, 36)]
        d = arcada(-7, 7, 0, 25)
    elif m == 3:
        c0 = [(-17, 0), (17, 0), (17, 74), (21, 74), (0, 97), (-21, 74), (-17, 74)]
        v = [arcada(-11, -2, z, z + 14) for z in (28, 50)] + [arcada(2, 11, z, z + 14) for z in (28, 50)] + [disco(4, 0, 78, 28)]
        d = arcada(-6, 6, 0, 20)
    else:
        c0 = [(-27, 0), (27, 0), (27, 56), (31, 56), (22, 72), (-22, 72), (-31, 56), (-27, 56)]
        v = [rect(a, 32, a + 11, 49) for a in (-22, -5.5, 11)] + [rect(-22, 8, -4, 23)] + [arcada(-6, 6, 58, 68)]
        d = arcada(5, 18, 0, 23)
    ma = lambda q, g: [(x + (g if x > np.mean([a for a, _ in q]) else -g), z + (g if z > np.mean([b for _, b in q]) else -g)) for x, z in q]
    cl = _mezcla(c, "#FFFFFF", .5)
    cuelga(p, pz(f"casa{m}{c}", [(c, 0, 1.8, [c0, *[agujero(q) for q in v]]), *[(HUESO if i % 2 else cl, -1.2, 0, [ma(q, 1.6), agujero(q)]) for q in v], (cl, -1, 0, [ma(d, 1.8)]), (MADERA, -1.6, -1, [d]), (HUESO, -2.4, -1.6, [disco(.9, d[1][0] - 2, 10, 16)])]))
    for k, q in enumerate(v):
        xs, zs = [a for a, _ in q], [b for _, b in q]
        cuelga(p, caja("luz-casa", ((max(xs) - min(xs) + 1.6) * MM, .0004, (max(zs) - min(zs) + 1.6) * MM), luz, ((max(xs) + min(xs)) / 2 * MM, .0024, (min(zs) - .8) * MM), r=.00004))
    return p


# ── el muro agujereado y las tiritas ───────────────────────────────────
def roto(x, z, r, semilla=1):
    """Un boquete de bordes rasgados."""
    a = random.Random(semilla)
    return [(x + r * k * math.cos(t), z + r * k * math.sin(t)) for t, k in [(2 * math.pi * i / 15, a.uniform(.92, 1.10) if i % 2 else a.uniform(.76, .92)) for i in range(15)]]


def muro(agujeros, ancho=190, alto=230):
    """La pared del gimnasio, de cerca, con boquetes por los que se escapa la luz. Devuelve (padre, sus velas)."""
    p, r, velas = vacio("muro"), random.Random(8), []
    la = []
    for j in range(int(alto / 12)):
        for i in range(-5, 6):
            if r.random() < .34 and not 122 < 12 * j + 6 < 178:
                x = i * 26 + (13 if j % 2 else 0)
                q = rect(x - 11.6, 12 * j + 1.4, x + 11.6, 12 * j + 10.6)
                if all(math.hypot(x - a, 12 * j + 6 - b) > c + 15 for a, b, c in agujeros) and abs(x) < ancho / 2 - 13:
                    la.append(q)
    q = [(NOCHE, 0, 2.4, [rect(-ancho / 2, 0, ancho / 2, alto), *[agujero(roto(*a, i)) for i, a in enumerate(agujeros)]]), (SOMBRA, -2.4, 0, [rect(-ancho / 2, 0, ancho / 2, 9)]), (HUESO, -1.4, 0, [rect(-ancho / 2, 9, ancho / 2, 11.6)])]
    q += [((MURO, "#4B638A")[i % 2], -.8, 0, [b]) for i, b in enumerate(la)]
    q += [(CREMA, -.7, 0, [roto(x, z, c * 1.34, 40 + i), agujero(roto(x, z, c, i))]) for i, (x, z, c) in enumerate(agujeros)]
    cuelga(p, pz(f"muro{len(agujeros)}", q))
    for i, (x, z, c) in enumerate(agujeros):
        v = vela(f"boquete{i}", 2.4)
        cuelga(p, caja("luz-boquete", (c * 2.6 * MM, .0004, c * 2.6 * MM), v, (x * MM, .0062, (z - c * 1.3) * MM), r=.00004))
        velas.append(v)
    return p, velas


def tirita(en=(0, 0, 0), gira=0, escala=1.0):
    """Una tirita de 34 x 12 mm, de cara a −y, con su almohadilla y sus puntitos."""
    p = vacio("tirita", en)
    p.rotation_euler.y = rad(gira)
    p.scale = (escala,) * 3
    pu = [disco(.55, s * (10 + 2.6 * i), -2.6 + 2.6 * j, 12) for s in (-1, 1) for i in range(3) for j in range(3)]
    return cuelga(p, pz("tirita", lambda: [("#E7C9A0", -.9, 0, formas(losa(0, 0, 34, 12, 5.6), (-20, -9, 20, 9), .25)), (HUESO, -1.5, -.9, formas(losa(0, 0, 12, 10, 1), (-20, -9, 20, 9), .25)), ("#B08A5E", -.95, None, pu)]))


# ── el enchufe ─────────────────────────────────────────────────────────
def enchufe(en=(0, 0, 0), escala=1.0):
    """Una clavija amarilla que mira a −x, con sus dos patas y el cable que se va hacia +x y hacia la cámara. El origen es la cara de la clavija."""
    p = vacio("enchufe", en)
    p.scale = (escala,) * 3
    v = cartulina(VIVO, .03)
    cu = obj("clavija", G._torno("clavija", [(0, 0), (.0092, 0), (.0096, .0006), (.0096, .0060), (.0084, .0074), (.0062, .0150), (.0040, .0170), (.0034, .0230), (0, .0230)], v, 48), None, (0, 0, 0), (0, 90, 0))
    me = G.metal("#C4C8CC", .25, .06)
    cuelga(p, cu, *[G._palo("pata", (0, s * .0044, 0), (-.0100, s * .0044, 0), .0011, me) for s in (-1, 1)])
    c = D.curves.new("cable", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .0019, 6
    s = c.splines.new("BEZIER")
    P = [((.021, 0, 0), .02), ((.075, -.012, -.022), .03), ((.150, -.070, -.0215), .05), ((.300, -.160, -.0215), .05)]
    s.bezier_points.add(len(P) - 1)
    for q, (co, _) in zip(s.bezier_points, P):
        q.co, q.handle_left_type, q.handle_right_type = co, "AUTO", "AUTO"
    c.materials.append(v)
    o = D.objects.new("cable", c)
    bpy.context.scene.collection.objects.link(o)
    return cuelga(p, o)


def toma(en=(0, 0, 0)):
    """La toma de la pared: una placa crema con sus dos agujeros. Mira a +x."""
    p = vacio("toma", en)
    o = pz("toma", lambda: [(HUESO, -1.8, 0, formas(losa(0, 0, 26, 26, 4), (-15, -15, 15, 15), .3)), (CREMA, -2.3, -1.8, [disco(10.6), agujero(disco(9.9))]), ("#17130F", -1.85, None, [disco(1.7, s * 4.4, 0, 20) for s in (-1, 1)])], gira=(0, 0, 90))
    return cuelga(p, o)


# ── el candado de letras ───────────────────────────────────────────────
def candado_letras(en=(0, 0, 0), fuente=None):
    """Un candado grande de combinación: tres ruedas con las letras R, L y S. Devuelve (padre, arco, ruedas): las ruedas giran en x y en 0 enseñan R, L y S."""
    p, z = vacio("combina", en), 22
    f = losa(0, z, 62, 40, 7)
    hu = [losa(s * 17, z, 13, 17, 1.6) for s in (-1, 0, 1)]
    c = (-36, -4, 36, 46)
    cuelga(p, pz("cuerpo-letras", lambda: [(VIVO, -3, 14, formas(quita(f, *[losa(s * 17, z, 13, 17, 1.6) for s in (-1, 0, 1)]), c)), (_mezcla(VIVO, "#FFFFFF", .24), -4.4, -3, formas(quita(lambda X, Y: f(X, Y) + 3.4, *[losa(s * 17, z, 14.6, 18.6, 2) for s in (-1, 0, 1)]), c)),
                                    (TINTA, 9, 13.6, formas(lambda X, Y: f(X, Y) + 4, c))]))
    a = pz("arco-letras", lambda: [("#C9CCCF", 2.4, 8.8, formas(junta([arco(0, 58, 17, 0, 180, 4), tubo((-17, 58, 4), (-17, 24, 4)), tubo((17, 58, 4), (17, 46, 4))], .1), (-26, 18, 26, 84), .35))])
    cuelga(p, a)
    ru = []
    for i, s in enumerate((-1, 0, 1)):
        r = vacio("rueda", (s * .017, .0052, z * MM))
        cuelga(r, obj("rueda", G._torno("rueda-letras", [(0, -.0059), (.0098, -.0059), (.0104, -.0053), (.0104, .0053), (.0098, .0059), (0, .0059)], cartulina(HUESO, .02), 60), None, (0, 0, 0), (0, 90, 0)))
        for k in range(6):
            e = vacio("cara")
            e.rotation_euler.x = rad(60 * k)
            cuelga(e, letras("RLS"[(i + k) % 3], fuente, .0125, cartulina("#17130F", .02), (0, -.0104, 0), (90, 0, 0), .0005))
            cuelga(r, e)
        cuelga(p, r)
        ru.append(r)
    return p, a, ru
