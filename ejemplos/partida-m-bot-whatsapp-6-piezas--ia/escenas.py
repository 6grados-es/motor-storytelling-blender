"""Las escenas de «el bot de WhatsApp de un taller, en seis piezas»: un palacio de piedra con un coloso sentado dentro, que es el bot, y todo lo del taller a tamaño imposible. En metros; el eje es y (hacia el fondo), el suelo z = 0.
Un solo color vivo, el naranja: lo que es IA. Cada función recibe `c`: c.dura, y c.en("palabra", si_no=…) para clavar un gesto a la voz."""
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

from taller import *
from piezas import archivo as Ar, laton as La, palacio as Pa, pasillos as Ps, pbot_coche as Co, pbot_coloso as Bo
from piezas.imposible import equipo
from piezas.laton import _graba, _sube
from piezas.munecos import padre, pega
from piezas.pbot_coloso import LUZ, NARANJA, coloso, globo, luces, lumbre, prende, punto
from piezas.pbot_muros import muro_arcos, tarde_muro

fotos = lambda c: np.arange(round(c.dura * FPS) + 3) / FPS
sube = lambda a, b, x: float(_sube(a, b, x))
CY = 8.0  # dónde se sienta el coloso


# ── lo que se repite ───────────────────────────────────────────────────
def chispas(c, n, sale, v0, m, r=.02, desde=-.2, g=9.8, semilla=4, suelo=0.0):
    """n ascuas que saltan: `sale(z)` de dónde, `v0(z)` con qué velocidad."""
    z, t = random.Random(semilla), fotos(c)
    b = torno("chispa", [(0, -1), (.7, -.5), (.7, .5), (0, 1)], m, (0, 0, -9), 6)
    for i in range(n):
        s0 = desde + (c.dura - desde) * (i + z.random()) / n
        p, v, k = Vector(sale(z)), Vector(v0(z)), r * z.uniform(.4, 1.2)
        o = D.objects.new("chispa", b.data)
        bpy.context.scene.collection.objects.link(o)
        o.visible_shadow = False
        L = []
        for x in t:
            s = x - s0
            h = p.z + v.z * s - g / 2 * s * s
            L.append((p.x + v.x * s, p.y + v.y * s, h) if s >= 0 and h > suelo else (p.x, p.y, -5 - .001 * x))
        o.scale = (k, k, k * 2.2)
        _graba(o, 0, location=L)


def flota(o, t, amp=.05, fase=0.0, giro=.02):
    """Un vaivén lento alrededor de donde está."""
    p, e = Vector(o.location), Vector(o.rotation_euler)
    _graba(o, 0, location=[p + Vector((amp * .5 * math.sin(1.3 * x + fase), 0, amp * math.sin(1.7 * x + 2 * fase))) for x in t], rotation_euler=[(e.x + giro * math.sin(1.5 * x + fase), e.y + giro * math.cos(1.2 * x + fase), e.z) for x in t])


def renglones(ancho, largo, filas, semilla=1, z=.004, cual="tinta"):
    """Los renglones de una lista, sin letra: una raya larga a la izquierda y una corta a la derecha. Una sola malla, tumbada, centrada en el origen."""
    R, s = random.Random(semilla), Ps.Obra()
    m = Ps._una(cual, lambda: liso("#3A322A", .8))
    paso = largo / filas
    for i in range(filas):
        y = largo / 2 - paso * (i + .5)
        x0 = -ancho * .40
        s.caja(x0, x0 + ancho * R.uniform(.28, .50), y - paso * .11, y + paso * .11, z - .002, z, m, 0)
        s.caja(ancho * .40 - ancho * R.uniform(.09, .16), ancho * .40, y - paso * .13, y + paso * .13, z - .002, z, m, 0)
    return s.fin(f"renglones{semilla}")


# ── los arranques ──────────────────────────────────────────────────────
def roto(c):
    """El coloso se deshace: la cabeza, los brazos y las piezas del pecho se le van flotando y se le apaga la luz. Abajo, alguien diminuto."""
    Pa.sala(tramos=6)
    q, t = coloso((0, CY, 0), piezas=6, ojos=2.0), fotos(c)
    luces(CY, 1.0)
    u = lambda x: .20 + .80 * (1 - math.exp(-1.7 * x)) + .10 * x
    va = dict(cabeza=((-.80, -1.5, 1.05), (.30, -.42, .35)), tapa=((1.9, -.8, 2.3), (.8, .9, .4)), brazo1=((-1.35, -1.2, 1.1), (.35, -.55, .2)), brazo2=((1.35, -1.6, .55), (-.45, .50, -.3)), torso=((.25, -.5, .20), (-.10, .14, .06)), piernas=((0, -.9, .12), (.05, 0, .04)))
    for n, (d, g) in va.items():
        o = q[n]
        a = Vector(o["casa"])
        _graba(o, 0, location=[a + Vector(d) * u(x) for x in t], rotation_euler=[tuple(k * u(x) for k in g) for x in t])
    z = random.Random(5)
    for i, k in enumerate(q["cubos"]):
        a, d, g = Vector(k["casa"]), Vector((z.uniform(-1.5, 1.5), -z.uniform(1.6, 3.6), z.uniform(-2.6, .1))), Vector((z.uniform(-3, 3), z.uniform(-3, 3), z.uniform(-3, 3)))
        _graba(k, 0, location=[a + d * u(x) for x in t], rotation_euler=[tuple(g * u(x)) for x in t])
        prende(q["lumbres"][i], (0, 2.6), (.45 + .14 * i, 2.2), (.55 + .14 * i, .25))
    prende(q["ojos"], (0, 2.0), (.35, 2.0), (.42, .2), (.50, 1.6), (.62, 0))
    l = q["puntos"][0].data
    for x, w in ((0, 420), (.5, 380), (1.4, 60)):
        l.energy = w
        l.keyframe_insert("energy", frame=1 + x * FPS)
    casco = [caja("casco", (z.uniform(.5, 1), z.uniform(.5, 1), z.uniform(.4, .9)), Bo.roca(), (0, 0, -9), r=.12) for _ in range(4)]
    for i in range(70):  # los cascotes
        o = Pa.otra(casco[i % 4], esc=(1, 1, 1))
        k = .05 + .30 * z.random() ** 3
        o.scale = (k,) * 3
        p, d, g = Vector((z.uniform(-1.9, 1.9), CY + z.uniform(-1.6, .6), z.uniform(3.2, 8.4))), Vector((z.gauss(0, 1.3), -abs(z.gauss(0, 1.6)), z.gauss(.5, 1.1))), Vector((z.gauss(0, 3), z.gauss(0, 3), 0))
        _graba(o, 0, location=[p + d * u(x) for x in t], rotation_euler=[tuple(g * u(x)) for x in t])
    Pa.figura((.55, -.9, 0), -6)
    Pa.camina(c, (-.25, -6.2, 1.25), (0, 8, 5.1), 25, 5.6, (0, 5.5, 5), anda=.8)


