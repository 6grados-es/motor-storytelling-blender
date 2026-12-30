"""Las escenas de «cuatro modelos, cuatro personas», en papel recortado. Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

El naranja es lo que se gasta: los tokens, el fuego y la ropa de cada modelo, que lleva más cuanto más sabe. Los personajes y sus cosas están en piezas/v003_modelos.py.
"""
import math

from taller import *
from piezas import gente_papel as G
from piezas import v003_modelos as M
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, Pieza, _canto, _hecha, aro, cartulina, contornos, cuelga, figura, levanta, losa, mancha, multitud, ovalo, persona, plato_papel, quita, trota, tubo, vacio
from piezas.v003_modelos import NARANJA, NOCHE, birrete, cosa, lamina_hueca, modelo, montones, token

rad = math.radians


def esconde(o, t):
    """No se ve hasta el segundo `t`."""
    for q in [o, *o.children_recursive]:
        clave(q, 0, hide_render=True)
        clave(q, t, hide_render=False)
        for w in curvas(q.animation_data.action):
            if w.data_path == "hide_render":
                for k in w.keyframe_points:
                    k.interpolation = "CONSTANT"


def tarjeta(n, formas, color, en=(0, 0, 0), gira=(0, 0, 0), k=.001, grueso=.8, caja_=(-60, -60, 60, 60)):
    """Un recorte cualquiera de cartulina, dibujado con las formas de gente_papel (en milímetros), de pie y mirando a −y."""
    def hace():
        return Pieza().lamina([c.tolist() for c in contornos(G.junta(formas, .1) if len(formas) > 1 else formas[0], caja_, .5, .05)], -grueso / 2, grueso / 2, cartulina(color, .04), _canto(color), fino=9).malla(n, k)
    return obj(n, _hecha(("tarjeta", n, color, k, grueso), hace), None, en, gira)


# ── los cinco arranques ────────────────────────────────────────────────
def puerta(c):
    """Un portón enorme de cartón se abre solo: dentro arde una luz naranja y esperan cuatro siluetas. Tú, delante, pequeño."""
    plato_papel(hacia=(0, -.05, .04), luz=.30)
    mu, h, a = cartulina("#3B342F", .02), .100, .064
    caja("izq", (.30, .010, .34), mu, (-a / 2 - .15, 0, 0), r=.0006)
    caja("der", (.30, .010, .34), mu, (a / 2 + .15, 0, 0), r=.0006)
    caja("dintel", (a, .010, .24), mu, (0, 0, h), r=.0006)
    for x, w, z, y in ((-a / 2 - .003, .006, h + .006, 0), (a / 2 + .003, .006, h + .006, 0)):
        caja("jamba", (w, .003, z), cartulina(TOSTADO), (x, -.0065, y), r=.0004)
    caja("cornisa", (a + .020, .006, .006), cartulina(TOSTADO), (0, -.0075, h + .001), r=.0005)
    for s in (-1, 1):
        g = vacio("gozne", (s * a / 2, -.004, 0))
        cuelga(g, caja("hoja", (a / 2 - .0006, .0022, h - .001), cartulina(KRAFT), (-s * a / 4, 0, .0005), r=.0004),
               *[caja("panel", (a / 2 - .010, .0012, z1), cartulina(TOSTADO), (-s * a / 4, -.0014, z0), r=.0004) for z0, z1 in ((.008, .036), (.050, .042))], obj("pomo", G._torno("pomo", [(0, 0), (.0016, .0004), (.0018, .0016), (0, .0026)], G.metal(), 20), None, (-s * (a / 2 - .0045), -.002, .047), (90, 0, 0)))
        for t, q in ((0, 24), (.10, 30), (.62, 104), (.80, 98), (c.dura + .1, 101)):
            clave(g, t, rotation_euler=(0, 0, rad(s * q)))
        ritmo(g, "SINE", "EASE_IN_OUT")
    m = liso("#D86A08", .9, nombre="fulgor")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FF8400"), .95
    caja("fondo", (.34, .002, .26), m, (0, .150, 0), r=0)
    for n, x, y, al in (("haiku", -.0215, .030, .040), ("sonnet", -.0085, .040, .049), ("opus", .0065, .048, .056), ("fable", .0225, .056, .066)):
        modelo(n, (x, y, 0), 0, al)
    foco((0, .135, .085), (0, -.16, 0), 3.6, .05, 2000, nombre="dentro")
    persona("mochila", (-.010, -.090, 0), 170, alto=.030)
    rodada(c, (.020, -.40, .040), (0, 0, .076), 50, 7, (0, -.02, .04), empuje=.17, lado=-.018)


def _arde(m, U, fino=.9):
    """Añade a una cartulina el fuego: por encima de la altura U ya no hay papel; justo debajo, una brasa, y luego el tostado."""
    if "arde" in m:
        return
    m["arde"] = 1
    t = m.node_tree
    N, L, b = t.nodes, t.links, t.nodes["Principled BSDF"]
    co, se, r, r2 = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
    L.new(co.outputs["Object"], se.inputs[0])
    for q, e, d in ((r, 38, 2), (r2, 260, 4)):
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = e, d
        L.new(co.outputs["Object"], q.inputs["Vector"])

    def mt(op, a, z):
        q = N.new("ShaderNodeMath")
        q.operation = op
        for i, x in enumerate((a, z)):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                L.new(x, q.inputs[i])
        return q.outputs[0]

    def pasa(x, a, z, a2, z2):
        q = N.new("ShaderNodeMapRange")
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, z, a2, z2)):
            q.inputs[k].default_value = v
        L.new(x, q.inputs["Value"])
        return q.outputs[0]
    u = N.new("ShaderNodeValue")
    for s, v in U:
        u.outputs[0].default_value = v
        u.outputs[0].keyframe_insert("default_value", frame=1 + s * FPS)
    z = mt("ADD", mt("ADD", se.outputs["Z"], mt("MULTIPLY", se.outputs["X"], .28)), mt("ADD", mt("MULTIPLY", mt("SUBTRACT", r.outputs[0], .5), .046), mt("MULTIPLY", mt("SUBTRACT", r2.outputs[0], .5), .006)))
    d = mt("SUBTRACT", u.outputs[0], z)  # cuánto le falta al fuego para llegar: negativo, ya se ha quemado
    viejo = b.inputs["Base Color"].links[0].from_socket
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L.new(pasa(d, .0022, .0150, 0, 1), mx.inputs["Factor"])
    mx.inputs[6].default_value = rgb("#0B0705")
    L.new(viejo, mx.inputs[7])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = rgb("#FF7C0A")
    L.new(pasa(d, .0002, .0026, 9, 0), b.inputs["Emission Strength"])
    L.new(mt("GREATER_THAN", d, 0), b.inputs["Alpha"])


