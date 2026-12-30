"""Papel para «lo que pago de IA son sueldos»: monedas y torres de cartulina, el ordenador grande con la oficina encima, el reloj que empujan, las tijeras, la rueda, el balancín, el periódico, la película, el atril y los sobres.

Todo en metros, con la cartulina de `gente_papel`. Una unidad de dibujo es un milímetro.
"""
from taller import *
import numpy as np
from piezas import gente_papel as G
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, Pieza, _canto, _hecha, aro, arco, cartulina, contornos, cuelga, junta, losa, mancha, ovalo, persona, tubo, vacio

NARANJA, ORO, GRIS, PIZARRA = "#E8590C", "#C9973A", "#A9ACAE", "#34383C"
MM = .001


def cont(f, caja_, paso=.4, fino=.05):
    return [c.tolist() for c in contornos(f, caja_, paso, fino)]


def rect(x, y, w, h):
    """Un rectángulo por su centro."""
    return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def disco(r, x=0, y=0, n=72):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def hoja(clave, capas, plano="frente", k=MM):
    """Una malla de láminas pegadas: capas = [(color, polígonos, delante, detrás)]; con detrás None es tinta impresa."""
    def hace():
        q = Pieza(plano)
        for c, ps, a, z in capas() if callable(capas) else capas:
            if z is None:
                q.tinta(ps, a, cartulina(c, .02, .4))
            else:
                q.lamina(ps, a, z, cartulina(c, .04), _canto(c), bisel=min(.17, (z - a) * .4), fino=0)
        return q.malla("p200", k)
    return _hecha(("p200", clave, plano), hace)


# ── dinero ─────────────────────────────────────────────────────────────
G_MONEDA = .0017


def moneda(en=(0, 0, 0), gira=(0, 0, 0), r=.011, plano="suelo"):
    """Una moneda gruesa de cartulina, con su canto y un euro recortado encima. "suelo": tumbada, `en` es el centro de su base. "frente": de pie, `en` es su centro."""
    def capas():
        o = -.85 if plano == "frente" else -1.7
        eu = junta([arco(1.2, 0, 4.9, 48, 312, 1.05), tubo((-6, 1.5, .75), (1.6, 1.5, .75)), tubo((-6, -1.5, .75), (1.2, -1.5, .75))], .3)
        return [(ORO, [disco(11)], o, o + 1.7), ("#DDB25C", cont(aro(0, 0, 9.5, .75), (-12, -12, 12, 12), .4, .03), o - .35, o), ("#8A5F1E", cont(eu, (-12, -12, 12, 12), .3, .03), o - .4, o)]
    m = obj("moneda", hoja("moneda", capas, plano), None, en, gira)
    m.scale = (r / .011,) * 3
    return m


def pila(n, en=(0, 0, 0), t=None, cada=.09, de=(.14, -.02), r=.011, semilla=1, ya=0, gorda=1.0):
    """Una torre de `n` monedas. Con `t`, las que pasan de `ya` llegan de una en una, resbalando por el aire desde el lado `de`, y la torre crece."""
    a, g, ms = random.Random(f"{semilla}{en}"), G_MONEDA * r / .011 * 1.02 * gorda, []
    for i in range(n):
        z = Vector((en[0] + a.uniform(-.0006, .0006), en[1] + a.uniform(-.0006, .0006), en[2] + g * i))
        m = moneda(z, (0, 0, a.uniform(0, 360)), r)
        m.scale.z *= gorda
        w = m.rotation_euler.z
        if t is not None and i >= ya:
            s = t + cada * (i - ya)
            clave(m, s, location=z + Vector((de[0], de[1], .012 + .02 * a.random())), rotation_euler=(math.radians(a.uniform(-20, 20)), math.radians(a.uniform(-25, 25)), w - 1.5))
            clave(m, s + .16, location=z + Vector((de[0] * .08, de[1] * .08, .0035)), rotation_euler=(.04, .05, w - .1))
            clave(m, s + .21, location=z, rotation_euler=(0, 0, w))
            ritmo(m, "SINE", "EASE_OUT")
            esconde(m, s)
        ms.append(m)
    return ms


