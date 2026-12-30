"""Las escenas de «Claude tiene cuatro cerebros»: un palacio de piedra con una piscina de monedas dentro, a tamaño de persona. Todo en metros; el eje es y (hacia el fondo) y el suelo z = 0.
Un solo color vivo, el dorado: lo que se gasta (las monedas) y quien lo gasta (la gorra, la borla, el casco, la máquina). Cada función recibe `c`: c.dura, y c.en("palabra", si_no=…) para clavar un gesto a la voz."""
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

from taller import *
from piezas import archivo as Ar, atrezzo as At, cerebro as Ce, excavadora as Ex, fichas as Fi, imposible as Im, laton as La, palacio as Pa, pasillos as Ps, piscina as Pi
from piezas.archivo import lupa
from piezas.cuatro import dentro, sacude
from piezas.imposible import equipo
from piezas.laton import _graba, _sube
from piezas.munecos import padre, pega
from piezas.palacio import cartas

ORO, ES = "#D9A441", 32  # el dorado de todo; cuántas veces la piscina de juguete
MX, MY = Pi.A * ES / 2, Pi.LA * ES / 2  # medio ancho y medio largo del agua (2,56 x 3,84); con el brocal, 3,26 x 4,54
NIVEL = -.10


# ── lo que se repite ───────────────────────────────────────────────────
def fotos(c):
    return np.arange(round(c.dura * FPS) + 3) / FPS


def dora(os, *luces):
    """Telas de luz que solo ve el oro: (desde, hacia, vatios, ancho, alto, kelvin)."""
    g = D.collections.new("oro")
    for o in os:
        g.objects.link(o)
    for en, a, w, t, al, k in luces:
        l = foco(en, a, w, t, k, alto=al, nombre="reflejo")
        l.visible_diffuse = l.visible_camera = False
        l.light_linking.receiver_collection = g


def oro_liso():
    return Pa._una("oro-liso", lambda nombre: liso(ORO, .24, 1.0, mancha=.3, grano=40, nombre=nombre))


def bano(cy=3.5, tramos=5, escalera=.034, **k):
    """La sala del palacio con el suelo abierto y la piscina dentro. Devuelve la y del muro del fondo."""
    Pa.sala(tramos=tramos, **k)
    D.objects.remove(D.objects["suelo"])
    y0, y1 = -9.7, -9.7 + Pa.TRAMO * tramos
    fuera = [(x * ES, y * ES + cy) for x, y in Pi.d_(.018)]
    recorte("suelo", [[(-6, y0), (6, y0), (6, y1 + 6), (-6, y1 + 6)], fuera], .06, Pa._una("damero", Pa._damero), (0, 0, -.03), r=.001)
    p = Pi.piscina((0, cy, .10 - Pi.BROCAL * ES), 0, "#3E5552", escalera)
    p.scale = (ES,) * 3
    return y1


def mar(c, cy=3.5, nivel=NIVEL, ola=.045, hueco=None, semilla=3):
    """La piscina llena de monedas, que ondean como el agua. `hueco(x, y)`: cuánto se hunde en cada punto. Devuelve los mantos."""
    z, ms, t, q = random.Random(semilla), [Pa._manto(1.15, 1900, s) for s in range(4)], fotos(c), []
    h_ = hueco or (lambda x, y: 0)

    def alto(x, y, t):
        return ola * (np.sin(x * 1.5 + t * 3.1) * .6 + np.sin(y * 1.9 - t * 3.7 + x * .6) + .5 * np.sin((x + y) * 3.1 + t * 4.6)) - h_(x, y)
    for y in np.linspace(cy - MY + .42, cy + MY - .42, 12):  # nunca más afuera: el manto asomaría por encima del brocal
        for x in np.linspace(-MX + .42, MX - .42, 8):
            X, Y = float(x) + z.uniform(-.07, .07), float(y) + z.uniform(-.07, .07)
            o = obj("manto", z.choice(ms), None, (X, Y, nivel))
            o.rotation_mode = "QUATERNION"
            g, d = Euler((0, 0, z.uniform(0, 6.28))).to_quaternion(), .05
            nx, ny = -(alto(X + d, Y, t) - alto(X - d, Y, t)) / (2 * d), -(alto(X, Y + d, t) - alto(X, Y - d, t)) / (2 * d)
            _graba(o, 0, location=[(X, Y, nivel + a) for a in alto(X, Y, t)],
                   rotation_quaternion=[tuple(Vector((0, 0, 1)).rotation_difference(Vector((a, b, 1)).normalized()) @ g) for a, b in zip(nx, ny)])
            q.append(o)
    xs, ys = np.linspace(-MX - .3, MX + .3, 40), np.linspace(cy - MY - .3, cy + MY + .3, 56)
    me = D.meshes.new("masa")
    me.from_pydata([(float(a), float(b), nivel - .10 - float(h_(a, b))) for b in ys for a in xs], [], [(j * 40 + i, j * 40 + i + 1, j * 40 + 41 + i, j * 40 + 40 + i) for j in range(55) for i in range(39)])
    me.shade_smooth()
    obj("masa", me, liso("#6E4E1A", .9, nombre="masa"))
    return q


def sueltas(c, n, sale, v0, suelo=NIVEL, desde=0.0, hasta=None, k=1.0, semilla=9):
    """n monedas que vuelan: `sale(t, z)` da de dónde sale cada una en el segundo t y `v0(z)` con qué velocidad. Se hunden al llegar a `suelo`."""
    z, t, q = random.Random(semilla), fotos(c), []
    hasta = c.dura if hasta is None else hasta
    for i in range(n):
        s0 = desde + (hasta - desde) * (i + z.random()) / n
        p, v = Vector(sale(s0, z)), Vector(v0(z))
        o = Pa._pon(Pa._tipo(z), p, Vector((0, 0, 1)), z, 60)
        o.scale = (Pa.K * k,) * 3
        g, e, w = o.rotation_quaternion.copy(), Vector((z.gauss(0, 1), z.gauss(0, 1), z.gauss(0, .4))).normalized(), z.uniform(7, 18)
        L, Q = [], []
        for x in t:
            s = x - s0
            h = p.z + v.z * s - 4.9 * s * s
            L.append((p.x + v.x * s, p.y + v.y * s, h if s >= 0 and h > suelo else suelo - .5 - .001 * x))
            Q.append(tuple(Quaternion(e, w * s) @ g))
        _graba(o, 0, location=L, rotation_quaternion=Q)
        q.append(o)
    return q