def quema(c):
    """Un cartón con doce tokens de papel se consume de arriba abajo: la brasa se los va comiendo y suben pavesas."""
    plato_papel(hacia=(0, 0, .05), luz=.42)
    U = ((0, .101), (c.dura, .012))
    z = lambda t: U[0][1] + (U[1][1] - U[0][1]) * t / c.dura
    cr, ho, na, nc = [cartulina(q, .031) for q in (CREMA, "#D9C39A", "#D65404", "#E9780E")]
    for m in (cr, ho, na, nc):
        _arde(m, U)
    q = Pieza()
    disco = lambda x, y, R, n=44: [(x + R * math.cos(2 * math.pi * i / n), y + R * math.sin(2 * math.pi * i / n)) for i in range(n)]
    q.lamina([[(x, y + 57) for x, y in redondo(74, 114, 5, 8)]], -.5, .5, cr, cr, bisel=.15, fino=5)
    for f in range(4):
        for k in range(3):
            x, y = (k - 1) * 21.5, 19 + 25.4 * f
            q.lamina([disco(x, y, 9.3)], -1.7, -.5, na, na, bisel=.2, espalda=False)
            q.lamina([disco(x, y, 7.5), disco(x, y, 5.9)[::-1]], -2.1, -1.7, nc, nc, bisel=.1, espalda=False)
            q.lamina([disco(x, y, 2.6)], -2.1, -1.7, nc, nc, bisel=.1, espalda=False)
    o = obj("carton", q.malla("carton", .001, lambda v: G._abarquilla(v, .0022)), None, (0, 0, .0005), (-4, 0, 9))
    caja("peana", (.050, .016, .006), cartulina(KRAFT), (0, 0, 0), (0, 0, 9), r=.0006)
    modelo("usuario", (.0385, -.034, 0), -20, .033)
    lu = foco((0, -.030, .1), (0, 0, .04), .15, .05, 2100, nombre="lumbre")
    r = random.Random(4)
    for k in range(0, round(c.dura * FPS) + 2, 2):
        t = k / FPS
        lu.location = (0, -.030, z(t) + .012)
        lu.keyframe_insert("location", frame=1 + k)
        lu.data.energy = r.uniform(.06, .13)
        lu.data.keyframe_insert("energy", frame=1 + k)
    br = liso("#FF7A20", .8, nombre="pavesa")
    p = br.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = rgb("#FF6A12"), 9
    ce = cartulina("#17120F", .02)
    for i in range(70):  # pavesas y ceniza que suben
        t0, x = r.uniform(-.7, c.dura), r.uniform(-.034, .034)
        o = caja("pavesa", (r.uniform(.0004, .0011), .0001, r.uniform(.0004, .0012)), br if i % 5 < 3 else ce, r=.00001)
        zz, v, f = z(max(0, t0)) - .2 * x, r.uniform(.05, .11), r.uniform(0, 6)
        for k in range(5):
            s = .22 * k
            clave(o, t0 + s, location=(x + .008 * math.sin(f + 5 * s), -.003 - .02 * s, zz + v * s), rotation_euler=(f + 6 * s, 4 * s, 3 * s))
        clave(o, 0, hide_render=t0 > 0) if t0 > 0 else None
        clave(o, max(0, t0), hide_render=False)
        clave(o, t0 + .88, hide_render=True)
    rodada(c, (.045, -.340, .058), (.004, 0, .066), 58, 6, (0, 0, .05), empuje=.10, lado=-.04)


def tunel(c):
    """La cámara atraviesa a los cuatro: cada hoja es una persona recortada y dentro hay otra más pequeña."""
    ambiente(fuerza=.05)
    Q = (("fable", 0, .150, NOCHE, 57), ("opus", .095, .140, "#D85A06", 60), ("sonnet", .190, .134, CREMA, 57), ("haiku", .285, .128, "#3A2C24", 48))
    for i, (n, y, al, co, ce) in enumerate(Q):
        o = lamina_hueca(n, (0, y, 0), al, co, centro=ce, ancho=300, arriba=340, abajo=210)
        clave(o, 0, rotation_euler=(0, rad((-1) ** i * 1.6), 0))
        clave(o, c.dura, rotation_euler=(0, rad((-1) ** i * -1.6), 0))
        for s in (-1, 1):  # entre hoja y hoja entra la luz por los lados: el canto y el hueco se dibujan
            foco((s * .13, y - .052, .11), (s * .02, y, .0), (.9, .9, .75, .9)[i], .06, 4600, nombre="entre")
    m = liso("#D86A08", .9, nombre="final")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FF8A08"), 1.0
    caja("final", (.6, .002, .8), m, (0, .40, -.4), r=0)
    foco((-.16, -.22, .16), (0, 0, 0), 3.0, .08, 4600, nombre="cara")
    N = round(c.dura * FPS)
    k = camara((0, -.33, .004), (0, .3, 0), 34, 16, (0, 0, 0))
    for n in range(N + 1):
        u = n / N
        y = -.330 + .455 * (.35 * u + .65 * u * u)
        k.location = (.004 * math.sin(2.2 * u), y, .004 - .006 * u)
        k.rotation_euler = (rad(98), rad(-3 + 6 * u), 0)
        k.data.dof.focus_distance = max(.055, .10 - y if y < -.05 else .285 - y)
        k.keyframe_insert("location", frame=1 + n)
        k.keyframe_insert("rotation_euler", frame=1 + n)
        k.data.dof.keyframe_insert("focus_distance", frame=1 + n)
    ritmo(k, "LINEAR")


