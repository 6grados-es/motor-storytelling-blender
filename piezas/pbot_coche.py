"""Coches a tamaño real, sin marca: un compacto de cinco puertas y una furgoneta. El morro mira a +x y la rueda toca z = 0.

  coche(en, gira, cual, color, escala, faros)   padre con "carroceria", "ruedas" (cuatro padres) y "faros" (material)
  rueda(), disco(), muelle(), motor(), asiento()    piezas sueltas de taller, también a tamaño real
"""
import numpy as np

from taller import *
from piezas import pasillos as Ps
from piezas.laton import alambre
from piezas.munecos import padre, pega

TIPOS = dict(
    compacto=dict(ancho=1.78, ejes=(-1.28, 1.28), r=.33, cint=.92, sube=.58, mete=.20,
                  arriba=[(2.10, .30), (2.13, .50), (2.06, .68), (1.86, .80), (1.02, .97), (.34, 1.41), (.05, 1.47), (-.60, 1.49), (-1.45, 1.44), (-1.70, 1.36), (-1.98, 1.00), (-2.08, .84), (-2.12, .55), (-2.06, .28)],
                  lado=[[(-1.62, .99), (-1.42, 1.31), (-.52, 1.37), (-.46, .97)], [(-.36, .97), (-.42, 1.37), (.02, 1.36), (.28, 1.28), (.82, .97)]], luna=((.40, 1.375), (.98, 1.0)), zaga=((-1.76, 1.30), (-1.94, 1.05))),
    furgoneta=dict(ancho=1.94, ejes=(-1.55, 1.62), r=.35, cint=1.15, sube=1.15, mete=.10,
                   arriba=[(2.55, .32), (2.60, .60), (2.52, .92), (2.36, 1.06), (1.98, 1.22), (1.42, 2.08), (1.12, 2.24), (.80, 2.30), (-2.42, 2.30), (-2.56, 2.18), (-2.60, 1.2), (-2.58, .30)],
                   lado=[[(.72, 1.24), (.72, 1.94), (1.24, 1.94), (1.74, 1.24)]], luna=((1.45, 2.02), (1.94, 1.29)), zaga=None))


def _suave(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def _medio(q, x, z):
    """Medio ancho de la carrocería a la altura z y en el punto x: se mete por arriba y hacia los extremos."""
    L = max(p[0] for p in q["arriba"])
    return q["ancho"] / 2 * (1 - q["mete"] * _suave((z - q["cint"]) / q["sube"]) - .035 * _suave((.45 - z) / .3)) * (1 - .13 * np.abs(x / L) ** 5)


def _malla(o):
    bpy.context.view_layer.update()
    g = bpy.context.evaluated_depsgraph_get()
    me = D.meshes.new_from_object(o.evaluated_get(g), depsgraph=g)
    D.objects.remove(o)
    return me


def _xyz(me):
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def _pinta(color):
    return Ps._una("chapa" + color, lambda: liso(color, .34, .0, barniz=.7, mancha=.06, grano=12))


def _negro():
    return Ps._una("goma", lambda: liso("#12100E", .7, relieve=.3, grano=80))


def _luna():
    return Ps._una("luna", lambda: liso("#0B0E11", .06, barniz=1.0))


def _acero(c="#9A958C", r=.30):
    return Ps._una("acero" + c, lambda: liso(c, r, 1.0, mancha=.25, grano=40))


def _cuerpo(cual, color):
    n = f"cuerpo-{cual}-{color}"
    if n in D.meshes:
        return D.meshes[n]
    q = TIPOS[cual]
    c = list(q["arriba"])
    for x in q["ejes"]:  # de atrás hacia delante, por debajo, con los pasos de rueda
        R = q["r"] + .13
        c += [(x + R * math.cos(a), q["r"] + R * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(-20), 18)]
    o = recorte("cuerpo", [c], q["ancho"], None, r=.06)
    o.data.bevel_resolution = 3
    me = _malla(o)
    v = _xyz(me)
    me.vertices.foreach_set("co", np.stack([v[:, 0], v[:, 2], v[:, 1]], 1).ravel())
    o = obj("cuerpo", me)
    m = o.modifiers.new("une", "REMESH")
    m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", .032, True
    m = o.modifiers.new("alisa", "SMOOTH")
    m.iterations = 6
    me = _malla(o)
    v = _xyz(me)
    v[:, 1] *= _medio(q, v[:, 0], v[:, 2]) / (q["ancho"] / 2)
    me.vertices.foreach_set("co", v.ravel())
    me.materials.clear()
    me.materials.append(_pinta(color))
    me.materials.append(_negro())
    me.update()
    k = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("center", k)
    k = k.reshape(-1, 3)
    j = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", j)
    j = j.reshape(-1, 3)
    bajo = (k[:, 2] < .34) | ((j[:, 2] < -.45) & (k[:, 2] < .8))
    for x in q["ejes"]:  # el paso de rueda, por dentro
        bajo |= (np.hypot(k[:, 0] - x, k[:, 2] - q["r"]) < q["r"] + .16) & (np.abs(j[:, 1]) < .6)
    me.polygons.foreach_set("material_index", bajo.astype("i"))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.name = n
    return me


def _cristales(cual):
    n = f"cristales-{cual}"
    if n in D.meshes:
        return D.meshes[n]
    q, V, F = TIPOS[cual], [], []
    for w in q["lado"]:
        cx, cz = np.mean(np.array(w), 0)
        borde = []
        for a, b in zip(w, w[1:] + w[:1]):
            borde += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 9)[:-1]]
        for s in (-1, 1):
            i0, N = len(V), len(borde)
            for k in (0, .4, .75, 1):
                for x, z in borde:
                    X, Z = cx + (x - cx) * k, cz + (z - cz) * k
                    V.append((X, s * (float(_medio(q, X, Z)) + .010), Z))
            for r in range(3):
                for i in range(N):
                    f = (i0 + r * N + i, i0 + r * N + (i + 1) % N, i0 + (r + 1) * N + (i + 1) % N, i0 + (r + 1) * N + i)
                    F.append(f if s < 0 else f[::-1])
    for tira, d in ((q["luna"], 1), (q["zaga"], -1)):
        if not tira:
            continue
        (x0, z0), (x1, z1) = tira
        u = Vector((z0 - z1, 0, x1 - x0) if d > 0 else (z1 - z0, 0, x0 - x1)).normalized()
        i0 = len(V)
        for k in np.linspace(0, 1, 5):
            x, z = x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
            h = float(_medio(q, x, z)) * .88
            V += [(x + u.x * .066 * (1 if u.x * d > 0 else -1), y, z + abs(u.z) * .066) for y in np.linspace(-h, h, 7)]
        for a in range(4):
            for b in range(6):
                F.append((i0 + a * 7 + b, i0 + a * 7 + b + 1, i0 + a * 7 + b + 8, i0 + a * 7 + b + 7))
    me = D.meshes.new(n)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(_luna())
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.name = n
    return me