def lleno(cual, en, gira, k):
    """Un chupito, un vaso o un cubo colmado, `k` veces su tamaño, sin monedas caídas alrededor."""
    p = Fi.recipiente(cual, en, gira)
    P, Q = dentro(cual)
    pega(p, Fi.monton("fichas-" + cual, P[None], Q[None]))
    D.objects["ficha-molde"].data.materials[0] = La.laton("oro", .35)
    p.scale = (k,) * 3
    return p


def cabeza(f, alto, pieza, k, sube=0.0):
    """Le pone algo en la cabeza a una figura de `pasillos` (que mira a +y; lo de atrezzo mira a −y)."""
    pieza.scale = (1,) * 3
    pieza.parent = f
    pieza.location, pieza.rotation_euler.z = (0, -.004, alto - .100 + sube), math.pi
    return pieza


def chaval(en, gira=0):
    """15 años: bajito, delgado, con mochila y una gorra dorada."""
    f = Ps.figura(en, alto=1.42, bajo=.62, hombros=.165, cintura=.15, vuelo=.165, hondo=.115, cabeza=.96, gira=gira, semilla=3)
    m, m2 = liso("#6B5A44", .85, relieve=.5, grano=300, nombre="lona"), liso("#3A2C20", .8, nombre="cuero-mochila")
    pega(f, caja("saco", (.27, .15, .38), m, (0, -.175, .70), r=.045), caja("bolsillo", (.20, .06, .17), m, (0, -.255, .73), r=.025), caja("tapa", (.275, .165, .05), m2, (0, -.175, 1.045), r=.022))
    cabeza(f, 1.42, At.gorra(8.2, ORO, "#B98524"), 8.2)
    return f


def hoja_arco(ancho, imposta, s):
    """Media puerta de arco, de pie, con la bisagra en x = 0: s = −1 la izquierda, 1 la derecha. Cuarterones y clavos dorados."""
    r, w, q = ancho / 2, ancho / 2, Ps.Obra()
    k = min(1, ancho / 2.4)
    cont = [(-s * w, .01)] + [(0, .01)] + [(s * r * math.cos(a) - s * w, imposta + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 18)]
    cont = [(x + s * .006 * (abs(x) > w - .01), z) for x, z in cont]
    q.corta([cont if s > 0 else cont[::-1]], .10 * k + .02, Ps.nogal(), Ps.FRENTE(), .008)
    n = max(2, round(imposta / 1.25))
    alto = (imposta - .1) / n
    for j in range(n):
        for i in range(1 if ancho < 1.4 else 2):
            c = 1 if ancho < 1.4 else 2
            a = (w - .10 * k) / c
            x0 = .06 * k + i * a
            xs = sorted((-s * (x0 + .05 * k), -s * (x0 + a - .05 * k)))
            z0, z1 = .1 + j * alto + .08 * k, .1 + (j + 1) * alto - .08 * k
            q.caja(*xs, -.10 * k - .02, 0, z0, z1, Ps.nogal(), .02 * k)
            q.caja(xs[0] + .07 * k, xs[1] - .07 * k, -.13 * k - .02, 0, z0 + .07 * k, z1 - .07 * k, Ps.nogal(), .02 * k)
    q.caja(*sorted((-s * (w - .16 * k), -s * (w - .08 * k))), -.24 * k - .02, 0, imposta * .42, imposta * .42 + .55 * k, Ps.dorado(), .015 * k)
    return q.fin("hoja-arco")


def muro_arcos(ps, alto=14, medio=9, grueso=.6):
    """Un muro de yeso con puertas de arco [(x, ancho, imposta)…], sus molduras, sus dos hojas y el cuarto dorado de detrás. Devuelve los ejes de cada puerta."""
    s = Ps.Obra()
    fuera = [(-medio, 0)]
    for x, a, i in ps:
        h = Ps.medio_punto(x, a, 0, i)
        fuera += [h[0]] + h[:1:-1] + [h[1]]
    s.corta([fuera + [(medio, 0), (medio, alto), (-medio, alto)]], grueso, Ps.yeso(), Ps.FRENTE(grueso / 2), .012)
    for x, a, i in ps:
        h, k = Ps.medio_punto(x, a, 0, i), min(1.3, .45 + a / 3)
        for m, g in ((.24 * k, .10 * k), (.15 * k, .18 * k), (.06 * k, .13 * k)):
            o = Ps.medio_punto(x, a, 0, i, m)
            s.corta([[o[0]] + o[:1:-1] + [o[1], h[1]] + h[2:] + [h[0]]], g, Ps.piedra(), Ps.FRENTE(0), .014)
    G = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    s.tira([(d, 8.6 + h) for d, h in ((-.05, 0), (.03, .01), (.04, .06), (.10, .11), (.16, .14), (.22, .16), (.22, .23), (.18, .26), (-.05, .27))], -medio, medio, Ps.piedra(), G)
    Ps.coloca("muro", s.fin("muro"))
    Ps.coloca("suelo", Ps.techo_suelo_llano(2 * medio, 26), (-medio, -15.6, 0))
    ejes = []
    for x, a, i in ps:
        par = []
        for l in (-1, 1):
            e = D.objects.new("eje", None)
            bpy.context.scene.collection.objects.link(e)
            e.location = (x + l * a / 2, .22, 0)
            Ps.coloca("hoja", hoja_arco(a, i, l)).parent = e
            e["abre"] = -l
            par.append(e)
        w, h = Ps.Obra(), i + a / 2
        w.caja(x - a, x + a, 3.2, 3.25, 0, h + 1, Ps.fondo_dorado(), 0)
        w.caja(x - a, x + a, .3, 3.2, -.1, -.001, Ps.losa_clara(), 0)
        for l in (-1, 1):
            w.caja(*sorted((x + l * (a / 2 + .12), x + l * (a / 2 + .16))), .6, 3.2, 0, h + 1, Ps.yeso(), 0)
        Ps.coloca("cuarto", w.fin("cuarto"))
        ejes.append(par)
    return ejes


