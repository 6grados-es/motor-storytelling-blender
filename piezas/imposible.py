"""Arquitectura imposible a tamaño real: las escaleras sueltas que se vuelven una sola, la ciudad que se dobla y la torre del reloj.

Todo en metros. Cada escena monta su luz y su cámara. Lo repetido comparte malla: Masa() junta miles de caras en una sola.
"""
import numpy as np

import taller
from piezas.laton import _grafo, _graba, _sube, funde, laton, mueve_tren, tren
from piezas.munecos import padre, pega
from sitios import camina
from taller import *

ORO = "#C99A3B"
TX = ACT / "texturas"


# ── materiales ─────────────────────────────────────────────────────────
def _bruma(m, desde, hasta, color, tope):
    """El aire: cuanto más lejos, más se come el color. No es un volumen, así que no cuesta."""
    N, L = m.node_tree.nodes, m.node_tree.links
    s = N["Material Output"].inputs["Surface"]
    de = s.links[0].from_socket
    d, r, e, x = [N.new("ShaderNode" + k) for k in ("CameraData", "MapRange", "Emission", "MixShader")]
    r.interpolation_type = "SMOOTHSTEP"
    for i, v in ((1, desde), (2, hasta), (3, 0), (4, tope)):
        r.inputs[i].default_value = v
    L.new(d.outputs["View Distance"], r.inputs[0])
    e.inputs[0].default_value = rgb(color)
    L.new(r.outputs[0], x.inputs[0])
    L.new(de, x.inputs[1])
    L.new(e.outputs[0], x.inputs[2])
    L.new(x.outputs[0], s)
    return m


def piedra(nombre, tex="marble_01", mide=3.0, tono="#FFFFFF", satura=.6, claro=1.0, hondo=.02, sucio=.5, mancha=.5, rugoso=.85, bruma=None, azar=True):
    """Piedra o yeso fotografiado, para cosas de metros. `hondo`: relieve en metros; `sucio`: cuánto oscurecen las manchas grandes, que miden 1/`mancha` metros."""
    if D.materials.get(nombre):
        return D.materials[nombre]
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("TexCoord", sale=3)
    if azar:
        a = pon("ObjectInfo", sale=5)
        o = pon("VectorMath", o, pon("CombineXYZ", cuenta("MULTIPLY", a, 13.7), cuenta("MULTIPLY", a, 7.3), cuenta("MULTIPLY", a, 0)))
    v = pon("Mapping", o, None, None, (1 / mide,) * 3)
    im = {}
    for k in ("color", "altura"):
        if (TX / tex / f"{k}.jpg").exists():
            i = taller._img(m.node_tree, TX / tex / f"{k}.jpg", k != "color")
            i.projection, i.projection_blend = "BOX", .15
            L.new(v, i.inputs[0])
            im[k] = i.outputs[0]
    n = pon("TexNoise", o, Scale=mancha, Detail=7, Roughness=.62)
    s = tramo(n, .38, .66, 1 - sucio, 1)
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Saturation"].default_value = satura
    L.new(im["color"], h.inputs["Color"])
    L.new(cuenta("MULTIPLY", s, claro), h.inputs["Value"])
    c = pon("VectorMath", h.outputs[0], rgb(tono)[:3], aj=dict(operation="MULTIPLY"))
    final(Base_Color=c, Roughness=rugoso, Normal=pon("Bump", Strength=.8, Distance=hondo, Height=im.get("altura", im["color"])))
    return _bruma(m, *bruma) if bruma else m


def color(nombre, c, rugoso=.6, metal=0.0, bruma=None, mancha=0.0, escala=1.0):
    if D.materials.get(nombre):
        return D.materials[nombre]
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    b = rgb(c)
    if mancha:
        n = pon("TexNoise", pon("TexCoord", sale=3), Scale=escala, Detail=6)
        b = tinte(tramo(n, .35, .68), tuple(x * (1 - mancha) for x in b[:3]) + (1,), b)
    final(Base_Color=b, Roughness=rugoso, Metallic=metal)
    return _bruma(m, *bruma) if bruma else m


def brilla(nombre, c=ORO, fuerza=5.0, varia=0.0, escala=.4, bruma=None):
    """Luz: una ventana encendida, una puerta, una esfera. La fuerza está en el nodo «encendido» (se anima)."""
    if D.materials.get(nombre):
        return D.materials[nombre]
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    v = N.new("ShaderNodeValue")
    v.name = "encendido"
    v.outputs[0].default_value = fuerza
    if bruma:  # las luces lejanas se ven, pero no alumbran: son miles y harían lentísima la foto
        m.cycles.emission_sampling = "NONE"
    f = v.outputs[0]
    if varia:
        w = pon("TexWhiteNoise", pon("VectorMath", pon("VectorMath", pon("TexCoord", sale=3), (escala,) * 3, aj=dict(operation="MULTIPLY")), None, aj=dict(operation="FLOOR")))
        f = cuenta("MULTIPLY", f, tramo(w, 0, 1, 1 - varia, 1))
    final(Base_Color=(0, 0, 0, 1), Emission_Color=rgb(c), Emission_Strength=f, Roughness=.3)
    return _bruma(m, *bruma) if bruma else m


def luce(m, *claves):
    """Anima la fuerza de un material de brilla(): (segundo, fuerza)."""
    s = m.node_tree.nodes["encendido"].outputs[0]
    for t, v in claves:
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)


# ── formas ─────────────────────────────────────────────────────────────
def _ligero(umbral=.05):
    """En sitios grandes y oscuros, dos rebotes bastan: la foto tarda un tercio menos y no se nota."""
    k = bpy.context.scene.cycles
    k.max_bounces, k.diffuse_bounces, k.glossy_bounces, k.adaptive_threshold = 4, 2, 2, umbral


class Masa:
    """Muchas caras en una sola malla. Los materiales van por número."""

    def __init__(self):
        self.V, self.F, self.M, self.S = [], [], [], []

    def cara(self, ps, m=0, suave=False):
        n = len(self.V)
        self.V += [tuple(p) for p in ps]
        self.F.append(tuple(range(n, n + len(ps))))
        self.M.append(m)
        self.S.append(suave)

    def solido(self, vs, fs, m=0, suave=False):
        n = len(self.V)
        self.V += [tuple(p) for p in vs]
        for f in fs:
            self.F.append(tuple(n + i for i in f))
            self.M.append(m)
            self.S.append(suave)

    def caja(self, x0, x1, y0, y1, z0, z1, m=0):
        self.solido([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
                    [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)

    def torno(self, perfil, x=0, y=0, z=0, m=0, n=12):
        k = len(perfil)
        vs = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z + h) for r, h in perfil for i in range(n)]
        self.solido(vs, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)], m, True)

    def corte(self, poli, x0, x1, m=0):
        """Un perfil (y, z) cerrado, sacado a lo ancho entre x0 y x1."""
        n = len(poli)
        self.solido([(x, y, z) for x in (x0, x1) for y, z in poli], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)

    def tubo(self, anillos, m=0, n=14, tapas=True):
        """Une anillos de n puntos: para telas y brazos."""
        k = len(anillos)
        fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)]
        if tapas:
            fs += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
        self.solido([p for a in anillos for p in a], fs, m, True)

    def malla(self, nombre, mats, bisel_=0, normales=True, centro=(0, 0, 0)):
        me = D.meshes.new(nombre)
        me.from_pydata([tuple(a - b for a, b in zip(v, centro)) for v in self.V], [], self.F)
        me.polygons.foreach_set("material_index", np.array(self.M, "i"))
        me.polygons.foreach_set("use_smooth", np.array(self.S, bool))
        for x in mats:
            me.materials.append(x)
        if normales or bisel_:
            b = bmesh.new()
            b.from_mesh(me)
            if normales:
                bmesh.ops.recalc_face_normals(b, faces=b.faces)
            if bisel_:
                ed = [e for e in b.edges if len(e.link_faces) == 2 and not e.link_faces[0].smooth and e.calc_face_angle(0) > .5]
                bmesh.ops.bevel(b, geom=ed, offset=bisel_, segments=2, profile=.6, affect="EDGES", clamp_overlap=True)
            b.to_mesh(me)
            b.free()
        return me


