"""Los clientes inventados: cientos de muñecos de madera sin pintar, en un solo objeto que se mueve con una tabla, y lo que les rodea en «mil clientes de madera».

  turba(c, P, A, …)      N muñecos: P (fotogramas, N, 3) dónde está cada uno y A (fotogramas, N) hacia dónde mira. Con `caras=False` no tienen cara
  cliente(k, en, gira)   uno suelto, con la cabeza aparte: p["cabeza"], p["entero"]
  prota(en, gira)        el de la americana azul, con gafas y barba
  producto(en)           tu producto: la caja roja con su cinta de latón. Lo único vivo del vídeo
  portatil(en)           un portátil de nogal y latón, tan alto como dos muñecos, con la pantalla encendida
  bocadillo, puertas, hilo_rojo
"""
import math

import numpy as np

from taller import *
from piezas import atrezzo as At, fichas as Fi, munecos as M
from piezas.laton import funde
from piezas.munecos import padre, pega

ROJO = "#B4231B"
Z = .0555  # el centro de la cabeza de un muñeco de 7 cm
R = .0124
_mat = {}


def cruda():
    """Haya sin pintar: cada muñeco con su veta y su tono."""
    if "cruda" not in _mat:
        m = M.madera(None, "haya-cruda")
        t = m.node_tree
        N, L = t.nodes, t.links
        b, r, mp, tx = N["Principled BSDF"], next(n for n in N if n.type == "VALTORGB"), next(n for n in N if n.type == "MAPPING"), next(n for n in N if n.type == "TEX_COORD")
        o, h, q, s = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeHueSaturation"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeVectorMath")
        q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = .52, 1.10
        s.operation = "SCALE"
        s.inputs[0].default_value = (3.1, 5.7, 2.3)
        L.new(o.outputs["Random"], q.inputs["Value"]), L.new(q.outputs[0], h.inputs["Value"])
        L.new(o.outputs["Random"], s.inputs["Scale"]), L.new(s.outputs[0], mp.inputs["Location"])
        L.new(r.outputs[0], h.inputs["Color"]), L.new(h.outputs[0], b.inputs["Base Color"])
        _mat["cruda"] = m
    return _mat["cruda"]


def _pelo(c):
    if c not in _mat:
        _mat[c] = M.madera(c, "pelo-" + c[1:])
    return _mat[c]


# alto, ancho, y lo que lleva en la cabeza: así no son mil veces el mismo
TIPOS = ((.050, 1.00, "corto", "#4A2E1D"), (.056, .92, "melena", "#7A4A2A"), (.043, 1.08, "corto", "#1F1612"), (.058, .98, None, None),
         (.052, 1.06, "gorro", "#6B5A48"), (.047, .98, "mono", "#2C1D15"), (.054, 1.10, "corto", "#A79E92"), (.040, 1.00, "melena", "#B08445"))


def _tocado(cual, k, color):
    """El pelo o el sombrero, con su origen en el centro de la cabeza."""
    r, m = R * k, _pelo(color)
    if cual == "gorro":
        return [torno("gorro", [(r * a, r * b) for a, b in ((1.62, .30), (1.66, .36), (1.60, .42), (1.08, .46), (1.04, .95), (.86, 1.22), (.40, 1.30), (0, 1.31))], m, vueltas=40, gira=(-9, 4, 0))]
    baja = {"corto": 92, "melena": 118, "mono": 88}[cual]
    q = [(1.10 * r * math.sin(math.radians(a)), 1.13 * r * math.cos(math.radians(a))) for a in np.linspace(baja, 0, 16)]
    q = [(.96 * r * math.sin(math.radians(baja)), 1.0 * r * math.cos(math.radians(baja)))] + q
    L = [torno("pelo", q, m, vueltas=40, gira=(-46 if cual != "melena" else -56, 0, 0))]
    if cual == "mono":
        L.append(torno("mono", [(.46 * r * math.sin(a), -.46 * r * math.cos(a)) for a in np.linspace(0, math.pi, 14)], m, (0, .72 * r, 1.12 * r), 24))
    return L


def cliente(tipo=0, en=(0, 0, 0), gira=0, caras=True, alto=None):
    """Un cliente inventado, de haya sin pintar. Mira a −y. p["cabeza"] gira con lo que lleva puesto; p["entero"] es el cuerpo con ella."""
    h, gordo, cual, color = TIPOS[tipo % len(TIPOS)]
    h = alto or h
    p = M.muneco("cliente", h, None, en, gira, ojos=caras)
    k, hijos = h / .07, list(p.children)
    cu, ca = padre("cliente-entero"), padre("cliente-cabeza", (0, 0, .0440 * k))
    for o in hijos:
        n = o.name.split(".")[0]
        if n != "ojo":
            o.data.materials[0] = cruda()
        if n.endswith("-cuerpo"):
            o.scale = (gordo, gordo, 1)
            o.parent = cu
        else:
            o.parent = ca
            o.location.z -= .0440 * k
    for o in _tocado(cual, k, color) if cual else []:
        o.location.z += (Z - .0440) * k
        o.parent = ca
    pega(cu, ca)
    pega(p, cu)
    p["cabeza"], p["entero"], p["k"] = ca, cu, k
    return p


