"""El escritorio del banquero: monedas, balanza, engranajes, cine, papeles y cifras de latón. Pensado para plato("cuero").

Cada función construye una pieza a tamaño real, la pega a un padre vacío y lo devuelve: se mueve y se gira él. Los tiempos van en segundos.
Las piezas de metal necesitan algo que reflejar: llama a reflejos() una vez por escena, después de plato().
"""
import traceback

import numpy as np
import taller
from taller import *
from piezas.munecos import madera, padre, pega

DATOS = CASA / "piezas" / "datos"
F = "/System/Library/Fonts/Supplemental/"


# ── materiales ─────────────────────────────────────────────────────────
def _grafo(nombre):
    """Un material nuevo y tres atajos para montar sus nodos: pon(tipo, entradas…), cuenta(operación, a, b) y tramo(valor, de, a, desde, hasta)."""
    m, t, N, L, b = taller._nuevo(nombre)

    def enchufa(s, v):
        L.new(v, s) if isinstance(v, bpy.types.NodeSocket) else setattr(s, "default_value", v)

    def pon(tipo, *e, sale=0, aj={}, **k):
        x = N.new("ShaderNode" + tipo)
        for a, v in aj.items():
            setattr(x, a, v)
        for s, v in [*zip(x.inputs, e), *((x.inputs[q.replace("_", " ")], v) for q, v in k.items())]:
            if v is not None:
                enchufa(s, v)
        return x.outputs[sale]

    def cuenta(op, a, b=None):
        return pon("Math", a, b, aj=dict(operation=op))

    def tramo(v, a, z, c=0, d=1):
        return pon("MapRange", v, a, z, c, d)

    def tinte(f, a, c):
        x = N.new("ShaderNodeMix")
        x.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, c)):
            enchufa(x.inputs[i], v)
        return x.outputs[2]

    def final(**k):
        for q, v in k.items():
            enchufa(b.inputs[q.replace("_", " ")], v)
        return m
    return m, N, L, pon, cuenta, tramo, tinte, final


def _una(nombre, hace, *a, **k):
    """El material `nombre`, hecho una sola vez por escena."""
    return D.materials.get(nombre) or hace(*a, **k, nombre=nombre)


METALES = dict(laton=("#CBB383", "#7A5A34", "#231810"), plata=("#C4BFB2", "#7C756A", "#211E1A"), cobre=("#B08E7A", "#6E4A39", "#26160F"), bronce=("#6B5437", "#46321E", "#1A110A"), acero=("#A3A19C", "#5E5C58", "#1B1A19"), negro=("#2C2A28", "#1C1A18", "#0C0B0A"))


def metal(cual="laton", rugoso=.23, patina=.42, rayas=1.0, torno_=0.0, nombre="metal"):
    """Metal usado: pátina en lo hondo, cantos pulidos por el roce, dedos y arañazos finísimos. `torno_` (0 a 1): brillo en abanico de pieza torneada."""
    claro, medio, oscuro = [rgb(x) for x in METALES[cual]]
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o, az = pon("TexCoord", sale=3), pon("ObjectInfo", sale=5)
    v = pon("VectorMath", o, pon("CombineXYZ", az, cuenta("MULTIPLY", az, 3.7), cuenta("MULTIPLY", az, 1.9)))
    nube, fina = pon("TexNoise", v, Scale=110, Detail=7, Roughness=.68), pon("TexNoise", v, Scale=1500, Detail=3)
    punta, hondo = pon("NewGeometry", sale=7), pon("Attribute", aj=dict(attribute_name="hondo"), sale=2)
    canto = tramo(punta, .515, .58)
    sucio = cuenta("MULTIPLY", tramo(nube, .38, .82), patina)
    sucio = cuenta("ADD", sucio, cuenta("ADD", cuenta("MULTIPLY", hondo, .95), cuenta("MULTIPLY", tramo(punta, .485, .43), .5)))
    sucio = pon("Math", cuenta("SUBTRACT", sucio, cuenta("MULTIPLY", canto, .45)), 0, aj=dict(operation="ADD", use_clamp=True))
    # huellas de dedo: óvalos sueltos con sus surcos
    d = pon("TexVoronoi", pon("VectorMath", v, cuenta("MULTIPLY", nube, .004)), Scale=70)
    dedo = cuenta("MULTIPLY", tramo(d, .40, .26), tramo(pon("TexNoise", v, Scale=38), .5, .58))
    surco = cuenta("MULTIPLY", dedo, tramo(cuenta("SINE", cuenta("MULTIPLY", d, 150)), -.4, .8, .35, 1))
    raya = 0
    for i, g in enumerate((12, 68, 141)):
        q = pon("Mapping", v, None, (.4 * i, .3, math.radians(g)), (1 / (60 + 40 * i), 1 / 5200, 1 / 60), aj=dict(vector_type="TEXTURE"))
        raya = cuenta("ADD", raya, tramo(pon("TexNoise", q, Scale=1, Detail=1), .685, .74))
    rug = cuenta("ADD", cuenta("ADD", rugoso, cuenta("MULTIPLY", sucio, .34)), cuenta("ADD", cuenta("MULTIPLY", surco, .13), cuenta("MULTIPLY", tramo(fina, .3, .7), .07)))
    alto = cuenta("ADD", cuenta("MULTIPLY", raya, -.6 * rayas), cuenta("MULTIPLY", fina, .22))
    k = dict(Tangent=pon("VectorMath", o, (0, 0, 1), aj=dict(operation="CROSS_PRODUCT")), Anisotropic=torno_) if torno_ else {}
    return final(Base_Color=tinte(tramo(sucio, .45, 1), tinte(tramo(sucio, 0, .5), claro, medio), oscuro), Metallic=tramo(sucio, .6, 1, 1, .55), Roughness=rug,
                 Normal=pon("Bump", Strength=.32, Distance=.00006, Height=alto), **k)


def laton(cual="laton", torno_=0.0, **k):
    """El metal de la casa, ya hecho o nuevo. cual: laton, plata, cobre, acero, negro."""
    return _una(f"{cual}-{torno_}" + "".join(f"-{x}{y}" for x, y in k.items()), metal, cual, torno_=torno_, **k)


def pap(color, fibra=1.0):
    return _una("papel" + color, papel, color, fibra=fibra)


def pinta(color, rugoso=.5, **k):
    return _una(f"pinta{color}{rugoso}", liso, color, rugoso, **k)


def reflejos(hacia=(0, 0, .04), fuerza=1.0, lado=-1, frente=1.0):
    """Telas blancas que SOLO ve el metal (el tapete no): sin ellas el latón sale negro. Una vez por escena, después de plato(). frente: la que da a las caras planas que miran a cámara."""
    x, y, z = hacia
    g = D.collections.new("sin-reflejo")
    for o in D.objects:
        if o.name.split(".")[0] == "mesa":
            g.objects.link(o)
    for q in g.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for e, w, a, b, k in (((x + lado * .34, y - .30, z + .10), 2.0, .12, .42, 3600), ((x - lado * .44, y - .12, z + .12), 1.0, .14, .40, 4600), ((x, y + .5, z + .5), 1.5, .6, .12, 4000), ((x + lado * .18, y - .95, z + .30), 3.4 * frente, .55, .40, 3500)):
        l = foco(e, hacia, w * fuerza, a, k, alto=b, nombre="reflejo")
        l.visible_diffuse = l.visible_transmission = False
        l.light_linking.receiver_collection = g


# ── formas y movimiento ────────────────────────────────────────────────
def funde(nombre, os, liso_=None):
    """Junta varios objetos en UNA malla (con sus materiales y sus biseles ya aplicados) y los borra. Para compartirla o moverla de una pieza. Pierde las UV: lo que lleve imagen, aparte."""
    bpy.context.view_layer.update()
    dg, b, mats = bpy.context.evaluated_depsgraph_get(), bmesh.new(), []
    for o in os:
        me = D.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(o.matrix_world)
        if o.type != "MESH" and liso_:
            for p in me.polygons:
                p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(liso_))
        q = []
        for x in me.materials:
            if x not in mats:
                mats.append(x)
            q.append(mats.index(x))
        i = np.zeros(len(me.polygons), "i")
        me.polygons.foreach_get("material_index", i)
        me.polygons.foreach_set("material_index", np.array(q or [0], "i")[np.clip(i, 0, max(0, len(q) - 1))])
        b.from_mesh(me)
        D.meshes.remove(me)
    me = D.meshes.new(nombre)
    b.to_mesh(me)
    for x in mats:
        me.materials.append(x)
    for o in list(os):
        D.objects.remove(o)
    return me


def comba(me, f, paso=.006):
    """Nada de papel plano: corta la malla en cuadrícula y le suma f(x, y) metros a la altura."""
    b = bmesh.new()
    b.from_mesh(me)
    P = np.array([v.co[:2] for v in b.verts])
    for e in (0, 1):
        for x in np.arange(P[:, e].min() + paso, P[:, e].max() - paso / 3, paso):
            n = [0, 0, 0]
            n[e] = 1
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=[x * k for k in n], plane_no=n, dist=1e-7)
    for v in b.verts:
        v.co.z += f(v.co.x, v.co.y)
    b.to_mesh(me)
    b.free()
    return me


