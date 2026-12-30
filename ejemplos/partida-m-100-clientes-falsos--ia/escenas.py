"""Las escenas de «mil clientes falsos», a tamaño real. Mundo: un palacio imposible lleno de gente que no existe, y un solo color vivo, el rojo: lo tuyo (la caja, la tienda, el jamón).
Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz. La gente, la caja y la tienda viven en piezas/p100_gente.py."""
from piezas import archivo as A, palacio as S
from piezas.archivo import Pieza, bruma, chapa, lin, luce, obra, pinta, suave, viaje
from piezas.laton import _grafo, _una
from mathutils import Quaternion

from piezas.p100_gente import *


def oculta(l):
    l.visible_camera = l.visible_glossy = False
    return l


# ── los cinco arranques ────────────────────────────────────────────────
def tunel(c):
    """El palacio enrollado: suelo, paredes y techo son suelo, con cientos de personas de pie en todas partes, girando por tramos. En medio flota la caja roja."""
    R, TR, NS, na = 6.4, 6.0, 9, 28
    losa, pie = obra("losa", "marble_01", 2.2, .95, .5, (.12, .4), .002, tinte=True), obra("piedra", "marble_01", 3.4, 1.0, .55, (.5, .85), .008)
    globo = pinta("globo", brilla="#FFC478", fuerza=9)
    da, w = 2 * math.pi / na, 2 * R * math.tan(math.pi / na)
    p = Pieza("tramo")
    for i in range(na):
        a = i * da
        for j in range(4):
            p.caja((w - .012, TR / 4 - .012, .08), ((R + .08) * math.sin(a), (j + .5) * TR / 4, -(R + .08) * math.cos(a)), losa, lin("#CDBFA8") if (i + j) % 2 else lin("#2C2723"), r=.008, gira=(0, -math.degrees(a), 0))
        for d, z0, h in ((.50, -.02, .16), (.30, .14, .12)):  # la costilla que separa los tramos
            p.caja((w * 1.01, d, h), ((R - z0) * math.sin(a), 0, -(R - z0) * math.cos(a)), pie, gira=(0, -math.degrees(a), 0))
        if i % 4 == 2:
            q = Vector((math.sin(a), 0, -math.cos(a)))
            p.torno([(.04, .2), (.03, .5), (.09, .55), (.15, .66), (.15, .74), (.09, .85), (.02, .88)], (R * q.x, 0, R * q.z), globo, n=14, gira=(0, -math.degrees(a), 0))
    tramo, z, yc = p.malla(35), random.Random(4), 11.5
    for k in range(NS):
        e = padre("tramo", (0, -4 + k * TR, 0))
        o = obj("tramo", tramo, None)
        o.parent = e
        for i in range(na):
            for j in range(4):
                if z.random() > .70 or (k == 0 and j < 3):
                    continue
                a, y = (i + z.uniform(-.22, .22)) * da, (j + .5 + z.uniform(-.22, .22)) * TR / 4
                if j == 0:
                    y += .25
                g = gente(z.randrange(10), (R * math.sin(a), y, -R * math.cos(a)), p=e)
                g.rotation_mode = "QUATERNION"
                g.rotation_quaternion = Quaternion((0, 1, 0), -a) @ Quaternion((0, 0, 1), math.radians((0 if e.location.y + y < yc + 3 else 180) + z.gauss(0, 12)))
        v = (1 if k % 2 else -1) * (13 - .6 * k)
        for t in (0, c.dura + .2):
            clave(e, t, rotation_euler=(0, math.radians(k * 5 + v * t), 0))
        ritmo(e, "LINEAR")
    b = regalo(2.3, (0, yc, -2.9))
    for t in (0, c.dura + .2):
        clave(b, t, rotation_euler=(math.radians(8), math.radians(5), math.radians(28 + 34 * t)), location=(0, yc, -2.9 + .12 * t))
    ritmo(b, "LINEAR")
    for y, q in ((-1.5, 650), (5, 1500), (13, 1900), (21, 900)):
        l = D.lights.new("eje", "POINT")
        l.energy, l.color, l.shadow_soft_size = q, kelvin(4700), .35
        o = oculta(obj("eje", l, None, (.8, y, 1.6)))
    oculta(foco((-2.5, 5, 3.5), (0, yc, -2), 700, 1.2, 5000, nombre="caja"))
    A.fondo("#4A3826", .05)
    viaje(c, lambda t: Vector((0, -2.6 + 1.5 * t, -.3)), lambda t: Vector((0, 30, -.3)), 19, 5.6, lambda t: Vector((0, 9, -.3)), alza=lambda t: (math.radians(90), math.radians(-3 + 3 * t), 0))
    bruma(3.8, "#0A0705", .4, 12.5)