def _molde(tipo, caras):
    n = f"molde-{tipo}-{int(caras)}"
    if n in D.objects:
        return D.objects[n]
    p = cliente(tipo, caras=caras)
    q = [p, *p.children_recursive]
    me = funde(n, [o for o in q if o.type == "MESH"])
    for o in q:
        try:
            D.objects.remove(o)
        except ReferenceError:
            pass
    return D.objects.new(n, me)


def tiempo(c):
    """Los segundos de cada fotograma, en columna: (F, 1)."""
    return np.arange(round(c.dura * FPS) + 2)[:, None] / FPS


def suave01(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def hacia(dx, dy):
    """El giro para mirar hacia (dx, dy): un muñeco sin girar mira a −y."""
    return np.arctan2(dx, -dy)


def anda_(T, frec, fase, cuanto=1.0, alto=.0045, vaiven=.10):
    """Los saltitos de quien anda: lo que sube y lo que se ladea. `cuanto`: 0 quieto, 1 andando."""
    s = np.sin(math.pi * frec * T + fase)
    return alto * np.abs(s) * cuanto, vaiven * s * cuanto


def turba(c, P, A, cabecea=0.0, ladea=0.0, tipo=None, caras=True, semilla=1):
    """La multitud. P (F, N, 3), A (F, N) en radianes; `cabecea` y `ladea` (F, N): inclinado hacia delante y hacia un lado."""
    F, N = P.shape[:2]
    A, X, Y = [np.broadcast_to(np.asarray(q, float), (F, N)) for q in (A, cabecea, ladea)]
    Q = Fi._quat([("z", A), ("x", X), ("y", Y)])
    tipo = np.random.default_rng(semilla).integers(0, len(TIPOS), N) if tipo is None else np.asarray(tipo)
    L = []
    for k in sorted(set(tipo.tolist())):
        i = tipo == k
        o = Fi.monton(f"turba-{k}", P[:, i], Q[:, i])
        for n in o.modifiers["fichas"].node_group.nodes:
            if n.bl_idname == "GeometryNodeObjectInfo":
                n.inputs["Object"].default_value = _molde(k, caras)
        D.collections["brilla"].objects.unlink(o)
        L.append(Fi.corre(o, 0) if F > 1 else o)
    return L


def panal(x0, x1, y0, y1, paso=.0255, suelto=.0030, semilla=1):
    """Sitios al tresbolillo, un poco desordenados: (N, 2)."""
    g, L = np.random.default_rng(semilla), []
    for j, y in enumerate(np.arange(y0, y1, paso * .87)):
        L += [(x + (j % 2) * paso / 2, y) for x in np.arange(x0, x1, paso)]
    L = np.array(L)
    return L + g.uniform(-suelto, suelto, L.shape)


# ── prota ──────────────────────────────────────────────────────────────
def prota(en=(0, 0, 0), gira=0, alto=.066):
    """El que pregunta: americana azul, camisa verde oscura, gafas, pelo negro y barba corta."""
    p = M.muneco("prota", alto, "#26382E", en, gira)
    k, hijos = alto / .07, list(p.children)
    cu, ca = padre("prota-entero"), padre("prota-cabeza", (0, 0, .0440 * k))
    for o in hijos:
        if o.name.split(".")[0].endswith("-cuerpo"):
            o.parent = cu
        else:
            o.parent = ca
            o.location.z -= .0440 * k
    negro = "#1A1411"
    lado = lambda a: min(a, 360 - a)
    pelo = At.casquete("pelo", k, lambda a: 58 + 34 * At._suavon((lado(a) - 40) / 26) + 16 * At._suavon((lado(a) - 100) / 50), lambda a, th: .0010 + .0013 * At._suavon((60 - lado(a)) / 50) * At._suavon((th - 14) / 30) + .0006 * At._suavon((th - 60) / 40), M.madera(negro, "pelo-prota"), surcos=46, onda=1.4)
    for o in (pelo, At.barba(k, .0002, "#2A1E18", ancho=52, surcos=40, baja=7), At.cejas(k, negro, 12, .0008), At.gafas(k)):
        o.location.z += (Z - .0440) * k
        o.parent = ca
    pega(cu, ca, At.bata(k, "#28457C", "#22372B"))
    pega(p, cu)
    p["cabeza"], p["entero"], p["k"] = ca, cu, k
    return p


# ── cosas ──────────────────────────────────────────────────────────────
def producto(en=(0, 0, 0), gira=0, lado=.026):
    """Tu producto: una caja lacada en rojo, con su tapa, su cinta de latón y un tirador."""
    p, a = padre("producto", en, gira), lado
    m, la = liso(ROJO, .30, relieve=.10, grano=900, mancha=.16, barniz=.5, nombre="laca-roja"), At.metal("#D8B062", .28, .35, "laton-cinta")
    h = a * .86
    pega(p, caja("caja", (a, a, h * .74), m, r=a * .035), caja("tapa", (a * 1.07, a * 1.07, h * .28), m, (0, 0, h * .72), r=a * .04))
    t, w = a * .012, a * .15
    q = []
    for g in (0, 90):
        q += [caja("cinta", (w, a * 1.07 + 2 * t, h * .28 + t), la, (0, 0, h * .72), (0, 0, g), r=t * .6), caja("cinta", (w, a + 2 * t, h * .73), la, (0, 0, .0002), (0, 0, g), r=t * .6)]
    q.append(torno("tirador", [(0, 0), (a * .10, 0), (a * .07, a * .05), (a * .06, a * .09), (a * .12, a * .16), (a * .13, a * .22), (a * .08, a * .28), (0, a * .29)], la, (0, 0, h + t), 40))
    for o in q:
        Fi.brilla(o)
    pega(p, *q)
    p["alto"] = h
    return p


def portatil(en=(0, 0, 0), gira=0, ancho=.205, fondo=.130, alto=.134, luz=1.0, cae=12):
    """Un portátil de nogal con cantos de latón y teclas de haya. La pantalla da luz. p["y"]: la bisagra; p["luz"], p["brillo"]: para encenderla."""
    p = padre("portatil", en, gira)
    nog, la = mueble_(), At.metal("#D0A85C", .34, .45, "laton-portatil")
    g = .0062
    pega(p, caja("base", (ancho, fondo, g), nog, r=.0016), Fi.brilla(caja("canto", (ancho + .0012, fondo + .0012, .0014), la, (0, 0, g * .38), r=.0005)))
    te, me = At.mueble("oak_veneer_01", .10, .62, .8, .16), None
    nx, ny = 13, 5
    px, py = ancho * .86 / nx, fondo * .50 / ny
    for j in range(ny):
        for i in range(nx):
            o = caja("tecla", (px * .84, py * .82, .0016), te, r=.0004) if me is None else D.objects.new("tecla", me)
            if me is None:
                me = o.data
            else:
                bpy.context.scene.collection.objects.link(o)
                bisel(o, .0004)
            o.location = ((i - (nx - 1) / 2) * px, fondo * .5 - .020 - (j + .5) * py, g)
            o.parent = p
    pega(p, caja("raton", (ancho * .30, fondo * .25, .0005), te, (0, -fondo * .33, g), r=.0002))
    y = fondo / 2 - .004
    t = padre("tapa", (0, y, g))
    t.rotation_euler.x = math.radians(-cae)
    m, _, N, L, b = At.T._nuevo("pantalla")
    b.inputs["Base Color"].default_value = rgb("#20160C")
    b.inputs["Roughness"].default_value = .25
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FFC987"), .62 * luz
    pega(t, caja("tapa", (ancho, .0052, alto), nog, (0, .0026, 0), r=.0016), Fi.brilla(caja("marco", (ancho * .955, .0012, alto * .915), la, (0, -.0006, alto * .045), r=.0004)), caja("pantalla", (ancho * .93, .0012, alto * .875), m, (0, -.0014, alto * .065), r=.0002))
    f = foco((0, -.006, alto * .5), (0, -.3, alto * .1), .9 * luz, ancho * .9, 3300, alto * .8, "luz-pantalla")
    f.visible_camera = f.visible_glossy = False
    f.parent = t
    pega(p, t)
    p["y"], p["luz"], p["brillo"], p["suelo"] = y, f, m, g
    return p


def mueble_():
    return At.mueble("walnut_veneer", .16, .55, 1.0, .06, 0, (.30, .5))


def prende(p, *claves):
    """La pantalla sube y baja: (segundo, cuánto)."""
    e = p["brillo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    a, w = e.default_value, p["luz"].data.energy
    for t, q in claves:
        e.default_value = a * q
        e.keyframe_insert("default_value", frame=1 + t * FPS)
        p["luz"].data.energy = w * q
        p["luz"].data.keyframe_insert("energy", frame=1 + t * FPS)


def _dibujo(cual, r):
    if cual == "corazon":
        q = [(16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)]
        return [[(x * r / 17, y * r / 17 + r * .1) for x, y in q]]
    if cual == "aspa":
        w, L = r * .20, r * .82
        q = [(w, w), (L, w), (L, -w), (w, -w), (w, -L), (-w, -L), (-w, -w), (-L, -w), (-L, w), (-w, w), (-w, L), (w, L)]
        c = math.sqrt(.5)
        return [[(c * (x - y), c * (x + y)) for x, y in q]]
    if cual == "puntos":
        return [[(dx * r * .66 + r * .22 * math.cos(a), r * .22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for dx in (-1, 0, 1)]
    q = [((r if i % 2 == 0 else r * .44) * math.sin(math.pi * i / 5), (r if i % 2 == 0 else r * .44) * math.cos(math.pi * i / 5)) for i in range(10)]
    return [q]


def bocadillo(cual="corazon", en=(0, 0, 0), gira=0, ancho=.030, color="#5A3A22"):
    """Un bocadillo de madera de pie, con un dibujo pequeño embutido. Su origen es la punta del rabito."""
    p, h = padre("bocadillo", en, gira), ancho * .74
    q = [(x, y + h / 2 + ancho * .16) for x, y in redondo(ancho, h, h * .36, 8)]
    q[27:27] = [(-ancho * .12, ancho * .16), (-ancho * .02, 0), (ancho * .09, ancho * .16)]  # el rabito, en medio del lado de abajo
    pega(p, recorte("bocadillo", [q], .0030, At.mueble("oak_veneer_01", .09, 1.05, .8, .10), (0, 0, 0), (90, 0, 0), .0005))
    pega(p, recorte("dibujo", [[(x, y + h / 2 + ancho * .16) for x, y in z] for z in _dibujo(cual, h * .30)], .0010, liso(color, .5, relieve=.2, nombre="dibujo-" + cual), (0, -.0017, 0), (90, 0, 0), .0002))
    return p


def salta_(p, t, tam=1.0, dura=.26):
    """Sale de la nada con un rebote pequeño."""
    for s, k in ((0, .001), (t, .001), (t + dura * .55, 1.12), (t + dura * .8, .96), (t + dura, 1.0)):
        clave(p, s, scale=(k * tam,) * 3)
    ritmo(p, "SINE", "EASE_IN_OUT")


def hilo_rojo(a, b, t0, t1, r=.00085, sube=0.0):
    """Un hilo de lana roja que va de `a` a `b` entre los segundos t0 y t1."""
    a, b = Vector(a), Vector(b)
    d = b - a
    if "hilo" not in _mat:
        _mat["hilo"] = liso("#C2281D", .85, relieve=.5, grano=2600, mancha=.15, nombre="hilo-rojo")
    o = torno("hilo", [(r, 0), (r, 1)], _mat["hilo"], a, 8)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for t, k in ((0, .001), (max(.001, t0), .001), (t1, 1)):
        clave(o, t, scale=(1, 1, d.length * k))
    ritmo(o, "SINE", "EASE_OUT")
    return o


def puertas(en=(0, 0, 0), ancho=.094, alto=.128):
    """Un portón de dos hojas de nogal en su marco. p["hoja0"], p["hoja1"]: giran en z (abrir hacia el fondo: 0 a −100 y 0 a 100)."""
    p, nog, la = padre("puertas", en), At.mueble("walnut_veneer", .14, .60, 1.05, .08, 0, (.30, .5)), At.metal("#D8B062", .28, .4, "laton-puerta")
    g, f = .011, .014
    for s in (-1, 1):
        pega(p, caja("jamba", (g, f, alto + g), nog, (s * (ancho / 2 + g / 2), 0, 0), r=.0012))
    pega(p, caja("dintel", (ancho + 2 * g + .010, f + .004, g), nog, (0, 0, alto + .0006), r=.0014))
    for i, s in enumerate((-1, 1)):
        w = ancho / 2 - .0006
        q = padre(f"hoja{i}", (s * ancho / 2, 0, .0006))
        x = -s * w / 2
        pega(q, caja("hoja", (w, .0050, alto - .0014), nog, (x, 0, 0), r=.0008))
        for z, h in ((.010, alto * .36), (alto * .46, alto * .44)):
            pega(q, caja("cuarteron", (w * .66, .0074, h), nog, (x, 0, z), r=.0016))
        pega(q, Fi.brilla(torno("pomo", [(0, 0), (.0012, 0), (.0010, .003), (.0026, .0046), (.0028, .0062), (.0018, .0076), (0, .008)], la, (-s * (w - .0060), -.0030, alto * .42), 32, (90, 0, 0))))
        pega(p, q)
        p[f"hoja{i}"] = q
    return p