def esconde(o, hasta):
    """No se ve hasta el segundo `hasta`."""
    if hasta <= 0:
        return
    for q in [o, *o.children_recursive]:
        clave(q, 0, hide_render=True)
        clave(q, hasta, hide_render=False)


# ── el ordenador grande ────────────────────────────────────────────────
def pantalla_viva(color=(.62, .82, 1, 1), fuerza=2.2):
    m = liso("#101418", .4, nombre="pantalla-viva")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = color, fuerza
    return m


def ordenador(en=(0, 0, 0), gira=0, ancho=.24, abre=None, fuerza=2.2, tapa=-13):
    """Un portátil de cartulina tan grande que encima del teclado cabe una oficina. La pantalla mira a −y. `abre` = (t0, t1, grados al empezar): 90 es cerrado."""
    p, k = vacio("ordenador", en, gira), ancho / .24
    f, alto = .165, .0075
    cu = caja("cuerpo", (.24, f, alto), cartulina(GRIS, .02), (0, 0, 0), r=.0025)
    ho = caja("hondo", (.216, .082, .0004), cartulina("#7E8184", .02), (0, .030, alto - .0002), r=.0001)
    pa = caja("panel", (.076, .046, .0004), cartulina("#BDBFC0", .02), (0, -.050, alto - .0002), r=.0008)
    b = bmesh.new()
    for i in range(5):
        for j in range(14):
            if i == 0 and 3 < j < 10:
                continue
            q = bmesh.ops.create_cube(b, size=1)["verts"]
            bmesh.ops.scale(b, vec=(.0132, .0136, .0022), verts=q)
            bmesh.ops.translate(b, vec=((j - 6.5) * .0152, -.0015 + i * .0157, alto + .0011), verts=q)
    q = bmesh.ops.create_cube(b, size=1)["verts"]
    bmesh.ops.scale(b, vec=(.0132 + .0152 * 5, .0136, .0022), verts=q)
    bmesh.ops.translate(b, vec=(0, -.0015, alto + .0011), verts=q)
    me = D.meshes.new("teclas")
    b.to_mesh(me)
    te = bisel(obj("teclas", me, cartulina(PIZARRA, .02)), .0005, 2)
    ta = vacio("tapa", (0, f / 2 - .002, alto))
    cuelga(ta, caja("tapa", (.24, .0045, .160), cartulina(GRIS, .02), (0, .0022, .0005), r=.002), caja("marco", (.232, .0006, .152), cartulina("#1C1F22", .02), (0, -.0003, .0045), r=.0003), caja("pantalla", (.222, .0004, .141), pantalla_viva(fuerza=fuerza), (0, -.0007, .0105), r=.0001))
    ta.rotation_euler.x = math.radians(tapa)
    if abre:
        t0, t1, g = abre
        for t, a in ((t0, g), (t0 + (t1 - t0) * .8, tapa - 3), (t1, tapa)):
            clave(ta, t, rotation_euler=(math.radians(a), 0, 0))
        ritmo(ta, "SINE", "EASE_IN_OUT")
    cuelga(p, cu, ho, pa, te, ta)
    p.scale = (k,) * 3
    return p


def puesto(en, gira=0, color=NARANJA, late=0):
    """Alguien tecleando en su mesita, con su portátil."""
    p = vacio("puesto", en, gira)
    a = persona("teclea", (0, 0, 0), pie=None, color=color)
    cuelga(p, G.silla(), a, G.mesita(), G.portatil((.0040, 0, .0182), luz=.004))
    f = G.figura(a)
    x, y, z = f.rotation_euler
    for i in range(40):  # teclea: se mece un pelo, cada uno a su aire
        clave(f, i * .13 + late, rotation_euler=(x, y + math.radians(1.7 * (-1) ** i), z))
    ritmo(f, "SINE", "EASE_IN_OUT")
    return p