def montaje(c):
    """Las seis piezas naranjas llegan volando desde la nave y se clavan una a una en el pecho del coloso, que se enciende."""
    Pa.sala(tramos=6)
    q, t = coloso((0, CY, 0)), fotos(c)
    luces(CY, .85)
    z = random.Random(3)
    lz = punto((0, CY - 2.6, 5.0), 0, .6)
    for i, k in enumerate(q["cubos"]):
        for o in k.children:
            o.hide_render = False
        a, llega = Vector(k["casa"]), .30 + .17 * i
        s = -1 if i % 2 == 0 else 1
        d, g = Vector((s * (1.0 + .35 * i % 1.1), -4.6 - .75 * i, -2.7 + 1.0 * ((i * 2) % 5) * .8)), Vector((z.uniform(1.5, 3), z.uniform(-2, 2), z.uniform(-3, 3)))
        L, Q = [], []
        for x in t:
            v = 1 - min(1, max(0, (x + .55) / (llega + .55)))
            v = v ** 1.35
            golpe = -.05 * math.exp(-(x - llega) * 16) * math.cos((x - llega) * 40) if x > llega else 0
            L.append(a + d * v + Vector((s * .8 * math.sin(math.pi * v) * .6, golpe, .9 * math.sin(math.pi * v))))
            Q.append(tuple(g * v))
        _graba(k, 0, location=L, rotation_euler=Q)
        prende(q["lumbres"][i], (0, .9), (max(.01, llega - .03), .9), (llega + .05, 4.5), (llega + .30, 2.6))
        for x, w in ((max(0, llega - .03), 75 * i), (llega + .05, 75 * (i + 1) + 130), (llega + .16, 75 * (i + 1))):
            lz.data.energy = w
            lz.data.keyframe_insert("energy", frame=1 + x * FPS)
    prende(q["ojos"], (0, 0), (1.12, 0), (1.20, 4), (1.4, 2.6))
    Pa.figura((.62, -.7, 0), -6)
    Pa.camina(c, (.15, -5.7, 1.35), (0, 8, 4.9), 25, 5.6, (0, 5, 5), anda=.9)


def agenda(c):
    """El fondo del palacio es un calendario de piedra de ocho metros: las casillas se van encendiendo solas y en cada una hay un coche."""
    fin = Pa.sala(tramos=4, puerta=False, ciega=False) or -9.7 + Pa.TRAMO * 4
    y0, lado, nx, ny, z0, t = fin - .75, 1.22, 7, 5, 1.55, fotos(c)
    W, H = nx * lado, ny * lado
    s = Ps.Obra()
    hs = [Ps.rect((i - nx / 2) * lado + .07, (i + 1 - nx / 2) * lado - .07, z0 + j * lado + .07, z0 + (j + 1) * lado - .07) for i in range(nx) for j in range(ny)]
    s.corta([Ps.rect(-W / 2 - .22, W / 2 + .22, z0 - .22, z0 + H + 1.15), *hs], .75, Bo.roca(), Ps.FRENTE(y0 + .375), .02)
    s.caja(-W / 2 - .45, W / 2 + .45, y0 - .45, y0 + .8, 0, z0 - .22, Bo.roca2(), .05)
    s.caja(-W / 2 - .30, W / 2 + .30, y0 - .14, y0 + .7, z0 + H + .16, z0 + H + 1.20, Bo.roca2(), .05)
    Ps.coloca("calendario", s.fin("calendario"))
    for k in range(7):  # las anillas de arriba
        La.alambre("anilla", [((k - 3) * lado, y0 - .02 + .30 * math.cos(2 * math.pi * i / 40), z0 + H + 1.12 + .42 * math.sin(2 * math.pi * i / 40)) for i in range(40)], .062, Bo.bronce(), True)
    m = D.materials.new("casilla")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    oi, b = N.new("ShaderNodeObjectInfo"), N["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Emission Strength"].default_value = rgb("#2A211A"), .9, .85
    L.new(oi.outputs["Color"], b.inputs["Emission Color"])
    m.cycles.emission_sampling = "NONE"
    z, orden = random.Random(8), [(i, j) for i in range(nx) for j in range(ny)]
    orden.sort(key=lambda q: -q[1] * 1.0 + abs(q[0] - 3) * .25 + z.uniform(0, 1.7))
    c0 = rgb(NARANJA)[:3]
    for k, (i, j) in enumerate(orden):
        x, h = (i + .5 - nx / 2) * lado, z0 + j * lado + .07
        o = caja("fondo-casilla", (lado - .13, .03, lado - .13), m, (x, y0 + .70, h), r=0)
        t0 = -.25 + 1.70 * (k / len(orden)) ** .9
        _graba(o, 0, color=[(*[v * (.5 * math.exp(-max(0, a - t0) * 7) + 1) * sube(t0, t0 + .08, a) for v in c0], 1) for a in t])
        p = Co.coche((x - .02, y0 + .36, h), 180 if (i + j) % 2 else 0, color="#8E8577", escala=.235)
    lz = [Ps.lampara((x, y0 - 1.2, z0 + H * .5), (x * .5, -6, .4), 0, 3.0, 0, 5) for x in (-2, 2)]
    for l in lz:
        for a in (0, c.dura):
            l.data.energy = 200 + 620 * a / c.dura
            l.data.keyframe_insert("energy", frame=1 + a * FPS)
    Ps.lampara((-4.2, y0 - 7, 9), (0, y0, 4.8), 900, 1.8, 4800)
    Pa.figura((.45, .2, 0), -4)
    Pa.camina(c, (-.15, -6.6, 1.5), (0, y0, 4.35), 25, 5.6, (0, y0, 4), anda=.8)