def pon(nombre, malla, en=(0, 0, 0), gira=(0, 0, 0), p=None):
    o = obj(nombre, malla, None, en, gira)
    if p:
        o.parent = p
    return o


def persona(postura="quieta", semilla=1):
    """Una silueta de espaldas (mira a +y), con abrigo oscuro y sombrero: un agente. 1,82 m. postura: quieta o sube (una pierna en el escalón de arriba)."""
    n = f"persona-{postura}-{semilla}"
    if D.meshes.get(n):
        return D.meshes[n]
    z = random.Random(semilla)
    q, N = Masa(), 22
    A = np.linspace(0, 2 * np.pi, N, endpoint=False)
    pl = z.uniform(0, 6)

    def anillo(h, rx, ry, cx=0, cy=0, vuelo=0):
        w = 1 + vuelo * np.sin(5 * A + pl) + vuelo * .6 * np.sin(9 * A + 2 * pl)
        return [(cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), h) for a, k in zip(A, w)]
    sube = postura == "sube"
    q.tubo([anillo(.44, .235, .185, 0, .03 * sube, .07), anillo(.62, .222, .172, 0, .03 * sube, .05), anillo(.85, .198, .15, 0, .02 * sube, .025), anillo(1.03, .178, .13, 0, .01 * sube), anillo(1.2, .196, .135), anillo(1.34, .215, .13),
            anillo(1.42, .20, .115), anillo(1.475, .135, .095), anillo(1.505, .085, .082), anillo(1.565, .078, .08)], 0, N)
    q.tubo([anillo(1.5, .05, .055), anillo(1.6, .05, .055, 0, .005)], 1, N)
    q.tubo([anillo(1.64 + .115 * math.sin(t), max(.004, .072 * math.cos(t)), max(.004, .088 * math.cos(t)), 0, .022) for t in np.linspace(-1.45, 1.5, 11)], 1, N)
    q.tubo([anillo(1.655 + .115 * math.sin(t), max(.003, .084 * math.cos(t)), max(.003, .097 * math.cos(t)), 0, -.006 + .02 * max(0, -math.sin(t)), .02) for t in np.linspace(-1.2, 1.5, 12)], 2, N)
    # el sombrero: ala un poco caída y copa hundida
    q.tubo([anillo(h, a, b, 0, -.004) for h, a, b in ((1.700, .088, .102), (1.690, .150, .170), (1.697, .154, .174), (1.712, .096, .110), (1.735, .094, .108), (1.80, .086, .099), (1.822, .076, .088), (1.826, .05, .062), (1.812, .02, .03))], 4, N)
    q.tubo([anillo(h, a, b, 0, -.004) for h, a, b in ((1.713, .0975, .1115), (1.738, .0962, .1102))], 2, N, False)
    for s in (-1, 1):
        q.torno([(.0, -.03), (.014, -.02), (.017, .01), (.0, .03)], .083 * s, .01, 1.645, 1, 8)
    q.tubo([anillo(1.47, .115, .10), anillo(1.53, .098, .097), anillo(1.565, .094, .095), anillo(1.555, .08, .082)], 0, N, False)

    def miembro(ps, rs, m):
        P, out = [Vector(p) for p in ps], []
        for i, (p, r) in enumerate(zip(P, rs)):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0, 1, .02))).normalized()
            v = d.cross(u)
            out.append([p + (u * math.cos(a) + v * math.sin(a)) * r for a in A])
        q.tubo(out, m, N)
    for s in (-1, 1):
        k = .05 * s * (1 if sube else .3)
        miembro([(.17 * s, 0, 1.40), (.225 * s, 0, 1.33), (.25 * s, -.02 - k, 1.1), (.262 * s, .01 + k, .98), (.25 * s, .05 + k * 2, .83)], (.055, .072, .06, .054, .046), 0)
        miembro([(.25 * s, .05 + k * 2, .84), (.248 * s, .06 + k * 2, .77), (.245 * s, .065 + k * 2, .74)], (.034, .04, .02), 1)
        dy, dz = ((.28, .18) if s > 0 else (-.04, 0)) if sube else (.02 * s, 0)
        miembro([(.09 * s, 0, .75), (.095 * s, .55 * dy + (.09 if sube and s > 0 else 0), .46 + dz * .9), (.098 * s, dy, .09 + dz)], (.085, .068, .05), 3)
        miembro([(.1 * s, dy - .06, .05 + dz), (.1 * s, dy, .055 + dz), (.105 * s, dy + .1, .045 + dz), (.108 * s, dy + .18, .035 + dz)], (.045, .052, .045, .03), 3)
    ab = color("abrigo", "#1B1815", .92, mancha=.3, escala=9)
    return q.malla(n, [ab, color("piel", "#7A5A45", .6), color("pelo", "#17110D", .7), color("pantalon", "#12100E", .9), color("fieltro", "#231D18", .95, mancha=.25, escala=12)])


# ── 1. la escalera imposible ───────────────────────────────────────────
PASO, HUELLA, N_PASOS, ANCHO, REPISA = .18, .28, 14, 3.6, 1.4
ALTO, LARGO = PASO * N_PASOS, HUELLA * N_PASOS + REPISA
BRUMA = (16, 50, "#1E1812", .8)
CENTRO = Vector((0, LARGO / 2, ALTO / 2))


