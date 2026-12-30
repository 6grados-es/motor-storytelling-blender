"""La piscina de juguete: brocal de piedra, azulejo turquesa y escalerilla de latón. Llena de fichas (nivel que baja) o de agua.

De dentro mide 0,16 x 0,24 y tiene 0,040 de hondo; de fuera, 0,204 x 0,284. El brocal queda a z = 0,044 y el fondo a z = 0,004.
"""
from piezas.fichas import *
from piezas.fichas import _chorro, _m, _pon, _quat

A, LA, RA = .16, .24, .026  # dentro: ancho, largo y radio de las esquinas
BROCAL, FONDO, BORDE = .044, .004, .022  # altura del brocal, del fondo, y ancho del brocal


d_ = lambda m=0.0, n=12: redondo(A + 2 * m, LA + 2 * m, RA + m, n)  # el contorno de dentro, `m` metros más afuera


# ── materiales ─────────────────────────────────────────────────────────
def _nodo(N, L, tipo, *ent, **k):
    """Un nodo con sus entradas visibles ya enchufadas o puestas, en orden (None = se deja). Devuelve su primera salida."""
    n = N.new(tipo)
    for q, v in k.items():
        setattr(n, q, v)
    for s, e in zip([s for s in n.inputs if s.enabled], ent):
        if e is not None:
            L.new(e, s) if hasattr(e, "links") else setattr(s, "default_value", e)
    return next(s for s in n.outputs if s.enabled)


