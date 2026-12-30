"""El móvil de cuna de «Grok Bot»: nubes de algodón colgadas de hilos y, en cada una, un trabajador de madera azul cielo con su portátil diminuto.

  puesto(en, gira, …)    una nube con su trabajador, su mesita y su portátil. p["obrero"], p["cabeza"], p["brazo0"], p["brazo1"], p["tapa"], p["luz"]
  nube(en, …), copo      la nube sola, y un copo de algodón suelto (humo, polvo)
  mece, teclea, mira_    lo que hacen: balancearse, teclear, mover la cabeza
  tu(en)                 tú: camisa clara y pelo oscuro, siempre el mismo. p["cabeza"], p["entero"], p["brazo0"], p["brazo1"]
  mirones(c, P, A)       la multitud con la barbilla levantada
  coche, cohete, noria, movil, escalera_tijera, pagina, bocadillo_colgado, mesa_reunion, aro

A tamaño real, en metros. El origen de una nube es su asiento, donde pisa el trabajador; la nube mide 13 x 8 x 7 cm. Lo único vivo es el AZUL cielo.
"""
import math
import random

import numpy as np
from mathutils import noise

from taller import *
from piezas import atrezzo as A, fichas as Fi, v100_gente as G, v200_mini as M2
from piezas.laton import funde
from piezas.munecos import madera, padre, pega
from piezas.vbot_automata import _blando, _va, mueve

rad = math.radians
AZUL, CIELO = "#1E8FE0", "#7CC6FF"
_mat = {}


def _una(n, hace, *a, **k):
    if n not in _mat:
        _mat[n] = hace(*a, **k)
    return _mat[n]


nogal = lambda: _una("nogal", lambda: A.mueble("walnut_veneer", .10, .80, 1.0, .10, 0, (.32, .52)))
roble = lambda: _una("roble", lambda: A.mueble("oak_veneer_01", .09, 1.0, .85, .10))
haya = lambda: _una("haya", lambda: madera(None, "haya-112"))
azul = lambda: _una("azul", lambda: madera(AZUL, "azul-cielo"))
dorado = lambda: _una("dorado", lambda: A.metal("#D8B062", .28, .35, "laton-112"))
hilo_ = lambda: _una("hilo", lambda: A.fibra("#E9E2D2", "hilo-algodon"))


