"""Una excavadora de juguete de metal, de coleccionista: amarilla, negra y gris, con la pintura saltada en los cantos.

Mide 0,22 de largo con el brazo recogido, 0,10 de ancho y 0,11 de alto (la cabina). Con gira=0 el brazo mira a la derecha (+x) y la cabina
queda al fondo; con gira=180 mira a la izquierda y la cabina queda delante. Se mueve ella entera por el padre que se devuelve, y el brazo con
`postura` (ángulos) o con `alcanza` (dile dónde van los dientes y calcula los ángulos). Los cilindros se estiran solos en todos los fotogramas.

    exc = excavadora(en=(-.12, .05, 0), gira=0)
    postura(exc, 0, **alcanza(exc, (.06, .05, .08), ataque=-80))      # en el segundo 0, los dientes a 8 cm de la mesa
    postura(exc, 1.2, **alcanza(exc, (.06, .05, .002), ataque=-100))  # en 1,2 s, tocando la mesa

Aquí dentro todo se dibuja en milímetros: x hacia delante, y a la izquierda de la máquina, z arriba.
"""
import taller
from taller import *

mm = .001
AMARILLO = "#E4AC14"
# el esqueleto (mm): pie de la pluma en la torre, largo de la pluma, largo del balancín, punta de los dientes desde el pasador del cazo
TORRE_Z, PIE, PLUMA, BALANCIN, DIENTE = 34, (22, 22), 118, 74, (40.6, 39.7)
# el centro del hueco del cazo, y los grados que gira para que su z salga por la boca
FONDO, BOCA = (9, 24), 116.6
# el varillaje del cazo: pivote de la biela en el balancín, biela, empujador, pasador en el cazo
R_BIELA, BIELA, EMPUJA, Q_CAZO = (60, 2), 16, 18, (-6.3, 9.0)
TOPES = dict(pluma=(-20, 75), balancin=(25, 150), cazo=(-30, 160))


# ── materiales ─────────────────────────────────────────────────────────
def esmalte(color, nombre, gasta=.5, rugoso=.3, barniz=.5, desnudo=0.0, grano=0.0, rayas=.5, sucio=.5, debajo="#8F8B84"):
    """Pintura sobre metal: salta en los cantos (`gasta`), se raya (`rayas`) y coge mugre en los rincones (`sucio`). `desnudo` (0 a 1): cuánto
    metal se ve también en el llano. `grano`: hierro fundido. Dónde hay canto y dónde rincón lo dice la malla (atributo «canto»: 1 y −1), no
    un nodo de oclusión: esos nodos hacen que Metal compile varios minutos."""
    if nombre in D.materials:
        return D.materials[nombre]
    m, t, N, L, b = taller._nuevo(nombre)

    def op(que, a, c=None, d=None):
        n = N.new("ShaderNodeMath")
        n.operation = que
        for k, v in enumerate((a, c, d)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                L.new(v, n.inputs[k])
        return n.outputs[0]

    def paso(v, a, z):
        n = N.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, z
        L.new(v, n.inputs["Value"])
        return n.outputs[0]

    def ruido(esc, det=4, asp=.55, estira=None):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = esc, det, asp
        v = co
        if estira:
            q = N.new("ShaderNodeMapping")
            q.inputs["Scale"].default_value, q.inputs["Rotation"].default_value = estira, (.12, .3, .1)
            L.new(co, q.inputs[0])
            v = q.outputs[0]
        L.new(v, n.inputs["Vector"])
        return n.outputs[0]

    def mezcla(f, a, z):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        L.new(f, n.inputs["Factor"])
        for s, v in zip([s for s in n.inputs if s.type == "RGBA"], (a, z)):
            if isinstance(v, tuple):
                s.default_value = v
            else:
                L.new(v, s)
        return next(s for s in n.outputs if s.type == "RGBA")

    c = N.new("ShaderNodeTexCoord")
    i = N.new("ShaderNodeObjectInfo")
    s = N.new("ShaderNodeVectorMath")          # cada pieza, con sus propios golpes
    s.operation = "ADD"
    L.new(c.outputs["Object"], s.inputs[0])
    L.new(i.outputs["Random"], s.inputs[1])
    co = s.outputs[0]
    fino, medio, ancho = ruido(900, 8, .7), ruido(260, 4), ruido(45, 3)
    q = N.new("ShaderNodeAttribute")
    q.attribute_name = "canto"
    canto, rincon = op("POWER", op("MAXIMUM", q.outputs["Fac"], 0), 1.15), op("MAXIMUM", op("MULTIPLY", q.outputs["Fac"], -1), 0)
    # cuánto metal asoma: el canto manda, el ruido lo rompe
    v = op("ADD", op("MULTIPLY", canto, .95), op("MULTIPLY", op("SUBTRACT", fino, .5), 1.1))
    v = op("ADD", v, op("MULTIPLY", op("SUBTRACT", medio, .5), 1.7))
    v = op("ADD", v, op("MULTIPLY", op("SUBTRACT", ancho, .5), .7))
    v = op("ADD", v, desnudo - .9 + .5 * gasta)
    raya = op("MULTIPLY", paso(ruido(1, 2, .5, (30, 2600, 2600)), .66 - .04 * rayas, .70 - .04 * rayas), paso(ancho, .58 - .1 * rayas, .72))
    metal = op("MAXIMUM", paso(v, 0, .05), op("MULTIPLY", raya, min(1, rayas)))
    orla = paso(v, -.09, 0)
    # color: pintura con aguas, la imprimación en la orla, el metal, y mugre en los rincones
    base = rgb(color)
    pinta = mezcla(paso(ancho, .3, .7), tuple(x * .86 for x in base[:3]) + (1,), tuple(min(1, x * 1.06) for x in base[:3]) + (1,))
    col = mezcla(op("MULTIPLY", orla, .55), pinta, tuple(x * .3 for x in base[:3]) + (1,))
    col = mezcla(metal, col, mezcla(fino, tuple(x * .55 for x in rgb(debajo)[:3]) + (1,), rgb(debajo)))
    velo = op("ADD", op("MULTIPLY", ancho, .7), op("MULTIPLY", medio, .5))
    mugre = op("MULTIPLY", paso(op("ADD", op("MULTIPLY", rincon, .55), velo), .70 - .08 * sucio, 1.25), min(1, sucio * 1.4))
    L.new(mezcla(mugre, col, rgb("#2B2118")), b.inputs["Base Color"])
    L.new(op("MULTIPLY", metal, op("SUBTRACT", 1, mugre)), b.inputs["Metallic"])
    r = op("ADD", rugoso - .08, op("MULTIPLY", medio, .16))
    r = op("ADD", r, op("MULTIPLY", metal, max(0, .42 - rugoso)))
    L.new(op("ADD", r, op("MULTIPLY", mugre, .5)), b.inputs["Roughness"])
    L.new(op("MULTIPLY", op("SUBTRACT", 1, op("MAXIMUM", metal, mugre)), barniz), b.inputs["Coat Weight"])
    b.inputs["Coat Roughness"].default_value = .12
    # relieve: piel de naranja muy leve (o fundición) y el escalón de la pintura
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .06 + .5 * grano, .00025
    L.new(ruido(1300, 3) if grano else medio, z.inputs["Height"])
    y = N.new("ShaderNodeBump")
    y.invert = True
    y.inputs["Strength"].default_value, y.inputs["Distance"].default_value = .7, .00012
    L.new(metal, y.inputs["Height"])
    L.new(z.outputs[0], y.inputs["Normal"])
    L.new(y.outputs[0], b.inputs["Normal"])
    return m


def _mats(color=AMARILLO):
    """La paleta de la máquina."""
    y = lambda n, f: D.materials.get(n) or f()
    return dict(
        ama=esmalte(color, "exc-amarillo" + color, .38),
        cazo=esmalte(color, "exc-amarillo-cazo" + color, .75, rugoso=.36, barniz=.3, rayas=1),
        dentro=esmalte(color, "exc-cazo-dentro" + color, .8, rugoso=.4, barniz=.1, desnudo=.45, rayas=1),
        negro=esmalte("#1D1E20", "exc-negro", .22, rugoso=.42, barniz=.15, rayas=.2),
        gris=esmalte("#3A3D41", "exc-gris", .35, rugoso=.46, barniz=.1, grano=.6, rayas=.2),
        hierro=esmalte("#2C2A28", "exc-hierro", .9, rugoso=.5, barniz=0, desnudo=.12, grano=.5, rayas=.6, debajo="#A09A90"),
        acero=esmalte("#4A4641", "exc-acero", 1, rugoso=.45, barniz=0, desnudo=.4, rayas=1, debajo="#B9B4AB"),
        cromo=y("exc-cromo", lambda: liso("#D4D5D6", .13, 1, nombre="exc-cromo")),
        goma=y("exc-goma", lambda: liso("#121212", .6, relieve=.15, nombre="exc-goma")),
        asiento=y("exc-asiento", lambda: liso("#1B1715", .55, relieve=.35, grano=1600, nombre="exc-asiento")),
        vidrio=y("exc-vidrio", lambda: cristal("#DCE8E4", 0, 1.45, "exc-vidrio")),
        rojo=y("exc-rojo", lambda: liso("#8E1410", .2, barniz=1, nombre="exc-rojo")),
        ambar=y("exc-ambar", lambda: liso("#D9660A", .15, barniz=1, nombre="exc-ambar")),
        faro=y("exc-faro", lambda: liso("#E9E4D6", .12, .2, barniz=1, nombre="exc-faro")))


# ── dibujar en milímetros ──────────────────────────────────────────────
def _red(pts, n=6, cerrado=True):
    """Un contorno con las esquinas redondeadas: pts = (x, y) o (x, y, radio)."""
    s, N = [], len(pts)
    for i, p in enumerate(pts):
        c = Vector(p[:2])
        if len(p) < 3 or not p[2] or (not cerrado and i in (0, N - 1)):
            s.append(c)
            continue
        a, b = Vector(pts[i - 1][:2]) - c, Vector(pts[(i + 1) % N][:2]) - c
        la, lb = a.length, b.length
        a, b = a / la, b / lb
        g = math.acos(max(-1, min(1, a.dot(b)))) / 2
        d = min(p[2] / math.tan(g), la * .49, lb * .49)
        r = d * math.tan(g)
        o = c + (a + b).normalized() * (r / math.sin(g))
        u, v = c + a * d - o, c + b * d - o
        w = math.atan2(u.x * v.y - u.y * v.x, u.dot(v))
        for k in range(n + 1):
            q = w * k / n
            s.append(o + Vector((u.x * math.cos(q) - u.y * math.sin(q), u.x * math.sin(q) + u.y * math.cos(q))))
    return s


def _vira(a, p, b):
    """Cuánto gira el contorno en p, en grados: + en un canto que sobresale, − en un rincón."""
    u, v = p - a, b - p
    return math.degrees(math.atan2(u.x * v.y - u.y * v.x, u.dot(v)))


def _cantos(c, ro, cerrado=True):
    """Añade puntos a ro mm de cada esquina viva, para que el desgaste se quede en el canto. Devuelve los puntos y su «canto» (1, 0 o −1)."""
    s, v, n = [], [], len(c)
    for i, p in enumerate(c):
        if not cerrado and i in (0, n - 1):
            s.append(p), v.append(0)
            continue
        a, b = c[i - 1], c[(i + 1) % n]
        g = _vira(a, p, b)
        if abs(g) < 28:
            s.append(p), v.append(0)
            continue
        x = 1 if g > 0 else -1
        for o in (a, None, b):
            if o is None:
                s.append(p), v.append(x)
            elif (o - p).length > ro * 1.2:
                s.append(p + (o - p) * min(ro / (o - p).length, .4)), v.append(0)
    return s, v


def _mete(pts, d, cerrado=True):
    """El mismo contorno, desplazado d mm hacia su izquierda (hacia dentro si va en sentido antihorario)."""
    s, n = [], len(pts)
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or cerrado else p
        b = pts[(i + 1) % n] if i < n - 1 or cerrado else p
        u, v = (p - a), (b - p)
        u = u.normalized() if u.length > 1e-6 else v.normalized()
        v = v.normalized() if v.length > 1e-6 else u
        m = Vector((-(u.y + v.y), u.x + v.x))
        m = m.normalized() if m.length > 1e-6 else Vector((-u.y, u.x))
        s.append(p + m * d / max(.5, m.dot(Vector((-u.y, u.x)))))
    return s


def _anti(pts):
    """En sentido antihorario."""
    return pts if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]