def _tramo():
    """Un tramo entero: 14 escalones, su rellano, balaustrada a los dos lados y pilares. Su origen es el centro."""
    if D.meshes.get("tramo"):
        return D.meshes["tramo"]
    q, w = Masa(), ANCHO / 2
    q.corte([(0, -.42), (0, 0), *[p for k in range(N_PASOS) for p in ((k * HUELLA + .03, k * PASO), (k * HUELLA + .03, (k + 1) * PASO - .05))], (N_PASOS * HUELLA, ALTO - .05), (LARGO, ALTO - .05), (LARGO, ALTO - .48), (N_PASOS * HUELLA + .1, ALTO - .48), (.25, -.42)], -w + .06, w - .06)
    for k in range(N_PASOS):  # la huella vuela un poco: es lo que dibuja la raya de cada escalón
        z = (k + 1) * PASO
        q.caja(-w, w, k * HUELLA - .025, (k + 1) * HUELLA + .02 if k < N_PASOS - 1 else LARGO, z - .055, z)
    bal = [(.062, 0), (.062, .05), (.036, .075), (.044, .11), (.066, .20), (.07, .27), (.05, .37), (.031, .50), (.028, .56), (.044, .585), (.044, .61), (.03, .63), (.058, .665), (.058, .70)]
    for s in (-1, 1):
        x = s * (w - .15)
        m, y1, z1 = PASO / HUELLA, N_PASOS * HUELLA, ALTO
        f = lambda y: PASO * .9 + m * y if y < y1 - .1 else z1
        for z0, z2, a in ((.0, .13, .12), (.80, .95, .115), (.95, 1.0, .085)):
            b = .06
            q.corte([(b, f(b) + z0), (y1 - .1, z1 + z0), (LARGO - b, z1 + z0), (LARGO - b, z1 + z2), (y1 - .1, z1 + z2), (b, f(b) + z2)], x - a, x + a)
        n = 25
        for i in range(n):
            y = .3 + (LARGO - .6) * i / (n - 1)
            q.torno(bal, x, y, f(y) + .115, 0, 10)
        for y, z in ((.10, PASO), (LARGO - .10, ALTO)):
            z -= .02
            q.caja(x - .16, x + .16, y - .1, y + .1, z - .3, z + 1.12)
            q.caja(x - .20, x + .20, y - .1, y + .1, z + 1.12, z + 1.19)
            q.torno([(.11, 0), (.07, .04), (.09, .07), (.135, .15), (.14, .2), (.11, .28), (.05, .33), (.0, .34)], x, y, z + 1.19, 0, 16)
    return q.malla("tramo", [piedra("escalon", "marble_01", 4.6, "#FFF1E0", .3, 1.35, .012, .5, 1.4, bruma=BRUMA)], .012, centro=CENTRO)