def tarde_muro(ancho=2.0, a=(1.75, 0, 2.75), w=8.5):
    """El sol de la tarde entra por un ventanal que no se ve y deja su dibujo en el muro."""
    s = Ps.Obra()
    s.corta([Ps.rect(-16, 16, -12, 16), Ps.medio_punto(0, ancho, 0, 3.0)], .1, Ps.negro(), None, 0)
    for x in (-.35, .35):
        s.caja(x - .035, x + .035, 0, 4.2, -.03, .03, Ps.negro(), 0)
    for z in (.75, 1.5, 2.25, 3.0):
        s.caja(-1, 1, z - .035, z + .035, -.03, .03, Ps.negro(), 0)
    d = Vector((1, .85, -.42)).normalized()
    q = Ps.coloca("ventanal", s.fin("ventanal"), Vector(a) - d * 9)
    q.rotation_euler = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()
    q.visible_camera = q.visible_glossy = q.visible_diffuse = False
    Ps.sol(d, w, 4500, .5)


# ── los arranques ──────────────────────────────────────────────────────
def cerebros(c):
    """Cuatro cerebros de oro, cada uno mayor que el anterior, flotan girando por la nave del palacio; debajo, una persona diminuta."""
    Pa.sala(tramos=7)
    t, q = fotos(c), []
    for i, (en, a, v, g) in enumerate((((-.95, 0, 1.38), .72, 1.6, 20), ((1.70, 2.0, 1.95), 1.35, -1.2, 200), ((-2.30, 4.5, 3.05), 2.6, .9, 60), ((1.30, 8.0, 4.45), 4.5, -.6, 160))):
        p = Ce.cerebro(en, g, a)
        for o in p["masa"].children:
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(oro_liso())
            q.append(o)
        _graba(p["masa"], 0, rotation_euler=np.stack([.10 * np.sin(1.3 * t + i), .08 * np.sin(1.7 * t + 2 * i), v * t], 1))
        _graba(p, 0, location=[(en[0], en[1], en[2] + .10 * a * math.sin(1.9 * x + 1.7 * i)) for x in t])
    Pa.figura((.25, 2.0, 0), -6)
    dora(q, ((-4, -2, 6), (0, 4, 3), 900, 3, 5, 4800), ((4, -3, 2), (0, 5, 3.5), 500, 2, 5, 5400), ((0, 3, .3), (0, 6, 5), 300, 5, 3, 3600))
    Pa.camina(c, (0, -5.6, 1.35), (0, 8, 4.4), 24, 5.6, (0, 2.5, 2.4), anda=.8)


def cascada(c):
    """El dinero entra a chorro por el ventanal del fondo y cae en la piscina, que rebosa de olas."""
    cy = 6.0
    fin = bano(cy)
    t, z, ms = fotos(c), random.Random(6), [Pa._manto(1.15, 1900, s) for s in range(4)]
    q = mar(c, cy, -.12, .075)
    vx, alto_, T0, T1 = 3.9, 5.0, -.45, 1.08

    def sitio(s):
        return (fin - .2 - vx * s, alto_ if s < 0 else alto_ - 4.9 * s * s, 0 if s < 0 else 9.8 * s)
    filas, capas = 17, 3
    for j in range(filas):
        for i in range(7):
            for l in range(capas):
                if i in (0, 6) and z.random() < .62:  # la orilla del chorro, deshilachada
                    continue
                o = obj("manto", z.choice(ms), None)
                o.rotation_mode, x, d = "QUATERNION", (i - 3) * .47 + z.uniform(-.16, .16), l * .20 + z.uniform(-.10, .10)
                f, g = z.random() / filas, Euler((0, 0, z.uniform(0, 6.28))).to_quaternion()
                L, Q = [], []
                for a in t:
                    s = T0 + (T1 - T0) * ((j / filas + f + a * 1.0 / (T1 - T0)) % 1)
                    y, h, vz = sitio(s)
                    L.append((x * (1 + .32 * max(0, s) ** 1.5), y + d + .14 * math.sin(2.6 * x + 7 * s - 5 * a), h + d * .5))
                    Q.append(tuple(Euler((math.atan2(vz, vx), 0, 0)).to_quaternion() @ g))
                _graba(o, 0, location=L, rotation_quaternion=Q)
                q.append(o)
    q += sueltas(c, 420, lambda s, z: (z.uniform(-1.7, 1.7), fin - .5, 5.0 + z.uniform(-.2, .6)), lambda z: (z.gauss(0, .35), -z.uniform(2.6, 5.6), z.uniform(-.3, 1.2)), -.05, -1.2, c.dura, 2.6)
    q += sueltas(c, 160, lambda s, z: (z.uniform(-1.8, 1.8), cy + 3.0 + z.uniform(-.5, .3), .1), lambda z: (z.gauss(0, .9), -z.uniform(.3, 2.4), z.uniform(1.5, 4.2)), -.05, -.7, c.dura, 2.6, 12)
    dora(q, ((-3.5, 3, 7), (0, 10, 3), 900, 3, 5, 4600), ((3.8, 3, 4), (0, 9, 2), 420, 2, 5, 5200), ((0, 0, 5.5), (0, 8, .5), 700, 5, 2, 4300))
    Pa.figura((-.60, 1.0, 0), -8)
    k = Pa.camina(c, (.25, -2.6, 1.75), (0, fin, 4.35), 23, 5.6, (0, 7, 1), anda=.7)
    sacude(k, (0, .012), (.6, .010), (1.2, .012), freno=4, hz=9)