def _circ(r, x=0, y=0, n=40):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rueda(r=.33, ancho=.21):
    """Una rueda, de pie: su eje es y, su cara buena mira a −y. Centro en el origen."""
    p = padre("rueda")
    n = f"rueda-{r}"
    if n not in D.meshes:
        w = ancho / 2
        s = Ps.Obra()
        s._mete(_bm(torno("t", [(r * .66, -w * .9), (r * .90, -w), (r * .985, -w * .72), (r, -w * .4), (r, w * .4), (r * .985, w * .72), (r * .90, w), (r * .66, w * .9)], None, vueltas=72)), _negro())
        s._mete(_bm(torno("t", [(r * .60, -w * .80), (r * .67, -w * .95), (r * .69, -w * .80), (r * .69, w * .8), (r * .60, w * .8)], None, vueltas=72)), _acero())
        s._mete(_bm(torno("t", [(0, -w * .78), (r * .10, -w * .76), (r * .14, -w * .60), (r * .14, 0), (0, 0)], None, vueltas=40)), _acero())
        ra = []
        for i in range(5):
            a0, a1 = [math.radians(72 * i + d) for d in (13, 59)]
            ra.append([(r * .60 * math.cos(a0 + (a1 - a0) * k / 8), r * .60 * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(9)] + [(r * .17 * math.cos(a), r * .17 * math.sin(a)) for a in (a1 - .15, a0 + .15)])
        s.corta([_circ(r * .66), *ra], .04, _acero(), Matrix.Translation((0, 0, -w * .55)), .008)
        me = s.fin(n)
        me.transform(Matrix.Rotation(math.radians(-90), 4, "X"))
        me.name = n
    pega(p, obj("rueda-malla", D.meshes[n]))
    return p


def _bm(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    me = o.data
    D.objects.remove(o)
    D.meshes.remove(me)
    return b


def disco(r=1.0, lumbre=None):
    """Un disco de freno, tumbado, perforado y con su campana y sus tuercas. Radio r."""
    p, m = padre("disco"), _acero("#8C8780", .27)
    ag = [_circ(r * .035, r * d * math.cos(a), r * d * math.sin(a), 14) for k, d in enumerate((.60, .74, .88)) for a in [2 * math.pi * (i + k / 3) / 18 for i in range(18)]]
    for z in (-.055, .055):
        pega(p, recorte("disco", [_circ(r, n=128), _circ(r * .46, n=64), *ag], r * .05, m, (0, 0, z * r), r=r * .006))
    pega(p, torno("alma", [(r * .5, -r * .04), (r * .955, -r * .04), (r * .955, r * .04), (r * .5, r * .04)], lumbre or _negro(), vueltas=128))
    pega(p, torno("campana", [(r * .15, r * .20), (r * .38, r * .20), (r * .43, r * .17), (r * .46, r * .09), (r * .50, r * .08), (r * .50, -r * .08), (r * .15, -r * .08)], _acero("#5E5A55", .4), vueltas=96))
    pega(p, torno("buje", [(0, r * .28), (r * .11, r * .28), (r * .15, r * .24), (r * .15, 0), (0, 0)], _acero(), vueltas=64))
    for i in range(5):
        a = 2 * math.pi * i / 5
        pega(p, torno("tuerca", [(0, r * .27), (r * .035, r * .27), (r * .045, r * .25), (r * .045, r * .19), (0, r * .19)], _acero("#B9B2A6", .22), (r * .27 * math.cos(a), r * .27 * math.sin(a), 0), 6))
    return p


def muelle(alto=.42, r=.075, vueltas=6, grosor=.011):
    q = [(r * math.cos(2 * math.pi * i / 16), r * math.sin(2 * math.pi * i / 16), alto * i / (16 * vueltas)) for i in range(16 * vueltas + 1)]
    return alambre("muelle", q, grosor, _acero("#6E6A64", .35))


def motor(m):
    """Cuatro cilindros en línea, con los pistones al aire. `m`: el material de lo que arde."""
    p = padre("motor")
    h, a = _acero("#77726A", .45), _acero("#B9B2A6", .25)
    pega(p, caja("bloque", (.36, .70, .34), h, (0, 0, 0), r=.03), caja("carter", (.30, .62, .16), _acero("#4A4640", .5), (0, 0, -.16), r=.04), caja("culata", (.32, .72, .10), a, (0, 0, .34), r=.02))
    q = []
    for i in range(4):
        y = -.255 + .17 * i
        pega(p, torno("camisa", [(.066, 0), (.078, 0), (.078, .10), (.066, .10)], m, (0, y, .43), 40))
        o = torno("piston", [(0, .16), (.058, .16), (.062, .15), (.062, .04), (.056, 0), (0, 0)], a, (0, y, .44), 40)
        pega(p, o)
        q.append(o)
        pega(p, torno("colector", [(.030, 0), (.030, .24), (0, .24)], h, (.17, y, .26), 20, (0, 115, 0)))
    for y, r in ((-.40, .16), (.40, .11)):
        pega(p, torno("polea", [(0, -.03), (r, -.03), (r * .9, 0), (r, .03), (0, .03)], a, (0, y, .10), 48, (90, 0, 0)))
    p["pistones"] = q
    return p


def asiento():
    p, m = padre("asiento"), Ps._una("tapiz", lambda: liso("#3A332B", .85, relieve=.5, grano=120))
    pega(p, caja("cojin", (.50, .50, .16), m, (0, 0, 0), (0, -6, 0), r=.06), caja("respaldo", (.14, .50, .62), m, (-.26, 0, .12), (0, -14, 0), r=.06), caja("cabezal", (.10, .26, .16), m, (-.44, 0, .76), (0, -14, 0), r=.045))
    return p


def coche(en=(0, 0, 0), gira=0, cual="compacto", color="#B8AE9C", escala=1.0, faros=0.0, sin_ruedas=False):
    q, p = TIPOS[cual], padre("coche", en, gira)
    p.scale = (escala,) * 3
    c = padre("carroceria")
    pega(c, obj("cuerpo", _cuerpo(cual, color)), obj("cristales", _cristales(cual)))
    n = "faro" + str(faros)
    luz = D.materials.get(n)
    if not luz:
        luz = liso("#E9E2D2", .15, barniz=1.0, nombre=n)
        b = luz.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FFEBC8"), faros
        luz.cycles.emission_sampling = "NONE"
    L = max(x for x, _ in q["arriba"])
    zf = .70 if cual == "compacto" else .92
    for s in (-1, 1):
        o = caja("faro", (.16, .36, .15), luz, (L - .15, s * q["ancho"] * .355, zf - .10), (0, 0, s * 17), r=.05)
        r = caja("piloto", (.06, .22, .20 if cual == "compacto" else .5), Ps._una("piloto", lambda: liso("#4A1A12", .2, barniz=1.0)), (-L + .05, s * q["ancho"] * .38, .82), r=.02)
        e = caja("espejo", (.12, .20, .13), _pinta(color), (.62 if cual == "compacto" else 1.62, s * (q["ancho"] / 2 + .07), 1.0 if cual == "compacto" else 1.35), r=.04)
        pega(c, o, r, e)
    pega(c, caja("parrilla", (.10, 1.05, .12), _negro(), (L - .06, 0, .44), r=.03), caja("bajos", (L * 1.7, q["ancho"] * .72, .12), _negro(), (0, 0, .20), r=.03))
    pega(p, c)
    p["carroceria"], rs = c, []
    if not sin_ruedas:
        for x in q["ejes"]:
            for s in (-1, 1):
                r = rueda(q["r"])
                r.location, r.rotation_euler.z = (x, s * (q["ancho"] / 2 - .12), q["r"]), 0 if s < 0 else math.pi
                pega(p, r)
                rs.append(r)
    p["ruedas"], p["faros"], p["r"] = rs, luz, q["r"] * escala
    return p