def _barranco(x, lado, semilla):
    """Un acantilado de hojas de cartón apiladas."""
    r, z = random.Random(semilla), 0
    for i in range(30):
        h = r.uniform(.0016, .0052)
        w = .17 + r.uniform(-.006, .006) + .012 * math.sin(i * .5 + semilla)
        caja("capa", (w, .12 + r.uniform(-.008, .008), h), cartulina((KRAFT, "#A67F55", TOSTADO, "#8F6B47", KRAFT, "#C9A678")[r.randrange(6)], .06), (x + lado * w / 2, r.uniform(-.004, .004), -z - h), (0, 0, r.uniform(-1.2, 1.2)), .0004)
        z += h


def brinco(c):
    """Saltas de un barranco de cartón al otro; en el otro lado se levantan cuatro a recibirte."""
    plato_papel(hacia=(.03, 0, .02), luz=.9)
    D.objects["mesa"].location.z = -.35
    _barranco(-.046, -1, 1)
    _barranco(.040, 1, 6)
    p = vacio("salta")
    f = modelo("salto", (0, 0, 0), 0, .046, pie=None)
    cuelga(p, f)
    f.location.z = -.0165
    T = c.dura + .10
    for n in range(0, round(c.dura * FPS) + 2):
        t = n / FPS
        u = min(1, (t + .30) / (T + .30))
        x, z = -.074 + .134 * u, .0165 + .176 * u * (1 - u)
        b = 0 if u < 1 else -.0045 * math.exp(-9 * (t - T)) * math.sin(22 * (t - T))
        p.location = (x, -.012, z + b)
        p.rotation_euler = (0, rad(-15 + 27 * u if u < 1 else 12 * math.exp(-10 * (t - T))), 0)
        p.keyframe_insert("location", frame=1 + n)
        p.keyframe_insert("rotation_euler", frame=1 + n)
    ritmo(p, "LINEAR")
    for i, (n, x, y, al) in enumerate((("haiku", .083, .012, .034), ("sonnet", .098, .024, .042), ("opus", .115, .018, .047), ("fable", .134, .030, .055))):
        levanta(modelo(n, (x, y, 0), -8, al), .34 + .16 * i, .50)
    foco((.30, .30, .16), (.03, 0, .02), 5, .06, 3000, nombre="contraluz")
    recorrido(c, (0, (-.020, -.310, .046), (-.028, 0, .042), (-.03, -.01, .03)), (c.dura + .1, (.082, -.400, .046), (.084, 0, .040), (.08, 0, .03)), lente=50, f=7)


def _chistera(en, k=1.0):
    ne, r, h = cartulina("#1B1816", .02, brillo=.7), .021 * k, .036 * k
    p = vacio("chistera", en)
    pf = [(0, .001), (r * .92, .001), (r * .90, h * .5), (r * 1.02, h), (r * 1.55, h + .0012), (r * 1.62, h + .0004), (r * 1.55, h - .0002), (r * 1.06, h - .0014), (r * .96, h * .5), (r, 0), (0, 0)]
    ci = [(r * 1.00, h - .0090 * k), (r * 1.055, h - .0022 * k), (r * 1.075, h - .0022 * k), (r * 1.02, h - .0090 * k)]
    return cuelga(p, obj("copa", G._torno("chistera", pf, ne, 72)), obj("cinta", G._torno("cinta", ci, cartulina(NARANJA), 72)))


def truco(c):
    """El truco: de la montaña de tokens sale un chorro que vuela por el aire y se mete en la chistera."""
    plato_papel(hacia=(0, 0, .04), luz=1.0)
    H = Vector((.030, .004, 0))
    _chistera(H, 1.05)
    r, n = random.Random(8), 210
    pila = []
    for i in range(n):  # la montaña: de fuera a dentro y de abajo arriba
        z = .034 * (1 - (r.random() ** .5))
        R = (.040 - z * 1.0) * math.sqrt(r.random())
        a = r.uniform(0, 6.283)
        pila.append((-.033 + R * math.cos(a), .006 + .9 * R * math.sin(a), z))
    pila.sort(key=lambda q: -q[2] + r.uniform(-.004, .004))
    vuela = 150
    for i, (x, y, z) in enumerate(pila):
        o = token((x, y, z), (r.uniform(-24, 24), r.uniform(-24, 24), r.uniform(0, 360)))
        if i >= vuela:
            continue
        t0, d = -.62 + (c.dura + .40) * i / vuela, r.uniform(.56, .70)
        A, B = Vector((x, y, z)), H + Vector((r.uniform(-.009, .009), r.uniform(-.009, .009), .030))
        q0, g = Vector(o.rotation_euler), [r.uniform(-7, 7) for _ in range(3)]
        al, dx, dy = .080 + r.uniform(-.006, .008), r.uniform(-.004, .004), r.uniform(-.006, .006)
        for k in range(11):
            u = k / 10
            e = u * u * (3 - 2 * u) * .6 + u * .4
            v = A.lerp(B, e)
            v.z += 4 * al * e * (1 - e) * .82
            v += Vector((dx, dy, 0)) * math.sin(math.pi * u)
            clave(o, t0 + d * u, location=v, rotation_euler=[q0[j] + g[j] * u for j in range(3)])
        clave(o, max(0, t0), hide_render=False)
        clave(o, t0 + d, hide_render=True)
        ritmo(o, "LINEAR")
    v = vacio("varita", (.016, -.046, .0022), 14)
    cuelga(v, G._palo("varita", (-.026, 0, 0), (.026, 0, 0), .0017, cartulina("#1B1816", .02)), G._palo("punta", (.022, 0, 0), (.0285, 0, 0), .0019, cartulina(HUESO, .02)))
    foco((.18, .24, .14), (0, 0, .05), 3.0, .07, 4200, nombre="contraluz")
    rodada(c, (.030, -.385, .110), (.000, 0, .058), 54, 6, (0, 0, .03), empuje=.12, lado=-.035)