# ── el reloj ───────────────────────────────────────────────────────────
def reloj(en=(0, 0, 0), radio=.115):
    """Un reloj tumbado del tamaño de una plaza, sin cifras. Devuelve (padre, minutero, horario): cada aguja apunta a +x y gira en z."""
    p, R = vacio("reloj", en), radio / MM
    def esfera():
        q = [(KRAFT, [disco(R, n=140)], -3.4, 0), (HUESO, [disco(R * .955, n=140)], -4.2, -3.4)]
        for i in range(60):
            a, g = 2 * math.pi * i / 60, i % 5 == 0
            l, w = (R * .115, R * .026) if g else (R * .045, R * .009)
            c, s, r0 = math.cos(a), math.sin(a), R * .915
            q.append((TINTA, [[(r * c - v * s, r * s + v * c) for r, v in ((r0 - l, -w / 2), (r0, -w / 2), (r0, w / 2), (r0 - l, w / 2))]], -4.7, -4.2))
        return q
    cuelga(p, obj("esfera", hoja(("esfera", radio), esfera, "suelo")))
    A = []
    for n, l, w, z in (("horario", .60, .050, 5.4), ("minutero", .86, .036, 7.2)):
        v = vacio(n, (0, 0, 0))
        f = [(-R * .14, -R * w), (R * l * .86, -R * w * .72), (R * l, 0), (R * l * .86, R * w * .72), (-R * .14, R * w)]
        cuelga(v, obj("aguja", hoja((n, radio), [(PIZARRA, [f], -z - 1.4, -z)], "suelo")))
        A.append(v)
        cuelga(p, v)
    cuelga(p, obj("eje", G._torno("eje-reloj", [(0, .004), (.0066, .004), (.0070, .0050), (.0070, .0100), (.0060, .0110), (0, .0110)], cartulina(KRAFT), 48)))
    return p, A[1], A[0]


# ── las tijeras ────────────────────────────────────────────────────────
def tijeras(en=(0, 0, 0), largo=.15, color=NARANJA):
    """Unas tijeras de cartulina, de cara a la cámara, con las puntas hacia −x y el origen en el tornillo. Devuelve (padre, hoja de arriba, hoja de abajo): se abren girando las hojas en y, `corta` las cierra."""
    p, os = vacio("tijeras", en), []
    for s in (1, -1):
        def capas(s=s):
            hoja_ = mancha((7, -4.4, 1), (-12, -5.4), (-60, -3.4), (-88, 0, 1), (-60, 1.2), (-10, 5.4), (7, 5, 1))
            mango = junta([tubo((2, 0, 5.2), (22, -7, 4.8), (36, -14, 4.6)), ovalo(54, -21, 22, 16, -14)], 4)
            f = lambda X, Y: np.maximum(np.minimum(hoja_(X, Y), mango(X, Y)), -ovalo(55, -21.3, 14.8, 9.4, -14)(X, Y))
            g = f if s > 0 else (lambda X, Y: f(X, -Y))
            fi = (lambda X, Y: hoja_(X, Y)) if s > 0 else (lambda X, Y: hoja_(X, -Y))
            d = -2.6 if s > 0 else .2
            return [(color, cont(g, (-92, -46, 82, 46), .7, .08), d, d + 2.4)] + ([("#F6F1E6", cont(lambda X, Y: np.maximum(fi(X, Y) + 1.2, X + 14), (-92, -46, 82, 46), .7, .06), d - .5, d)] if s > 0 else [])
        o = obj("hoja", hoja(("tijera", s, color), capas))
        o.scale = (largo / .15,) * 3
        os.append(o)
        cuelga(p, o)
    cuelga(p, obj("tornillo", G._torno("tornillo-tijera", [(0, 0), (.0042, 0), (.0042, .0010), (.0034, .0018), (0, .0020)], cartulina(HUESO), 40), None, (0, -.0028 * largo / .15, 0), (90, 0, 0)))
    return p, os[0], os[1]