def alambre(nombre, puntos, r, mat, cerrado=False, en=(0, 0, 0), gira=(0, 0, 0), suave=True, lados=4):
    """Un hilo de metal, un cable o una anilla que pasa por `puntos`."""
    c = D.curves.new(nombre, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, lados, True
    s = c.splines.new("POLY")
    s.points.add(len(puntos) - 1)
    for p, q in zip(s.points, puntos):
        p.co = (*q, 1)
    s.use_cyclic_u, s.use_smooth = cerrado, suave
    return obj(nombre, c, mat, en, gira)


def camino(ps, n=60):
    """Una curva suave (Catmull-Rom) por los puntos dados, en n puntos a distancias iguales."""
    P = np.array([ps[0], *ps, ps[-1]], float)
    q = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.concatenate([*q, P[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, q[:, k]) for k in range(3)], 1)


def _graba(o, t0, **canales):
    """Un fotograma clave por fotograma desde el segundo t0: location=(n, 3), rotation_quaternion=(n, 4)…"""
    o.animation_data_create()
    a = o.animation_data.action or D.actions.new(o.name)
    o.animation_data.action = a
    for q, m in canales.items():
        m = np.asarray(m, float).reshape(len(m), -1)
        for i in range(m.shape[1]):
            c = a.fcurve_ensure_for_datablock(o, q, index=i)
            c.keyframe_points.add(len(m))
            c.keyframe_points.foreach_set("co", np.stack([1 + t0 * FPS + np.arange(len(m)), m[:, i]], 1).ravel())
            c.keyframe_points.foreach_set("interpolation", [1] * len(m))
            c.update()


def _mueve(o, t, dura, sale="EASE_IN_OUT", modo="CUBIC", **k):
    """De como está a como se pide, entre t y t+dura."""
    for q, v in k.items():
        o.keyframe_insert(q, frame=1 + t * FPS)
        setattr(o, q, v)
        o.keyframe_insert(q, frame=1 + (t + dura) * FPS)
    for c in curvas(o.animation_data.action):
        for p in c.keyframe_points:
            if c.data_path in k and abs(p.co.x - 1 - t * FPS) < .01:
                p.interpolation, p.easing = modo, sale


def _nodo(m, nombre):
    return m.node_tree.nodes[nombre].outputs[0]


def enciende(p, t=0, parpadeo=True):
    """Da la luz de una lámpara, mesa de luz, proyector o pantalla en el segundo t (hasta entonces, apagada). Con un par de parpadeos."""
    pasos = [(-1 / FPS, 0), (0, .6), (.05, .1), (.1, .85), (.14, .5), (.22, 1)] if parpadeo else [(0, 0), (.25, 1)]
    hechos = set()
    for o in [p, *p.children_recursive]:
        if o.type == "LIGHT":
            for d, k in pasos:
                o.data.energy = o["w"] * k
                o.data.keyframe_insert("energy", frame=1 + max(-1, t + d) * FPS)
        for m in getattr(o.data, "materials", None) or []:
            if m and m not in hechos and "encendido" in m.node_tree.nodes:
                hechos.add(m)
                s = _nodo(m, "encendido")
                for d, k in pasos:
                    s.default_value = k
                    s.keyframe_insert("default_value", frame=1 + max(-1, t + d) * FPS)


# ── 1. monedas ─────────────────────────────────────────────────────────
MONEDAS = dict(grande=dict(r=.0120, g=.0024, cara="laurel", m="laton", nucleo="plata"), corona=dict(r=.0112, g=.0021, cara="rosa", m="plata", nucleo="laton"),
               laton=dict(r=.0102, g=.0020, cara="sol", m="laton"), cobre=dict(r=.0082, g=.0016, cara="rosa", m="cobre"))


def _sube(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _estrella(x, y, n, R, r, giro=90):
    """Distancia hacia dentro del borde de una estrella de n puntas."""
    s = 2 * np.pi / n
    a = np.abs((np.arctan2(y, x) - math.radians(giro) + s / 2) % s - s / 2)
    q = np.hypot(x, y)
    ex, ey = r * math.cos(s / 2) - R, r * math.sin(s / 2)
    return (ex * q * np.sin(a) - ey * (q * np.cos(a) - R)) / math.hypot(ex, ey)


def _hoja(x, y, bx, by, an, l, w):
    dx, dy = x - bx, y - by
    t = np.clip((dx * math.cos(an) + dy * math.sin(an)) / l, 0, 1)
    q = -dx * math.sin(an) + dy * math.cos(an)
    a = w * np.sin(np.pi * t ** .8) + 1e-6
    return np.clip(1 - (q / a) ** 2, 0, 1) ** .7 * np.sin(np.pi * t) ** .4 * (1 - .45 * np.exp(-(q / .007) ** 2))


def _relieve(cara, x, y):
    """El dibujo de una moneda inventada, de 0 a 1, en coordenadas de radio 1."""
    u, h = np.hypot(x, y), 0
    if cara == "laurel":
        h = np.clip(_estrella(x, y, 5, .30, .125) / .055, 0, 1)
        for s in (-1, 1):
            for i in range(10):
                a = math.radians(-80 + i * 15.5)
                for d in (-1, 1):
                    h = np.maximum(h, .85 * _hoja(s * x, y, .575 * math.cos(a), .575 * math.sin(a), a + math.radians(90 - d * 30), .185, .043))
            a = np.degrees(np.arctan2(y, s * x))
            h = np.maximum(h, .6 * np.exp(-((u - .575) / .012) ** 2) * ((a > -84) & (a < 66)))
    elif cara == "sol":
        h = np.clip(_estrella(x, y, 16, .70, .30) / .05, 0, .8)
        h = np.maximum(h * (u > .285), np.sqrt(np.clip(1 - (u / .25) ** 2, 0, 1)) ** .8 * (u < .25))
    elif cara == "rosa":
        h = np.maximum(np.clip(_estrella(x, y, 4, .68, .13) / .06, 0, 1), .7 * np.clip(_estrella(x, y, 4, .46, .13, 45) / .06, 0, 1))
        h = np.maximum(h, .5 * np.exp(-((u - .54) / .013) ** 2))
    else:  # reverso: rayos finos, anillo y estrellita
        h = .30 * (.5 + .5 * np.cos(np.arctan2(y, x) * 60)) * _sube(.36, .42, u) * (1 - _sube(.70, .74, u))
        h = np.maximum(h, np.maximum(.7 * np.exp(-((u - .33) / .016) ** 2), np.clip(_estrella(x, y, 6, .22, .10) / .05, 0, 1)))
    k = 2 * np.pi / 76
    a = (np.arctan2(y, x) + k / 2) % k - k / 2
    h = np.maximum(h, .75 * np.sqrt(np.clip(1 - ((u - .83) ** 2 + (a * .83) ** 2) / .021 ** 2, 0, 1)))  # la gráfila de puntos
    return np.maximum(h, _sube(.885, .915, u) * (1 - .25 * _sube(.96, 1, u)))


def _malla_moneda(tipo):
    q = MONEDAS[tipo]
    me = D.meshes.get("moneda-" + tipo)
    if me:
        return me
    R, g, nr, ns = q["r"], q["g"], 96, 304
    H, an = .021 * R, np.arange(ns) * 2 * np.pi / ns
    u = np.r_[np.linspace(.006, .80, nr - 26), np.linspace(.808, .978, 26)][:, None]
    x, y = u * np.cos(an), u * np.sin(an)
    canto = .5 + .5 * np.cos(an * (76 if "nucleo" not in q else 152 // 2))  # las estrías
    filas, hondo = [], []
    for s, cara in ((1, q["cara"]), (-1, "reverso")):
        h = _relieve(cara, x * s, y)
        if "nucleo" in q:
            h = h * (1 - .8 * np.exp(-((u - .70) / .010) ** 2)) - .5 * np.exp(-((u - .70) / .008) ** 2)
        b = h.copy()
        for _ in range(9):
            b = (b + np.roll(b, 1, 1) + np.roll(b, -1, 1) + np.vstack([b[:1], b[:-1]]) + np.vstack([b[1:], b[-1:]])) / 5
        o = np.clip(.16 + 2.3 * (b - h), 0, 1)
        z = g / 2 - H + H * h
        cara_ = [np.stack([x[i] * R, y[i] * R, s * z[i]], 1) for i in range(nr)]
        borde = [np.stack([np.cos(an) * R * r_ * (1 - e * canto), np.sin(an) * R * r_ * (1 - e * canto), np.full(ns, s * zz)], 1) for r_, zz, e in ((.992, g / 2 - .1 * H, 0), (1, g / 2 - .6 * H, .004), (1.0, g / 2 - 1.5 * H, .013))]
        filas.append(cara_ + borde)
        hondo.append([*o, np.full(ns, .1), .15 + .3 * canto, .2 + .6 * canto])
    V = np.concatenate(filas[0] + filas[1][::-1])
    A = np.concatenate(hondo[0] + hondo[1][::-1])
    n = len(V) // ns
    i, j = np.meshgrid(np.arange(n - 1), np.arange(ns), indexing="ij")
    j2 = (j + 1) % ns
    C = np.stack([i * ns + j, (i + 1) * ns + j, (i + 1) * ns + j2, i * ns + j2], -1).reshape(-1, 4)
    me = D.meshes.new("moneda-" + tipo)
    me.from_pydata(V.tolist(), [], C.tolist() + [list(range(ns)), list(range((n - 1) * ns, n * ns))[::-1]])
    me.shade_smooth()
    me.attributes.new("hondo", "FLOAT", "POINT").data.foreach_set("value", A.astype("f"))
    me.materials.append(laton(q["m"], .35))
    if "nucleo" in q:
        me.materials.append(laton(q["nucleo"], .35))
        dentro = np.r_[u[:, 0], 1, 1, 1] < .70
        dentro = np.r_[dentro, dentro[::-1]]
        me.polygons.foreach_set("material_index", np.r_[(dentro[:-1] & dentro[1:])[C[:, 0] // ns], 1, 1].astype("i"))
    return me


def moneda(tipo="grande", en=(0, 0, 0), gira=0, vuelta=False):
    """Una moneda inventada, tumbada en `en`. tipo: grande y corona (24 y 22 mm, dos metales), laton (20 mm), cobre (16 mm). Su origen es el centro."""
    o = obj("moneda", _malla_moneda(tipo), None, (en[0], en[1], en[2] + MONEDAS[tipo]["g"] / 2), (180 if vuelta else 0, 0, gira))
    o["tipo"] = tipo
    return o


def pila(n=12, tipo="grande", en=(0, 0, 0), desvio=.00045, semilla=1):
    """Una pila de n monedas con sus pequeños desvíos. Alto: n × 2,4 mm (grande). Devuelve su padre; monedas_de(pila) da las monedas de abajo arriba."""
    z, p, g = random.Random(semilla), padre("pila", en), MONEDAS[tipo]["g"]
    x = y = 0
    for i in range(n):
        x, y = .8 * x + z.gauss(0, desvio), .8 * y + z.gauss(0, desvio)
        o = moneda(tipo, (x, y, i * g * .985), z.uniform(0, 360), z.random() < .5)
        o["i"], o.parent = i, p
    return p


def monedas_de(p):
    return sorted([o for o in p.children if "i" in o], key=lambda o: o["i"])


def pared(altos, tipo="grande", en=(0, 0, 0), paso=.0262, filas=1, hondo=.024, semilla=1):
    """Pilas en fila, una por cada número de `altos` (cuántas monedas). filas > 1 repite hacia el fondo, a tresbolillo. Devuelve la lista de pilas."""
    z, k = random.Random(semilla), (len(altos) - 1) / 2
    return [pila(max(1, a + (z.randint(-1, 1) if f else 0)), tipo, (en[0] + (i - k + .5 * (f % 2)) * paso + z.gauss(0, .0006), en[1] + f * hondo + z.gauss(0, .0009), en[2]), semilla=semilla * 97 + f * 31 + i)
            for f in range(filas) for i, a in enumerate(altos)]


def crece(ps, t0=0, t1=1.5, alto=.035, cae=.15, semilla=3):
    """Las pilas crecen moneda a moneda entre t0 y t1: cada una cae, choca y se asienta. Devuelve los segundos de cada golpe (para el sonido)."""
    ps, z = ps if isinstance(ps, (list, tuple)) else [ps], random.Random(semilla)
    q = sorted([(o["i"] / max(1, len(p.children)) + z.uniform(0, .8 / len(p.children)), k, o) for k, p in enumerate(ps) for o in monedas_de(p)], key=lambda e: e[:2])
    golpes, ultimo = [], {}
    for i, (_, k, o) in enumerate(q):
        t = max(t0 + cae + (t1 - t0 - cae) * i / max(1, len(q) - 1), ultimo.get(k, -9) + .045)
        ultimo[k] = t
        golpes.append(t)
        l, r = o.location.copy(), o.rotation_euler.copy()
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=0)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=math.floor(1 + (t - cae) * FPS))
        ax, ay = z.gauss(0, .16), z.gauss(0, .16)
        for d, h, e in ((-cae, alto, 1), (0, .0002, .30), (.045, .0011, -.12), (.09, 0, .05), (.13, 0, 0)):
            clave(o, t + d, location=l + Vector((h * ax * .4, 0, h)), rotation_euler=(r.x + ax * e, r.y + ay * e, r.z))
        for c in curvas(o.animation_data.action):
            if c.data_path != "hide_render":
                c.keyframe_points[0].interpolation, c.keyframe_points[0].easing = "QUAD", "EASE_IN"
    return golpes


def rueda_moneda(o, hasta=(0, 0, 0), rumbo=0, largo=.16, t0=0, dura=2.2, cae=True):
    """La moneda rueda sobre su canto `largo` metros hacia `rumbo` grados (0 = a la derecha, 90 = al fondo) y acaba en `hasta`. cae: se ladea, baila y se queda tumbada; si no, sigue de pie."""
    q = MONEDAS[o["tipo"]]
    R, g, sub, n = q["r"], q["g"], 24, round(dura * FPS)
    dt, T1 = 1 / FPS / sub, dura * (.52 if cae else 1)
    c, psi, fi, C, Q = np.zeros(2), 0.0, 0.0, [], []
    for i in range(n * sub + 1):
        t = i * dt
        s = np.clip((t - T1) / (dura - T1 + 1e-9), 0, 1)
        th = math.pi / 2 - .10 * min(1, t / T1) ** 2 if s <= 0 or not cae else (math.pi / 2 - .10) * (1 - _sube(0, .5, s)) + .36 * _sube(0, .5, s) * (1 - s) ** .8
        gira = .5 * (t / T1) ** 3 if s <= 0 else .5 + 7 * _sube(0, .4, s) + 34 * s ** 2.5
        gira *= 1 if cae else 0
        v = (1 - .99 * t / dura) ** (1.5 if cae else .25)
        if i % sub == 0:
            C.append((*c, R * math.sin(th) + g / 2 * math.cos(th)))
            Q.append((psi, th, fi))
        c = c + v * dt * np.array([-math.sin(psi), math.cos(psi)])
        psi += gira * dt
        fi -= math.cos(th) * gira * dt  # lo que gira por avanzar se resta abajo, ya con el largo de verdad
    C = np.array(C)
    k = largo / np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1).sum()
    av = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))] * k / R
    C[:, :2] *= k
    d = math.radians(rumbo - 90)
    M = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]])
    C[:, :2] = (C[:, :2] - C[-1, :2]) @ M.T + np.array(hasta[:2])
    C[:, 2] += hasta[2]
    o.rotation_mode, E, ant = "QUATERNION", [], None
    for (p, th, f), a in zip(Q, av):
        e = (Matrix.Rotation(p + d, 3, "Z") @ Matrix.Rotation(th, 3, "Y") @ Matrix.Rotation(f - a, 3, "Z")).to_quaternion()
        if ant and e.dot(ant) < 0:
            e.negate()
        E.append(tuple(e))
        ant = e
    _graba(o, t0, location=C, rotation_quaternion=E)
    return o