# ── el cuerpo ──────────────────────────────────────────────────────────
def cuatro(c):
    """Un libro abierto del que se levantan los cuatro modelos, de menor a mayor, con un sol de papel detrás."""
    plato_papel(hacia=(0, 0, .03))
    pag, ta = cartulina(HUESO, .03), cartulina(NARANJA, .03)
    for s in (-1, 1):
        caja("tapa", (.082, .088, .0012), ta, (s * .0415, 0, 0), r=.0004)
        for i in range(6):
            caja("hojas", (.078 - .0006 * i, .083, .0008), pag, (s * .0395, 0, .0012 + .0008 * i), (0, 0, s * .12 * i), r=.0002)
    z = .0060
    so = vacio("sol", (0, .026, z))
    f = [G.corta(ovalo(0, 0, 25), lambda X, Y: -Y)] + [mancha(*[(R * math.cos(a), R * math.sin(a), 1) for R, a in ((28, m - .045), (52, m - .085), (52, m + .085), (28, m + .045))]) for m in [math.pi * (i + .5) / 11 for i in range(11)]]
    disco = tarjeta("sol", f[:1], NARANJA)
    rayos = [tarjeta(f"rayo{i}", [q], TOSTADO, (0, .001, 0)) for i, q in enumerate(f[1:])]
    cuelga(so, disco, *rayos)
    for t, g in ((-.25, -88), (.22, 6), (.36, -3), (.5, 0), (c.dura, 1.5)):
        clave(so, t, rotation_euler=(rad(g), 0, 0))
    ritmo(so, "SINE", "EASE_IN_OUT")
    for i, (n, x, y, al) in enumerate((("haiku", -.0405, -.014, .034), ("sonnet", -.0150, -.006, .042), ("opus", .0125, -.010, .048), ("fable", .0425, -.004, .056))):
        levanta(modelo(n, (x, y, z), 5 - 4 * i, al), -.20 + .15 * i, .52)
    rodada(c, (.030, -.420, .105), (0, 0, .034), 60, 7, (0, -.01, .03), empuje=.12, lado=-.035)


def haiku(c):
    """El chaval cruza la mesa en monopatín, sube la rampa y salta por encima de una pila de tareas."""
    plato_papel(hacia=(0, 0, .03))
    te = c.en("ejecuta") - .12
    x0, xr, xs = -.170, -.012, .070
    q = Pieza().lamina([[(-26, 0), (26, 0), (26, 13), (22, 13)]], -13, 13, cartulina(KRAFT), _canto(KRAFT), bisel=.3)
    obj("rampa", q.malla("rampa", .001), None, (xr - .026, 0, 0))
    r, z = random.Random(3), 0
    for i in range(9):
        h = r.uniform(.0014, .0024)
        caja("tarea", (.026 + r.uniform(-.002, .002), .030, h), cartulina((HUESO, CREMA, TOSTADO)[i % 3], .05), (.034 + r.uniform(-.001, .001), 0, z), (0, 0, r.uniform(-7, 7)), .0003)
        z += h
    p = vacio("patina")
    g = modelo("haiku", (.0010, 0, 0), 0, .050, pie=None)
    cuelga(p, g)
    v = (xr - x0) / te
    for n in range(round(c.dura * FPS) + 2):
        t = n / FPS
        x = x0 + v * t
        if x < xr - .052:
            z, a = 0, 0
        elif x < xr:
            z, a = .013 * min(1, (x - xr + .052) / .048), -14
        else:
            u = (x - xr) / (xs - xr)
            z, a = (.013 * (1 - u) + .118 * u * (1 - u), -14 + 26 * u) if u < 1 else (0, 0)
        p.location, p.rotation_euler = (x, 0, z + .0003 * (n % 3 == 0 and z == 0)), (0, rad(a), 0)
        p.keyframe_insert("location", frame=1 + n)
        p.keyframe_insert("rotation_euler", frame=1 + n)
    ritmo(p, "LINEAR")
    for i, (x, y) in enumerate(((-.21, .10), (-.15, .13), (-.09, .11), (-.03, .14), (.04, .12), (.10, .13), (.16, .11))):
        persona((i * 5 + 1) % 18, (x, y, 0), 0)
    k = camara((x0 + .024, -.225, .022), (x0 + .014, 0, .036), 52, 4.5, (x0 + .014, 0, .03))
    clave(k, 0, location=(x0 + .024, -.225, .022))
    clave(k, c.dura, location=(x0 + v * c.dura + .002, -.262, .026))
    ritmo(k, "LINEAR")