def _arco(r, z0, z1, n=20):
    """El contorno de un hueco con arco de medio punto: ancho 2r, de z0 al arranque z1."""
    return [(-r, z0), (r, z0)] + [(r * math.cos(math.pi * k / n), z1 + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


BW, BH, AR = 6.0, 9.0, 1.65


def _vano(puerta=False):
    """Un paño de muro de 6 x 9 con su arco hondo, pilastras y cornisa. Mira a −y; su origen, abajo en el centro."""
    n = "vano-puerta" if puerta else "vano"
    if D.meshes.get(n):
        return D.meshes[n]
    mu = piedra("muro", "marble_01", 3.4, "#EFE3D3", .42, .62, .02, .6, .35, bruma=BRUMA, azar=False)
    li = piedra("moldura", "white_plaster_02", 3.1, "#F3E4CF", .35, 1.0, .006, .5, .8, bruma=BRUMA, azar=False)
    z0 = .02 if puerta else .9
    p = recorte("pano", [[(-BW / 2, 0), (BW / 2, 0), (BW / 2, BH), (-BW / 2, BH)], _arco(AR, z0, 5.0)], 1.3, mu, (0, .65, 0), (90, 0, 0), r=.03)
    q = Masa()
    for s in (-1, 1):
        x = s * BW / 2
        for a, b, d, z1, z2 in ((.62, .55, .34, 0, .5), (.46, .42, .24, .5, 7.3), (.6, .52, .34, 7.3, 7.55), (.54, .48, .28, 7.55, 7.75)):
            q.caja(min(x, x - s * a), max(x, x - s * a), -d, .05, z1, z2)
    for d, z1, z2 in ((.30, 7.75, 8.05), (.42, 8.05, 8.18), (.62, 8.18, 8.4), (.72, 8.4, 8.5), (.2, 8.5, 9.0)):
        q.caja(-BW / 2, BW / 2, -d, .05, z1, z2)
    N = 28  # la rosca del arco, en dos escalones
    for r0, r1, d in ((AR + .02, AR + .34, .12), (AR + .22, AR + .36, .18)):
        R = lambda r, k: (r * math.cos(math.pi * k / N), 5 + r * math.sin(math.pi * k / N))
        for k in range(N):
            a, b, c, e = R(r0, k), R(r1, k), R(r1, k + 1), R(r0, k + 1)
            q.solido([(x, y, z) for y in (-d, .05) for x, z in (a, b, c, e)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
        for s in (-1, 1):
            q.caja(min(s * r0, s * r1), max(s * r0, s * r1), -d, .05, z0, 5)
    q.caja(-.2, .2, -.3, .05, 5 + AR - .05, 5 + AR + .55)
    if not puerta:
        q.caja(-AR - .5, AR + .5, -.3, .05, .62, .9)
    ps = [p, obj("adorno", q.malla("adorno", [li], .012))]
    if not puerta:
        ps.append(caja("hondo", (BW, .1, BH), color("sombra", "#17110C", .9), (0, 1.9, 0), r=.001))
    me = funde(n, ps)
    me.name = n
    return me


Y_FONDO, X_MURO, SUBE = 5 * LARGO, 9.0, 5 * ALTO


def _salon():
    """El pozo de piedra: muros de arcos hasta donde alcanza la vista y, arriba en el fondo, la puerta."""
    _ligero()
    me, mp = _vano(), _vano(True)
    for k in range(-3, 3):
        z = SUBE + k * BH
        for i in (-1, 0, 1):
            pon("muro", mp if (i, k) == (0, 0) else me, (i * BW, Y_FONDO, z))
        for j in range(6):
            y = Y_FONDO - BW / 2 - j * BW
            pon("muro", me, (-X_MURO, y, z), (0, 0, 90))
            pon("muro", me, (X_MURO, y, z), (0, 0, -90))
    # las dos hojas de la puerta, y lo que hay detrás
    ma = color("hoja", "#2B1B10", .5, mancha=.4, escala=5)
    hojas = []
    n = 16
    for s in (-1, 1):
        c = [(0, 0), (AR - .02, 0)] + [((AR - .02) * math.cos(math.pi / 2 * k / n), 5 + (AR - .02) * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
        p = padre("gozne", (s * AR, Y_FONDO + .9, SUBE + .03))
        ps = [recorte("tabla", [[(-s * (AR - x), z) for x, z in c]], .1, ma, (0, 0, 0), (90, 0, 0), r=.01)]
        for z0, z1 in ((.3, 1.5), (1.75, 3.2), (3.45, 4.9)):
            x = -s * AR / 2
            ps.append(caja("panel", (1.1, .16, z1 - z0), ma, (x, 0, z0), r=.05))
        pega(p, *ps)
        hojas.append(p)
    oro = brilla("oro", "#DF8B1E", 0)
    me = D.meshes.new("luz")
    me.from_pydata([(-6, 0, -4), (6, 0, -4), (6, 0, 10), (-6, 0, 10)], [], [(3, 2, 1, 0)])
    pon("luz", me, (0, Y_FONDO + 4.5, SUBE)).data.materials.append(oro)
    sal = foco((0, Y_FONDO + .3, SUBE + 3.2), (0, Y_FONDO - 12, SUBE - 5), 0, 2.6, 3100, alto=5.4, nombre="puerta")
    return hojas, oro, sal


def _luces_salon():
    w = bpy.context.scene.world
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .76, .6, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .035
    foco((-8.0, -3, 17), (1.5, 11, 5), 15000, .7, 4250, nombre="tarde")
    foco((7, -12, 3), (0, 9, 6), 420, 5, 5600, nombre="relleno")
    foco((-6.5, 22, 26), (3, 26, 12), 1300, 1.5, 4300, nombre="fondo")


# cada tramo suelto: dónde está su centro, cómo está puesto (grados) y cómo sigue girando (eje y grados por segundo). Quién lo pisa: (escalón, x, postura)
SUELTOS = [
    dict(en=(1.5, 1.2, 1.4), g=(0, 0, 78), eje=(0, 0, 1), v=5, mal=-5, quien=(5, .5, "sube")),
    dict(en=(-2.5, 5.0, 6.4), g=(0, 90, 14), eje=(0, 1, .2), v=-6, mal=9, quien=(9, -.4, "quieta")),
    dict(en=(3.0, 8.5, 11.2), g=(176, 0, 52), eje=(1, 0, .3), v=6, mal=17, quien=(6, .6, "quieta")),
    dict(en=(-1.0, 12.0, 5.2), g=(12, -28, -115), eje=(0, 0, 1), v=-7, mal=-8, quien=(8, -.5, "sube")),
    dict(en=(-4.2, 14.5, 15.0), g=(35, 100, 40), eje=(.3, 1, 0), v=6, mal=10, quien=(13, 0, "quieta")),
]
FIJOS = [((6.4, 17, 3.0), (0, -90, 8)), ((6.0, 21, 20.6), (180, 0, 96)), ((-6.4, 19, 1.2), (0, 0, -92)), ((-6.6, 21, 23.5), (180, 0, -84))]


def _escaleras():
    q = []
    for i, s in enumerate(SUELTOS):
        p = padre(f"tramo{i}", s["en"])
        p.rotation_mode = "QUATERNION"
        t = obj("tramo", _tramo())
        k, x, como = s["quien"]
        g = obj("alguien", persona(como, i + 1), None, Vector((x, (k + .5) * HUELLA - (.12 if como == "sube" else 0), (k + 1) * PASO)) - CENTRO)
        pega(p, t, g)
        for o in (t, g):
            o.cycles.motion_steps = 3
        q.append(p)
    for en, g in FIJOS:
        t = pon("fijo", _tramo(), en, g)
        pon("alguien", persona("quieta", 9), CENTRO * 0 + Vector((.4, 7.5 * HUELLA, 8 * PASO)) - CENTRO, p=t)
    return q


def _pose(s, t, mal=1.0):
    """Cómo está un tramo suelto en el segundo t desde que empieza `sueltos`. En `mal` da un tirón y se descoloca más: cede, cae un poco y se queda oscilando."""
    e = Vector(s["eje"]).normalized()
    g = Euler([math.radians(a) for a in s["g"]]).to_quaternion()
    x = max(0, t - mal)
    k = 1 - math.exp(-5.5 * x) * math.cos(10 * x)
    return Vector(s["en"]) + Vector((0, 0, .10 * math.sin(1.3 * t + s["v"]) - .03 * abs(s["mal"]) * k)), Matrix.Rotation(math.radians(s["v"] * t + s["mal"] * k), 3, e).to_quaternion() @ g


def _camara_salon(c, y0=-10.5, anda=.7):
    k = camara((0, y0, 7.6), (0, y0 + 20, 8.7), 28, 5.6, (0, 9, 8))
    for t, d in ((0, 0), (c.dura, anda)):
        k.location.y = y0 + d
        k.keyframe_insert("location", frame=1 + t * FPS)
    ritmo(k, "LINEAR")
    k.data.clip_start, k.data.clip_end = .1, 400
    return k


def sueltos(c):
    """Tramos de escalera en todas direcciones que no llevan a ningún sitio, con alguien parado en cada uno."""
    _salon()
    _luces_salon()
    n, mal = round(c.dura * FPS) + 3, c.en("mal", si_no=c.dura * .52)
    for s, p in zip(SUELTOS, _escaleras()):
        ps = [_pose(s, i / FPS, mal) for i in range(n)]
        _graba(p, 0, location=[a for a, _ in ps], rotation_quaternion=[tuple(b) for _, b in ps])
    _camara_salon(c)


def equipo(c):
    """Los mismos tramos giran con peso, encajan uno detrás de otro y son una sola escalera; en el último golpe se abre la puerta."""
    hojas, oro, sal = _salon()
    _luces_salon()
    fin = c.en("equipo", si_no=c.dura * .60)
    n = round(c.dura * FPS) + 3
    for i, (s, p) in enumerate(zip(SUELTOS, _escaleras())):
        t1 = max(.25, fin - .11 * (4 - i))
        t0 = max(0, t1 - 1.05)
        b = Vector((0, i * LARGO, i * ALTO)) + CENTRO
        L, Q = [], []
        for f in range(n):
            t = f / FPS
            a, g = _pose(s, 1.9 + t)
            u = min(1, max(0, (t - t0) / (t1 - t0)))
            u = u ** 2.6 / (u ** 2.6 + (1 - u) ** 1.7) if 0 < u < 1 else u  # arranca pesado y llega con golpe
            r = 0
            if t > t1:
                r = .035 * math.exp(-(t - t1) * 14) * math.sin((t - t1) * 42)  # el asiento
            L.append(a.lerp(b, u) + Vector((0, 0, -r)))
            Q.append(tuple(g.slerp(Matrix.Identity(3).to_quaternion(), u)))
        _graba(p, 0, location=L, rotation_quaternion=Q)
    for s, h in zip((-1, 1), hojas):
        a = [-s * math.radians(-82) * float(_sube(fin - .12, fin + .55, f / FPS)) for f in range(n)]
        _graba(h, 0, rotation_euler=[(0, 0, x) for x in a])
    luce(oro, (0, .4), (max(.05, fin - .1), .4), (fin + .35, 1.9))
    for t, w in ((0, 0), (max(.05, fin - .1), 0), (fin + .4, 16000)):
        sal.data.energy = w
        sal.data.keyframe_insert("energy", frame=1 + t * FPS)
    _camara_salon(c, -9.8, .9)


# ── 2. la ciudad que se dobla ──────────────────────────────────────────
AIRE = (150, 700, "#4A3828", .62)
LUCES = (300, 900, "#4A3828", .4)
MANZANA, PASO_C = 46.0, 60.0
AVENIDA = 32.0


def _mats_ciudad():
    B = dict(bruma=AIRE)
    return [piedra("fachada", "marble_01", 4.4, "#F6EADA", .4, 1.05, .02, .4, .12, .9, **B), color("vidrio", "#0E0D0C", .12, **B),
            brilla("ventana0", "#F0A840", 0, .75, .33, bruma=LUCES), brilla("ventana1", "#F0A840", 0, .75, .33, bruma=LUCES), brilla("ventana2", "#F0A840", 0, .75, .33, bruma=LUCES),
            piedra("pizarra", "roof_slates_02", 5, "#B5ABA0", .15, .55, .03, .4, .15, .6, **B), color("hierro", "#15100B", .7, **B), color("acera", "#5A5148", .9, mancha=.3, **B)]


def _fachada(q, O, u, n, ancho, pisos, z, prende=.2, celda=2.9, hueco=None, rejas=False):
    """Una fachada con sus ventanas hundidas, balcones y cornisas. O: esquina de abajo; u: hacia dónde corre; n: hacia fuera; pisos: alturas; hueco: (piso, columna) sin cristal, por donde se entra."""
    P = lambda a, h, d=0: (O[0] + u[0] * a + n[0] * d, O[1] + u[1] * a + n[1] * d, O[2] + h)

    def losa(a0, a1, d0, d1, h0, h1, m=0):
        q.solido([P(a, h, d) for h in (h0, h1) for a, d in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    k = max(1, round(ancho / celda))
    w, h0 = ancho / k, 0
    for f, H in enumerate(pisos):
        ww = min(w * .5, 1.5) if f else w * .66
        s0, s1 = (.1, H - .75) if f in (0, 1, len(pisos) - 1) else (.35, H - .7)
        for i in range(k):
            a0, a1 = i * w, (i + 1) * w
            b0, b1 = a0 + (w - ww) / 2, a1 - (w - ww) / 2
            es = hueco == (f, i)
            if es:
                b0, b1, s0_, s1_ = (a0 + a1) / 2 - 1.05, (a0 + a1) / 2 + 1.05, .08, H - .45
            else:
                s0_, s1_ = s0, s1
            y0, y1 = h0 + s0_, h0 + s1_
            for a, b, c, d in ((a0, b0, h0, h0 + H), (b1, a1, h0, h0 + H), (b0, b1, h0, y0), (b0, b1, y1, h0 + H)):
                q.cara([P(a, c), P(b, c), P(b, d), P(a, d)])
            r = -.32
            for a, b in (((b0, y0), (b1, y0)), ((b1, y0), (b1, y1)), ((b1, y1), (b0, y1)), ((b0, y1), (b0, y0))):
                q.cara([P(*a), P(*b), P(*b, r), P(*a, r)])
            if not es:
                q.cara([P(b0, y0, r), P(b1, y0, r), P(b1, y1, r), P(b0, y1, r)], z.choice((2, 3, 4)) if z.random() < prende * (1.6 if f == 0 else 1) else 1)
                c = (b0 + b1) / 2
                losa(c - .05, c + .05, r, r + .06, y0, y1, 6)
                losa(b0, b1, r, r + .06, y1 - .75, y1 - .67, 6)
            if f:
                losa(b0 - .16, b1 + .16, 0, .16, y1 + .02, y1 + .22)
                if f not in (1, len(pisos) - 1):
                    losa(b0 - .1, b1 + .1, 0, .2, y0 - .16, y0)
        if f in (1, len(pisos) - 1):  # balcón corrido
            losa(.3, ancho - .3, 0, .75, h0 - .12, h0 + .06)
            losa(.3, ancho - .3, .68, .73, h0 + .92, h0 + .98, 6)
            for j in range(int((ancho - .6) / (.14 if rejas else .5))):
                a = .33 + j * (.14 if rejas else .5)
                losa(a, a + .03, .69, .72, h0 + .05, h0 + .93, 6)
        if f == 0:
            losa(0, ancho, 0, .3, H - .35, H)
        h0 += H
    losa(-.1, ancho + .1, 0, .35, h0 - .35, h0)
    losa(-.1, ancho + .1, 0, .7, h0, h0 + .28)
    return h0 + .28


def _tejado(q, O, u, n, ancho, hondo, z0, z, prende=.2):
    """Mansarda de pizarra con buhardillas, y chimeneas en las medianeras."""
    P = lambda a, d, h: (O[0] + u[0] * a - n[0] * d, O[1] + u[1] * a - n[1] * d, O[2] + h)
    H, r = 3.3, 1.3
    q.cara([P(0, -.2, z0), P(ancho, -.2, z0), P(ancho, r, z0 + H), P(0, r, z0 + H)], 5)
    q.cara([P(0, r, z0 + H), P(ancho, r, z0 + H), P(ancho, hondo * .55, z0 + H + 1.3), P(0, hondo * .55, z0 + H + 1.3)], 5)
    q.cara([P(0, hondo * .55, z0 + H + 1.3), P(ancho, hondo * .55, z0 + H + 1.3), P(ancho, hondo, z0 + 1), P(0, hondo, z0 + 1)], 5)
    for a in (0, ancho):
        q.cara([P(a, 0, 0), P(a, -.2, z0), P(a, r, z0 + H), P(a, hondo * .55, z0 + H + 1.3), P(a, hondo, z0 + 1), P(a, hondo, 0)])
    q.cara([P(0, hondo, 0), P(ancho, hondo, 0), P(ancho, hondo, z0 + 1), P(0, hondo, z0 + 1)])
    k = max(1, round(ancho / 3.4))
    for i in range(k):
        c = (i + .5) * ancho / k
        bx = [P(a, d, z0 + h) for h in (.5, 2.6) for a, d in ((c - .75, .0), (c + .75, .0), (c + .75, 1.6), (c - .75, 1.6))]
        q.solido(bx, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
        q.solido([P(a, d, z0 + h) for h in (2.6, 2.75) for a, d in ((c - .9, -.15), (c + .9, -.15), (c + .9, 1.7), (c - .9, 1.7))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], 5)
        q.cara([P(c - .5, -.02, z0 + .75), P(c + .5, -.02, z0 + .75), P(c + .5, -.02, z0 + 2.35), P(c - .5, -.02, z0 + 2.35)], z.choice((2, 3, 4)) if z.random() < prende else 1)
    for a in (.45, ancho - .45):
        d, h = z.uniform(3, hondo - 4), z0 + H + z.uniform(1.8, 3.0)
        q.solido([P(x, y, t) for t in (z0, h) for x, y in ((a - .4, d), (a + .4, d), (a + .4, d + 2.6), (a - .4, d + 2.6))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        for j in range(4):
            y = d + .35 + j * .62
            q.solido([P(x, yy, t) for t in (h, h + .6) for x, yy in ((a - .13, y - .13), (a + .13, y - .13), (a + .13, y + .13), (a - .13, y + .13))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 6)


def _manzana(i):
    """Una manzana de 46 x 46 con patio: una docena de casas de alturas distintas."""
    if D.meshes.get(f"manzana{i}"):
        return D.meshes[f"manzana{i}"]
    z, q, L, F = random.Random(40 + i), Masa(), MANZANA, 12.5
    q.caja(-L / 2 - 2.6, L / 2 + 2.6, -L / 2 - 2.6, L / 2 + 2.6, -.5, .16, 7)
    for g in range(4):  # los cuatro lados; los de los costados, entre los otros dos
        t = g * math.pi / 2
        u, n = (math.cos(t), math.sin(t)), (math.sin(t), -math.cos(t))
        largo = L if g % 2 == 0 else L - 2 * F
        a, trozos = 0, []
        while largo - a > .1:
            w = z.choice((8.7, 11.6, 14.5))
            w = largo - a if largo - a - w < 7 else w
            trozos.append((a, w))
            a += w
        for a, w in trozos:
            O = [n[k] * L / 2 + u[k] * (a - largo / 2) for k in (0, 1)] + [.16]
            pisos = [4.4] + [3.35 + z.uniform(-.1, .2)] * z.choice((3, 4, 4, 5, 5))
            h = _fachada(q, O, u, n, w, pisos, z)
            _tejado(q, O, u, n, w, F, h, z)
    return q.malla(f"manzana{i}", _mats_ciudad(), normales=False)


PISOS = [5.4] + [3.7] * 5
Z_CUARTO = PISOS[0] + 2 * PISOS[1]


def _palacio():
    """El edificio del final de la avenida. En su ventana del centro está el cuarto encendido."""
    z, q = random.Random(7), Masa()
    A, F = 39.0, 16.0
    h = _fachada(q, (-A / 2, 0, 0), (1, 0), (0, -1), A, PISOS, z, .0, 3.0, hueco=(3, 6), rejas=True)
    _tejado(q, (-A / 2, 0, 0), (1, 0), (0, -1), A, F, h, z, .0)
    for i in range(14):  # pilastras de orden gigante
        x = -A / 2 + i * 3
        x = min(max(x, -A / 2 + .3), A / 2 - .3)
        q.caja(x - .3, x + .3, -.26, .02, PISOS[0], h - .6)
        q.caja(x - .4, x + .4, -.34, .02, h - 1.2, h - .6)
        q.caja(x - .4, x + .4, -.34, .02, PISOS[0], PISOS[0] + .5)
    q.corte([(-1.2, h), (-1.2, h + .4), (.4, h + .4), (.4, h)], -7.6, 7.6)
    q.solido([(x, y, h + .4 + a) for y in (-1.0, .4) for x, a in ((-7.6, 0), (7.6, 0), (0, 3.4))], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    q.caja(-A / 2 - 2, A / 2 + 2, -3, F + 3, -.5, .16, 7)
    pon("palacio", q.malla("palacio", _mats_ciudad(), normales=False))


def _cuarto():
    """El cuarto encendido: una mesa con su lámpara y alguien trabajando de espaldas."""
    z0, q = Z_CUARTO + .06, Masa()
    x, y0, y1, h = 1.48, .33, 5.4, 3.5
    q.cara([(-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0)], 1)
    q.cara([(-x, y1, 0), (x, y1, 0), (x, y1, h), (-x, y1, h)])
    q.cara([(-x, y0, h), (x, y0, h), (x, y1, h), (-x, y1, h)])
    for s in (-1, 1):
        q.cara([(s * x, y0, 0), (s * x, y1, 0), (s * x, y1, h), (s * x, y0, h)])
        for i in range(4):  # molduras de las paredes de lado
            a, b = y0 + .2 + i * 1.22, y0 + 1.22 + i * 1.22
            for c, d, e, f in ((a, b, 1.1, 1.15), (a, b, 3.0, 3.05), (a, a + .05, 1.1, 3.05), (b - .05, b, 1.1, 3.05), (a, b, .25, .3), (a, b, .85, .9), (a, a + .05, .25, .9), (b - .05, b, .25, .9)):
                q.caja(min(s * x, s * (x - .035)), max(s * x, s * (x - .035)), c, d, e, f)
        q.caja(min(s * x, s * (x - .04)), max(s * x, s * (x - .04)), y0, y1, 0, .16)
        q.caja(min(s * x, s * (x - .12)), max(s * x, s * (x - .12)), y0, y1, h - .14, h)
    q.caja(-x, x, y1 - .12, y1, h - .14, h)
    # estantería del fondo, llena
    z = random.Random(3)
    for k in range(7):
        q.caja(-1.25, 1.25, y1 - .34, y1, .1 + k * .42, .135 + k * .42, 2)
    for a in (-1.27, -.42, .42, 1.23):
        q.caja(a, a + .04, y1 - .35, y1, 0, 2.66, 2)
    for k in range(6):
        for a in (-1.22, -.37, .47):
            c = a
            while c < a + .72:
                w = z.uniform(.022, .055)
                if z.random() > .08:
                    q.caja(c, c + w * .93, y1 - .3, y1 - .06, .135 + k * .42, .135 + k * .42 + z.uniform(.2, .33), z.choice((3, 4, 4, 5, 5, 8, 8, 9)))
                c += w
    # mesa
    q.caja(-.85, .85, 3.35, 4.05, .74, .79, 2)
    for a in (-.8, .74):
        for b in (3.4, 3.94):
            q.caja(a, a + .06, b, b + .06, 0, .74, 2)
    for k in range(9):
        q.caja(.32 + z.uniform(-.02, .02), .62 + z.uniform(-.02, .02), 3.5 + z.uniform(-.01, .01), 3.9, .79 + k * .012, .801 + k * .012, 3)
    q.torno([(.09, 0), (.09, .015), (.015, .03), (.015, .36)], -.55, 3.75, .79, 6)
    q.torno([(.075, .42), (.15, .24)], -.55, 3.75, .79, 7, 24)
    me = q.malla("cuarto", [piedra("yeso", "white_plaster_02", 2.4, "#FFF0DA", .3, 1.5, .003, .2, 1.2), piedra("tarima", "old_wood_floor", 2, "#D9A878", .8, .8, .004, .3, 1, .4), color("nogal", "#3A2415", .4, mancha=.3, escala=6),
                            color("hojas", "#D8CBB2", .9), color("lomo", "#6B4A2B", .7), color("lomo2", "#2F2A22", .7), laton("laton"), brilla("tulipa", "#F2B04E", 5), color("lomo3", "#8A765A", .7), color("lomo4", "#3F2A1C", .6)], normales=False)
    pon("cuarto", me, (0, 0, z0))
    pon("alguien", persona("quieta", 2), (.14, 3.0, z0))
    a = foco((0, 2.6, z0 + 3.3), (0, 3.4, z0), 95, .9, 4150, nombre="techo")
    b = foco((-.55, 3.7, z0 + 1.3), (-.3, 4.6, z0 + 1.0), 30, .2, 4000, nombre="lampara")
    return a, b


def _adoquin():
    """El suelo de la ciudad, con el charco de luz dorada de cada farola: en la avenida, en las calles y en las travesías. El nodo «encendido» los sube."""
    m = piedra("adoquin", "cobblestone_floor_04", 6, "#CFC2B0", .3, .6, .02, .5, .1, .55, bruma=AIRE)
    m.cycles.emission_sampling = "NONE"
    N, L = m.node_tree.nodes, m.node_tree.links

    def cu(op, a, b=None, c=None):
        x = N.new("ShaderNodeMath")
        x.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None:
                L.new(v, x.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(x.inputs[i], "default_value", v)
        return x.outputs[0]
    t, q = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
    L.new(t.outputs["Object"], q.inputs[0])
    x, y = cu("ABSOLUTE", q.outputs[0]), q.outputs[1]
    cada = lambda v, d: cu("SUBTRACT", cu("FLOORED_MODULO", cu("ADD", v, d / 2), d), d / 2)
    charco = lambda a, b, r: cu("POWER", cu("ADD", 1, cu("DIVIDE", cu("ADD", cu("MULTIPLY", a, a), cu("MULTIPLY", b, b)), r)), -1.6)
    j = cada(y, 22)
    luz = cu("ADD", charco(cu("SUBTRACT", x, 11.2), j, 9), cu("ADD", charco(cada(cu("SUBTRACT", x, 69), PASO_C), j, 7), charco(cada(x, 20), cu("SUBTRACT", cu("ABSOLUTE", y), 27), 7)))
    v = N.new("ShaderNodeValue")
    v.name = "encendido"
    b = N["Principled BSDF"]
    tinta = N.new("ShaderNodeVectorMath")  # la luz se ve en la piedra, no encima de ella
    tinta.operation = "MULTIPLY"
    L.new(b.inputs["Base Color"].links[0].from_socket, tinta.inputs[0])
    tinta.inputs[1].default_value = [x * 3.4 for x in rgb("#E3A03A")[:3]]
    L.new(tinta.outputs[0], b.inputs["Emission Color"])
    d, k = N.new("ShaderNodeCameraData"), N.new("ShaderNodeMapRange")
    for i, w in ((1, 90), (2, 380), (3, .5), (4, 2.4)):
        k.inputs[i].default_value = w
    L.new(d.outputs["View Distance"], k.inputs[0])
    L.new(cu("MULTIPLY", cu("MULTIPLY", luz, v.outputs[0]), k.outputs[0]), b.inputs["Emission Strength"])
    return m


def _farola():
    q = Masa()
    q.torno([(.22, 0), (.2, .5), (.09, .7), (.07, 3.6), (.12, 3.75), (.05, 3.9)], n=10)
    q.torno([(.10, 3.9), (.2, 4.0), (.24, 4.35), (.12, 4.5)], m=1, n=10)
    q.torno([(.27, 4.48), (.1, 4.72), (.0, 4.9)], n=10)
    return q.malla("farola", [color("hierro", "#0D0C0B", .5, bruma=AIRE), brilla("farol", "#F2A93B", 14, bruma=LUCES)])


def partecita(c):
    """Un cuarto con luz; la cámara se retira y era una ventana de un edificio, el edificio uno de miles, y la ciudad se levanta y se cierra por encima."""
    _ligero(.08)
    techo, lampara = _cuarto()
    bpy.context.scene.render.motion_blur_shutter = .3
    _palacio()
    t0 = c.en("partecita", si_no=c.dura * .38)
    n = round(c.dura * FPS) + 3
    z = random.Random(12)
    XS = [s * (AVENIDA / 2 + MANZANA / 2 + k * PASO_C) for k in range(5) for s in (-1, 1)]
    suelo = Masa()
    suelo.cara([(-420, -PASO_C / 2 - 2, 0), (420, -PASO_C / 2 - 2, 0), (420, PASO_C / 2 + 2, 0), (-420, PASO_C / 2 + 2, 0)])
    calle = suelo.malla("calle", [_adoquin()], normales=False)
    farola = _farola()

    def fila(y, xs, p=None):
        pon("calle", calle, (0, y, z.uniform(-.004, .004)), p=p)
        for x in xs:
            pon("manzana", _manzana(z.randrange(6)), (x, y, 0), (0, 0, 90 * z.randrange(4)), p=p)
        for s in (-1, 1):
            for b in (-22, 0, 22):
                pon("farola", farola, (s * 11.2, y + b, 0), p=p)
    for k in range(5):
        fila(-37 - k * PASO_C, XS)
    pon("calle", calle, (0, 23, -.01))
    for x in (19.5 + 14 + MANZANA / 2 + k * PASO_C for k in range(4)):
        for s in (-1, 1):
            pon("manzana", _manzana(z.randrange(6)), (s * x, 10, 0), (0, 0, 90 * z.randrange(4)))
    # detrás del palacio, cada fila de manzanas es una lámina; juntas se enrollan sobre un cilindro que se va cerrando
    Y0, R = 24.0, 150.0
    ts = np.arange(n) / FPS
    cur = _sube(t0 + .05, c.dura * 1.04, ts) ** 1.4 / R
    for k in range(9):
        s = 30 + k * PASO_C
        p = padre(f"fila{k}", (0, Y0 + s, 0))
        fila(0, XS, p)
        a = s * np.maximum(cur, 1e-7)
        _graba(p, 0, location=np.stack([0 * a, Y0 + np.sin(a) / np.maximum(cur, 1e-7), (1 - np.cos(a)) / np.maximum(cur, 1e-7)], 1), rotation_euler=np.stack([a, 0 * a, 0 * a], 1))
    # luz de tarde rasante y cielo de polvo
    l = D.lights.new("sol", "SUN")
    l.energy, l.angle, l.color = 8.5, .02, kelvin(4500)
    o = D.objects.new("sol", l)
    bpy.context.scene.collection.objects.link(o)
    mira(o, (.8, .42, -.36))
    l = D.lights.new("sol-alto", "SUN")  # la misma tarde, para la parte de la ciudad que ya cuelga del techo
    l.energy, l.angle, l.color = 3.5, .05, kelvin(4300)
    o = D.objects.new("sol-alto", l)
    bpy.context.scene.collection.objects.link(o)
    mira(o, (.85, .2, .36))
    w = bpy.context.scene.world
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    g, x, r = [N.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB")]
    L.new(g.outputs["Generated"], x.inputs[0])
    L.new(x.outputs[2], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, rgb("#8A5F35"), .6, rgb("#1C1815")
    L.new(r.outputs[0], N["Background"].inputs[0])
    N["Background"].inputs[1].default_value = .5
    luce(D.materials["adoquin"], (0, .35), (max(.01, t0 - .2), .35), (t0 + .5, 1.8))
    # las ventanas de la ciudad se encienden por tandas al irse la cámara
    for i, v in enumerate((3.2, 4.0, 2.8)):
        a = t0 - .25 + .28 * i
        luce(D.materials[f"ventana{i}"], (0, 0), (max(.01, a), 0), (a + .3, v))
    for t, k, w0 in ((0, 1, 4150), (t0, 2.5, 3800), (c.dura * .75, 9, 2900), (c.dura, 16, 2700)):  # de lejos, la única ventana del palacio: brilla y se dora
        for f, e0 in ((techo, 95), (lampara, 30)):
            f.data.energy, f.data.color = e0 * k, kelvin(w0)
            f.data.keyframe_insert("color", frame=1 + t * FPS)
            f.data.keyframe_insert("energy", frame=1 + t * FPS)
    # la retirada: la misma proporción en cada instante, sin girar, con la ventana siempre en el centro
    zc = Z_CUARTO + 1.55
    k = camara((0, 0, zc), (0, 9, zc), 24, 5.6, (0, 4, zc))
    k.data.clip_start, k.data.clip_end = .05, 3000
    u = np.clip(ts / c.dura, 0, 1)
    u = (.2 * u + .8 * (u * u * (3 - 2 * u))) ** .97
    d = 5.05 * (205 / 5.05) ** u
    alto = 34 * (d / 205) ** 1.0
    sube = math.radians(7) * _sube(t0, c.dura, ts)
    _graba(k, 0, location=np.stack([0 * d, 5.2 - d, zc + alto], 1), rotation_euler=np.stack([math.pi / 2 - np.arctan2(alto * .55, d) + sube, 0 * d, 0 * d], 1))
    k.data.dof.use_dof = False


# ── 3. la torre del reloj ──────────────────────────────────────────────
def abaco(c):
    """Dentro de un reloj de torre: engranajes más altos que una persona, girando, y la esfera encendida por la tarde al fondo."""
    _ligero(.09)
    B = (9, 26, "#2A1C10", .55)
    R, Y = 3.0, 8.0  # la esfera: radio y a qué distancia; su centro es el origen
    mu = piedra("sillar", "large_sandstone_blocks_01", 3.6, "#EBDDC9", .25, .75, .05, .5, .3, .9, bruma=B, azar=False)
    li = piedra("dovela", "white_rough_plaster", 2.2, "#E9DAC4", .3, .8, .015, .5, .6, .9, bruma=B)
    hi = color("hierro_", "#14110F", .45, .6)
    ma = piedra("viga", "old_wood_floor", 3, "#8A6A4C", .5, .4, .01, .4, .8, .8, bruma=B)
    cir = lambda r, n=96: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    recorte("pared", [[(-7, -10), (7, -10), (7, 14), (-7, 14)], cir(R + .12)], 1.2, mu, (0, Y + .6, 0), (90, 0, 0), r=.04)
    q = Masa()
    N = 36
    for k in range(N):  # dovelas alrededor de la esfera
        a0, a1 = [2 * math.pi * (k + e) / N for e in (.012, .988)]
        r1 = R + .95 + (.12 if k % 2 else 0)
        c4 = [(r * math.cos(a), r * math.sin(a)) for r, a in ((R + .1, a0), (r1, a0), (r1, a1), (R + .1, a1))]
        q.solido([(x, y, z) for y in (Y - .16, Y + .2) for x, z in c4], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    pon("dovelas", q.malla("dovelas", [li], .025))
    for s in (-1, 1):
        caja("lado", (1, 24, 24), mu, (s * 5.1, 0, -10), r=.02)
        for y in (1.6, 4.6):
            caja("pilar", (.8, .7, 24), li, (s * 4.4, y, -10), r=.03)
    for y in (1.6, 4.6, 7.2):  # vigas del techo
        caja("viga", (10, .42, .5), ma, (0, y, 6.0), r=.03)
        for s in (-1, 1):
            caja("tornapunta", (.3, .32, 3.4), ma, (s * 4.2, y, 3.8), (0, -s * 42, 0), r=.03)
    for x in (-2.6, 0, 2.6):
        caja("vigueta", (.3, 14, .3), ma, (x, 2, 6.5), r=.02)
    # la esfera: cristal opal, aros, radios y rayas de los minutos. Sin números
    me = D.meshes.new("opal")
    P = cir(R + .15)
    me.from_pydata([(x, 0, z) for x, z in P], [], [tuple(range(len(P)))])
    m, NN, LL, po, cu, tr, ti, fin = _grafo("opal")
    o_ = po("TexCoord", sale=3)
    dist = po("VectorMath", o_, (-1.3, 0, 1.0), aj=dict(operation="DISTANCE"), sale=1)
    nu = po("TexNoise", o_, Scale=1.6, Detail=6, Roughness=.65)
    luzz = cu("MULTIPLY", tr(dist, 0, 5.2, 2.5, .6), tr(nu, .3, .7, .72, 1.08))
    fin(Base_Color=(.1, .07, .04, 1), Emission_Color=ti(tr(dist, .5, 4.6), rgb("#FFC46C"), rgb("#B96A1E")), Emission_Strength=luzz, Roughness=.4)
    pon("opal", me, (0, Y + .30, 0)).data.materials.append(m)
    q = Masa()

    def raya(r0, r1, a, w, y=Y + .16, g=.08):
        u, v = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        c4 = [(u[0] * r + v[0] * s, u[1] * r + v[1] * s) for r, s in ((r0, -w), (r0, w), (r1, w), (r1, -w))]
        q.solido([(x, yy, z) for yy in (y - g, y) for x, z in c4], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])

    def aro(r0, r1, y=Y + .16, g=.1):
        M = 96
        for k in range(M):
            a0, a1 = 2 * math.pi * k / M, 2 * math.pi * (k + 1) / M
            c4 = [(r * math.cos(a), r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            q.solido([(x, yy, z) for yy in (y - g, y) for x, z in c4], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3)])
    for r0, r1 in ((R - .1, R + .14), (R - .42, R - .37), (R - 1.12, R - 1.06), (.42, .5)):
        aro(r0, r1)
    for k in range(60):
        raya(R - .38, R - .1, k * math.pi / 30, .018)
    for k in range(12):
        raya(R - 1.08, R - .44, k * math.pi / 6, .085 if k % 3 else .13)
        raya(.45, R - 1.1, (k + .5) * math.pi / 6, .016)
    pon("rejilla", q.malla("rejilla", [hi], normales=True))
    for largo, w, a0, vel in ((1.75, .11, -52, .5), (2.6, .075, 38, 6)):  # agujas, vistas del revés
        q = Masa()
        q.solido([(x, y, z) for y in (-.03, .03) for x, z in ((-w * .7, -.5), (w * .7, -.5), (w, .2), (w * .45, largo * .8), (0, largo), (-w * .45, largo * .8), (-w, .2))], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)])
        p = pon("aguja", q.malla("aguja", [hi], .01), (0, Y + .02, 0))
        n = round(c.dura * FPS) + 3
        _graba(p, 0, rotation_euler=[(0, math.radians(a0 - vel * i / FPS), 0) for i in range(n)])
    # los engranajes: 75 veces los del escritorio del banquero
    K = 75
    for rs, en, vel in (([(44, None, 0), (16, 0, -9), (36, 1, -22), (24, 0, 82)], (-2.95, 5.6, -3.7), .16), ([(36, None, 0), (14, 0, 200)], (3.75, 6.6, 2.6), -.13)):
        p = padre("tren", en)
        p.scale = (K,) * 3
        t = tren(rs, en=(0, 0, 0), metales=("laton", "bronce", "laton", "laton"))
        for r in t:
            r.parent = p
        mueve_tren(t, 0, c.dura + .2, vel, 0)
    # pasarela y alguien que mira
    caja("pasarela", (10, 1.1, .16), ma, (0, 6.75, -3.32), r=.02)
    for y in (6.25,):
        for z in (.55, 1.0):
            caja("baranda", (10, .05, .05), hi, (0, y, -3.16 + z), r=.01)
        for x in np.arange(-4.5, 4.6, .9):
            caja("poste", (.045, .045, 1.05), hi, (float(x), y, -3.16), r=.008)
    pon("alguien", persona("quieta", 4), (.55, 6.8, -3.16))
    w = bpy.context.scene.world
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .7, .5, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .03
    foco((-3.6, -1.5, 4.5), (-.5, 5.6, -2.5), 1300, .8, 4400, nombre="tarde")
    foco((3.2, -3, 0), (1, 6, -3), 160, 3, 4800, nombre="relleno")
    for e, a, v in (((-3.4, 2, -1), (-3, 5.6, -3.5), 260), ((3.5, 2.6, .5), (3.5, 6.6, 2), 260), ((1.6, 1.5, -6.5), (.6, 5.6, -4.4), 70)):
        l = foco(e, a, v, 1.4, 3600, alto=3.5, nombre="reflejo")
        l.visible_diffuse = False
    camina(c, (0, -4.4, -1.5), (0, Y, -.55), 25, 4, (0, 6.5, -2), anda=.6)