def vaciado(c):
    """La piscina se vacía: las monedas giran en remolino y se van por el desagüe. Desde arriba, con alguien asomado al borde."""
    cy = 3.5
    bano(cy, tramos=5, escalera=None)
    t, z, q = fotos(c), random.Random(2), []
    ms = [Pa._manto(1.15, 1900, s) for s in range(4)]

    def alto(X, Y, a, brazos=.10):
        """El dinero en el punto (X, Y) desde el desagüe: baja entero, se hunde hacia el centro y lo cruzan dos brazos en espiral que giran."""
        r, b = np.hypot(X, Y), np.arctan2(Y, X)
        h = -.14 - .55 * a / c.dura - .60 * np.exp(-r / 1.0) - .45 * np.exp(-(r / .8) ** 2)
        h = h + brazos * np.exp(-((r - 1.7) / 1.7) ** 2) * np.cos(2 * (b - 2.4 * a) + 4.5 * np.log(r + .4))
        return np.maximum(-1.12, h)
    r = .80
    while r < 4.9:
        n, w = max(9, round(6.283 * r / .46)), 6.4 / (r + .55) ** 1.3
        for i in range(n):
            a0, rr, e = 6.283 * (i + z.uniform(-.2, .2)) / n, r + z.uniform(-.06, .06), 1.0 if r > 1.3 else .72
            o = obj("manto", z.choice(ms), None)
            o.scale, o.rotation_mode = (e,) * 3, "QUATERNION"
            L, Q = [], []
            for s in t:
                g, rx, d = a0 + w * s, max(.80, rr - .10 * s), .06
                X, Y = rx * math.cos(g), rx * math.sin(g)
                fuera = abs(X) > MX + .1 or abs(Y) > MY + .1
                nx, ny = [-float(alto(X + p, Y + q_, s) - alto(X - p, Y - q_, s)) / (2 * d) for p, q_ in ((d, 0), (0, d))]
                L.append((X, cy + Y, -4.0 if fuera else float(alto(X, Y, s))))
                Q.append(tuple(Vector((0, 0, 1)).rotation_difference(Vector((nx, ny, 1)).normalized()) @ Euler((0, 0, g)).to_quaternion()))
            _graba(o, 0, location=L, rotation_quaternion=Q)
            q.append(o)
        r += .42
    torno("masa", [(float(v), float(alto(v, 0.0, c.dura, 0)) - .16) for v in np.linspace(.62, 5.0, 40)], liso("#6E4E1A", .9, nombre="masa"), (0, cy, 0))
    torno("sumidero", [(0, 0), (.62, 0), (.68, .02)], liso("#0D0B09", .7, nombre="sumidero"), (0, cy, -1.165))
    q += sueltas(c, 260, lambda s, z: ((lambda a, d: (d * math.cos(a), cy + d * math.sin(a), -.75))(z.uniform(0, 6.28), z.uniform(.55, 1.1))), lambda z: (z.gauss(0, .5), z.gauss(0, .5), z.uniform(1.0, 2.8)), -1.1, -.4, c.dura, 2.2)
    dora(q, ((-4, 1, 6), (0, cy, -.4), 900, 3, 5, 4600), ((3.6, 7, 6), (0, cy, -.4), 650, 2, 5, 5200), ((0, -3, 7), (0, cy, -.4), 500, 5, 2, 4400))
    Pa.figura((-1.35, -.72, .10), -14)
    Pa.camina(c, (.35, -2.7, 6.3), (.0, cy + .15, -.6), 24, 6.3, (0, cy, -.4), anda=.75)


# ── la piscina ─────────────────────────────────────────────────────────
def piscina(c):
    """El crédito es una piscina: la sala del palacio con la piscina llena de monedas que ondean, y alguien en el borde."""
    bano()
    q = mar(c, ola=.06)
    dora(q, ((-3.8, 1, 6), (0, 4, 0), 1000, 3, 5, 4600), ((0, 9.5, 5), (0, 3, 0), 900, 5, 3, 4400), ((3.8, 0, 4), (0, 4, 0), 400, 2, 5, 5400))
    Pa.figura((.62, -.70, .10), 10)
    Pa.camina(c, (-.35, -4.6, 2.15), (0, 6.5, .75), 25, 5.6, (0, 2.5, 0), anda=.6)


def chupito(c):
    """Un chupito, diminuto, en el borde de piedra de la piscina enorme. En «chupito» le cae una moneda encima."""
    bano(luz=.55)
    q = mar(c, ola=.05)
    dora(q, ((-3.8, 1, 6), (0, 4, 0), 900, 3, 5, 4600), ((0, 9.5, 5), (0, 3, 0), 900, 5, 3, 4400))
    en, k = Vector((.0, -.80, .10)), 2.4
    lleno("chupito", en, 20, k)
    cae, t = c.en("chupito", si_no=.34) + .02, fotos(c)
    o, fin = Pa._pon("grande", (0, 0, 0), Vector((.1, -.15, 1)).normalized(), random.Random(3), 2), en + Vector((0, 0, .0372 * k))
    o.scale = (.95,) * 3
    g, L, Q = o.rotation_quaternion.copy(), [], []
    for x in t:
        s = x - cae
        b = .030 * abs(math.sin(min(math.pi * 2, s * 15))) * math.exp(-s * 7) if s > 0 else 4.9 * s * s - 1.2 * s
        L.append(fin + Vector((.012 * min(0, s) * 6, 0, b)))
        Q.append(tuple(Quaternion(Vector((1, .3, 0)).normalized(), 11 * min(0, s) + (.5 * math.sin(s * 22) * math.exp(-s * 8) if s > 0 else 0)) @ g))
    _graba(o, 0, location=L, rotation_quaternion=Q)
    f = foco((-.55, -1.15, .75), en + Vector((0, 0, .05)), 1.2, .25, 4600, alto=.5, nombre="macro")
    f.visible_camera = False
    Fi.brilla(o)
    Fi.brillos(tuple(en + Vector((0, 0, .06))), 7)
    Pa.camina(c, (.03, -1.47, .235), (-.02, 1.4, .03), 58, 4.0, tuple(en + Vector((0, 0, .06))), anda=.07)