def sonnet(c):
    """La estudiante delante de su universidad; al graduarse, todos los birretes vuelan."""
    plato_papel(hacia=(0, .01, .05))
    pi = cartulina(CREMA, .05)
    for i, (w, z) in enumerate(((.150, 0), (.142, .004), (.134, .008))):
        caja("escalon", (w, .050 - .008 * i, .004), cartulina(TOSTADO), (0, .100 + .004 * i, z), r=.0004)
    for i in range(6):
        x = -.055 + .022 * i
        obj("columna", G._torno("columna", [(0, 0), (.0052, 0), (.0052, .002), (.0040, .003), (.0036, .060), (.0050, .062), (.0050, .065), (0, .065)], pi, 28), None, (x, .098, .012))
    caja("arquitrabe", (.130, .020, .008), pi, (0, .100, .077), r=.0004)
    tarjeta("fronton", [mancha((-68, 0, 1), (68, 0, 1), (0, 27, 1))], TOSTADO, (0, .092, .085), grueso=6, caja_=(-72, -4, 72, 32))
    caja("pared", (.120, .004, .066), cartulina("#4A3F37"), (0, .118, .012), r=.0004)
    t = max(.4, c.en("se") - .34)
    a = modelo("sonnet_sin", (0, 0, 0), -4, .056)
    trota(a, 0, .60, (0, -.012), .30, .003)
    b = birrete((.0004, -.012, .0525), .0150)
    for q, z in ((0, .0525), (.30, .0555), (t, .0525)):
        clave(b, q, location=(.0004, -.013, z))
    r = random.Random(11)
    F = [(b, .0004, -.013, .0525, t)]
    for i in range(16):
        x, y = r.uniform(-.055, .055), r.uniform(-.030, .050)
        o = birrete((x, y, -.03), .0125)
        esconde(o, t + .02)
        F.append((o, x, y, r.uniform(.006, .022), t + r.uniform(0, .16)))
    for o, x, y, z, t0 in F:
        vz, vx, vy, g = r.uniform(.12, .17), r.uniform(-.02, .02), r.uniform(-.02, .02), [r.uniform(-4, 4) for _ in range(3)]
        for k in range(0, 34, 2):
            s = k / FPS
            clave(o, t0 + s, location=(x + vx * s, y + vy * s, z + vz * s - .11 * s * s), rotation_euler=[q * s for q in g])
    foco((.24, .02, .20), (0, 0, .08), 3, .07, 4200, nombre="contraluz")
    rodada(c, (.026, -.270, .026), (0, 0, .060), 48, 5, (0, -.012, .05), empuje=.10, lado=-.030)


def opus(c):
    """El que ya trabaja hace malabares con todas sus herramientas a la vez."""
    plato_papel(hacia=(0, 0, .04))
    modelo("opus_arriba", (0, 0, 0), 0, .056)
    C, W, H = Vector((0, -.004, .046)), .0182, .040
    N = ("llave", "bombilla", "martillo", "rueda", "lapiz")
    T = 1.30
    for i, n in enumerate(N):
        o = cosa(n, alto=.0165)
        en = 0 if i < 3 else c.en("entonces", si_no=.6) - .10 + .24 * (i - 3)
        for k in range(0, round(c.dura * FPS) + 3, 2):
            t = k / FPS
            u = (t / T + i / len(N)) % 1
            if u < .72:  # por arriba, de la mano izquierda a la derecha
                w = u / .72
                v = C + Vector((-W + 2 * W * w, 0, H * 4 * w * (1 - w) * .92))
            else:  # por abajo, de mano a mano
                w = (u - .72) / .28
                v = C + Vector((W - 2 * W * w, -.003, -.006 * math.sin(math.pi * w)))
            clave(o, t, location=v, rotation_euler=(0, rad(20 * math.sin(2 * math.pi * u) + (360 * u if i % 2 else 0)), 0))
        ritmo(o, "LINEAR")
        for w in curvas(o.animation_data.action):  # que la vuelta no se deshaga de golpe
            if w.data_path == "rotation_euler":
                for a, b in zip(w.keyframe_points, list(w.keyframe_points)[1:]):
                    if abs(b.co.y - a.co.y) > 3:
                        a.interpolation = "CONSTANT"
        if en > .05:
            esconde(o, en)
    foco((.20, .22, .14), (0, 0, .05), 3.4, .06, 3400, nombre="contraluz")
    rodada(c, (-.034, -.245, .036), (0, 0, .0505), 52, 6, (0, 0, .045), empuje=.12, lado=.045)


def fable(c):
    """La cámara sube por una túnica que no se acaba: el experto es un gigante y tú le llegas al dobladillo."""
    plato_papel(hacia=(0, 0, .14), luz=.95)
    f = modelo("fable", (.004, .030, 0), 0, .240)
    o = figura(f)
    for t, g in ((0, -1.6), (c.dura, .8)):
        clave(o, t, rotation_euler=(rad(g), 0, 0))
    persona("mochila", (-.028, -.050, 0), 168)
    for i, (q, x, y) in enumerate((("nina", .050, -.030), ("gorra", .072, -.006), ("bolso", -.074, -.012), ("cruzados", -.060, .010))):
        persona(q, (x, y, 0), 180)
    foco((-.22, -.36, .30), (0, .03, .20), 1.9, .10, 4800, nombre="rostro")
    foco((.30, .30, .34), (0, .03, .18), 4.5, .08, 4200, nombre="contraluz")
    t = .95
    recorrido(c, (0, (-.024, -.180, .020), (-.010, 0, .022), (-.02, -.05, .03)), (t, (.010, -.500, .040), (0, .02, .160), (0, .03, .20)), (c.dura + .4, (.016, -.525, .042), (0, .02, .163), (0, .03, .20)), lente=38, f=8)


def alto(c):
    """Los cuatro sobre columnas de papel que crecen: cuanto más sabe, más arriba llega."""
    plato_papel(hacia=(0, 0, .05))
    for i, (n, h) in enumerate((("haiku", .012), ("sonnet", .030), ("opus", .052), ("fable", .078))):
        x = -.0435 + .029 * i
        p = vacio("sube", (x, .004 * i, 0))
        cuelga(p, caja("columna", (.0235, .022, .10), cartulina((TOSTADO, "#CFAE7E", KRAFT, NARANJA)[i]), (0, 0, -.10), r=.0005), modelo(n, (0, 0, 0), 4 - 3 * i, .031))
        for t, u in ((-.15 + .10 * i, .22), (.42 + .13 * i, 1.05), (.58 + .13 * i, .985), (.72 + .13 * i, 1), (c.dura + .5, 1.01)):
            clave(p, t, location=(x, .004 * i, h * u))
        ritmo(p, "SINE", "EASE_IN_OUT")
    rodada(c, (.075, -.360, .018), (.002, 0, .060), 50, 7, (0, 0, .05), empuje=.10, lado=-.030, sube=.012)