def piedra(claro="#E9DFCC", oscuro="#BFB096", nombre="piedra"):
    """Caliza clara cortada a mano: vetas suaves, poros y cada pieza con su tono."""
    m, t, N, L, b = _m(nombre)
    n = lambda *a, **k: _nodo(N, L, *a, **k)
    o, c = N.new("ShaderNodeObjectInfo").outputs["Random"], N.new("ShaderNodeTexCoord").outputs["Object"]
    v = n("ShaderNodeVectorMath", o, (9.1, 3.7, 5.3), c, operation="MULTIPLY_ADD")
    ve = n("ShaderNodeMapping", v, None, (0, 0, .5), (1, 1.7, 1.4))
    veta, grano = n("ShaderNodeTexNoise", ve, 38.0, 9.0, .68), n("ShaderNodeTexNoise", v, 1300.0, 4.0, .75)
    poro = N.new("ShaderNodeTexVoronoi")
    poro.inputs["Scale"].default_value = 520
    L.new(v, poro.inputs["Vector"])
    hay = n("ShaderNodeMapRange", n("ShaderNodeTexNoise", v, 120.0, 3.0), .47, .64, 0.0, .30)
    po = n("ShaderNodeMapRange", n("ShaderNodeMath", hay, poro.outputs["Distance"], operation="SUBTRACT"), 0.0, .10, 0.0, 1.0)
    r = N.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .32, .66
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = rgb(oscuro), rgb(claro)
    L.new(n("ShaderNodeMath", veta, n("ShaderNodeMapRange", grano, .3, .7, -.11, .11)), r.inputs[0])
    h = N.new("ShaderNodeHueSaturation")
    L.new(r.outputs[0], h.inputs["Color"])
    L.new(n("ShaderNodeMath", n("ShaderNodeMapRange", o, 0.0, 1.0, .84, 1.08), n("ShaderNodeMapRange", po, 0.0, 1.0, 1.0, .42), operation="MULTIPLY"), h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .62
    alt = n("ShaderNodeMath", n("ShaderNodeMath", grano, .28, operation="MULTIPLY"), po, operation="SUBTRACT")
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .6, .00035
    L.new(alt, z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def gresite(color="#1789A3", junta="#C9D2C8", lado=.006667, nombre="gresite"):
    """Azulejo de piscina esmaltado: cada pieza con su tono y su inclinación, juntas algo sucias, una cenefa más oscura arriba y, con el nodo «agua» a 1, la red de luz que hace el agua en el fondo."""
    m, t, N, L, b = _m(nombre)
    n = lambda *a, **k: _nodo(N, L, *a, **k)
    uv = N.new("ShaderNodeTexCoord").outputs["UV"]
    cel = n("ShaderNodeVectorMath", uv, (1 / lado, 1 / lado, 1), operation="MULTIPLY")
    pieza = n("ShaderNodeVectorMath", cel, operation="FLOOR")
    wn = N.new("ShaderNodeTexWhiteNoise")
    L.new(pieza, wn.inputs["Vector"])
    azar, azar3 = wn.outputs["Value"], wn.outputs["Color"]
    fr = N.new("ShaderNodeSeparateXYZ")
    L.new(n("ShaderNodeVectorMath", n("ShaderNodeVectorMath", n("ShaderNodeVectorMath", cel, operation="FRACTION"), (.5, .5, .5), operation="SUBTRACT"), operation="ABSOLUTE"), fr.inputs[0])
    borde = n("ShaderNodeMath", fr.outputs[0], fr.outputs[1], 0.0, operation="SMOOTH_MAX")
    N[borde.node.name].inputs[2].default_value = .10
    ondul = n("ShaderNodeTexNoise", uv, 420.0, 2.0)
    borde = n("ShaderNodeMath", borde, n("ShaderNodeMapRange", ondul, .3, .7, -.012, .012))
    pi = n("ShaderNodeMapRange", borde, .452, .482, 1.0, 0.0, interpolation_type="SMOOTHSTEP")  # 1 en la pieza, 0 en la junta
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Color"].default_value = rgb(color)
    L.new(n("ShaderNodeMapRange", azar, 0.0, 1.0, .478, .522), h.inputs["Hue"])
    s3 = N.new("ShaderNodeSeparateColor")
    L.new(azar3, s3.inputs[0])
    z = N.new("ShaderNodeSeparateXYZ")
    L.new(N.new("ShaderNodeTexCoord").outputs["Object"], z.inputs[0])
    cen = n("ShaderNodeMapRange", z.outputs[2], FONDO + 4 * lado - .0001, FONDO + 4 * lado + .0001, 1.0, .42)
    nub = n("ShaderNodeMapRange", n("ShaderNodeTexNoise", uv, 300.0, 4.0), .3, .7, .88, 1.1)
    L.new(n("ShaderNodeMath", n("ShaderNodeMath", n("ShaderNodeMapRange", s3.outputs[1], 0.0, 1.0, .62, 1.30), nub, operation="MULTIPLY"), cen, operation="MULTIPLY"), h.inputs["Value"])
    L.new(n("ShaderNodeMapRange", s3.outputs[2], 0.0, 1.0, .82, 1.05), h.inputs["Saturation"])
    ju = N.new("ShaderNodeHueSaturation")
    ju.inputs["Color"].default_value = rgb(junta)
    L.new(n("ShaderNodeMapRange", n("ShaderNodeTexNoise", uv, 60.0, 6.0), .35, .65, .55, 1.0), ju.inputs["Value"])

    def mezcla(f, a_, b_, modo="MIX"):
        x = N.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", modo
        L.new(f, x.inputs["Factor"]) if hasattr(f, "links") else setattr(x.inputs["Factor"], "default_value", f)
        for e, w in zip([q for q in x.inputs if q.type == "RGBA"], (a_, b_)):
            L.new(w, e)
        return next(q for q in x.outputs if q.type == "RGBA")

    col = mezcla(pi, ju.outputs[0], h.outputs[0])
    # la red de luz del agua
    ag, w = N.new("ShaderNodeValue"), N.new("ShaderNodeValue")
    ag.name, w.name = "agua", "tiempo"
    ag.outputs[0].default_value = 0
    ob = N.new("ShaderNodeTexCoord").outputs["Object"]
    tuerce = n("ShaderNodeVectorMath", n("ShaderNodeVectorMath", N.new("ShaderNodeTexNoise").outputs[1], (.5, .5, .5), operation="SUBTRACT"), (.016, .016, .016), ob, operation="MULTIPLY_ADD")
    rn = next(q for q in N if q.type == "TEX_NOISE" and q.outputs[1].is_linked)
    rn.noise_dimensions, rn.inputs["Scale"].default_value, rn.inputs["Detail"].default_value = "4D", 42, 1
    L.new(ob, rn.inputs["Vector"])
    L.new(w.outputs[0], rn.inputs["W"])
    red = []
    for esc, ve, gr in ((58, 1.0, .20), (88, -.8, .15)):  # dos redes de líneas finas que se cruzan
        vo = N.new("ShaderNodeTexVoronoi")
        vo.voronoi_dimensions, vo.feature = "4D", "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = esc
        L.new(tuerce, vo.inputs["Vector"])
        L.new(n("ShaderNodeMath", w.outputs[0], ve * .8, operation="MULTIPLY"), vo.inputs["W"])
        red.append(n("ShaderNodeMath", n("ShaderNodeMapRange", vo.outputs["Distance"], 0.0, gr, 1.0, 0.0), 2.6, operation="POWER"))
    luz = n("ShaderNodeMath", n("ShaderNodeMath", *red), 1.25, operation="MULTIPLY")
    luz = n("ShaderNodeMix", ag.outputs[0], 1.0, n("ShaderNodeMath", luz, .72))
    vm = n("ShaderNodeVectorMath", col, None, None, None, operation="SCALE")
    vm.node.inputs["Scale"].default_value = 1
    L.new(luz, vm.node.inputs["Scale"])
    L.new(vm, b.inputs["Base Color"])
    L.new(n("ShaderNodeMapRange", pi, 0.0, 1.0, .85, .09), b.inputs["Roughness"])
    # relieve: junta hundida, cojín de cada pieza y una inclinación mínima distinta
    inc = N.new("ShaderNodeSeparateXYZ")
    L.new(cel, inc.inputs[0])
    alt = n("ShaderNodeMath", pi, n("ShaderNodeMath", n("ShaderNodeMath", fr.outputs[0], s3.outputs[0], operation="MULTIPLY"), .5, operation="MULTIPLY"))
    alt = n("ShaderNodeMath", alt, n("ShaderNodeMath", ondul, .25, operation="MULTIPLY"))
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .7, .00035
    L.new(alt, z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def _anima_agua(arbol, vel=.55):
    """El tiempo del agua corre solo: a los 100 s ha avanzado 100 * vel."""
    s = arbol.nodes["tiempo"].outputs[0]
    for f, v in ((1, 0), (3001, 100 * vel)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    for c in curvas(arbol.animation_data.action):
        for p in c.keyframe_points:
            p.interpolation = "LINEAR"


# ── la piscina ─────────────────────────────────────────────────────────
def _malla(nombre, v, f, mat, p, angulo=35):
    me = D.meshes.new(nombre)
    me.from_pydata(v, [], f)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    o = suaviza(obj(nombre, me, mat), angulo)
    o.parent = p
    return o


def _brocal(p, mat, semilla=3):
    """Las veinte piedras del borde: rectas en los lados y una en cada esquina, con su junta y un pelo mal puestas."""
    g = random.Random(semilla)
    perfil = [(-.0008, .0388), (-.0010, .0426), (-.0006, .0435), (.0004, .0440), (.0204, .0440), (.0214, .0435), (.0220, .0424), (.0220, .0388), (.0214, .0382), (0, .0382)]
    # el camino: tramos rectos partidos en piedras y arcos enteros; cada estación es (punto, normal hacia fuera)
    X, Y = A / 2 - RA, LA / 2 - RA
    tramos = []
    for (cx, cy, a0) in ((X, Y, 0), (-X, Y, 90), (-X, -Y, 180), (X, -Y, 270)):
        arco = [math.radians(a0 + 90 * k / 14) for k in range(15)]
        tramos.append([((cx + RA * math.cos(t), cy + RA * math.sin(t)), (math.cos(t), math.sin(t))) for t in arco])
        t = math.radians(a0 + 90)
        ini, nor = Vector((cx + RA * math.cos(t), cy + RA * math.sin(t))), (math.cos(t), math.sin(t))
        largo, n = (2 * X, 3) if a0 % 180 == 0 else (2 * Y, 5)
        dir_ = Vector((-nor[1], nor[0]))
        cortes = [0] + [k / n + g.uniform(-.012, .012) for k in range(1, n)] + [1]
        for a, b in zip(cortes, cortes[1:]):
            tramos.append([(tuple(ini + dir_ * largo * (a + (b - a) * u)), nor) for u in (0, .5, 1)])
    for i, tr in enumerate(tramos):
        n, k = len(perfil), len(tr)
        # recorta un cuarto de milímetro en cada punta: la junta
        q = [Vector(x[0]) for x in tr]
        q[0], q[-1] = q[0] + (q[1] - q[0]).normalized() * .00028, q[-1] + (q[-2] - q[-1]).normalized() * .00028
        cen = sum(q, Vector((0, 0))) / k
        gi, dz = math.radians(g.uniform(-.22, .22)), g.uniform(-.00016, .0001)
        v = []
        for (_, nor), c in zip(tr, q):
            for m, z in perfil:
                x = c + Vector(nor) * m - cen
                v.append((x.x * math.cos(gi) - x.y * math.sin(gi) + cen.x, x.x * math.sin(gi) + x.y * math.cos(gi) + cen.y, z + dz))
        f = [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(k - 1) for a in range(n)] + [tuple(range(n)), tuple(range((k - 1) * n, k * n))]
        bisel(_malla(f"brocal-{i}", v, f, mat, p, 50), .00045, 2)


def escalerilla(p, x=.034, mat=None):
    """Escalerilla de latón en la pared del fondo, a `x` del centro: dos pasamanos curvados y cuatro peldaños."""
    mat, y0 = mat or laton("laton-escalera", gasto=.45, brillo=.2), LA / 2
    os = []
    for s in (-1, 1):
        q = [(.0135, 0), (.0135, .012)] + [(.0045 + .009 * math.cos(math.radians(a)), .012 + .009 * math.sin(math.radians(a))) for a in range(10, 180, 10)] + [(-.0045, .012), (-.0045, -.0385)]
        c = D.curves.new("pasamanos", "CURVE")
        c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", .00115, 5, True
        r = c.splines.new("POLY")
        r.points.add(len(q) - 1)
        for w, (y, z) in zip(r.points, q):
            w.co = (x + s * .0105, y0 + y, BROCAL + z, 1)
        r.use_smooth = True
        os.append(obj("pasamanos", c, mat))
        os.append(torno("garra", [(0, 0), (.0029, 0), (.0029, .0005), (.0025, .0009), (.0014, .0011), (.0012, .0016), (0, .0016)], mat, (x + s * .0105, y0 + .0135, BROCAL), 32))
    for z in (-.0065, -.0150, -.0235, -.0320):
        os.append(caja("peldano", (.0212, .0042, .0009), mat, (x, y0 - .0045, BROCAL + z), r=.0003))
    for o in os:
        o.parent = p
    brilla(*os)
    return os


def piscina(en=(0, 0, 0), gira=0, color="#1789A3", escalera=.034):
    """La piscina vacía. `escalera`: a cuántos metros del centro va la escalerilla (None = sin ella). Devuelve su padre."""
    p = padre("piscina", en, gira)
    pie = piedra()
    caliza = piedra("#CFC2AB", "#A39378", "piedra-cuerpo")
    _malla("cuerpo", *_anillos([(d_(.0192), 0), (d_(.0198), .0006), (d_(.0198), .0384), (d_(0), .0384)]), caliza, p)
    _malla("junta", *_anillos([(d_(.0212), .0383), (d_(.0212), .0431), (d_(0), .0431), (d_(0), .0383)]), liso("#8F8472", .95, relieve=.4, nombre="mortero"), p)
    _brocal(p, pie)
    # el vaso, con sus coordenadas para el azulejo
    c, h = d_(0), .0384
    b = bmesh.new()
    uv = b.loops.layers.uv.new("uv")
    q0, q1 = [[b.verts.new((x, y, z)) for x, y in c] for z in (h, FONDO)]
    per = [0]
    for k in range(len(c)):
        per.append(per[-1] + math.dist(c[k], c[(k + 1) % len(c)]))
    e = round(per[-1] / .006667) * .006667 / per[-1]
    for k in range(len(c)):
        j = (k + 1) % len(c)
        f = b.faces.new((q0[k], q0[j], q1[j], q1[k]))
        for l, u in zip(f.loops, ((per[k] * e, h - FONDO), (per[k + 1] * e, h - FONDO), (per[k + 1] * e, 0), (per[k] * e, 0))):
            l[uv].uv = u
    f = b.faces.new(q1[::-1])
    for l in f.loops:
        l[uv].uv = (l.vert.co.x + 2 * .16, l.vert.co.y + 2 * .24)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    bmesh.ops.reverse_faces(b, faces=b.faces)
    me = D.meshes.new("vaso")
    b.to_mesh(me)
    v = suaviza(obj("vaso", me, gresite(color)), 60)
    v.parent = p
    p["vaso"] = v.name
    if escalera is not None:
        escalerilla(p, escalera)
    return p


# ── geometría para chocar ──────────────────────────────────────────────
def _anillos(q, cierra=False):
    """Une contornos iguales, uno sobre otro: [(contorno, z)…] -> vértices y caras."""
    n = len(q[0][0])
    v = [(x, y, z) for c, z in q for x, y in c]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(q) - 1) for k in range(n)]
    return v, f + ([tuple(range((len(q) - 1) * n, len(q) * n))] if cierra else [])


def _choque():
    """Lo que tocan las fichas: paredes (bajan más allá del fondo), brocal y caída por fuera."""
    v, f = _anillos([(d_(m, 6), z) for m, z in ((0, -.06), (0, .0380), (-.0010, .0386), (-.0010, .0428), (.0004, .0440), (.0204, .0440), (.0220, .0424), (.0220, .0384), (.0198, .0380), (.0198, -.01))])
    return v, f, None


def _choque_escalera(x=.034):
    """Los pasamanos y los peldaños, en cuerpos macizos sencillos."""
    y0, q = LA / 2, []
    for a, b, y, z0, z1 in [(s * .0105 - .0011, s * .0105 + .0011, y, z0, z1) for s in (-1, 1) for y, z0, z1 in (((-.0056, -.0034), -.045, .017), ((.0124, .0146), -.002, .017), ((-.0056, .0146), .016, .022))] + [(-.0106, .0106, (-.0066, -.0024), z, z + .0009) for z in (-.0065, -.0150, -.0235, -.0320)]:
        v = [(x + i, y0 + j, BROCAL + k) for k in (z0, z1) for i, j in ((a, y[0]), (b, y[0]), (b, y[1]), (a, y[1]))]
        q.append((v, suelo()[1], None, "CONVEX_HULL"))
    return q


def _suelo_falso(mueve):
    v, f, _, forma = suelo(0, .5)
    return (np.array(v) * (.2, .3, 1)).tolist(), f, mueve, forma


def simula_vaciado(paso, N_=1500, q0=36, q1=236):
    """La piscina rebosa y el suelo falso va bajando, ladeándose un poco, hasta pasar por debajo del azulejo.
    Paso 1: se ve qué fichas quedan arriba al final. Paso 2: esas chocan con el azulejo y se quedan; las demás se van con el suelo falso."""
    z0, z1 = BROCAL - .0036, FONDO - .0110

    def suelo_f(f):
        u = min(1, max(0, (f - q0) / (q1 - q0)))
        k = min(1, u * 6) * min(1, (1 - u) * 5)
        return (0, 0, z0 + (z1 - z0) * u), (.03 * math.sin(u * 9) * k, .026 * math.sin(u * 13 + 1) * k, 0)

    # el montón, más cuarenta y tantas que caen en el brocal y por fuera
    g = np.random.default_rng(6)
    P0, Q0 = al_azar(N_, (0, 0, BROCAL + .002), (.138, .218), 4)
    b = np.array(d_(.010))[g.permutation(len(d_()))[:46]] * (1 + g.uniform(-.02, .20, (46, 1)))
    P0 = np.concatenate([P0, np.c_[b, BROCAL + g.uniform(.006, .03, 46)]])
    Q0 = np.concatenate([Q0, _quat([("z", g.uniform(0, 6.28, 46)), ("x", g.normal(0, .5, 46))])])
    N_ = len(P0)
    esc = _choque_escalera()
    fijos = [_choque(), _suelo_falso(suelo_f), suelo(0), *esc, suelo(FONDO, .11)]
    quedan = set(np.load(DATOS / "piscina-quedan.npy").tolist()) if paso == 2 else set()
    grupos = [{0, 1} if i in quedan else {0} for i in range(N_)], [{0}, {0}, {0}] + [{0}] * len(esc) + [{1}]
    P, Q = simula(P0, Q0, fijos, q1 + 10, lambda f: 10 if f < q0 else 4, grupos=grupos, vueltas=8)
    if paso == 1:
        dentro = (np.abs(P[-1, :, 0]) < A / 2 - .004) & (np.abs(P[-1, :, 1]) < LA / 2 - .004) & (P[-1, :, 2] < .03)
        alto = np.argsort(-(P[q1 - 30, :, 2] + np.random.default_rng(2).normal(0, .0015, N_)) + 1e3 * ~dentro)
        np.save(DATOS / "piscina-quedan.npy", alto[:80])
    P, Q = P[q0:], Q[q0:]
    # la altura a la que se ve la superficie en cada fotograma, de 1 (rebosa) a 0
    rej = np.full((len(P), 14, 20), FONDO)
    ix, iy = ((P[..., 0] / A + .5) * 14).astype(int), ((P[..., 1] / LA + .5) * 20).astype(int)
    ok = (ix >= 0) & (ix < 14) & (iy >= 0) & (iy < 20)
    np.maximum.at(rej, (np.nonzero(ok)[0], ix[ok], iy[ok]), P[ok][:, 2])
    alt = np.median(rej.reshape(len(P), -1), 1)
    nivel = np.minimum.accumulate((alt - FONDO) / (alt[0] - FONDO))
    # debajo, la misma capa girada media vuelta y un poco más honda: tapa los huecos sin simular más
    d = (np.abs(P[..., 0]).max(0) < A / 2) & (np.abs(P[..., 1]).max(0) < LA / 2 - .012) & ~np.isin(np.arange(N_), list(quedan))
    q = Q[:, d]
    P = np.concatenate([P, P[:, d] * (-1, -1, 1) - (0, 0, .0036)], 1)
    Q = np.concatenate([Q, np.stack([-q[..., 3], -q[..., 2], q[..., 1], q[..., 0]], -1)], 1)
    k = slice(None, None, 2)
    guarda("piscina-vaciado", P[k], Q[k], nivel=np.maximum(nivel, 0)[k])


def simula_caida_piscina(c, n=360, F=105):
    """Un chorro que cae dentro de la piscina casi vacía, con las fichas que quedaban en el fondo."""
    P, Q, _ = lee("piscina-vaciado", slice(-1, None))
    ok = (P[0, :, 2] > FONDO) & (P[0, :, 2] < BROCAL + .02) & (np.abs(P[0, :, 0]) < A / 2) & (np.abs(P[0, :, 1]) < LA / 2)
    P1, Q1 = P[0, ok], Q[0, ok]
    P0, Q0, k, w = _chorro(n, .20, 1.6, .013)
    m = len(P1)
    P, Q = simula(np.concatenate([P1, P0 + (.0, .02, 0)]), np.concatenate([Q1, Q0]), [_choque(), suelo(FONDO, .14), suelo(0), *_choque_escalera()], F, 16,
                  suelta=np.r_[np.zeros(m, int), k], rueda=np.r_[np.zeros(m), w], bote=.22, roce=.4)
    guarda("caida-piscina", P[2:], Q[2:])


NIVELES = {"rebosa": 1.0, "3/4": .75, "1/3": .33, "casi vacia": 0.0}


def llena(p, nivel="rebosa", mueve=False):
    """Las fichas dentro de la piscina `p`, a un `nivel`: "rebosa", "3/4", "1/3", "casi vacia" o un número de 1 a 0. Con mueve=True, el nivel se anima con `baja()`."""
    z = np.load(DATOS / "piscina-vaciado.npz")["nivel"]
    n = NIVELES.get(nivel, nivel)
    i = len(z) - 1 if n <= 0 else float(np.interp(-n, -z, np.arange(len(z))))
    P, Q, _ = lee("piscina-vaciado", slice(None) if mueve else slice(round(i), round(i) + 1))
    o = monton("fichas-piscina", P, Q)
    o.parent = p
    if mueve:
        o["niveles"] = z.tolist()
        o.modifiers["fichas"].node_group.nodes["fotograma"].outputs[0].default_value = i
    return o


def baja(o, t, nivel):
    """Marca el nivel de las fichas en el segundo `t`; entre dos marcas baja (o sube) con arranque y frenada: baja(f, 0.3, 1), baja(f, 1.2, .75)."""
    z, n = np.array(o["niveles"]), NIVELES.get(nivel, nivel)
    _pon(o, "fotograma", t, len(z) - 1 if n <= 0 else float(np.interp(-n, -z, np.arange(len(z)))), "BEZIER")
    return o


# ── agua ───────────────────────────────────────────────────────────────
def agua(p, nivel=1.0, onda=1.0):
    """Agua de verdad en la piscina `p`, con ondas suaves que se mueven solas y la red de luz en el fondo. `nivel` de 0 a 1; se baja animando su altura con `marea()`."""
    m, t, N, L, b = _m("agua")
    n = lambda *a, **k: _nodo(N, L, *a, **k)
    b.inputs["Base Color"].default_value = rgb("#D3F1F2")
    b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value, b.inputs["Transmission Weight"].default_value = .0, 1.33, 1
    w = N.new("ShaderNodeValue")
    w.name = "tiempo"
    ob, al = N.new("ShaderNodeTexCoord").outputs["Object"], []
    for esc, k, ve in ((26, 1.0, 1.0), (70, .30, 1.7), (190, .05, 2.6)):
        r = N.new("ShaderNodeTexNoise")
        r.noise_dimensions = "4D"
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = esc, .5
        L.new(ob, r.inputs["Vector"])
        L.new(n("ShaderNodeMath", w.outputs[0], ve, operation="MULTIPLY"), r.inputs["W"])
        al.append(n("ShaderNodeMath", r.outputs[0], k, operation="MULTIPLY"))
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = 1, .0042 * onda
    L.new(n("ShaderNodeMath", n("ShaderNodeMath", al[0], al[1]), al[2]), z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    # la luz atraviesa el agua sin hacer sombra negra
    tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    tr.inputs[0].default_value = (.80, .95, .96, 1)
    L.new(N.new("ShaderNodeLightPath").outputs["Is Shadow Ray"], mx.inputs[0])
    L.new(b.outputs[0], mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    _anima_agua(t)
    c = d_(.0002)
    me = D.meshes.new("agua")
    me.from_pydata([(x, y, 0) for x, y in c], [], [tuple(range(len(c)))])
    o = obj("agua", me, m, (0, 0, _alto(nivel)))
    o.parent = p
    brilla(o)
    v = D.objects[p["vaso"]].active_material.node_tree
    v.nodes["agua"].outputs[0].default_value = 1
    _anima_agua(v)
    return o


def _alto(nivel):
    return FONDO + .001 + nivel * (BROCAL - .0075 - FONDO - .001)


def marea(o, t, nivel):
    """Marca el nivel del agua (0 a 1) en el segundo `t`."""
    clave(o, t, location=(0, 0, _alto(nivel)))
    return o


# ── pruebas ────────────────────────────────────────────────────────────
def _plano(f=5.6, hacia=(.004, -.004, .024)):
    plato("nogal", hacia=(0, 0, .03))
    brillos((0, 0, .04))
    return camara((.07, -.56, .47), hacia, 62, f, (0, -.05, .04))


def simula_1(c):
    simula_vaciado(1)
    prueba_llena(c)


def simula_2(c):
    simula_vaciado(2)
    prueba_llena(c)


def prueba_vacia(c):
    piscina()
    _plano()


def prueba_agua(c):
    p = piscina()
    a = agua(p)
    marea(a, 0, 1), marea(a, c.dura * .5, 1), marea(a, c.dura, .35)
    _plano()


def prueba_llena(c):
    """El vaciado entero: de rebosar a casi vacía."""
    f = llena(piscina(), 1, mueve=True)
    baja(f, 0, 1), baja(f, c.dura - 1 / 30, 0)
    _plano()
