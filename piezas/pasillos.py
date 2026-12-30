"""El palacio imposible: pasillos con bóveda, puertas de cuarterones, la pared de puertas a medida y la fachada de páginas web.

Todo en metros de verdad. El pasillo corre hacia +y, su suelo es z = 0 y x = 0 es el eje de la fuga.
Escenas: trabajo, rentable, medida, paginas.
"""
import numpy as np
import taller
from sitios import camina
from taller import *

ORO = "#C99A3B"
LADO, LARGO, IMPOSTA = 1.7, 3.4, 3.8  # medio ancho del pasillo, largo de un tramo, altura a la que arranca la bóveda


# ── materiales ─────────────────────────────────────────────────────────
def _una(nombre, hace):
    m = D.materials.get(nombre)
    if not m:
        m = hace()
        m.name = nombre
    return m


def tex(nombre, textura, mide, hondo=.006, tono=.5, **k):
    """Una textura fotografiada para piezas de metros: por cajas y con el relieve más hondo que en miniatura."""
    def hace():
        m = foto(textura, mide, caja=True, **k)
        for n in m.node_tree.nodes:
            if n.type == "BUMP":
                n.inputs["Distance"].default_value = hondo
            if n.type == "HUE_0.92":
                n.inputs["Hue"].default_value = tono
        return m
    return _una(nombre, hace)


yeso = lambda: tex("yeso", "white_plaster_02", 2.9, .010, 0.480, oscuro=1.45, satura=0.92)
piedra = lambda: tex("piedra", "sandstone_blocks_04", 3.1, .008, oscuro=1.05, satura=.34)
sillar = lambda: tex("sillar", "marble_01", 2.4, .01, oscuro=1.0, satura=.42)
nogal = lambda: tex("nogal", "dark_wood", 1.3, .001, gira=90, oscuro=.5, satura=.5, brillo=(.28, .5))
losa_clara = lambda: tex("losa clara", "sandstone_blocks_04", 2.3, .0006, oscuro=1.1, satura=.3, brillo=(.12, .34))
losa_negra = lambda: _una("losa negra", lambda: liso("#24201C", .2, mancha=.5, grano=30))
dorado = lambda: _una("dorado", lambda: liso(ORO, .26, 1.0, mancha=.25, grano=60))
negro = lambda: _una("hierro", lambda: liso("#15120F", .55))


def brilla(nombre, color, fuerza):
    def hace():
        m = liso("#000000", 1)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb(color), fuerza
        return m
    return _una(nombre, hace)


def fondo_dorado():
    """El fondo de los cuartos: algo de luz propia y el resto, la que le den. Así lleva degradado y no es un cartel."""
    def hace():
        m = liso("#B98A44", .9, mancha=.25, grano=12)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#E59A24"), .6
        return m
    return _una("fondo dorado", hace)


def bruma(color="#8A6A44", desde=8, hasta=60, tope=.6, fuerza=1.0):
    """Aire: lo lejano se va fundiendo con un color. Un degradado por distancia en cada material, no humo. Se llama al final, cuando ya está todo hecho."""
    for m in list(D.materials):
        if not m.node_tree or m.name.startswith("mota"):
            continue
        N, L = m.node_tree.nodes, m.node_tree.links
        o = next((n for n in N if n.type == "OUTPUT_MATERIAL"), None)
        if not o or not o.inputs["Surface"].links:
            continue
        s = o.inputs["Surface"].links[0].from_socket
        c, r, e, x = [N.new("ShaderNode" + q) for q in ("CameraData", "MapRange", "Emission", "MixShader")]
        r.interpolation_type = "SMOOTHSTEP"
        for q, v in (("From Min", desde), ("From Max", hasta), ("To Min", 0), ("To Max", tope)):
            r.inputs[q].default_value = v
        e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), fuerza
        L.new(c.outputs["View Distance"], r.inputs[0])
        L.new(r.outputs[0], x.inputs[0])
        L.new(s, x.inputs[1])
        L.new(e.outputs[0], x.inputs[2])
        L.new(x.outputs[0], o.inputs["Surface"])
        if not m.name.startswith("luz"):
            m.cycles.emission_sampling = "NONE"


def cielo(color="#FFD9A8", fuerza=.05):
    w = bpy.context.scene.world
    w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND") if any(n.type == "BACKGROUND" for n in w.node_tree.nodes) else None
    if not b:
        N = w.node_tree.nodes
        b, o = N.new("ShaderNodeBackground"), N.new("ShaderNodeOutputWorld")
        w.node_tree.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value, b.inputs[1].default_value = rgb(color), fuerza


def sol(hacia, w=20, k=3900, blando=.8):
    """El sol de la tarde, en la dirección `hacia`."""
    l = D.lights.new("sol", "SUN")
    l.energy, l.color, l.angle = w, kelvin(k), math.radians(blando)
    o = D.objects.new("sol", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(hacia).to_track_quat("-Z", "Y").to_euler()
    return o


def lampara(en, a, w, tam, k=0, alto=None):
    """Un foco que alumbra y no se ve. Sin temperatura, da la luz dorada de la casa."""
    o = foco(en, a, w, tam, k or 3000, alto)
    if not k:
        o.data.color = (1, .60, .19)
    o.visible_camera = o.visible_glossy = False
    return o


def perfila(en, a, w, tam=1.5, k=4600, que=("abrigo", "cabeza")):
    """Una luz que solo toca a las figuras: les saca los pliegues sin aclarar el sitio. Se llama después de ponerlas."""
    g = D.collections.get("figuras") or D.collections.new("figuras")
    for o in D.objects:
        if o.name.split(".")[0] in que and o.name not in g.objects:
            g.objects.link(o)
    l = lampara(en, a, w, tam, k)
    l.light_linking.receiver_collection = g
    return l


# ── albañilería: muchas piezas en una sola malla ───────────────────────
class Obra:
    def __init__(s):
        s.b, s.mats = bmesh.new(), []

    def _mete(s, t, mat, M=None):
        if mat not in s.mats:
            s.mats.append(mat)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        for f in t.faces:
            f.material_index = s.mats.index(mat)
        me = D.meshes.new("t")
        t.to_mesh(me)
        t.free()
        if M:
            me.transform(M)
        s.b.from_mesh(me)
        D.meshes.remove(me)

    def caja(s, x0, x1, y0, y1, z0, z1, mat, r=.012, M=None):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1)
        for v in t.verts:
            v.co = ((x0, x1)[v.co.x > 0], (y0, y1)[v.co.y > 0], (z0, z1)[v.co.z > 0])
        if r:
            bmesh.ops.bevel(t, geom=t.edges[:], offset=r, segments=2, affect="EDGES", profile=.5)
        s._mete(t, mat, M)

    def tira(s, pts, y0, y1, mat, M=None):
        """Una moldura: el perfil [(x, z)…] corrido de y0 a y1."""
        t = bmesh.new()
        a, b = [[t.verts.new((x, y, z)) for x, z in pts] for y in (y0, y1)]
        for i in range(len(pts) - 1):
            t.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        s._mete(t, mat, M)

    def arco(s, r0, r1, a0, a1, y0, y1, z, mat, n=40):
        """Un trozo de anillo de bóveda: de los grados a0 a a1, entre los radios r0 y r1."""
        t = bmesh.new()
        q = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            q.append([t.verts.new((r * math.cos(a), y, z + r * math.sin(a))) for r, y in ((r0, y0), (r0, y1), (r1, y1), (r1, y0))])
        for p, w in zip(q, q[1:]):
            for j in range(4):
                t.faces.new((p[j], p[(j + 1) % 4], w[(j + 1) % 4], w[j]))
        s._mete(t, mat)

    def corta(s, contornos, grueso, mat, M=None, r=.01):
        """Un muro o un marco recortado (los contornos de dentro hacen hueco). Tumbado en el plano XY, centrado en su grueso."""
        o = recorte("t", contornos, grueso, None, r=r)
        o.data.bevel_resolution = 2
        bpy.context.view_layer.update()
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = D.meshes.new_from_object(e)
        t = bmesh.new()
        t.from_mesh(me)
        D.meshes.remove(me)
        c = o.data
        D.objects.remove(o)
        D.curves.remove(c)
        bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-5)
        s._mete(t, mat, M)

    def fin(s, nombre, angulo=32):
        me = D.meshes.new(nombre)
        s.b.to_mesh(me)
        s.b.free()
        for m in s.mats:
            me.materials.append(m)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(angulo))
        return me