def coche(c):
    """Un coche entero desmontado en el aire dentro del palacio: la carrocería arriba, el motor ardiendo en naranja en medio, las ruedas alrededor. Se va montando solo."""
    Pa.sala(tramos=6)
    bpy.context.view_layer.update()
    for o in [o for o in D.objects if o.name.split(".")[0] == "cielo" and o.matrix_world.translation.y > 15 and abs(o.matrix_world.translation.x) < 1]:
        o.material_slots[0].link = "OBJECT"  # la ventana del fondo, apagada: ahí va el título
        o.material_slots[0].material = Bo.hueco()
    t, m = fotos(c), lumbre("arde", 5.0)
    todo, z = padre("desarme", (0, 3.2, 1.95)), random.Random(4)
    u = lambda x: .42 + .58 * (1 - sube(-.3, c.dura * 1.15, x))
    piezas = []

    def pon(o, casa, d, g=(0, 0, 0)):
        o.parent = todo
        piezas.append((o, Vector(casa), Vector(d), Vector(g), Vector(o.rotation_euler)))
    p = Co.coche(color="#66716F", sin_ruedas=True, faros=3.0)
    pon(p["carroceria"], (0, 0, 0), (-.25, 0, 1.75), (0, -.10, 0))
    D.objects.remove(p)
    for x in (-1.28, 1.28):
        for s in (-1, 1):
            r = Co.rueda()
            r.rotation_euler.z = 0 if s < 0 else math.pi
            pon(r, (x, s * .77, .33), (.22 * (x > 0) - .1, s * 1.15, -.10), (0, 1.2, 0))
            d = Co.disco(.17)
            d.rotation_euler.x = math.pi / 2 * (1 if s < 0 else -1)
            pon(d, (x, s * .62, .33), (.12, s * .66, .02))
            k = Co.muelle()
            pon(k, (x, s * .52, .42), (0, s * .30, .62), (.25 * s, 0, 0))
    mo = Co.motor(m)
    pon(mo, (1.25, 0, .42), (1.45, 0, .62), (.10, .16, 0))
    for i, o in enumerate(mo["pistones"]):
        a = Vector(o.location)
        _graba(o, 0, location=[a + Vector((0, 0, .10 + .22 * u(x) + .05 * math.sin(13 * x + 1.6 * i))) for x in t])
    for x, y in ((.05, -.36), (.05, .36), (-.85, -.36), (-.85, .36)):
        pon(Co.asiento(), (x, y, .42), (-.05, y * .7, .75 if x > 0 else .60), (0, .10, 0))
    ch = padre("suelo-coche")
    ac = Co._acero("#5E5A55", .4)
    pega(ch, caja("bastidor", (2.5, 1.25, .06), ac, (-.05, 0, 0), r=.02))
    for y in (-.52, .52):
        pega(ch, caja("larguero", (3.7, .10, .12), Co._acero("#7A756D", .4), (0, y, -.04), r=.02))
    pon(ch, (0, 0, .24), (0, 0, -.12))
    es = padre("escape")
    pega(es, La.alambre("tubo", [(1.0, .1, 0), (.4, .1, -.02), (-.2, .15, 0), (-.9, .2, 0), (-1.5, .3, .02), (-2.1, .4, .02)], .035, Co._acero()), torno("silencioso", [(0, -.32), (.11, -.32), (.13, -.27), (.13, .27), (.11, .32), (0, .32)], Co._acero(), (-1.35, .28, .01), 40, (0, 90, 0)))
    pon(es, (0, 0, .2), (-.1, 0, -.75))
    vo = padre("volante")
    pega(vo, torno("aro", [(.17 + .018 * math.cos(a), .018 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)], Co._negro(), gira=(0, 62, 0)), torno("cubo-volante", [(0, 0), (.05, 0), (.05, .05), (0, .05)], ac, vueltas=24, gira=(0, 62, 0)), caja("radio", (.03, .32, .03), ac, (0, 0, -.015), r=.008))
    pon(vo, (.55, -.36, .85), (.30, -.25, .75))
    for i in range(44):  # tornillería
        o = torno("tuerca", [(.018, 0), (.040, 0), (.040, .03), (.018, .03)], Co._acero("#B9B2A6", .22), vueltas=6)
        pon(o, (z.uniform(-1.6, 1.6), z.uniform(-.6, .6), z.uniform(.3, .9)), (z.gauss(0, .9), z.gauss(0, 1.3), z.gauss(.4, .8)), (z.uniform(-4, 4), z.uniform(-4, 4), 0))
    for i, (o, casa, d, g, e) in enumerate(piezas):
        _graba(o, 0, location=[casa + d * u(x) + Vector((0, 0, .025 * math.sin(1.8 * x + i))) for x in t], rotation_euler=[tuple(e + g * u(x) + Vector((0, 0, .0))) for x in t])
    _graba(todo, 0, rotation_euler=[(0, 0, math.radians(-114 + 13 * x)) for x in t], location=[(0, 3.2, 1.95 + .04 * math.sin(2 * x)) for x in t])
    punto((2.1, 0, 1.75), 150, .25, todo)
    Ps.lampara((-3.8, -1.5, 6.8), (0, 3.2, 3.2), 900, 1.6, 4800)
    Ps.lampara((3.4, -.6, .9), (0, 3.2, 3.2), 420, 1.4, 5600)
    Ps.lampara((.5, 8, 6.5), (0, 3.2, 3.6), 520, 2.0, 5000)
    Pa.figura((-1.62, 1.1, 0), -14)
    Pa.camina(c, (.30, -4.0, 4.55), (.05, 3.2, 3.05), 24, 5.6, (0, 2.6, 3.2), anda=.6)


def tornado(c):
    """El pozo de la biblioteca infinita, desde arriba: cientos de mensajes suben girando en torbellino y cada uno se va a su estante. En el fondo, la luz naranja de la IA."""
    m = dict(piedra=Ar.obra("piedra", "marble_01", 3.4, 1.0, .5, (.5, .85), .008), suelo=Ar.obra("losa", "marble_01", 2.6, .7, .5, (.25, .55), .004),
             madera=Ar.obra("nogal", "smoked_walnut_veneer", 1.6, .6, .85, (.35, .65), .002, tinte=True), libro=Ar.obra("piel", "brown_leather", .8, 3.2, .0, (.45, .8), .001, tinte=True))
    z, gs, t, N = random.Random(5), [Ar.gajo(i, m) for i in range(4)], fotos(c), 15
    for k in range(-2, N):
        for i in range(Ar.GAJOS):
            obj("gajo", gs[z.randrange(4)], None, (0, 0, -k * Ar.PLANTA), (0, 0, 360 / Ar.GAJOS * i))
    ms = [Pa._sobre(d) for d in (.25, .6, .95)]
    for o in ms:
        o.location.z = 60
    luz_ = lumbre("mensaje-vivo", .8, NARANJA)
    gl = globo(luz_, 1.0)
    gl.location.z = 60
    for i in range(330):
        h0, r0 = -46 * z.random() ** 1.25 - 1.0, z.uniform(3.0, 6.6)
        a0, w, v, e = z.uniform(0, 6.28), z.uniform(1.0, 1.7) * 4.6 / r0, z.uniform(2.6, 4.6), z.uniform(2.2, 3.6)
        if i % 9 == 0:
            p = padre("mensaje")
            for h in gl.children:
                q = Pa.otra(h)
                q.parent = p
            p.scale = (e * .30,) * 3
        else:
            p = Pa.otra(ms[i % 3], esc=(e,) * 3)
        fa, fb = z.uniform(0, 6.28), z.uniform(2, 4)
        L, Q = [], []
        for x in t:
            a, r, h = a0 + w * x, r0 + .55 * x, h0 + v * x
            L.append((r * math.cos(a), r * math.sin(a), h))
            Q.append((.55 * math.sin(fb * x + fa) + .35, .5 * math.cos(fb * .8 * x + fa), a + fa))
        _graba(p, 0, location=L, rotation_euler=Q)
    f = obj("hondo", Ar.Pieza("hondo").caja((20, 20, .2), (0, 0, -N * Ar.PLANTA + 1), lumbre("hondo", 1.6)).malla())
    for h, w in ((-46, 26000), (-30, 7000), (-17, 2500)):
        punto((0, 0, h), w, 1.2)
    Ar.fondo("#5A4430", .05)
    e = math.radians(70)
    Ar.sol((math.cos(e), .12, -math.sin(e)), 7, 5000, 1.0)
    l = foco((-3, 1, 13), (1, 0, -10), 1500, 9, 5200, nombre="cielo")
    l.visible_camera = False
    Ar.viaje(c, lambda x: Vector((0, .4, 3.4 - .7 * x)), lambda x: Vector((0, .4, -30)), 21, 5.6, lambda x: Vector((0, .4, -12)), 0, lambda x: (0, 0, math.radians(-6 + 9 * x)))
    Ar.bruma(26, "#1A0B04", .10, 9)


# ── el bot, por piezas ─────────────────────────────────────────────────
def escribe(c):
    """Desde lo alto, por encima del hombro del coloso: el cliente, diminuto, mira hacia arriba y su mensaje sube hacia él."""
    Pa.sala(tramos=6)
    coloso((0, CY, 0), ojos=.6)
    luces(CY, .8)
    t = fotos(c)
    g = globo(liso("#E9E0CF", .4, barniz=.4, nombre="globo-crema"), 1.75, espejo=1)
    _graba(g, 0, location=[(1.75 - .20 * x, .9 + 3.6 * x, 3.0 + 3.3 * x) for x in t], rotation_euler=[(-.72, .06 * math.sin(3 * x), math.pi + .16 - .1 * x) for x in t])
    Pa.figura((2.75, 2.3, 0), 6)
    f = foco((4.2, -3.6, 5.5), (2.2, 0, 1.6), 420, .9, 4700, nombre="globo")
    f.visible_camera = f.visible_glossy = False
    Pa.camina(c, (2.35, 12.2, 11.7), (1.25, 2.0, 3.0), 29, 5.6, (1.8, 1.5, 3), anda=.6)