def abre_tijeras(ts, *claves):
    """(segundo, grados que se separa cada hoja)."""
    for o, s in zip(ts[1:], (1, -1)):
        for t, g in claves:
            clave(o, t, rotation_euler=(0, math.radians(s * g), 0))
        ritmo(o, "SINE", "EASE_IN_OUT")


# ── la rueda, el balancín ──────────────────────────────────────────────
def rueda(en=(0, 0, 0), radio=.034, ancho=.026):
    """Una rueda de hámster de cartulina en su soporte. Devuelve (padre, lo que gira en y)."""
    p, R, g = vacio("rueda", en), radio / MM, vacio("gira", (0, 0, radio + .006))
    for y in (-ancho / 2, ancho / 2):
        ar = cont(aro(0, 0, R, 1.5), (-R - 3, -R - 3, R + 3, R + 3), .5, .04)
        cuelga(g, obj("aro", hoja(("aro", radio), [(KRAFT, ar, -.7, .7)]), None, (0, y, 0)))
    for i in range(18):
        a = 2 * math.pi * i / 18
        cuelga(g, caja("peldano", (.0042, ancho, .0009), cartulina(TOSTADO), (radio * math.cos(a), 0, radio * math.sin(a)), (0, 90 - math.degrees(a), 0), .0002))
    ra = [tubo((0, 0, 1.6), (R * math.cos(a), R * math.sin(a), 1.2)) for a in [2 * math.pi * k / 6 for k in range(6)]]
    cuelga(g, obj("radios", hoja(("radios", radio), lambda: [(KRAFT, cont(junta(ra + [ovalo(0, 0, 4)], 1), (-R, -R, R, R), .5, .04), -.6, .6)]), None, (0, ancho / 2 + .0012, 0)))
    h = R + 6
    pata = lambda: [(TOSTADO, cont(junta([tubo((0, h, 2.6), (-R * .72, 0, 2.6)), tubo((0, h, 2.6), (R * .72, 0, 2.6)), tubo((-R * .9, 1.6, 1.6), (R * .9, 1.6, 1.6))], 2), (-R - 4, 0, R + 4, h + 6), .5, .05), -.8, .8)]
    cuelga(p, g, obj("soporte", hoja(("soporte", radio), pata), None, (0, ancho / 2 + .0040, 0)))
    return p, g


def balancin(en=(0, 0, 0), largo=.125, alto=.020):
    """Una tabla de cartulina sobre un prisma. Devuelve (padre, tabla): la tabla se inclina girando en y (positivo, baja el lado derecho); lo que se cuelgue de ella va con z = 0 en su cara de arriba."""
    p, L, h = vacio("balancin", en), largo / MM, alto / MM
    cuelga(p, obj("prisma", hoja(("prisma", alto), [(KRAFT, [[(-h * .72, 0), (h * .72, 0), (1.2, h - .4), (-1.2, h - .4)]], -13, 13)])))
    t = vacio("tabla", (0, 0, alto))
    cuelga(t, caja("tabla", (largo, .030, .0022), cartulina(TOSTADO), (0, 0, -.0011), r=.0005))
    cuelga(p, t)
    return p, t


# ── lo que hacen los agentes ───────────────────────────────────────────
def _pagina(semilla, w=74, h=9.2):
    """Una franja de periódico sin una sola letra: columnas de rayitas, fotos y titulares."""
    r, q = random.Random(semilla), [("#EFE6D2", [rect(0, 0, w, h)], -.35, 0)]
    ti = semilla % 9
    if ti == 0:
        q.append((TINTA, [rect(0, 1.6, w * .84, 3.2)], -.4, None))
        q.append(("#8D8071", [rect(0, -2.6, w * .84, .5)], -.4, None))
        return q
    foto = {1: 0, 2: 0, 3: 0, 5: 2, 6: 2, 7: 2}.get(ti)
    for c in range(3):
        x = (c - 1) * w * .29
        if c == foto or (foto == 0 and c == 1):
            q.append((("#8C7A63", "#A48F72", "#6F6454")[ti % 3], [rect(x, 0, w * (.29 if foto == 0 and c == 0 else .255), h)], -.4, None))
            continue
        q.append(("#6B6056", [rect(x - w * .125 + l / 2, h / 2 - 1.1 - 2.3 * i, l, .8) for i in range(4) for l in [w * .25 * (r.uniform(.45, .8) if r.random() < .15 else 1)]], -.4, None))
    return q