def cuece_monton(n=240, nombre="monton", r=.013, alto=.085, por_foto=3, fotos=140, baja=.015, semilla=5):
    """Vuelca n monedas de verdad (física) y guarda el resultado en piezas/datos/laton-NOMBRE.npz. Solo se llama una vez, desde _pruebas/laton_cuece.py."""
    s, z, E = bpy.context.scene, random.Random(semilla), 40.0  # se simula 40 veces más grande: Bullet no se lleva bien con lo pequeño
    s.gravity = (0, 0, -9.81 * E)
    bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.substeps_per_frame, w.solver_iterations = 24, 24
    w.point_cache.frame_start, w.point_cache.frame_end = 1, fotos
    tipos = [z.choices(("grande", "laton", "corona", "cobre"), (4, 4, 2, 3))[0] for _ in range(n)]
    os = [caja("suelo", (200, 200, 4), None)]
    os[0].data.transform(Matrix.Translation((0, 0, -2)))  # Bullet mide las cajas desde su centro
    os[0].location.z = -2
    for t in tipos:
        q = MONEDAS[t]
        os.append(torno("m", [(0, -q["g"] / 2 * E), (q["r"] * E, -q["g"] / 2 * E), (q["r"] * E, q["g"] / 2 * E), (0, q["g"] / 2 * E)], None, vueltas=24))
    for i, o in enumerate(os):
        o.modifiers.clear()
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.rigidbody.object_add(type="PASSIVE" if i == 0 else "ACTIVE")
        o.select_set(False)
        b = o.rigid_body
        b.collision_shape, b.friction, b.restitution = ("BOX" if i == 0 else "CYLINDER"), 1.1, .03
        b.use_margin, b.collision_margin = True, .002
        if i:
            b.linear_damping, b.angular_damping = .12, .45
            f = 3 + (i - 1) // por_foto  # bajan todas en columna, a paso constante, y cada una se suelta al llegar a `alto`
            a, k = z.uniform(0, 6.28), r * math.sqrt(z.random()) * E
            x, y, h = k * math.cos(a), k * math.sin(a), (alto + .004 * (i % por_foto)) * E
            o.rotation_euler = [z.uniform(-.9, .9), z.uniform(-.9, .9), z.uniform(0, 6)]
            for q, zz in ((1, h + (f - 1) * baja * E), (f, h)):
                o.location = (x, y, zz)
                o.keyframe_insert("location", frame=q)
            ritmo(o, "LINEAR")
            b.kinematic = True
            b.keyframe_insert("kinematic", frame=1)
            b.kinematic = False
            b.keyframe_insert("kinematic", frame=f)
    P = np.zeros((fotos, n, 7), "f")
    for f in range(1, fotos + 1):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(os[1:]):
            m = o.evaluated_get(dg).matrix_world
            P[f - 1, i] = (*(m.translation / E), *m.to_quaternion())
    for i in range(n):  # sin saltos de signo entre fotos
        for f in range(1, fotos):
            if P[f, i, 3:] @ P[f - 1, i, 3:] < 0:
                P[f, i, 3:] *= -1
    DATOS.mkdir(exist_ok=True)
    np.savez_compressed(DATOS / f"laton-{nombre}.npz", p=P, tipos=np.array(tipos), sale=np.array([3 + i // por_foto for i in range(n)]))
    print("MONTADA cocido", nombre, "alto final", P[-1, :, 2].max(), "radio", np.percentile(np.hypot(P[-1, :, 0], P[-1, :, 1]), 90), flush=True)
    bpy.ops.rigidbody.world_remove()
    for o in os:
        D.objects.remove(o)
    s.gravity = (0, 0, -9.81)
    s.frame_set(1)


def monton(n=240, en=(0, 0, 0), gira=0, t0=None, nombre="monton"):
    """Un montón de hasta 240 monedas ya simulado (unos 16 cm de ancho y 2 a 3 de alto). Con t0, se vuelca desde arriba a partir de ese segundo (tarda unos 3); sin él, ya está quieto."""
    q, p = np.load(DATOS / f"laton-{nombre}.npz"), padre("monton", en, gira)
    for i in range(min(n, len(q["tipos"]))):
        o = moneda(str(q["tipos"][i]))
        o.parent, o.rotation_mode, o["i"] = p, "QUATERNION", i
        k = q["p"][:, i]
        if t0 is None:
            o.location, o.rotation_quaternion = k[-1, :3], k[-1, 3:]
            continue
        s = int(q["sale"][i]) - 1
        _graba(o, t0 + s / FPS, location=k[s:, :3], rotation_quaternion=k[s:, 3:])
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=0)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=round(1 + t0 * FPS) + s)
    return p


# ── 2. balanza ─────────────────────────────────────────────────────────
def cadena(nombre, a, b, mat, paso=.0046, r=.00048):
    """Una cadenita de eslabones de a hasta b, en una sola malla."""
    a, b = Vector(a), Vector(b)
    n, V, C = max(2, round((b - a).length / paso)), [], []
    e = (b - a) / n
    l, w, N, K = e.length / 2 + r * .9, .00155, 14, 6
    q = (b - a).to_track_quat("X", "Z").to_matrix()
    for i in range(n):
        g = q @ Matrix.Rotation(math.radians(45 + 90 * (i % 2)), 3, "X")
        for k in range(N):
            t = 2 * math.pi * k / N
            c = Vector(((l - w) * (1 if math.cos(t) > 1e-6 else -1 if math.cos(t) < -1e-6 else 0) + w * math.cos(t), w * math.sin(t), 0))
            f = Vector((math.cos(t), math.sin(t), 0))
            for j in range(K):
                u = 2 * math.pi * j / K
                V.append(a + e * (i + .5) + g @ (c + f * r * math.cos(u) + Vector((0, 0, r * math.sin(u)))))
                C.append([(i * N + x) * K + y for x, y in ((k, j), ((k + 1) % N, j), ((k + 1) % N, (j + 1) % K), (k, (j + 1) % K))])
    me = D.meshes.new(nombre)
    me.from_pydata(V, [], C)
    me.shade_smooth()
    return obj(nombre, me, mat)


def balanza(en=(0, 0, 0), gira=0):
    """Balanza antigua de dos platos con cadenas: 0,24 de ancho y 0,21 de alto, platos de 7,2 cm. Se inclina con inclina(); se carga con carga()."""
    p, L, bri = padre("balanza", en, gira), .080, laton("laton", .6)
    pie = funde("pie", [
        bisel(caja("zocalo", (.112, .078, .010), foto("rosewood_veneer1", .16, oscuro=.55, brillo=(.25, .5), caja=True)), .0022, 4),
        bisel(caja("zocalo2", (.098, .064, .006), foto("rosewood_veneer1", .16, oscuro=.55, brillo=(.25, .5), caja=True), (0, 0, .010)), .0018, 4),
        *[torno("pata", [(0, -.004), (.0040, -.004), (.0052, -.002), (.0046, 0), (0, 0)], laton(), (x * .044, y * .028, 0), 32) for x in (-1, 1) for y in (-1, 1)],
        torno("columna", [(0, .016), (.027, .016), (.0275, .0168), (.0275, .0185), (.0265, .0196), (.0225, .0202), (.0220, .0214), (.0200, .0232), (.0140, .0258), (.0098, .0300), (.0082, .0340), (.0100, .0352), (.0104, .0366), (.0100, .0380),
                          (.0070, .0392), (.0058, .0420), (.0066, .0500), (.0080, .0600), (.0084, .0680), (.0074, .0780), (.0058, .0880), (.0052, .0940), (.0074, .0950), (.0082, .0965), (.0074, .0980), (.0050, .0990), (.0044, .1040), (.0040, .1300),
                          (.0038, .1480), (.0060, .1490), (.0066, .1504), (.0060, .1518), (.0040, .1530), (.0040, .1560), (0, .1560)], bri),
        *[bisel(caja("horquilla", (.0050, .0016, .024), laton(), (0, y, .154)), .0007) for y in (-.0046, .0046)],
        torno("remate", [(0, 0), (.0040, 0), (.0046, .001), (.0040, .002), (.0022, .003), (.0020, .0045), (.0040, .0062), (.0048, .0086), (.0040, .0110), (.0018, .0126), (.0008, .0150), (0, .0156)], bri, (0, 0, .1905), 48),
        alambre("arco", [(.0046 * 0, -.0046 + .0092 * i / 12, .177 + .0145 * math.sin(math.pi * i / 12)) for i in range(13)], .0011, laton()),
    ], 40)
    o = obj("pie", pie)
    o.location.z = .004
    # la cruz: brazos que se afinan, calados, con la aguja hacia abajo
    n = 40
    arriba = [(L * x, .0018 + .0052 * (1 - abs(x)) ** 1.3 + .0022 * math.cos(x * math.pi * 1.5) ** 2 * (1 - abs(x))) for x in np.linspace(-1, 1, 2 * n + 1)]
    abajo = [(L * x, -.0018 - .0034 * (1 - abs(x)) ** 1.1) for x in np.linspace(1, -1, 2 * n + 1)]
    huecos = [[(s * (x0 + (x1 - x0) * (.5 + .5 * math.cos(t))), .0008 + (.0016 - .00000 * t) * math.sin(t) * k) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for s in (-1, 1) for x0, x1, k in ((.013, .034, 1.15), (.038, .057, .8))]
    cruz = padre("cruz", (0, 0, .174))
    piezas = [recorte("brazos", [arriba + abajo, *huecos], .0034, laton(), gira=(90, 0, 0), r=.0005),
              recorte("aguja", [[(-.0017, -.004), (-.0007, -.052), (0, -.0600), (.0007, -.052), (.0017, -.004)]], .0010, laton("acero"), (0, -.0062, 0), (90, 0, 0), .0003),
              torno("eje", [(0, -.0085), (.0022, -.0085), (.0026, -.0080), (.0026, .0080), (.0022, .0085), (0, .0085)], laton("acero"), vueltas=32, gira=(90, 0, 0)),
              torno("roseta", [(0, 0), (.0058, 0), (.0062, .0006), (.0056, .0014), (.0036, .0018), (.0030, .0026), (0, .0030)], bri, (0, -.0016, 0), 48, (90, 0, 0))]
    piezas += [alambre("gancho", [(s * L + .0032 * math.cos(t), 0, -.0008 + .0032 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .0007, laton("acero"), True) for s in (-1, 1)]
    pega(cruz, obj("cruz-malla", funde("cruz", piezas, 40)))
    # la escala de la aguja, sobre la columna
    arco = lambda r, a, b: [(r * math.sin(t), -r * math.cos(t)) for t in np.linspace(a, b, 24)]
    esc = [_plana("escala", [arco(.0655, -.30, .30) + arco(.0555, .30, -.30)], .0010, laton("plata", rugoso=.38), .0002)]
    esc += [_plana("marca", [[((.0610 if k % 5 else .0585) * math.sin(k * .05 + d) , -(.0610 if k % 5 else .0585) * math.cos(k * .05 + d)) for d in (-.0035, .0035)] + [(.0645 * math.sin(k * .05 + d), -.0645 * math.cos(k * .05 + d)) for d in (.0035, -.0035)]], .00006, pinta("#2A1C12", .7), .00001, .0010) for k in range(-5, 6)]
    esc = obj("escala", funde("escala", esc), None, (0, -.0040, .174), (90, 0, 0))
    pega(p, o, cruz, esc)
    for lado, s in (("izq", -1), ("der", 1)):
        c = padre("plato-" + lado, (s * L, 0, -.0036))
        h, r = .100, .0340
        q = [torno("cuenco", [(0, -h - .0062), (.012, -h - .0060), (.024, -h - .0042), (.0325, -h - .0002), (.0352, -h + .0026), (.0360, -h + .0034), (.0360, -h + .0040), (.0350, -h + .0042), (.0342, -h + .0034), (.0318, -h + .0006), (.0236, -h - .0034), (.012, -h - .0050), (0, -h - .0052)], bri, vueltas=80),
             torno("tapa", [(0, -.0150), (.0030, -.0150), (.0046, -.0140), (.0040, -.0122), (.0016, -.0112), (.0010, -.0095), (0, -.0095)], laton(), vueltas=32),
             alambre("aro", [(.0030 * math.cos(t), 0, -.0052 + .0046 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .0006, laton(), True)]
        for k in range(3):
            a = math.radians(90 + 120 * k)
            d = Vector((math.cos(a), math.sin(a), 0))
            q += [cadena("cadena", d * .0034 + Vector((0, 0, -.0138)), d * r + Vector((0, 0, -h + .0050)), laton("laton", rugoso=.3)),
                  alambre("anilla", [d * (r + .0004) + d * .0016 * math.cos(t) + Vector((0, 0, -h + .0044 + .0016 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .0004, laton(), True)]
        pega(c, obj("colgante-" + lado, funde("colgante", q, 40)))
        sitio = padre("sitio-" + lado, (0, 0, -h - .0050))
        sitio.parent, c.parent = c, cruz
        p[lado], p["cuelga_" + lado] = sitio, c
    p["cruz"] = cruz
    return p


def carga(bal, lado, *os):
    """Pone objetos en un plato (lado: "izq" o "der"). Su posición se cuenta desde el centro del plato; caben unos 4,5 cm de ancho y 8 de alto."""
    return pega(bal[lado], *os)


def inclina(bal, t, grados, dura=0):
    """Inclina la cruz (positivo: baja el plato derecho; hasta 18). dura=0 pone una clave; dura>0 la lleva desde donde estaba con su vaivén, que se va apagando. Los platos cuelgan siempre rectos."""
    ps, g = [(bal["cruz"], 1), (bal["cuelga_izq"], -1), (bal["cuelga_der"], -1)], math.radians(grados)
    a = bal["cruz"].rotation_euler.y
    n = round(dura * FPS)
    for o, s in ps:
        for i in range(n + 1):
            u = i / FPS
            k = 1 if i == n else 1 - math.exp(-u * 4.6 / max(.5, dura)) * math.cos(u * 6.2)
            o.rotation_euler.y = s * (a + (g - a) * k)
            o.keyframe_insert("rotation_euler", index=1, frame=1 + (t + u) * FPS)
            if s < 0 and n:  # los platos, además, se mecen un poco
                o.rotation_euler.x = math.radians(1.6) * math.sin(u * 7.5) * math.exp(-u * 1.4) * (1 if o == ps[1][0] else -.7) * min(1, abs(g - a) * 5) * (i < n)
                o.keyframe_insert("rotation_euler", index=0, frame=1 + (t + u) * FPS)


# ── 3. engranajes ──────────────────────────────────────────────────────
def _dientes(z, m, holgura=.05):
    """El contorno de una rueda de z dientes y módulo m, con flancos de evolvente a 20 grados. Un diente apunta a +x."""
    rp, al = m * z / 2, math.radians(20)
    rb, ra, rf = rp * math.cos(al), rp + .96 * m, rp - 1.2 * m
    inv = lambda r: 0 if r <= rb else math.tan(math.acos(rb / r)) - math.acos(rb / r)
    medio = lambda r: math.pi / (2 * z) - holgura / z + inv(rp) - inv(r)
    rs = [rf + .06 * m, *np.linspace(max(rf + .25 * m, min(rb, rp)), ra - .06 * m, 7)]
    q = []
    for k in range(z):
        c, s = 2 * math.pi * k / z, 2 * math.pi / z
        fl = [(rf, min(s * .46, medio(rs[1]) + .22 * m / rf))] + [(r, medio(r)) for r in rs[1:]] + [(ra, max(.02 / z, medio(ra) - .05 * m / ra))]
        q += [(r * math.cos(c - a), r * math.sin(c - a)) for r, a in fl] + [(r * math.cos(c + a), r * math.sin(c + a)) for r, a in fl[::-1]]
    return q


def _circulo(r, n=48, x=0, y=0):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _ventana(r0, r1, a0, a1, e, n=14):
    """Un hueco entre radios de una rueda: sector de esquinas redondas, dejando un radio de ancho e a cada lado."""
    f = lambda r, a, s: a + s * math.asin(min(.9, e / 2 / r))
    P = [(r1, x) for x in np.linspace(f(r1, a0, 1), f(r1, a1, -1), n)] + [(r0, x) for x in np.linspace(f(r0, a1, -1), f(r0, a0, 1), max(3, n // 2))]
    p = np.array([(r * math.cos(a), r * math.sin(a)) for r, a in P])
    for _ in range(2):  # redondea las esquinas (Chaikin)
        s = np.roll(p, -1, 0)
        p = np.stack([.78 * p + .22 * s, .22 * p + .78 * s], 1).reshape(-1, 2)
    return [tuple(x) for x in p]


def _plana(nombre, contornos, grueso, mat, r=.0003, z=0):
    """Como recorte(), pero sin engordar el contorno con el bisel. z es la cara de abajo."""
    o = recorte(nombre, contornos, grueso, mat, (0, 0, z + grueso / 2), r=r)
    o.data.offset = -r
    return o


def engranaje(z=24, m=.0016, grueso=.0036, radios=None, cual="laton"):
    """La malla de una rueda dentada: z dientes, módulo m (radio = m·z/2; dos ruedas del mismo módulo engranan). Eje en z, cara de abajo en 0. Se comparte."""
    n = f"rueda-{z}-{m}-{cual}"
    if D.meshes.get(n):
        return D.meshes[n]
    R, k = m * z / 2, laton(cual, .7)
    radios = (0 if R < .013 else 4 if R < .02 else 5 if R < .032 else 6) if radios is None else radios
    cubo = max(.0042, R * .21)
    vent = [_ventana(cubo * 1.28, R - 3.1 * m, 2 * math.pi * i / radios, 2 * math.pi * (i + 1) / radios, max(.0026, R * .12)) for i in range(radios)]
    ps = [_plana("cuerpo", [_dientes(z, m), _circulo(.0016), *vent], grueso, k),
          torno("cubo", [(.0016, grueso), (.0016, grueso + .0016), (cubo * .86, grueso + .0016), (cubo * .95, grueso + .0012), (cubo * .95, grueso - .0002)], k, vueltas=64)]
    if R > .013:  # un escalón torneado en la llanta
        a, b = R - 2.9 * m, R - 1.75 * m
        ps.append(torno("llanta", [(a, grueso - .0002), (a, grueso + .0003), (a + .0002, grueso + .0005), (b - .0002, grueso + .0005), (b, grueso + .0003), (b, grueso - .0002)], k, vueltas=96))
    me = funde(n, ps, 30)
    me.name = n
    return me


def _tornillo(r=.0032, cual="acero"):
    """Un tornillo de relojero, de cabeza redonda con su ranura, asomando 1,6 mm."""
    n = f"tornillo-{r}-{cual}"
    if D.meshes.get(n):
        return D.meshes[n]
    h = .0016
    b = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    w = r * .16
    x = math.sqrt(r * r - w * w)
    corte = lambda s: [(q[0], q[1]) for q in b if s * q[1] > w] + [(-s * x, s * w), (s * x, s * w)]
    ps = [_plana("media", [corte(s)], h, laton(cual, .5), .0003) for s in (1, -1)] + [torno("fondo", [(0, h * .45), (r * .98, h * .45), (r * .98, 0)], laton("negro"), vueltas=40)]
    me = funde(n, ps, 30)
    me.name = n
    return me


def rueda(z=24, m=.0016, en=(0, 0, 0), cual="laton", tumbada=False, eje=.014, **k):
    """Un engranaje con su eje y su tornillo, listo para girar. De pie (mira a la cámara), `en` es el centro. Gira con gira_rueda() o dentro de un tren()."""
    p = padre(f"rueda{z}", en)
    if not tumbada:
        p.rotation_euler.x = math.radians(90)
    o = obj("rueda", engranaje(z, m, cual=cual, **k))
    t = obj("tornillo", _tornillo(min(.0034, .0021 + m * z * .02)), None, (0, 0, .0052), (0, 0, 17 * z))
    pega(o, t)
    e = torno("eje", [(0, -eje), (.0015, -eje), (.0015, .004), (0, .004)], laton("acero"), vueltas=24)
    pega(p, o, e)
    p["z"], p["m"], p["gira"] = z, m, o
    return p


def tren(ruedas, m=.0016, en=(0, 0, .05), tumbada=False, metales=("laton",), semilla=2):
    """Un tren de engranajes que engranan de verdad.

    ruedas: [(z, None, 0), (z, con_cual, ángulo), …]: dientes, a qué rueda de la lista toca y hacia dónde queda (grados: 0 derecha, 90 arriba).
    Devuelve la lista de ruedas. Cada una sabe su velocidad y sentido (r["razon"], respecto a la primera) y su fase. La primera es la que mueve."""
    q, z = [], random.Random(semilla)
    ej = (lambda a, b: Vector((a, b, 0))) if tumbada else (lambda a, b: Vector((a, 0, b)))
    for i, (n, con, g) in enumerate(ruedas):
        if con is None:
            pos, razon, fase = Vector((0, 0)), 1.0, z.uniform(0, 1)
        else:
            a, b = q[con], math.radians(g)
            pos = a[1] + Vector((math.cos(b), math.sin(b))) * m * (n + a[0]) / 2
            pa = ((b - a[3]) / (2 * math.pi / a[0])) % 1
            razon, fase = -a[2] * a[0] / n, b + math.pi - (.5 - pa) * 2 * math.pi / n
        for j, b in enumerate(q):
            if j != con and (pos - b[1]).length < m * (n + b[0]) / 2 + 2.1 * m:
                raise ValueError(f"en el tren, la rueda {i} choca con la {j}: cambia su ángulo")
        q.append((n, pos, razon, fase, con))
    out = []
    for i, (n, pos, razon, fase, con) in enumerate(q):
        r = rueda(n, m, Vector(en) + ej(*pos), metales[i % len(metales)], tumbada)
        r["razon"], r["fase"], r["con"] = razon, fase, -1 if con is None else con
        r["gira"].rotation_euler.z = fase
        out.append(r)
    return out


TREN = [(16, None, 0), (36, 0, 15), (24, 1, 300), (14, 1, 150), (44, 2, 210)]  # cinco ruedas que caben en 10,5 × 14 cm (la primera, a 3,3 a la izquierda y 2,6 por encima del centro)


def _velocidad(vueltas_s, n, arranca):
    """Ángulo acumulado, foto a foto, con un arranque suave de `arranca` segundos."""
    t = np.arange(n) / FPS
    v = vueltas_s * 2 * np.pi * (_sube(0, arranca, t) if arranca else np.ones(n))
    return np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)] / FPS


def mueve_tren(rs, t0=0, dura=3, vueltas_s=.15, arranca=.3):
    """La primera rueda gira a vueltas_s y arrastra a todas las demás, cada una con su velocidad y su sentido."""
    a = _velocidad(vueltas_s, round(dura * FPS) + 1, arranca)
    for r in rs:
        _graba(r["gira"], t0, rotation_euler=np.stack([0 * a, 0 * a, r["fase"] + a * r["razon"]], 1))


def acopla(rs, junta=(1.0, 2.0), dura=4, vueltas_s=.15, separa=.016, sueltas=True, semilla=4):
    """Las ruedas empiezan separadas y se acercan una a una entre los segundos `junta`; al tocar, la primera las mueve a todas.
    sueltas=True: antes giran en vacío, cada una a su aire. False: esperan paradas y arrancan al engranar. Devuelve los segundos en que encaja cada una."""
    z, n = random.Random(semilla), round(dura * FPS) + 1
    a, t, enc = _velocidad(vueltas_s, n, .25), np.arange(n) / FPS, []
    ds = []
    for i, r in enumerate(rs):
        if i == 0:
            _graba(r["gira"], 0, rotation_euler=np.stack([0 * a, 0 * a, r["fase"] + a], 1))
            ds.append(Vector((0, 0, 0)))
            enc.append(0)
            continue
        ti = max(enc[r["con"]], junta[0] + (junta[1] - junta[0]) * i / max(1, len(rs) - 1))
        enc.append(ti)
        d = (Vector(r.location) - Vector(rs[r["con"]].location)).normalized() * separa + ds[r["con"]]
        ds.append(d)
        k = 1 - _sube(ti - .55, ti, t) ** 1.6
        _graba(r, 0, location=np.array(r.location)[None] + np.array(d)[None] * k[:, None])
        base = a * r["razon"]
        tk = ti - .16  # desde aquí ya se rozan los dientes: va a la par
        j = min(n - 1, round(tk * FPS))
        if sueltas:
            v = z.choice((-1, 1)) * z.uniform(.5, 1.1) * 2 * np.pi * vueltas_s
            u = np.clip((tk - t) / tk, 0, 1)
            ang = base + v * tk * u ** 2 / 2
        else:
            ang = np.where(np.arange(n) < j, base[j], base)
        _graba(r["gira"], 0, rotation_euler=np.stack([0 * a, 0 * a, r["fase"] + ang], 1))
    return enc


def placa(ancho=.13, alto=.16, en=(0, 0, 0), grueso=.004, cual="negro", tumbada=False, pies=True):
    """La placa que va detrás de un tren de engranajes: de metal pavonado (cual="negro", para que el latón destaque, u otro), con filete, cuatro tornillos y dos pies de latón. De pie, `en` es el centro de abajo."""
    m = laton(cual, rugoso=.36)
    q = [_plana("fondo", [redondo(ancho, alto, .008)], grueso, m, .0006), _plana("filete", [redondo(ancho - .008, alto - .008, .006), redondo(ancho - .0096, alto - .0096, .0052)], .0006, laton(), .0002, grueso)]
    o = obj("placa", funde("placa", q, 30))
    for x in (-1, 1):
        for y in (-1, 1):
            pega(o, obj("tornillo", _tornillo(.0036), None, (x * (ancho / 2 - .0105), y * (alto / 2 - .0105), grueso), (0, 0, 37 * x + 71 * y)))
    p = padre("placa", en)
    pega(p, o)
    if not tumbada:
        o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, grueso, alto / 2 + (.006 if pies else 0))
        if pies:
            pega(p, *[bisel(caja("pie", (.016, .030, .012), laton(), (x * ancho * .32, grueso / 2, 0)), .0015) for x in (-1, 1)])
    return p


# ── 4. cine: bobinas, película, latas y estantería ─────────────────────
PASO_FOTOGRAMA = 512 / 704  # largo de un fotograma por cada metro de ancho de la película


def _mat_cinta(nombre, imagen, largo, pelicula=True):
    """Material de una cinta: la imagen se repite cada `largo` metros. Nodos animables: corre (metros que se desplaza), desde y hasta (el trozo que se ve)."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    val = lambda n, v: (pon("Value", aj=dict(name=n)), setattr(N[n].outputs[0], "default_value", v))[0]
    x = N.new("ShaderNodeSeparateXYZ")
    L.new(pon("TexCoord", sale=2), x.inputs[0])
    u, v = x.outputs[0], x.outputs[1]
    corre, desde, hasta = val("corre", 0), val("desde", -9), val("hasta", 99)
    i = N.new("ShaderNodeTexImage")
    i.image = D.images.load(str(DATOS / imagen), check_existing=True)
    L.new(pon("CombineXYZ", cuenta("DIVIDE", cuenta("ADD", u, corre), largo), v), i.inputs[0])
    se_ve = cuenta("MULTIPLY", cuenta("GREATER_THAN", u, desde), cuenta("LESS_THAN", u, hasta))
    if pelicula:
        se_ve = cuenta("MULTIPLY", se_ve, i.outputs[1])
    ray = pon("TexNoise", pon("CombineXYZ", cuenta("MULTIPLY", u, 25), cuenta("MULTIPLY", v, 160), 0), Scale=1, Detail=3)
    final(Base_Color=tinte(.45, i.outputs[0], (0, 0, 0, 1)) if pelicula else i.outputs[0], Roughness=tramo(ray, .35, .7, .12, .30) if pelicula else .42, Coat_Weight=.5 if pelicula else .15, Coat_Roughness=.12)
    b, s = N["Principled BSDF"].outputs[0], N["Material Output"].inputs[0]
    if pelicula:  # a contraluz deja ver la imagen
        b = pon("MixShader", .5, b, pon("BsdfTransparent", tinte(.12, i.outputs[0], (1, .8, .5, 1))))
    L.new(pon("MixShader", se_ve, pon("BsdfTransparent"), b), s)
    return m


def _lamina(nombre, P, ancho, eje, mat):
    """Una cinta que pasa por los puntos P, con su ancho hacia `eje`. En sus UV, u son metros recorridos."""
    P, n = np.asarray(P, float), len(P)
    e = np.broadcast_to(np.asarray(eje, float), P.shape)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    V = np.concatenate([P - e * ancho / 2, P + e * ancho / 2])
    C = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    me = D.meshes.new(nombre)
    me.from_pydata(V.tolist(), [], C)
    uv = me.uv_layers.new(name="uv")
    ix = np.array(C).ravel()
    uv.data.foreach_set("uv", np.stack([s[ix % n], (ix >= n).astype(float)], 1).ravel())
    me.shade_smooth()
    o = obj(nombre, me, mat)
    o["largo"] = float(s[-1])
    return o


def pelicula(puntos=((-.12, 0, .0004), (-.05, -.01, .0004), (.02, .01, .004), (.09, 0, .012)), ancho=.014, eje=None, puntos_n=160, ya=False):
    """Una tira de película con sus perforaciones y 8 fotogramas distintos, siguiendo un camino. eje: hacia dónde va el ancho (por defecto, tumbada y de través). Corre con corre()."""
    P = np.asarray(puntos, float) if ya else camino(puntos, puntos_n)
    if eje is None:
        d = np.gradient(P, axis=0)
        eje = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
        eje /= np.linalg.norm(eje, axis=1)[:, None] + 1e-9
    return _lamina("pelicula", P, ancho, eje, _mat_cinta("pelicula", "laton-pelicula.png", 8 * PASO_FOTOGRAMA * ancho))


def corre(cinta, t0, t1, metros, suave=True):
    """La cinta corre por su camino `metros` (positivo: hacia atrás en su recorrido) entre t0 y t1."""
    s = _nodo(cinta.active_material, "corre")
    a = s.default_value
    for t, v in ((t0, a), (t1, a + metros)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)
    for c in curvas(cinta.active_material.node_tree.animation_data.action):
        for p in c.keyframe_points:
            p.interpolation = "SINE" if suave else "LINEAR"


def _malla_bobina(d, cual, lleno, ancho=.0145, radios=5):
    n = f"bobina-{d}-{cual}-{lleno}-{ancho}"
    if D.meshes.get(n):
        return D.meshes[n]
    R, g, k = d / 2, .0008, laton(cual, .55)
    vent = [_ventana(R * .34, R * .80, 2 * math.pi * i / radios, 2 * math.pi * (i + 1) / radios, R * .20) for i in range(radios)]
    ps = []
    for z in (0, ancho + g):
        ps += [_plana("ala", [_circulo(R, 128), _circulo(R * .085, 24), *vent], g, k, .00022, z),
               torno("reborde", [(R - .0011, z - .0002), (R - .0002, z - .0004), (R + .0003, z + g / 2), (R - .0002, z + g + .0004), (R - .0011, z + g + .0002)], k, vueltas=128),
               torno("nervio", [(R * .87, z - .0001), (R * .885, z - .0004), (R * .90, z - .0001)] if z == 0 else [(R * .87, z + g + .0001), (R * .885, z + g + .0004), (R * .90, z + g + .0001)], k, vueltas=96)]
    ps.append(torno("cubo", [(R * .085, -.0008), (R * .20, -.0008), (R * .22, -.0004), (R * .22, ancho + 2 * g + .0004), (R * .20, ancho + 2 * g + .0008), (R * .085, ancho + 2 * g + .0008), (R * .085, -.0008)], k, vueltas=64))
    if lleno:
        r = R * (.24 + .68 * lleno)
        ps.append(torno("rollo", [(R * .2, g + .0002)] + [(x, g + .0002 + .00012 * (i % 2)) for i, x in enumerate(np.linspace(R * .24, r, 26))] + [(r + .0001, g + .0006), (r + .0001, ancho + g - .0006)] + [(x, ancho + g - .0002 - .00012 * (i % 2)) for i, x in enumerate(np.linspace(r, R * .24, 26))], _una("rollo", _mat_rollo), vueltas=96))
    me = funde(n, ps, 35)
    me.name = n
    return me


def _mat_rollo(nombre):
    """El canto de cientos de vueltas de película: negro pardo, con brillo de seda."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("TexCoord", sale=3)
    r = pon("VectorMath", pon("VectorMath", o, (1, 1, 0), aj=dict(operation="MULTIPLY")), aj=dict(operation="LENGTH"), sale=1)
    v = pon("TexNoise", None, None, W=cuenta("MULTIPLY", r, 3500), Scale=1, Detail=2, aj=dict(noise_dimensions="1D"))
    return final(Base_Color=tinte(tramo(v, .35, .7), rgb("#120B08"), rgb("#4A3326")), Roughness=tramo(v, .3, .7, .22, .42), Anisotropic=.8, Specular_IOR_Level=.8,
                 Tangent=pon("VectorMath", o, (0, 0, 1), aj=dict(operation="CROSS_PRODUCT")), Normal=pon("Bump", Strength=.35, Distance=.0001, Height=v))


def bobina(d=.06, en=(0, 0, 0), gira=0, cual="plata", lleno=.8, tumbada=False, ladea=0):
    """Bobina de cine de d metros (0,05 a 0,07) con su película enrollada (lleno de 0 a 1). De pie rueda sobre la mesa (`en` = donde apoya); tumbada, en = su base. Gira con gira_rueda()."""
    p = padre("bobina", en, gira)
    e = padre("cubo", (0, 0, d / 2 + .0003) if not tumbada else (0, 0, .0009))
    e.rotation_euler = (math.radians(90 - ladea), 0, 0) if not tumbada else (0, 0, 0)
    o = obj("bobina", _malla_bobina(d, cual, lleno))
    if not tumbada:
        o.location.z = -.008
    pega(p, e), pega(e, o)
    p["gira"], p["r"] = o, d / 2
    return p


def gira_rueda(p, t0, t1, vueltas, modo="SINE", sale="EASE_IN_OUT"):
    """Gira sobre su eje lo que devuelven bobina() o rueda(). Vueltas positivas: contra el reloj vista de frente."""
    o = p["gira"]
    a = o.rotation_euler.z
    clave(o, t0, rotation_euler=(0, 0, a))
    clave(o, t1, rotation_euler=(0, 0, a + vueltas * 2 * math.pi))
    ritmo(o, modo, sale)


def rueda_bobina(p, t0, t1, hasta):
    """La bobina de pie rueda por la mesa hasta el punto `hasta`, sin patinar. Conviene que su `gira` mire de lado al camino."""
    a, b = Vector(p.location), Vector((*hasta[:2], p.location.z))
    lado = Matrix.Rotation(p.rotation_euler.z, 3, "Z") @ Vector((1, 0, 0))
    clave(p, t0, location=a)
    clave(p, t1, location=b)
    ritmo(p, "SINE")
    gira_rueda(p, t0, t1, -(b - a).dot(lado) / (2 * math.pi * p["r"]))


def _malla_lata(d, alto, cual, etiqueta="#E4D6B4"):
    n = f"lata-{d}-{alto}-{cual}"
    if D.meshes.get(n):
        return D.meshes[n]
    R, k = d / 2, {"verde": _una("lata-verde", liso, "#4B5A48", .42, mancha=.35, relieve=.05), "roja": _una("lata-roja", liso, "#7C3526", .40, mancha=.35, relieve=.05)}.get(cual) or laton(cual, .5)
    tapa = [(0, 0), (R * .20, 0), (R * .22, .0005), (R * .25, .0005), (R * .27, 0), (R * .70, 0), (R * .73, .0007), (R * .77, .0007), (R * .80, 0), (R * .93, 0), (R * .955, .0009), (R * .985, .0009), (R, .0003)]
    ps = [torno("lata", [(r, -z) for r, z in tapa] + [(R, alto * .42), (R - .0007, alto * .42 + .0002), (R - .0007, alto - .0004)] + [(r - (.0007 if r > R * .9 else 0), alto + z) for r, z in tapa[::-1]], k, vueltas=112),
          torno("etiqueta", [(0, alto + .00075), (R * .62, alto + .00075), (R * .625, alto + .0006), (R * .625, alto - .0002)], pap(etiqueta), vueltas=64)]
    for i, (w, y) in enumerate(((.62, .24), (.78, .05), (.70, -.08), (.40, -.21))):
        ps.append(_plana("renglon", [redondo(R * w, R * (.055 if i else .10), R * .02, 3)], .00006, pinta("#3A2C22", .8), .00001, alto + .00074))
        ps[-1].location.y = R * y
    me = funde(n, ps, 35)
    me.name = n
    return me


def lata(d=.062, alto=.013, en=(0, 0, 0), gira=0, cual="plata", de_pie=False):
    """Lata de película con su tapa, sus cercos y su etiqueta. cual: plata, laton, verde, roja. De pie enseña la tapa a la cámara."""
    p = padre("lata", en, gira)
    o = obj("lata", _malla_lata(d, alto, cual))
    if de_pie:
        o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, 0, d / 2)
    else:
        o.location.z = .0008
    return pega(p, o)


def estanteria(filas=4, columnas=4, en=(0, 0, 0), gira=0, hueco=(.072, .074), hondo=.05, semilla=7):
    """Un mueble de nogal lleno de latas y bobinas (unas 6 por hueco). Cada hueco mide 7,2 × 7,4 cm. Las mallas se comparten: caben decenas."""
    z, p, W, H, t = random.Random(semilla), padre("estanteria", en, gira), hueco[0], hueco[1], .004
    mad = foto("smoked_walnut_veneer", .5, oscuro=.55, satura=.8, brillo=(.35, .6), caja=True)
    an, al = columnas * (W + t) + t, filas * (H + t) + t
    q = [caja("balda", (an, hondo, t), mad, (0, 0, f * (H + t)), r=.0005) for f in range(filas + 1)]
    q += [caja("lado", (t, hondo - .001, al - t), mad, (c * (W + t) - an / 2 + t / 2, 0, t / 2), r=.0005) for c in range(columnas + 1)]
    q.append(caja("trasera", (an, .003, al), mad, (0, hondo / 2, 0)))
    pega(p, obj("mueble", funde("mueble", q)))
    for f in range(filas):
        for c in range(columnas):
            x, y0, modo = (c - (columnas - 1) / 2) * (W + t), f * (H + t) + t, z.choice("mmmdbbp")
            if modo in "md":  # montón de latas tumbadas
                h = y0
                while h < y0 + H * z.uniform(.55, .98) - .014:
                    a, d = z.choice((.011, .013, .015)), z.choice((.058, .062, .066))
                    if h + a + .002 > y0 + H:
                        break
                    if z.random() < .22:
                        pega(p, bobina(.060, (x + z.gauss(0, .0008), z.gauss(0, .001), h), z.uniform(0, 90), z.choice(("plata", "laton")), .8, True))
                        h += .0178
                    else:
                        pega(p, lata(d, a, (x + z.gauss(0, .0010), -.004 + z.gauss(0, .0016), h), z.uniform(0, 360), z.choice(("plata", "plata", "laton", "verde", "roja"))))
                        h += a + .0014
            elif modo == "b":
                b = bobina(z.choice((.060, .066)), (x + z.uniform(-.002, .002), -.016, y0), z.uniform(-8, 8), z.choice(("plata", "laton", "negro")), z.choice((.55, .8, .95)), ladea=z.uniform(3, 7))
                pega(p, b)
                pega(p, lata(.066, .013, (x, .008, y0), 0, z.choice(("plata", "verde")), True))
            else:  # latas de canto, como libros
                k = x - W / 2 + .008
                while k < x + W / 2 - .008:
                    l = lata(.066, .013, (k + .0065, z.gauss(0, .0012), y0), 90 + z.gauss(0, 1.2), z.choice(("plata", "laton", "verde", "roja")), True)
                    pega(p, l)
                    k += .0149
    return p


# ── 5. páginas web de cartulina y metro ────────────────────────────────
TINTAS = dict(crema="#F1E7D3", hueso="#E3D6BC", tinta="#33404E", salvia="#7F9079", barro="#B4583C", mostaza="#C99A3F", cielo="#9DB3B8", gris="#A79F90")


def _tira(q, x, y, w, h, color, z, r=.0007, g=.00035):
    """Un trocito de cartulina pegado: esquina de arriba a la izquierda en (x, y), hacia abajo."""
    o = _plana("tira", [redondo(w, h, min(r, w * .49, h * .49), 4)], g, pap(TINTAS.get(color, color)), .00008, z)
    o.location.x, o.location.y = x + w / 2, y - h / 2
    q.append(o)
    return o


def _paisaje(q, x, y, w, h, z, k=0):
    """Una «foto» de cartulina recortada: cielo, sol y dos lomas."""
    _tira(q, x, y, w, h, ("cielo", "#D8B98C", "#C7D0C4")[k % 3], z)
    a = _plana("sol", [_circulo(h * .13, 28)], .0003, pap(TINTAS[("mostaza", "barro", "crema")[k % 3]]), .00006, z + .00036)
    a.location.x, a.location.y = x + w * (.72 if k % 2 else .28), y - h * .32
    q.append(a)
    for j, (c, b, am) in enumerate(((("salvia", "barro", "tinta")[k % 3], .52, .16), (("tinta", "tinta", "salvia")[k % 3], .30, .10))):
        o = _plana("loma", [[(x, y - h)] + [(x + w * i / 24, y - h + h * (b + am * math.sin(i / 24 * 5 + j * 2.4 + k))) for i in range(25)] + [(x + w, y - h)]], .0003, pap(TINTAS[c]), .00005, z + .0004 + .00036 * j)
        q.append(o)


def pagina(estilo=0, ancho=.075, alto=.100, en=(0, 0, 0), gira=0, marco="tinta", cae=82, base=False):
    """Una página web de cartulina, sin palabras: barra con tres botones, dirección, fotos recortadas, rayitas de texto y botón.

    estilo: 0 portada con foto grande y dos fichas, 1 artículo, 2 panel con barras, 3 galería. Está de pie sobre su borde de abajo, echada hacia atrás `cae` grados. Se levanta con levanta()."""
    n = f"pagina-{estilo}-{ancho}-{alto}-{marco}"
    if not D.meshes.get(n):
        q, w, m, z = [], ancho, ancho * .06, .0008
        X, Y, A = -w / 2, alto / 2, w - 2 * m
        q.append(_plana("hoja", [redondo(w, alto, .0028, 8)], .0008, pap(TINTAS["crema"]), .00015))
        b = alto * .085
        _tira(q, X, Y, w, b, marco, z, .0026, .0005)
        _tira(q, X, Y - b * .55, w, b * .45, marco, z, .0001, .00049)
        for i, c in enumerate(("barro", "mostaza", "salvia")):
            o = _plana("boton", [_circulo(b * .17, 24)], .0004, pap(TINTAS[c]), .0001, z + .0005)
            o.location.x, o.location.y = X + b * (.42 + .50 * i), Y - b / 2
            q.append(o)
        _tira(q, X + b * 2.0, Y - b * .24, w - b * 2.5, b * .52, "hueso", z + .0005, b * .25)
        x, y = X + m, Y - b - m * .8
        texto = lambda x, y, w, n, h=.0011, s=.0026, c="gris": [_tira(q, x, y - i * s, w * (1 if i < n - 1 else .6) * (1 - .06 * (i % 2)), h, c, z, .0003, .00025) for i in range(n)]
        if estilo == 0:
            h = alto * .34
            _paisaje(q, x, y, A, h, z, 0)
            _tira(q, x, y - h - m, A * .72, .0034, "tinta", z)
            texto(x, y - h - m - .0062, A, 2)
            _tira(q, x, y - h - m - .0128, A * .34, .0056, "barro", z, .0016, .0005)
            y2 = y - h - m - .0218
            for i in (0, 1):
                k = (A - m) / 2
                _paisaje(q, x + i * (k + m), y2, k, alto * .13, z, 1 + i)
                texto(x + i * (k + m), y2 - alto * .13 - .0022, k, 2, s=.0024)
        elif estilo == 1:
            _tira(q, x, y, A * .9, .0036, "tinta", z)
            _tira(q, x, y - .0056, A * .55, .0036, "tinta", z)
            texto(x, y - .0122, A * .35, 1, c="barro")
            _paisaje(q, x, y - .0160, A, alto * .25, z, 1)
            texto(x, y - .0160 - alto * .25 - m * .8, A, 5)
            texto(x, y - .0160 - alto * .25 - m * .8 - .0156, A, 4)
        elif estilo == 2:
            k = A * .22
            _tira(q, x, y, k, y + alto / 2 - m, "hueso", z)
            for i in range(6):
                _tira(q, x + k * .15, y - .0040 - i * .0068, k * .7, .0022, "barro" if i == 1 else "gris", z + .00035)
            xx, W = x + k + m, A - k - m
            for i, c in enumerate(("salvia", "mostaza")):
                _tira(q, xx + i * (W + m * .6) / 2, y, (W - m * .6) / 2, alto * .11, c, z)
                _tira(q, xx + i * (W + m * .6) / 2 + .002, y - .0024, (W - m) / 4, .0026, "crema", z + .00035)
            _tira(q, xx, y - alto * .11 - m * .7, W, alto * .36, "hueso", z)
            for i, v in enumerate((.30, .42, .38, .58, .70, .86)):
                _tira(q, xx + W * (.07 + .148 * i), y - alto * .11 - m * .7 - alto * .335 + alto * .31 * v, W * .10, alto * .31 * v, "barro" if i == 5 else "tinta", z + .00035)
            texto(xx, y - alto * .47 - m * 1.8, W, 6)
        else:
            k, h = (A - m * .7) / 2, alto * .19
            _tira(q, x, y, A * .5, .0034, "tinta", z)
            for i in range(6):
                a, c = x + (i % 2) * (k + m * .7), y - .0066 - (i // 2) * (h + .0066)
                _paisaje(q, a, c, k, h, z, i)
                texto(a, c - h - .0016, k * .8, 1)
        me = funde(n, q, 40)
        me.name = n
        comba(me, lambda x, y: .0011 * math.sin(x / w * 2.4 + 1) + .0006 * math.sin(y / alto * 5), .009)
    p = padre("pagina", en, gira)
    bis = padre("bisagra")
    o = obj("pagina", D.meshes[n], None, (0, alto / 2, 0))
    bis.rotation_euler.x = math.radians(cae)
    pega(bis, o), pega(p, bis)
    if base:
        q = _plana("base", [redondo(ancho * 1.12, alto * 1.9, .002)], .0008, pap(TINTAS["hueso"]), .00015)
        q.location.y = alto * .42
        bis.location.z = .0009
        pega(p, q)
    p["bisagra"], p["cae"] = bis, cae
    return p


def levanta(p, t0=0, dura=.55, rebote=True):
    """La página se levanta como un desplegable: tumbada hasta t0, de pie en t0+dura, con un cabeceo muy corto. Con dura negativa se acuesta."""
    b, a, f = p["bisagra"], math.radians(p["cae"]), math.radians(1.2)
    pasos = [(t0, f), (t0 + dura, a)] if dura > 0 else [(t0, a), (t0 - dura, f)]
    if rebote and dura > 0:
        pasos = [(t0, f), (t0 + dura * .72, a * 1.075), (t0 + dura * .98, a * .972), (t0 + dura * 1.22, a)]
    for t, v in pasos:
        clave(b, t, rotation_euler=(v, 0, 0))


def metro(desde=(-.05, 0, .0006), hasta=(.10, 0, .0006), ancho=.0125, rollo=True, eje=None):
    """Un metro de costura amarillo (marcas y cifras cada centímetro) que mide de `desde` a `hasta` y sigue enrollado. Con mide() se desenrolla."""
    a, b = Vector(desde), Vector(hasta)
    L, d = (b - a).length, (b - a).normalized()
    e = Vector(eje) if eje else Vector((-d.y, d.x, 0)).normalized()
    up = d.cross(e)
    up = up if up.z >= 0 else -up
    p = padre("metro")
    P = [a + d * L * i / 80 + up * .0004 * math.sin(i * .23) ** 2 for i in range(81)]
    c = _lamina("metro", P, ancho, e, _mat_cinta("metro", "laton-metro.png", .30, False))
    c.active_material.node_tree.nodes["hasta"].outputs[0].default_value = L
    g = obj("puntera", D.meshes.get("puntera") or funde("puntera", [bisel(caja("pt", (.0075, ancho + .0006, .0010), laton(), (0, 0, -.0005)), .0003), *[torno("remache", [(0, .0009), (.0009, .0008), (.0011, .0004), (0, .0004)], laton(), (0, y * ancho * .28, 0), 20) for y in (-1, 1)]]))
    M = Matrix((d, e, up)).transposed()
    g.rotation_euler, g.location = M.to_euler(), a + d * .0028 + up * .0002
    pega(p, c, g)
    if rollo:  # la espiral que queda por desenrollar
        r0, r1, n = .0045, .0105, 9
        q = [((r0 + (r1 - r0) * i / (n * 40)) * math.cos(-i / 40 * 2 * math.pi), 0, (r0 + (r1 - r0) * i / (n * 40)) * math.sin(-i / 40 * 2 * math.pi)) for i in range(n * 40 + 1)]
        o = _lamina("rollo", q, ancho, (0, 1, 0), _mat_cinta("metro-rollo", "laton-metro.png", .30, False))
        o.modifiers.new("canto", "SOLIDIFY").thickness = .00045
        s = padre("rollo", b + up * r1)
        s.rotation_euler = M.to_euler()
        pega(s, o), pega(p, s)
        p["rollo"], p["r"] = s, r1
        p["espiral"] = o
    p["cinta"], p["largo"], p["dir"] = c, L, tuple(d)
    return p


def mide(m, t0=0, t1=1, desde=.012, modo="CUBIC"):
    """El metro se desenrolla de `desde` metros hasta su largo entero: el rollo rueda y va dejando cinta."""
    L, d, s = m["largo"], Vector(m["dir"]), _nodo(m["cinta"].active_material, "hasta")
    for t, v in ((t0, desde), (t1, L)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)
    for c in curvas(m["cinta"].active_material.node_tree.animation_data.action):
        for p in c.keyframe_points:
            p.interpolation, p.easing = modo, "EASE_IN_OUT"
    if "rollo" in m:
        fin = m["rollo"].location.copy()
        clave(m["rollo"], t0, location=fin - d * (L - desde))
        clave(m["rollo"], t1, location=fin)
        ritmo(m["rollo"], modo)
        clave(m["espiral"], t0, rotation_euler=(0, -(L - desde) / m["r"], 0))
        clave(m["espiral"], t1, rotation_euler=(0, 0, 0))
        ritmo(m["espiral"], modo)


# ── 6. diapositivas, mesa de luz, proyector y pantalla ─────────────────
def _con_luz(nombre, color, fuerza, imagen=None, encendida=True, rugoso=.35, fondo="#E9E2D2"):
    """Material que alumbra: cristal opal, bombilla o pantalla con una imagen. Lo enciende y apaga enciende()."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    s = pon("Value", aj=dict(name="encendido"))
    s.default_value = 1.0 if encendida else 0.0
    c = rgb(color)
    if imagen:
        i = N.new("ShaderNodeTexImage")
        i.image = D.images.load(str(DATOS / imagen), check_existing=True)
        L.new(pon("TexCoord", sale=2), i.inputs[0])
        c = i.outputs[0]
    return final(Base_Color=rgb(fondo), Roughness=rugoso, Emission_Color=c, Emission_Strength=cuenta("MULTIPLY", s, fuerza))


def mesa_luz(ancho=.15, largo=.21, en=(0, 0, 0), gira=0, fuerza=1.6, encendida=True):
    """Mesa de luz de fotógrafo: caja de metal negro con marco de latón y cristal opal encendido. La cara de arriba queda a z = 0,0166: ahí van las diapositivas."""
    p = padre("mesa_luz", en, gira)
    h = .016
    q = [bisel(caja("caja", (ancho, largo, h - .002), laton("negro", rugoso=.42)), .0016), _plana("marco", [redondo(ancho, largo, .004), redondo(ancho - .016, largo - .016, .002)], .0026, laton("laton", rugoso=.3), .0005, h - .0022)]
    q += [obj("t", _tornillo(.0022), None, (x * (ancho / 2 - .004), y * (largo / 2 - .004), h + .0002), (0, 0, 40 * x + 13 * y)) for x in (-1, 1) for y in (-1, 1)]
    pega(p, obj("mesa_luz", funde("mesa_luz", q, 35)))
    v = _plana("opal", [redondo(ancho - .015, largo - .015, .002)], .0016, _con_luz("opal", "#FFE9CC", fuerza, encendida=encendida, rugoso=.12), .0002, h - .001)
    return pega(p, v)


def _uv_plano(nombre, w, h, mat, u0=0, u1=1, v0=0, v1=1, z=0):
    me = D.meshes.new(nombre)
    me.from_pydata([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="uv").data.foreach_set("uv", [u0, v0, u1, v0, u1, v1, u0, v1])
    return obj(nombre, me, mat)


def _mat_diapo(nombre):
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    i = N.new("ShaderNodeTexImage")
    i.image = D.images.load(str(DATOS / "laton-diapos.jpg"), check_existing=True)
    L.new(pon("TexCoord", sale=2), i.inputs[0])
    g = pon("Gamma", i.outputs[0], 1.25)
    final(Base_Color=tinte(.25, g, (0, 0, 0, 1)), Roughness=.12, Coat_Weight=.6)
    L.new(pon("MixShader", .74, N["Principled BSDF"].outputs[0], pon("BsdfTransparent", g)), N["Material Output"].inputs[0])
    return m


def diapositiva(k=0, en=(0, 0, 0), gira=0, lado=.05, color="#E8E0CE"):
    """Una diapositiva de 35 mm: marco de cartón de 5 × 5 cm con su ventana y una de 8 imágenes (0 montaña, 1 barco, 2 casa, 3 globo, 4 ciudad, 5 retrato, 6 árbol, 7 playa). A contraluz se ve la imagen."""
    k, n = k % 8, f"diapo-{k % 8}-{lado}-{color}"
    if not D.meshes.get(n):
        e = lado / .05
        q = [_plana("carton", [redondo(.05 * e, .05 * e, .0028 * e, 6), redondo(.035 * e, .0235 * e, .0014 * e, 5)], .0013, pap(color), .00025)]
        for x, w in ((-.010, .014), (.0145, .006)):  # el renglón del rótulo, sin letra
            o = _plana("rotulo", [redondo(w * e, .0009 * e, .0003, 3)], .00004, pinta("#6B5A48", .8), .00001, .0013)
            o.location.x, o.location.y = x * e, -.0195 * e
            q.append(o)
        me = funde(n, q, 30)
        me.name = n
        D.objects.remove(_uv_plano(n + "-foto", .036 * e, .0245 * e, _una("diapo", _mat_diapo), k / 8 + .002, (k + 1) / 8 - .002, 0, 1, .0006))
    return pega(obj("diapositiva", D.meshes[n], None, en, (0, 0, gira)), obj("foto", D.meshes[n + "-foto"]))


def diapositivas(n=9, en=(0, 0, .0167), columnas=3, paso=.054, lado=.05, semilla=3):
    """n diapositivas repartidas en filas, cada una un poco torcida. Devuelve la lista (para que caigan una a una con suelta_en())."""
    z, f = random.Random(semilla), -(-n // columnas)
    return [diapositiva(i * 3 + i // 8, (en[0] + (i % columnas - (columnas - 1) / 2) * paso + z.gauss(0, .001), en[1] + ((f - 1) / 2 - i // columnas) * paso + z.gauss(0, .001), en[2]), z.gauss(0, 2.2), lado) for i in range(n)]


def suelta_en(os, t0=0, t1=1, alto=.05, cae=.2, gira=14, semilla=1):
    """Deja caer objetos planos (diapositivas, sobres, fichas, papeles) uno a uno en el sitio que ya ocupan. Devuelve los segundos de cada golpe."""
    z, g = random.Random(semilla), []
    for i, o in enumerate(os):
        t = t0 + cae + (t1 - t0 - cae) * i / max(1, len(os) - 1)
        g.append(t)
        l, r = o.location.copy(), o.rotation_euler.copy()
        a, b, c = z.gauss(0, .10), z.gauss(0, .10), math.radians(z.uniform(-gira, gira))
        for d, h, e in ((-cae, alto, 1), (0, .0004, .10), (.05, .0010, -.03), (.10, 0, 0)):
            clave(o, t + d, location=l + Vector((z.uniform(-.2, .2) * alto * (e == 1), 0, h)), rotation_euler=(r.x + a * e, r.y + b * e, r.z + c * max(0, e)))
        for q in curvas(o.animation_data.action):
            q.keyframe_points[0].interpolation, q.keyframe_points[0].easing = "QUAD", "EASE_IN"
        for x in [o, *o.children_recursive]:
            x.hide_render = True
            x.keyframe_insert("hide_render", frame=0)
            x.hide_render = False
            x.keyframe_insert("hide_render", frame=math.floor(1 + (t - cae) * FPS))
    return g


def _quita(e, fuera, alto=None):
    """Le quita a un activo las partes cuyo nombre lleve algo de `fuera`, y lo vuelve a apoyar y a escalar."""
    for o in list(e.children_recursive):
        if any(f in o.name for f in fuera):
            D.objects.remove(o)
    dentro = e.children[0]
    bpy.context.view_layer.update()
    M = dentro.matrix_world.inverted()
    P = [M @ o.matrix_world @ Vector(c) for o in dentro.children_recursive if o.type == "MESH" for c in o.bound_box]
    a, b = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
    k = alto / (b.z - a.z) if alto else dentro.scale.x
    dentro.scale = (k,) * 3
    dentro.location = (-k * (a.x + b.x) / 2, -k * (a.y + b.y) / 2, -k * a.z)
    e["k"] = k
    return e


def haz(desde, hasta, r0=.004, r1=.05, fuerza=.5, color="#FFD49A", encendida=True):
    """Un haz de luz que se ve en el aire: un cono de polvo, más denso junto a la lente. No hace ruido ni tarda."""
    n = f"haz{len(D.materials)}"
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(n)
    a, b = Vector(desde), Vector(hasta)
    l = (b - a).length
    s = pon("Value", aj=dict(name="encendido"))
    s.default_value = 1.0 if encendida else 0.0
    x = N.new("ShaderNodeSeparateXYZ")
    o = pon("TexCoord", sale=3)
    L.new(o, x.inputs[0])
    u = cuenta("DIVIDE", x.outputs[2], l)
    cerca = cuenta("POWER", tramo(u, 0, 1, 1, .12), 1.6)
    polvo = tramo(pon("TexNoise", pon("Mapping", o, None, None, (1, 1, .35)), Scale=60, Detail=4), .25, .75, .55, 1.2)
    borde = cuenta("POWER", cuenta("SUBTRACT", 1, pon("LayerWeight", .5, sale=1)), 2.6)  # 0 en el contorno del cono, 1 en el centro
    k = cuenta("MULTIPLY", cuenta("MULTIPLY", cuenta("MULTIPLY", cerca, polvo), cuenta("MULTIPLY", borde, tramo(u, 1, .75))), cuenta("MULTIPLY", s, fuerza))
    L.new(pon("AddShader", pon("BsdfTransparent"), pon("Emission", rgb(color), k)), N["Material Output"].inputs[0])
    o = torno("haz", [(r0, 0), (r1, l)], None, a, 72)
    o.data.materials.append(m)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def proyector(en=(0, 0, 0), gira=90, alto=.17, con_haz=.30, fuerza=.55, encendido=True):
    """Proyector de cine de 8 mm con sus dos bobinas y su haz. gira=90 lanza la luz hacia la derecha, -90 a la izquierda, 0 a la cámara. gira_bobinas() lo pone en marcha; enciende() le da la luz."""
    e = _quita(trae("filmstrip_projector_8mm", en), ("cable", "schuko", "connector"), alto)
    e.rotation_euler.z = math.radians(gira)
    k, dentro = e["k"], e.children[0]
    f = [o for o in dentro.children_recursive if "focus" in o.name]
    boca = Vector((-.055, -.150, .083)) * k + Vector(dentro.location)
    if con_haz:
        h = haz(boca, boca + Vector((0, -con_haz, .02)), .0085 * k / .5, con_haz * .22, fuerza, encendida=encendido)
        luz = D.lights.new("lente", "SPOT")
        luz.energy, luz.color, luz.spot_size, luz.spot_blend, luz.shadow_soft_size = (1.2 if encendido else 0), kelvin(4200), math.radians(26), .3, .004
        o = obj("lente", luz, None, boca)
        o["w"] = 1.2
        mira(o, boca + Vector((0, -1, .06)))
        pega(e, h, o)
    e["dentro"] = dentro
    return e


def gira_bobinas(e, t0, t1, vueltas=2):
    """Las dos bobinas del proyector dan vueltas."""
    for o in e.children_recursive:
        if any(n in o.name for n in ("spool_takeup", "spool_feed", "film_side", "feed_roller")):
            o.rotation_mode = "XYZ"
            a = o.rotation_euler.copy()
            for t, v in ((t0, 0), (t1, vueltas * 2 * math.pi)):
                clave(o, t, rotation_euler=(a.x + v, a.y, a.z))
            ritmo(o, "LINEAR")


def pantalla(k=0, ancho=.12, en=(0, 0, 0), gira=0, fuerza=1.1, encendida=True):
    """Una pantalla de cine de cartulina, de pie, con una de las 8 imágenes proyectada. Se enciende con enciende()."""
    p, h = padre("pantalla", en, gira), ancho * 2 / 3
    q = _plana("marco", [redondo(ancho + .012, h + .012, .003)], .0022, pap(TINTAS["tinta"]), .0003)
    b = _plana("blanco", [redondo(ancho + .004, h + .004, .001)], .0006, pap("#F4EFE4"), .0001, .0023)
    m = _con_luz(f"pantalla{k}", "#FFFFFF", fuerza, "laton-diapos.jpg", encendida, .9)
    v = _uv_plano("imagen", ancho, h, m, k / 8 + .002, (k + 1) / 8 - .002, 0, 1, .00305)
    e = padre("de-pie", (0, 0, h / 2 + .012))
    e.rotation_euler.x = math.radians(86)
    pega(e, q, b, v), pega(p, e)
    return pega(p, *[bisel(caja("pie", (.010, .034, .008), madera(nombre="pie-pantalla") if not D.materials.get("pie-pantalla") else D.materials["pie-pantalla"], (x * ancho * .36, 0, 0)), .001) for x in (-1, 1)])


# ── 7. lámpara con su enchufe ──────────────────────────────────────────
def lampara(en=(0, 0, 0), gira=0, alto=.165, toma=(.105, -.035, 0), toma_gira=-62, encendida=False, enchufada=False, fuerza=1.0, pantalla_="#2F5A45"):
    """Lámpara de mesa de latón con tulipa de esmalte verde, cable de tela y su toma de pared en un taco de madera. Nace desenchufada y apagada: enchufa() y luego enciende().

    toma: dónde está el taco; toma_gira: hacia dónde mira su cara (0 = a la cámara, -90 = a la izquierda)."""
    p, k = padre("lampara", en, gira), alto / .165
    z = lambda P: [(r * k, h * k) for r, h in P]
    bri = laton("laton", .6)
    q = [torno("pie", z([(0, 0), (.036, 0), (.0375, .0010), (.0375, .0030), (.0360, .0042), (.0330, .0050), (.0325, .0064), (.0290, .0086), (.0190, .0118), (.0110, .0150), (.0075, .0185), (.0066, .0215), (.0086, .0228), (.0090, .0244), (.0084, .0260), (.0056, .0272), (.0046, .0300),
                         (.0042, .0600), (.0040, .0950), (.0062, .0962), (.0068, .0978), (.0062, .0994), (.0042, .1006), (.0042, .1120), (.0085, .1132), (.0092, .1150), (.0092, .1240), (.0078, .1255), (0, .1255)]), bri),
         torno("copete", z([(0, .1660), (.0016, .1655), (.0030, .1635), (.0036, .1612), (.0026, .1592), (.0020, .1580), (.0048, .1572), (.0092, .1556), (.0110, .1536), (.0112, .1520), (0, .1520)]), bri, vueltas=64)]
    esmalte = pinta(pantalla_, .24, barniz=.7, mancha=.12)
    esmalte.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .12
    fuera = [(.0110, .1535), (.0200, .1518), (.0310, .1470), (.0410, .1390), (.0490, .1280), (.0545, .1150), (.0575, .1035), (.0582, .1015)]
    q.append(torno("tulipa", z(fuera + [(.0590, .1010), (.0590, .1002), (.0578, .1002)]), esmalte, vueltas=128))
    q.append(torno("tulipa-dentro", z([(r - .0010, h - .0006) for r, h in fuera[::-1]]), pinta("#F2EBDC", .4), vueltas=128))
    pega(p, obj("lampara", funde("lampara", q, 40)))
    b = torno("bombilla", z([(0, .1040), (.0060, .1052), (.0105, .1085), (.0125, .1130), (.0110, .1180), (.0070, .1225), (.0060, .1250)]), _con_luz("bombilla", "#FFD9A0", 14 * fuerza, encendida=encendida, rugoso=.2), vueltas=48)
    l = D.lights.new("bombilla", "POINT")
    l.shadow_soft_size, l.color, w = .012 * k, kelvin(2800), 1.5 * fuerza * k * k
    l.energy = w if encendida else 0
    o = obj("luz", l, None, (0, 0, .094 * k))
    o["w"] = w
    pega(p, b, o)
    # la toma, en un taco de madera, y la clavija
    t = padre("toma", toma, toma_gira)
    baq = _una("baquelita", liso, "#2A1A12", .22, barniz=.6, mancha=.3)
    h = .030
    pega(t, obj("toma", funde("toma", [bisel(caja("taco", (.058, .016, .060), foto("rosewood_veneer1", .16, oscuro=.8, brillo=(.3, .5), caja=True), (0, .008, 0)), .0014),
                                       torno("disco", [(0, .0020), (.0130, .0020), (.0136, .0026), (.0136, .0082), (.0150, .0094), (.0190, .0086), (.0220, .0050), (.0226, .0010), (.0226, 0)], baq, (0, 0, h), 96, (90, 0, 0)),
                                       *[torno("agujero", [(0, .0024), (.0024, .0024), (.0030, .0027), (.0032, .0021)], laton("negro"), (x * .0066, 0, h), 24, (90, 0, 0)) for x in (-1, 1)]], 40)))
    c = padre("clavija")
    pega(c, obj("clavija", funde("clavija", [torno("cuerpo", [(0, .0004), (.0118, .0004), (.0124, .0012), (.0124, .0080), (.0118, .0092), (.0150, .0104), (.0156, .0120), (.0150, .0136), (.0118, .0160), (.0086, .0210), (.0060, .0260), (.0050, .0290), (.0030, .0296), (0, .0296)], baq, (0, 0, 0), 96, (90, 0, 0)),
                                             *[torno("pata", [(0, -.0165), (.0012, -.0162), (.0020, -.0150), (.0020, .0010), (0, .0010)], laton("laton", rugoso=.2), (x * .0066, 0, 0), 24, (90, 0, 0)) for x in (-1, 1)]], 40)))
    pega(t, c)
    dentro_, fuera_ = Vector((0, -.0026, h)), Vector((-.012, -.052, .0158))
    # el cable: dos posturas, y el paso de una a otra
    bpy.context.view_layer.update()
    T, Mz, sal = Matrix.Translation(Vector(toma)) @ Matrix.Rotation(math.radians(toma_gira), 4, "Z"), Matrix.Rotation(math.radians(toma_gira), 3, "Z"), Vector(en) + Matrix.Rotation(math.radians(gira), 3, "Z") @ Vector((.034 * k, -.012 * k, .0028))
    r = .0017
    posturas = []
    for q_ in (fuera_, dentro_):
        cola = T @ (q_ + Vector((0, -.0290, 0)))
        atras = Mz @ Vector((0, -1, 0))
        sigue = cola + atras * .012
        baja = cola + atras * .034
        baja.z = r
        m1 = sal.lerp(baja, .30) + Vector((.004, -.030, 0))
        m2 = sal.lerp(baja, .68) + Vector((-.004, -.040, 0))
        m1.z = m2.z = r
        s1 = sal + (sal - Vector(en)).normalized() * .012
        s1.z = r
        posturas.append(camino([tuple(sal), tuple(s1), tuple(m1), tuple(m2), tuple(baja), tuple(sigue), tuple(cola)], 90))
    a = alambre("cable", posturas[0], r, _una("cable", _mat_cable))
    a.shape_key_add(name="fuera")
    s = a.shape_key_add(name="dentro")
    for d, v in zip(s.data, posturas[1]):
        d.co = v
    s.value = 1.0 if enchufada else 0.0
    c.location = dentro_ if enchufada else fuera_
    p["clavija"], p["toma"], p["cable"], p["dentro"], p["fuera"] = c, t, a, tuple(dentro_), tuple(fuera_)
    return p


def _mat_cable(nombre):
    """Cable forrado de tela trenzada."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("TexCoord", sale=3)
    v = pon("TexVoronoi", o, Scale=1100)
    return final(Base_Color=tinte(tramo(v, .1, .6), rgb("#6B4A2A"), rgb("#2A1A10")), Roughness=.8, Sheen_Weight=.3, Normal=pon("Bump", Strength=.6, Distance=.0003, Height=cuenta("MULTIPLY", v, -1)))


def enchufa(p, t0=0, dura=.7):
    """La clavija se levanta, busca la toma y entra (el último tramo, con un empujón). La luz se da aparte: enciende(p, t0 + dura)."""
    c, s = p["clavija"], p["cable"].data.shape_keys.key_blocks["dentro"]
    a, b = Vector(p["fuera"]), Vector(p["dentro"])
    for t, u in ((0, 0), (.62, .60), (.80, .64), (1, 1)):
        clave(c, t0 + dura * t, location=a.lerp(b, u))
        s.value = u
        s.keyframe_insert("value", frame=1 + (t0 + dura * t) * FPS)


# ── 8. caja registradora y ábaco ───────────────────────────────────────
def caja_registradora(en=(0, 0, 0), gira=0, alto=.16):
    """La caja registradora antigua, de `alto` metros. Su cajón se abre con abre_cajon()."""
    e = trae("CashRegister_01", en, gira, alto)
    e["cajon"] = next(o for o in e.children_recursive if "drawer" in o.name)
    return e


def abre_cajon(e, t0=0, dura=.35, cuanto=.55):
    """El cajón sale de golpe y rebota un poco. cuanto: parte del cajón que asoma (hasta 0,9)."""
    o = e["cajon"]
    y = o.location.y
    for t, u in ((0, 0), (.62, 1), (.80, .955), (1, .985)):
        clave(o, t0 + dura * t, location=(o.location.x, y - .24 * cuanto * u, o.location.z))


def abaco(en=(0, 0, 0), gira=0, filas=6, cuentas=10, ancho=.150, viva=2, semilla=3):
    """Ábaco de madera de 15 × 12 cm con varillas de latón y cuentas torneadas. viva: qué fila va pintada de rojo (None, ninguna). Las cuentas nacen a la derecha; mueve_cuentas() las pasa."""
    p, z = padre("abaco", en, gira), random.Random(semilla)
    t, paso, r, h = .0095, .0172, .0072, .0074
    al = filas * paso + 2 * t + .004
    mad = foto("walnut_veneer", .5, oscuro=.7, satura=.85, brillo=(.3, .5), caja=True)
    q = [bisel(caja("liston", (ancho, .013, t), mad, (0, 0, zz)), .0016, 4) for zz in (.006, al - t + .006)] + [bisel(caja("lado", (t, .0128, al - .0002), mad, (s * (ancho / 2 - t / 2), 0, .0061)), .0016, 4) for s in (-1, 1)]
    q += [bisel(caja("pie", (.013, .044, .0085), mad, (s * (ancho / 2 - .010), 0, 0)), .0022, 4) for s in (-1, 1)]
    q += [torno("perno", [(0, .0014), (.0014, .0012), (.0021, .0004), (.0021, 0)], laton(), (s * (ancho / 2 - t / 2), -.0064, zz + .006 + t / 2), 24, (90, 0, 0)) for s in (-1, 1) for zz in (0, al - t)]
    zs = [.006 + t + .002 + paso * (filas - i - .5) for i in range(filas)]
    q += [torno("varilla", [(.0011, -ancho / 2 + t / 2), (.0011, ancho / 2 - t / 2)], laton("laton", .5), (0, 0, y), 20, (0, 90, 0)) for y in zs]
    pega(p, obj("marco", funde("abaco", q, 35)))
    fino = [(.0013, -h / 2)] + [(max(.0026, r * (1 - abs(2 * u) ** 2.5) ** .62), h * u) for u in np.linspace(-.5, .5, 23)] + [(.0013, h / 2)]
    molde = [torno("cuenta", fino, m, vueltas=40).data for m in (madera(None, "cuenta-madera", .02), madera("#A8402B", "cuenta-roja", .02))]
    for o in [o for o in D.objects if o.data in molde]:
        D.objects.remove(o)
    x1 = ancho / 2 - t
    for f, y in enumerate(zs):
        for c in range(cuentas):
            o = obj(f"cuenta-{f}-{c}", molde[1 if f == viva else 0], None, (x1 - h * (cuentas - c - .5) * 1.004, 0, y), (z.uniform(0, 360), 90, 0))
            o.rotation_mode = "ZYX"  # así la x es el giro sobre la varilla
            o["f"], o["c"] = f, c
            o.parent = p
    p["hueco"] = 2 * x1 - cuentas * h * 1.004
    return p


def mueve_cuentas(p, fila, cuantas, t0=0, dura=.5):
    """Las primeras `cuantas` cuentas de una fila (0 = la de arriba) resbalan de derecha a izquierda, empujándose, y chocan. Devuelve los segundos de los golpes."""
    g = []
    for o in p.children:
        if o.get("f") == fila and o["c"] < cuantas:
            t, l = t0 + o["c"] * dura * .07, o.location.copy()
            a = o.rotation_euler.copy()
            fin = l - Vector((p["hueco"], 0, 0))
            clave(o, t, location=l, rotation_euler=a)
            clave(o, t + dura * .62, location=fin, rotation_euler=(a.x + .5, a.y, a.z))
            clave(o, t + dura * .70, location=fin + Vector((.0012, 0, 0)))
            clave(o, t + dura * .82, location=fin)
            for c in curvas(o.animation_data.action):
                c.keyframe_points[0].interpolation, c.keyframe_points[0].easing = "QUAD", "EASE_IN_OUT"
            g.append(t + dura * .62)
    return g


# ── 9 y 10. papeles: dibujo, clip, ceras, sobres, lacre, cartas y lupa ─
def _mat_imagen(imagen, nombre):
    """Papel de verdad con una imagen encima (se conserva la fibra)."""
    m = papel("#FFFFFF", nombre)
    t = m.node_tree
    i = t.nodes.new("ShaderNodeTexImage")
    i.image = D.images.load(str(DATOS / imagen), check_existing=True)
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs[2], i.inputs[0])
    t.links.new(i.outputs[0], next(n for n in t.nodes if n.type == "HUE_SAT").inputs["Color"])
    return m


def hoja(imagen, ancho, alto, en=(0, 0, 0), gira=0, comba_=.0025, semilla=1):
    """Una hoja de papel con una imagen de piezas/datos impresa, con sus ondas y las esquinas un poco levantadas. Tumbada."""
    z = random.Random(semilla)
    o = _uv_plano("hoja", ancho, alto, _una("hoja-" + imagen, _mat_imagen, imagen))
    a, b, c = z.uniform(0, 6), z.uniform(0, 6), z.uniform(.7, 1.2)
    comba(o.data, lambda x, y: comba_ * (.10 + .9 * (abs(2 * x / ancho) ** 3 * abs(2 * y / alto) ** 2) * c + .10 * math.sin(x / ancho * 5 + a) + .08 * math.sin(y / alto * 6 + b)) + .0002, ancho / 22)
    o.data.shade_smooth()
    o.modifiers.new("canto", "SOLIDIFY").thickness = .00016
    o.location, o.rotation_euler = en, (0, 0, math.radians(gira))
    return o


def clip(en=(0, 0, 0), gira=0, largo=.030, cual="laton", inclina_=0):
    """Un clip de alambre de latón de `largo` metros, tumbado. Para sujetar una hoja, su mitad va por encima del borde."""
    r, l = .0005, largo
    w = l * .24
    arco = lambda cx, cy, rr, a, b, n=12: [(cx + rr * math.cos(math.radians(a + (b - a) * i / n)), cy + rr * math.sin(math.radians(a + (b - a) * i / n)), 0) for i in range(n + 1)]
    a, b, c = w / 2, w * .40, w * .30
    q = [(-a, l * .22, 0)] + arco(0, -l / 2 + a, a, 180, 360) + arco(a - b, l / 2 - b, b, 0, 180) + arco(a - 2 * b + c, -l / 2 + a * 1.5 + c * .4, c, 180, 360) + [(a - 2 * b + 2 * c, l * .20, 0)]
    q = [(x, y, r + (.0007 if 14 < i < 27 else 0)) for i, (x, y, _) in enumerate(q)]
    return alambre("clip", q, r, laton(cual, rugoso=.16, patina=.25), en=en, gira=(inclina_, 0, gira))


def cera(color="#C23B2A", en=(0, 0, 0), gira=0, largo=.07):
    """Una cera de niño, gastada, con su funda de papel. Tumbada."""
    r, l, m = .0043, largo, pinta(color, .42, relieve=.35, grano=900, mancha=.18)
    q = [torno("cera", [(0, 0), (r * .86, 0), (r * .97, .0005), (r, .0012), (r, l - .0125), (r * .97, l - .0120), (r * .52, l - .0016), (r * .38, l - .0004), (0, l)], m, vueltas=48),
         torno("funda", [(r, .0040), (r * 1.05, .0041), (r * 1.05, l - .0170), (r, l - .0169)], pap(color), vueltas=48)]
    q += [torno("raya", [(r * 1.05, a), (r * 1.06, a), (r * 1.06, a + b), (r * 1.05, a + b)], pinta("#241A14", .8), vueltas=48) for a, b in ((.0065, .0012), (.0085, .0004), (l - .0205, .0012), (l - .0218, .0004))]
    o = obj("cera", funde("cera", q, 40), None, (en[0], en[1], en[2] + r * 1.06), (0, 90, gira))
    return o


def dibujo(en=(0, 0, 0), gira=-3, ancho=.14, con_clip=True, de_pie=False):
    """El dibujo de un niño, con ceras: una casa, un árbol y un sol, en una hoja de 14 × 10 cm sujeta con un clip de latón a una cartulina."""
    p, h = padre("dibujo", en, gira), ancho / 1.4
    e = padre("tabla", (0, h / 2 if de_pie else 0, 0))
    q = _plana("cartulina", [redondo(ancho + .010, h + .010, .002)], .0012, pap("#7A6A55"), .0002)
    d = hoja("laton-cera.png", ancho, h, (0, 0, .0013), 0, .0032)
    pega(e, q, d)
    if con_clip:
        pega(e, clip((ancho * .02, h / 2 - .004, .0022), 4, .030))
    if de_pie:
        e.location, e.rotation_euler = (0, 0, h / 2 + .005), (math.radians(78), 0, 0)
    return pega(p, e)


def lacre(r=.0085, en=(0, 0, 0), gira=0, color="#7E1D16", semilla=1):
    """Un sello de lacre: la gota aplastada, con su reborde irregular y una estrella hundida."""
    n = f"lacre-{r}-{color}-{semilla}"
    if not D.meshes.get(n):
        z, nr, ns = random.Random(semilla), 60, 160
        an = np.arange(ns) * 2 * np.pi / ns
        R = r * (1 + sum(z.uniform(.02, .055) * np.sin(k * an + z.uniform(0, 6)) for k in (2, 3, 5, 7)))
        u = np.linspace(.01, 1, nr)[:, None]
        x, y = u * R / r * np.cos(an), u * R / r * np.sin(an)
        q = np.hypot(x, y)
        borde = _sube(.70, .80, q)
        h = .0010 * (1 - borde) + borde * .0023 * np.sqrt(np.clip(1 - ((u - .87) / .135) ** 2, 0, 1)) + .00012 * np.sin(x * 9 + 1) * np.sin(y * 8)
        d = np.maximum(np.clip(_estrella(x, y, 6, .48, .24) / .05, 0, 1), np.exp(-((q - .60) / .022) ** 2))
        h = h + .00055 * d * (1 - borde)
        h[-1] = 0
        V = np.stack([x * r, y * r, h], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(nr - 1), np.arange(ns), indexing="ij")
        j2 = (j + 1) % ns
        C = np.stack([i * ns + j, (i + 1) * ns + j, (i + 1) * ns + j2, i * ns + j2], -1).reshape(-1, 4)
        me = D.meshes.new(n)
        me.from_pydata(V.tolist(), [], C.tolist() + [list(range(ns))])
        me.shade_smooth()
        me.materials.append(_una("lacre" + color, liso, color, .30, relieve=.12, grano=500, mancha=.2, barniz=.35))
    return obj("lacre", D.meshes[n], None, en, (0, 0, gira))


def sobre(en=(0, 0, 0), gira=0, ancho=.105, alto=.072, color="#E2D2AE", con_lacre=True, semilla=1):
    """Un sobre viejo visto por detrás, con sus solapas y su sello de lacre. Tumbado; unos 2 mm de grueso (4 en el sello)."""
    v = semilla % 3
    n = f"sobre-{ancho}-{color}-{v}"
    if not D.meshes.get(n):
        w, h, z, m = ancho / 2, alto / 2, random.Random(v), pap(color)
        red = lambda P, k=.16: [tuple(np.array(a) * (1 - k) + np.array(b) * k) if s == 0 else tuple(np.array(a) * k + np.array(b) * (1 - k)) for a, b in zip(P, P[1:] + P[:1]) for s in (0, 1)]
        q = [_plana("cuerpo", [redondo(ancho, alto, .0012, 4)], .0009, m, .00012)]
        for s in (-1, 1):
            q.append(_plana("lado", [red([(s * w, -h), (s * w, h), (s * w * .10, .001)], .03)][:1], .00022, m, .00006, .0009))
        q.append(_plana("abajo", [red([(-w, -h), (w, -h), (w * .10, h * .16), (-w * .10, h * .16)], .04)], .00024, m, .00006, .00114))
        q.append(_plana("solapa", [red([(w, h), (-w, h), (-w * .10, -h * .20), (w * .10, -h * .20)], .04)], .00026, m, .00006, .00142))
        me = funde(n, q, 30)
        me.name = n
        a = z.uniform(0, 6)
        comba(me, lambda x, y: .0007 * math.sin(x / w * 2.2 + a) + .0005 * math.sin(y / h * 2.6 + a * 2) + .0006, .007)
    o = obj("sobre", D.meshes[n], None, en, (0, 0, gira))
    if con_lacre:
        z = random.Random(semilla)
        s = lacre(.0085, (z.gauss(0, .0008), -alto * .085 + z.gauss(0, .0006), .0021), z.uniform(-20, 20), semilla=1 + semilla % 4)
        s.parent = o
    return o


def carta(en=(0, 0, 0), gira=0, ancho=.10, semilla=1):
    """Una cuartilla escrita a mano, en sepia (no se lee). Tumbada, 10 × 14 cm."""
    return hoja("laton-carta.jpg", ancho, ancho * 1.4, en, gira, .003, semilla)


def correo(n=9, en=(0, 0, 0), reparte=.012, tuerce=16, semilla=2):
    """Un montón de n sobres con lacre y alguna carta entre medias. Devuelve la lista, de abajo arriba (para suelta_en())."""
    z, q, h, cs = random.Random(semilla), [], 0, ("#E2D2AE", "#D3BF97", "#EADFC6", "#C9B48C")
    for i in range(n):
        x, y, g = en[0] + z.gauss(0, reparte), en[1] + z.gauss(0, reparte), z.gauss(0, tuerce)
        if i % 4 == 2:
            q.append(carta((x, y, en[2] + h), g, .092, semilla=i))
            h += .0010
        else:
            q.append(sobre((x, y, en[2] + h), g, color=cs[i % 4], semilla=i + semilla, con_lacre=i > n - 5))
            h += .0024
    return q


def lupa(en=(0, 0, 0), gira=35, largo=.12, alza=.012):
    """La lupa antigua, tumbada con el aro apoyado en lo que mira (`alza`, lo alto de lo que hay debajo)."""
    e = trae("magnifying_glass_01", (0, 0, 0), 0, largo)
    for o in e.children_recursive:  # con un índice de cristal de verdad, a esta distancia la lente lo ve todo del revés
        for i, m in enumerate(o.data.materials if o.type == "MESH" else []):
            if "lense" in m.name:
                o.data.materials[i] = _una("lente", cristal, "#F4F8F4", 0, 1.16)
    p = padre("lupa", en, gira)
    q = padre("lupa-tumbada", (0, 0, .0062 * largo / .12))
    e.location = (0, 0, -largo * .72)
    q.rotation_euler = (math.radians(-90), 0, 0)
    q.location.z += alza
    return pega(p, pega(q, e))


# ── 11. cifras ─────────────────────────────────────────────────────────
def cifra(texto="200", alto=.036, en=(0, 0, 0), gira=0, euro=True, cual="laton", grueso=.007, peana=True, fuente=F + "SuperClarendon.ttc", junta=1.0):
    """La cifra en números de latón macizo, de pie sobre la mesa, con el signo de euro. alto: el de los números. Devuelve su padre."""
    p = padre("cifra", en, gira)
    t = texto + (" €" if euro and "€" not in texto else "")
    r = alto * .012
    c = D.curves.new("cifra", "FONT")
    c.body, c.size, c.space_character, c.space_word, c.align_x = t, alto / .70, junta, .40, "CENTER"
    c.font = D.fonts.load(tipografia(fuente), check_existing=True)
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset, c.resolution_u = grueso / 2 - r, r, 3, -r * .6, 24
    o = obj("cifra", c, laton(cual, rugoso=.21, rayas=1.3))
    o.rotation_euler.x = math.radians(90)
    bpy.context.view_layer.update()
    P = [v[:] for v in o.bound_box]
    x0, x1, y0 = min(v[0] for v in P), max(v[0] for v in P), min(v[1] for v in P)
    q = [o]
    h = 0
    if peana:
        h = alto * .13
        q.append(bisel(caja("peana", (x1 - x0 + alto * .42, grueso * 2.6, h), laton(cual, rugoso=.26), ((x0 + x1) / 2, 0, 0)), alto * .022, 4))
        q.append(bisel(caja("peana2", (x1 - x0 + alto * .56, grueso * 3.3, h * .34), laton(cual, rugoso=.26), ((x0 + x1) / 2, 0, 0)), alto * .014, 3))
    o.location.z = h - y0 - alto * .004
    m = obj("cifra", funde("cifra", q, 28), None, (-(x0 + x1) / 2, 0, 0))
    p["ancho"] = (x1 - x0) + alto * .56
    return pega(p, m)


def ficha(texto="200 €", ancho=.075, alto=.034, en=(0, 0, 0), gira=0, cae=70, cual="laton", fuente=F + "SuperClarendon.ttc", letra=.62):
    """Una tablilla de latón fundido con la cifra en relieve, filete y dos remaches, sobre su caballete. cae=0 la tumba; 70 la echa hacia atrás."""
    p, g, r = padre("ficha", en, gira), .0026, .00035
    q = [_plana("canto", [redondo(ancho + .0012, alto + .0012, alto * .12)], g - .0004, laton(cual), .0004), _plana("chapa", [redondo(ancho, alto, alto * .10)], g, laton("bronce" if cual == "laton" else "negro", rugoso=.40, patina=.7), .0005),
         _plana("filete", [redondo(ancho - .0044, alto - .0044, alto * .07), redondo(ancho - .0062, alto - .0062, alto * .05)], .0008, laton(cual, rugoso=.2), .0002, g - .0002)]
    c = D.curves.new("numeros", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.space_character = texto, alto * letra / .70, "CENTER", "CENTER", 1.05
    c.font = D.fonts.load(tipografia(fuente), check_existing=True)
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset, c.resolution_u = .0006, r, 2, -r * .5, 20
    o = obj("numeros", c, laton(cual, rugoso=.2))
    bpy.context.view_layer.update()
    P = [v[:] for v in o.bound_box]
    o.location = (-(min(v[0] for v in P) + max(v[0] for v in P)) / 2, -(min(v[1] for v in P) + max(v[1] for v in P)) / 2, g + .0006)
    q.append(o)
    q += [torno("remache", [(0, .0010), (.0009, .0009), (.0014, .0005), (.0015, 0)], laton(cual), (s * (ancho / 2 - .0060), 0, g), 28) for s in (-1, 1)]
    m = obj("ficha", funde("ficha", q, 28))
    a = math.radians(cae)
    m.rotation_euler, m.location = (a, 0, 0), (0, 0, alto / 2 * math.sin(a) + .0002)
    pega(p, m)
    if cae:
        b = _plana("pata", [redondo(ancho * .22, alto * .9, .002)], .0010, laton(cual), .0002)
        b.rotation_euler, b.location = (math.radians(180) - a * .92, 0, 0), (0, alto * .34, alto * .42)
        pega(p, b)
    return p


# ── pruebas ────────────────────────────────────────────────────────────
def varias(c, *fs):
    """Varias pruebas en una sola pasada de Blender: a cada función le toca un trozo igual del tiempo. Ahorra cola."""
    s, grupos = bpy.context.scene, []
    for i, f in enumerate(fs):
        antes, ac = set(D.objects), set(D.actions)
        m = type("M", (), dict(dura=c.dura / len(fs), n=c.n // len(fs), palabras=[]))()
        try:
            f(m)
        except Exception:  # que una no estropee a las demás
            print("Error en", f.__name__, traceback.format_exc(), flush=True)
            s.camera = s.camera or camara((0, -.5, .2), (0, 0, 0))
        g = D.collections.new(f.__name__)
        s.collection.children.link(g)
        for o in set(D.objects) - antes:
            for q in list(o.users_collection):
                q.objects.unlink(o)
            g.objects.link(o)
        for a in set(D.actions) - ac:
            for k in curvas(a):
                for p in k.keyframe_points:
                    p.co.x += i * m.n
                    p.handle_left.x += i * m.n
                    p.handle_right.x += i * m.n
        grupos.append((g, s.camera))

    def turno(sc, *_):
        k = min(len(grupos) - 1, max(0, sc.frame_current - 1) // (c.n // len(fs)))
        for i, (g, cam) in enumerate(grupos):
            if g.hide_render != (i != k):
                g.hide_render = i != k
        if sc.camera != grupos[k][1]:
            sc.camera = grupos[k][1]
    bpy.app.handlers.frame_change_pre.append(turno)


def _plato(hacia=(0, 0, .03), luz=1.0, **k):
    plato("cuero", luz, hacia, **k)
    reflejos(hacia)


def prueba_monedas(c):
    """De cerca: las cuatro monedas."""
    _plato((0, 0, .01))
    moneda("grande", (-.014, -.004, 0), 12), moneda("grande", (.016, .012, 0), -30, True)
    moneda("laton", (.013, -.014, 0), 20), moneda("corona", (-.012, .023, 0), 60), moneda("cobre", (-.006, -.026, 0), -20), moneda("laton", (.034, -.002, 0), 80, True)
    pila(7, "grande", (.036, .040, 0)), pila(4, "cobre", (-.036, .010, 0))
    camara((.0, -.27, .21), (0, .004, .002), 85, 4.5, (0, -.002, .002))


def prueba_pared(c):
    """Una pared de pilas que crece moneda a moneda."""
    _plato((0, 0, .02))
    crece(pared((3, 5, 8, 12, 17, 23), en=(0, 0, 0), filas=2, paso=.0255), 0, c.dura * .92)
    camara((.03, -.70, .17), (0, 0, .032), 85, 3.5, (0, -.012, .03))


def prueba_monton(c):
    _plato((0, 0, .015))
    monton(240, t0=0)
    camara((0, -.46, .22), (0, 0, .018), 85, 4, (0, -.04, .01))


def prueba_rueda(c):
    _plato((0, 0, .015))
    rueda_moneda(moneda("grande"), (.01, -.01, 0), -20, .17, 0, c.dura * .95)
    rueda_moneda(moneda("laton"), (.05, .05, 0), -8, .16, 0, c.dura, cae=False)
    camara((0, -.40, .13), (0, 0, .015), 80, 3.5, (0, -.01, .01))


def prueba_balanza(c):
    _plato((0, 0, .09))
    b = balanza()
    p = pila(9, "grande")
    q = moneda("cobre", (0, 0, 0))
    carga(b, "der", p), carga(b, "izq", q)
    inclina(b, 0, 0), inclina(b, .15, 13, c.dura - .3)
    camara((.06, -1.14, .19), (0, 0, .098), 85, 4, (0, -.03, .10))


def prueba_tren(c):
    _plato((0, 0, .08))
    placa(.128, .165, (0, .013, 0))
    rs = tren(TREN, en=(-.0326, .004, .114), metales=("laton", "laton", "plata", "cobre"))
    mueve_tren(rs, 0, c.dura)
    camara((.05, -.62, .13), (0, 0, .092), 85, 4, (0, 0, .09))


def prueba_acopla(c):
    """Tumbadas en el tapete: giran sueltas y se juntan hasta que la primera las mueve a todas."""
    _plato((0, 0, .01))
    acopla(tren([(20, None, 0), (32, 0, 50), (24, 1, 170), (16, 1, -40)], en=(-.012, -.040, .0002), tumbada=True, metales=("laton", "laton", "plata", "cobre")), (c.dura * .35, c.dura * .8), c.dura, separa=.013)
    camara((.02, -.46, .52), (0, 0, .004), 80, 5)


def prueba_bobinas(c):
    _plato((0, 0, .03))
    b = bobina(.062, (-.012, .012, 0), -14, "plata", .8, ladea=6)
    bobina(.052, (.040, .030, 0), 0, "laton", .55, True)
    lata(.062, .013, (.036, -.022, 0), 30), lata(.062, .013, (.034, -.021, .0145), 80, "verde")
    t = np.linspace(0, 1, 60)
    P = camino([(-.012, .002, .0006), (-.040, -.012, .0006), (-.052, -.040, .003), (-.020, -.056, .0006), (.030, -.062, .0006), (.09, -.075, .0006)], 160)
    corre(pelicula(P, ya=True), 0, c.dura, .03)
    camara((0, -.50, .24), (.004, -.006, .020), 80, 4.5, (0, -.03, .02))


def prueba_estanteria(c):
    _plato((0, 0, .15))
    estanteria()
    foco((.1, -1.3, .75), (0, 0, .15), 14, .5, 3600)
    camara((.05, -1.42, .24), (0, 0, .157), 85, 4)


def prueba_paginas(c):
    _plato((0, 0, .05))
    ps = [pagina(i, en=((i % 2 - .5) * .088, (i // 2) * .075 - .01, 0), gira=(4, -5, -3, 4)[i], marco=("tinta", "barro", "salvia", "tinta")[i]) for i in range(4)]
    for i, p in enumerate(ps):
        levanta(p, .1 + .12 * i)
    m = metro((-.075, -.055, .0006), (.055, -.062, .0006))
    mide(m, .3, c.dura * .95)
    camara((.02, -.72, .28), (0, 0, .040), 80, 4, (0, -.02, .05))


def prueba_diapos(c):
    _plato((0, 0, .02), .55)
    mesa_luz(.172, .172)
    suelta_en(diapositivas(9), 0, c.dura * .5)
    camara((.03, -.50, .56), (0, -.004, .016), 80, 5)


def prueba_proyector(c):
    _plato((0, 0, .08), .5)
    e = proyector((-.060, .02, 0), 78)
    gira_bobinas(e, 0, c.dura, 1)
    enciende(e, .1)
    camara((.05, -1.12, .19), (0, 0, .085), 80, 4)


def prueba_lampara(c):
    _plato((.02, 0, .06), .35)
    l = lampara((-.035, .02, 0))
    enchufa(l, .1, .7), enciende(l, .85)
    camara((.05, -1.0, .20), (.024, 0, .070), 80, 4, (.03, -.03, .05))


def prueba_caja(c):
    _plato((0, 0, .07))
    e = caja_registradora()
    abre_cajon(e, .1)
    camara((.10, -.75, .20), (0, -.02, .075), 80, 4)


def prueba_abaco(c):
    _plato((0, 0, .05))
    a = abaco()
    for i, k in enumerate((3, 6, 9, 4, 7, 2)):
        mueve_cuentas(a, i, k, .1 + .15 * i)
    camara((.07, -.70, .13), (0, 0, .058), 80, 4)


def prueba_dibujo(c):
    _plato((0, 0, .0))
    dibujo()
    cera("#C23B2A", (.030, -.072, 0), 12), cera("#E0A72E", (-.045, -.078, 0), -20, .058)
    camara((.02, -.40, .52), (0, -.010, 0), 75, 5)


def prueba_correo(c):
    _plato((0, 0, .01))
    correo(9)
    lupa((.028, -.030, 0), 30, .12, .022)
    camara((.02, -.46, .42), (.004, -.010, .01), 75, 4.5, (0, -.02, .02))


def prueba_cifra(c):
    _plato((0, 0, .03))
    cifra("200", .036, (0, .03, 0))
    ficha("80 €", .056, .026, (-.026, -.030, 0), 6)
    pila(4, "grande", (.034, -.030, 0))
    camara((.02, -.56, .15), (0, 0, .026), 85, 5.6, (0, .02, .03))


def prueba_correo_cae(c):
    """Los sobres caen uno a uno."""
    _plato((0, 0, .01))
    suelta_en(correo(9, tuerce=22), 0, c.dura * .9)
    camara((.02, -.46, .42), (.004, -.010, .01), 75, 4.5, (0, -.02, .02))


def prueba_pantalla(c):
    """El proyector por detrás y la pantalla encendida."""
    _plato((0, 0, .06), .4)
    pantalla(3, .12, (.035, .06, 0), -18)
    e = proyector((-.075, -.045, 0), 128, .11, .15)
    gira_bobinas(e, 0, c.dura, 1)
    camara((.02, -.95, .20), (0, 0, .055), 80, 4, (0, .02, .06))