def freno(c):
    """Un disco de freno de tres metros y medio gira en mitad del palacio; las pastillas lo muerden y se pone al rojo."""
    Pa.sala(tramos=6)
    t, R = fotos(c), 1.75
    muerde = c.en("freno", si_no=.5)
    ar, pas = lumbre("al-rojo", 0, "#1A1512"), lumbre("pastilla", 0, "#3A3029")
    p, e = Co.disco(R, ar), padre("eje-disco", (-.15, 2.4, 1.98), 24)
    p.parent = e
    ang = np.cumsum([(9.5 if x < muerde else max(1.2, 9.5 * math.exp(-(x - muerde) * 2.6))) / FPS for x in t])
    _graba(p, 0, rotation_euler=[(math.pi / 2, a, 0) for a in ang])
    prende(ar, (0, .15), (muerde, .3), (muerde + .35, 5), (c.dura, 6))
    prende(pas, (0, .1), (muerde, .2), (muerde + .3, 5), (c.dura, 6))
    pi = padre("pinza")
    pi.parent = e
    ac = Co._acero("#5E5A55", .42)
    a0, a1 = math.radians(18), math.radians(82)
    gajo = lambda r0, r1, a, b: [(r1 * math.cos(a + (b - a) * i / 16), r1 * math.sin(a + (b - a) * i / 16)) for i in range(17)] + [(r0 * math.cos(b - (b - a) * i / 16), r0 * math.sin(b - (b - a) * i / 16)) for i in range(17)]
    for s in (-1, 1):
        o = recorte("pinza", [gajo(R * .50, R * 1.13, a0, a1)], .20, ac, (0, s * .36, 0), (90, 0, 0), r=.05)
        q = recorte("pastilla", [gajo(R * .55, R * .97, a0 + .1, a1 - .1)], .10, pas, (0, s * .19, 0), (90, 0, 0), r=.015)
        pega(pi, o, q)
        for ob, lejos in ((o, .10), (q, .05)):
            y = ob.location.y
            _graba(ob, 0, location=[(0, y + s * lejos * (1 - sube(muerde - .16, muerde, x)), 0) for x in t])
        for k in (.30, .70):
            a = a0 + (a1 - a0) * k
            pega(o, torno("bombin", [(0, .16), (.15, .16), (.19, .12), (.19, 0), (0, 0)], Co._acero(), (R * .80 * math.cos(a), R * .80 * math.sin(a), .09 * (1 if s < 0 else -1)), 40, (0 if s < 0 else 180, 0, 0)))
    pega(pi, recorte("puente", [gajo(R * 1.03, R * 1.16, a0 + .05, a1 - .05)], .80, ac, (0, 0, 0), (90, 0, 0), r=.04))
    pega(e, caja("pie", (.5, .5, .5), Bo.roca2(), (0, .55, -1.98), r=.05), caja("poste", (.22, .22, 2.0), Co._acero("#4A4640", .5), (0, .55, -1.75), r=.03))
    b = math.radians(50)
    boca = Vector((-.15, 2.4, 1.98)) + Matrix.Rotation(math.radians(24), 3, "Z") @ Vector((R * .5 * math.cos(b), -.2, R * .72 * math.sin(b)))
    chispas(c, 150, lambda z: boca + Vector((z.gauss(0, .25), 0, z.gauss(0, .25))), lambda z: (-z.uniform(.5, 5.5), -z.uniform(.2, 2.6), z.uniform(-1.5, 3.2)), lumbre("chispa", 30, NARANJA), .020, muerde)
    punto(boca + Vector((-.3, -.8, 0)), 0, .3, None, ((0, 0), (muerde, 5), (muerde + .35, 170), (c.dura, 210)))
    Pa.reflejo_oro([o for o in D.objects if o.name.split(".")[0] in ("disco", "campana", "tuerca", "bombin", "buje")], (-.15, 2.4, 2.0), 5)
    Ps.lampara((-3.6, -1.5, 5.2), (0, 2.4, 2.0), 620, 1.2, 4800)
    Pa.figura((1.26, .75, 0), 18)
    Pa.camina(c, (.35, -3.7, 1.30), (-.05, 2.4, 2.35), 26, 5.6, (0, 2.2, 2), anda=.45)


def tres(c):
    """Tres puertas enormes, 1, 2 y 3. Se abren cuando se dicen… y detrás solo hay pared."""
    ps = [(-2.55, 1.72, 3.0), (0, 1.72, 3.0), (2.55, 1.72, 3.0)]
    ejes = muro_arcos(ps)
    for o in [o for o in D.objects if o.name.startswith("cuarto")]:
        D.objects.remove(o)
    s, muro = Ps.Obra(), Ps._una("tapia", lambda: Ar.obra("tapia", "old_stone_wall", 1.7, 1.0, .6, (.6, .95), .02))
    for x, a, h in ps:
        s.caja(x - a, x + a, 1.02, 1.3, 0, h + a, muro, 0)
        for k in (-1, 1):
            s.caja(*sorted((x + k * (a / 2 + .02), x + k * (a / 2 + .10))), .3, 1.1, 0, h + a, Ps.yeso(), 0)
        s.caja(x - a, x + a, .3, 1.1, -.1, -.001, Ps.losa_clara(), 0)
    Ps.coloca("tapias", s.fin("tapias"))
    t1, t2 = max(.02, c.en("1", si_no=0)), c.en("2", si_no=1.3)
    for par, a in zip(ejes[:2], (t1, t2)):
        for e in par:
            Ps.girar(e, a, 66, .34)
    for i, (x, a, h) in enumerate(ps):
        o = letras(str(i + 1), La.F + "SuperClarendon.ttc", 1.25, Ps.dorado(), (x, -.16, h + a / 2 + 1.02), (90, 0, 0), .16)
        o.data.bevel_depth = .015
        Ps.lampara((x, -1.6, 4.2), (x, 1.0, 1.7), 60, .5, 4600)
    Pa.figura((-.55, -3.3, 0), 0)
    Ps.lampara((-6, -8, 6.5), (.5, 0, 2.8), 1500, 1.6, 4800)
    Ps.lampara((1, -13, 4.5), (0, 0, 1.8), 260, 2.5, 5000)
    tarde_muro(2.0, (2.4, 0, 8.5))
    Ps.cielo("#FFDDB4", .06)
    o = Ps.camina(c, (.05, -10.8, 1.35), (.05, 40, 1.5), lente=27, f=5.6, enfoca=(0, 0, 1.6), anda=.9)
    o.data.shift_y = .17
    Ps.ligero()