def torres(c):
    """De la torrecita de tokens del chaval a la del sabio, que no para de crecer y se sale por arriba."""
    plato_papel(hacia=(.03, 0, .04))
    X = (-.075, -.032, .016, .070)
    for i, (n, x, k) in enumerate(zip(("haiku", "sonnet", "opus", "fable"), X, (3, 9, 26, 0))):
        modelo(n, (x - .0085, .010, 0), 0, .034 + .005 * i)
        if k:
            montones((x + .0125, -.004), k, .0062, t=-.3 + .12 * i, cada=.035, semilla=i)
    for j, (dx, dy, k, t) in enumerate(((.0135, -.006, 74, .10), (.0275, .001, 52, .22), (.0205, -.0190, 38, .34))):
        montones((X[3] + dx, dy), k, .0062, t=t, cada=(c.dura - t - .10) / k, semilla=9 + j)
    m = lambda t, x, y, zc, za: (t, (x + .016, y, zc), (x, 0, za), (x, 0, za))
    recorrido(c, m(0, -.060, -.205, .034, .026), m(.55, -.012, -.235, .036, .032), m(1.25, .078, -.285, .034, .050), m(c.dura + .1, .082, -.330, .030, .066), lente=50, f=6)


def slides(c):
    """Tres láminas colgadas de un hilo se despliegan una tras otra, y el que ya trabaja las señala."""
    plato_papel(hacia=(0, 0, .06))
    w, h = 62, 36
    for i in range(3):
        z = .134 - .0415 * i
        g = vacio("lamina", (.004, .012, z))
        o = tarjeta("hoja-blanca", [losa(0, -h / 2, w, h, 1.6)], HUESO, caja_=(-34, -40, 34, 4))
        d = []
        if i == 0:
            for j, a in enumerate((9, 15, 21, 27)):
                d.append(tarjeta(f"barra{j}", [losa(-18 + 12 * j, -h + 4 + a / 2, 8, a, .6)], NARANJA if j == 3 else (TOSTADO, "#CFAE7E", KRAFT)[j], (0, -.0009, 0), caja_=(-34, -40, 34, 4)))
        elif i == 1:
            cu = lambda a, b: mancha(*[(-13 + 13 * math.cos(q), -18 + 13 * math.sin(q), 1) for q in [a + (b - a) * k / 26 for k in range(27)]], (-13, -18, 1))
            d = [tarjeta("queso", [cu(0, 4.1)], KRAFT, (0, -.0009, 0), caja_=(-34, -40, 34, 4)), tarjeta("trozo", [cu(4.2, 6.2)], NARANJA, (.0012, -.0012, -.0008), caja_=(-34, -40, 34, 4)),
                 *[tarjeta(f"raya{j}", [losa(16, -10 - 8 * j, l, 2.6, 1.2)], TOSTADO, (0, -.0009, 0), caja_=(-34, -40, 34, 4)) for j, l in enumerate((20, 20, 20))]]
        else:
            d = [tarjeta(f"nodo{j}", [ovalo(-19 + 19 * j, -18, 6.2)], (TOSTADO, KRAFT, NARANJA)[j], (0, -.0010, 0), caja_=(-34, -40, 34, 4)) for j in range(3)] + [tarjeta("flechas", [losa(-9.5, -18, 8, 1.6, .5), losa(9.5, -18, 8, 1.6, .5)], TINTA, (0, -.0008, 0), caja_=(-34, -40, 34, 4))]
        cuelga(g, o, *d)
        t = -.22 + .36 * i
        for u, a in ((0, 86), (.20, -20), (.36, 9), (.52, -4), (.70, 0), (1.9, 1.5)):
            clave(g, t + u, rotation_euler=(rad(a), 0, 0))
        ritmo(g, "SINE", "EASE_IN_OUT")
    for s in (-1, 1):
        G.hilo([(.004 + s * .027, .0125, .30), (.004 + s * .027, .0125, .015)], .0004, "#C8AE82", 0)
    modelo("opus_arriba", (-.026, -.026, 0), 12, .044)
    G._palo("puntero", (-.0140, -.027, .0350), (.010, -.004, .068), .0006, cartulina(KRAFT))
    rodada(c, (.050, -.385, .050), (.001, 0, .078), 52, 8, (0, 0, .06), empuje=.09, lado=-.030)


def calendario(c):
    """Un calendario de ventanitas: la estudiante lo mira y se van abriendo los días que hay que recordar."""
    plato_papel(hacia=(0, 0, .05))
    W, H = 86, 100
    b = vacio("calendario", (.006, .012, 0), 14)
    cuelga(b, tarjeta("cal", [losa(0, H / 2, W, H, 2.5)], HUESO, grueso=2.4, caja_=(-48, -2, 48, 106)), tarjeta("cabecera", [losa(0, H - 8.5, W - 6, 11, 1.2)], NARANJA, (0, -.0016, 0), caja_=(-48, 80, 48, 106)))
    for x in (-24, 24):
        cuelga(b, obj("anilla", G._torno("anilla", [(.0030 + .0006 * math.cos(q), .0006 * math.sin(q)) for q in [2 * math.pi * i / 10 for i in range(11)]], G.metal("#8F9397"), 28), None, (x * .001, 0, H * .001 - .001), (0, 90, 0)))
    t0, t1 = max(.25, c.en("calendario") - .06), c.en("recordatorios")
    q = {(1, 1): t0, (3, 2): t1 - .22, (4, 0): t1 - .02, (2, 3): t1 + .16, (0, 3): t1 + .32, (3, 4): t1 + .46}
    for f in range(5):
        for k in range(5):
            x, z = -32 + 16 * k, 74 - 15.4 * f
            cuelga(b, tarjeta("dentro", [losa(0, 0, 12.4, 12, .8)], NARANJA if (k, f) in q else "#D3BC93", (x * .001, -.0014, z * .001), grueso=.4, caja_=(-8, -8, 8, 8)))
            g = vacio("ventana", ((x - 6.4) * .001, -.0020, z * .001))
            cuelga(g, tarjeta("dia", [losa(6.4, 0, 12.8, 12.4, .8)], CREMA, grueso=.6, caja_=(-2, -8, 15, 8)))
            cuelga(b, g)
            t = q.get((k, f))
            if t is not None:
                for u, a in ((0, 0), (.16, -148), (.27, -118), (.40, -130), (1.5, -128)):
                    clave(g, t + u, rotation_euler=(0, 0, rad(a)))
                ritmo(g, "SINE", "EASE_IN_OUT")
    a = modelo("sonnet", (-.034, -.036, 0), 16, .046)
    trota(a, 0, .5, (-.027, -.036), .26, .0025)
    recorrido(c, (0, (-.090, -.300, .040), (-.004, 0, .050), (0, 0, .05)), (c.dura + .2, (-.045, -.272, .052), (.002, 0, .056), (0, 0, .05)), lente=52, f=8)