def vaso(c):
    """Un vaso enorme sale de entre las monedas, colmado, y le chorrea lo que sobra."""
    bano()
    q = mar(c, ola=.035)
    z, cx, y0, k = random.Random(5), .02, 1.55, 5.0
    for _ in range(700):  # las de cerca, de verdad
        x, y = z.uniform(-.75, .75), z.uniform(.55, 2.3)
        q.append(Pa._pon(Pa._tipo(z), Vector((x, y, NIVEL + .035 + .02 * math.sin(x * 5 + y * 3) + z.uniform(0, .02))), Vector((0, 0, 1)), z, 16))
    p, t = lleno("vaso", (cx, y0, 0), 15, k), fotos(c)
    sube = c.en("vaso", si_no=.70)
    h = lambda x: NIVEL - .20 + .30 * float(_sube(-.35, sube + .12, x)) + .012 * x
    _graba(p, 0, location=[(cx, y0, h(x)) for x in t], rotation_euler=[(.05 * math.sin(2.1 * x), .04 * math.sin(1.7 * x + 1), .5 * x) for x in t])
    q += sueltas(c, 120, lambda s, z: ((lambda a: (cx + .125 * math.cos(a), y0 + .125 * math.sin(a), h(s) + .064 * k + .02))(z.uniform(0, 6.28))), lambda z: (z.gauss(0, .28), z.gauss(0, .22), z.uniform(.1, .8)), NIVEL + .02, -.2, c.dura, 1.0)
    dora(q, ((-1.6, 0, 1.5), (0, 1.8, 0), 45, .9, 1.6, 4600), ((0, 5, 2.6), (0, 1.6, 0), 130, 3, 1, 4400), ((-3.8, 1, 6), (0, 5, 0), 700, 3, 5, 4600))
    f = foco((-1.1, .5, 1.1), (cx, y0, .1), 24, .4, 4700, alto=.8, nombre="macro")
    f.visible_camera = False
    Fi.brillos((cx, y0, .1), 22)
    Pa.figura((-.95, 7.65, .10), 170)
    Pa.camina(c, (-.12, -.05, .30), (.02, 3.2, .17), 40, 4.0, (cx, y0 - .1, .1), anda=.22)


def cubo(c):
    """Un cubo de madera sube de la piscina colgado de una soga, a contraluz, y le van cayendo monedas."""
    bano()
    q = mar(c, ola=.05)
    en, k, t = Vector((.10, 2.7, 0)), 9.0, fotos(c)
    p = lleno("cubo", tuple(en), 30, k)
    h = lambda x: NIVEL - .38 + 1.55 * float(_sube(-.45, 1.9, x)) + .10 * max(0, x)
    ladea = lambda x: (.10 * math.sin(2.6 * x + .5), .13 * math.sin(2.1 * x), .5 + .45 * x)
    _graba(p, 0, location=[(en.x, en.y, h(x)) for x in t], rotation_euler=[ladea(x) for x in t])
    soga = torno("soga", [(.020 + .004 * math.sin(i * 1.9), i * .05) for i in range(180)], liso("#A08250", .95, relieve=.8, grano=250, nombre="soga"), vueltas=10)
    _graba(soga, 0, location=[(en.x + .085 * k * math.sin(ladea(x)[1]) * .9, en.y, h(x) + .083 * k) for x in t])
    q += sueltas(c, 190, lambda s, z: ((lambda a: (en.x + .23 * math.cos(a), en.y + .23 * math.sin(a), h(s) + .058 * k))(z.uniform(0, 6.28))), lambda z: (z.gauss(0, .30), z.gauss(0, .3), z.uniform(0, .7)), NIVEL, -.3, c.dura, 2.2)
    dora(q, ((-3.8, 1, 6), (0, 4, 0), 900, 3, 5, 4600), ((0, 9.5, 5), (0, 3, 0), 1100, 5, 3, 4400), ((2, -2, 2.5), (0, 3, .6), 160, 1.5, 2, 5000))
    f = foco((-2.2, .6, 2.6), (.1, 2.7, .7), 240, .8, 4700, nombre="cubo")
    f.visible_camera = f.visible_glossy = False
    Fi.brillos((en.x, en.y, .8), 22)
    m = lambda x: Vector((en.x - .04, en.y, .50 + .55 * (h(x) + .2)))
    kk = Ar.viaje(c, lambda x: Vector((-.55 + .16 * x, -.95 + .06 * x, .62)), m, 40, 5.0, lambda x: Vector((en.x, en.y - .2, h(x) + .4)), .04)
    kk.data.clip_start = .05