def espejo(c):
    """Tú, solo con tu caja en un palacio vacío. En el espejo, el palacio está lleno."""
    S.sala(tramos=7)
    Ym, h, oro = 3.4, dict(ancho=4.5, z0=.42, z1=3.3), _una("marco-oro", lambda nombre: chapa(nombre, (.22, .45), "#C08A35"))
    R = S.ANCHO / 2 + .1
    muro = [(-R, 0), (R, 0), (R, S.CORNISA)] + [(R * math.cos(math.pi * i / 40), S.CORNISA + R * math.sin(math.pi * i / 40)) for i in range(1, 40)] + [(-R, S.CORNISA)]
    recorte("muro", [muro, S.arco(**h, m=.1)], .5, S.piedra(sillar=.62), (0, Ym + .25, 0), (90, 0, 0), r=.02)
    for m0, m1, g, y in ((.34, .22, .30, 0), (.24, .06, .20, -.04), (.08, -.02, .34, 0), (.42, .33, .16, .02)):
        recorte("marco", [S.arco(**h, m=m0), S.arco(**h, m=m1)], g, oro, (0, Ym + y, 0), (90, 0, 0), r=.03)
    p = Pieza("cuentas")  # la moldura de bolas
    for x, z in S.arco(4.5, .42, 3.3, m=.28, n=34)[2:]:
        p.torno([(.005, -.05), (.035, -.035), (.05, 0), (.035, .035), (.005, .05)], (x, Ym - .19, z), oro, n=10)
    p.caja((1.1, .16, .55), (0, Ym - .1, 5.72), oro, r=.06)
    obj("cuentas", p.malla(50), None)
    # a este lado, tú y tu caja
    m = dict(piedra=_una("caliza", lambda nombre: obra(nombre, "white_plaster_02", 1.1, 1.25, .5, (.5, .85), .004, tono=(1.0, .96, .90))))
    A.pedestal((.35, .2, 0), m["piedra"], .6, .6, .95)
    regalo(.62, (.35, .2, .95), 20)
    gente(0, (-.62, -.35, 0), -14, 1.78)
    # al otro, lo mismo del revés y además todos los demás
    A.pedestal((.35, 2 * Ym - .2, 0), m["piedra"], .6, .6, .95)
    regalo(.62, (.35, 2 * Ym - .2, .95), 160)
    gente(0, (-.62, 2 * Ym + .35, 0), 194, 1.78)
    q = padre("gentio")
    for x, y, v, g in siembra(-4.5, 4.5, 2 * Ym + .6, 21, .74, 3, [(-.62, 2 * Ym + .35, .75), (.35, 2 * Ym - .2, 1.0)]):
        gente(v, (x, y, max(0, .19 * (y - 2 * Ym - 1.4))), 180 + g, p=q)
    for t in (0, c.dura + .2):
        clave(q, t, location=(0, .15 - .55 * t, 0))
    ritmo(q, "LINEAR")
    oculta(foco((-2.4, 6.0, 7.2), (0, 12, 1.6), 1900, 2.0, 4800, nombre="gentio"))
    oculta(foco((-2.6, -2.6, 3.2), (0, .3, 1.1), 90, .8, 4800, nombre="tuyo"))
    k = S.camina(c, (0, -5.2, 1.65), (0, 20, 1.65), 25, 5.6, (0, 1.5, 1.4), anda=.8)
    k.data.shift_y = .165


def japon(c):
    """Casa de papel: una puerta corredera detrás de otra se abren solas y, al final, un jamón más grande que una persona delante del sol rojo."""
    N, D_, HW, H, X = 5, 2.3, 1.45, 2.85, 2.7
    w, pap = laca(), _una("papel-luz", papel_luz)
    q = Pieza("cuarto")
    for s in (-1, 1):  # los fijos y las paredes de papel
        biombo(q, X - HW, H, s * (HW + X) / 2, 0, 0, 3, 7, .5)
        g = Pieza("muro")
        for j in range(2):
            biombo(g, D_ / 2, H, (j - .5) * D_ / 2, 0, 0, 3, 7, .5)
        q.caja((.12, .14, 3.6), (s * HW, -.01, 0), w, r=.01)
        me = g.malla(35)
        for k in range(-1, N):
            obj("muro", me, None, (s * X, (k + .5) * D_, 0), (0, 0, -90 * s))
    q.caja((2 * X, .16, .14), (0, 0, H), w, r=.012)
    q.caja((2 * X, .16, .16), (0, 0, 3.5), w, r=.012)
    for i in range(6):
        biombo(q, 2 * X / 6, .52, -X + (i + .5) * X / 3, 0, H + .12, 4, 2)
    for j in range(3):  # el techo
        q.caja((2 * X, .10, .12), (0, (j + .3) * D_ / 3, 3.58), w, r=.01)
    q.caja((2 * X, D_, .05), (0, D_ / 2, 3.70), w, (.6, .6, .6))
    cuarto = q.malla(35)
    d = Pieza("corredera")
    biombo(d, HW + .02, H - .02, 0, 0, 0, 4, 8, .5)
    hoja = d.malla(35)
    for k in range(-1, N):
        obj("cuarto", cuarto, None, (0, k * D_, 0))
        t0 = -.80 + .20 * k
        for s in (-1, 1):
            if k >= 0:
                o = obj("corredera", hoja, None, (0, k * D_ + .08, .01))
                for n in range(0, round(c.dura * FPS) + 3):
                    t = n / FPS
                    clave(o, t, location=(s * (HW / 2 + (HW - .10) * suave(t0, t0 + .62, t) + .0006 * t), k * D_ + .08, .01))
                ritmo(o, "LINEAR")
            if k % 2:
                farol((s * 1.02, (k + .55) * D_, 3.55), 1.75)
            else:
                mece(jamon(.95, (s * 1.02, (k + .55) * D_, 3.55), -s * 24, .34), c, 2, k + s, 2.0)
        oculta(foco((0, (k + .5) * D_, 3.4), (0, (k + .5) * D_, 0), 55, 1.4, 3900, nombre="cuarto"))
    # el final: la pared clara, el sol rojo y el jamón
    y = N * D_
    caja("pared", (2 * X, .1, 3.7), obra("cal", "white_plaster_02", 2.4, 1.5, .4, (.7, .95), .003), (0, y + .9, 0))
    torno("sol", [(.01, 0), (1.32, 0), (1.35, .02), (1.35, .05), (.01, .05)], liso(ROJO, .8, relieve=.2, grano=200, mancha=.06, nombre="sol-rojo"), (0, y + .84, 1.72), gira=(90, 0, 0))
    mece(jamon(2.45, (0, y - .3, 3.7), 8, .55), c, 1.6, 0, 1.9)
    for s in (-1, 1):
        oculta(foco((s * 1.8, y - .7, 3.2), (0, y + .7, 1.6), 95, .5, 4300, nombre="final"))
    p = Pieza("tarima")
    t = _una("tarima", lambda nombre: obra(nombre, "smoked_walnut_veneer", 1.8, .34, .7, (.08, .22), .001, tinte=True))
    z = random.Random(2)
    for i in range(18):
        for k in range(-3, 8):
            a = z.uniform(.75, 1.15)
            p.caja((.30 - .004, 2.4 - .004, .04), (-X + .15 + i * .30, k * 2.4 + (i % 3) * .8, -.04), t, (a, a, a), r=.003)
    obj("tarima", p.malla(), None)
    A.fondo("#6A5238", .10)
    k = S.camina(c, (0, -2.9, 1.42), (0, 30, 1.42), 29, 4, (0, 7, 1.4), anda=1.55 * c.dura)
    k.data.shift_y = .02
    sin_sorteo()