# ── el algodón ─────────────────────────────────────────────────────────
def algodon():
    """Blanco roto y mate, con hebras y bolitas; deja pasar un poco de luz por los bordes."""
    if "algodon" in _mat:
        return _mat["algodon"]
    m, t, N, L, b = A.T._nuevo("algodon")
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1, .05
    b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = .8, .5
    L.new(A._mezcla(t, A._ruido(t, 260, 6, a=0, b=1), "#EDF1F7", "#FBFDFF"), b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#C9DCF2"), .075  # la luz que se cuela entre las fibras: sin ella, las sombras son de piedra
    A._relieve(t, A._ruido(t, 520, 9, estira=(1, 1, 2.2)), .40, .0010)
    _mat["algodon"] = m
    return m


def _bulto(bolas, semilla, voxel=.00095, fuerza=1.0):
    """Una masa de algodón: varias bolas fundidas en una y deshilachadas con ruido."""
    b = bmesh.new()
    for x, y, z, rx, ry, rz in bolas:
        q = bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)["verts"]
        bmesh.ops.scale(b, vec=(rx, ry, rz), verts=q)
        bmesh.ops.translate(b, vec=(x, y, z), verts=q)
    me = D.meshes.new("bulto")
    b.to_mesh(me)
    o = obj("bulto", me)
    r = o.modifiers.new("funde", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("alisa", "SMOOTH")
    s.factor, s.iterations = .6, 5
    bpy.context.view_layer.update()
    f = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(o)
    V, W = np.empty(len(f.vertices) * 3), np.empty(len(f.vertices) * 3)
    f.vertices.foreach_get("co", V), f.vertices.foreach_get("normal", W)
    V, W = V.reshape(-1, 3), W.reshape(-1, 3)
    d = Vector((semilla * 3.1, semilla * 1.7, 0))
    k = np.array([.0026 * noise.noise(Vector(v) * 80 + d) + .0007 * noise.noise(Vector(v) * 230 + d) + .0004 * noise.noise(Vector(v) * 620 + d) for v in V])
    V = V + W * (k * fuerza)[:, None]
    f.vertices.foreach_set("co", V.ravel())
    f.polygons.foreach_set("use_smooth", [True] * len(f.polygons))
    f.update()
    f.materials.append(algodon())
    return f, V, W


def _pelusa(V, W, n, semilla, largo=(.002, .0068), libre=lambda v: True):
    """Las hebras sueltas que hacen que el borde no sea un borde."""
    r, L = np.random.default_rng(semilla), []
    while len(L) < n:
        i = r.integers(0, len(V))
        v, w = V[i], W[i]
        if not libre(v):
            continue
        g = r.normal(0, 1, 3)
        g -= w * g.dot(w)
        g /= np.linalg.norm(g) + 1e-9
        e = r.normal(0, 1, 3) * .5
        l = r.uniform(*largo)
        d = w * r.uniform(.25, .8) + g
        L.append([tuple(v - w * .0004), tuple(v + d * l * .35), tuple(v + (d + e * .5) * l * .7), tuple(v + (d * .8 + e) * l)])
    c = A.alambre("pelusa", L, .000048, _una("hebra", lambda: _hebra()), radios=(1, .9, .7, .25), lados=0)
    q = c.data
    D.objects.remove(c)
    return q


def _hebra():
    m, t, N, L, b = A.T._nuevo("hebra")
    b.inputs["Base Color"].default_value = rgb("#FAFCFF")
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#C9DCF2"), .10
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1, .05
    return m


_ASIENTO = [(0, -.004, -.0225, .041, .034, .0225)]
_NUBES = (
    [(-.040, 0, -.022, .025, .024, .023), (.040, .002, -.023, .026, .024, .023), (-.061, .002, -.030, .016, .016, .015), (.061, -.001, -.031, .016, .015, .014), (-.034, .023, -.008, .021, .017, .020), (.030, .025, -.005, .023, .018, .022), (0, .030, -.012, .024, .018, .022), (-.022, -.020, -.032, .021, .018, .016), (.024, -.018, -.033, .021, .018, .017), (-.014, 0, -.045, .024, .022, .017), (.020, .002, -.043, .023, .022, .016)],
    [(-.042, .002, -.025, .024, .023, .021), (.038, 0, -.020, .027, .025, .025), (.062, .002, -.029, .017, .016, .016), (-.062, 0, -.033, .014, .015, .013), (-.026, .026, -.004, .024, .018, .023), (.034, .024, -.009, .020, .016, .019), (.006, .031, -.011, .022, .017, .021), (-.018, -.021, -.034, .023, .018, .016), (.028, -.017, -.031, .020, .018, .017), (.002, 0, -.046, .027, .022, .017)],
)


def nube(en=(0, 0, 0), gira=0, cual=0, hilos=True, escala=1.0, pelos=9000, techo=1.2):
    """Una nube de algodón que cuelga de dos hilos. Su origen es el asiento."""
    p, k = padre("nube", en, gira), cual % 2
    n = f"nube-{k}-{pelos}"
    if n not in _mat:
        f, V, W = _bulto(_ASIENTO + _NUBES[k], 1 + 4 * k)
        _mat[n] = f, _pelusa(V, W, pelos, 3 + k, libre=lambda v: v[2] < -.002 or abs(v[0]) > .022 or v[1] > .016)
    f, h = _mat[n]
    a, b = obj("algodon", f), obj("pelusa", h)
    if cual > 1:
        a.scale = b.scale = (-1, 1, 1)
    pega(p, a, b)
    if hilos:
        for s in (-1, 1):
            x = s * .052
            pega(p, torno("hilo", [(.00036, 0), (.00036, techo)], hilo_(), (x, .004, -.006), 8), A.bola("cuenta", .0034, roble(), (x, .004, .0035)), torno("nudo", [(0, 0), (.0011, .0004), (.0012, .0014), (0, .0022)], hilo_(), (x, .004, .0066), 12))
    p.scale = (escala,) * 3
    return p


def copo(en=(0, 0, 0), escala=1.0, gira=0):
    """Un copo de algodón suelto, de unos 4 cm."""
    if "copo" not in _mat:
        f, V, W = _bulto([(0, 0, 0, .017, .016, .014), (.011, .003, .003, .011, .011, .010), (-.011, -.002, .002, .012, .011, .010), (.002, -.008, .006, .011, .010, .010), (0, .009, .005, .012, .010, .010)], 9)
        _mat["copo"] = f, _pelusa(V, W, 2600, 8)
    p = padre("copo", en, gira)
    pega(p, obj("algodon", _mat["copo"][0]), obj("pelusa", _mat["copo"][1]))
    p.scale = (escala,) * 3
    return p


# ── los muñecos ────────────────────────────────────────────────────────
def _brazos(p, k, manga, mano, largo=.0245):
    """Dos brazos torneados con el hombro suelto. En reposo cuelgan; se levantan con `alza`."""
    for i, s in enumerate((-1, 1)):
        q = padre(f"hombro{i}", (s * .0098 * k, -.0010 * k, .0345 * k))
        l = largo * k
        pega(q, A.bola("hombro", .0031 * k, manga), A.barra("brazo", (0, 0, 0), (0, 0, -l), .0029 * k, .0022 * k, manga), A.bola("mano", .0034 * k, mano, (0, 0, -l - .0014 * k)))
        q.parent = p["entero"]
        p[f"brazo{i}"] = q
        q.rotation_euler = (rad(-8), rad(-s * 12), 0)
    return p


def alza(s, a, ab=0, tuerce=0):
    """Los grados de un hombro: `a` hacia delante (0 colgando, 90 al frente, 170 arriba), `ab` hacia fuera. `s`: −1 el de la izquierda de la foto, 1 el otro."""
    return (-a, -s * ab, tuerce)


def insignia(lado=.0220):
    """El logo de Grok en madera negra, por las dos caras. El origen, abajo: se clava en la cabeza y se sabe quién es (el autor, 27-12-2026: «si le colocas el logo de Grok en madera en la cabeza, se entiende que son Grokbots»)."""
    p, n = padre("insignia"), "insignia-grok"
    if n not in _mat:
        import json
        from pathlib import Path
        F, g = json.loads((Path(__file__).parent / "datos/logos.json").read_text())["grok"], .0034
        negra, crema = _una("madera-negra", lambda: madera("#1C1C20", "madera-negra")), _una("madera-crema", lambda: madera("#F4E6C8", "madera-crema"))
        q = [recorte("ficha", [redondo(1 * lado, 1 * lado, .24 * lado)], g, negra, gira=(90, 0, 0), r=.0005)]
        for s in (0, 180):
            d = -1 if s == 0 else 1
            q.append(recorte("grok", [[(a * lado * .74, b * lado * .74) for a, b in z] for z in F], .0011, crema, (0, d * (g / 2 + .0003), 0), (90, 0, s), .00012))
        _mat[n] = funde(n, q, 35)
    pega(p, obj("insignia-m", _mat[n], en=(0, 0, lado / 2 + .0016)), torno("espiga", [(0, -.002), (.0013, -.002), (.0013, .0030), (0, .0030)], dorado(), vueltas=16))
    return p


def obrero(en=(0, 0, 0), gira=0, alto=.046):
    """El Grok Bot: azul cielo, con sus cascos de latón y el logo de Grok en la cabeza, vuelto hacia la cámara. Mira a −y."""
    p = M2.figura("grok", alto, AZUL, en, gira)
    k = p["k"]
    M2.corona(p, M2.cascos(k))
    bpy.context.view_layer.update()
    h = p["cabeza"]
    alto_ = max((h.matrix_world.inverted() @ (o.matrix_world @ Vector(v))).z for o in h.children_recursive if o.type in ("MESH", "CURVE") for v in o.bound_box)
    i = insignia()
    i.location = (0, 0, alto_ - .0006)
    i.rotation_euler.z = rad(-.8 * ((gira + 180) % 360 - 180))
    pega(h, i)
    p["insignia"] = i
    return _brazos(p, k, azul(), haya())


def tu(en=(0, 0, 0), gira=0, alto=.062):
    """Tú: camisa clara y pelo oscuro."""
    p = M2.figura("tu", alto, "#E9E3D6", en, gira)
    k, lado, pe = p["k"], (lambda a: min(a % 360, 360 - a % 360)), "#2B1B12"
    M2.corona(p, A.casquete("pelo", k, lambda a: 60 + 42 * A._suavon((lado(a) - 36) / 26), lambda a, th: .0012 + .0009 * A._suavon((th - 60) / 40), _una("pelo-tu", lambda: madera(pe, "pelo-tu")), surcos=46, onda=1.0), A.cejas(k, pe, 13, .0008))
    return _brazos(p, k, _una("camisa", lambda: madera("#E9E3D6", "camisa")), haya())


def portatil_mini(k=1.0):
    """El portátil del trabajador: 28 mm de ancho. La pantalla mira a +y (a él) y da luz azul. p["tapa"]: la bisagra, 0 abierta y 105 cerrada."""
    p = padre("portatil-mini")
    n = "mini-base"
    if n not in _mat:
        q = [caja("base", (.0290, .0190, .0016), nogal(), r=.0004), caja("canto", (.0296, .0196, .0005), dorado(), (0, 0, .0005), r=.0002)]
        for j in range(3):
            q += [caja("tecla", (.0022, .0024, .0006), roble(), ((i - 4) * .0028, .0005 + .0030 * (j - 1), .0016), r=.0002) for i in range(9)]
        _mat[n] = funde("mini-base", q, 35)
        _mat["mini-tapa"] = funde("mini-tapa", [caja("tapa", (.0290, .0012, .0186), nogal(), (0, -.0006, 0), r=.0004), caja("marco", (.0274, .0005, .0170), dorado(), (0, .0001, .0008), r=.0002)], 35)
        m = A.T._nuevo("pantalla-cielo")[0]
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb("#0A2233")
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#8CD0FF"), 1.7
        _mat["mini-luz"] = m
        _mat["mini-pantalla"] = funde("mini-pantalla", [caja("pantalla", (.0258, .0004, .0152), m, (0, .0005, .0017), r=.0001)])
    pega(p, obj("base", _mat[n]))
    t = padre("tapa-mini", (0, -.0088, .0016))
    pega(t, obj("tapa", _mat["mini-tapa"]), obj("pantalla", _mat["mini-pantalla"]))
    f = foco((0, .0016, .010), (0, .05, .022), .030, .022, 6500, .014, "luz-mini")
    f.data.color = (.36, .70, 1.0)
    f.visible_camera = f.visible_glossy = False
    f.parent = t
    t.rotation_euler = (rad(16), 0, 0)
    pega(p, t)
    p["tapa"], p["luz"] = t, f
    p.scale = (k,) * 3
    return p


def puesto(en=(0, 0, 0), gira=0, cual=0, escala=1.0, hilos=True, luz=1.0, con_mesa=True, vuelto=0, techo=1.2):
    """Una nube con su trabajador en su mesita. `vuelto`: grados que gira él con su mesa dentro de la nube."""
    p = nube(en, gira, cual, hilos, escala, techo=techo)
    d = padre("dentro", (0, .004, -.0015), vuelto)
    o = obrero()
    o["insignia"].rotation_euler.z = rad(-.8 * vuelto)
    pega(d, o)
    if con_mesa:
        q = portatil_mini()
        q.location = (0, -.0215, .0095)
        q["luz"].data.energy *= luz * escala ** 2
        pega(d, caja("mesita", (.036, .024, .0095), roble(), (0, -.0215, 0), r=.0012), q)
        p["tapa"], p["luz"] = q["tapa"], q["luz"]
        for i, s in enumerate((-1, 1)):
            o[f"brazo{i}"].rotation_euler = [rad(x) for x in alza(s, 56, -10)]
        o["cabeza"].rotation_euler = (rad(13), 0, 0)
    pega(p, d)
    p["dentro"], p["obrero"] = d, o
    for q in ("cabeza", "brazo0", "brazo1", "entero"):
        p[q] = o[q]
    return p


# ── lo que hacen ───────────────────────────────────────────────────────
def mece(p, c, en=None, gira=0, fase=0.0, cuanto=1.0):
    """La nube cuelga y se balancea. `en`: su sitio, o una función del segundo si sube o baja."""
    en = tuple(p.location) if en is None else en
    f = en if callable(en) else (lambda t: en)
    mueve(p, c, lambda t: np.array(f(t), float) + cuanto * np.array([.0016 * math.sin(1.5 * t + fase), .0010 * math.sin(1.2 * t + 2 * fase), .0012 * math.sin(2.1 * t + fase)]),
          lambda t: (cuanto * 1.0 * math.sin(1.7 * t + fase), cuanto * 1.5 * math.sin(1.5 * t + fase + .6), (gira(t) if callable(gira) else gira) + cuanto * 3.0 * math.sin(.9 * t + fase)))
    return p


def teclea(p, c, hz=5.2, fase=0.0, brio=1.0, cabeza=True):
    """Las manos van y vienen por las teclas, una detrás de otra, y la cabeza sigue la pantalla."""
    for i, s in enumerate((-1, 1)):
        mueve(p[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 56 + brio * 9 * abs(math.sin(math.pi * hz * t + fase + i * math.pi / 2)), -10 + 5 * brio * math.sin(3.1 * t + fase + i)))
    if cabeza:
        mueve(p["cabeza"], c, None, lambda t: (13 + 2.5 * math.sin(5 * t + fase), 0, 9 * math.sin(2.3 * t + fase)))
    return p


def sigue(ob, c, *claves):
    """Una cabeza o un hombro, por claves: (segundo, (x, y, z) en grados)."""
    return mueve(ob, c, None, [(t, g) for t, g in claves])


def tiende(p, i, c, meta, largo=.0245):
    """El brazo `i` se tiende hacia `meta(t)`, un punto en metros del padre del muñeco (el muñeco, sin inclinar). Se estira o encoge lo que haga falta."""
    q, k = p[f"brazo{i}"], p["k"]
    l, h, G_ = largo * k + .0014 * k, np.array(q.location, float), []
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    for t in T:
        s = _donde(p, t)
        m = np.array(Matrix.Rotation(-s[1], 3, "Z") @ Vector(np.array(meta(t), float) - s[0])) - h
        d = Vector(m)
        e = (-d).to_track_quat("Z", "Y").to_euler()
        G_.append((tuple(e), (1, 1, min(1.6, max(.6, d.length / l)))))
    from piezas.laton import _graba
    q.rotation_mode = "XYZ"
    _graba(q, -1 / FPS, rotation_euler=[g for g, _ in G_], scale=[x for _, x in G_])


def _donde(p, t):
    """Dónde está un muñeco en el segundo `t` (su sitio y su giro), si se mueve con mueve(); si no, donde se puso."""
    if p.animation_data and p.animation_data.action:
        v = {(q.data_path, q.array_index): q.evaluate(1 + t * FPS) for q in curvas(p.animation_data.action)}
        return np.array([v.get(("location", i), p.location[i]) for i in range(3)]), v.get(("rotation_euler", 2), p.rotation_euler[2])
    return np.array(p.location, float), p.rotation_euler[2]


def hilo_vivo(c, arriba, abajo, r=.00036):
    """Un hilo tirante entre dos puntos que se mueven: `arriba(t)` y `abajo(t)`."""
    from piezas.laton import _graba
    o = torno("hilo", [(r, 0), (r, 1)], hilo_(), vueltas=8)
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    P = [(np.array(abajo(t), float), np.array(arriba(t), float)) for t in T]
    _graba(o, -1 / FPS, location=[a + (0, 0, 1e-5 * (i % 2)) for i, (a, _) in enumerate(P)], rotation_euler=[tuple(Vector(b - a).to_track_quat("Z", "Y").to_euler()) for a, b in P], scale=[(1, 1, float(np.linalg.norm(b - a))) for a, b in P])
    return o


# ── la multitud que mira hacia arriba ──────────────────────────────────
def _molde(tipo, sube):
    n = f"molde-arriba-{tipo}-{sube}"
    if n in D.objects:
        return D.objects[n]
    p = G.cliente(tipo)
    p["cabeza"].rotation_euler = (rad(-sube), 0, 0)
    q = [p, *p.children_recursive]
    me = funde(n, [o for o in q if o.type == "MESH"])
    for o in q:
        try:
            D.objects.remove(o)
        except ReferenceError:
            pass
    return D.objects.new(n, me)


def mirones(c, P, X, cabecea=0.0, ladea=0.0, sube=34, semilla=1):
    """Como `v100_gente.turba`, con la barbilla levantada `sube` grados. P (F, N, 3), X (F, N)."""
    F, N = P.shape[:2]
    X, Y, Z = [np.broadcast_to(np.asarray(q, float), (F, N)) for q in (X, cabecea, ladea)]
    Q = Fi._quat([("z", X), ("x", Y), ("y", Z)])
    tipo = np.random.default_rng(semilla).integers(0, len(G.TIPOS), N)
    for k in sorted(set(tipo.tolist())):
        i = tipo == k
        o = Fi.monton(f"mirones-{k}", P[:, i], Q[:, i])
        for n in o.modifiers["fichas"].node_group.nodes:
            if n.bl_idname == "GeometryNodeObjectInfo":
                n.inputs["Object"].default_value = _molde(k, sube)
        D.collections["brilla"].objects.unlink(o)
        if F > 1:
            Fi.corre(o, 0)


def luz_cielo(en, a, w=.5, tam=.08):
    """La claridad azul que baja de las nubes."""
    l = foco(en, a, w, tam, 6500, nombre="cielo")
    l.data.color = (.34, .68, 1.0)
    l.visible_camera = l.visible_glossy = False
    return l


def alumbra(p, w=.3, tam=.09):
    """La claridad azul que cae por debajo de una nube; va con ella."""
    l = luz_cielo((0, 0, -.074), (0, 0, -1), w, tam)
    l.rotation_euler = (0, 0, 0)
    l.parent = p
    return l


# ── cosas ──────────────────────────────────────────────────────────────
def _canto(nombre, contornos, grueso, mat, r=.0012, en=(0, 0, 0)):
    """Una silueta de madera de pie: el contorno en (x, z), el grueso hacia el fondo, centrado."""
    return recorte(nombre, contornos, grueso, mat, en, (90, 0, 0), r)


def coche(en=(0, 0, 0), gira=0, k=1.0):
    """Un coche de juguete de haya con ruedas de nogal. 78 mm de largo; mira a +x. p["rueda0"]… giran en y."""
    p = padre("coche", en, gira)
    perfil = A.suave([(-.0385, .0085), (-.0390, .0150), (-.0340, .0205), (-.0240, .0225), (-.0120, .0318), (.0020, .0340), (.0130, .0315), (.0245, .0225), (.0350, .0190), (.0392, .0140), (.0385, .0085), (.0200, .0065), (0, .0062), (-.0200, .0065)], 110, True)
    pega(p, _canto("carroceria", [perfil.tolist()], .0330, _una("coche", lambda: madera("#C9BBA2", "coche", .05)), .0034))
    cristal_ = _una("cristal-coche", lambda: liso("#1B1512", .12, barniz=.6, nombre="cristal-coche"))
    for q in ([(-.0165, .0238), (-.0095, .0305), (-.0008, .0318), (-.0008, .0238)], [(.0012, .0238), (.0012, .0318), (.0110, .0296), (.0182, .0238)]):
        pega(p, _canto("ventanilla", [q], .0336, cristal_, .0003))
    for i, (x, y) in enumerate((x, y) for x in (-.0235, .0235) for y in (-.0150, .0150)):
        s = -1 if y < 0 else 1
        q = padre(f"rueda{i}", (x, y, .0078))
        pega(q, torno("rueda", [(0, -.0030), (.0068, -.0030), (.0078, -.0020), (.0078, .0020), (.0068, .0030), (0, .0030)], nogal(), vueltas=48, gira=(90, 0, 0)), torno("tapacubos", [(0, .0044), (.0026, .0040), (.0034, .0030), (0, .0028)], dorado(), vueltas=32, gira=(90 * -s, 0, 0)))
        pega(p, q)
        p[f"rueda{i}"] = q
    for s in (-1, 1):
        pega(p, A.bola("faro", .0024, dorado(), (.0372, s * .0100, .0150)))
    p.scale = (k,) * 3
    return p


def cohete(en=(0, 0, 0), k=1.0):
    """Un cohete torneado de 13 cm, con tres aletas y un ojo de buey de latón. Colgado de su hilo."""
    p = padre("cohete", en)
    cuerpo = [(0, .010), (.0120, .010), (.0140, .0115), (.0172, .030), (.0184, .050), (.0176, .070), (.0160, .0830)]
    pega(p, torno("cuerpo", cuerpo + [(0, .0830)], _una("cohete", lambda: madera("#E3D9C6", "cohete", .06)), vueltas=72), torno("banda", [(.0150, .0815), (.0168, .0818), (.0166, .0850), (.0150, .0853)], dorado(), vueltas=72),
         torno("morro", [(0, .0850), (.0158, .0850), (.0140, .0960), (.0098, .1085), (.0044, .1185), (0, .1215)], nogal(), vueltas=72), torno("tobera", [(0, .004), (.0092, 0), (.0104, .0006), (.0078, .0110), (0, .0110)], dorado(), vueltas=48))
    for i in range(3):
        q = padre("aleta", (0, 0, 0), 30 + 120 * i)
        pega(q, _canto("aleta", [[(.0130, .0360), (.0130, .0120), (.0300, -.0030), (.0305, .0100), (.0240, .0260)]], .0036, nogal(), .0010))
        pega(p, q)
    pega(p, torno("ojo-de-buey", [(.0044, 0), (.0068, .0004), (.0070, .0020), (.0060, .0032), (.0046, .0028), (.0044, 0)], dorado(), (0, -.0166, .0600), 48, (92, 0, 0)), torno("cristal", [(0, .0014), (.0046, .0014), (.0046, 0)], _una("ojo", lambda: liso("#15100D", .1, barniz=.7, nombre="ojo-negro")), (0, -.0166, .0600), 32, (92, 0, 0)))
    pega(p, torno("hilo", [(.0004, 0), (.0004, 1.2)], hilo_(), (0, 0, .1210), 8), A.bola("cuenta", .0032, dorado(), (0, 0, .1225)))
    p.scale = (k,) * 3
    return p


def noria(en=(0, 0, 0), gira=0, R=.058, palas=8):
    """Una rueda de madera con cucharas de latón, sobre dos caballetes. p["rueda"] gira en y (la rueda está en el plano x-z). El eje queda a z = p["eje"]."""
    p, h = padre("noria", en, gira), .082
    w, n = roble(), nogal()
    for s in (-1, 1):
        y = s * .0165
        pega(p, A.barra("pata", (-.036, y, 0), (-.002, y, h + .004), .0036, .0030, n), A.barra("pata", (.036, y, 0), (.002, y, h + .004), .0036, .0030, n), A.barra("travesano", (-.022, y, .034), (.022, y, .034), .0022, .0022, n), A.bola("cojinete", .0058, dorado(), (0, y, h)))
    r = padre("rueda", (0, 0, h))
    aro_ = [(R * .80 * math.cos(a), 0, R * .80 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    for y in (-.0075, .0075):
        pega(r, A.alambre("aro", [aro_], .0024, w, cerrada=True, lados=4, en=(0, y, 0)))
    pega(r, A.barra("eje", (0, -.0330, 0), (0, .0230, 0), .0026, .0026, dorado()), torno("cubo", [(0, -.0105), (.0080, -.0105), (.0098, -.0060), (.0098, .0060), (.0080, .0105), (0, .0105)], n, vueltas=48, gira=(90, 0, 0)))
    if "cuchara" not in _mat:
        q = torno("cuchara", [(0, 0), (.0078, .0012), (.0104, .0052), (.0110, .0090), (.0102, .0091), (.0094, .0056), (.0070, .0024), (0, .0014)], dorado(), vueltas=40)
        _mat["cuchara"] = q.data
        D.objects.remove(q)
    for i in range(palas):
        a = 2 * math.pi * i / palas
        for y in (-.0075, .0075):
            pega(r, A.barra("radio", (0, y, 0), (R * .80 * math.cos(a), y, R * .80 * math.sin(a)), .0017, .0014, w))
        o = Fi.brilla(obj("cuchara", _mat["cuchara"], None, (R * .93 * math.cos(a), 0, R * .93 * math.sin(a))))
        o.rotation_euler = (0, math.pi - a, 0)  # la boca, hacia donde avanza: sube llena por detrás y se vacía al pasar por arriba
        o.parent = r
    m = padre("manivela", (0, -.0330, 0))
    pega(m, A.barra("brazo-m", (0, 0, 0), (.0125, 0, 0), .0020, .0020, dorado()), A.barra("puno", (.0125, .0010, 0), (.0125, -.0130, 0), .0028, .0034, n))
    pega(r, m), pega(p, r)
    p["rueda"], p["eje"], p["R"] = r, h, R * .93
    return p


def movil(en=(0, 0, 0), gira=0, ancho=.058, alto=.112):
    """Un teléfono de nogal tumbado, con la pantalla apagada. p["brillo"]: el material de la pantalla; p["luz"]."""
    p = padre("movil", en, gira)
    m = A.T._nuevo("pantalla-movil")[0]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = rgb("#0E1216"), .22, .4
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#6FBEFF"), .001
    pega(p, recorte("cuerpo", [redondo(ancho, alto, .0095, 14)], .0080, nogal(), (0, 0, .0040), r=.0016), recorte("filo", [redondo(ancho + .0010, alto + .0010, .0100, 14)], .0018, dorado(), (0, 0, .0040), r=.0004),
         recorte("pantalla", [redondo(ancho - .0075, alto - .0075, .0070, 14)], .0008, m, (0, 0, .0081), r=.0002), caja("altavoz", (.0120, .0012, .0004), dorado(), (0, alto / 2 - .0085, .0084), r=.0002))
    f = foco((0, 0, .0095), (0, 0, .2), .001, ancho * .85, 6500, alto * .85, "luz-movil")
    f.data.color = (.36, .70, 1.0)
    f.visible_camera = f.visible_glossy = False
    f.parent = p
    p["brillo"], p["luz"] = m, f
    return p


def enciende(p, *claves, fuerza=1.9, vatios=.10):
    """La pantalla del móvil: (segundo, de 0 a 1)."""
    e = p["brillo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, q in claves:
        e.default_value = max(.001, fuerza * q)
        e.keyframe_insert("default_value", frame=1 + t * FPS)
        p["luz"].data.energy = max(.0005, vatios * q)
        p["luz"].data.keyframe_insert("energy", frame=1 + t * FPS)


def aviso(en=(0, 0, 0), ancho=.036, hilo=True):
    """Un bocadillo de madera azul cielo, con tres puntos, que cuelga de un hilo. Mira a −y y su origen es el enganche de arriba."""
    p, h = padre("aviso", en), ancho * .70
    q = [(x, y - h / 2 - .0030) for x, y in redondo(ancho, h, h * .40, 10)]
    q[33:33] = [(-ancho * .20, -h - .0030), (-ancho * .16, -h - .0105), (-ancho * .02, -h - .0030)]
    pega(p, _canto("bocadillo", [q], .0062, azul(), .0011))
    for i in (-1, 0, 1):
        pega(p, A.bola("punto", ancho * .062, haya(), (i * ancho * .22, -.0031, -h / 2 - .0030), 1))
    pega(p, torno("argolla", [(.0011, 0), (.0020, .0005), (.0020, .0014), (.0011, .0019)], dorado(), (0, 0, -.0030), 20))
    if hilo:
        pega(p, torno("hilo", [(.00036, 0), (.00036, 1.2)], hilo_(), (0, 0, -.002), 8))
    return p


def interrogacion(en=(0, 0, 0), alto=.034, hilo=True):
    """Una interrogación de madera azul cielo colgada de un hilo. Mira a −y y su origen es el enganche de arriba."""
    p = padre("interrogacion", en)
    o = letras("?", A.NEGRA, alto * 1.42, azul(), (0, 0, 0), (90, 0, 0), .0085)
    o.data.bevel_depth, o.data.bevel_resolution = .0011, 3
    bpy.context.view_layer.update()
    q = [o.matrix_world @ Vector(v) for v in o.bound_box]
    o.location = (-(min(v.x for v in q) + max(v.x for v in q)) / 2, 0, -max(v.z for v in q))
    pega(p, o, torno("argolla", [(.0011, 0), (.0020, .0005), (.0020, .0014), (.0011, .0019)], dorado(), (0, 0, -.0004), 20))
    if hilo:
        pega(p, torno("hilo", [(.00036, 0), (.00036, 1.2)], hilo_(), (0, 0, 0), 8))
    return p


def escalera_tijera(en=(0, 0, 0), gira=0, alto=.150, peldanos=7, abre=15):
    """Una escalera de tijera. Sus peldaños suben por el lado de +x: p["pisa"](i) es dónde se pisa el i."""
    p, w = padre("escalera", en, gira), roble()
    a, l = rad(abre), alto / math.cos(rad(abre))
    ancho = lambda z: .017 + .010 * (1 - z / alto)
    for s in (-1, 1):
        for lado in (1, -1):
            pega(p, A.barra("larguero", (lado * alto * math.tan(a), s * ancho(0), 0), (lado * .0025, s * ancho(alto), alto), .0026, .0024, w))
    for i in range(peldanos):
        z = alto * (i + 1) / (peldanos + 1)
        x = (alto - z) * math.tan(a) + .0025
        pega(p, caja("peldano", (.0110, 2 * ancho(z), .0026), w, (x + .0010, 0, z - .0026), r=.0006), A.barra("trasero", (-x, -ancho(z), z), (-x, ancho(z), z), .0015, .0015, w))
    pega(p, caja("tapa", (.0260, .0400, .0042), nogal(), (0, 0, alto), r=.0010))
    p["alto"], p["peldanos"] = alto, peldanos
    return p


def pisa(p, i):
    """Dónde se pisa el peldaño i (desde 0), en metros de la escalera; el último es la tapa."""
    n, h = p["peldanos"], p["alto"]
    if i >= n:
        return np.array([0, 0, h + .0042])
    z = h * (i + 1) / (n + 1)
    return np.array([(h - z) * math.tan(rad(15)) + .0050, 0, z])


def pagina(en=(0, 0, 0), gira=0, ancho=.084, alto=.064):
    """Una web de madera, de pie: su barra con tres botones y sus bloques. p["bloque0"]… se mueven con mueve(); su sitio es p["sitio0"]…"""
    p = padre("pagina", en, gira)
    pega(p, caja("tablero", (ancho, .0060, alto), nogal(), r=.0016), caja("barra", (ancho - .006, .0030, .0070), roble(), (0, -.0036, alto - .0105), r=.0006), caja("peana", (ancho * .8, .022, .0040), nogal(), (0, 0, -.0040), r=.0012))
    for i in range(3):
        pega(p, A.bola("boton", .0017, dorado(), (-ancho / 2 + .0085 + .0052 * i, -.0055, alto - .0070)))
    clara = _una("clara", lambda: madera("#E2D6C0", "clara"))
    b = [((-.0185, .0290), (.0360, .0190), haya()), ((.0215, .0390), (.0320, .0060), clara), ((.0215, .0290), (.0320, .0060), clara), ((-.0260, .0060), (.0210, .0170), clara), ((0, .0060), (.0210, .0170), azul()), ((.0260, .0060), (.0210, .0170), clara)]
    for i, ((x, z), (w, h), m) in enumerate(b):
        o = caja("bloque", (w, .0056, h), m, (x, -.0050, z), r=.0010)
        pega(p, o)
        p[f"bloque{i}"] = o
    return p


def martillo(k=1.0):
    """Un martillo pequeño: el mango sale del origen hacia −z y la cabeza golpea hacia −y."""
    p = padre("martillo")
    pega(p, A.barra("mango", (0, 0, .006), (0, 0, -.026), .0016, .0014, roble()), torno("maza", [(0, -.0080), (.0040, -.0080), (.0046, -.0072), (.0046, .0072), (.0040, .0080), (0, .0080)], dorado(), (0, 0, -.0265), 32, (90, 0, 0)))
    p.scale = (k,) * 3
    return p


def mesa_reunion(en=(0, 0, 0), r=.046, alto=.026):
    p = padre("mesa-reunion", en)
    pega(p, torno("tablero", [(0, alto - .0045), (r - .003, alto - .0045), (r, alto - .0030), (r, alto - .0010), (r - .0012, alto), (0, alto)], nogal(), vueltas=96), torno("pie", [(0, 0), (.0200, 0), (.0205, .0020), (.0080, .0055), (.0058, .0120), (.0075, alto - .0045), (0, alto - .0045)], roble(), vueltas=64))
    for i in range(5):
        a = rad(-90 + 72 * i + 36)
        o = caja("papel", (.0130, .0180, .0004), papel("#EDE4D0"), (r * .60 * math.cos(a), r * .60 * math.sin(a), alto), (0, 0, math.degrees(a) + 90 + 5 * (i % 2)), r=.0001)
        pega(p, o)
    return p


def aro(en=(0, 0, 0), R=.135, k=1.0):
    """El aro de madera del que cuelga el móvil de cuna, con su cruz y su hilo."""
    p, w = padre("aro", en), roble()
    pega(p, A.alambre("aro", [[(R * math.cos(a), R * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)]], .0042, w, cerrada=True, lados=5), A.barra("cruz", (-R, 0, 0), (R, 0, 0), .0030, .0030, w), A.barra("cruz", (0, -R, 0), (0, R, 0), .0030, .0030, w), A.bola("centro", .0085, dorado()), torno("hilo", [(.0007, 0), (.0007, 1.2)], hilo_(), (0, 0, .008), 8))
    return p


def tapa_grande(p):
    """La tapa del portátil grande de v100_gente."""
    return next(o for o in p.children if o.name.split(".")[0] == "tapa")


# ── pruebas ────────────────────────────────────────────────────────────
def prueba_nube(c):
    from piezas.mesa import mesa_nogal
    from piezas.vbot_automata import destellos
    mesa_nogal((0, 0, .15), gira=5)
    destellos((0, 0, .16))
    p = puesto((0, 0, .15), 0, 0, vuelto=32)
    mece(p, c), teclea(p, c)
    rodada(c, (.02, -.42, .20), (0, 0, .155), 60, 4.5, (0, -.02, .165))