def _lejos(q, cs):
    """La distancia de cada punto de q al contorno más cercano (para que el cerco del desgaste no se cruce)."""
    import numpy as np
    A = np.array([tuple(a) for c in cs for a in c])
    B = np.array([tuple(a) for c in cs for a in c[1:] + c[:1]])
    P = np.array([tuple(a) for a in q])[:, None]
    d = B - A
    t = np.clip(((P - A) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(P - (A + d * t[..., None]), axis=-1).min()


def _lamina(p, n, contornos, a, b, mat, pone, r=.4, ro=1.4, sucio=False, mat2=None, pela=None):
    """El corazón de casi todas las piezas: un contorno (el primero) con sus huecos (los demás), con grueso de a a b, bisel r y un cerco de ro mm
    por dentro de cada canto, donde salta la pintura (o, con `sucio`, donde se queda la mugre). `pela`: f(centro, normal) → las caras con mat2."""
    cs = [_anti(contornos[0])] + [_anti(c)[::-1] for c in contornos[1:]]
    alto = abs(b - a)
    rz = min(ro, alto * .35)
    cv = [_cantos(c, ro) for c in cs]
    cs = [c for c, _ in cv]
    filas = [(a, 1), (a + rz, 0), (b - rz, 0), (b, 1)] if alto > .8 else [(a, 1), (b, 1)]
    for rc in (ro, ro * .6, ro * .35, 0):
        den = [_mete(c, rc) for c in cs] if rc else None
        if den and all(_lejos(d, cs) > rc * .85 for d in den) and all((d[k] - d[k - 1]).dot(c[k] - c[k - 1]) > 0 for d, c in zip(den, cs) for k in range(len(c)) if (c[k] - c[k - 1]).length > 1e-4):
            break
    m = bmesh.new()
    va = m.verts.layers.float.new("canto")

    def nuevo(q, w, v):
        x = m.verts.new(Vector(pone(q, w)) * mm)
        x[va] = v
        return x
    tapas = [[], []]
    for c, (_, vals), d in zip(cs, cv, den or cs):
        k = len(c)
        F = [[nuevo(q, w, (1 if v >= 0 else 0) if e else v) for q, v in zip(c, vals)] for w, e in filas]
        for f, g in zip(F, F[1:]):
            for i in range(k):
                m.faces.new((f[i], f[(i + 1) % k], g[(i + 1) % k], g[i]))
        for t, f, w in ((tapas[0], F[0], a), (tapas[1], F[-1], b)):
            if den:
                e = [nuevo(q, w, 0) for q in d]
                for i in range(k):
                    m.faces.new((f[i], f[(i + 1) % k], e[(i + 1) % k], e[i]))
                f = e
            t.append(f)
    for t in tapas:
        if len(t) == 1:
            m.faces.new(t[0])
        else:
            m.edges.ensure_lookup_table()
            ed = [m.edges.get((f[i], f[(i + 1) % len(f)])) for f in t for i in range(len(f))]
            bmesh.ops.triangle_fill(m, use_beauty=True, edges=ed)
    if sucio:
        for x in m.verts:
            x[va] = -abs(x[va])
    bmesh.ops.recalc_face_normals(m, faces=m.faces)
    if pela:
        for f in m.faces:
            f.material_index = int(bool(pela(f.calc_center_median() / mm, f.normal)))
    return _malla(p, n, m, mat, min(r, .8 * min(rz, rc or ro * .3)) if r else 0, mat2)


PONE = dict(y=lambda q, w: (q[0], w, q[1]), z=lambda q, w: (q[0], q[1], w), x=lambda q, w: (w, q[0], q[1]))


def _extrude(p, n, pts, a, b, mat, eje="y", r=.4, hueco=None, **k):
    """Una chapa: el contorno `pts` (mm), de a a b a lo largo de `eje`, con bisel r y, si se quiere, un `hueco`."""
    return _lamina(p, n, [pts, hueco] if hueco else [pts], a, b, mat, PONE[eje], r, **k)


def _malla(p, n, m, mat, r, mat2=None):
    for f in m.faces:
        f.smooth = True
    me = D.meshes.new("exc-" + n)
    m.to_mesh(me)
    m.free()
    o = obj("exc-" + n, me, mat)
    if mat2:
        me.materials.append(mat2)
    if r:
        bisel(o, r * mm, 3)
        o.modifiers[0].use_clamp_overlap, o.modifiers[0].harden_normals = False, True
    else:
        me.set_sharp_from_angle(angle=math.radians(35))
    o.parent = p
    return o


def _bloque(p, n, x, y, z, mat, r=.6, r2=None, gira=None):
    """Una caja entre x=(a, b), y=(a, b), z=(a, b), con los cantos de arriba y de lado redondeados."""
    q = r2 or r
    o = _extrude(p, n, _red([(x[0], y[0], q), (x[1], y[0], q), (x[1], y[1], q), (x[0], y[1], q)], 5), z[0], z[1], mat, "z", r)
    if gira:
        o.rotation_euler = [math.radians(g) for g in gira]
    return o


def _torno(p, n, perfil, mat, en=(0, 0, 0), eje="y", vueltas=48, r=.3):
    """Una pieza torneada, perfil (radio, altura) en mm, con su eje a lo largo de y, z o x, y los cantos matados con radio r."""
    c = [Vector(q) for q in perfil]
    c = [q for i, q in enumerate(c) if not i or (q - c[i - 1]).length > 1e-4]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(c, c[1:] + c[:1])) < 0:
        c = c[::-1]
    pts, val = [], []
    for i, q in enumerate(c):
        if i in (0, len(c) - 1) or abs(_vira(c[i - 1], q, c[i + 1])) < 25:
            pts.append(q), val.append(0)
            continue
        a, b = c[i - 1], c[i + 1]
        x = 1 if _vira(a, q, b) > 0 else -1
        e = _red([a, (*q, r), b], 3, False)[1:-1]
        for o, z in ((a, e[0]), (None, None), (b, e[-1])):
            if o is None:
                pts += e
                val += [x] * len(e)
            elif (o - z).length > 1.3:
                pts.append(z + (o - z) * min(.9 / (o - z).length, .4)), val.append(0)
    if val[0] == 0 and pts[0].x < 1e-6 and len(val) > 1 and val[1] == 1:
        val[0] = .4
    m = bmesh.new()
    va = m.verts.layers.float.new("canto")
    an = []
    for q, v in zip(pts, val):
        k = vueltas if q.x > 1e-5 else 1
        an.append([m.verts.new((q.x * mm * math.cos(2 * math.pi * i / vueltas), q.x * mm * math.sin(2 * math.pi * i / vueltas), q.y * mm)) for i in range(k)])
        for w in an[-1]:
            w[va] = v
    for f, g in zip(an, an[1:]):
        for i in range(vueltas):
            j = (i + 1) % vueltas
            v = list(dict.fromkeys((f[i % len(f)], f[j % len(f)], g[j % len(g)], g[i % len(g)])))
            if len(v) > 2:
                m.faces.new(v)
    bmesh.ops.recalc_face_normals(m, faces=m.faces)
    o = _malla(p, n, m, mat, 0)
    o.location, o.rotation_euler = Vector(en) * mm, [math.radians(g) for g in dict(y=(90, 0, 0), z=(0, 0, 0), x=(0, 90, 0))[eje]]
    return o


def _barra(p, n, r, a, b, mat, en=(0, 0, 0), eje="y", c=.35, vueltas=40):
    """Un cilindro macizo de a a b, con los cantos matados con radio c."""
    return _torno(p, n, [(0, a), (r, a), (r, b), (0, b)], mat, en, eje, vueltas, c)


def _tubo(p, n, pts, r, mat, red=4):
    """Un tubo o manguera que pasa por `pts` (mm), con las curvas redondeadas."""
    P = [Vector(q) for q in pts]
    s = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d = min(red, (a - b).length * .49, (c - b).length * .49)
        u, v = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        s += [u.lerp(b, k / 6).lerp(b.lerp(v, k / 6), k / 6) for k in range(7)]
    s.append(P[-1])
    c = D.curves.new("exc-" + n, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r * mm, 4, True
    q = c.splines.new("POLY")
    q.points.add(len(s) - 1)
    for k, v in zip(q.points, s):
        k.co = (*(v * mm), 1)
    q.use_smooth = True
    o = obj("exc-" + n, c, mat)
    o.parent = p
    return o


def _chapa(p, n, contornos, grueso, mat, base, r=.25):
    """Una lámina con agujeros puesta en el espacio: base = (origen, hacia dónde va su x, hacia dónde va su y)."""
    O, X, Y = [Vector(v) for v in base]
    X.normalize()
    Y.normalize()
    Z = X.cross(Y)
    return _lamina(p, n, contornos, -grueso / 2, grueso / 2, mat, lambda q, w: O + X * q[0] + Y * q[1] + Z * w, r)


def _soldadura(p, n, pts, mat, r=.62):
    """Un cordón de soldadura por `pts` (mm): escamas iguales, como las que deja la mano al avanzar."""
    P = [Vector(q) for q in pts]
    s, g = [], random.Random(len(P) * 7 + int(P[0].x * 10))
    for a, b in zip(P, P[1:]):
        k = max(1, round((b - a).length / .3))
        s += [a.lerp(b, i / k) for i in range(k)]
    c = D.curves.new("exc-" + n, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r * mm, 3, True
    q = c.splines.new("POLY")
    q.points.add(len(s) - 1)
    for i, (k, v) in enumerate(zip(q.points, s)):
        k.co, k.radius = (*(v * mm), 1), (1.0, .93, .74)[i % 3] * g.uniform(.94, 1.06)
    q.use_smooth = True
    o = obj("exc-" + n, c, mat)
    o.parent = p
    return o


def _nodo(p, n, en=(0, 0, 0), gira=(0, 0, 0)):
    o = D.objects.new("exc-" + n, None)
    bpy.context.scene.collection.objects.link(o)
    o.empty_display_size, o.parent = .01, p
    o.location, o.rotation_euler = Vector(en) * mm, [math.radians(g) for g in gira]
    return o


def _hornea(os):
    """Deja las mallas hechas (bisel y curvas aplicados): se rueda más rápido y las piezas iguales comparten malla."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    os = [o for o in os if o.type == "CURVE" or (o.type == "MESH" and len(o.modifiers))]
    for o, me in [(o, D.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)) for o in os]:
        if o.type == "MESH":
            o.modifiers.clear()
            o.data = me
            continue
        q = obj(o.name, me)
        q.parent, q.location, q.rotation_euler = o.parent, o.location, o.rotation_euler
        D.objects.remove(o)


def _molde(n, hace):
    """Una malla que se repite muchas veces: se hace una vez y se comparte."""
    if "molde-" + n not in D.meshes:
        antes = set(D.objects)
        hace()
        _hornea([o for o in D.objects if o not in antes])
        q = [o for o in D.objects if o not in antes]
        with bpy.context.temp_override(active_object=q[0], selected_editable_objects=q, object=q[0], selected_objects=q):
            if len(q) > 1:
                bpy.context.view_layer.update()
                bpy.ops.object.join()
        q[0].data.name = "molde-" + n
        q[0].data.use_fake_user = True
        D.objects.remove(q[0])
    return D.meshes["molde-" + n]


def _pon(p, malla, en, gira=(0, 0, 0), k=1.0):
    o = obj(malla.name, malla, None, Vector(en) * mm, gira)
    o.scale, o.parent = (k,) * 3, p
    return o


def _tornillos(p, M, puntos, r=1.0, hacia="z"):
    """Tornillos de cabeza hexagonal, cada uno girado a su aire."""
    def hace():
        _extrude(None, "t", [Vector((math.cos(k * math.pi / 3), math.sin(k * math.pi / 3))) for k in range(6)], .2, .95, M["acero"], "z", .14)
        _barra(None, "a", 1.35, 0, .25, M["acero"], eje="z", c=.08, vueltas=20)
    me = _molde("tornillo", hace)
    g = {"z": (0, 0), "-y": (90, 0), "+y": (-90, 0), "+x": (0, 90), "-x": (0, -90)}[hacia]
    for k, q in enumerate(puntos):
        o = _pon(p, me, q, k=r)
        o.rotation_euler = (Euler((math.radians(g[0]), math.radians(g[1]), 0)).to_matrix() @ Euler((0, 0, k * 2.3)).to_matrix()).to_euler()


def _bulon(p, M, x, z, medio, r=2.6, y=0, tuerca=True):
    """El pasador de una articulación, a lo largo de y, con su tapa y su tornillo a cada lado."""
    _torno(p, "bulon", [(0, -medio), (r - .5, -medio), (r, -medio + .5), (r, -medio + 1.4), (r * .8, -medio + 1.4), (r * .8, medio - 1.4), (r, medio - 1.4), (r, medio - .5), (r - .5, medio), (0, medio)], M["acero"], (x, y, z))
    if tuerca:
        for s in (-1, 1):
            _tornillos(p, M, [(x, y + s * medio, z)], r * .42, "+y" if s > 0 else "-y")


def _tabla(o, canal, i, de, dato, xs, ys, ciclo=None):
    """`o.canal[i]` sigue a `de.dato` según una tabla (xs, ys). Con esto el varillaje y las cadenas van solos, sin poner más claves."""
    c = o.driver_add(canal, i)
    v = c.driver.variables.new()
    c.driver.type = "AVERAGE"
    v.targets[0].id, v.targets[0].data_path = de, dato
    for m in list(c.modifiers):
        c.modifiers.remove(m)
    c.keyframe_points.clear()
    c.keyframe_points.add(len(xs))
    c.keyframe_points.foreach_set("co", [q for par in zip(xs, ys) for q in par])
    for k in c.keyframe_points:
        k.interpolation = "LINEAR"
    c.extrapolation = "LINEAR"
    if ciclo:
        m = c.modifiers.new("CYCLES")
        m.mode_before = m.mode_after = ciclo
    c.update()


def _cilindro(M, n, pa, a, pb, b, r, camisa, vastago, y=0, ojo=2.6):
    """Un cilindro hidráulico de verdad: la camisa cuelga de pa en el punto a=(x, z), el vástago de pb en b, y cada uno mira siempre al otro."""
    A, B = (a[0], y, a[1]), (b[0], y, b[1])
    ma, mb = _nodo(pa, n + "-a", A), _nodo(pb, n + "-b", B)
    ca, cb = _nodo(pa, n + "-camisa", A), _nodo(pb, n + "-vastago", B, (0, 180, 0))
    for q, al in ((ca, mb), (cb, ma)):
        c = q.constraints.new("DAMPED_TRACK")
        c.target, c.track_axis = al, "TRACK_X"
    e = ojo * .62
    _barra(ca, "ojo", ojo, -r * .75, r * .75, M["negro"], c=.3)
    _torno(ca, "camisa", [(0, e), (r * .7, e), (r * .8, ojo + .4), (r, ojo + 1), (r, camisa - 5), (r * 1.13, camisa - 4.8), (r * 1.13, camisa - .4), (r * 1.02, camisa), (r * .56, camisa), (r * .56, camisa - .6), (0, camisa - .6)], M["negro"], eje="x")
    _torno(ca, "aro", [(r * 1.02, camisa - 6.4), (r * 1.1, camisa - 6.3), (r * 1.1, camisa - 5.5), (r * 1.02, camisa - 5.4)], M["acero"], eje="x")
    for x in (ojo + 3.5, camisa - 7.6):          # las tomas de aceite y su latiguillo
        _barra(ca, "toma", r * .36, r * .8, r * 1.4, M["acero"], (x, 0, 0), "z", .15, 16)
    _tubo(ca, "latiguillo", [(camisa - 7.6, 0, r * 1.2), (camisa - 7.6, 0, r * 1.62), (ojo + 9, 0, r * 1.62), (ojo + 3.5, 0, r * 1.62), (ojo + 3.5, 0, r * 1.2)], r * .2, M["goma"], 1.2)
    _barra(cb, "ojo", ojo, -r * .7, r * .7, M["negro"], c=.3)
    _barra(cb, "cuello", r * .72, e, ojo + 2.2, M["negro"], eje="x", c=.3)
    _barra(cb, "vastago", r * .5, ojo + 1.8, vastago, M["cromo"], eje="x", c=.2)
    return ca, cb


# ── las partes ─────────────────────────────────────────────────────────
EJE, RADIO, RUEDA_Z, PASOS = 52, 13, 16.6, 36     # la cadena: distancia de las ruedas al centro, radio, altura y número de tejas
LARGO = 4 * EJE + 2 * math.pi * RADIO


def _vuelta(s):
    """Un punto de la cadena a s mm de la salida: (x, z, giro). Abajo va hacia atrás y arriba hacia delante, con un poco de comba."""
    v, s = divmod(s, LARGO)
    a, b = 2 * EJE, math.pi * RADIO
    if s < a:
        x, z, g = EJE - s, -RADIO, 180
    elif s < a + b:
        w = (s - a) / RADIO
        x, z, g = -EJE - RADIO * math.sin(w), -RADIO * math.cos(w), 180 + math.degrees(w)
    elif s < 2 * a + b:
        u = (s - a - b) / a
        x, z, g = -EJE + a * u, RADIO - .7 * (1 - math.cos(4 * math.pi * u)) / 2, 360 + math.degrees(math.atan(.7 * 2 * math.pi / a * math.sin(4 * math.pi * u)))
    else:
        w = (s - 2 * a - b) / RADIO
        x, z, g = EJE + RADIO * math.sin(w), RADIO * math.cos(w), 360 + math.degrees(w)
    return x, RUEDA_Z + z, g + 360 * v


def _teja(M):
    def hace():
        p = [(-3.85, 1), (3.85, 1), (3.85, 2), (3.2, 2), (3.0, 3.0), (2.3, 3.0), (2.1, 2), (.55, 2), (.35, 3.0), (-.35, 3.0), (-.55, 2), (-2.1, 2), (-2.3, 3.6), (-3.1, 3.6), (-3.3, 2), (-3.85, 2)]
        _extrude(None, "teja", _anti([Vector(q) for q in p]), -12.5, 12.5, M["hierro"], r=.16)
        for y in (-3.6, 3.6):
            _extrude(None, "eslabon", _red([(-4.2, -1.8, 1.6), (4.2, -1.8, 1.6), (4.2, 1.2, .4), (-4.2, 1.2, .4)], 3), y - .9, y + .9, M["hierro"], r=.2)
            _barra(None, "pasador", .9, y * 1.02 - 1.3, y * 1.02 + 1.3, M["acero"], (-3.2, 0, -.4), c=.15, vueltas=14)
    return _molde("teja", hace)


def _oruga(p, M, exc, lado):
    """Una cadena entera, con ruedas, rodillos, bastidor y sus 36 tejas, que ruedan solas con `avanza`."""
    y0 = 39 * lado
    te = _teja(M)
    N = 97
    for k in range(PASOS):
        o = _pon(p, te, (0, y0, 0))
        s0 = k * LARGO / PASOS
        xs = [LARGO * i / (N - 1) for i in range(N)]
        q = [_vuelta(s0 + x) for x in xs]
        for canal, i, v, c in (("location", 0, [a[0] * mm for a in q], "REPEAT"), ("location", 2, [a[1] * mm for a in q], "REPEAT"), ("rotation_euler", 1, [math.radians(a[2]) for a in q], "REPEAT_OFFSET")):
            _tabla(o, canal, i, exc, '["rodado"]', xs, v, c)
    s = "+y" if lado > 0 else "-y"
    f = y0 + 9.5 * lado                           # el plano de fuera
    # rueda motriz (atrás, con dientes) y rueda guía (delante)
    for x, dientes in ((-EJE, True), (EJE, False)):
        e = _nodo(p, "rueda", (x, y0, RUEDA_Z))
        _tabla(e, "rotation_euler", 1, exc, '["rodado"]', [0, 1000], [0, 1000 / RADIO])
        if dientes:
            pt = []
            for k in range(13):
                a = 2 * math.pi * k / 13
                pt += [Vector((r * math.cos(a + w), r * math.sin(a + w))) for r, w in ((9.4, -.17), (11.9, -.07), (11.9, .07), (9.4, .17))]
            _extrude(e, "motriz", pt, -2, 2, M["hierro"], r=.3)
        else:
            _barra(e, "guia", 10.9, -2.2, 2.2, M["hierro"], c=.6, vueltas=64)
        t = lado
        _torno(e, "cubo", [(q, z * -t) for q, z in ((0, -6), (9.2, -6), (9.2, 4.4), (8.6, 5), (7.2, 5.2), (6.8, 6.6), (6.2, 7), (0, 7))], M["ama"] if dientes else M["negro"], vueltas=56)
        _torno(e, "tapa", [(q, z * -t) for q, z in ((3.6, 6.8), (3.6, 8), (3, 8.6), (0, 8.7))], M["gris"], vueltas=32)
        _tornillos(e, M, [(5 * math.cos(a), 7 * t, 5 * math.sin(a)) for a in [2 * math.pi * k / 8 for k in range(8)]], .62, s)
    # bastidor con su canto en relieve, rodillos de abajo y de arriba
    B = _anti(_red([(-41, 12.6, 3), (-34, 9.6, 3), (35, 9.6, 3), (42, 12.6, 3), (42, 19, 3), (30, 23, 4), (-30, 23, 4), (-41, 19, 3)]))
    y = sorted((y0 - 6 * lado, y0 + 8.6 * lado))
    _extrude(p, "bastidor", B, *y, M["ama"], r=.5, sucio=True, ro=3)
    y = sorted((y0 + 6 * lado, y0 + 9.8 * lado))
    _extrude(p, "canto", B, *y, M["ama"], r=.35, hueco=_mete(B, 1.5))
    _tornillos(p, M, [(x, y0 + 8.6 * lado, 17.6) for x in (-26, -9, 9, 26)], .8, s)
    _extrude(p, "tapa-bastidor", _red([(-5.5, 13, 1), (5.5, 13, 1), (5.5, 20.6, 1), (-5.5, 20.6, 1)], 4), *sorted((y0 + 8 * lado, y0 + 9.2 * lado)), M["negro"], r=.25)
    for k in range(7):
        x = -33 + 11 * k
        _torno(p, "rodillo", [(0, -8), (2.4, -8), (2.8, -7.6), (2.8, -5), (4.3, -4.8), (4.3, -2.6), (3.4, -2.2), (3.4, 2.2), (4.3, 2.6), (4.3, 4.8), (2.8, 5), (2.8, 7.6), (2.4, 8), (0, 8)], M["hierro"], (x, y0, 9.4), vueltas=28)
        _tornillos(p, M, [(x, y0 + 8 * lado, 9.4)], .85, s)
    for x in (-18, 20):
        _barra(p, "rodillo-alto", 2.7, -5, 5, M["hierro"], (x, y0, 25), vueltas=28)
        _bloque(p, "pie-rodillo", (x - 2, x + 2), sorted((y0 - 6 * lado, y0 - 3 * lado)), (20, 25), M["ama"], .3)


def _chasis(p, M):
    """El cuerpo de abajo, entre las cadenas, y la corona sobre la que gira la torre."""
    _bloque(p, "chasis", (-30, 30), (-34, 34), (11, 23), M["negro"], 1, 3)
    _bloque(p, "chasis-alto", (-24, 24), (-24, 24), (20, 28.5), M["negro"], 1, 8)
    _torno(p, "corona", [(0, 27), (25, 27), (25, 28.6), (26.5, 28.8), (26.5, 31), (24.6, 31.4), (24.6, 34.5), (0, 34.5)], M["hierro"], eje="z", vueltas=72)
    _tornillos(p, M, [(28.4 * math.cos(a), 28.4 * math.sin(a), 23) for a in [2 * math.pi * k / 18 for k in range(18)]], .7)


def _rejilla(p, M, n, x, z, y, lado):
    """La rejilla del motor: marco, fondo negro y lamas inclinadas."""
    s = lambda a, b: sorted((y + a * lado, y + b * lado))
    C = _anti(_red([(x[0], z[0], 1.6), (x[1], z[0], 1.6), (x[1], z[1], 1.6), (x[0], z[1], 1.6)], 4))
    _extrude(p, n + "-fondo", C, *s(-.4, .15), M["goma"], r=0)
    _extrude(p, n + "-marco", C, *s(-.2, 1.3), M["negro"], r=.3, hueco=_mete(C, 1.5))
    k = round((z[1] - z[0] - 3) / 2.5)
    for i in range(k):
        o = _bloque(p, n + "-lama", (x[0] + 1.2, x[1] - 1.2), (-1.0, 1.0), (-.28, .28), M["negro"], .16)
        o.location = Vector(((0, y + .55 * lado, z[0] + 1.9 + (z[1] - z[0] - 3) * (i + .4) / k))) * mm
        o.rotation_euler = (math.radians(-38 * lado), 0, 0)


def _cuerpo(p, M):
    """La torre sin cabina: plancha, motor con sus rejillas y tapas, contrapeso, depósito, escape y barandillas."""
    _extrude(p, "plancha", _red([(-60, -44, 6), (30, -44, 3), (38, -36, 5), (38, 38, 5), (32, 45, 3), (-60, 45, 6)]), .8, 5.4, M["negro"], "z", .5)
    _extrude(p, "faldon", _red([(-52, -40, 3), (28, -40, 3), (28, 41, 3), (-52, 41, 3)]), 3, 7, M["negro"], "z", .5)
    # motor
    _extrude(p, "motor", _anti(_red([(-51, 5.6), (-10.5, 5.6), (-10.5, 36, 4), (-15, 39.5, 5), (-51, 39.5, 3)])), -43.6, 44.4, M["ama"], r=1.3)
    _extrude(p, "capo", _anti(_red([(-47, 38), (-15.5, 38), (-18.5, 44.5, 3), (-45, 44.5, 3)])), -33, 34, M["ama"], r=1.2)
    for k in range(9):
        _bloque(p, "ranura", (-42 + 2.6 * k, -40.6 + 2.6 * k), (-24, 24), (44.1, 45.2), M["negro"], .25, .6)
    for lado, y in ((1, 44.4), (-1, -43.6)):
        s = lambda a, b: sorted((y + a * lado, y + b * lado))
        _rejilla(p, M, "rejilla", (-47.5, -29.5), (10, 34.5), y, lado)
        _extrude(p, "puerta", _anti(_red([(-27.4, 9.5, 1.6), (-13, 9.5, 1.6), (-13, 34.5, 1.6), (-27.4, 34.5, 1.6)], 4)), *s(-.5, .8), M["ama"], r=.35)
        _extrude(p, "tirador", _anti(_red([(-25.6, 20, .9), (-23.4, 20, .9), (-23.4, 25, .9), (-25.6, 25, .9)], 4)), *s(.5, 1.5), M["negro"], r=.3)
        _tornillos(p, M, [(-14.6, y + .8 * lado, z) for z in (12, 32)], .55, "+y" if lado > 0 else "-y")
    # contrapeso de fundición, con sus argollas, reflectantes y enganche
    C = [(-50, -45.4, 1), (-50, 46.2, 1), (-62, 46.2, 7), (-74, 30, 22), (-74, -29, 22), (-62, -45.4, 7)]
    _extrude(p, "contrapeso", _anti(_red(C, 9)), 2.4, 28, M["gris"], "z", 1.6)
    _extrude(p, "contrapeso-alto", _anti(_red([(x * .985 - .6, y * .985, *r) for x, y, *r in C], 9)), 27, 41.5, M["gris"], "z", 2.6)
    for y in (-22, 23):
        _tubo(p, "argolla", [(-61, y - 3.4, 40.5), (-61, y - 3.4, 45.5), (-61, y + 3.4, 45.5), (-61, y + 3.4, 40.5)], .95, M["acero"], 3)
    for y in (-27, 28):
        o = _bloque(p, "reflectante", (-.5, .5), (-4.6, 4.6), (-1.5, 1.5), M["rojo"], .35)
        o.location, o.rotation_euler = Vector((-72.9, y, 15)) * mm, (0, 0, math.radians(-14 if y > 0 else 14))
    _bloque(p, "enganche", (-77.5, -71), (-4, 5), (5, 11), M["negro"], .6, 1.4)
    # depósito y caja de herramientas (lado derecho), con chapa antideslizante y peldaños
    _extrude(p, "deposito", _anti(_red([(-10, 5.4), (31, 5.4), (31, 17, 2), (28, 28, 5), (-10, 28, 1)])), -43.6, -15.5, M["ama"], r=1.2)
    _bloque(p, "antideslizante", (-8, 24), (-41, -18), (27.6, 28.6), M["negro"], .25, 1.5)
    for i in range(9):
        for j in range(6):
            o = _bloque(p, "resalte", (-1.1, 1.1), (-.32, .32), (0, .45), M["negro"], .12)
            o.location, o.rotation_euler = Vector((-5.4 + 3.4 * i, -38.6 + 3.7 * j, 28.5)) * mm, (0, 0, math.radians(45 if (i + j) % 2 else -45))
    _barra(p, "tapon", 3.6, 28.4, 31.4, M["negro"], (20, -23, 0), "z", .5)
    _extrude(p, "puerta-caja", _anti(_red([(-6, 8.6, 1.4), (26, 8.6, 1.4), (26, 16, 1.4), (24, 24, 1.4), (-6, 24, 1.4)], 4)), -44.4, -43, M["ama"], r=.35)
    _extrude(p, "tirador", _red([(8, 19.6, .9), (13, 19.6, .9), (13, 21.6, .9), (8, 21.6, .9)], 4), -45.1, -44, M["negro"], r=.3)
    for z in (9, 15.5):
        _bloque(p, "peldano", (30, 35), (-38, -23), (z, z + 1.2), M["negro"], .3, .8)
    # escape, toma de aire, barandillas
    _torno(p, "escape", [(0, 43), (3.6, 43), (3.6, 46), (2.6, 46.8), (2.6, 58), (2.9, 58.2), (2.9, 60.5), (2.1, 60.5), (2.1, 50), (0, 50)], M["hierro"], (-38, -27, 0), "z")
    _torno(p, "aire", [(0, 43), (2.2, 43), (2.2, 49), (4.4, 49.6), (4.8, 51), (4.8, 54), (4.2, 55.4), (0, 56)], M["negro"], (-22, -26, 0), "z")
    _tubo(p, "barandilla", [(-9, -42.6, 27), (-9, -42.6, 41), (24, -42.6, 41), (30.6, -42.6, 24), (32.4, -42.6, 9)], .85, M["negro"], 5)
    _tubo(p, "barandilla-pie", [(9, -42.6, 27), (9, -42.6, 41)], .75, M["negro"])
    _tubo(p, "barandilla-motor", [(-48, 42.6, 38), (-48, 42.6, 48), (-14, 42.6, 48), (-14, 42.6, 37)], .85, M["negro"], 4)
    # las dos orejas donde nace la pluma, y mangueras que salen de la torre
    for y in (-11.4, 9.0):
        _extrude(p, "oreja", _anti(_red([(4, 5), (42, 5, 2), (42, 15, 5), (28, 27.5, 6), (17, 28.5, 6), (6, 18, 6)])), y, y + 2.4, M["negro"], r=.5)
    _bulon(p, M, *PIE, 12.6, 3.4)
    for y in (-13.8, 13.6):
        _bloque(p, "anclaje", (33, 41), (y - 1.2, y + 1.2), (5, 15), M["negro"], .4, 1)
    _bulon(p, M, 37, 12, 15.6, 1.8)
    for k, y in enumerate((-5.4, -2.6, 2.6, 5.4)):
        _tubo(p, "manguera", [(-10, y, 25 + k % 2), (-1, y, 27 + k % 2), (5, y, 14), (9, y, 7)], 1.05, M["goma"], 7)


def _cabina(p, M):
    """La cabina: dos costados recortados, frente y trasera con cristal, gomas, techo, asiento y mandos."""
    C = _anti(_red([(-9, 5, 1.5), (33.4, 5, 2), (36.4, 30, 8), (31, 73, 7), (-5, 73, 6), (-9, 66, 6)]))
    V1 = _anti(_red([(8.6, 23, 2.4), (32.2, 23, 2.4), (33.0, 31, 5), (28.4, 68.6, 4), (8.6, 68.6, 3)]))
    V2 = _anti(_red([(-5.8, 38, 2.4), (5.2, 38, 2.4), (5.2, 68.6, 2.4), (-3, 68.6, 3), (-5.8, 63, 3)]))
    X, Z = (1, 0, 0), (0, 0, 1)
    for y, f in ((43.4, 1), (16.2, -1)):
        b = ((0, y, 0), X, Z)
        _chapa(p, "costado", [C, V1, V2], 2.4, M["ama"], b, .5)
        for V in (V1, V2):
            _chapa(p, "goma", [_mete(V, -.9), _mete(V, .55)], 3.0, M["goma"], b, .25)
            _chapa(p, "luna", [_mete(V, -.4)], .7, M["vidrio"], b, .05)
    # puerta: su junta, el tirador y las bisagras
    J = _anti(_red([(7, 7.4, 2), (32, 7.4, 2), (34.4, 30, 7), (29.6, 70.6, 5), (7, 70.6, 3)]))
    _chapa(p, "junta", [_mete(J, -.18), _mete(J, .28)], .3, M["goma"], ((0, 44.6, 0), X, Z), .02)
    _bloque(p, "tirador", (10, 16), (44.4, 46), (17.6, 19.6), M["negro"], .4, .8)
    for z in (13, 60):
        _barra(p, "bisagra", 1.05, z - 2.6, z + 2.6, M["negro"], (6.4, 44.9, 0), "z", .3, 16)
    # frente (dos tramos) y trasera
    for a, b, h in (((34.6, 7), (35.9, 28.5), 21.5), ((35.8, 31), (31.6, 70.5), 39.7), ((-7.9, 38), (-7.9, 69), 31)):
        d = (b[0] - a[0], 0, b[1] - a[1])
        o = (a[0], 29.8, a[1])
        K = [Vector(q) for q in redondo(25.6, h, .4, 3)]
        W = [Vector((q[0], q[1] + 0)) for q in redondo(21, h - 3.8, 2.6, 5)]
        K, W = [[Vector((q.x, q.y + h / 2)) for q in c] for c in (K, W)]
        s = (o, (0, 1, 0), d)
        _chapa(p, "marco", [K, W], 2.2, M["ama"], s, .4)
        _chapa(p, "goma", [_mete(W, -.9), _mete(W, .5)], 2.9, M["goma"], s, .25)
        _chapa(p, "luna", [_mete(W, -.4)], .7, M["vidrio"], s, .05)
    _bloque(p, "travesano", (34.2, 37), (16, 43.6), (28.4, 31.4), M["ama"], .6)
    _extrude(p, "techo", _red([(-11, 14.4, 5), (33.6, 14.4, 7), (33.6, 45.4, 7), (-11, 45.4, 5)], 7), 72.4, 76.4, M["ama"], "z", 1.6)
    _extrude(p, "escotilla", _red([(1, 20, 3), (20, 20, 3), (20, 40, 3), (1, 40, 3)]), 76, 77.4, M["negro"], "z", .5)
    # dentro: suelo, asiento, consolas con sus mandos y pantalla
    _bloque(p, "suelo", (-8, 33), (17, 43), (5, 7), M["negro"], .2)
    _bloque(p, "peana", (1, 11), (25, 35), (6, 15), M["negro"], .6, 2)
    _bloque(p, "cojin", (-2, 15), (22, 38), (15, 20), M["asiento"], 1.8, 3)
    e = _nodo(p, "respaldo", (0, 30, 19), (0, -10, 0))
    _bloque(e, "respaldo", (-3.6, 1), (-7.6, 7.6), (0, 22), M["asiento"], 1.8, 1.9)
    _bloque(e, "cabezal", (-3.2, .4), (-4.4, 4.4), (23.4, 31), M["asiento"], 1.5, 1.6)
    for y in (19.6, 40.2):
        _bloque(p, "consola", (0, 17), (y - 1.9, y + 1.9), (8, 25), M["negro"], .8, 1.2)
        _tubo(p, "mando", [(14, y, 24), (14, y, 28), (15.4, y, 33)], .55, M["cromo"], 2)
        _torno(p, "pomo", [(0, 0), (1, .2), (1.55, 1.4), (1.35, 3.6), (.8, 4.4), (0, 4.6)], M["goma"], (15.4, y, 32), "z", 20)
    o = _bloque(p, "pantalla", (-.7, .7), (-4, 4), (0, 6.4), M["negro"], .5)
    o.location, o.rotation_euler = Vector((30, 20.6, 28)) * mm, (0, 0, math.radians(18))
    # faros, girofaro, espejo, limpiaparabrisas
    for y in (19.6, 40.2):
        _torno(p, "faro", [(0, -1.6), (2.4, -1.6), (2.8, -1), (2.8, 1.4), (2.4, 1.6), (2.3, 1.1), (0, 1.1)], M["negro"], (31, y, 79.4), "x", 28)
        _torno(p, "optica", [(0, 1.35), (1.4, 1.25), (2.3, 1)], M["faro"], (31, y, 79.4), "x", 28)
        _bloque(p, "pie-faro", (30, 32), (y - .7, y + .7), (75.6, 77.6), M["negro"], .2)
    _barra(p, "base-girofaro", 3, 76, 77.8, M["negro"], (-5, 24, 0), "z", .3)
    _torno(p, "girofaro", [(2.5, 77.6), (2.5, 81), (2, 82.6), (.9, 83.4), (0, 83.5)], M["ambar"], (-5, 24, 0), "z", 32)
    _tubo(p, "brazo-espejo", [(32, 44.4, 48), (36.4, 49, 50), (36.4, 49, 58)], .5, M["negro"], 2.5)
    _bloque(p, "espejo", (35.6, 37), (46.6, 51.6), (51, 61), M["negro"], .6)
    _tubo(p, "limpia", [(37.0, 29.6, 32), (36.3, 27, 44), (34.7, 24, 58)], .32, M["negro"], 2)


def _aro(p, n, C, grueso, a, b, mat, r=.3):
    """El reborde que sobresale alrededor de una chapa, como un cordón de fundición."""
    return _extrude(p, n, C, a, b, mat, r=r, hueco=_mete(C, grueso))


def _pluma(p, M):
    """La pluma, en cuello de cisne: del pie (0, 0) a la punta (118, 0)."""
    C = _anti(_red([(-6.6, -6.2, 6), (7, -7, 6), (50, 16, 30), (107, -4.6, 6), (108, 5.6, 4), (50, 36.5, 30), (-6.6, 6.2, 6)], 9))
    _extrude(p, "pluma", C, -6, 6, M["ama"], r=.5, sucio=True, ro=3)
    _aro(p, "pluma-reborde", C, 1.3, -7.2, 7.2, M["ama"])
    for y in (-8.6, 6.2):
        _extrude(p, "pluma-carrillo", _anti(_red([(92, 1, 3), (108, -5.4, 5), (124.4, -6, 6), (124.4, 6, 6), (108, 6.4, 5), (92, 10.6, 3)], 8)), y, y + 2.4, M["ama"], r=.45)
    _barra(p, "pluma-ojo", 5.6, -8.8, 8.8, M["ama"], c=.6)
    _bulon(p, M, PLUMA, 0, 10.2, 3.2)
    # apoyo de los dos cilindros de la torre y soporte del cilindro del balancín
    _barra(p, "apoyo", 3.6, -8.4, 8.4, M["ama"], (50, 0, 22), c=.5)
    _bulon(p, M, 50, 22, 15.6, 1.9)
    for y in (-5.2, 3.2):
        _extrude(p, "soporte", _anti(_red([(34, 26), (56, 28), (48.6, 41.8, 3.4), (41, 41, 3.4)], 6)), y, y + 2, M["ama"], r=.35)
    _bulon(p, M, 45, 38, 6.4, 1.8)
    # mangueras de acero por los dos lados, con sus abrazaderas, y un faro
    for lado in (-1, 1):
        for k in range(2):
            z = 2.6 * k
            y = lado * 7.7
            _tubo(p, "tuberia", [(14, y, 5 + z), (45, y, 23.6 + z), (56, y, 23.6 + z), (98, y, 5.4 + z)], .75, M["acero"], 9)
        for x, z, g in ((26, 13.6, -31), (77, 16.2, 24)):
            o = _bloque(p, "abrazadera", (-1.4, 1.4), sorted((6.6 * lado, 8.9 * lado)), (-2.4, 2.4), M["negro"], .3)
            o.location, o.rotation_euler = Vector((x, 0, z)) * mm, (0, math.radians(g), 0)


def _balancin(p, M):
    """El balancín: del pasador de la pluma (0, 0) al del cazo (74, 0). Por detrás (+z) lleva el cilindro del cazo."""
    C = _anti(_red([(-8.4, -6, 6), (4, -9.4, 8), (72, -5, 5), (79, -5, 5), (79, 5, 5), (72, 5, 5), (8, 11.6, 14), (-8.4, 13, 3)], 8))
    _extrude(p, "balancin", C, -4.9, 4.9, M["ama"], r=.5, sucio=True, ro=3)
    _aro(p, "balancin-reborde", C, 1.2, -5.8, 5.8, M["ama"])
    for y in (-5.8, 3.6):
        _extrude(p, "balancin-cola", _anti(_red([(-21, 2, 5), (-4, -6, 5), (2, 4, 3), (0, 12.6, 3), (-12, 13, 5), (-21, 12, 5)], 7)), y, y + 2.2, M["ama"], r=.4)
        _extrude(p, "balancin-soporte", _anti(_red([(-6, 11), (12, 9), (5.4, 22.4, 3.2), (-1.6, 22.2, 3.2)], 6)), y + (.9 if y < 0 else -.9), y + (2.9 if y < 0 else 1.1), M["ama"], r=.35)
    _bulon(p, M, -16, 7, 7.2, 1.9)
    _bulon(p, M, 2, 19, 6.4, 1.7)
    _bulon(p, M, *R_BIELA, 10.6, 2.0)
    for lado in (-1, 1):
        _tubo(p, "tuberia", [(6, 6.3 * lado, 3.5), (30, 6.3 * lado, 3.4), (50, 6.3 * lado, 2.4)], .7, M["acero"], 4)


def _cazo(p, M):
    """El cazo: 40 mm de ancho, hueco, con cinco dientes. Cuelga de (0, 0); los dientes miran a +x y la boca a +x −z."""
    H = _red([(9.5, -1.6), (-5.4, 18.4, 13), (-7.6, 37.4, 14), (29, 38.8)], 14)      # la chapa por fuera, del labio de arriba al de abajo
    G = _mete(H, 1.9, False) if _mete(H, 1.9, False)[14].x > H[14].x else _mete(H, -1.9, False)
    hacia = lambda c, n: abs(n.y) < .5 and n.dot(Vector((FONDO[0], c.y, FONDO[1])) - c) > .55 * (Vector((FONDO[0], c.y, FONDO[1])) - c).length
    _extrude(p, "cazo", H + G[::-1], -19.4, 19.4, M["cazo"], r=.3, mat2=M["dentro"], pela=hacia)
    # costados, con el canto de delante reforzado
    S = _anti(H + _red([(29, 38.8), (27.4, 34, 3), (12.2, 1.6, 3), (9.5, -1.6)], 5)[1:-1])
    for lado in (-1, 1):
        _extrude(p, "costado", S, *sorted((18.6 * lado, 20.6 * lado)), M["cazo"], r=.45, mat2=M["dentro"], pela=lambda c, n: n.y * lado < -.9)
        _extrude(p, "refuerzo", _anti(_red([(30.6, 39.4, 1), (28.4, 33, 3), (13.6, 1.4, 2), (9.2, 1.8, 2), (21, 28, 4), (22.6, 39.6, 1)], 5)), *sorted((20.2 * lado, 21.8 * lado)), M["cazo"], r=.4)
        _tornillos(p, M, [(16.6, 21.8 * lado, 13.5), (21, 21.8 * lado, 23), (25.4, 21.8 * lado, 33)], .75, "+y" if lado > 0 else "-y")
    # costillas de desgaste por fuera
    for y in (-13, 0, 13):
        c = [q for q in H if q.y > 14]
        n = _mete(c, 1.1, False) if _mete(c, 1.1, False)[3].x < c[3].x else _mete(c, -1.1, False)
        _extrude(p, "costilla", c + n[::-1], y - 2.4, y + 2.4, M["cazo"], r=.3)
    _tubo(p, "labio", [(9.4, -20, -1.4), (9.4, 20, -1.4)], 1.7, M["cazo"])
    # cuchilla y dientes de acero
    _extrude(p, "cuchilla", _anti([Vector(q) for q in ((17, 36.4), (29.4, 37), (31.4, 38.4), (29.4, 40.4), (17, 39.9))]), -21, 21, M["acero"], r=.35)
    for i in range(5):
        y = -17.4 + 8.7 * i
        _cuna(p, "portadiente", (22, y, 38.3, 2.4, 2.6), (32.6, y, 38.9, 2.2, 1.9), M["hierro"], .5)
        _cuna(p, "diente", (31, y, 38.9, 2.6, 2.2), (40.6, y, 39.7, 1.4, .5), M["acero"], .4)
    # orejas de los dos pasadores
    for lado in (-1, 1):
        q = Q_CAZO
        E = _anti(_red([(-5.4, -5, 5), (5, -5.2, 5), (12.4, 0, 2), (0, 18.6, 1), (-6.6, 24, 1), (-11.6, 14, 5), (-11.6, 7, 4)], 7))
        _extrude(p, "oreja", E, *sorted((6.4 * lado, 8.6 * lado)), M["cazo"], r=.4)
        for y in (6.1, 8.9):                      # soldada a la chapa por los dos lados
            _soldadura(p, "soldadura", [(v.x, y * lado, v.y) for v in H if -.5 < v.y < 22.5], M["cazo"])
    for lado in (-1, 1):
        _soldadura(p, "soldadura", [(v.x, 18.5 * lado, v.y) for v in H[2:-3]], M["cazo"], .55)
    _bulon(p, M, 0, 0, 10, 2.9)
    _bulon(p, M, *q, 11, 2.2)


def _cuna(p, n, a, b, mat, r):
    """Un bloque que va afilándose de la sección a a la b: (x, y, z, medio ancho, medio alto)."""
    m = bmesh.new()
    F = [[m.verts.new(Vector((x, y + s * w, z + t * h)) * mm) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, z, w, h in (a, b)]
    for k in range(4):
        m.faces.new((F[0][k], F[0][(k + 1) % 4], F[1][(k + 1) % 4], F[1][k]))
    m.faces.new(F[0])
    m.faces.new(F[1])
    bmesh.ops.recalc_face_normals(m, faces=m.faces)
    return _malla(p, n, m, mat, r)


def _varillaje(M, bal, cazo):
    """Biela y empujador: al estirarse el cilindro, el cazo se cierra. La biela sigue al giro del cazo con una tabla."""
    xs, ys = [], []
    for c in range(TOPES["cazo"][0] - 5, TOPES["cazo"][1] + 6, 5):
        g = math.radians(c)
        Q = Vector((BALANCIN + Q_CAZO[0] * math.cos(g) + Q_CAZO[1] * math.sin(g), -Q_CAZO[0] * math.sin(g) + Q_CAZO[1] * math.cos(g)))
        u = Q - Vector(R_BIELA)
        d = u.length
        h = (BIELA ** 2 - EMPUJA ** 2 + d * d) / (2 * d)
        k = math.sqrt(max(0, BIELA ** 2 - h * h))
        u /= d
        xs.append(g)
        ys.append(-math.atan2(u.y * h + u.x * k, u.x * h - u.y * k))
    e = _nodo(bal, "biela", (R_BIELA[0], 0, R_BIELA[1]))
    _tabla(e, "rotation_euler", 1, cazo, "rotation_euler[1]", xs, ys)
    hueso = lambda l, r: _anti(_red([(-r, -r, r), (l * .3, -r * .72, 6), (l * .7, -r * .72, 6), (l + r, -r, r), (l + r, r, r), (l * .7, r * .72, 6), (l * .3, r * .72, 6), (-r, r, r)], 7))
    for y in (-11.4, 9.4):
        _extrude(e, "biela", hueso(BIELA, 3), y, y + 2, M["negro"], r=.4)
    _bulon(e, M, BIELA, 0, 12.4, 1.9)
    q, a = _nodo(cazo, "q", (Q_CAZO[0], 0, Q_CAZO[1])), _nodo(e, "empuja", (BIELA, 0, 0))
    c = a.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = q, "TRACK_X"
    for y in (-10.4, 8.7):
        _extrude(a, "empuja", hueso(EMPUJA, 2.9), y + (0 if y > 0 else 0), y + 1.7, M["negro"], r=.35)
    return e


# ── la máquina y cómo se mueve ─────────────────────────────────────────
def excavadora(en=(0, 0, 0), gira=0, color=AMARILLO, escala=1.0, **angulos):
    """La excavadora entera, apoyada en `en`. `angulos`: la postura de salida (torre, pluma, balancin, cazo). Devuelve su padre."""
    antes = set(D.objects)
    M = _mats(color)
    exc = _nodo(None, "excavadora")
    exc["rodado"] = 0.0
    abajo = _nodo(exc, "abajo")
    torre = _nodo(exc, "torre", (0, 0, TORRE_Z))
    pluma = _nodo(torre, "pluma", (PIE[0], 0, PIE[1]))
    bal = _nodo(pluma, "balancin", (PLUMA, 0, 0))
    cazo = _nodo(bal, "cazo", (BALANCIN, 0, 0))
    for lado in (-1, 1):
        _oruga(abajo, M, exc, lado)
    _chasis(abajo, M)
    _cuerpo(torre, M)
    _cabina(torre, M)
    _pluma(pluma, M)
    _balancin(bal, M)
    _cazo(cazo, M)
    biela = _varillaje(M, bal, cazo)
    for y in (-11.4, 11.4):
        _cilindro(M, "cil-pluma", torre, (37, 12), pluma, (50, 22), 3.1, 35, 37.5, y, 3)
    _cilindro(M, "cil-balancin", pluma, (45, 38), bal, (-16, 7), 3.3, 48, 56, 0, 2.7)
    _cilindro(M, "cil-cazo", bal, (2, 19), biela, (BIELA, 0), 2.9, 40, 44, 0, 2.5)
    # los sitios de donde colgar cosas
    lug = dict(dientes=_nodo(cazo, "dientes", (DIENTE[0], 0, DIENTE[1])), hueco=_nodo(cazo, "hueco", (FONDO[0], 0, FONDO[1]), (0, BOCA, 0)), asiento=_nodo(torre, "asiento", (7, 30, 20), (0, 0, 90)))
    for k, v in dict(torre=torre, pluma=pluma, balancin=bal, cazo=cazo, **lug).items():
        exc[k] = v
    _hornea([o for o in D.objects if o not in antes])
    exc.location, exc.rotation_euler, exc.scale = en, (0, 0, math.radians(gira)), (escala,) * 3
    postura(exc, None, **{**dict(torre=0, pluma=48, balancin=118, cazo=70), **angulos})
    return exc


def postura(exc, t=None, torre=None, pluma=None, balancin=None, cazo=None):
    """Pone la máquina en una postura en el segundo t (o fija, con t=None). En grados; lo que no se diga, no se toca.

    torre     giro de la casa: + hacia la izquierda de la máquina
    pluma     cuánto sube sobre la horizontal: −20 a 75
    balancin  cuánto se dobla hacia la máquina: 25 (estirado) a 150 (recogido)
    cazo      cuánto se cierra: −30 (abierto, vaciando) a 160 (cerrado, cargado)
    """
    for n, g in dict(torre=torre, pluma=pluma, balancin=balancin, cazo=cazo).items():
        if g is None:
            continue
        if n in TOPES and not TOPES[n][0] - .01 <= g <= TOPES[n][1] + .01:
            print(f"MONTADA ojo, excavadora: {n}={g:.0f} se sale de {TOPES[n]}; la dejo en el tope")
            g = max(TOPES[n][0], min(TOPES[n][1], g))
        r = (0, 0, math.radians(g)) if n == "torre" else (0, math.radians(-g if n == "pluma" else g), 0)
        if t is None:
            exc[n].rotation_euler = r
        else:
            clave(exc[n], t, rotation_euler=r)


def alcanza(exc, punto, ataque=-90, de=DIENTE):
    """Los ángulos que llevan los dientes al `punto` del mundo. `ataque`: hacia dónde miran los dientes, en grados sobre la horizontal
    (−90, en vertical hacia abajo; −130, clavándose hacia la máquina; −180, planos, rascando el suelo; −235, cargado, con la boca arriba).
    `de`: qué punto del cazo va ahí: DIENTE (la punta de los dientes) o FONDO (el centro del hueco, lo cómodo para llevar carga).
    Distancias desde el centro de la máquina: picando la mesa (−80 a −120), de 0,12 a 0,24 m; cargado (−235), el FONDO de 0,07 a 0,12 m y de 0,03
    a 0,08 de alto. Si algún ángulo se sale, `postura` avisa y se queda en el tope. Devuelve un dict para `postura(exc, t, **alcanza(…))`."""
    bpy.context.view_layer.update()
    p = exc.matrix_world.inverted() @ Vector(punto) / mm
    f = math.radians(ataque)
    x = math.hypot(p.x, p.y) - PIE[0]
    z = p.z - TORRE_Z - PIE[1]
    # del diente al pasador del cazo (en el cazo, el eje z va 90° por detrás de los dientes)
    x -= de[0] * math.cos(f) - de[1] * math.sin(f)
    z -= de[0] * math.sin(f) + de[1] * math.cos(f)
    d = math.hypot(x, z)
    if not abs(PLUMA - BALANCIN) < d < PLUMA + BALANCIN:
        raise SystemExit(f"Error: la excavadora no llega a {tuple(round(q, 3) for q in punto)} con ataque {ataque}: el pasador del cazo quedaría a {d:.0f} mm del pie y el brazo da de 44 a 192")
    a = math.acos((PLUMA ** 2 + d * d - BALANCIN ** 2) / (2 * PLUMA * d))
    b = math.acos((PLUMA ** 2 + BALANCIN ** 2 - d * d) / (2 * PLUMA * BALANCIN))
    pl, ba = math.degrees(math.atan2(z, x) + a), 180 - math.degrees(b)
    ca = (pl - ba - ataque + 115) % 360 - 115
    return dict(torre=math.degrees(math.atan2(p.y, p.x)), pluma=pl, balancin=ba, cazo=ca)


def donde(exc, que="dientes", t=None):
    """El punto del mundo donde están los «dientes», el «hueco» del cazo o el «asiento», en el segundo t (o ahora)."""
    s = bpy.context.scene
    if t is not None:
        f = 1 + t * FPS
        s.frame_set(int(f), subframe=f % 1)
    bpy.context.view_layer.update()
    return exc[que].matrix_world.translation.copy()


def cuelga(exc, o, de="hueco", en=(0, 0, 0), gira=(0, 0, 0)):
    """Cuelga `o` del cazo y se va con él. En «hueco», z sale por la boca del cazo y `en` va en metros desde el centro."""
    o.parent = exc[de]
    o.matrix_parent_inverse.identity()
    o.location, o.rotation_euler = en, [math.radians(g) for g in gira]
    return o


def avanza(exc, t0, t1, metros):
    """La máquina anda `metros` hacia donde mira, de t0 a t1, con las cadenas rodando."""
    k = exc.scale[0]
    a, g = exc.location.copy(), exc.rotation_euler[2]
    r = exc["rodado"]
    for t, d in ((t0, 0), (t1, metros)):
        clave(exc, t, location=a + Vector((math.cos(g), math.sin(g), 0)) * d)
        exc["rodado"] = r + d / mm / k
        exc.keyframe_insert('["rodado"]', frame=1 + t * FPS)


def rotula(exc, texto, fuente="/System/Library/Fonts/Supplemental/Georgia Italic.ttf", alto=9, tinta="#1A1712"):
    """Un nombre pintado en los dos costados: en la puerta de la cabina (izquierda) y en la caja de herramientas (derecha). Caben unos 22 mm."""
    m = liso(tinta, .5, nombre="exc-tinta")
    for en, g in (((20, 44.72, 14), 180), ((10, -44.46, 14), 0)):
        o = letras(texto, fuente, alto * mm, m, Vector(en) * mm, (90, 0, g), grueso=.00008)
        o.parent = exc["torre"]


# ── la carga: fichas de latón dentro del cazo ──────────────────────────


def _interior():
    """El cazo por dentro como cajas macizas, en el espacio de «hueco» y en metros, para que las fichas choquen con él."""
    H = _red([(9.5, -1.6), (-5.4, 18.4, 13), (-7.6, 37.4, 14), (29, 38.8)], 6)
    A = _mete(H, 1.9, False) if _mete(H, 1.9, False)[6].x > H[6].x else _mete(H, -1.9, False)
    B = [a + (h - a) * 4 for a, h in zip(A, H)]
    A, B = A + [Vector((39, 39.4))], B + [Vector((39, 46))]
    g = math.radians(BOCA)

    def pasa(x, y, z):
        x, z = x - FONDO[0], z - FONDO[1]
        return ((x * math.cos(g) - z * math.sin(g)) * mm, y * mm, (x * math.sin(g) + z * math.cos(g)) * mm)
    C = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    fijos = [([pasa(q.x, y, q.y) for q in (a, b, d, e) for y in (-24, 24)], C, None, "CONVEX_HULL") for a, b, d, e in zip(A, A[1:], B, B[1:])]
    boca = [(9.5, -1.6), (-12, 18), (-12, 44), (29, 38.8)]
    for y in (-18.6, 18.6):
        fijos.append(([pasa(q[0], w, q[1]) for q in boca for w in (y, y * 1.4)], C, None, "CONVEX_HULL"))
    return fijos


def simula_carga(c, n=430):
    """Echa fichas en el cazo hasta colmarlo y guarda cómo quedan (piezas/datos/excavadora-carga.npz). Se corre una sola vez."""
    from piezas import fichas as Fi
    P, Q = Fi.al_azar(n, (-.002, 0, .004), (.020, .027), 3)
    P, Q = Fi.simula(P, Q, _interior(), 130, bote=.08)
    p, q = P[-1], Q[-1]
    ok = (p[:, 2] > -.02) & (abs(p[:, 1]) < .0184) & (abs(p[:, 0]) < .0205)
    orden = p[ok][:, 2].argsort()
    print("MONTADA la carga: quedan", int(ok.sum()), "de", n, "alto", p[ok][:, 2].min(), p[ok][:, 2].max(), flush=True)
    Fi.guarda("excavadora-carga", p[ok][orden][None], q[ok][orden][None])
    prueba_carga(c)


def carga(exc, n=None):
    """El cazo colmado de fichas de latón (las `n` del fondo, o todas). Van pegadas al cazo: que mire arriba, ataque de −215 a −245."""
    from piezas import fichas as Fi
    P, Q, _ = Fi.lee("excavadora-carga")
    return cuelga(exc, Fi.monton("exc-carga", P[:, :n], Q[:, :n]))


# ── pruebas ────────────────────────────────────────────────────────────
def _planos(c, *cs):
    """Varias cámaras en una sola prueba, repartidas por igual en lo que dura: montar una vez, mirar muchas."""
    for k, (en, a, lente, f, enf) in enumerate(cs):
        m = bpy.context.scene.timeline_markers.new(f"p{k}", frame=1 + round(k * (c.n - 1) / max(1, len(cs) - 1)))
        m.camera = camara(en, a, lente, f, enf)


def prueba_entera(c):
    """De tres cuartos y, en la segunda foto, el cazo de cerca."""
    plato("nogal", hacia=(.03, 0, .04))
    excavadora((-.03, .03, 0), -22, pluma=46, balancin=118, cazo=75)
    _planos(c, ((.10, -.62, .20), (.03, 0, .055), 72, 5.6, (.02, -.03, .06)), ((.20, -.30, .13), (.085, -.02, .045), 85, 4, (.085, -.03, .05)))


def prueba_todo(c):
    """Seis planos para mirarla entera de una vez: ./maqueta prueba piezas/excavadora.py prueba_todo 0 .2 .4 .6 .8 1"""
    plato("nogal", hacia=(.02, 0, .05))
    e = excavadora((-.05, .03, 0), 0)
    for k, q in enumerate((dict(torre=-20, pluma=46, balancin=118, cazo=75), dict(torre=0, pluma=35, balancin=80, cazo=20), dict(torre=130, pluma=48, balancin=120, cazo=90),
                           alcanza(e, (.09, .03, .03), -85), dict(torre=0, pluma=45, balancin=100, cazo=130), dict(torre=25, pluma=60, balancin=140, cazo=140))):
        q["torre"] = (-20, 0, 130, 0, 0, 25)[k]
        for d in (-.03, .03):
            postura(e, k * c.dura / 5 + d, **q)
    _planos(c, ((.10, -.62, .20), (.0, 0, .055), 72, 5.6, (.0, -.03, .06)), ((.05, -.66, .10), (.03, .03, .075), 62, 5.6, None), ((-.42, -.42, .24), (-.05, .03, .06), 72, 5.6, (-.07, -.02, .06)),
            ((.22, -.28, .10), (.07, .02, .035), 85, 4, (.07, .01, .04)), ((.16, -.28, .14), (.06, .03, .10), 85, 4, (.06, .02, .1)), ((.10, -.26, .06), (-.02, .0, .028), 85, 4, (-.02, -.02, .02)))


def prueba_cazo(c):
    """Primerísimo plano: el cazo enorme baja sobre un sobre de cartas diminuto."""
    plato("nogal", hacia=(.02, 0, .02))
    recorte("sobre", [redondo(.030, .020, .0006, 3)], .0009, papel("#EFE3CB"), (.075, 0, .0006), (0, 0, 8))
    e = excavadora((-.075, .012, 0), 0)
    postura(e, 0, **alcanza(e, (.078, 0, .052), -78))
    postura(e, c.dura, **alcanza(e, (.072, 0, .004), -105))
    camara((.17, -.33, .10), (.064, 0, .030), 85, 4, (.07, -.018, .03))


def prueba_carga(c):
    """El cazo sale cargado de fichas de latón."""
    from piezas import fichas as Fi
    plato("nogal", hacia=(.06, 0, .06))
    e = excavadora((-.075, .012, 0), 0)
    carga(e)
    postura(e, 0, **alcanza(e, (.015, .012, .040), -228, FONDO))
    postura(e, c.dura, **alcanza(e, (.012, .012, .068), -240, FONDO))
    Fi.brillos((.02, 0, .06))
    camara((.10, -.29, .20), (.008, 0, .066), 85, 4, (.012, -.008, .07))


def prueba_espalda(c):
    """Por detrás y desde la cabina, con la torre girada."""
    plato("cemento", hacia=(0, 0, .04))
    excavadora((.02, .02, 0), 205, torre=-30, pluma=40, balancin=105, cazo=95)
    camara((-.12, -.52, .19), (0, 0, .055), 72, 5.6, (.02, -.03, .06))


def prueba_brazo(c):
    """Macro del varillaje y los cilindros, con el cazo abriéndose y cerrándose."""
    plato("nogal", hacia=(.05, 0, .08))
    e = excavadora((-.08, 0, 0), 0)
    for t, k in ((0, -25), (c.dura, 135)):
        postura(e, t, pluma=42, balancin=95, cazo=k)
    camara((.14, -.34, .15), (.085, 0, .105), 80, 4.5, (.09, -.01, .1))
    print("MONTADA cilindros:", [[round((e[a].matrix_world.translation).length, 3)] for a in ("dientes",)])


def prueba_anda(c):
    """Anda 4 cm con las cadenas rodando; en macro."""
    plato("nogal", hacia=(0, 0, .02))
    e = excavadora((-.04, .03, 0), 0)
    avanza(e, 0, c.dura, .04)
    camara((.10, -.30, .07), (.02, 0, .026), 85, 4, (.02, -.02, .02))


def comprueba(c):
    """Sin foto bonita: mide que `alcanza` deja los dientes donde se pide y que los vástagos no se salen de su camisa."""
    plato("nogal")
    e = excavadora((-.05, .03, 0), 33, escala=1.2)
    peor = 0
    for p in ((.10, .04, .002), (.05, .12, .03), (.02, .10, .08)):
        for a in (-80, -110, -150, -200):
            try:
                q = alcanza(e, p, a)
            except SystemExit as x:
                print("MONTADA", x)
                continue
            postura(e, None, **q)
            fuera = {k: round(v) for k, v in q.items() if k in TOPES and not TOPES[k][0] <= v <= TOPES[k][1]}
            d = (donde(e) - Vector(p)).length * 1000
            print("MONTADA", p, a, {k: round(v) for k, v in q.items()}, "error", round(d, 2), "mm", "FUERA " + str(fuera) if fuera else "")
    camara((.1, -.6, .2), (0, 0, .05), 70, 5)