def _platea(c, que, abre=(0, .9)):
    """El teatro lleno hasta la última butaca: se abre el telón y ahí está lo tuyo."""
    m = A.sala_cine()
    F, z = m["FONDO"], random.Random(6)
    for x, y, o in m["asientos"]:
        if y > -4.5 and z.random() < .97:
            gente(z.randrange(10), (o.location.x + z.uniform(-.05, .05), o.location.y + .20, o.location.z - .17 + z.uniform(-.05, .04)), z.gauss(0, 7))
    # el telón, en dos mitades que se recogen a los lados
    n, W = 200, 6.75
    P = [(-W * i / n, .17 * math.sin(i * .62) + .06 * math.sin(i * .27 + 1), h) for h in (0, 11) for i in range(n + 1)]
    me = Pieza("telon").mete(P, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m["terciopelo"], suave=True).malla(80)
    for s in (-1, 1):
        o = obj("telon", me, None, (s * W, F + .45, 1.06))
        for k in range(0, round(c.dura * FPS) + 3):
            t = k / FPS
            clave(o, t, scale=(s * (1 - .80 * suave(*abre, t) - .004 * t), 1.0, 1))
        ritmo(o, "LINEAR")
    # el fondo claro, para que lo rojo y las cabezas se recorten
    caja("ciclorama", (15, .1, 11), obra("ciclorama", "white_plaster_02", 6, 1.25, .5, (.8, 1), .001), (0, F + 4.5, 1.05))
    oculta(foco((0, F + 3.3, 1.3), (0, F + 4.6, 2.2), 420, 9, 3300, alto=.4, nombre="candilejas"))
    q = que()
    q.location = (0, F + 1.9, 1.10)
    f = oculta(foco((-3.6, F - 3.5, 8.6), (0, F + 1.6, 2.4), 430, .5, 4600, nombre="canon"))
    f.data.spread = math.radians(50)
    oculta(foco((0, F + 3.2, 6), (0, 4, 1.5), 3600, 7, 4300, alto=5, nombre="sale"))
    oculta(foco((-6.5, -4, 11), (1, 6, 1), 1700, 1.6, 5000, nombre="tarde"))
    A.fondo("#4A3826", .05)
    u = lambda t: t / c.dura
    viaje(c, lambda t: Vector((0, -3.6 + 1.3 * u(t), 5.0 - .2 * u(t))), lambda t: Vector((0, F, 4.75)), 33, 4.5, lambda t: Vector((0, F, 3)))
    bruma(140, "#C99050", .05, 4)
    return q


def teatro_caja(c):
    """La platea llena y, en el escenario, la caja roja: el siguiente producto."""
    def que():
        e = padre("pie")
        o = torno("tarima", [(.01, 0), (2.5, 0), (2.5, .16), (2.44, .20), (2.2, .20), (2.2, .38), (2.14, .42), (.01, .42)], obra("caliza", "white_plaster_02", 1.6, .9, .5, (.5, .85), .004))
        pega(e, o, regalo(2.9, (0, 0, .42), 24))
        return e
    _platea(c, que, (-.55, .75))


def baldosas(c):
    """El suelo del palacio se da la vuelta, losa a losa, y debajo de cada losa negra había una persona."""
    S.sala(suelo=liso("#100D0B", .7, nombre="debajo"))
    L_, z = .92, random.Random(9)
    m = obra("losa", "marble_01", 2.0, 1.0, .5, (.10, .35), .002, tinte=True)
    ms = [Pieza(f"losa{i}").caja((L_ - .012, L_ - .012, .06), (0, 0, -.03), m, lin(h), r=.008).malla() for i, h in enumerate(("#D2C5AE", "#2B2622"))]
    for f in range(31):
        for i in range(-5, 6):
            en = (i * L_, -3.1 + f * L_, .035)
            if (i + f) % 2:
                obj("losa", ms[0], None, en)
                continue
            e = padre("gira", en)
            o = obj("losa", ms[1], None)
            g = gente(z.randrange(10), (0, 0, .028), z.gauss(0, 14))
            o.parent = g.parent = e
            t0 = -1.18 + .053 * (30 - f) + z.uniform(-.04, .06)
            for n in range(0, round(c.dura * FPS) + 3):
                u = suave(t0, t0 + .46, n / FPS)
                r = 0 if u < 1 else .03 * math.exp(-9 * (n / FPS - t0 - .46)) * math.sin(26 * (n / FPS - t0 - .46))
                clave(e, n / FPS, rotation_euler=(math.pi * (1 - u) + r + .0002 * n, 0, 0))
            ritmo(e, "LINEAR")
    k = S.camina(c, (0, -7.6, 4.3), (0, 9, 1.0), 25, 5.6, (0, 1.0, 1), anda=1.1)
    k.data.shift_y = .10
    oculta(foco((-2.5, -4.5, 8.5), (.5, 3, 0), 1500, 2, 5000, nombre="losas"))
    oculta(foco((0, 9, 8.8), (0, 12, 0), 1300, 4, 5000, nombre="losas2"))