def seva(c):
    """El cliente se marcha por un pasillo que se retuerce, hacia la luz de otro sitio."""
    n, eje, t = 12, 2.6, fotos(c)
    a, b, q, hj = Ps.lado_tramo(-1, "ventana"), Ps.lado_tramo(1, "puerta"), Ps.techo_suelo(), Ps.hoja()
    for k in range(-1, n):
        e = padre("tramo", (0, 0, eje))
        for me in (a, b, q):
            pega(e, Ps.coloca(me.name, me, (0, k * Ps.LARGO, -eje)))
        p = Ps.puerta(1, k * Ps.LARGO, hoja_=hj)
        p.location.z = -eje
        p.parent = e
        d = max(0, k - 2)
        _graba(e, 0, rotation_euler=[(0, math.radians(d * (4 + 9.5 * sube(-.2, c.dura * 1.1, x))), 0) for x in t])
    Ps.cierre(n * Ps.LARGO, luz_=5)
    f = Ps.figura((.05, 2.6, 0), 1.76, semilla=4)
    _graba(f, 0, location=[(.05 + .025 * math.sin(7 * x), 2.6 + 1.9 * x, .022 * abs(math.sin(7 * x))) for x in t], rotation_euler=[(.03, .016 * math.sin(7 * x), .04 * math.sin(7 * x)) for x in t])
    Ps.perfila((-1.2, .4, 3.2), (0, 4, 1.0), 70)
    Ps.sol((1, .32, -.78), 24, 4500)
    Ps.cielo("#FFE3C4", .75)
    Ps.lampara((0, -1.5, 3.2), (0, 6, 1.6), 40, 1.6, 5000)
    Ps.camina(c, (0, -1.6, 1.1), (0, 40, 1.9), lente=25, f=4, enfoca=(0, 4, 1.2), anda=.7)
    Ps.bruma("#DDAA74", 11, 55, .5, .5)
    Ps.ligero(3)


def cerebro(c):
    """La cabeza abierta del coloso: baja un cerebro naranja, encaja en «IA» y se le encienden los ojos y la boca."""
    Pa.sala(tramos=6)
    q, t = coloso((0, CY, 0), cerebro=True), fotos(c)
    luces(CY, .9)
    ia, habla = c.en("IA", si_no=.7), c.en("hable", si_no=1.36)
    b = q["cerebro"]
    a = Vector(b.location)
    _graba(b, 0, location=[a + Vector((0, 0, 2.0 * (1 - sube(-.55, ia + .02, x)) ** 1.3 - (.05 * math.exp(-(x - ia) * 14) * math.sin((x - ia) * 40) if x > ia else 0))) for x in t], rotation_euler=[(0, 0, 1.5 * (1 - sube(-.4, ia, x))) for x in t])
    prende(q["masa"], (0, .45), (max(.05, ia - .05), .45), (ia + .08, .95), (ia + .35, .55), (c.dura, .62))
    prende(q["ojos"], (0, 0), (ia + .06, 0), (ia + .14, 4), (ia + .22, 1), (ia + .30, 3.2), (c.dura, 3))
    k, x = [(0, 0), (habla - .02, 0)], habla
    while x < c.dura:
        k += [(x + .05, 4.0), (x + .12, .8)]
        x += .16
    prende(q["boca"], *k)
    punto((0, CY - 2.2, 9.0), 0, .4, None, ((0, 60), (ia, 80), (ia + .10, 200), (ia + .4, 110)))
    Ps.lampara((-2.8, 1.2, 9.4), (0, 7.4, 8.2), 420, .9, 4800)
    Pa.camina(c, (1.15, .55, 7.1), (0, CY - .1, 8.35), 30, 5.0, (0, CY - .9, 8.3), anda=.55)