def excavadora(c):
    """Una excavadora de verdad, plantada al borde, mete el cazo en la piscina de monedas y se lleva una palada entera."""
    fin = bano(tramos=6)
    q = mar(c, ola=.055, hueco=lambda x, y: .34 * np.exp(-((x + .45) ** 2 / .55 + (y - 5.3) ** 2 / 1.1)))
    k, cy = 27, 10.05
    e = Ex.excavadora((1.25, cy, .0), -90, Ex.AMARILLO, k)
    pasos = [(-.12, 5.30, -.52, -122, Ex.DIENTE), (.12, 5.75, -.50, -152, Ex.DIENTE), (.42, 5.95, .05, -190, Ex.FONDO), (.95, 6.35, 1.05, -212, Ex.FONDO), (1.75, 6.45, 1.70, -222, Ex.FONDO), (max(2.8, c.dura + .1), 6.47, 1.80, -224, Ex.FONDO)]
    for t, y, z, at, de in pasos:
        g = Ex.alcanza(e, (-.45 + (.0 if t < 1.7 else .12), y, z), at, de)
        Ex.postura(e, t, **g)
    for n in ("pluma", "balancin", "cazo", "torre"):
        ritmo(e[n], "SINE", "EASE_IN_OUT")
    # la palada: un colmo de monedas pegado al cazo
    z, V, C, R = random.Random(8), [], [], 16
    for i in range(1500):
        a, r = z.uniform(0, 6.28), math.sqrt(z.random())
        p = Vector((.33 * r * math.cos(a), .56 * r * math.sin(a), -.05 + .66 * (1 - r ** 1.6) * z.uniform(.8, 1.0)))
        m = Matrix.Translation(p) @ Euler((z.gauss(0, .5), z.gauss(0, .5), z.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Scale(2.5, 4)
        b = len(V)
        for a_ in Pa._moneda_pobre(None, m, R):
            V += a_
        C += [(b + s * R + j, b + s * R + (j + 1) % R, b + (s + 1) * R + (j + 1) % R, b + (s + 1) * R + j) for s in range(3) for j in range(R)] + [tuple(b + 3 * R + j for j in range(R)), tuple(b + j for j in range(R))[::-1]]
    me = D.meshes.new("palada")
    me.from_pydata([tuple(v / k) for v in V], [], C)
    me.materials.append(La.laton("oro", .35))
    q.append(Ex.cuelga(e, obj("palada", me), "hueco"))
    ps = [Ex.donde(e, "hueco", x) for x in np.arange(0, c.dura + .2, 1 / 15)]
    lugar = lambda s: ps[min(len(ps) - 1, max(0, round(s * 15)))]
    q += sueltas(c, 900, lambda s, z: lugar(s) + Vector((z.uniform(-.62, .62), z.uniform(-.42, .30), z.uniform(-.05, .30))), lambda z: (z.gauss(0, .45), z.gauss(-.25, .4), z.uniform(-.2, .8)), NIVEL - .1, .10, c.dura, 3.2)
    bpy.context.scene.frame_set(1)
    dora(q, ((-3.8, 1, 6), (0, 5, 0), 1100, 3, 5, 4600), ((3.8, 1, 5), (0, 6, .5), 700, 2, 5, 5200), ((0, -2, 4), (0, 6, .5), 400, 4, 2, 4800))
    f = foco((-3.2, 2.5, 5.0), (.1, 8.6, 1.4), 900, 1.6, 4800, nombre="maquina")
    f.visible_camera = f.visible_glossy = False
    kk = Pa.camina(c, (-1.55, -.55, 1.45), (.30, 8.4, 2.45), 27, 5.6, (-.3, 6.4, 1.0), anda=.75)
    sacude(kk, (.30, .02), (1.0, .012), freno=5, hz=10)


# ── los cuatro ─────────────────────────────────────────────────────────
def haiku(c):
    """Un chaval con su mochila y su gorra dorada, delante de una puerta de siete metros que empieza a abrirse."""
    par = muro_arcos([(0, 3.6, 5.2)])[0]
    for e in par:
        Ps.girar(e, .05, 26, max(1.2, c.dura))
    Ps.lampara((0, 2.6, 4), (0, -4, .5), 900, 2.4, 0, 5)
    chaval((-.18, -3.0, 0), 4)
    Ps.perfila((-3.0, -7, 3.0), (0, -3, 1.0), 900, que=("abrigo", "cabeza", "saco", "bolsillo", "tapa", "copa", "visera", "boton"))
    Ps.lampara((-6, -8, 6.5), (.5, 0, 2.6), 1300, 1.6, 4800)
    tarde_muro(2.0, (3.35, 0, -1.6))  # el sol le da al chaval
    Ps.lampara((1, -13, 4.5), (0, 0, 1.6), 150, 2.5, 5000)
    Ps.cielo("#FFDDB4", .05)
    o = Ps.camina(c, (.35, -9.6, .85), (0, 40, 3.2), lente=30, f=5.6, enfoca=(0, -3, 1.0), anda=1.0)
    o.data.shift_y = .16
    Ps.ligero()


def sencillas(c):
    """El chaval cruza el pasillo y las puertas se le van abriendo solas, una detrás de otra."""
    f, t = chaval((.05, 2.2, 0)), fotos(c)
    _graba(f, 0, location=[(.05 + .015 * math.sin(6.5 * x), 2.2 + 1.15 * x, .018 * abs(math.sin(6.5 * x))) for x in t], rotation_euler=[(0, .012 * math.sin(6.5 * x), .03 * math.sin(6.5 * x)) for x in t])
    Ps.rentable(c)
    Ps.perfila((-.9, -.6, 2.8), (0, 3, 1.0), 45, que=("abrigo", "cabeza", "saco", "bolsillo", "tapa", "copa", "visera", "boton"))


def sonnet(c):
    """Una graduada, con su birrete y la borla dorada, asomada a una biblioteca redonda sin fondo: pisos y pisos de libros alrededor."""
    m = dict(piedra=Ar.obra("piedra", "marble_01", 3.4, 1.0, .5, (.5, .85), .008), suelo=Ar.obra("losa", "marble_01", 2.6, .7, .5, (.25, .55), .004),
             madera=Ar.obra("nogal", "smoked_walnut_veneer", 1.6, .6, .85, (.35, .65), .002, tinte=True), libro=Ar.obra("piel", "brown_leather", .8, 3.2, .0, (.45, .8), .001, tinte=True))
    z, gs, R = random.Random(5), [Ar.gajo(i, m) for i in range(4)], Ar.RADIO
    for k in range(-5, 7):
        for i in range(Ar.GAJOS):
            g = 360 / Ar.GAJOS * i
            if abs(g - 180) > 20 or k > 0:  # el hueco por donde mira la cámara
                obj("gajo", gs[z.randrange(4)], None, (0, 0, -k * Ar.PLANTA), (0, 0, g))
    p = Ar.Pieza("balcon")
    p.caja((5.4, 4.6, .24), (0, -R - 1.45, -.24), m["suelo"], r=.03)
    p.caja((5.5, .30, .34), (0, -R + .92, -.32), m["piedra"], r=.05)
    obj("balcon", p.malla())
    alto, t = 1.72, fotos(c)
    f = Ps.figura((.12, -R + .62, 0), alto, bajo=.30, hombros=.215, cintura=.20, vuelo=.30, hondo=.16, semilla=6, gira=-12)
    b = cabeza(f, alto, At.birrete(8.4, "#26221F", ORO), 8.4, -.016)
    b.rotation_euler.z = -.55
    _graba(b["borla"], 0, rotation_euler=[(.22 * math.sin(4.2 * x), .30 * math.cos(3.6 * x), 0) for x in t])
    f = foco((0, 1, 14), (0, 3, -4), 2600, 9, 4700, nombre="cielo")
    f.visible_camera = False
    f = foco((-4.5, -3.5, 3.2), (1, R, 0), 900, 1.5, 3900, nombre="libros")
    f.visible_camera = f.visible_glossy = False
    Ps.perfila((-2.4, -R - 1.6, 3.2), (.1, -R + .6, 1.3), 150, 1.0)
    Ps.perfila((3.0, -R + 3.2, 3.0), (.1, -R + .6, 1.4), 260, 1.0)
    l = foco((-1.2, -R - 1.2, 2.9), (.1, -R + .6, 1.7), 45, .5, 4600, nombre="borla")
    l.visible_camera = l.visible_glossy = False
    Ar.fondo("#5A4430", .06)
    Ar.sol((.28, .55, -.80), 9, 4700, 1.0)
    k = Ar.viaje(c, lambda x: Vector((-.42 + .20 * x, -R - 2.75 + .42 * x, 1.50)), lambda x: Vector((.10, R, .55)), 30, 5.0, lambda x: Vector((.1, -R + .6, 1.5)), .02)
    k.data.clip_end = 200
    Ar.bruma(26, "#0B0704", .10, 10)


def opus(c):
    """Un trabajador con su casco dorado, dentro de la maquinaria de un reloj de torre que no para de girar."""
    Im.abaco(c)
    D.objects.remove(D.objects["alguien"])
    f = Ps.figura((.55, 6.72, -3.24), 1.80, bajo=.70, hombros=.235, cintura=.205, vuelo=.215, hondo=.155, semilla=2, gira=14)
    cabeza(f, 1.80, At.casco(8.6, ORO), 8.6)
    Ps.perfila((2.6, 2.0, .4), (.55, 6.7, -2.2), 260, 1.0)
    l = foco((2.4, 2.4, .6), (.55, 6.7, -1.6), 90, .8, 4800, nombre="casco")
    l.visible_camera = l.visible_glossy = False
    Pa.camina(c, (1.05, 1.15, -2.55), (-.10, 8, -1.15), 30, 4.0, (.55, 6.7, -2), anda=.75)


def gloria():
    """La luz de detrás de la puerta: casi blanca donde está él y dorada hacia los bordes."""
    m, N, L, pon, cuenta, tramo, tinte, final = La._grafo("luz-gloria")
    d = pon("VectorMath", pon("NewGeometry"), (0, 9, 2.0), aj=dict(operation="DISTANCE"), sale=1)
    return final(Base_Color=(0, 0, 0, 1), Roughness=1.0, Emission_Color=tinte(tramo(d, .5, 6), rgb("#FFDFA0"), rgb("#D88718")), Emission_Strength=tramo(d, .5, 6, 2.6, .75))


def experto(c):
    """Las puertas enormes del palacio se abren de par en par y, a contraluz del oro, está él."""
    par = muro_arcos([(0, 3.4, 3.6)])[0]
    for e in par:
        Ps.girar(e, -.24, 104, 1.05)
    s = Ps.Obra()
    s.caja(-9, 9, 9.0, 9.05, -.5, 16, gloria(), 0)
    s.caja(-5, 5, .3, 9.0, -.12, -.004, Ps.losa_clara(), 0)
    for n in range(7):  # la escalinata por la que baja
        s.caja(-2.6, 2.6, 3.0 + .42 * n, 7.5, .17 * n, .17 * (n + 1), Ps.piedra(), .015)
    for o in [o for o in D.objects if o.name.startswith("cuarto")]:
        D.objects.remove(o)
    Ps.coloca("gloria", s.fin("gloria"))
    t = fotos(c)
    f = Ps.figura((0, 2.6, 0), 1.86, bajo=.26, hombros=.24, cintura=.20, vuelo=.34, hondo=.17, semilla=9, gira=180)
    _graba(f, 0, location=[(.02 * math.sin(5 * x), 2.3 - .75 * x, .015 * abs(math.sin(5 * x))) for x in t])
    Ps.lampara((0, 7.5, 5.5), (0, -3, .3), 2600, 2.6, 0, 3)
    for x in (-1, 1):
        Ps.lampara((x * 2.6, 3.4, 3.6), (0, 1.6, 1.2), 160, .8, 0, 2)
    Ps.lampara((-6, -8, 6.5), (.5, 0, 2.6), 520, 1.6, 4800)
    Ps.lampara((1, -13, 4.5), (0, 0, 1.6), 90, 2.5, 5000)
    Ps.cielo("#FFDDB4", .04)
    o = Ps.camina(c, (0, -8.6, .55), (0, 40, 2.0), lente=23, f=5.6, enfoca=(0, 1.6, 1.2), anda=1.1)
    o.data.shift_y = .17
    Ps.ligero()


# ── cómo elegir ────────────────────────────────────────────────────────
def puertas(c):
    """Cuatro puertas, de la más baja a la más alta: solo se abre la pequeña."""
    ps = [(-2.72, .62, .86), (-1.45, 1.05, 1.62), (.22, 1.55, 2.75), (2.40, 2.05, 4.35)]
    ejes = muro_arcos(ps)
    for e in ejes[0]:
        Ps.girar(e, .10, 112, .55)
    x, a, i = ps[0]
    Ps.lampara((x, 2.0, 1.0), (x + .3, -4, 0), 170, .5, 0, .9)
    Ps.lampara((x, 1.4, 1.7), (x, 3.2, .4), 60, .4)
    chaval((-1.62, -1.7, 0), 28)
    Ps.perfila((-3.5, -9, 3.2), (-1.5, -1, 1.0), 1500, que=("abrigo", "cabeza", "saco", "bolsillo", "tapa", "copa", "visera", "boton"))
    Ps.lampara((-7, -8, 6.5), (.5, 0, 1.6), 1300, 1.6, 4800)
    tarde_muro()
    Ps.lampara((1, -13, 4.5), (0, 0, 1.6), 150, 2.5, 5000)
    Ps.cielo("#FFDDB4", .05)
    o = Ps.camina(c, (.22, -12.0, 1.4), (.22, 40, 1.4), lente=31, f=5.6, enfoca=(0, 0, 1.4), anda=.7)
    o.data.shift_y = .15
    Ps.ligero()


def problema(c):
    """El pasillo se retuerce sobre sí mismo delante del chaval: por ahí no se puede seguir."""
    L, eje, n = Ps.LARGO, 2.6, 13
    a, b, q, t = Ps.lado_tramo(-1, "ventana"), Ps.lado_tramo(1, "puerta"), Ps.techo_suelo(), fotos(c)
    hj = Ps.hoja()
    for k in range(-1, n):
        e = padre("tramo", (0, 0, eje))
        for me in (a, b, q):
            pega(e, Ps.coloca(me.name, me, (0, k * L, -eje)))
        p = Ps.puerta(1, k * L, hoja_=hj)
        p.location.z = -eje
        p.parent = e
        d = max(0, k - 1)
        _graba(e, 0, rotation_euler=[(0, math.radians(d * (3.0 + 11.5 * float(_sube(-.2, c.dura * .95, x)))), 0) for x in t])
    Ps.cierre(n * L, luz_=3)
    chaval((-.05, 3.6, 0))
    Ps.perfila((-1.2, .6, 3.2), (0, 3.6, 1.0), 60, que=("abrigo", "cabeza", "saco", "bolsillo", "tapa", "copa", "visera", "boton"))
    Ps.sol((1, .32, -.78), 24, 4500)
    Ps.cielo("#FFE3C4", .75)
    Ps.lampara((0, -1.5, 3.2), (0, 6, 1.6), 30, 1.6, 5000)
    Ps.camina(c, (0, -1.6, 1.35), (0, 40, 1.9), lente=26, f=4, enfoca=(0, 3.6, 1.2), anda=1.0)
    Ps.bruma("#DDAA74", 11, 55, .5, .5)
    Ps.ligero(3)


def libreria(x0, x1, alto, m, z, corte=None):
    """Una pared de libros de x0 a x1, con su cornisa. Es una sola malla. `corte` (a, b, h): el hueco que se deja sin nada."""
    p = Ar.Pieza("libreria")
    n = math.ceil(alto / .42)
    H = alto / n
    tr = [(x0, x1, 0, alto)] if not corte else [(x0, corte[0], 0, alto), (corte[1], x1, 0, alto), (corte[0], corte[1], corte[2], alto)]
    for a, b, h0, h1 in tr:
        p.caja((b - a, .04, h1 - h0), ((a + b) / 2, .40, h0), m["madera"], (.3, .3, .3))
        cols = max(1, round((b - a) / .95))
        w = (b - a) / cols
        for i in range(cols + 1):
            p.caja((.05, .42, h1 - h0), (a + i * w, .20, h0), m["madera"], r=.006)
        j0 = round(h0 / H)
        for j in range(j0, round(h1 / H) + 1):
            p.caja((b - a, .40, .035), ((a + b) / 2, .20, max(h0, j * H - .017)), m["madera"], r=.005)
        for i in range(cols):
            for j in range(j0, round(h1 / H)):
                x, fin = a + i * w + .035, a + (i + 1) * w - .035
                while x < fin - .03:
                    if z.random() < .03:
                        x += z.uniform(.05, .2)
                        continue
                    g, h, d = z.uniform(.024, .066), (H - .04) * z.uniform(.66, .93), z.uniform(.20, .29)
                    if x + g > fin:
                        break
                    co = Ar.lin(ORO, .9) if z.random() < .03 else Ar.lin(z.choice(Ar.LIBROS), z.uniform(.7, 1.3))
                    p.caja((g * .96, d, h), (x + g / 2, .05 + d / 2 + z.uniform(0, .03), j * H + .02), m["libro"], co, r=.004)
                    x += g
    return p.malla(35)


def advisor(c):
    """Una pared de libros… y un trozo gira solo: detrás hay una escalera de oro que sube."""
    z = random.Random(4)
    m = dict(madera=Ar.obra("nogal", "smoked_walnut_veneer", 1.6, .62, .85, (.35, .65), .002, tinte=True), libro=Ar.obra("piel", "brown_leather", .8, 3.2, .0, (.45, .8), .001, tinte=True))
    A, H = .82, 2.94
    obj("libreria", libreria(-4.6, 4.6, 7.56, m, z, (-A, A, H)))
    e, t = padre("secreta", (-A, .02, 0)), fotos(c)
    pega(e, obj("libreria", libreria(.012, 2 * A - .012, H - .015, m, z)))
    _graba(e, 0, rotation_euler=[(0, 0, math.radians(20 + 78 * float(_sube(-.35, .85, x)) + 3 * x)) for x in t])
    s = Ps.Obra()
    for n in range(12):
        s.caja(-A + .02, A - .02, 1.35 + .33 * n, 6.0, .19 * n, .19 * (n + 1), Pa._una("oro mate", lambda nombre: liso("#C08F3A", .42, .6, mancha=.25, grano=20, nombre=nombre)), .012)
    for x in (-1, 1):
        s.caja(*sorted((x * (A + .02), x * (A + .10))), .42, 6.2, 0, 6, Ps.yeso(), 0)
    s.caja(-A - .1, A + .1, 6.0, 6.1, 0, 6, Ps.brilla("luz-oro", "#F6B040", 5.0), 0)
    s.caja(-A, A, .42, 1.4, -.1, -.002, Ps.losa_clara(), 0)
    Ps.coloca("escalera", s.fin("escalera"))
    Ps.coloca("suelo", Ps.techo_suelo_llano(18, 18), (-5.4, -10.6, 0))
    Ps.lampara((0, 4.6, 4.6), (0, -2.5, 0), 900, .9, 0, 1.2)
    Ps.lampara((0, 1.1, 2.7), (0, 2.6, .4), 60, .6)
    Ps.figura((.98, -1.35, 0), 1.76, gira=14, semilla=4)
    Ps.perfila((-2.6, -5, 3.0), (.98, -1.3, 1.2), 200)
    for x, w in ((-3.2, 300), (3.4, 170)):
        Ps.lampara((x, -5.2, 5.2), (x * .1, 0, 2.6), w, 1.4, 4300)
    Ps.cielo("#FFDDB4", .06)
    o = Ps.camina(c, (-.30, -7.1, 1.35), (-.05, 40, 1.5), lente=30, f=5.0, enfoca=(0, -.2, 1.4), anda=.8)
    o.data.shift_y = .15
    Ps.ligero()