# ── el cuerpo ──────────────────────────────────────────────────────────
def estrellas(c):
    """El palacio a oscuras, con miles de estrellas encendidas en el aire, y alguien en medio que mira hacia arriba."""
    S.sala(luz=.10, haces=0, puerta=False, ciega=False, suelo=liso("#0D0B0A", .10, nombre="negro-espejo"))
    p, z = Pieza("estrella"), random.Random(12)
    m = pinta("estrella", brilla="#FFC46A", fuerza=5)
    P = [((1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5), (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5)) for i in range(10)]
    V = [(x, 0, y) for x, y in P] + [(0, -.30, 0), (0, .30, 0)]
    p.mete(V, [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], m)
    me = p.malla(20)
    C, foc, sh = Vector((0, -6.2, 1.5)), 25, .11
    ps = []
    for k in range(10):
        e = padre("nube")
        f, v = z.uniform(0, 6), z.uniform(.10, .34)
        for n in range(-1, round(c.dura * FPS) + 3, 4):
            t = n / FPS
            clave(e, t, location=(.05 * math.sin(1.3 * t + f), 0, v * t + .04 * math.sin(2.1 * t + f)))
        ritmo(e, "LINEAR")
        ps.append(e)
    n = 0
    while n < 4200:
        q = Vector((z.uniform(-4.7, 4.7), -4.4 + 30 * z.random() ** 1.15, z.uniform(.35, 13.4)))
        d = q.y - C.y
        x, y = .5 + (q.x - C.x) / d * foc / 20.25, .5 + sh - (q.z - C.z) / d * foc / 36
        if abs(q.x) > 4.7 and q.z > 9 or (.17 < x < .83 and .135 < y < .30 and z.random() < .985) or ((q.x * q.x + (q.y - 1.2) ** 2) < 1.6 and q.z < 3) or (q.x ** 2 + max(0, q.z - 9) ** 2 > 21):
            n += .2
            continue
        o = obj("estrella", me, None, q, (z.gauss(0, 12), z.uniform(0, 72), z.gauss(0, 35)))
        o.scale = (z.choice((.035, .045, .06, .085)),) * 3
        o.parent = ps[int(n) % 10]
        n += 1
    gente(0, (0, 1.2, 0), 5, 1.78)
    oculta(foco((0, 4.5, 6), (0, 0, .5), 420, 3, 3300, nombre="cielo"))
    oculta(foco((-3.5, -2, 5), (0, 3, 1), 130, 3, 3400, nombre="cielo2"))
    k = S.camina(c, C, (0, 20, 1.5), foc, 4, (0, 1.2, 1.4), anda=1.0)
    k.data.shift_y = sh
    sin_sorteo()


def red(c):
    """Desde el techo: gente repartida por el damero y, de uno a otro, un hilo rojo que los va uniendo a todos."""
    me = D.meshes.new("suelo")
    me.from_pydata([(-14, -16, 0), (14, -16, 0), (14, 16, 0), (-14, 16, 0)], [], [(0, 1, 2, 3)])
    obj("suelo", me, obra("losas", "large_sandstone_blocks_01", 5.0, .62, .45, (.4, .8), .006))
    ps = siembra(-5.2, 5.2, -9.5, 9.5, 1.75, 8, [(0, 4.3, 2.0)])
    for x, y, v, g in ps:
        gente(v, (x, y, 0), g * 9)
    m, hechos = pinta("hilo", brilla="#E0301F", fuerza=2.6), set()
    for i, a in enumerate(ps):
        cerca = sorted((j for j in range(len(ps)) if j != i), key=lambda j: (ps[j][0] - a[0]) ** 2 + (ps[j][1] - a[1]) ** 2)[:3]
        for j in cerca:
            if (min(i, j), max(i, j)) in hechos:
                continue
            hechos.add((min(i, j), max(i, j)))
            if min(math.hypot(a[0] + (ps[j][0] - a[0]) * u / 8, a[1] + (ps[j][1] - a[1]) * u / 8 - 4.3) for u in range(9)) < 1.9:
                continue
            p, q = [Vector((*ps[k][:2], .02)) for k in sorted((i, j), key=lambda k: math.hypot(*ps[k][:2]))]
            o = caja("hilo", (1, .045, .02), m, r=0)
            o.data.transform(Matrix.Translation((.5, 0, 0)))
            o.location, o.rotation_euler = p, (0, 0, math.atan2(q.y - p.y, q.x - p.x))
            t0 = -.30 + .085 * math.hypot(p.x, p.y)
            for t, s in ((t0 - 1, .001), (t0, .001), (t0 + .22, (q - p).length), (t0 + 4, (q - p).length + .001)):
                clave(o, t, scale=(s, 1, 1))
    s = A.sol((.82, .36, -.44), 16, 4700, .5)
    oculta(foco((0, 0, 13), (0, 0, 0), 900, 10, 5600, nombre="cielo"))
    A.fondo("#CFC6B8", .05)
    k = viaje(c, lambda t: Vector((0, 0, 15 - 1.6 * t)), lambda t: Vector((0, 0, 0)), 30, 8, alza=lambda t: (0, 0, math.radians(-7 + 6 * t)))
    sin_sorteo()


SILUETAS = "alto nino paraguas viejo kimono redondo sombrero madre flaco perro".split()