def inventa(c):
    """El coloso abre la boca y escupe etiquetas de precio en blanco, a cientos."""
    Pa.sala(tramos=6)
    q, t, z = coloso((0, CY, 0), piezas=1, ojos=2.6, boca="abierta"), fotos(c), random.Random(6)
    luces(CY, .9)
    prende(q["boca"], (0, 3.5), (c.dura, 4.5))
    g = q["cabeza"]
    _graba(g, 0, location=[Vector(g["casa"]) + Vector((.02 * math.sin(31 * x), 0, .025 * math.sin(37 * x))) for x in t], rotation_euler=[(-.05 + .02 * math.sin(26 * x), .03 * math.sin(19 * x), .05 * math.sin(6 * x)) for x in t])
    w, h = .26, .15
    con = [(-w, h), (-w, -h), (w * .62, -h), (w, -h * .35), (w, h * .35), (w * .62, h)]
    ag = [(w * .74 + .028 * math.cos(2 * math.pi * i / 16), .028 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    ms = [recorte("etiqueta", [con, ag], .012, papel(k, "etiqueta" + k), (0, 0, -9), r=.003) for k in ("#CDBF9F", "#B9A987", "#DDD0B4")]
    N = 210
    for i in range(N):
        o = Pa.otra(ms[i % 3])
        s0 = -.75 + (c.dura + .75) * i / N
        p, v = Vector((z.uniform(-.5, .5), CY - .95, 7.12 + z.uniform(-.2, .2))), Vector((z.gauss(0, 1.5), -z.uniform(3.2, 7.5), z.uniform(-2.2, 1.3)))
        e, g0 = Vector((z.uniform(-9, 9), z.uniform(-9, 9), z.uniform(-6, 6))), z.uniform(0, 6)
        k = z.uniform(.8, 1.5)
        o.scale = (k,) * 3
        L = []
        for x in t:
            s = x - s0
            L.append(p + v * s * math.exp(-.35 * max(0, s)) + Vector((0, 0, -3.4 * s * s)) if s >= 0 else Vector((0, CY - .3, 7.2 - .001 * x)))
        _graba(o, 0, location=L, rotation_euler=[tuple(e * max(0, x - s0) + Vector((g0, 0, g0))) for x in t])
    punto((0, CY - 1.6, 7.0), 170, .3)
    f = foco((-2.6, .2, 8.6), (0, 5, 6.0), 190, .9, 4800, nombre="lluvia")
    f.visible_camera = f.visible_glossy = False
    Pa.camina(c, (-1.0, .1, 6.0), (.05, CY - .5, 7.25), 27, 6.3, (0, CY - 1.6, 7.1), anda=.4)


def lista(c):
    """En el archivo infinito, una lista de cuarenta metros se desenrolla pasillo adentro, desde los pies de la cámara, y va dejando encima las piezas del taller."""
    m = Ar.nave(40, 3)
    Ar.tarde()
    Ar.fondo("#5A4430", .26)
    t, w, R = fotos(c), 2.3, .46
    frente = lambda x: 1.2 + 14.5 * sube(-.9, c.dura * 1.25, x)
    # el papel y sus renglones existen enteros; se ven solo hasta donde ha llegado el rollo
    ma = [papel("#EFE5CF", "lista"), Ps._una("tinta", lambda: liso("#3A322A", .8))]
    for q in ma:
        N, L = q.node_tree.nodes, q.node_tree.links
        s = next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"]
        v, g, xy, mm, tr, mx = [N.new("ShaderNode" + k) for k in ("Value", "NewGeometry", "SeparateXYZ", "Math", "BsdfTransparent", "MixShader")]
        mm.operation = "GREATER_THAN"
        for a, b in ((g.outputs["Position"], xy.inputs[0]), (xy.outputs[1], mm.inputs[0]), (v.outputs[0], mm.inputs[1]), (mm.outputs[0], mx.inputs[0]), (s.links[0].from_socket, mx.inputs[1]), (tr.outputs[0], mx.inputs[2]), (mx.outputs[0], s)):
            L.new(a, b)
        for i, x in enumerate(t):
            v.outputs[0].default_value = frente(x)
            v.outputs[0].keyframe_insert("default_value", frame=1 + i)
    caja("papel", (w, 48, .006), ma[0], (0, 20, .004), r=0)
    for i in range(-1, 10):
        obj("renglones", renglones(w, 4.4, 9, 1 + i % 3), None, (0, 2.2 + 4.4 * i, .012))
    crema = papel("#E4D8BE", "rollo-papel")
    ro = padre("rollo")
    q = torno("rollo", [(.10, -w / 2), (R - .02, -w / 2), (R, -w / 2 + .02), (R, w / 2 - .02), (R - .02, w / 2), (.10, w / 2)], crema, vueltas=96, gira=(0, 90, 0))
    q2 = torno("alma-rollo", [(0, -w / 2 - .12), (.09, -w / 2 - .12), (.09, w / 2 + .12), (0, w / 2 + .12)], Bo.bronce(), vueltas=40, gira=(0, 90, 0))
    for k in range(7):  # las vueltas del papel, en el canto
        for s in (-1, 1):
            pega(ro, torno("vuelta", [(.13 + .045 * k, 0), (.135 + .045 * k, .003), (.14 + .045 * k, 0)], Ps._una("raya-rollo", lambda: liso("#8A7C62", .9)), (s * (w / 2 + .001), 0, 0), 64, (0, 90 * s, 0)))
    pega(ro, q, q2)
    _graba(ro, 0, location=[(0, frente(x), R + .01) for x in t], rotation_euler=[((frente(0) - frente(x)) / R, 0, 0) for x in t])
    # encima, las piezas
    d = Co.disco(.42)
    r = Co.rueda()
    mo = Co.motor(lumbre("arde-poco", .6))
    ba = Co.muelle(.60, .13, 6, .020)
    for o, en, k, g in ((d, (.62, 3.4, .06), 1.2, .4), (r, (-.62, 5.2, .33), 1.4, -.5), (mo, (.52, 7.6, .20), 1.6, .6), (ba, (-.60, 9.8, .02), 1.6, 0)):
        o.location, o.rotation_euler = (en[0], en[1], en[2] * k), (0, 0, g)
        pasa = next((x for x in t if frente(x) > en[1] + .75), c.dura)  # salen en cuanto el rollo ha pasado
        _graba(o, 0, scale=[(max(.001, k * (sube(pasa, pasa + .14, x) * 1.12 - .12 * sube(pasa + .12, pasa + .24, x))),) * 3 for x in t])
    foco((-1.4, -1.0, 4.6), (0, 3.0, 0), 230, 1.0, 5000, nombre="principal").visible_camera = False
    foco((1.7, 6, 4.4), (0, 9, 0), 260, 1.0, 4500, nombre="piezas").visible_camera = False
    Ar.figura((1.45, 10.8, 0), -8, paso=.10)
    Ar.viaje(c, lambda x: Vector((.05, -2.3 + .30 * x, 2.75)), lambda x: Vector((0, 8.0, .75)), 25, 6.3, lambda x: Vector((0, 4.0, .1)), .02)
    Ar.bruma(62, "#E8C093", .21, 12)


def foto(c):
    """Una foto instantánea de cuatro metros cuelga en el palacio: dentro está el coche del cliente, de verdad."""
    Pa.sala(tramos=6)
    t, p = fotos(c), padre("instantanea", (0, 3.6, 5.6))
    cr = papel("#EFE7D6", "marco-foto")
    e = padre("marco", (0, 0, -4.55))
    pega(p, e)
    l, h0 = 3.05, .98
    pega(e, recorte("marco", [redondo(3.6, 4.4, .05), [(-l / 2, h0 - 2.2), (l / 2, h0 - 2.2), (l / 2, h0 + l - 2.2), (-l / 2, h0 + l - 2.2)]], .07, cr, (0, 0, 2.2), (90, 0, 0), r=.012))
    s, pa, su = Ps.Obra(), Ps._una("cielo-foto", lambda: liso("#A99C84", .95, mancha=.12, grano=8)), Ps._una("suelo-foto", lambda: liso("#6E675E", .8, mancha=.3, grano=30))
    f0, H = 2.6, h0 + l
    s.caja(-l / 2 - .02, l / 2 + .02, f0, f0 + .04, h0 - .05, H + .05, pa, 0)
    s.caja(-l / 2 - .02, l / 2 + .02, .04, f0, h0 - .05, h0, su, 0)
    s.caja(-l / 2 - .02, l / 2 + .02, .04, f0, H, H + .05, pa, 0)
    for k in (-1, 1):
        s.caja(*sorted((k * l / 2, k * (l / 2 + .05))), .04, f0, h0 - .05, H + .05, pa, 0)
    pega(e, Ps.coloca("diorama", s.fin("diorama")))
    k = Co.coche((.02, 1.32, h0), -128, color="#66716F", escala=.66, faros=2.5)
    pega(e, k)
    for en, w, tam in (((-1.0, .35, H - .15), 46, .5), ((1.0, .5, H - .15), 30, .5)):
        o = Ps.lampara(en, (0, 1.4, h0 + .4), w, tam, 5400)
        o.parent = e
    for x in (-1.5, 1.5):
        pega(p, torno("cuerda", [(.018 + .003 * math.sin(i * 1.9), i * .05) for i in range(170)], liso("#8A6E45", .95, nombre="soga"), (x, 0, -.20), 8))
    _graba(p, 0, location=[(0, 3.6, 5.6 + 1.3 * (1 - sube(-.7, .55, x)) - .03 * math.exp(-max(0, x - .5) * 6) * math.sin(max(0, x - .5) * 20)) for x in t], rotation_euler=[(.02 * math.sin(2.2 * x), .022 * math.sin(2.8 * x + 1), .05 * math.sin(1.6 * x)) for x in t])
    Ps.lampara((-3.4, -2.0, 6.0), (0, 3.5, 2.9), 420, 1.2, 4900)
    Pa.figura((-1.35, .5, 0), -16)
    Pa.camina(c, (.25, -4.6, 1.95), (0, 3.6, 3.15), 26, 5.6, (0, 3.6, 2.8), anda=.45)


def ojos(c):
    """Al coloso se le encienden los ojos: dos rayos naranjas bajan y recorren el coche."""
    Pa.sala(tramos=6, haces=.30, luz=.30)
    q, t = coloso((0, CY, 0), piezas=2, ojos=0), fotos(c)
    luces(CY, .28)
    en, ve = Vector((.35, 1.15, 0)), c.en("ojos", si_no=0)
    Co.coche(tuple(en), 62, color="#66716F", faros=.4)
    prende(q["ojos"], (0, 1.5), (ve + .10, 9), (ve + .2, 6), (c.dura, 7))
    fuerza = lambda x: sube(ve - .10, ve + .16, x)
    for i, s in enumerate((-1, 1)):
        a = Vector((s * .56, CY - .95, 7.84))
        sp = D.lights.new("rayo", "SPOT")
        sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = LUZ, math.radians(13), .5, .12
        o = obj("rayo", sp, None, a)
        o.visible_camera = o.visible_glossy = False
        lar = 10.4
        k = La.haz(a, a + Vector((0, 0, -lar)), .28, 1.15, 5.0, NARANJA)
        G = []
        for x in t:
            u = 1.75 * math.sin(2.6 * x - 1.2 + .35 * i)
            m = en + Vector((.47 * u + s * .50, .88 * u, .55))
            G.append(tuple((m - a).to_track_quat("Z", "Y").to_euler()))
        _graba(k, 0, rotation_euler=G)
        _graba(o, 0, rotation_euler=[tuple((Euler(g).to_matrix() @ Euler((math.pi, 0, 0)).to_matrix()).to_euler()) for g in G])
        for j, x in enumerate(t):
            sp.energy = 11000 * fuerza(x)
            sp.keyframe_insert("energy", frame=1 + j)
    punto((0, CY - 2.0, 7.7), 0, .4, None, ((0, 60), (ve + .15, 260)))
    f = foco((-3.0, -2.5, 2.6), tuple(en + Vector((0, 0, .7))), 60, 1.0, 5200, nombre="coche")
    f.visible_camera = False
    Pa.camina(c, (-1.15, -4.7, 1.15), (.10, 6, 4.1), 24, 5.6, (.2, 1.4, .9), anda=.6)


def presupuesto(c):
    """El presupuesto, una hoja enorme, cae despacio en la nave vacía; al fondo, el cliente ya se va."""
    Pa.sala(tramos=6)
    t, w, h = fotos(c), 2.5, 3.5
    p = padre("hoja")
    o = recorte("hoja", [redondo(w, h, .02, 3)], .012, papel("#F1E8D6", "hoja"), r=.003)
    r = obj("renglones", renglones(w, h * .74, 9, 5, .012))
    r.location.y = -.12
    s = Ps.Obra()
    s.caja(-w * .40, -w * .05, h * .40, h * .435, .006, .012, Ps._una("tinta", lambda: liso("#3A322A", .8)), 0)
    ca = Ps.coloca("cabecera", s.fin("cabecera"))
    for me in (o, r, ca):  # la comba de la hoja, a base de cortar en tiras
        lugar = Vector(me.location)
        m = Co._malla(me)
        b = bmesh.new()
        b.from_mesh(m)
        for q in np.arange(-h / 2 + .12, h / 2, .16):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, q, 0), plane_no=(0, 1, 0), dist=1e-6)
        for v in b.verts:
            v.co += lugar
            v.co.z += .22 * math.sin((v.co.y / h + .5) * 4.4) + .05 * v.co.x * math.sin(v.co.y * 1.4)
        b.to_mesh(m)
        b.free()
        pega(p, obj("hoja-comba", m))
    _graba(p, 0, location=[(.55 - .95 * math.sin(1.9 * x + .3), 2.7, 3.05 - 1.15 * x) for x in t], rotation_euler=[(1.02 + .22 * math.sin(2.6 * x), .30 * math.cos(1.9 * x + .3), .22 - .3 * x) for x in t])
    f = Pa.figura((.55, 9.5, 0), -4)
    _graba(f, 0, location=[(.55 + .02 * math.sin(7 * x), 9.5 + 1.5 * x, .02 * abs(math.sin(7 * x))) for x in t])
    l = foco((-3.4, -1.0, 5.6), (0, 2.7, 2.4), 420, 1.0, 4800, nombre="hoja")
    l.visible_camera = l.visible_glossy = False
    Pa.camina(c, (0, -3.6, 1.15), (.05, 8, 2.5), 25, 5.6, (0, 2.7, 2.4), anda=.35)