def periodico(en=(0, 0, 0), gira=0, largo=.26, t=(0, 1), ancho=.074):
    """Una tira de periódico que se desenrolla hacia −y entre los segundos `t`. Devuelve (padre, rollo)."""
    p, h, R = vacio("periodico", en, gira), .0092, .0090
    n = round(largo / h)
    s0 = .28
    for i in range(n):
        o = obj("franja", hoja(("franja", i % 9 + 9 * (i // 9 % 2)), lambda i=i: _pagina(i % 9 + 9 * (i // 9 % 2)), "suelo"), None, (0, -h * (i + .5), .0002))
        cuelga(p, o)
        u = (i + .4) / n
        if u > s0:
            esconde(o, t[0] + (t[1] - t[0]) * (u - s0) / (1 - s0))
    ro = vacio("rollo", (0, 0, R))
    v = [((.0004 + R * (1 - i / 110)) * math.cos(-i * .36) , (.0004 + R * (1 - i / 110)) * math.sin(-i * .36)) for i in range(100)]
    c = obj("rollo", G._torno("rollo-periodico", [(0, -ancho / 2), (R, -ancho / 2), (R, ancho / 2), (0, ancho / 2)], cartulina("#EFE6D2", .02), 48), None, (0, 0, 0), (0, 90, 0))
    cuelga(ro, c)
    for sx in (-1, 1):
        cu = D.curves.new("espiral", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", .00022
        s = cu.splines.new("POLY")
        s.points.add(len(v) - 1)
        for q, (a, b) in zip(s.points, v):
            q.co = (sx * (ancho / 2 + .0001), a, b, 1)
        cuelga(ro, obj("espiral", cu, cartulina("#8D8071", .02)))
    for i in range(16):  # rayitas impresas por fuera, para que se vea rodar
        a = 2 * math.pi * i / 16
        cuelga(ro, caja("raya", (ancho * (.86 if i % 5 else .5), .0009, .0002), cartulina("#6B6056", .02), (0, R * math.cos(a), R * math.sin(a)), (math.degrees(a) - 90, 0, 0), .00005))
    for q, u in ((t[0], s0), (t[1], 1)):
        clave(ro, q, location=(0, -largo * u, R), rotation_euler=(largo * u / R, 0, 0))
    ritmo(ro, "LINEAR")
    cuelga(p, ro)
    return p, ro


COLORES_FOTO = ("#B98F62", "#6F8A72", "#4C5F78", "#DDC59C", "#8C5B45", "#33504C")


def _cuadro(i, w=29, h=36):
    """Un fotograma de película: tira negra con sus agujeros y una imagen de cartulina."""
    hu = [rect(x, y, 2.6, 2.3)[::-1] for y in (-h / 2 + 2.6, h / 2 - 2.6) for x in [(-1.5 + k) * w / 4 for k in range(4)]]
    a = COLORES_FOTO[i % 6]
    q = [("#1B1B1D", [rect(0, 0, w, h), *hu], -.4, .4), (a, [rect(0, 0, w - 4, h - 11)], -.65, -.4), (a, [rect(0, 0, w - 4, h - 11)], .4, .65)]
    W, H = w - 4, h - 11
    if i % 3 == 0:
        q += [(HUESO, [disco(3.2, W * .2, H * .2, 30)], -.85, -.65), (COLORES_FOTO[(i + 2) % 6], [[(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -H * .2), (W * .15, H * .05), (-W * .2, -H * .22)]], -.85, -.65)]
    elif i % 3 == 1:
        q += [(CREMA, [disco(4.2, 0, 2.4, 36)], -.85, -.65), (CREMA, [[(-7.5, -H / 2), (7.5, -H / 2), (6, -5), (2.6, -2.6), (-2.6, -2.6), (-6, -5)]], -.85, -.65)]
    else:
        q += [(HUESO, [[(-4, -5.4), (6, 0), (-4, 5.4)]], -.85, -.65)]
    return q


def pelicula(camino, dura, corre=.12, n=44, paso=.0296):
    """Una tira de película de pie que avanza por `camino` (puntos x, y). Cada fotograma es una cartulina rígida doblada por su pliegue."""
    P = [Vector((x, y, 0)) for x, y in camino]
    fino = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        fino += [.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in [j / 24 for j in range(24)]]
    fino.append(P[-1])
    L = np.r_[0, np.cumsum([(b - a).length for a, b in zip(fino, fino[1:])])]
    X, Y = np.array([q.x for q in fino]), np.array([q.y for q in fino])
    pon = lambda s: (float(np.interp(s, L, X)), float(np.interp(s, L, Y)))
    N = round(dura * FPS)
    for i in range(n):
        o = obj("cuadro", hoja(("cuadro", i % 6), lambda i=i: _cuadro(i % 6)))
        for f in range(0, N + 2, 2):
            s = paso * i - .5 * paso + corre * f / FPS - corre * dura
            (x0, y0), (x1, y1) = pon(s), pon(s + paso)
            o.location, o.rotation_euler = ((x0 + x1) / 2, (y0 + y1) / 2, .0182), (0, 0, math.atan2(y1 - y0, x1 - x0))
            o.keyframe_insert("location", frame=1 + f)
            o.keyframe_insert("rotation_euler", frame=1 + f)
            o.hide_render = bool(s < 0 or s + paso > L[-1])
            o.keyframe_insert("hide_render", frame=1 + f)
        ritmo(o, "LINEAR")


def _lamina_atril(i, w=78, h=56):
    q = [(HUESO, [rect(0, h / 2, w, h)], -.3, .3)]
    if i % 3 == 0:
        q += [((KRAFT, KRAFT, KRAFT, NARANJA)[k], [rect(-24 + 16 * k, 7 + a / 2, 10, a)], -.8, -.3) for k, a in enumerate((12, 20, 27, 39))]
        q += [(TINTA, [rect(0, 6, 66, .9)], -.7, -.3)]
    elif i % 3 == 1:
        a = lambda g0, g1, r=19: [(-10, 28)] + [(-10 + r * math.cos(math.radians(g0 + (g1 - g0) * j / 24)), 28 + r * math.sin(math.radians(g0 + (g1 - g0) * j / 24))) for j in range(25)]
        q += [(KRAFT, [a(95, 360)], -.8, -.3), (NARANJA, [a(3, 92, 21)], -1.1, -.3)]
        q += [("#6B6056", [rect(25, 40 - 7 * k, 16 - 3 * (k % 2), 2) for k in range(4)], -.35, None)]
    else:
        z = [(-30, 12), (-14, 22), (2, 19), (16, 33), (29, 45)]
        f = junta([tubo(*[(x, y, 1.3) for x, y in z]), *[ovalo(x, y, 2.7) for x, y in z]], .4)
        q += [(NARANJA, cont(f, (-40, 4, 40, 54), .4, .04), -.8, -.3), (TINTA, [rect(0, 6, 66, .9)], -.7, -.3)]
    return q


def atril(en=(0, 0, 0), gira=0, pasa=(.3, .8)):
    """Un caballete con láminas (barras, tarta y línea, sin letras) que pasan hacia atrás por arriba en los segundos `pasa`."""
    p, z = vacio("atril", en, gira), .030
    for a, b in (((-.026, 0, 0), (-.012, .006, .098)), ((.026, 0, 0), (.012, .006, .098)), ((0, .042, 0), (0, .008, .096))):
        cuelga(p, G._palo("pata", a, b, .0014, G._veta("#8A5B3A", "z")))
    cuelga(p, caja("repisa", (.082, .007, .0022), G._veta("#8A5B3A"), (0, -.0010, z - .0024), r=.0004), caja("tabla", (.082, .0016, .060), cartulina(KRAFT), (0, .0038, z), r=.0003))
    for i in range(len(pasa) + 1):
        e = vacio("bisagra", (0, .0022 - .0008 * (len(pasa) - i), z + .0585))
        o = obj("lamina", hoja(("atril", i % 3), lambda i=i: _lamina_atril(i)), None, (0, 0, -.057))
        cuelga(e, o)
        cuelga(p, e)
        if i < len(pasa):
            for u, g in ((0, 0), (.10, -60), (.22, -190), (.32, -310), (.40, -346), (.48, -342)):
                clave(e, pasa[i] + u, rotation_euler=(math.radians(g), 0, 0))
            ritmo(e, "SINE", "EASE_IN_OUT")
    return p


def sobre(en=(0, 0, 0), gira=0, ancho=.020, color=HUESO, de_pie=False):
    """Un sobre de cartulina con su solapa."""
    def capas():
        w, h = 20, 13
        return [(color, [rect(0, 0, w, h)], -.5, 0), (G._mezcla(color, "#000000", .10), [[(-w / 2 + .3, h / 2 - .2), (0, -1.2), (w / 2 - .3, h / 2 - .2)]], -.85, -.5), (NARANJA, [disco(1.7, 0, -.4, 24)], -1.2, -.85)]
    o = obj("sobre", hoja(("sobre", color), capas, "frente" if de_pie else "suelo"), None, en, (0, 0, gira))
    o.scale = (ancho / .020,) * 3
    return o


def tarea(en=(0, 0, 0), gira=0, ancho=.017):
    """Una nota: papel crema con tres rayitas y su casilla."""
    q = [(HUESO, [rect(0, 0, 17, 13)], -.6, 0), ("#6B6056", [rect(1.6, 3.2 - 3.2 * k, 9 - 2 * (k % 2), 1) for k in range(3)], -.65, None), (KRAFT, [rect(-6, 3.2 - 3.2 * k, 1.9, 1.9) for k in range(3)], -.65, None)]
    o = obj("tarea", hoja("tarea", q, "suelo"), None, en, (0, 0, gira))
    o.scale = (ancho / .017,) * 3
    return o


def paquete(en=(0, 0, 0), lado=.013):
    p = vacio("paquete", en)
    return cuelga(p, caja("caja", (lado, lado * .8, lado * .72), cartulina(KRAFT), r=.0004), caja("cinta", (lado * .16, lado * .815, lado * .73), cartulina(HUESO), r=.0002), caja("cinta", (lado * 1.012, lado * .13, lado * .73), cartulina(HUESO), r=.0002))


def mostrador(en=(0, 0, 0)):
    """Un puesto de cartón: mostrador, dos postes y un toldo de tiras crema y kraft."""
    p = vacio("mostrador", en)
    cuelga(p, caja("cuerpo", (.080, .020, .024), cartulina(TOSTADO), r=.0004), caja("tablero", (.088, .026, .0018), cartulina(KRAFT), (0, 0, .024), r=.0004))
    for x in (-.041, .041):
        cuelga(p, G._palo("poste", (x, .008, .0258), (x, .008, .086), .0011, G._veta("#8A5B3A", "z")))
    n, w = 9, .100 / 9
    for i in range(n):
        x = (i - (n - 1) / 2) * w
        c = (HUESO, KRAFT)[i % 2]
        l = obj("tira", hoja(("tira", c), lambda c=c: [(c, cont(junta([losa(0, 20, 11.1, 32, .2), ovalo(0, 4.6, 5.5, 4.2)], .1), (-7, -2, 7, 38), .3, .03), -.35, .35)]), None, (x, -.020, .070), (-52, 0, 0))
        cuelga(p, l)
    return p