def _movil(k=1.0, en=(0, 0, 0), gira=0):
    """Un móvil de cartulina de 60 x 116 mm y las piezas de su aplicación, sin letras: [(pieza, sitio)…]."""
    p = vacio("movil", en, gira)
    cuelga(p, tarjeta("marco", [losa(0, 58, 60, 116, 8)], NOCHE, grueso=5, caja_=(-34, -3, 34, 120)), tarjeta("pantalla", [losa(0, 58, 53, 108, 5)], HUESO, (0, -.0029, 0), caja_=(-34, -3, 34, 120)))
    z = []
    for n, f, co, x, y in (("barra", [losa(0, 0, 47, 12, 3)], KRAFT, 0, 102), ("foto", [losa(0, 0, 47, 32, 3)], TOSTADO, 0, 76), ("ficha", [losa(0, 0, 22, 22, 3)], "#CFAE7E", -12.5, 45), ("ficha", [losa(0, 0, 22, 22, 3)], "#CFAE7E", 12.5, 45), ("boton", [losa(0, 0, 47, 13, 6)], NARANJA, 0, 16)):
        o = tarjeta("app-" + n, f, co, (x * .001, -.0040, y * .001), grueso=1.4, caja_=(-28, -20, 28, 20))
        cuelga(p, o)
        z.append(o)
    for x, y, s in ((-13, 74, 1), (5, 78, 1.5)):
        o = tarjeta("monte%d" % x, [mancha((-11 * s, -7, 1), (11 * s, -7, 1), (0, 8 * s - 4, 1))], KRAFT if s > 1 else "#A67F55", (0, -.0011 - .0004 * s, 0), caja_=(-20, -10, 20, 14))
        o.location.x, o.location.z = x * .001, (y - 82) * .001
        cuelga(z[1], o)
    cuelga(z[1], tarjeta("sol-app", [ovalo(-13, 9, 4)], NARANJA, (0, -.0010, 0), caja_=(-20, 2, -5, 16)))
    p.scale = (k,) * 3
    return p, z


def app(c):
    """La aplicación se arma sola, pieza a pieza, y el que ya trabaja la dirige."""
    plato_papel(hacia=(0, 0, .06))
    p, z = _movil(1, (.008, .010, 0), -7)
    for i, (o, (dx, dz)) in enumerate(zip(z, ((-.07, .02), (.09, .01), (-.09, -.01), (.08, -.01), (.09, .03)))):
        a, t = Vector(o.location), -.20 + .20 * i
        for u, w in ((0, 1), (.26, -.03), (.36, .008), (.44, 0)):
            clave(o, t + u, location=a + Vector((dx * w, -.026 * max(0, w), dz * w)), rotation_euler=(0, rad(24 * w * (1 if dx > 0 else -1)), rad(18 * w)))
        ritmo(o, "SINE", "EASE_OUT")
    a = modelo("opus_arriba", (-.033, -.032, 0), 8, .044)
    trota(a, 0, .8, (-.028, -.032), .27, .003)
    foco((.24, .20, .16), (0, 0, .06), 3, .07, 3400, nombre="contraluz")
    rodada(c, (.060, -.355, .046), (.000, 0, .066), 50, 8, (0, 0, .06), empuje=.10, lado=-.045)