def dia(c):
    """Pasa un día entero por los ventanales, de la tarde a la noche y a la mañana, y el coloso, que no se ha movido, manda su mensaje."""
    Pa.sala(tramos=6, haces=0)
    q, t = coloso((0, CY, 0), piezas=4, ojos=1.6), fotos(c)
    luces(CY, .55)
    man = c.en("siguiente", si_no=1.5)
    noche = lambda x: sube(.10, .55, x) * (1 - sube(man - .42, man + .05, x))
    sol = D.objects["sol"]
    for i, x in enumerate(t):
        n = noche(x)
        v = Vector((1, .55 - 1.5 * sube(-.1, .60, x), -.50 - .25 * x)) if x < (man + .2) / 2 else Vector((1, .85 - 1.15 * sube(man - .5, c.dura + .3, x), -.42 - .35 * sube(man - .4, c.dura, x)))
        sol.rotation_euler = v.normalized().to_track_quat("-Z", "Y").to_euler()
        sol.data.energy = 30 * (1 - n) ** 1.5
        sol.keyframe_insert("rotation_euler", frame=1 + i)
        sol.data.keyframe_insert("energy", frame=1 + i)
    for m in D.materials:
        if m.name.startswith("cielo"):
            k = next(o for o in m.node_tree.nodes if o.type == "EMISSION").inputs[1]
            f0 = k.default_value
            for i, x in enumerate(t):
                k.default_value = f0 * (1 - .93 * noche(x))
                k.keyframe_insert("default_value", frame=1 + i)
    for o in [o for o in D.objects if o.name.split(".")[0] in ("aire", "contraluz") or (o.type == "LIGHT" and o.data.type == "AREA" and o.location.y > 0)]:
        w = o.data.energy
        for i, x in enumerate(t):
            o.data.energy = w * (1 - .88 * noche(x))
            o.data.keyframe_insert("energy", frame=1 + i)
    g = globo(lumbre("respuesta", .75, NARANJA), 1.5, espejo=-1)
    u = lambda x: sube(man - .30, c.dura + .25, x)
    _graba(g, 0, location=[(.35 * u(x), CY - 1.3 - 4.9 * u(x), 5.0 - 1.35 * u(x)) for x in t], rotation_euler=[(0, .06 * math.sin(3 * x), .25 * u(x)) for x in t], scale=[(max(.001, min(1, u(x) * 4)),) * 3 for x in t])
    punto((.3, 2.6, 3.7), 0, .5, None, ((0, 0), (man - .28, 0), (c.dura, 260)))
    Pa.figura((-.95, 1.6, 0), -10)
    Pa.camina(c, (-3.7, -3.4, .95), (.25, 8, 4.85), 23, 5.6, (0, 4, 3.5), anda=.6)


def reloj(c):
    """El suelo del palacio es un reloj de siete metros, desde arriba: la aguja naranja da la vuelta entera y alguien, en el centro, la ve pasar."""
    Pa.sala(tramos=5)
    t, cy, R = fotos(c), 3.6, 3.35
    s, B = Ps.Obra(), Bo.bronce()
    esf = Ps._una("esfera", lambda: Ar.obra("esfera", "marble_01", 3.0, .62, .45, (.3, .6), .004))
    torno("esfera", [(0, .03), (R, .03), (R + .02, .02), (R + .02, 0)], esf, (0, cy, 0), 160)
    for r0, r1 in ((R, R + .20), (R * .66, R * .675), (R * .945, R * .955)):
        torno("aro", [(r0, 0), (r0, .05 if r1 - r0 > .1 else .036), (r1, .05 if r1 - r0 > .1 else .036), (r1, 0)], B, (0, cy, 0), 160)
    for i in range(24):
        a, g = 2 * math.pi * i / 24, i % 6 == 0
        l, w = (R * .24, .17) if g else (R * .15, .075)
        s.caja(-w / 2, w / 2, R * .93 - l, R * .93, .03, .05, B, .008, Matrix.Translation((0, cy, 0)) @ Matrix.Rotation(-a, 4, "Z"))
    Ps.coloca("horas", s.fin("horas"))
    m, e = lumbre("aguja", .9, NARANJA), padre("aguja", (0, cy, 0))
    pega(e, recorte("aguja", [[(-.09, -.55), (.09, -.55), (.065, R * .72), (.16, R * .74), (0, R * .92), (-.16, R * .74), (-.065, R * .72)]], .05, m, (0, 0, .13), r=.01), torno("eje", [(0, .20), (.18, .20), (.22, .16), (.22, .03)], B, vueltas=48))
    giro = lambda x: -.5 - 2 * math.pi * (1.02 * sube(-.35, .98, x) + .02 * x)
    _graba(e, 0, rotation_euler=[(0, 0, giro(x)) for x in t])
    lz = punto((0, R * .5, .45), 60, .3, e)
    sol = D.objects["sol"]
    for i, x in enumerate(t):  # y el sol, con ella
        v = Vector((1, .9 - 1.6 * sube(-.2, 1.1, x), -1.0)).normalized()
        sol.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
        sol.keyframe_insert("rotation_euler", frame=1 + i)
    f = foco((-2.5, cy - 2, 8.5), (0, cy, 0), 520, 2.0, 5000, nombre="esfera")
    f.visible_camera = f.visible_glossy = False
    Pa.figura((.0, cy + .42, .03), -10)
    o = Pa.camina(c, (.25, -1.5, 8.6), (0, cy + .1, 0), 24, 6.3, (0, cy, 0), anda=.6)