def _silueta(cual):
    """Personas de verdad distintas, de frente al vacío: solo se ve su contorno. Una malla cada una."""
    p, m, n = Pieza("s-" + cual), tela(), lin("#14110F")
    base = dict(alto=0, nino=2, paraguas=4, viejo=9, kimono=7, redondo=9, sombrero=3, madre=1, flaco=6, perro=5)[cual]
    o = gente(base)
    e = dict(alto=(.98, 1, 1.13), nino=(.70, .70, .62), paraguas=(1, 1, .96), viejo=(.95, 1.05, .86), kimono=(1.12, 1, .93), redondo=(1.30, 1.5, .97), sombrero=(1, 1, 1), madre=(1, 1, .95), flaco=(.80, .85, 1.16), perro=(1, 1, 1))[cual]
    me = o.data.copy()
    D.objects.remove(o)
    me.transform(Matrix.Diagonal((*e, 1)))
    if cual == "viejo":  # encorvado
        for v in me.vertices:
            if v.co.z > .8:
                v.co.x += .42 * (v.co.z - .8) ** 1.6
                v.co.z -= .16 * (v.co.z - .8)
    p.mete([v.co[:] for v in me.vertices], [tuple(q.vertices) for q in me.polygons], m, n, True)
    if cual == "viejo":
        tubo(p, (.55, 0, 0), (.50, 0, .80), .016, .016, m, n)
        tubo(p, (.24, 0, .92), (.50, 0, .82), .045, .035, m, n)
    if cual == "paraguas":
        tubo(p, (.22, 0, 1.0), (.10, 0, 2.02), .012, .012, m, n)
        p.torno([(.62, 1.72), (.55, 1.80), (.40, 1.90), (.20, 1.97), (.02, 2.0)], (.10, 0, 0), m, n, n=8)
    if cual == "kimono":  # las mangas y el lazo de la espalda
        for s in (-1, 1):
            tubo(p, (s * .17, 0, 1.36), (s * .47, 0, .84), .07, .20, m, n, 14, .35)
        p.torno([(.005, -.05), (.06, -.03), (.07, 0), (.05, .04), (.005, .06)], (0, 0, 1.70), m, n, n=14)
    if cual == "madre":
        o = gente(2)
        p.mete([(v.co.x * .55 + .42, v.co.y * .55, v.co.z * .52) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons], m, n, True)
        D.objects.remove(o)
        tubo(p, (.22, 0, .82), (.33, 0, .62), .035, .03, m, n)
    if cual == "perro":
        p.torno([(.02, -.24), (.10, -.18), (.115, .05), (.09, .20), (.02, .26)], (.52, 0, .36), m, n, n=14, gira=(0, 84, 0))
        p.torno([(.01, -.09), (.065, -.04), (.07, .03), (.04, .12), (.01, .15)], (.80, 0, .56), m, n, n=12, gira=(0, 100, 0))
        for x in (.36, .42, .64, .70):
            tubo(p, (x, 0, .32), (x, 0, 0), .035, .025, m, n)
        tubo(p, (.28, 0, .40), (.16, 0, .60), .022, .012, m, n)
        tubo(p, (.24, 0, .85), (.72, 0, .52), .006, .006, m, n, 6)
    return p.malla(55)


