"""Fichas de latón (los tokens que gasta la IA): sueltas, en montón, en torre, dentro de un chupito, un vaso o un cubo, y cayendo.

Todas las fichas de una escena son UNA malla repetida por un «montón»: un objeto que lee de una tabla dónde está cada ficha en cada fotograma.
La tabla sale de cuerpos rígidos simulados una sola vez (funciones simula_*) y guardados en piezas/datos/*.npz; montar una escena es solo leerla.
"""
import numpy as np

from mathutils import Quaternion

from piezas.munecos import _m, padre, pega
from taller import *

DATOS = Path(__file__).resolve().parent / "datos"
R, E = .00425, .0015  # radio y grueso de una ficha: 8,5 mm de lado a lado, 1,5 de canto


# ── la ficha ───────────────────────────────────────────────────────────
def laton(nombre="laton", color="#D3AE5A", patina="#3E2C14", brillo=.27, gasto=1.0):
    """Latón usado: brilla en lo que sobresale, oscuro en lo hundido (atributo «hondo» de la malla), con roces, y cada ficha con su tono."""
    m, t, N, L, b = _m(nombre)
    c, o = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeObjectInfo")
    # cada ficha mira un trozo distinto del ruido, para que ninguna tenga las mismas marcas
    v = N.new("ShaderNodeVectorMath")
    v.operation = "MULTIPLY_ADD"
    L.new(o.outputs["Random"], v.inputs[0])
    v.inputs[1].default_value = (3.1, 7.7, 5.3)
    L.new(c.outputs["Object"], v.inputs[2])

    def ruido(esc, det=5, vec=None, rug=.6):
        r = N.new("ShaderNodeTexNoise")
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value, r.inputs["Roughness"].default_value = esc, det, rug
        L.new((vec or v).outputs[0], r.inputs["Vector"])
        return r.outputs[0]

    def tramo(x, a, z, p, q):
        n = N.new("ShaderNodeMapRange")
        for k, w in zip(("From Min", "From Max", "To Min", "To Max"), (a, z, p, q)):
            n.inputs[k].default_value = w
        L.new(x, n.inputs["Value"])
        return n.outputs[0]

    def suma(x, y, op="ADD"):
        n = N.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, op == "ADD"
        L.new(x, n.inputs[0])
        L.new(y, n.inputs[1]) if hasattr(y, "links") else setattr(n.inputs[1], "default_value", y)
        return n.outputs[0]

    h = N.new("ShaderNodeAttribute")
    h.attribute_name = "hondo"
    manchas, grano = ruido(330, 6), ruido(2600, 3)
    # roces: ruido estirado en una dirección
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (1, 14, 1), (0, 0, .6)
    L.new(v.outputs[0], mp.inputs[0])
    roce = ruido(700, 2, mp)
    sucio = suma(suma(h.outputs["Fac"], .9 * gasto, "MULTIPLY"), tramo(manchas, .5, .78, 0, .55 * gasto))
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L.new(sucio, mx.inputs["Factor"])
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = rgb(color), rgb(patina)
    col = next(s for s in mx.outputs if s.type == "RGBA")
    ta, tb = [s for s in mx.inputs if s.type == "RGBA"]
    ta.default_value, tb.default_value = rgb(color), rgb(patina)
    hs = N.new("ShaderNodeHueSaturation")
    L.new(col, hs.inputs["Color"])
    L.new(tramo(o.outputs["Random"], 0, 1, .488, .508), hs.inputs["Hue"])
    L.new(tramo(o.outputs["Random"], 0, 1, 1.12, .82), hs.inputs["Saturation"])
    L.new(tramo(ruido(.7, 0), .3, .7, .78, 1.12), hs.inputs["Value"])
    L.new(hs.outputs[0], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1
    L.new(suma(suma(suma(h.outputs["Fac"], .22, "MULTIPLY"), tramo(manchas, .35, .7, brillo - .06, brillo + .16)), tramo(roce, .5, .75, 0, .12)), b.inputs["Roughness"])
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .22 * gasto, .00006
    L.new(suma(roce, suma(grano, .5, "MULTIPLY")), z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def malla_ficha():
    """La malla (una para todas): canto estriado, reborde, grafila de puntos y un asterisco de seis brazos en relieve por las dos caras."""
    if "ficha" in D.meshes:
        return D.meshes["ficha"]
    V, F = 288, np.concatenate([np.linspace(.03, .84, 58), [.853, .866, .88, .90, .935, .955, .972, .986, .995]]) * R
    a = np.arange(V) * 2 * np.pi / V
    r, t = np.meshgrid(F, a, indexing="ij")
    paso = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    alto = paso((r / R - .845) / .035)  # reborde
    for k in range(6):  # los brazos, más anchos en la punta
        u = t - k * np.pi / 3 - .2
        la, tr = r * np.cos(u), np.abs(r * np.sin(u))
        w = R * (.062 + .055 * np.clip(la / (.56 * R), 0, 1))
        d = np.hypot(np.maximum(la - .56 * R, 0), tr) - w + 1e3 * (la < 0)
        alto = np.maximum(alto, .92 * paso(-d / .00016 + .5))
    alto = np.maximum(alto, .92 * paso((.13 * R - r) / .00016 + .5))
    p = np.pi * 2 / 48  # grafila
    d = np.hypot(r - .775 * R, r * ((t + p / 2) % p - p / 2))
    alto = np.maximum(alto, .7 * paso((.030 * R - d) / .00010 + .5))
    # lo hundido junto a un borde es donde se queda la mugre
    med = sum(np.roll(np.roll(np.pad(alto, ((4, 4), (0, 0)), "edge"), i, 0)[4:-4], j, 1) for i in (-3, -1, 1, 3) for j in (-5, -2, 2, 5)) / 16
    hondo = np.clip((med - alto) * 1.5 + .35 * (1 - alto), 0, 1)
    caida = np.where(r > .955 * R, (r / R - .955) ** 2 * R * 2.2, 0)  # el canto, redondeado
    z = E / 2 - .00024 * (1 - alto) - caida
    n = len(F)
    X, Y = r * np.cos(t), r * np.sin(t)
    cara = np.stack([X, Y, z], -1).reshape(-1, 3)
    otra = cara * (1, 1, -1)
    est = np.where(np.arange(V) % 4 < 2, 1.0, .981) * R  # 72 estrías
    canto = [np.stack([est * np.cos(a) * k, est * np.sin(a) * k, np.full(V, q)], -1) for q, k in ((E * .36, 1), (0, 1), (-E * .36, 1))]
    P = np.concatenate([cara, otra, *canto, [[0, 0, E / 2 - .00024 * .08], [0, 0, -E / 2 + .00024 * .08]]])
    j = np.arange(V)
    k = (j + 1) % V

    def tira(p0, p1, gira=False):
        q = np.stack([p0 + j, p1 + j, p1 + k, p0 + k], -1)
        return q[:, ::-1] if gira else q

    c0 = 2 * n * V
    Q = [tira(i * V, (i + 1) * V) for i in range(n - 1)] + [tira(n * V + i * V, n * V + (i + 1) * V, True) for i in range(n - 1)]
    Q += [tira((n - 1) * V, c0), tira(c0, c0 + V), tira(c0 + V, c0 + 2 * V), tira(c0 + 2 * V, (2 * n - 1) * V)]
    c = c0 + 3 * V
    T_ = np.concatenate([np.stack([np.full(V, c), j, k], -1), np.stack([np.full(V, c + 1), n * V + k, n * V + j], -1)])
    me = D.meshes.new("ficha")
    me.from_pydata(P.tolist(), [], np.concatenate(Q).tolist() + T_.tolist())
    at = me.attributes.new("hondo", "FLOAT", "POINT")
    ra = np.tile(np.where(np.arange(V) % 4 < 2, 0.0, .8), 3)
    at.data.foreach_set("value", np.concatenate([hondo.ravel(), hondo.ravel(), ra, [0, 0]]).astype("f"))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.append(laton())
    return me


def ficha(en=(0, 0, 0), gira=(0, 0, 0), tam=1.0):
    """Una ficha suelta (8,5 x 1,5 mm), apoyada en `en`; se anima como cualquier objeto. `tam` la agranda."""
    o = obj("ficha", malla_ficha(), None, en, gira)
    o.scale, o.location.z = (tam,) * 3, en[2] + E / 2 * tam
    return brilla(o)


def brilla(*os):
    """Apunta objetos en la lista de lo que recibe los `brillos` (las fichas y los montones se apuntan solos)."""
    c = D.collections.get("brilla") or D.collections.new("brilla")
    for o in os:
        c.objects.link(o)
    return os[0]


def brillos(hacia=(0, 0, .02), fuerza=1.0, k=4000, lado=-1):
    """Dos pantallas de estudio que SOLO se ven reflejadas en el latón: sin algo claro que reflejar, un metal sale negro. No tocan la luz de lo demás."""
    x, y, z = hacia
    c = D.collections.get("brilla") or D.collections.new("brilla")
    for (dx, dy, dz), w, tam, alto, q in (((lado * .16, .5, .40), 2.1, .34, .16, k), ((-lado * .5, -.1, .34), .8, .10, .5, k + 1400)):
        l = foco((x + dx, y + dy, z + dz), hacia, w * fuerza, tam, q, alto, "brillos")
        l.visible_diffuse = l.visible_transmission = l.visible_camera = False
        l.light_linking.receiver_collection = c


TIEMBLA = True


# ── el montón: muchas fichas en un solo objeto ─────────────────────────
def monton(nombre, P, Q, en=(0, 0, 0), gira=0, cuantas=None):
    """Un objeto con N fichas. `P` = posiciones (fotogramas, N, 3) y `Q` = giros en cuaternión (fotogramas, N, 4). Un solo fotograma = quietas.
    Se mueve por su padre o por sí mismo; el tiempo de dentro lo lleva `corre()`; cuántas se ven, `cuenta()`."""
    P, Q = np.asarray(P, "f"), np.asarray(Q, "f")
    F, N_ = P.shape[:2]
    me = D.meshes.new(nombre)
    me.vertices.add(F * N_)
    me.vertices.foreach_set("co", P.ravel())
    me.attributes.new("giro", "QUATERNION", "POINT").data.foreach_set("value", Q.ravel())
    o = obj(nombre, me, None, en, (0, 0, gira))
    molde = D.objects.get("ficha-molde") or D.objects.new("ficha-molde", malla_ficha())
    g = D.node_groups.new(nombre, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    en_, sal = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def nodo(tipo, *ent, **k):
        n = N.new(tipo)
        for q, v in k.items():
            setattr(n, q, v)
        vis = [s for s in n.inputs if s.enabled]
        for s, e in zip(vis, ent):
            if e is not None:
                L.new(e, s) if hasattr(e, "links") else setattr(s, "default_value", e)
        return n

    sale = lambda n: next(s for s in n.outputs if s.enabled)
    mat = lambda op, a, b, **k: sale(nodo("ShaderNodeMath", a, b, operation=op, **k))
    f, tope = N.new("ShaderNodeValue"), N.new("ShaderNodeValue")
    f.name, tope.name = "fotograma", "cuantas"
    tope.outputs[0].default_value = N_ if cuantas is None else cuantas
    i = sale(N.new("GeometryNodeInputIndex"))
    fr = mat("MAXIMUM", mat("MINIMUM", f.outputs[0], F - 1.0), 0.0)
    ent, res = mat("FLOOR", fr, 0), mat("FRACT", fr, 0)
    i0 = mat("ADD", mat("MULTIPLY", ent, float(N_)), i)
    i1 = mat("ADD", mat("MULTIPLY", mat("MINIMUM", mat("ADD", ent, 1.0), F - 1.0), float(N_)), i)
    pos, gir = N.new("GeometryNodeInputPosition").outputs[0], nodo("GeometryNodeInputNamedAttribute", "giro", data_type="QUATERNION")
    lee = lambda campo, tipo, ix: sale(nodo("GeometryNodeSampleIndex", en_.outputs[0], campo, ix, data_type=tipo, domain="POINT"))
    mezcla = lambda tipo, a, b: sale(nodo("ShaderNodeMix", res, a, b, data_type=tipo))
    p = mezcla("VECTOR", lee(pos, "FLOAT_VECTOR", i0), lee(pos, "FLOAT_VECTOR", i1))
    q = mezcla("ROTATION", lee(sale(gir), "QUATERNION", i0), lee(sale(gir), "QUATERNION", i1))
    if F > 1 and TIEMBLA:
        # Cycles deja NEGRA una ficha que se para entre dos fotos seguidas (guarda datos de la anterior): un temblor de una milésima de milímetro lo evita
        tb = mat("MULTIPLY", mat("SINE", mat("MULTIPLY", N.new("GeometryNodeInputSceneTime").outputs["Frame"], 1.7), 0), 1.5e-6)
        p = sale(nodo("ShaderNodeVectorMath", p, sale(nodo("ShaderNodeCombineXYZ", None, None, tb))))
    pts = nodo("GeometryNodePoints", N_, p)
    inst = N.new("GeometryNodeInstanceOnPoints")
    ob = N.new("GeometryNodeObjectInfo")
    ob.inputs["Object"].default_value = molde
    ob.inputs["As Instance"].default_value = True
    L.new(sale(pts), inst.inputs["Points"])
    L.new(ob.outputs["Geometry"], inst.inputs["Instance"])
    # el giro se guarda en los puntos antes de repetir la ficha
    L.new(q, inst.inputs["Rotation"])
    L.new(sale(nodo("FunctionNodeCompare", sale(N.new("GeometryNodeInputIndex")), tope.outputs[0], data_type="FLOAT", operation="LESS_THAN")), inst.inputs["Selection"])
    al = N.new("FunctionNodeRandomValue")
    al.data_type = "FLOAT"
    vis = [s for s in al.inputs if s.enabled]
    vis[0].default_value, vis[1].default_value = .965, 1.0
    L.new(sale(al), inst.inputs["Scale"])
    L.new(inst.outputs[0], sal.inputs[0])
    o.modifiers.new("fichas", "NODES").node_group = g
    o["fotogramas"], o["fichas"] = F, N_
    return brilla(o)


def _pon(o, nodo, t, v, modo="LINEAR"):
    s = o.modifiers["fichas"].node_group.nodes[nodo].outputs[0]
    s.default_value = v
    s.keyframe_insert("default_value", frame=1 + t * FPS)
    for c in curvas(o.modifiers["fichas"].node_group.animation_data.action):
        if nodo in c.data_path:
            for p in c.keyframe_points:
                p.interpolation = modo


def corre(o, t=0.0, desde=0, hasta=None, velocidad=1.0):
    """Pone en marcha un montón animado en el segundo `t`, del fotograma `desde` al `hasta` (el último). `velocidad` 0.5 = cámara lenta; hasta < desde = marcha atrás."""
    hasta = o["fotogramas"] - 1 if hasta is None else hasta
    _pon(o, "fotograma", t, desde)
    _pon(o, "fotograma", t + abs(hasta - desde) / FPS / velocidad, hasta)
    return o


def cuenta(o, t, n):
    """Cuántas fichas del montón se ven en el segundo `t` (entre dos llamadas, sube o baja poco a poco)."""
    _pon(o, "cuantas", t, n)
    return o


# ── ordenadas ──────────────────────────────────────────────────────────
def _quat(ejes_ang):
    """Cuaternión (w, x, y, z) de giros sucesivos [(eje, ángulos)…], cada uno en el eje local que deja el anterior."""
    q = None
    for eje, a in ejes_ang:
        a = np.asarray(a, float)
        r = np.zeros(a.shape + (4,))
        r[..., 0], r[..., 1 + "xyz".index(eje)] = np.cos(a / 2), np.sin(a / 2)
        if q is None:
            q = r
            continue
        w, x, y, z = np.moveaxis(q, -1, 0)
        W, X, Y, Z = np.moveaxis(r, -1, 0)
        q = np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
    return q


def torre(n=12, en=(0, 0, 0), desvio=.0005, semilla=1, cae=None, cada=.05):
    """Una torre de `n` fichas con pequeños desvíos (1,5 mm por ficha). Con `cae` (segundos) las fichas van cayendo una a una, cada `cada` segundos, desde ese momento."""
    g = np.random.default_rng(semilla)
    p = np.zeros((n, 3))
    p[:, :2] = np.cumsum(g.normal(0, desvio * .35, (n, 2)), 0) + g.normal(0, desvio, (n, 2))
    p[:, :2] -= p[0, :2]
    p[:, 2] = E / 2 + np.arange(n) * E * .985
    az = g.uniform(0, 6.28, n)
    if cae is None:
        return monton("torre", p[None], _quat([("z", az)])[None], en)
    F = int((n * cada + .45) * FPS) + 1
    s = np.arange(F)[:, None] / FPS - np.arange(n)[None] * cada  # segundos desde que toca cada ficha, menos la caída
    T0 = .11
    alto = np.where(s < T0, .5 * 9.81 * np.maximum(T0 ** 2 - np.maximum(s, -.3) * np.abs(np.maximum(s, -.3)), 0), 0)
    bote = np.where((s >= T0) & (s < T0 + .07), .0011 * np.sin((s - T0) / .07 * np.pi), 0)
    P = np.repeat(p[None], F, 0)
    P[..., 2] += alto + bote
    lad = g.normal(0, .0016, (n, 2))
    P[..., :2] += lad[None] * (np.clip(alto / .06, 0, 1) ** .5)[..., None]
    incl = np.where(s < T0, g.uniform(.1, .3, n) * np.clip(alto / .06, 0, 1) ** .5, 0) + np.where(s >= T0, .05 * np.exp(-np.maximum(s - T0, 0) * 28) * np.cos((s - T0) * 95), 0)
    eje = g.uniform(0, 6.28, n)[None] + 0 * s
    Q = _quat([("z", eje), ("x", incl), ("z", az[None] - eje)])
    o = monton("torre", P, Q, en)
    return corre(o, cae)


def ficha_gira(en=(0, 0, 0), t=0.0, dura=2.2, vueltas=7, tam=1.0):
    """Una ficha de canto que gira como una peonza y se va tumbando, cada vez más deprisa, hasta quedar plana. Empieza en el segundo `t` y tarda `dura`."""
    F = int((dura + .25) * FPS)
    u = np.clip(np.arange(F) / (dura * FPS), 0, 1)
    tumba = np.radians(88) * np.clip(1 - u, 0, 1) ** .62 * (1 - .12 * np.sin(u * 3.1))  # 88 grados de pie, 0 tumbada
    # lo que gira por segundo: al principio, vueltas sobre el canto; al final, el temblor rápido del borde
    w = 1 / np.sqrt(np.maximum(np.sin(tumba), .02))
    w = np.where(u < 1, w, 0)
    az = np.cumsum(w) / np.sum(w) * vueltas * 2 * np.pi
    pro = -np.cumsum(np.diff(az, prepend=0) * np.cos(tumba))
    z = R * np.sin(tumba) + E / 2 * np.cos(tumba)
    vaga = .5 * R * np.stack([np.cos(u * 5), np.sin(u * 5)], -1) * (1 - u)[:, None]
    P = np.concatenate([vaga, z[:, None]], -1)[:, None]
    o = monton("ficha-gira", P, _quat([("z", az), ("x", tumba), ("z", pro)])[:, None], en)
    o.scale = (tam,) * 3
    return corre(o, t)


# ── simular (una vez) y guardar ────────────────────────────────────────
ESC = 100  # la física de Blender no entiende de milímetros: se simula cien veces más grande, con cien veces más gravedad


def guarda(nombre, P, Q, **mas):
    """La tabla en 16 bits: centésimas de milímetro y diezmilésimas de giro."""
    DATOS.mkdir(exist_ok=True)
    lo, hi = P.min((0, 1)), P.max((0, 1))
    np.savez_compressed(DATOS / f"{nombre}.npz", lo=lo, hi=hi, p=np.round((P - lo) / (hi - lo + 1e-9) * 65535).astype("u2"), q=np.round(Q * 32767).astype("i2"), **mas)
    print("GUARDADA", nombre, P.shape, round((DATOS / f"{nombre}.npz").stat().st_size / 1e6, 1), "MB")


def lee(nombre, f=slice(None)):
    """Posiciones y giros guardados (y lo demás de la tabla): P, Q, tabla. `f`, qué fotogramas."""
    z = np.load(DATOS / f"{nombre}.npz")
    return z["p"][f] / 65535 * (z["hi"] - z["lo"]) + z["lo"], z["q"][f] / 32767., z


def al_azar(n, centro, tam, semilla=1, paso=.0096, alto=.55, loco=.35):
    """`n` fichas sueltas en el aire, sin tocarse, dentro de una caja de base `tam` = (x, y) que crece hacia arriba desde `centro`. Devuelve P (n, 3) y Q (n, 4). Con un solo número en `tam`, un cilindro de ese diámetro."""
    g = np.random.default_rng(semilla)
    red = np.isscalar(tam)
    tx, ty = (tam, tam) if red else tam
    nx, ny = max(1, int(tx / paso) + 1), max(1, int(ty / paso) + 1)
    x, y = np.meshgrid((np.arange(nx) - (nx - 1) / 2) * paso, (np.arange(ny) - (ny - 1) / 2) * paso)
    c = np.stack([x.ravel(), y.ravel()], -1)
    if red:
        c = c[np.hypot(*c.T) <= max(tam / 2, 1e-6)]
    k = -(-n // len(c))
    p = np.concatenate([np.c_[c[g.permutation(len(c))], np.full(len(c), i * paso * alto)] for i in range(k)])[:n]
    p += g.uniform(-.0004, .0004, p.shape)
    q = _quat([("z", g.uniform(0, 6.28, n)), ("x", g.normal(0, loco, n)), ("z", g.uniform(0, 6.28, n))])
    return p + np.array(centro), q


def simula(P0, Q0, fijos, F, sub=10, suelta=None, v0=1.0, rueda=None, grupos=None, vueltas=12, roce=.45, bote=.12, freno=.25):
    """Cuerpos rígidos. `fijos` = [(vertices, caras, mueve[, "CONVEX_HULL" si es macizo])…] en metros, con mueve = None o función(fotograma) -> (posición, giro en radianes).
    `suelta` = fotograma en que cada ficha empieza a caer (hasta entonces baja recta a `v0` m/s dando vueltas a `rueda` radianes por segundo). `grupos` = [fichas, fijos] con las capas de choque de cada uno."""
    s = bpy.context.scene
    s.gravity = (0, 0, -9.81 * ESC)
    s.frame_start, s.frame_end = 1, F
    bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.collection = D.collections.new("cuerpos")
    w.substeps_per_frame, w.solver_iterations = sub if isinstance(sub, int) else sub(0), vueltas
    w.point_cache.frame_start, w.point_cache.frame_end = 1, F
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=16, radius1=R * ESC, radius2=R * ESC, depth=E * ESC)
    me = D.meshes.new("cuerpo")
    b.to_mesh(me)
    col = D.collections.new("simulacion")
    s.collection.children.link(col)
    n = len(P0)
    fs = []
    for i in range(n):
        o = D.objects.new("c", me)
        col.objects.link(o)
        o.rotation_mode = "QUATERNION"
        o.location, o.rotation_quaternion = P0[i] * ESC, Q0[i]
        fs.append(o)
    ps = []
    for vs, cs, mueve, *_ in fijos:
        m = D.meshes.new("fijo")
        m.from_pydata((np.asarray(vs) * ESC).tolist(), [], cs)
        o = D.objects.new("fijo", m)
        col.objects.link(o)
        if mueve:
            for f in range(1, F + 1):
                l, g = mueve(f - 1)
                o.location, o.rotation_euler = Vector(l) * ESC, g
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
            ritmo(o, "LINEAR")
        ps.append(o)

    def cuerpos(os, tipo):
        bpy.ops.object.select_all(action="DESELECT")
        for o in os:
            o.select_set(True)
        bpy.context.view_layer.objects.active = os[0]
        bpy.ops.rigidbody.objects_add(type=tipo)

    cuerpos(fs, "ACTIVE")
    cuerpos(ps, "PASSIVE")
    for i, o in enumerate(fs):
        r = o.rigid_body
        r.collision_shape, r.mass = "CYLINDER", .1
        r.friction, r.restitution, r.linear_damping, r.angular_damping = roce, bote, .04, freno
        r.use_margin, r.collision_margin = True, .004
        r.use_deactivation, r.deactivate_linear_velocity, r.deactivate_angular_velocity = True, .8, .8
        if grupos:
            r.collision_collections = [k in grupos[0][i] for k in range(20)]
        if suelta is not None and suelta[i] > 1:
            k = int(suelta[i])
            o.location.z += v0 * ESC * k / FPS
            o.keyframe_insert("location", frame=1)
            o.location.z -= v0 * ESC * k / FPS
            o.keyframe_insert("location", frame=1 + k)
            if rueda is not None:
                o.rotation_mode = "XYZ"
                a = Euler(o.rotation_euler)
                for fr, d in ((1, -k / FPS), (1 + k, 0)):
                    o.rotation_euler = (a.x + rueda[i] * d, a.y, a.z)
                    o.keyframe_insert("rotation_euler", frame=fr)
            ritmo(o, "LINEAR")
            r.kinematic = True
            r.keyframe_insert("kinematic", frame=1)
            r.keyframe_insert("kinematic", frame=k)
            r.kinematic = False
            r.keyframe_insert("kinematic", frame=1 + k)
    for i, (o, x) in enumerate(zip(ps, fijos)):
        r = o.rigid_body
        r.collision_shape, r.mesh_source, r.kinematic = x[3] if len(x) > 3 else "MESH", "BASE", x[2] is not None
        r.use_margin, r.collision_margin, r.friction, r.restitution = True, .004, roce, bote
        if grupos:
            r.collision_collections = [k in grupos[1][i] for k in range(20)]
    P, Q = np.zeros((F, n, 3), "f"), np.zeros((F, n, 4), "f")
    import time
    t = time.time()
    for f in range(1, F + 1):
        if not isinstance(sub, int):
            w.substeps_per_frame = sub(f - 1)
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(fs):
            l, q, _ = o.evaluated_get(dg).matrix_world.decompose()
            P[f - 1, i], Q[f - 1, i] = l, q
        if time.time() - t > 480:
            raise SystemExit(f"Error: la simulación va lenta, {f} fotogramas de {F} en 8 minutos")
    print("MONTADA la simulación:", n, "fichas,", F, "fotogramas en", round(time.time() - t), "s", flush=True)
    bpy.ops.rigidbody.world_remove()
    for o in list(col.objects):
        D.objects.remove(o)
    D.collections.remove(col)
    s.frame_set(1)
    return calma(P / ESC, Q)


def calma(P, Q, eps=.00012):
    """Quita el temblor de la física: cada giro por el camino corto y, desde que una ficha deja de moverse, quieta del todo."""
    for f in range(1, len(Q)):
        Q[f] *= np.where((Q[f] * Q[f - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    lejos = (np.abs(P - P[-1]).max(-1) > eps) | (np.abs(Q - Q[-1]).max(-1) > .03)
    ult = np.where(lejos.any(0), len(P) - 1 - lejos[::-1].argmax(0), -1)  # último fotograma en que aún se movía
    for i, u in enumerate(ult):
        P[u + 1:, i], Q[u + 1:, i] = P[-1, i], Q[-1, i]
    return P, Q


def suelo(z=0.0, t=.5):
    """La mesa, para chocar: una caja gruesa con la tapa en `z`."""
    v = [(x, y, q) for q in (z - .03, z) for x, y in ((-t, -t), (t, -t), (t, t), (-t, t))]
    return v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], None, "CONVEX_HULL"  # macizo: nada lo atraviesa por deprisa que caiga


# ── recipientes ────────────────────────────────────────────────────────
# cristal: radio de la boca, altura, grueso de la pared, grueso del culo, cuánto se cierra abajo, fichas que se le echan
CRISTAL = dict(chupito=(.0165, .036, .0014, .0080, .80, 175), vaso=(.0255, .064, .0012, .0055, .84, 700))
CUBO = dict(modelo="wooden_bucket_01", alto=.085, fondo=.030, fichas=760)  # `fondo`: de ahí para abajo no hay fichas (no se ve)


def _perfil(cual):
    """La sección del vaso: por dentro hacia arriba, el labio redondo y por fuera hacia abajo."""
    R_, H, e, fo, k, _ = CRISTAL[cual]
    r = lambda z: R_ * (k + (1 - k) * z / H)
    dentro = [(0, fo), (r(fo) - e - .003, fo), (r(fo) - e - .0010, fo + .0006), (r(fo) - e, fo + .0026)] + [(r(z) - e, z) for z in np.linspace(fo + .01, H - e * .5, 5)]
    labio = [(r(H) - e / 2 + e / 2 * math.cos(a), H - e * .5 + e / 2 * math.sin(a)) for a in np.radians([135, 90, 45])]
    fuera = [(r(z), z) for z in np.linspace(H - e * .5, .006, 5)] + [(r(0) - .0002, .0022), (r(0) - .0012, .0005), (r(0) - .0030, 0), (r(0) - .0045, .0004), (0, .0011)]
    return dentro, labio + fuera


def recipiente(cual="chupito", en=(0, 0, 0), gira=0, lleno=False):
    """Un "chupito" (33 mm de boca x 36 de alto), un "vaso" (51 x 64) o un "cubo" de madera (85 de alto con el asa); con `lleno`, colmado de fichas. Devuelve su padre: se mueve él y las fichas van con él."""
    p = padre(cual, en, gira)
    if cual == "cubo":
        c = trae(CUBO["modelo"], alto=CUBO["alto"])
        c.parent = p
    else:
        a, b = _perfil(cual)
        pega(p, brilla(torno(cual, a + b, cristal_fino("#F4FBFA", "cristal-" + cual), vueltas=128)))
    if lleno:
        P, Q, _ = lee("lleno-" + cual)
        pega(p, monton("fichas-" + cual, P, Q))
    return p


def _mallas(p, solo=""):
    """Vértices y caras, en el mundo, de las mallas que cuelgan de `p`."""
    bpy.context.view_layer.update()
    v, f = [], []
    for o in p.children_recursive:
        if o.type == "MESH" and solo in o.name:
            k = len(v)
            v += [tuple(o.matrix_world @ q.co) for q in o.data.vertices]
            f += [tuple(k + i for i in c.vertices) for c in o.data.polygons]
    return v, f


def simula_llenos(c, cuales=("chupito", "vaso", "cubo")):
    """Echa fichas en cada recipiente hasta colmarlo y guarda cómo quedan; las que se salen se quitan."""
    for cual in cuales:
        if cual == "cubo":
            p = recipiente(cual)
            v, f = _mallas(p, CUBO["modelo"])
            f = [q for q in f]
            fijos, n, d, z0 = [(v, f, None), suelo(CUBO["fondo"], .03)], CUBO["fichas"], .044, CUBO["fondo"] + .006
            for o in [*p.children_recursive, p]:
                D.objects.remove(o)
            H = max(q[2] for q in v)
            R_ = .06
        else:
            R_, H, e, fo, k, n = CRISTAL[cual]
            per = [(r + (.0 if i else 0), z) for i, (r, z) in enumerate(_perfil(cual)[0])] + [(R_, H), (R_ + .001, 0)]
            an = np.linspace(0, 2 * np.pi, 41)[:-1]
            v = [(r * math.cos(t), r * math.sin(t), z) for r, z in per[1:] for t in an]
            f = [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(len(per) - 2) for j in range(40)]
            d, z0 = 2 * (R_ * k - e) - .0125, fo + .005
            fijos = [(v, f, None), suelo(fo, .008 if cual == "chupito" else .012), suelo(0)]
            if cual == "vaso":  # un macizo en medio, que no se ve: menos fichas que simular
                a8 = np.arange(8) * np.pi / 4
                fijos.append(([(.0095 * math.cos(t), .0095 * math.sin(t), z) for z in (fo, H * .68) for t in a8] + [(0, 0, H * .72)], [tuple(range(8)), tuple(range(8, 16))], None, "CONVEX_HULL"))
        P0, Q0 = al_azar(n, (0, 0, z0), max(d, .0195), 7, alto=.75 if cual == "vaso" else .6, loco=.8)
        P, Q = simula(P0, Q0, fijos, 80, 16, vueltas=8)
        r = np.hypot(P[-1, :, 0], P[-1, :, 1])
        den = (r < R_) & (P[-1, :, 2] > .004) if cual != "cubo" else ((r < .036) & (P[-1, :, 2] > .5 * CUBO["fondo"])) | ((r < .046) & (P[-1, :, 2] > .057))
        guarda("lleno-" + cual, P[-1:, den], Q[-1:, den])


# ── caídas ─────────────────────────────────────────────────────────────
def _chorro(n, z, dura, radio=.0095, v0=1.0, semilla=5):
    """Un chorro de `n` fichas que pasa por la altura `z` durante `dura` segundos: P0, Q0, fotograma de suelta y vueltas."""
    g = np.random.default_rng(semilla)
    t = np.sort(np.arange(n) / n * dura + g.normal(0, .02, n))
    k = np.maximum(np.ceil(t * FPS), 0).astype(int) + 2
    a, r = np.arange(n) * 2.39996, radio * np.sqrt((np.arange(n) * .618034) % 1)
    P0 = np.stack([r * np.cos(a), r * np.sin(a), z + ((k - 2) / FPS - t) * v0], -1)
    Q0 = _quat([("z", g.uniform(0, 6.28, n)), ("x", g.uniform(-1.2, 1.2, n))])
    return P0, Q0, k, g.uniform(-16, 16, n)


def simula_caida_mesa(c, n=400, F=102):
    P0, Q0, k, w = _chorro(n, .10, 1.9, .0085, .75)
    P, Q = simula(P0, Q0, [suelo(0)], F, 14, suelta=k, v0=.75, rueda=w, bote=.08, roce=.75, freno=.6, vueltas=8)
    guarda("caida-mesa", P[2:], Q[2:])


# El cazo de piezas/excavadora.py por dentro (x, z en metros, desde su pasador) y cómo se vacía
CAZO_ALTO, CAZO_CARGADO, CAZO_VACIO, CAZO_TARDA = .09, -215, -86, .95  # altura del pasador; «ataque» con el cazo lleno y vacío; segundos que tarda en abrirse
_CAZO = [(.0095, -.0016), (.0020, .0064), (-.0040, .0150), (-.0062, .0250), (-.0066, .0330), (-.0030, .0366), (.0060, .0378), (.0290, .0388), (.0390, .0394)]


def _ataque(t):
    """El ángulo de ataque del cazo a los `t` segundos de empezar a vaciarse."""
    u = min(1, max(0, t / CAZO_TARDA))
    return CAZO_CARGADO + (CAZO_VACIO - CAZO_CARGADO) * (u * u * (3 - 2 * u))


def simula_caida_cazo(c, n=235, F0=40, F=122):
    """Llena el cazo de la excavadora, lo vacía sobre la mesa y guarda las dos cosas: la carga (vista desde el cazo) y la caída."""
    m = .0186
    v = [(x, y, z) for x, z in _CAZO for y in (-m, m)]
    k = len(_CAZO)
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k - 1)] + [tuple(range(0, 2 * k - 2, 2)), tuple(range(1, 2 * k - 2, 2))]
    gira = lambda f: ((0, 0, CAZO_ALTO), (0, math.radians(-_ataque((f - F0) / FPS)), 0))
    a = math.radians(-CAZO_CARGADO)
    cen = Vector((.010, 0, .021))
    cen = Vector((cen.x * math.cos(a) + cen.z * math.sin(a), 0, -cen.x * math.sin(a) + cen.z * math.cos(a) + CAZO_ALTO))
    P0, Q0 = al_azar(n, cen + Vector((0, 0, -.006)), (.021, .027), 3)
    P, Q = simula(P0, Q0, [(v, f, gira), suelo(0)], F0 + F - 40, 24, bote=.2, roce=.32)
    P, Q = P[F0:], Q[F0:]
    # las que no se quedaron dentro al llenarlo, fuera
    ok = P[0, :, 2] > .03
    guarda("caida-cazo", P[:, ok], Q[:, ok])


CAIDAS = ("mesa", "piscina", "cazo")


def caida(cual="mesa", t=0.0, en=(0, 0, 0), gira=0, velocidad=1.0):
    """Fichas cayendo desde el segundo `t`. "mesa": un chorro de 400 que cae desde arriba del cuadro y se amontona (3,3 s); "piscina": el chorro cae dentro de la piscina casi vacía (`en` = la piscina); "cazo": las que suelta el cazo de la excavadora (mejor con `vuelca_cazo`)."""
    P, Q, _ = lee("caida-" + cual)
    return corre(monton("caida-" + cual, P, Q, en, gira), t, velocidad=velocidad)


def _enciende(o, t, si=True):
    """El montón aparece (o se va) justo antes del segundo `t`, de golpe: para cambiar uno por otro igual sin que se note."""
    n = o["fichas"]
    for d, v in ((-99, 0 if si else n), (-.5 / FPS, n if si else 0)):
        _pon(o, "cuantas", t + d, v, "CONSTANT")
    return o


def carga_cazo(exc):
    """Llena de fichas el cazo de la excavadora: van colgadas de él. Que mire hacia arriba (cazo entre 110 y 140), o se verán en el aire."""
    P, Q, _ = lee("caida-cazo", slice(0, 1))
    r = Euler((0, math.radians(-CAZO_CARGADO), 0)).to_quaternion().inverted()
    P = np.array([[r @ Vector(p - (0, 0, CAZO_ALTO)) for p in P[0]]])
    Q = np.array([[r @ Quaternion(q) for q in Q[0]]])
    o = monton("carga-cazo", P, Q)
    o.parent = exc["cazo"]
    return o


def vuelca_cazo(exc, en, t=0.0):
    """La excavadora `exc` (piezas/excavadora.py, a escala 1) espera con el cazo cargado encima del punto `en` de la mesa y lo vacía en el segundo `t` (tarda 1 s; a los 2,5 s todo está quieto).
    `en` tiene que quedar entre 0,055 y 0,09 m del centro de la máquina, mejor hacia un lado de las orugas. Devuelve (carga, caída)."""
    from piezas import excavadora as X
    q = X.alcanza(exc, (en[0], en[1], CAZO_ALTO), CAZO_CARGADO, de=(0, 0))
    X.postura(exc, t, **q)
    for i in range(1, int(CAZO_TARDA * FPS) + 2):
        X.postura(exc, t + i / FPS, cazo=q["cazo"] - (_ataque(i / FPS) - CAZO_CARGADO))
    ritmo(exc["cazo"], "LINEAR")
    c = caida("cazo", t, (en[0], en[1], 0), math.degrees(exc.rotation_euler[2]) + q["torre"])
    return _enciende(carga_cazo(exc), t, False), _enciende(c, t)


# ── pruebas ────────────────────────────────────────────────────────────
def prueba_ficha(c):
    """Primer plano: una plana, otra apoyada y otra de canto."""
    plato("nogal", hacia=(0, 0, .005))
    ficha((0, 0, 0), (0, 0, 20))
    ficha((-.0085, .0035, 0), (0, 0, 80))
    a = ficha((.0072, .0045, 0))
    a.rotation_euler, a.location.z = (math.radians(24), math.radians(-8), 1), .0022
    b = ficha((-.002, .0115, 0))
    b.rotation_euler, b.location.z = (math.radians(80), 0, .3), R
    brillos()
    camara((.006, -.075, .055), (0, .003, .001), 90, 5.6, (0, -.001, .001))


def prueba_torre(c):
    plato("nogal", hacia=(0, 0, .01))
    torre(14, (-.012, 0, 0), semilla=3)
    torre(6, (.0, -.004, 0), semilla=5)
    torre(9, (.014, .004, 0), semilla=8, cae=.2)
    ficha_gira((.004, -.02, 0), 0, c.dura - .3)
    brillos()
    camara((.02, -.16, .06), (0, 0, .009), 90, 4, (0, -.006, .008))


def simula_todo(c):
    """Rehace las tablas de los recipientes y de las caídas (la de la piscina, en piscina.py)."""
    simula_llenos(c)
    simula_caida_mesa(c)
    prueba_recipientes(c)


def prueba_recipientes(c):
    plato("nogal", hacia=(0, 0, .03))
    brillos((0, 0, .03))
    for lleno, y in ((True, -.03), (False, .06)):
        recipiente("chupito", (-.066, y - .008, 0), 0, lleno)
        recipiente("vaso", (-.014, y, 0), 0, lleno)
        recipiente("cubo", (.052, y + .01, 0), 20, lleno)
    camara((.0, -.42, .22), (0, .01, .025), 62, 5, (0, -.03, .03))


def prueba_caida_mesa(c):
    plato("nogal", hacia=(0, 0, .01))
    brillos((0, 0, .02))
    caida("mesa")
    camara((.03, -.33, .12), (0, 0, .035), 62, 4.5, (0, -.01, .01))


def prueba_caida_cazo(c):
    from piezas.excavadora import excavadora
    plato("nogal", hacia=(0, 0, .03))
    brillos((0, 0, .03))
    e = excavadora((.0, .03, 0), 0)
    vuelca_cazo(e, (.0, -.055, 0), .2)
    camara((.12, -.44, .16), (.0, 0, .05), 58, 5, (0, -.055, .03))