# ── el laberinto ───────────────────────────────────────────────────────
def _laberinto(n=15, m=19, lado=.0225, alto=.0135, semilla=5):
    """Un laberinto de cartulina: devuelve los sitios de cada casilla y los vecinos por los que se pasa. El centro de la casilla (0, 0) queda abajo a la izquierda."""
    r, abre, visto, pila = random.Random(semilla), set(), {(0, 0)}, [(0, 0)]
    while pila:
        x, y = pila[-1]
        v = [(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < n and 0 <= y + b < m and (x + a, y + b) not in visto]
        if not v:
            pila.pop()
            continue
        k = r.choice(v)
        abre |= {((x, y), k), (k, (x, y))}
        visto.add(k)
        pila.append(k)
    en = lambda x, y: Vector(((x - (n - 1) / 2) * lado, (y - 5) * lado, 0))
    mu = [cartulina(q, .05) for q in (CREMA, TOSTADO)]
    ma = [_hecha(("muro", i), lambda i=i: caja("x", (lado + .0012, .0014, alto), mu[i], r=.0003)) for i in (0, 1)]
    ma = [q if isinstance(q, bpy.types.Mesh) else q.data for q in ma]
    for o in [o for o in D.objects if o.name.startswith("x")]:
        D.objects.remove(o)
    for x in range(n + 1):
        for y in range(m + 1):
            for (a, b), en_, g in (((x, y), en(x, y) + Vector((0, -lado / 2, 0)), 0), ((x, y), en(x, y) + Vector((-lado / 2, 0, 0)), 90)):
                v = (a, b - 1) if g == 0 else (a - 1, b)
                if (g == 0 and a >= n) or (g and b >= m) or ((a, b), v) in abre:
                    continue
                q = obj("muro", ma[g > 0], None, en_, (0, 0, g))
                bisel(q, .0003, 2)
    return en, abre


def _camino(abre, a, b):
    cola, de = [a], {a: None}
    for q in cola:
        for u, v in sorted(abre):
            if u == q and v not in de:
                de[v] = q
                cola.append(v)
    s = [b]
    while de[s[-1]] is not None:
        s.append(de[s[-1]])
    return s[::-1]


def _anda(p, pts, t0, t1, bote=.0022):
    """Recorre unos puntos a pasitos."""
    n = max(2, round((t1 - t0) / .13))
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    for i in range(2 * n + 1):
        s = L[-1] * i / (2 * n)
        j = min(len(pts) - 2, max(k for k, l in enumerate(L) if l <= s + 1e-9))
        v = pts[j].lerp(pts[j + 1], (s - L[j]) / max(1e-9, L[j + 1] - L[j]))
        clave(p, t0 + (t1 - t0) * i / (2 * n), location=(v.x, v.y, bote if i % 2 else 0))
    ritmo(p, "SINE", "EASE_IN_OUT")


def perdido(c):
    """Desde arriba: el que ya trabaja, dando vueltas en un laberinto que no se acaba."""
    plato_papel(hacia=(0, .02, .01), luz=1.05)
    en, ab = _laberinto()
    s = _camino(ab, (7, 4), (9, 6))
    a = modelo("opus", (0, 0, 0), 0, .042, pie=None)
    t = c.en("pierde") + .1
    p = [en(*q) for q in s][:5]
    _anda(a, p, -.05, t)
    _anda(a, p[::-1][:3], t + .20, c.dura + .3)
    f = figura(a)
    for u, g in ((0, 0), (t, 0), (t + .10, 50), (t + .2, -40), (t + .32, 0)):
        clave(f, u, rotation_euler=(rad(-4), 0, rad(g)))
    foco((-.34, .20, .20), (0, .02, 0), 7, .06, 4300, nombre="rasante")
    q = sum(p, Vector()) / len(p)
    recorrido(c, (0, (q.x + .02, q.y - .150, .215), (q.x, q.y + .012, .01), (q.x, q.y, .015)), (.62, (q.x + .016, q.y - .300, .205), (q.x, q.y + .098, .0), (q.x, q.y, .015)), (c.dura + .2, (q.x - .004, q.y - .335, .212), (q.x, q.y + .098, .0), (q.x, q.y, .015)), lente=48, f=8)


def gigante(c):
    """Por encima de los muros asoma el sabio, enorme, y con su bastón enciende la salida."""
    plato_papel(hacia=(0, .04, .03), luz=.55)
    en, ab = _laberinto()
    a = modelo("opus_arriba", en(7, 3) + Vector((-.002, 0, 0)), 176, .034, pie=None)
    x, y, _ = a.location
    for i in range(12):
        clave(a, i * .14, location=(x, y, .0028 * (i % 2)))
    f = modelo("fable", (.012, .185, -.17), 0, .140, pie=None)
    t = c.en("Fable") + .1
    for u, z in ((0, -.135), (t, .006), (t + .18, -.003), (t + .34, 0), (c.dura + .3, .001)):
        clave(f, u, location=(.012, .185, z))
    ritmo(f, "SINE", "EASE_IN_OUT")
    l = foco((-.055, .06, .20), (.0, -.03, 0), 0, .05, 2300, nombre="baston")
    for u, w in ((0, .2), (t, .2), (t + .12, 1.5), (t + .26, 1.1)):
        l.data.energy = w
        l.data.keyframe_insert("energy", frame=1 + u * FPS)
    foco((-.20, -.20, .26), (.01, .18, .12), .9, .08, 4900, nombre="rostro")
    foco((.28, .42, .28), (.01, .18, .12), 2.6, .08, 4200, nombre="contraluz")
    rodada(c, (.012, -.270, .078), (.002, .06, .072), 42, 13, (0, .04, .03), empuje=.08, lado=-.012)


def iguales(c):
    """Dos móviles giran a la vez y son el mismo: uno lo han hecho dos y el otro, el sabio solo."""
    plato_papel(hacia=(0, 0, .05))
    for s in (-1, 1):
        caja("peana", (.050, .024, .036), cartulina((KRAFT, TOSTADO)[s > 0]), (s * .0305, .020, 0), r=.0006)
        p, _ = _movil(.72, (s * .0305, .020, .036), 0)
        for t, g in ((-.25, -178), (.36, 10), (.52, -4), (.66, 0), (c.dura + .2, -s * 5)):
            clave(p, t, rotation_euler=(0, 0, rad(s * g)))
        ritmo(p, "SINE", "EASE_IN_OUT")
    modelo("opus", (-.0415, -.022, 0), 6, .033)
    modelo("fable", (-.0200, -.018, 0), 4, .033)
    modelo("fable", (.0315, -.020, 0), -6, .033)
    rodada(c, (.020, -.415, .066), (0, 0, .064), 54, 9, (0, 0, .04), empuje=.10, sube=.01)


def dinero(c):
    """Los billetes te llueven encima y te entierran."""
    plato_papel(hacia=(0, 0, .03))
    modelo("usuario", (0, 0, 0), 0, .050)
    G._reproduce("avalancha", [M._billete(q) for q in ("#E3E0C6", "#D8D3B4", "#EADFC4", "#CFCBA8")] * 3, (0, 0, 0), 0, -.62, 5.4 / (c.dura + .62))
    foco((.22, .22, .16), (0, 0, .04), 2.2, .07, 4200, nombre="contraluz")
    rodada(c, (-.045, -.300, .150), (0, 0, .036), 54, 6, (0, -.004, .035), empuje=.12, lado=.035, giro=-4)