def pared_(lado, x=0):
    """De un dibujo tumbado (x, y) a la pared del pasillo: x pasa a ser el fondo (y), y pasa a ser la altura."""
    return Matrix(((0, 0, lado, lado * (LADO + x)), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


FRENTE = lambda y=0, x=0, z=0: Matrix(((1, 0, 0, x), (0, 0, -1, y), (0, 1, 0, z), (0, 0, 0, 1)))  # de un dibujo tumbado a una pared que mira a la cámara


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def medio_punto(cx, ancho, y0, imposta, mas=0, n=28):
    """Un hueco con arco de medio punto. `mas` lo agranda por igual."""
    r = ancho / 2 + mas
    return [(cx - r, y0 - (mas if y0 > .05 else 0)), (cx + r, y0 - (mas if y0 > .05 else 0))] + [(cx + r * math.cos(math.pi * i / n), imposta + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def coloca(nombre, me, en=(0, 0, 0), gira=(0, 0, 0)):
    return obj(nombre, me, None, en, gira)


PUERTA = (1.12, 2.42)  # el hueco


def lado_tramo(lado, que):
    """Un lado de un tramo de pasillo. que: ventana, puerta o ciego."""
    s, c = Obra(), LARGO / 2
    muro = [rect(0, LARGO, 0, IMPOSTA + .3)]
    if que == "ventana":
        muro.append(medio_punto(c, 1.44, 1.12, 2.62))
        s.corta([medio_punto(c, 1.44, 1.12, 2.62, .17), medio_punto(c, 1.44, 1.12, 2.62)], .1, piedra(), pared_(lado, .0), .02)
        s.caja(*sorted((lado * (LADO - .14), lado * (LADO + .3))), c - .98, c + .98, 1.0, 1.10, piedra(), .02)
        x = sorted((lado * (LADO + .40), lado * (LADO + .45)))
        for y in (c - .24, c + .24):
            s.caja(*x, y - .022, y + .022, 1.1, 3.4, negro(), 0)
        for z in (1.62, 2.12, 2.62):
            s.caja(*x, c - .74, c + .74, z - .02, z + .02, negro(), 0)
    elif que == "puerta":
        a, h = PUERTA
        muro[0] = [(0, 0), (c - a / 2, 0), (c - a / 2, h), (c + a / 2, h), (c + a / 2, 0), (LARGO, 0), (LARGO, IMPOSTA + .3), (0, IMPOSTA + .3)]
        f = lambda m: [(c - a / 2 - m, 0), (c - a / 2 - m, h + m), (c + a / 2 + m, h + m), (c + a / 2 + m, 0)]
        for m, g in ((.19, .07), (.12, .12), (.05, .09)):
            s.corta([f(m) + f(0)[::-1]], g, piedra(), pared_(lado, .0), .012)
        s.caja(*sorted((lado * (LADO - .20), lado * (LADO + .1))), c - a / 2 - .30, c + a / 2 + .30, h + .30, h + .37, piedra(), .02)
        s.caja(*sorted((lado * (LADO - .13), lado * (LADO + .1))), c - a / 2 - .24, c + a / 2 + .24, h + .22, h + .30, piedra(), .02)
        s.corta([rect(c - .72, c + .72, h + .50, h + 1.0), rect(c - .66, c + .66, h + .56, h + .94)], .05, piedra(), pared_(lado), .012)
    s.corta(muro, .5, yeso(), pared_(lado, .25), .008)
    libre = [(0, LARGO)] if que != "puerta" else [(0, c - PUERTA[0] / 2 - .19), (c + PUERTA[0] / 2 + .19, LARGO)]
    q = lambda ps: [(lado * (LADO - d), z) for d, z in ps]
    for y0, y1 in libre:  # zócalo, panel y su moldura
        s.tira(q([(.0, .86), (.02, .87), (.05, .89), (.055, .92), (.03, .94), (.0, .95)]), y0, y1, piedra())
        s.caja(*sorted((lado * (LADO - .06), lado * (LADO + .02))), y0, y1, 0, .2, piedra(), .015)
        m0, m1 = max(y0, .24) + .1, min(y1, LARGO - .24) - .1
        if m1 - m0 > .3:
            s.corta([rect(m0, m1, .29, .78), rect(m0 + .05, m1 - .05, .34, .73)], .05, piedra(), pared_(lado), .01)
    # pilastra (a caballo entre dos tramos), capitel y cornisa
    for d, h0, h1, a in ((.20, 0, .30, .29), (.17, .30, .38, .26), (.13, .36, IMPOSTA - .5, .22), (.16, IMPOSTA - .52, IMPOSTA - .46, .25), (.15, IMPOSTA - .46, IMPOSTA - .32, .235), (.2, IMPOSTA - .32, IMPOSTA - .24, .29)):
        s.caja(*sorted((lado * (LADO - d), lado * (LADO + .05))), -a, a, h0, h1, piedra(), .014)
    s.tira(q([(0, IMPOSTA - .26), (.03, IMPOSTA - .25), (.04, IMPOSTA - .2), (.10, IMPOSTA - .15), (.16, IMPOSTA - .12), (.22, IMPOSTA - .1), (.22, IMPOSTA - .03), (.18, IMPOSTA), (0, IMPOSTA + .01)]), 0, LARGO, piedra())
    return s.fin(f"lado-{que}{lado}")


def techo_suelo(semilla=1):
    s, R = Obra(), random.Random(semilla)
    s.arco(LADO, LADO + .3, 0, 180, 0, LARGO, IMPOSTA, yeso())
    s.arco(LADO - .15, LADO + .02, 0, 180, -.22, .22, IMPOSTA, piedra())
    s.arco(LADO - .19, LADO + .02, 0, 180, -.13, .13, IMPOSTA, piedra())
    for a in (36, 72, 108, 144):
        s.arco(LADO - .07, LADO + .02, a - 3, a + 3, 0, LARGO, IMPOSTA, piedra(), 3)
    n, l = 8, LARGO / 8
    for i in range(n):
        for j in range(n):
            x, y = -LADO + i * l, j * l
            M = Matrix.Translation((x + l / 2, y + l / 2, 0)) @ Euler([math.radians(R.gauss(0, .10)) for _ in "xy"] + [0]).to_matrix().to_4x4()
            s.caja(-l / 2 + .0015, l / 2 - .0015, -l / 2 + .0015, l / 2 - .0015, -.05, 0, (losa_clara(), losa_negra())[(i + j) % 2], .004, M)
    s.caja(-LADO, LADO, 0, LARGO, -.2, -.012, negro(), 0)
    return s.fin("techo-suelo")


def pasillo(n=14, izq="ventana", der="puerta", desde=-1):
    a, b, c = lado_tramo(-1, izq), lado_tramo(1, der), techo_suelo()
    for k in range(desde, n):
        for me in (a, b, c):
            coloca(me.name, me, (0, k * LARGO, 0))


def hoja(ancho=PUERTA[0], alto=PUERTA[1], filas=((.12, .62), (.76, 1.62), (1.74, 2.30))):
    """Una hoja de cuarterones, tumbada: el alto corre por x (así la veta va de arriba abajo), el ancho por y desde la bisagra, y mira a los dos lados."""
    n = f"hoja-{ancho}-{alto}"
    if n in D.meshes:
        return D.meshes[n]
    s, m, c = Obra(), .11, ancho / 2
    hs = [rect(a * alto / 2.42, b * alto / 2.42, y0, y1) for a, b in filas for y0, y1 in ((m, c - m / 2), (c + m / 2, ancho - m))]
    s.corta([rect(.006, alto - .006, .004, ancho - .004), *hs], .048, nogal(), None, .006)
    for (x0, y0), _, (x1, y1), _ in hs:
        s.caja(x0 - .01, x1 + .01, y0 - .01, y1 + .01, -.010, .010, nogal(), 0)
        for z in (-1, 1):
            s.caja(x0 + .045, x1 - .045, y0 + .045, y1 - .045, *sorted((0, z * .020)), nogal(), .009)
    for z in (-1, 1):  # pomo y placa
        s.caja(alto * .40, alto * .40 + .20, ancho - .085, ancho - .035, *sorted((z * .02, z * .028)), dorado(), .003)
        t = bmesh.new()
        bmesh.ops.create_uvsphere(t, u_segments=20, v_segments=12, radius=.033)
        s._mete(t, dorado(), Matrix.Translation((alto * .40 + .12, ancho - .06, z * .075)))
        s.caja(alto * .40 + .11, alto * .40 + .13, ancho - .07, ancho - .05, *sorted((0, z * .06)), dorado(), 0)
    return s.fin(n)


def puerta(lado, y, fondo=.06, hoja_=None, bisagra=1):
    """Una puerta puesta en su hueco del pasillo. bisagra: 1 en el lado de allá, −1 en el de acá. Devuelve el eje: girar(p, t, grados)."""
    a = PUERTA[0]
    e = D.objects.new("eje", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (lado * (LADO + fondo), y + LARGO / 2 + bisagra * a / 2, 0)
    o = coloca("hoja", hoja_ or hoja())
    # local x → arriba, local y → hacia el otro quicio
    o.matrix_local = Matrix(((0, 0, 1, 0), (0, -bisagra, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    o.parent = e
    e["abre"] = -lado * bisagra
    return e


def girar(e, t, grados, dura=.45):
    """Abre (o cierra) con peso: arranca despacio, corre y se queda casi quieta, sin pararse nunca del todo."""
    s = e["abre"]
    N = max(2, round(dura * FPS))
    clave(e, min(-.1, t - .5), rotation_euler=(0, 0, 0))
    clave(e, t, rotation_euler=(0, 0, math.radians(.15 * s)))
    for n in range(1, N + 1):
        u = n / N
        clave(e, t + n / FPS, rotation_euler=(0, 0, math.radians(s * grados * (1 - (1 - u) ** 2.6 * (1 + 1.6 * u)))))
    clave(e, t + dura + 3, rotation_euler=(0, 0, math.radians(s * (grados + 4))))
    ritmo(e, "LINEAR")


def cierre(y, abierto=True, luz_=6.0, ancho=1.9, imposta=2.5):
    """El final del pasillo: un muro con un gran arco y luz dorada detrás."""
    s = Obra()
    h = medio_punto(0, ancho, 0, imposta)
    s.corta([[(-LADO - .3, 0), h[0]] + h[:1:-1] + [h[1], (LADO + .3, 0), (LADO + .3, 6), (-LADO - .3, 6)]], .5, yeso(), FRENTE(y + .25), .01)
    for m, g in ((.24, .08), (.14, .14)):
        o = medio_punto(0, ancho, 0, imposta, m)
        s.corta([[o[0]] + o[:1:-1] + [o[1], h[1]] + h[2:] + [h[0]]], g, piedra(), FRENTE(y), .015)
    coloca("cierre", s.fin("cierre"))
    if abierto:
        s = Obra()
        s.caja(-4, 4, y + 3.0, y + 3.05, -.5, 7, brilla("luz-fondo", "#F8B850", luz_), 0)
        s.caja(-4, 4, y, y + 3.0, -.2, 0, losa_clara(), 0)
        coloca("fondo", s.fin("fondo"))


# ── figuras: siluetas de espaldas, con abrigo ──────────────────────────
def _loft(b, secs, n=36, giro=None):
    """Secciones [(x, y, z, rx, ry)…] unidas y tapadas."""
    an = [[b.verts.new((x + rx * math.cos(2 * math.pi * k / n), y + ry * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for x, y, z, rx, ry in secs]
    for p, q in zip(an, an[1:]):
        for k in range(n):
            b.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    b.faces.new(an[0][::-1])
    b.faces.new(an[-1])


def figura(en=(0, 0, 0), alto=1.76, bajo=.48, hombros=.205, cintura=.175, vuelo=.225, cabeza=1.0, hondo=.145, redonda=0, brazos=True, semilla=1, paso=.011, gira=0):
    """Una persona de espaldas (mira a +y) con abrigo oscuro. Se estira, se ensancha o se redondea sin que la cabeza cambie: así se le hace la silueta a la medida.
    bajo: a qué altura acaba el abrigo; vuelo: medio ancho del bajo; redonda: radio de la barriga (0, ninguna)."""
    H = .235 * cabeza  # la cabeza
    cue = alto - H - .015 * cabeza  # donde acaba el cuello
    ho = cue - .055 * cabeza
    b = bmesh.new()
    if redonda:
        r, zc = redonda, bajo + redonda * .93
        S = [(0, 0, zc - r * math.cos(math.pi * i / 22), max(.02, r * math.sin(math.pi * i / 22)), max(.02, r * .72 * math.sin(math.pi * i / 22))) for i in range(2, 21)]
        S.append((0, 0, cue + .01, .085 * cabeza, .08 * cabeza))
        _loft(b, S)
    else:
        z = lambda u: bajo + (ho - bajo) * u
        _loft(b, [(0, 0, z(0), vuelo, hondo * 1.12), (0, 0, z(.25), vuelo * .72 + cintura * .28, hondo * 1.06), (0, 0, z(.6), cintura, hondo * .93), (0, 0, z(.8), cintura * .35 + hombros * .65, hondo), (0, 0, z(.93), hombros, hondo * .92), (0, 0, z(1), hombros * .86, hondo * .75), (0, 0, z(1) + .035 * cabeza, hombros * .46, hondo * .58), (0, 0, cue + .012 * cabeza, .074 * cabeza, .074 * cabeza)])
    if brazos:
        for s in (-1, 1):
            q = (ho - bajo) * .74
            x = hombros * .92 if not redonda else redonda * .97
            zz = ho - .05 if not redonda else bajo + redonda * 1.35
            _loft(b, [(s * x * .93, 0, zz, .055, .06), (s * (x + .008), 0, zz - .07, .062, .068), (s * (x + .034), .0, zz - q * .5, .053, .06), (s * (x + .028), .035, zz - q * .98, .043, .05)][::-1], 20)
    me = D.meshes.new("abrigo")
    b.to_mesh(me)
    b.free()
    R = random.Random(semilla)
    abrigo = obj("abrigo", me, _una("paño", lambda: liso("#2B2520", .9, relieve=.5, grano=350, mancha=.25)))
    v = abrigo.modifiers.new("une", "REMESH")
    v.mode, v.voxel_size, v.use_smooth_shade = "VOXEL", paso, True
    v = abrigo.modifiers.new("alisa", "SMOOTH")
    v.iterations = 5
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(abrigo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    f = [(R.uniform(9, 26), R.uniform(0, 6)) for _ in range(5)]
    for v in me.vertices:  # pliegues que caen, más hondos abajo, y la abertura de atrás
        x, y, z = v.co
        a, u = math.atan2(y, x), min(1, max(0, (ho - z) / max(.1, ho - bajo)))
        w = sum(math.sin(a * k + p + z * 1.3) for k, p in f) / 5
        q = 1 + .05 * u * w - (.05 * math.exp(-((x) / .012) ** 2) if y < 0 and u > .55 else 0)
        v.co.x, v.co.y = x * q, y * q
    me.materials.clear()
    me.materials.append(D.materials["paño"])
    D.objects.remove(abrigo)
    e = D.objects.new("figura", None)
    bpy.context.scene.collection.objects.link(e)
    ps = [obj("abrigo", me)]
    s = Obra()
    pelo, piel, zapato = _una("pelo", lambda: liso("#1E140D", .6, relieve=.8, grano=250)), _una("piel", lambda: liso("#8A5E45", .6)), _una("zapato", lambda: liso("#0E0B09", .35))
    esf = lambda x, y, z, rx, ry, rz, m: (lambda t: (bmesh.ops.create_uvsphere(t, u_segments=28, v_segments=18, radius=1), s._mete(t, m, Matrix.Translation((x, y, z)) @ Matrix.Diagonal((rx, ry, rz, 1)))))(bmesh.new())
    zc = alto - H / 2
    esf(0, -.006, alto - .094 * cabeza, .083 * cabeza, .102 * cabeza, .094 * cabeza, pelo)
    esf(0, -.004, zc - .012 * cabeza, .077 * cabeza, .092 * cabeza, .088 * cabeza, pelo)
    esf(0, .014, zc - .035 * cabeza, .068 * cabeza, .085 * cabeza, .083 * cabeza, piel)
    for q in (-1, 1):
        esf(q * .082 * cabeza, .004, zc - .016 * cabeza, .012 * cabeza, .02 * cabeza, .032 * cabeza, piel)
    t = bmesh.new()
    _loft(t, [(0, 0, cue - .06, .055 * cabeza, .058 * cabeza), (0, 0, zc, .05 * cabeza, .055 * cabeza)], 24)
    s._mete(t, piel)
    if brazos and not redonda:
        for q in (-1, 1):
            esf(q * (hombros * .92 + .026), .045, ho - .05 - (ho - bajo) * .74 * 1.02 - .035, .024, .04, .062, piel)
    k = min(1.0, max(.45, bajo / .48)) if not redonda else .9
    for q in (-1, 1):
        x = q * (.09 if not redonda else redonda * .32) * (k if not redonda else 1)
        if bajo > .1:
            t = bmesh.new()
            _loft(t, [(x, 0, .05 * k, .055 * k, .06 * k), (x, 0, bajo * .6, .066 * k, .07 * k), (x, 0, bajo + .15, .085 * k, .085 * k)], 24)
            s._mete(t, D.materials["paño"])
            esf(x, .035 * k, .038 * k, .05 * k, .13 * k, .045 * k, zapato)
    ps.append(obj("cabeza", s.fin("cabeza")))
    for o in ps:
        o.parent = e
    e.location, e.rotation_euler.z = en, math.radians(gira)
    return e


# ── papeles ────────────────────────────────────────────────────────────
def _canto(color, nombre):
    """El canto de un taco de folios: rayas finísimas tumbadas."""
    def hace():
        m, t, N, L, b = taller._nuevo(nombre)
        c, p, r, h, q, z = [N.new("ShaderNode" + x) for x in ("TexCoord", "Mapping", "TexNoise", "HueSaturation", "MapRange", "Bump")]
        p.inputs["Scale"].default_value = (2.5, 2.5, 420)
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = 1, 4
        h.inputs["Color"].default_value = rgb(color)
        for a, v in (("From Min", .32), ("From Max", .62), ("To Min", .42), ("To Max", 1.05)):
            q.inputs[a].default_value = v
        z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .5, .002
        for a, d in ((c.outputs["Object"], p.inputs[0]), (p.outputs[0], r.inputs["Vector"]), (r.outputs[0], q.inputs[0]), (q.outputs[0], h.inputs["Value"]), (h.outputs[0], b.inputs["Base Color"]), (r.outputs[0], z.inputs["Height"]), (z.outputs[0], b.inputs["Normal"])):
            L.new(a, d)
        b.inputs["Roughness"].default_value = .9
        return m
    return _una(nombre, hace)


def torre(alto, semilla, ancho=.34, largo=.46):
    """Una torre de papeles: tacos, carpetas y folios que asoman, cada uno puesto de cualquier manera."""
    R, s, z = random.Random(semilla), Obra(), 0
    ms = [_canto("#E9DFC9", "canto 1"), _canto("#D9C9A6", "canto 2"), _canto("#F2ECDF", "canto 3")]
    carpeta = [_una("carpeta 1", lambda: liso("#8B6A40", .8)), _una("carpeta 2", lambda: liso("#4A3A2B", .8))]
    dx = dy = 0
    while z < alto:
        k = R.random()
        g = R.uniform(.018, .06) if k < .66 else (.0035 if k < .82 else R.uniform(.004, .012))
        dx, dy = dx * .9 + R.gauss(0, .008), dy * .9 + R.gauss(0, .008)
        a = R.gauss(0, 2.2) if k < .82 else R.gauss(0, 11)
        w, l = (ancho, largo) if k < .66 or k >= .82 else (ancho + .035, largo + .03)
        w, l = (w * R.uniform(.88, 1), l * R.uniform(.88, 1)) if k < .82 else (.21 * 1.3, .297 * 1.35)
        M = Matrix.Translation((dx + (R.gauss(0, .02) if k >= .82 else 0), dy, z)) @ Euler((0, 0, math.radians(a))).to_matrix().to_4x4()
        s.caja(-w / 2, w / 2, -l / 2, l / 2, 0, g * .985, R.choice(carpeta) if .66 <= k < .82 else R.choice(ms), 0, M)
        z += g
    return s.fin(f"torre-{semilla}"), z


def ligero(rebotes=4):
    """Menos rebotes de luz: no se nota y la foto tarda la mitad."""
    q = bpy.context.scene.cycles
    q.max_bounces, q.diffuse_bounces, q.glossy_bounces, q.adaptive_threshold, q.adaptive_min_samples = rebotes, 2, rebotes - 2, .08 if rebotes > 3 else .13, 8


# ── escenas ────────────────────────────────────────────────────────────
def trabajo(c):
    """«porque te AHORRA mucho trabajo»: el pasillo, tapado de papeles hasta la bóveda; en «ahorra» se hunden en el suelo y queda libre."""
    t0 = c.en("ahorra", si_no=.42)
    pasillo(13)
    cierre(13 * LARGO, luz_=3)
    for k in range(-1, 13):
        puerta(1, k * LARGO)
    y0 = 6.3
    T = [torre(h, i + 1) for i, h in enumerate((5.35, 4.9, 4.4, 3.7, 3.0, 2.3, 1.5))]
    R = random.Random(4)
    N = round(c.dura * FPS)
    for f in range(9):
        for i in range(8):
            x = (i - 3.5) * .415
            tope = IMPOSTA + math.sqrt(max(.01, (LADO - .05) ** 2 - (abs(x) + .22) ** 2)) - .1
            quiere = tope if f else R.choice((1.5, 2.3, 3.0, 3.7)) * (1 if i not in (3, 4) else .8)
            if f == 1:
                quiere = tope - R.uniform(.2, 1.3)
            me, h = min((q for q in T if q[1] <= tope + .05), key=lambda q: abs(q[1] - quiere + R.uniform(0, .5)))
            y = y0 + f * (.56 if f < 4 else 1.5) - (0 if f < 4 else 2.8) + R.uniform(-.05, .05)
            o = coloca("torre", me, (x + R.uniform(-.015, .015), y, 0), (R.gauss(0, .35), R.gauss(0, .35), R.choice((0, 180)) + R.gauss(0, 4)))
            sale, g = t0 - .03 + .028 * f + R.uniform(0, .10), 25 + R.uniform(-4, 5)
            for n in range(N + 1):
                t = n / FPS
                q = max(0, t - sale)
                clave(o, t, location=(o.location.x if n else o.location.x, y, -min(h + .4 + t * .01, .5 * g * q * q) + .0012 * math.sin(n * 2.1 + i) * (t < sale) + .0008 * (n % 2)))
            ritmo(o, "LINEAR")
    # folios sueltos: por el suelo, y los que se quedan en el aire al hundirse todo
    fo = recorte("folio", [rect(-.115, .115, -.16, .16)], .0008, papel("#EFE6D2"), r=.0001)
    fm = D.meshes.new_from_object(fo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(fo)
    bm = bmesh.new()
    bm.from_mesh(fm)
    for ax in (0, 1):
        for q in np.arange(-.14, .15, .035):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(q, 0, 0) if ax else (0, q, 0), plane_no=(1, 0, 0) if ax else (0, 1, 0), dist=1e-6)
    for v in bm.verts:
        v.co.z += .9 * v.co.x ** 2 + .5 * (v.co.y + .1) ** 2 * (1 if v.co.y > -.1 else 0)
    bm.to_mesh(fm)
    for p in fm.polygons:
        p.use_smooth = True
    for i in range(16):
        x, y = R.uniform(-1.4, 1.4), y0 - R.uniform(.35, 1.5)
        if abs(x) > .45:
            coloca("folio", fm, (x, y, .003 + .001 * i), (0, 0, R.uniform(0, 360)))
    for i in range(22):
        o = coloca("folio", fm)
        x, y, z, w, p = R.uniform(-1.3, 1.3), y0 + R.uniform(.25, 5), R.uniform(1.8, 3.9), R.uniform(2, 4), R.uniform(0, 6)
        for n in range(N + 1):
            t = n / FPS
            q = max(0, t - t0 - .12)
            cae = .75 * q + .18 * math.sin(w * q * 2)
            clave(o, t, location=(x + .22 * math.sin(w * q + p) - .22 * math.sin(p) + .001 * (n % 2), y, max(.02, z - cae)), rotation_euler=(.7 * math.sin(w * q * 1.3 + p), .8 * math.cos(w * q + p), p + q * 1.5))
        ritmo(o, "LINEAR")
    figura((0, y0 - 1.75, 0))
    sol((1, .32, -.78), 30, 4500)
    cielo("#FFE3C4", .95)
    lampara((0, -1.5, 3.2), (0, 6, 1.6), 22, 1.6, 5000)
    camina(c, (0, -1.7, 1.42), (0, 40, 1.72), lente=27, f=4, enfoca=(0, y0 - 1.6, 1.4), anda=.8)
    perfila((-2.6, y0 - 4.4, 3.2), (0, y0 - 1.7, 1.1), 45)
    bruma("#DDAA74", 9, 55, .55, .62)
    ligero(3)


def rentable(c):
    """«cómo hacerla RENTABLE»: pasillo a oscuras, puertas cerradas a los dos lados; se abren una detrás de otra hacia el fondo y entra la luz dorada."""
    n = 11
    pasillo(n, "puerta", "puerta")
    y1 = n * LARGO
    cierre(y1, luz_=1.7)
    s = Obra()  # la habitación de detrás de cada puerta
    s.caja(-.5, 1.9, -.2, LARGO + .2, -.1, -.0015, losa_clara(), 0)
    s.caja(1.9, 1.95, -.2, LARGO + .2, 0, 3.2, brilla("luz-cuarto", "#E8921E", 1.6), 0)
    for y in (LARGO / 2 - .97, LARGO / 2 + .97):
        s.caja(0, 1.9, y - .02, y + .02, 0, 3.2, _una("oro mate", lambda: liso("#A87A34", .9, mancha=.2, grano=20)), 0)
    cuarto = s.fin("cuarto")
    fin = c.en("rentable", si_no=.5 * c.dura) + .12
    paso = max(.02, fin / (n - 1))
    for k in range(n):
        for s_ in (-1, 1):
            girar(puerta(s_, k * LARGO, .03), -.09 + paso * k + (.012 if s_ > 0 else 0), 158, .5)
            coloca("cuarto", cuarto, (s_ * (LADO + .5), k * LARGO + (0 if s_ > 0 else LARGO), 0), (0, 0, 0 if s_ > 0 else 180))
            y = (k + .5) * LARGO
            if k < 8:
                lampara((s_ * (LADO + 1.85), y - .55, 2.25), (-s_ * 1.3, y + .8, .35), 150, .3, 0, .3)
    # la puerta del fondo: dos hojas que se abren al final
    h = medio_punto(0, 1.9, 0, 2.5)
    for s_ in (-1, 1):
        q = Obra()
        q.corta([[(z, .95 - x) for x, z in [(.004, .01), (.94, .01), *h[2:16], (.004, 3.445)]]], .05, nogal())
        o = coloca("hoja-fondo", q.fin("hoja-fondo"))
        e = D.objects.new("eje", None)
        bpy.context.scene.collection.objects.link(e)
        e.location = (s_ * .95, y1 + .12, 0)
        o.matrix_local = Matrix(((0, -s_, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
        o.parent = e
        e["abre"] = -s_
        girar(e, fin - .1, 95, .4)
    lampara((0, -2, 3.4), (0, 9, 1.4), 70, 1.8, 4700)
    cielo("#FFDDB4", .03)
    camina(c, (0, -1.5, 1.45), (0, 40, 1.72), lente=27, f=4, enfoca=(0, 5, 1.4), anda=.9)
    bruma("#B07C50", 8, 50, .4, .16)
    ligero(3)


# las cuatro puertas a medida: dónde está el centro y su contorno, agrandado `m` por igual
def _forma(cual, m=0):
    if cual == "triangulo":
        a, h = .92, 2.62
        k = math.hypot(a, h)
        d = m * k / h
        return [(-a - d - m * a / h, -0.0), (a + d + m * a / h, -0.0), (0, h + m * k / a)]
    if cual == "alta":
        return [(-.45 - m, 0), (.45 + m, 0), (.45 + m, 4.35 + m), (-.45 - m, 4.35 + m)]
    if cual == "enana":
        w, h = .37 + m, .78
        return [(-w, 0), (w, 0)] + [(w * math.cos(math.pi * i / 24), h + w * math.sin(math.pi * i / 24)) for i in range(25)]
    r = .90 + m
    a0 = -math.asin(min(1, .84 / r))
    return [(r * math.cos(a0 + (math.pi - 2 * a0) * i / 60), .84 + r * math.sin(a0 + (math.pi - 2 * a0) * i / 60)) for i in range(61)]


MEDIDA = (("triangulo", -2.42), ("alta", -.62), ("enana", .60), ("redonda", 2.30))


def medida(c):
    """«para nuestros clientes y todas a MEDIDA»: una pared con cuatro puertas de formas distintas y, en cada una, alguien que encaja justo en la suya."""
    tm = c.en("medida", si_no=.72 * c.dura)
    s = Obra()
    fuera = [(-9, 0)]
    for q, x in MEDIDA:  # el suelo del muro va recorriendo los huecos
        p = _forma(q)
        i = [k for k, (a, z) in enumerate(p) if z < .01]
        izq, der = min(p, key=lambda e: (round(e[1], 2), e[0])), max(p, key=lambda e: (-round(e[1], 2), e[0]))
        j0, j1 = p.index(izq), p.index(der)
        camino = p[j1:] + p[:j0 + 1] if j1 > j0 or q == "redonda" else p[j1:j0 + 1]
        if q == "redonda":
            camino = p
        fuera += [(x + a, z) for a, z in (camino[::-1] if camino[0][0] > camino[-1][0] else camino)]
    s.corta([fuera + [(9, 0), (9, 14), (-9, 14)]], .5, yeso(), FRENTE(.25), .012)
    for q, x in MEDIDA:
        h = _forma(q)
        for m, g in ((.20, .08), (.13, .15), (.05, .11)):
            o = _forma(q, m)
            a, b = [(p if q == "redonda" else p[1:] + p[:1]) for p in (o, h)]
            s.corta([a + b[::-1]], g, piedra(), FRENTE(0, x), .014)
    # zócalo entre puertas, cornisas y pilastras
    bordes = [-9] + [e for q, x in MEDIDA for e in (x + min(p[0] for p in _forma(q, .22) if p[1] < .9), x + max(p[0] for p in _forma(q, .22) if p[1] < .9))] + [9]
    for a, b in zip(bordes[::2], bordes[1::2]):
        if b - a > .1:
            s.caja(a, b, -.06, .02, 0, .24, piedra(), .015)
    G = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    for z, e in ((8.6, 1.0),):
        s.tira([(d * e, z + h * e) for d, h in ((-.05, 0), (.03, .01), (.04, .06), (.10, .11), (.16, .14), (.22, .16), (.22, .23), (.18, .26), (-.05, .27))], -9, 9, piedra(), G)
    coloca("muro", s.fin("muro"))
    suelo = techo_suelo_llano(18, 16)
    coloca("suelo", suelo, (-9, -15.6, 0))
    k = dict(triangulo=dict(alto=2.28, bajo=.05, vuelo=.74, cintura=.40, hombros=.16, hondo=.2, cabeza=.92, brazos=False),
             alta=dict(alto=4.12, bajo=1.35, vuelo=.30, cintura=.225, hombros=.27, hondo=.17, cabeza=1.12),
             enana=dict(alto=1.02, bajo=.20, vuelo=.20, cintura=.17, hombros=.165, hondo=.12, cabeza=.92),
             redonda=dict(alto=1.70, bajo=.24, redonda=.665, cabeza=1.0, brazos=False))
    abre = (.0, .22 * c.dura, .45 * c.dura, tm - .08)
    for (q, x), t in zip(MEDIDA, abre):
        figura((x, -.12, 0), semilla=len(q), **k[q])
        p = _forma(q)
        x0, x1 = min(a for a, _ in p), max(a for a, _ in p)
        w = Obra()
        f = lambda m: [(max(z, 0) + .004, a - x0) for a, z in _forma(q, -m)]
        w.corta([f(.008)], .04, nogal(), None, .006)
        w.corta([[(z + .10, a) for z, a in f(.20)], [(z + .10, a) for z, a in f(.25)]], .07, nogal(), None, .01)
        hj = D.objects.new("eje", None)
        bpy.context.scene.collection.objects.link(hj)
        hj.location = (x + x0, .36, 0)
        o = coloca("hoja", w.fin("hoja-" + q))
        o.matrix_local = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
        o.parent = hj
        hj["abre"] = 1
        girar(hj, t - .25 if t else -.6, 97, .42)
        w = Obra()
        w.caja(x + x0 - .1, x + x1 + .1, 2.3, 2.35, 0, 6.5, fondo_dorado(), 0)
        w.caja(x + x0 - .1, x + x1 + .1, .3, 2.3, -.1, -.001, losa_clara(), 0)
        for z in (x0 - .12, x1 + .1):
            w.caja(x + z, x + z + .02, .5, 2.3, 0, 4.8, yeso(), 0)
        coloca("cuarto", w.fin("cuarto-" + q))
        h = max(z for _, z in p)
        lampara((x, 1.1, h + .5), (x, 2.3, h * .35), 20 * h, .5)
        lampara((x, 2.2, h * .62), (x, -3, 0), 70 * (x1 - x0) * h ** .5, (x1 - x0) * .8, 0, h * .7)
    perfila((-3.5, -9, 3.2), (0, 0, 1.4), 1100, que=("abrigo", "cabeza", "hoja"))
    lampara((-7, -8, 6.5), (.5, 0, 1.2), 400, 1.6, 4800)
    # el sol de la tarde pasa por un ventanal que no se ve y deja su dibujo en la pared
    s = Obra()
    hueco = medio_punto(0, 2.0, 0, 3.0)
    s.corta([rect(-16, 16, -12, 16), hueco], .1, negro(), None, 0)
    for x in (-.35, .35):
        s.caja(x - .035, x + .035, 0, 4.2, -.03, .03, negro(), 0)
    for z in (.75, 1.5, 2.25, 3.0):
        s.caja(-1, 1, z - .035, z + .035, -.03, .03, negro(), 0)
    d = Vector((1, .85, -.42)).normalized()
    q = coloca("ventanal", s.fin("ventanal"), Vector((1.75, 0, 2.75)) - d * 9)
    q.rotation_euler = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()
    q.visible_camera = q.visible_glossy = q.visible_diffuse = False
    sol(d, 8.5, 4500, .5)
    lampara((1, -13, 4.5), (0, 0, 1.6), 150, 2.5, 5000)
    cielo("#FFDDB4", .05)
    o = camina(c, (0, -12.2, 1.5), (0, 40, 1.5), lente=35, f=5.6, enfoca=(0, 0, 1.5), anda=.7)
    o.data.shift_y = .145
    ligero()


def techo_suelo_llano(nx, ny, l=.6, semilla=2):
    s, R = Obra(), random.Random(semilla)
    for i in range(round(nx / l)):
        for j in range(round(ny / l)):
            M = Matrix.Translation(((i + .5) * l, (j + .5) * l, 0)) @ Euler([math.radians(R.gauss(0, .09)) for _ in "xy"] + [0]).to_matrix().to_4x4()
            s.caja(-l / 2 + .002, l / 2 - .002, -l / 2 + .002, l / 2 - .002, -.05, 0, (losa_clara(), losa_negra())[(i + j) % 2], .005, M)
    s.caja(0, nx, 0, ny, -.2, -.012, negro(), 0)
    return s.fin("suelo")


# ── la fachada de páginas ──────────────────────────────────────────────
VENTANA, CRUJIA, PLANTA = (1.36, 1.80), 2.05, 2.75
AW, AH, NP = 272, 360, 8


def _atlas():
    """Ocho páginas web sin letras: barra con tres puntos, fotos, títulos en bloque, tarjetas y botón. Dibujadas aquí mismo, a cuadros."""
    if "paginas" in D.images:
        return D.images["paginas"]
    C = {k: np.array(rgb(v)[:3]) for k, v in dict(crema="#FBEFD6", hueso="#E8D6B2", oscuro="#33271D", oro=ORO, barro="#A85A34", arena="#C9AE80", gris="#A8987E", salvia="#8C8A66").items()}
    A = np.ones((AH, AW * NP, 4), "f")
    Y, X = np.mgrid[0:AH, 0:AW]
    for p in range(NP):
        I = np.zeros((AH, AW, 3))
        noche = p in (2, 6)
        I[:] = C["oscuro"] * .55 if noche else C["crema"]
        tinta = C["hueso"] if noche else C["oscuro"]

        def r(x, y, w, h, c, e=5):
            x, y, w, h = [round(q) for q in (x, y, w, h)]
            dx, dy = np.maximum(np.maximum(x + e - X, X - (x + w - 1 - e)), 0), np.maximum(np.maximum(y + e - Y, Y - (y + h - 1 - e)), 0)
            I[dx * dx + dy * dy <= e * e + .1] = C[c] if isinstance(c, str) else c

        def fotito(x, y, w, h, k):
            a, b, d = (("arena", "barro", "oscuro"), ("oro", "oscuro", "barro"), ("hueso", "salvia", "oscuro"))[k % 3]
            r(x, y, w, h, a)
            M = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
            I[M & ((X - x - w * .7) ** 2 + (Y - y - h * .3) ** 2 < (h * .14) ** 2)] = C["crema"]
            I[M & (Y > y + h * (.62 + .13 * np.sin(X / w * 5 + k)))] = C[b]
            I[M & (Y > y + h * (.80 + .08 * np.sin(X / w * 7 + 2 * k)))] = C[d]
        r(0, 0, AW, 34, C["oscuro"] if not noche else C["hueso"], 0)
        for i, q in enumerate(("barro", "oro", "crema" if not noche else "oscuro")):
            I[(X - 20 - 21 * i) ** 2 + (Y - 17) ** 2 < 52] = C[q]
        r(90, 9, 160, 16, C["gris"] * (1 if not noche else 1.1), 8)
        m, W = 18, AW - 36
        L = lambda x, y, w, n, s=13, h=6: [r(x, y + i * s, w * (1 if i < n - 1 else .6), h, C["gris"], 2) for i in range(n)]
        if p in (0, 6):
            fotito(m, 50, W, 122, p)
            r(m, 188, W * .8, 17, tinta, 3), r(m, 212, W * .5, 17, tinta, 3)
            r(m, 244, 88, 26, "oro", 12)
            for i in range(3):
                r(m + i * (W + 8) / 3, 288, (W - 16) / 3, 56, "arena" if not noche else "gris")
        elif p == 1:
            r(m, 52, W * .55, 18, tinta, 3), r(m, 78, W * .42, 18, tinta, 3), L(m, 108, W * .45, 4), r(m, 166, 80, 26, "barro", 12)
            fotito(m + W * .54, 52, W * .46, 142, 1)
            for i in range(2):
                fotito(m + i * (W + 10) / 2, 212, (W - 10) / 2, 84, i + 1), L(m + i * (W + 10) / 2, 306, (W - 10) / 2, 2)
        elif p == 2:
            r(m, 50, W * .24, 292, C["oscuro"] * 1.6), [r(m + 9, 66 + 24 * i, W * .24 - 18, 8, "oro" if i == 1 else "gris", 3) for i in range(9)]
            x = m + W * .29
            for i in range(2):
                r(x + i * W * .365, 50, W * .345, 62, ("oro", "arena")[i])
            r(x, 124, W * .71, 122, C["oscuro"] * 1.6)
            for i, v in enumerate((.3, .45, .4, .62, .74, .92)):
                r(x + 12 + i * 26, 236 - 98 * v, 17, 98 * v, "oro" if i == 5 else "hueso", 2)
            L(x, 262, W * .71, 6)
        elif p == 3:
            r(m, 50, W * .5, 17, tinta, 3)
            for i in range(6):
                fotito(m + (i % 2) * (W + 10) / 2, 80 + (i // 2) * 90, (W - 10) / 2, 78, i)
        elif p == 4:
            r(0, 34, AW, 150, "oro", 0), r(m + 30, 70, W - 60, 18, "oscuro", 3), r(m + 60, 96, W - 120, 18, "oscuro", 3), r(AW / 2 - 46, 130, 92, 28, "crema", 13)
            for i in range(3):
                x = m + i * (W + 10) / 3
                r(x, 202, (W - 20) / 3, 138, "hueso"), r(x + 14, 216, (W - 20) / 3 - 28, 44, ("barro", "arena", "salvia")[i], 14), L(x + 8, 274, (W - 20) / 3 - 16, 4)
        elif p == 5:
            r(m, 52, W * .9, 18, tinta, 3), r(m, 77, W * .6, 18, tinta, 3), fotito(m, 108, W, 96, 2), L(m, 218, W, 9)
        else:
            fotito(m, 50, W * .48, 292, 0), r(m + W * .54, 56, W * .46, 17, tinta, 3), r(m + W * .54, 80, W * .3, 17, tinta, 3), L(m + W * .54, 114, W * .46, 5)
            for i in range(3):
                r(m + W * .54, 194 + i * 36, W * .46, 26, "hueso", 5)
            r(m + W * .54, 312, W * .46, 30, "barro", 14)
        A[:, p * AW:(p + 1) * AW, :3] = I[::-1]
    # guardada tal cual, en lineal
    im = D.images.new("paginas", AW * NP, AH, float_buffer=True, is_data=True)
    im.pixels.foreach_set(A.ravel())
    im.pack()
    return im


def _mat_pagina(nombre, fuerza):
    """La pantalla de una ventana: apagada es cristal oscuro. Se enciende con su nudo «encendido»."""
    m, t, N, L, b = taller._nuevo(nombre)
    i, v, k = N.new("ShaderNodeTexImage"), N.new("ShaderNodeValue"), N.new("ShaderNodeMath")
    i.image, v.name, k.operation = _atlas(), "encendido", "MULTIPLY"
    k.inputs[1].default_value = fuerza
    L.new(v.outputs[0], k.inputs[0])
    L.new(k.outputs[0], b.inputs["Emission Strength"])
    L.new(i.outputs[0], b.inputs["Emission Color"])
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = rgb("#0D0A08"), .12
    return m


def _enciende(m, t):
    s = m.node_tree.nodes["encendido"].outputs[0]
    for u, v in ((-1, .0), (t, .012), (t + .034, .75), (t + .068, .25), (t + .134, 1.0), (t + .4, .93), (t + 6, .96)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + u * FPS)
    for q in curvas(m.node_tree.animation_data.action):
        for p in q.keyframe_points:
            p.interpolation = "LINEAR"


def _crujia():
    """Un hueco de la fachada: muro de sillares, marco, alféizar, frontón y la imposta de la planta."""
    s, (a, h), (w, p) = Obra(), VENTANA, (CRUJIA, PLANTA)
    z0 = .52
    H = rect(-a / 2, a / 2, z0, z0 + h)
    s.corta([rect(-w / 2, w / 2, 0, p), H], .5, sillar(), FRENTE(.25), .004)
    for m, g in ((.15, .10), (.07, .17)):
        s.corta([rect(-a / 2 - m, a / 2 + m, z0 - .01, z0 + h + m), rect(-a / 2, a / 2, z0, z0 + h)], g, piedra(), FRENTE(0), .015)
    s.caja(-a / 2 - .24, a / 2 + .24, -.15, .1, z0 - .11, z0 - .01, piedra(), .02)
    for x in (-1, 1):
        s.caja(x * (a / 2 + .1) - .07, x * (a / 2 + .1) + .07, -.11, .02, z0 - .36, z0 - .11, piedra(), .03)
    s.caja(-a / 2 - .26, a / 2 + .26, -.23, .1, z0 + h + .19, z0 + h + .26, piedra(), .02)
    s.caja(-a / 2 - .18, a / 2 + .18, -.14, .1, z0 + h + .13, z0 + h + .19, piedra(), .02)
    G = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    s.tira([(-.02, -.03), (.05, -.02), (.08, .02), (.08, .07), (.04, .09), (-.02, .1)], -w / 2, w / 2, piedra(), G)
    s.corta([rect(-a / 2, a / 2, z0, z0 + h), rect(-a / 2 + .035, a / 2 - .035, z0 + .035, z0 + h - .035)], .05, dorado(), FRENTE(.13), .008)
    return s.fin("crujia")


def paginas(c):
    """«Páginas web, TODAS las que hacemos para nosotros»: una fachada altísima de noche; cada ventana es una página web y se van encendiendo por oleadas."""
    t0 = c.en("web", si_no=.12 * c.dura)
    tt = c.en("todas", si_no=.36 * c.dura)
    cols, filas, z1 = 11, 24, 3.3
    cr = _crujia()
    G = 16
    ms = [_mat_pagina(f"luz-pagina-{g}", 2.6) for g in range(G)]
    a, h = VENTANA
    pl = []
    for k in range(NP):
        me = D.meshes.new(f"pagina-{k}")
        me.from_pydata([(-a / 2, 0, 0), (a / 2, 0, 0), (a / 2, 0, h), (-a / 2, 0, h)], [], [(0, 1, 2, 3)])
        e = .002
        me.uv_layers.new(name="uv").data.foreach_set("uv", [k / NP + e, 0, (k + 1) / NP - e, 0, (k + 1) / NP - e, 1, k / NP + e, 1])
        me.materials.append(None)
        pl.append(me)
    R = random.Random(11)
    antes = {}
    for i in range(cols):
        for j in range(filas):
            x, z = (i - cols // 2) * CRUJIA, z1 + j * PLANTA
            coloca("crujia", cr, (x, 0, z))
            k = R.choice([q for q in range(NP) if q not in (antes.get((i - 1, j)), antes.get((i, j - 1)))])
            antes[i, j] = k
            o = D.objects.new("pagina", pl[k])
            bpy.context.scene.collection.objects.link(o)
            o.location = (x, .14, z + .52)
            # la oleada sale del centro de abajo y sube
            d = math.hypot((i - cols // 2) * 1.1, j) / 1.35
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = ms[min(G - 1, max(0, round(d + R.uniform(-.9, .9))))]
    for g, m in enumerate(ms):
        _enciende(m, -.5 if g == 0 else (t0 + (g - 1) * .09 if g < 4 else tt + (g - 4) * max(.05, (c.dura - tt - .55) / 13)))
    # el bajo: portal y zócalo
    s = Obra()
    w = cols * CRUJIA / 2
    P = medio_punto(0, 1.7, 0, 2.0)
    s.corta([[(-w, 0), P[0]] + P[:1:-1] + [P[1], (w, 0), (w, z1), (-w, z1)]], .5, sillar(), FRENTE(.25), .01)
    for m, g in ((.26, .12), (.14, .2)):
        o = medio_punto(0, 1.7, 0, 2.0, m)
        s.corta([[o[0]] + o[:1:-1] + [o[1], P[1]] + P[2:] + [P[0]]], g, piedra(), FRENTE(0), .015)
    s.caja(-w, w, -.35, .1, z1 - .16, z1, piedra(), .03)
    s.caja(-w, -1.15, -.14, .1, 0, .5, piedra(), .02)
    s.caja(1.15, w, -.14, .1, 0, .5, piedra(), .02)
    s.caja(-1.6, 1.6, 2.5, 2.55, 0, 3.6, fondo_dorado(), 0)
    s.caja(-1.6, 1.6, .5, 2.5, -.1, -.001, losa_clara(), 0)
    coloca("bajo", s.fin("bajo"))
    coloca("suelo", techo_suelo_llano(24, 24, .8), (-12, -23.9, 0))
    figura((0, -2.6, 0))
    lampara((0, 1.2, 3.4), (0, 2.5, .9), 80, .5)
    lampara((0, 2.2, 1.6), (0, -3, 0), 160, 1.4, 0, 2)
    lampara((-14, -12, 9), (0, 0, 7), 700, 2.5, 5000)
    cielo("#FFDDB4", .025)
    camina(c, (0, -12.6, 1.0), (0, 0, 7.0), lente=20.5, f=5.6, enfoca=(0, 0, 6), anda=1.0)
    perfila((-3, -8, 4), (0, -2.6, 1), 110)
    bruma("#120D09", 12.0, 18.8, .93, .2)
    ligero()