def furgonetas(c):
    """Doce furgonetas entran en el palacio en formación, con los faros encendidos."""
    Pa.sala(tramos=8)
    t = fotos(c)
    for f in range(4):
        for k in range(3):
            y = 1.2 + 6.1 * f + (.0 if k == 1 else .9)
            p = Co.coche((-3.05 + 3.05 * k, y, 0), -90, "furgoneta", "#8B8270", faros=14.0)
            _graba(p, 0, location=[(-3.05 + 3.05 * k, y + 1.7 - 1.7 * x + .35 * x * x, .006 * math.sin(20 * x + k + f)) for x in t])
            for r in p["ruedas"]:
                g = r.rotation_euler.z
                _graba(r, 0, rotation_euler=[(0, (4.8 * x) * (1 if g < 1 else -1), g) for x in t])
            if f == 0:
                l = Ps.lampara((-3.05 + 3.05 * k, y - 2.0, .9), (-3.05 + 3.05 * k, y - 8, -.2), 90, .5, 4300)
    Ps.lampara((-3.6, -5, 6.5), (0, 3, 1.4), 480, 1.8, 4900)
    Ps.lampara((2.5, 6, 9.5), (0, 12, 1.5), 700, 3.0, 5200)
    Pa.figura((1.50, -2.2, 0), 6)
    Pa.camina(c, (0, -8.6, 3.35), (0, 10, 2.1), 25, 6.3, (0, 0, 1.2), anda=.5)


def llama(c):
    """El coloso no contesta: se abren las puertas grandes y sale una persona, a contraluz."""
    par = muro_arcos([(0, 3.9, 5.0)])[0]
    for e in par:
        Ps.girar(e, -.24, 104, 1.05)
    s = Ps.Obra()
    s.caja(-9, 9, 9.0, 9.05, -.5, 16, Ps.brilla("luz-oro", "#F0A02C", 1.7), 0)
    s.caja(-5, 5, .3, 9.0, -.12, -.004, Ps.losa_clara(), 0)
    for n in range(7):
        s.caja(-2.6, 2.6, 3.0 + .42 * n, 7.5, .17 * n, .17 * (n + 1), Ps.piedra(), .015)
    for o in [o for o in D.objects if o.name.startswith("cuarto")]:
        D.objects.remove(o)
    Ps.coloca("gloria", s.fin("gloria"))
    t = fotos(c)
    f = Ps.figura((0, 2.6, 0), 1.84, semilla=9, gira=180)
    _graba(f, 0, location=[(.02 * math.sin(6 * x), 2.5 - 1.25 * x, .018 * abs(math.sin(6 * x))) for x in t])
    Ps.lampara((0, 7.5, 5.5), (0, -3, .3), 2600, 2.6, 0, 3)
    for x in (-1, 1):
        Ps.lampara((x * 2.6, 3.4, 3.6), (0, 1.6, 1.2), 160, .8, 0, 2)
    Ps.lampara((-6, -8, 6.5), (.5, 0, 2.6), 620, 1.6, 4800)
    Ps.lampara((1, -13, 4.5), (0, 0, 1.6), 110, 2.5, 5000)
    Ps.cielo("#FFDDB4", .04)
    o = Ps.camina(c, (0, -7.4, .45), (0, 40, 2.0), lente=26, f=5.6, enfoca=(0, 1.4, 1.2), anda=1.0)
    o.data.shift_y = .17
    Ps.ligero()


def podio(c):
    """Lo que más se vende sube: columnas de piedra con piezas encima, y la más alta se enciende."""
    Pa.sala(tramos=6)
    t, mas = fotos(c), c.en("vende", si_no=.28)
    d = Co.disco(.50)
    d.rotation_euler = (math.pi / 2, 0, 0)
    r = Co.rueda()
    r.scale = (1.55,) * 3
    k = Co.muelle(.75, .16, 6, .024)
    mo = Co.motor(lumbre("arde-podio", .1))
    ba = padre("bateria")
    pega(ba, caja("bateria", (.62, .36, .40), Co._negro(), r=.03), *[torno("borne", [(0, .06), (.04, .06), (.045, 0), (0, 0)], Co._acero(), (x, 0, .40), 24) for x in (-.2, .2)])
    qs = [(-2.05, 1.05, k, 0, 0), (-1.05, 1.85, mo, .24, 1.35), (0, 3.55, r, .51, 1), (1.05, 2.35, d, .50, 1), (2.05, 1.35, ba, 0, 1.15)]
    for i, (x, h, o, z, e) in enumerate(qs):
        p = padre("columna")
        s = Ps.Obra()
        s.caja(-.40, .40, -.40, .40, -5, -.22, Bo.roca(), .02)
        s.caja(-.46, .46, -.46, .46, -.22, -.12, Bo.roca2(), .025)
        s.caja(-.52, .52, -.52, .52, -.12, 0, Bo.roca(), .03)
        pega(p, Ps.coloca("columna", s.fin(f"columna{i}")), o)
        o.location = (0, 0, z)
        if e:
            o.scale = (e if o is not r else 1.55,) * 3
        y = 3.0 + .30 * abs(i - 2)
        _graba(p, 0, location=[(x, y, h * (.30 + .70 * sube(-.35, mas + .30 + .05 * abs(i - 2), a)) + .02 * a) for a in t])
        if i != 2:
            o.rotation_euler.z += .35 * (1 if x < 0 else -1)
        else:
            _graba(o, 0, rotation_euler=[(0, 0, -.55 + .9 * a) for a in t])
    punto((0, 1.9, 4.2), 0, .35, None, ((0, 20), (mas, 60), (mas + .30, 420)))
    aro = torno("halo", [(.60, 0), (.60, .03), (.66, .03), (.66, 0)], lumbre("halo", 0), vueltas=96)
    prende(D.materials["halo"], (0, .3), (mas, .5), (mas + .28, 5))
    aro.parent, aro.location = r.parent, (0, 0, -.20)
    Ps.lampara((-3.6, -1.5, 5.6), (0, 3, 2.2), 480, 1.2, 4800)
    Ps.lampara((3.6, .4, 2.6), (0, 3, 2.0), 160, 1.2, 5600)
    Pa.figura((-1.42, .2, 0), -14)
    Pa.camina(c, (.15, -4.0, 1.45), (0, 3.0, 2.60), 24, 5.6, (0, 2.7, 2.4), anda=.35)