def nicho_luz(nombre):
    """El fondo encendido de un nicho: más vivo abajo, donde está la lámpara, y con manchas de cal."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    o = pon("TexCoord", sale=3)
    v = pon("Value", aj=dict(name="luz"))
    v.default_value = 1.7
    s = cuenta("MULTIPLY", cuenta("MULTIPLY", v, tramo(pon("SeparateXYZ", o).node.outputs[1], .1, 2.5, 1.1, .38)), tramo(pon("TexNoise", pon("NewGeometry"), Scale=2.2, Detail=6), .3, .7, .72, 1.1))
    return final(Base_Color=(0, 0, 0, 1), Emission_Color=rgb("#F0BC76"), Emission_Strength=s)


def hornacinas(c):
    """Una fachada de nichos encendidos y, en cada uno, alguien distinto: un niño, una anciana, uno con paraguas, una con su perro."""
    CW, CH, fr = 2.15, 3.05, 1.75
    pie, yeso = obra("piedra", "marble_01", 3.4, 1.0, .55, (.5, .85), .008), obra("yeso", "worn_plaster_wall", 4.0, .95, .6, (.6, .95), .010)
    hueco = A.arco(1.36, 1.62, 22)
    v = Pieza("nicho")
    for q, g, mat, y in (([[(-CW / 2, 0), (-.68, 0), *hueco[1:-1], (.68, 0), (CW / 2, 0), (CW / 2, CH), (-CW / 2, CH)]], .5, yeso, .25), ([[(-.68, 0), *hueco[1:-1], (.68, 0), (.84, 0)] + [(x * 1.235, 1.62 + (h - 1.62) * 1.235) for x, h in hueco[1:-1]][::-1] + [(-.84, 0)]], .16, pie, -.02)):
        o = recorte("m", q, g, None, r=.02)
        o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, y, 0)
        v.objeto(o, mat, suave=False)
    v.caja((CW, 1.75, .16), (0, .70, -.16), pie, r=.02)
    v.caja((CW, 1.0, .07), (0, .28, -.05), pie, r=.015)
    v.caja((.34, .22, CH - .2), (-CW / 2, -.02, 0), pie, r=.02)
    v.caja((.44, .30, .16), (-CW / 2, -.02, CH - .42), pie, r=.03)
    for s in (-1, 1):
        v.caja((.05, 1.0, 2.6), (s * .74, 1.0, 0), yeso)
    v.caja((1.6, 1.0, .05), (0, 1.0, 2.55), yeso)
    nicho = v.malla(35)
    te, tg, tc = c.en("edades", si_no=.5), c.en("gustos", si_no=.9), c.en("costumbres", si_no=1.4)
    luces = []
    for i, t in enumerate((-9, te - .05, tg - .05, min(tc, c.dura - .2) - .05)):
        m = nicho_luz(f"fondo{i}")
        if t > 0:
            luce(m, (0, .16), (t, .16), (t + .10, 2.3), (t + .22, 1.7), (99, 1.7))
        luces.append(m)
    ms, z = [_silueta(s) for s in SILUETAS], random.Random(3)
    filas = [(-1, -.2), (0, CH), (1, 2 * CH + fr)]
    ORD = [[4, 1, 0, 2, 5, 9, 3], [6, 3, 2, 9, 1, 5, 7], [0, 5, 8, 4, 6, 2, 1]]
    for f, z0 in filas:
        for i in range(-3, 4):
            x = i * CW
            obj("nicho", nicho, None, (x, 0, z0))
            g = (i * 2 + f + 5) % 4
            r = recorte("fondo", [[(-.76, 0), (.76, 0), (.76, 2.6), (-.76, 2.6)]], .02, luces[g], (x, 1.45, z0), (90, 0, 0), r=.001)
            o = obj("alguien", ms[ORD[f + 1][i + 3]], None, (x + (-.16 if SILUETAS[ORD[f + 1][i + 3]] in ("perro", "madre", "viejo") else 0), .62, z0 + .02), (0, 0, 180 if z.random() < .4 and ORD[f + 1][i + 3] not in (3, 7, 9) else 0))
            o.scale = (.98,) * 3
    # el friso liso, con su cornisa: ahí va la palabra
    z0 = 2 * CH
    caja("friso", (20, .5, fr), obra("friso", "marble_01", 3.4, .34, .5, (.5, .85), .006), (0, .22, z0 - .04), r=.01)
    for h, d, q in ((0, .30, .12), (.12, .18, .08), (fr - .52, .20, .10), (fr - .42, .34, .10), (fr - .32, .50, .12)):
        caja("moldura", (20, .5 + d, q), pie, (0, .25 - d / 2, z0 + h), r=.02)
    oculta(foco((-6, -7, 12), (0, 0, 4.5), 2300, 1.0, 4900, nombre="tarde"))
    oculta(foco((4, -9, 3), (0, 0, 4), 240, 4, 5600, nombre="relleno"))
    A.fondo("#4A3826", .07)
    u = lambda t: t / c.dura
    viaje(c, lambda t: Vector((-.95 + 1.9 * u(t), -10.6, 4.9)), lambda t: Vector((-.95 + 1.9 * u(t), 0, 4.9)), 36, 8)


def teatro(c):
    """A todos les enseña tu tienda: la platea llena y la tienda japonesa en el escenario."""
    def que():
        e = tienda(None, 1.2)
        e.scale = (1.42,) * 3
        return e
    _platea(c, que, (-.65, .55))


def caro(c):
    """Un jamón colgado en medio del palacio y, debajo, quinientos euros en monedas."""
    from piezas.letrero import escrito
    S.sala()
    z = random.Random(1)
    q = [S._pon(t, p, n, z, b) for t, p, n, b in S.montones(500, (0, .05, 0))]
    S.reflejo_oro(q)
    j = jamon(.98, (0, .05, 9), 14, 9 - .98 - .33)
    for t in range(-1, round(c.dura * FPS) + 3, 3):
        clave(j, t / FPS, rotation_euler=(0, math.radians(.50) * math.sin(2.1 * t / FPS), math.radians(-6 + 24 * t / FPS)))
    ritmo(j, "LINEAR")
    escrito(c, "~uno dice~ _*500*_ euros", (.0, -.40), .072, gira=-3, estira=2.1, z=.0012, gasta=.12, grano=(9, 14), luz=1.25)
    f = oculta(foco((-.9, -1.1, 1.7), (0, .05, .8), 26, .35, 4700, nombre="jamon"))
    oculta(foco((.9, .8, 1.5), (0, .05, .8), 24, .3, 4200, nombre="canto"))
    u = lambda t: t / c.dura
    viaje(c, lambda t: Vector((.10 - .14 * u(t), -1.92 + .22 * u(t), .47)), lambda t: Vector((0, .05, .56)), 33, 5.6, lambda t: Vector((0, -.05, .5)))


def cola(c):
    """La cola delante de la tienda cerrada, en medio del palacio. Se corren las puertas y sale la luz."""
    S.sala(luz=.95, aire=.8)
    t = c.en("abran", si_no=c.dura * .35)
    e = tienda(max(.12, t - .10), 1.6, c)
    e.location, e.rotation_euler = (-.55, 6.4, 0), (0, 0, math.radians(-7))
    z = random.Random(5)
    q = padre("cola")
    for k in range(12):
        gente((k * 3 + 1) % 10, (-.62 - .012 * k * k + z.uniform(-.06, .06), 5.05 - .72 * k, 0), z.gauss(0, 6), p=q)
    for s, x in ((0, 0), (t + .25, .02), (c.dura + .1, .02 + .42 * min(1, c.dura - t))):
        clave(q, s, location=(0, x, 0))
    oculta(foco((-3.2, 0, 4), (-.6, 3, 1), 330, 1.6, 4800, nombre="cola"))
    oculta(foco((2.6, 1.5, 5.5), (-.5, 6, 2.6), 420, 1.6, 5000, nombre="tejado"))
    k = S.camina(c, (1.75, -1.9, 1.62), (-.75, 6.4, 1.62), 27, 5.6, (-.6, 4.4, 1.4), anda=.7)
    k.data.shift_y = .085


def _informe(nombre="informe"):
    """El informe, sin una letra: filas y filas de personitas, las que sí en rojo y las que no en gris, con sus barras y sus renglones."""
    W_, H_ = 768, 5120
    a = np.ones((H_, W_, 3), "f") * np.array([.80, .72, .58], "f")
    r = np.random.default_rng(4)
    rojo, gris, tinta = (np.array(rgb(h)[:3], "f") for h in (ROJO, "#8C8273", "#2A211A"))
    yy, xx = np.mgrid[0:H_, 0:W_]

    def raya(x0, x1, y0, y1, q):
        a[int(y0):int(y1), int(x0):int(x1)] = q
    y = 60
    while y < H_ - 700:
        raya(80, 80 + 330, y, y + 34, tinta)
        raya(80, 688, y + 58, y + 62, gris)
        y += 100
        for f in range(4):  # personitas: cabeza y cuerpo
            for i in range(13):
                cx, cy, q = 104 + i * 46.5, y + 16 + f * 66, rojo if r.random() < .5 else gris
                s = np.s_[int(cy - 14):int(cy + 44), int(cx - 18):int(cx + 18)]
                X, Y = xx[s] - cx, yy[s] - cy
                a[s][(X * X + Y * Y < 90) | ((np.abs(X) < 13) & (Y > 13) & (Y < 40) & ((np.abs(X) < 9) | (Y > 18)))] = q
        y += 290
        for i, k in enumerate((.92, .61, .40)):
            raya(80, 80 + 420 * k, y + i * 40, y + i * 40 + 26, rojo if i == 0 else gris)
            raya(540, 540 + 148 * (.9, .6, .75)[i], y + i * 40 + 8, y + i * 40 + 16, gris)
        y += 170
    im = D.images.new("informe", W_, H_, float_buffer=False)
    im.colorspace_settings.name = "sRGB"
    s = np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, 1) ** (1 / 2.4) - .055)
    im.pixels.foreach_set(np.concatenate([s, np.ones((H_, W_, 1), "f")], 2).astype("f").ravel())
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    i = N.new("ShaderNodeTexImage")
    i.image = im
    L.new(pon("TexCoord", sale=2), i.inputs[0])
    n = pon("TexNoise", pon("TexCoord", sale=3), Scale=3, Detail=6)
    return final(Base_Color=pon("HueSaturation", None, None, tramo(n, .3, .7, .88, 1.04), None, i.outputs[0]), Roughness=.85)


def informe(c):
    """Un informe del tamaño del palacio: el rollo de papel avanza hacia ti desenrollándose, lleno de personitas rojas y grises."""
    S.sala()
    W, LG, N = 3.5, 23.3, round(c.dura * FPS)
    pap = _informe()
    y1 = lambda t: 5.6 - 4.6 * suave(-.7, c.dura + .25, t)  # por dónde va el rollo
    a, b = y1(0), y1(c.dura + .1)
    # el papel tendido, en tiras: cada una aparece cuando el rollo ya ha pasado
    def tira(u0, u1):
        k = max(1, round((u1 - u0) / .12))
        V, F, U = [], [], []
        for i in range(k + 1):
            y = u0 + (u1 - u0) * i / k
            for s in (-1, 1):
                V.append((s * W / 2, y, .012 + .010 * math.sin(y * 1.7) * math.sin(y * .6)))
        F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)]
        me = D.meshes.new("papel")
        me.from_pydata(V, [], F)
        l = me.uv_layers.new(name="UVMap")
        for q in me.loops:
            x, y, _ = V[q.vertex_index]
            l.data[q.index].uv = (x / W + .5, (y - 0) / LG)
        me.shade_smooth()
        return obj("papel", me, pap)
    tira(a, LG)
    n = 90
    for i in range(n):
        y = a - (a - b) * (i + 1) / n
        o = tira(y, y + (a - b) / n)
        t = next((f / FPS for f in range(N + 5) if y1(f / FPS) <= y), 99)
        clave(o, -1, hide_render=True)
        clave(o, t, hide_render=False)
        ritmo(o, "CONSTANT")
    can = _una("rollo", lambda nombre: liso("#CDBB98", .85, relieve=.3, grano=120, mancha=.08, nombre=nombre))
    R, q = .46, Pieza("rollo")
    q.torno([(R - .02, -W / 2), (R, -W / 2 + .004), (R, W / 2 - .004), (R - .02, W / 2)], (0, 0, 0), can, n=72, gira=(0, 90, 0))
    for s in (-1, 1):
        for k in range(9):
            q.torno([(R - .02 - k * .045, 0), (R - .024 - k * .045, .004), (R - .05 - k * .045, .004), (R - .054 - k * .045, 0)], (s * (W / 2 + .001), 0, 0), can, n=48, gira=(0, 90 * s, 0))
        q.torno([(.03, -.02), (.085, .02), (.085, .16), (.05, .22), (.01, .24)], (s * W / 2, 0, 0), laca(), n=24, gira=(0, 90 * s, 0))
    o = obj("rollo", q.malla(40), None)
    for f in range(-1, N + 3):
        y = y1(f / FPS)
        clave(o, f / FPS, location=(0, y, R + .01), rotation_euler=((y - a) / R, 0, 0))
    ritmo(o, "LINEAR")
    z = random.Random(7)
    for s in (-1, 1):  # quien lo mira, a los lados: dan la medida
        for k in range(9):
            gente(z.randrange(10), (s * (2.55 + z.uniform(0, .5)), 3.4 + k * 1.9 + z.uniform(-.4, .4), 0), -s * -90 + z.gauss(0, 16))
    oculta(foco((-3, 1, 6.5), (0, 6, 0), 900, 2, 4900, nombre="papel"))
    k = S.camina(c, (0, -4.0, 3.5), (0, 9, .3), 25, 5.6, (0, 4, .3), anda=.5)
    k.data.shift_y = .06


def reparto(c):
    """Todos mezclados y, en un momento, se reparten: a un lado los que comprarían, con su bolsa roja, y al otro los que no."""
    S.sala()
    t0 = max(.0, c.en("comprarían", si_no=.0))
    z = random.Random(11)
    ps = siembra(-4.3, 4.3, -1.5, 19, .80, 11)
    lado = [z.random() < .5 for _ in ps]
    for (x, y, v, g), si in zip(ps, lado):
        x1 = (1.05 + (x + 4.3) / 8.6 * 3.45) * (1 if si else -1)
        if not si:
            x1 = -1.05 - (4.3 - x) / 8.6 * 3.45
        a, d = t0 + z.uniform(-.12, .10) + .012 * y, z.uniform(.60, .85)
        o = gente(v, (x, y, 0), g, bolsa=si)
        r = math.radians(g)
        gira = -math.radians(70) if si else math.radians(70)
        for t, X, G in ((min(-.1, a - 1), x, r), (a, x + .02 * (1 if si else -1), r), (a + d * .35, x + (x1 - x) * .35, r + gira * .8), (a + d, x1, r), (a + d + 3, x1 + .06 * (1 if si else -1), r)):
            clave(o, t, location=(X, y, 0), rotation_euler=(0, 0, G))
        ritmo(o)
    oculta(foco((-2, 0, 8.7), (.5, 7, 0), 900, 3, 5000, nombre="sala"))
    k = S.camina(c, (0, -8.4, 7.4), (0, 7.5, .4), 27, 8, (0, 5, 1), anda=1.0)
    k.data.shift_y = .15


def entrar(c):
    """La cámara se mete entre la gente, que se aparta, hasta la persona que llama la atención: la del abrigo rojo."""
    S.sala()
    z = random.Random(14)
    v, y0 = 2.6, -4.6
    for x, y, q, g in siembra(-4.6, 4.6, -3.2, 21, .74, 14, [(0, 4.8, 1.2)]):
        o = gente(q, (x, y, 0), g)
        if abs(x) < 1.4 and y < 4.8:
            s = 1 if x >= 0 else -1
            x1 = s * (1.12 + .42 * abs(x) + z.uniform(0, .10))
            t = -.42 + .10 * (y + 3.2) + z.uniform(-.06, .06)
            for a, X, G in ((t - 1, x, g), (t, x, g), (t + .22, x + (x1 - x) * .5, g - s * 38), (t + .5, x1, g + s * 24), (t + 4, x1 + s * .04, g + s * 26)):
                clave(o, a, location=(X, y, 0), rotation_euler=(0, 0, math.radians(G)))
            ritmo(o)
    r = gente(1, (0, 4.8, 0), 0, 1.74, rojo=True)
    for t, g in ((0, 16), (c.dura + .1, -10)):
        clave(r, t, rotation_euler=(0, 0, math.radians(g)))
    f = oculta(foco((-1.6, 2.1, 5.4), (0, 4.8, .9), 55, .6, 4800, nombre="ella"))
    f.data.spread = math.radians(40)
    oculta(foco((1.8, 7.5, 4), (0, 4.8, 1.2), 70, .6, 4300, nombre="canto"))
    oculta(foco((-2.2, -3.5, 7.5), (.4, 3, 1), 1100, 2.2, 5000, nombre="gentio"))
    k = S.camina(c, (0, y0, 1.88), (0, 30, 1.88), 27, 4, (0, 4.8, 1.3), anda=v * c.dura)
    k.data.shift_y = .10


def entrevista(c):
    """Dos sillas en medio del palacio vacío: tú y la clienta del abrigo rojo, frente a frente."""
    S.sala()
    y = 3.4
    sentada((-1.02, y, 0), -90, "#1D1A18", 0)
    sentada((1.02, y, 0), 90, ROJO, 1)
    q, w = Pieza("mesita"), madera()
    q.torno([(.02, .60), (.30, .60), (.315, .61), (.315, .63), (.30, .64), (.02, .64)], (0, 0, 0), w, n=48)
    q.torno([(.20, 0), (.19, .02), (.05, .05), (.032, .10), (.040, .30), (.028, .45), (.05, .60)], (0, 0, 0), w, n=28)
    obj("mesita", q.malla(40), None, (0, y + .05, 0))
    q = Pieza("lampara")  # una lámpara pequeña entre los dos
    lat = _una("marco-oro", lambda nombre: chapa(nombre, (.22, .45), "#C08A35"))
    q.torno([(.075, 0), (.075, .012), (.012, .03), (.012, .30)], (0, 0, .64), lat, n=24)
    q.torno([(.125, .24), (.085, .40)], (0, 0, .64), pinta("pantalla", brilla="#FFC98A", fuerza=2.6), n=28)
    obj("lampara", q.malla(40), None, (0, y + .05, 0))
    l = D.lights.new("bombilla", "POINT")
    l.energy, l.color, l.shadow_soft_size = 26, kelvin(3000), .08
    oculta(obj("bombilla", l, None, (0, y - .22, 1.02)))
    oculta(foco((-3.4, y - 2.2, 3.6), (0, y, .8), 170, .9, 4800, nombre="charla"))
    oculta(foco((1.6, y + 3.2, 3.2), (0, y, .9), 150, .9, 4600, nombre="canto"))
    k = S.camina(c, (0, -1.9, 1.05), (0, 20, 1.05), 28, 4, (0, y, 1), anda=.75)
    k.data.shift_y = .125


def estudiante(c):
    """Uno solo, con su portátil y su lámpara, en una biblioteca que no se acaba."""
    m = A.nave(34, 2)
    A.tarde(48)
    A.fondo("#6A5238", .26)
    w, y = madera(), 2.1
    p = Pieza("mesa")
    p.caja((1.75, .80, .05), (0, y, .73), w, r=.01)
    p.caja((1.65, .70, .08), (0, y, .65), w)
    for a in (-.80, .80):
        for b in (-.33, .33):
            p.caja((.07, .07, .70), (a, y + b, 0), w, r=.008)
    gris = _una("aluminio", lambda nombre: liso("#8E8B86", .35, .8, nombre=nombre))
    p.caja((.36, .25, .016), (0, y - .10, .78), gris, r=.004)
    p.caja((.36, .012, .25), (0, y + .05, .785), gris, r=.004, gira=(-14, 0, 0))
    obj("mesa", p.malla(), None)
    pan = caja("pantalla", (.335, .002, .225), pinta("pantalla", brilla="#FFF1DA", fuerza=3.2), (0, y + .040, .800), (-14, 0, 0), r=0)
    oculta(foco((0, y + .03, .95), (0, y - .6, 1.05), 9, .3, 5600, nombre="brillo-pantalla"))
    z, q = random.Random(4), Pieza("libros")
    cuero = _una("piel", lambda nombre: obra(nombre, "brown_leather", .8, 3.2, 0, (.45, .8), .001, tinte=True))
    for x, k in ((-.66, 9), (.60, 6), (-1.35, 17), (1.32, 13), (1.62, 7)):
        h = .78 if abs(x) < 1 else 0
        for i in range(k):
            g = z.uniform(.03, .06)
            q.caja((z.uniform(.20, .26), z.uniform(.27, .33), g * .96), (x + z.uniform(-.02, .02), y + .05 + z.uniform(-.02, .02), h), cuero, lin(z.choice(("#5B3A22", "#6D5336", "#2F2A24", "#7C6A4C", "#4A2A1C")), 1), r=.005, gira=(0, 0, z.uniform(-14, 14)))
            h += g
    obj("libros", q.malla(), None)
    e = trae("desk_lamp_arm_01", (.42, y + .16, .78), 200, .52)
    oculta(foco((.30, y - .05, 1.24), (.05, y - .12, .78), 16, .10, 3100, nombre="flexo"))
    sentada((0, y - .78, 0), 0, "#2B2723", 0)
    oculta(foco((-1.5, -1.0, 3.0), (0, y - .5, .9), 190, .8, 4900, nombre="principal"))
    oculta(foco((1.3, y + 2.0, 2.4), (0, y - .6, 1.1), 30, .4, 4300, nombre="canto"))
    u = lambda t: t / c.dura
    viaje(c, lambda t: Vector((.42 - .10 * u(t), -2.5 + .55 * u(t), 1.75)), lambda t: Vector((0, 8, 1.95)), 27, 4, lambda t: Vector((0, y - .5, 1.0)))
    bruma(62, "#E8C093", .19, 10)
