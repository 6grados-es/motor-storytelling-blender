"""La oficina de papel de noche: un portátil de cartulina del que salen brazos que trabajan, y tú, pequeño, delante.

El amarillo es solo de la IA: la luz de la pantalla, sus brazos y lo que ella pregunta. Todo en metros; una unidad de dibujo es un milímetro (en las personas, 0,45 mm).
Un brazo se mueve diciéndole dónde está su muñeca en cada momento: `Brazo(hombro, …).mueve(c.dura, sella(punto))`.
"""
from taller import *
import numpy as np
from piezas import gente_papel as G
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, Pieza, _canto, _hecha, _mezcla, arco, aro, cartulina, contornos, cuelga, junta, losa, mancha, ovalo, pon, quita, rizo, tubo, vacio, _brazo, _cara, _pantalon, _perfil, _pierna

AMARILLO, AMARILLO2, OCRE = "#F7B500", "#E3A000", "#A86F00"
PIZARRA, GRIS, NOCHE = "#46525E", "#6B7A87", "#1A222B"
PIEL, PELO, JERSEY, VAQUERO = "#E6C6A4", "#3A2A20", "#7FA092", "#414A54"
MM, H = .001, 1.5
grados = math.radians
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))


def lam(nombre, capas, en=(0, 0, 0), gira=(0, 0, 0), caja_=(-40, -40, 40, 60), k=MM, paso=.4, plano="frente", h=H):
    """Láminas pegadas: capas = [(color, piso, forma[, "tinta"])…]. La malla se hace una vez por `nombre`."""
    def hace():
        q = Pieza(plano)
        for color, piso, f, *t in capas() if callable(capas) else capas:
            ps = [c.tolist() for c in contornos(f, caja_, paso, .05, .8)]
            if t:
                q.tinta(ps, -piso * h, cartulina(color, .02, .5))
            else:
                q.lamina(ps, -(piso + 1) * h, -piso * h, cartulina(color, .05), _canto(color), bisel=.18 * min(1, h))
        return q.malla(nombre, k)
    return obj(nombre, _hecha(("p110", nombre, k, plano), hace), None, en, gira)


def visible(o, *q):
    """(segundo, True o False)…: cuándo se ve `o` con todo lo suyo."""
    for x in (o, *o.children_recursive):
        for t, v in q:
            clave(x, t, hide_render=not v)


def brilla(color=(1, .60, .02, 1), fuerza=.75, base="#F7B500"):
    m = liso(base, .6, nombre="brilla")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = color, fuerza
    return m


def enciende(m, *q):
    """La fuerza de un material que brilla: (segundo, fuerza)…"""
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in q:
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)


# ── el portátil ────────────────────────────────────────────────────────
class Portatil:
    """Un portátil de cartulina. La pantalla es un túnel de marcos, de pizarra a amarillo, con luz al fondo: de ahí salen los brazos. Mira a −y.
    `boca(x, z)`: un punto de dentro de la pantalla en metros de la mesa (x de −65 a 65, z de 14 a 94)."""

    def __init__(s, en=(0, 0, 0), gira=0, ancho=.16, tapa=-13, luz=1.0, fuerza=.62, teclas=True, sobre=None):
        s.en, s.gira, s.k, s.tapa = Vector(en), gira, ancho / .16, tapa
        p = s.p = vacio("portatil", en, gira)
        p.scale = (s.k,) * 3
        cuelga(p, caja("base", (.160, .104, .0066), cartulina(PIZARRA, .02), r=.0018))
        if teclas:
            b = bmesh.new()
            for i in range(4):
                for j in range(12):
                    q = bmesh.ops.create_cube(b, size=1)["verts"]
                    bmesh.ops.scale(b, vec=(.0098, .0098, .0022), verts=q)
                    bmesh.ops.translate(b, vec=((j - 5.5) * .0119, -.004 + i * .0121, .0066 + .0010), verts=q)
            me = D.meshes.new("teclas")
            b.to_mesh(me)
            cuelga(p, bisel(obj("teclas", me, cartulina("#27303A", .02)), .0005, 2), caja("panel", (.048, .028, .0005), cartulina(GRIS, .02), (0, -.032, .0064), r=.0008))
        ta = s.ta = vacio("tapa", (0, .047, .0066))
        ta.rotation_euler.x = grados(tapa)
        cuelga(p, ta)

        def marcos():
            q, cj = Pieza(), (-84, -4, 84, 114)
            for color, fuera, dentro, y0, y1 in ((PIZARRA, 0, 9.5, -2.6, 13), ("#5C430F", 5, 12.5, 1.2, 2.6), (OCRE, 5, 15.5, 4.2, 5.6), (AMARILLO, 5, 18.5, 7.2, 8.6)):
                f = quita(losa(0, 54, 160 - 2 * fuera, 108 - 2 * fuera, 6), losa(0, 54, 160 - 2 * dentro, 108 - 2 * dentro, 4))
                q.lamina([c.tolist() for c in contornos(f, cj, .8, .06)], y0, y1, cartulina(color, .02), _canto(color), bisel=.3)
            return q.malla("marcos", MM)
        s.mat = brilla(fuerza=fuerza)
        cuelga(ta, obj("marcos", _hecha("p110-marcos", marcos)), caja("fondo", (.150, .0008, .098), s.mat, (0, .0108, .005), r=.0001), caja("trasera", (.156, .0012, .104), cartulina(PIZARRA, .02), (0, .0128, .002), r=.0002))
        s.luz = foco(s.boca(0, 54, -4), s.boca(0, 40, -90), .15 * luz * s.k ** 2, .12 * s.k, 2300, .07 * s.k, "luz-pantalla")
        s.luz.data.color, s.luz.visible_camera = (1, .70, .22), False

    def boca(s, x=0, z=54, y=6):
        a, g = grados(s.tapa), grados(s.gira)
        v = Vector((x * MM, .047 + (y * math.cos(a) - z * math.sin(a)) * MM, .0066 + (y * math.sin(a) + z * math.cos(a)) * MM)) * s.k
        return s.en + Vector((v.x * math.cos(g) - v.y * math.sin(g), v.x * math.sin(g) + v.y * math.cos(g), v.z))

    def prende(s, *q):
        """(segundo, de 0 a 1)…"""
        w, f = s.luz.data.energy, s.mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value
        enciende(s.mat, *[(t, f * v) for t, v in q])
        for t, v in q:
            s.luz.data.energy = w * v
            s.luz.data.keyframe_insert("energy", frame=1 + t * FPS)
        return s


# ── los brazos ─────────────────────────────────────────────────────────
def _tachuela():
    return _hecha("p110-tachuela", lambda: _torno_malla([(0, 0), (2.3, 0), (2.2, .5), (1.5, 1.1), (0, 1.35)]))


def _torno_malla(perfil):
    o = torno("tachuela", [(r * MM, z * MM) for r, z in perfil], G.metal("#D0A558", .3, .1), vueltas=24)
    me = o.data
    D.objects.remove(o)
    return me


def _gira(X, N=(0, -1, .32)):
    """La postura de una lámina cuyo +x va por X y cuya cara mira a N."""
    X, N = Vector(X).normalized(), Vector(N)
    N = N - X * N.dot(X)
    if N.length < .12:
        N = Vector((0, 0, 1)) - X * X.z
    N.normalize()
    return Matrix((X, -N, X.cross(-N))).transposed().to_quaternion()


def mano_abierta(color=AMARILLO):
    d = [((12, 4.8, 2.1), (22.5, 8.2, 1.7)), ((14, 1.7, 2.1), (26.5, 2.9, 1.7)), ((14, -1.7, 2.1), (26, -2.6, 1.7)), ((12, -4.8, 2.1), (21.5, -7.8, 1.6))]
    return lam("mano-abierta" + color, [(color, 0, junta([losa(8.6, 0, 14, 13, 5), *[tubo(*q) for q in d], tubo((3.6, 5, 2.4), (10.5, 12.6, 1.9))], 1.3))])


def mano_pinza(color=AMARILLO):
    o = _mezcla(color, "#000000", .10)
    return lam("mano-pinza" + color, [(color, 0, losa(8.6, 0, 14.6, 13.4, 5.6)), (o, 2, junta([tubo((9.6, y, 1.75), (15.6, y * .92, 1.7)) for y in (4.7, 1.4, -1.9)], .1)), (color, 2.6, tubo((4.4, -5.6, 2.2), (12.6, -5.4, 2)))])


class Brazo:
    """Un brazo de tres piezas unidas con tachuelas de latón. `S`: el hombro. `largo`: lo que mide estirado. `polo`: hacia dónde dobla el codo. `g`: el grueso."""

    def __init__(s, S, largo=.13, polo=(0, 0, 1), g=1.0, mano="pinza", color=AMARILLO, manga=None, puno=HUESO):
        s.S, s.polo, s.g, manga = Vector(S), Vector(polo), g, manga or color
        u = max(5, round(largo / 2 / MM / g / 3))
        s.L, n = u * 3 * MM * g, u * 3
        o = _mezcla(manga, "#000000", .07)
        s.a = lam(f"alto{n}{manga}", [(o, 0, tubo((0, 0, 6.4), (n, 0, 5.4)))], caja_=(-10, -9, n + 9, 9))
        s.b = lam(f"bajo{n}{manga}{puno}", [(manga, 1, tubo((0, 0, 5.6), (n - 5, 0, 4.7))), (puno, 1.8, losa(n - 4, 0, 6.4, 12, 1.4))], caja_=(-9, -9, n + 9, 9))
        s.m = (mano_abierta if mano == "abierta" else mano_pinza)(color)
        t = obj("tachuela", _tachuela(), None, (0, -3 * MM, 0), (90, 0, 0))
        t.parent = s.b
        for q in (s.a, s.b, s.m):
            q.rotation_mode = "QUATERNION"

    def lleva(s, o, en=(0, 0, 0), gira=(0, 0, 0)):
        """Algo en la mano: `en` en metros desde la muñeca, con +x hacia los dedos."""
        o.parent = s.m
        o.location, o.rotation_euler = en, [grados(x) for x in gira]
        return s

    def mueve(s, dura, f, mano=None, cada=2, crece=None, S=None, cara=(0, -1, .32)):
        """`f(t)`: dónde está la muñeca. `mano`: hacia dónde apuntan los dedos (vector o función de t); si no, sigue al brazo. `crece` = (t, dura): asoma desde el hombro."""
        ant, N = {}, round(dura * FPS)
        for n in range(-2, N + 2 * cada, cada):
            t = n / FPS
            e = 1.0 if crece is None else max(.02, suave((t - crece[0]) / crece[1]) * (1 + .10 * math.sin(math.pi * min(1, max(0, (t - crece[0]) / crece[1])))))
            A = Vector(S(t)) if S else s.S
            T = Vector(f(t))
            T = A + (T - A) * e
            d, L = T - A, s.L * e
            if d.length > 1.985 * L:
                d *= 1.985 * L / d.length
            T, r = A + d, d.length
            x = d.normalized()
            h = s.polo - x * s.polo.dot(x)
            h = h.normalized() if h.length > 1e-4 else Vector((0, 0, 1))
            E = A + d / 2 + h * math.sqrt(max(0, L * L - r * r / 4))
            w = mano(t) if callable(mano) else mano
            for q, p, X in ((s.a, A, E - A), (s.b, E, T - E), (s.m, T - Vector((0, 1, 0)) * 1.4 * MM * s.g, Vector(w) if w else T - E)):
                c = _gira(X, cara)
                if q in ant and ant[q].dot(c) < 0:
                    c.negate()
                ant[q] = c
                clave(q, t, location=p, rotation_quaternion=c, scale=(s.g * e,) * 3)
        for q in (s.a, s.b, s.m):
            ritmo(q, "LINEAR")
            if crece and crece[0] > 0:
                visible(q, (-1, False), (crece[0], True))
        return s


# ── lo que hacen: funciones de t que dicen dónde está la muñeca ─────────
def sella(p, alto=.032, ciclo=.62, fase=0.0):
    """Baja de golpe sobre `p`, aprieta y vuelve a subir."""
    p = Vector(p)

    def f(t):
        u = (t / ciclo + fase) % 1
        h = 1 - (u / .16) ** 2 if u < .16 else 0 if u < .32 else suave((u - .32) / .38)
        return p + Vector((0, 0, alto * h))
    f.golpes = [(k - fase + .16) * ciclo for k in range(-1, 12)]
    return f


def escribe(p, amp=.007, v=2.2, fase=0.0):
    p = Vector(p)
    return lambda t: p + Vector((amp * (2 * ((t * v + fase) % 1) - 1) * 1.0, -.0010 * math.sin(t * 40 + fase), .0012 * abs(math.sin(t * 23 + fase)) - .004 * ((t * v + fase) // 1 % 3) * .4))


def mece(p, rx=.007, rz=.009, v=1.3, fase=0.0, ry=.003):
    p = Vector(p)
    return lambda t: p + Vector((rx * math.sin(2 * math.pi * (v * t + fase)), ry * math.sin(2 * math.pi * (v * .7 * t + fase)), rz * math.cos(2 * math.pi * (v * t + fase * 1.7))))


def va(a, b, ciclo=1.0, fase=0.0, alto=.03):
    """De `a` a `b` en arco, y vuelta."""
    a, b = Vector(a), Vector(b)

    def f(t):
        u = (t / ciclo + fase) % 1
        w = suave(u / .42) if u < .5 else 1 - suave((u - .52) / .42)
        return a.lerp(b, w) + Vector((0, 0, alto * 4 * w * (1 - w)))
    return f


def pasos(*q):
    """(segundo, punto)…, con arranque y frenada."""
    q = [(t, Vector(p)) for t, p in q]

    def f(t):
        for (a, A), (b, B) in zip(q, q[1:]):
            if t < b:
                return A.lerp(B, suave((t - a) / (b - a)))
        return q[-1][1]
    return f


# ── los papeles y las herramientas ─────────────────────────────────────
def factura(v=0, marca=None):
    """Una factura sin una sola letra: cabecera, filas con su importe a la derecha, el total y el borde de abajo cortado en picos. 26 x 36 mm, de pie, centrada."""
    r = random.Random(v)
    w, h = 26, 36

    def hace():
        q = Pieza()
        pico = [(-w / 2 + w * i / 12, -h / 2 + (1.5 if i % 2 else 0)) for i in range(13)]
        q.lamina([pico + [(w / 2, h / 2), (-w / 2, h / 2)]], -.22, .22, cartulina((HUESO, "#EFE3CB", "#F7EEDC")[v % 3], .05), _canto(HUESO), bisel=.08, fino=4)
        re = lambda x, y, a, b: [(x - a / 2, y - b / 2), (x + a / 2, y - b / 2), (x + a / 2, y + b / 2), (x - a / 2, y + b / 2)]
        izq = lambda x, y, a, b=.9: re(x + a / 2, y, a, b)
        ti = lambda ps, c: q.tinta(ps, -.22, cartulina(c, .02, .4))
        ti([izq(-10.4, 13.4, 7, 3.6), izq(4, 14.4, 6.4, 1.1), izq(4, 12, 6.4, 1.1)], "#4F5C68")
        n = 5 + v % 2
        ti([izq(-10.4, 7.6 - 3 * i, r.uniform(7, 12.5)) for i in range(n)] + [izq(10.4 - a, 7.6 - 3 * i, a) for i in range(n) for a in [r.uniform(2.8, 4.6)]] + [re(0, -9, 20.8, .5)], "#8B8276")
        ti([izq(3.4, -12, 7, 2.2)], "#4F5C68")
        c = random.Random(v + 9).choice((-1, 1)) * .007
        return q.malla("factura", MM, lambda p: np.stack([p[:, 0], p[:, 1] + c * p[:, 0] ** 2 + .0022 * (p[:, 2] - 6) ** 2 * (1 if v % 2 else -1), p[:, 2]], 1))
    o = obj("factura", _hecha(("p110-factura", v), hace))
    if marca:
        lam("visto", [(AMARILLO, 0, junta([tubo((-5, 0, 1.6), (-1.4, -4, 1.6)), tubo((-1.4, -4, 1.6), (5.4, 4.8, 1.6))], .3))], (0, -.0004, -.002), h=.35).parent = o
    return o


def tumbada(o, en, gira=0):
    """Deja una factura sobre la mesa, boca arriba."""
    o.location, o.rotation_euler = en, (grados(-90), 0, grados(gira))
    return o


def monton(n, en, semilla=1, paso=.0009, marca=False):
    """Un montón de facturas mal puestas."""
    r = random.Random(semilla)
    return [tumbada(factura(r.randrange(6)), (en[0] + r.uniform(-.0016, .0016), en[1] + r.uniform(-.0016, .0016), en[2] + .0008 + paso * i), en[3] + r.uniform(-9, 9) if len(en) > 3 else r.uniform(-9, 9)) for i in range(n)]


def sello():
    """Un sello de madera: el mango hacia +x (hacia los dedos) y la goma al final, a 27 mm de la muñeca."""
    p = vacio("sello")
    m = G._veta("#8A5B3A", "z")
    o = obj("mango", _hecha("p110-sello", lambda: _torno_malla2([(0, 4), (3.2, 4.4), (4.4, 7.4), (3.4, 11), (2.2, 14), (2.6, 18.5), (0, 18.5)], m)), None, (0, -.0022, 0), (0, 90, 0))
    t = caja("taco", (.013, .017, .0056), m, (.0183, -.0022, 0), (0, 90, 0), .0007)
    g = caja("goma", (.012, .016, .0024), cartulina(AMARILLO2), (.0236, -.0022, 0), (0, 90, 0), .0003)
    return cuelga(p, o, t, g)


def _torno_malla2(perfil, m):
    o = torno("mango", [(r * MM, z * MM) for r, z in perfil], m, vueltas=32)
    me = o.data
    D.objects.remove(o)
    return me


def lapiz():
    """Un lápiz cruzado en la mano, con la punta hacia los dedos."""
    p = vacio("lapiz")
    m = lambda n, q, c: obj(n, _hecha("p110-" + n, lambda: _torno_malla2(q, cartulina(c, .02))), None, (0, 0, 0), (0, 90, 0))
    return cuelga(p, m("palo", [(0, -14), (1.9, -14), (1.9, 18), (0, 18)], "#8C5B45"), m("punta", [(1.9, 18), (.5, 23.4), (0, 23.4)], "#E8D2A8"), m("mina", [(.55, 23.2), (0, 25.4)], TINTA), m("goma-l", [(0, -18), (1.9, -18), (1.9, -14), (0, -14)], "#C9B9A0"))


def carpeta(color=GRIS):
    """Una carpeta con sus papeles asomando. 40 x 28 mm, de pie, con el borde de abajo en z = 0."""
    p = vacio("carpeta")
    return cuelga(p, lam("carpeta" + color, [(color, -1, junta([losa(0, 14, 40, 28, 1.4), losa(-11, 28.6, 14, 5, 1.4)], .5)), (HUESO, -.4, losa(1, 16.4, 36, 27, .4)), (_mezcla(color, "#FFFFFF", .10), .1, losa(0, 12.4, 40, 24.8, 1.4))], h=1.0))


def burbuja(en=(0, 0, 0), dibuja="pregunta", forma="redondo", alto=.05, ancho=.022, color=AMARILLO, tinta=TINTA, gira=0):
    """Un bocadillo de cartulina en su alambre: la punta queda a `alto`. Vale `G.salta(burbuja, t)`."""
    p = vacio("burbuja", en, gira)
    f, k = vacio("figura"), ancho / 44
    fs, (x, y) = G.GLOBOS[forma]
    di = NUDO if dibuja == "nudo" else [pon(junta(G.DIBUJOS[dibuja]()[1], .4), x, y, 1.15)]
    cuelga(f, lam(f"burbuja-{dibuja}-{forma}-{color}", [(color, 0, junta(fs, 2.5)), *[(tinta, 1, d) for d in di]], (0, 0, alto), k=k, paso=.3, caja_=(-34, -4, 34, 52), h=1.0))
    cuelga(f, G._palo("alambre", (0, .0012, 0), (0, .0012, alto + ancho * .5), .00035, G.metal("#8E9296", .35, .08)))
    return cuelga(p, f, obj("disco", G._torno("disco", [(0, 0), (.0034, 0), (.0035, .0003), (.0034, .0006), (0, .0006)], cartulina(TOSTADO), 28)))


def _garabato():
    q = [(16 * math.sin(3.1 * a + .4) * (1 - .18 * math.sin(5 * a)), 25.6 + 9.4 * math.cos(4.3 * a) * (1 - .2 * math.cos(2 * a)), .85) for a in (i * .115 for i in range(70))]
    return [tubo(*q[i:i + 15]) for i in range(0, 69, 14)]


NUDO = [lambda X, Y: np.minimum.reduce([f(X, Y) for f in _garabato()])]


# ── tú ─────────────────────────────────────────────────────────────────
def _pelo_perfil(x, y, k=1, gira=0):
    return pon(mancha((6, 4.6), (3.6, 9), (-2, 9.6), (-6.6, 6.6), (-7.4, .4), (-5.6, -4), (-3.4, -3.4), (-2.6, 1), (0, 4), (4, 4.4)), x, y, k, gira)


PELO_CARA = lambda x, y: pon(mancha((-6, .4), (-6.6, 5), (-3, 9.4), (3, 9.6), (6.6, 5.6), (6, .4), (4.4, 4), (-1, 5), (-4.6, 3.4)), x, y)


def _poses():
    pi = lambda a, b, s: _pierna(a, b, b * 1.2, (5.6, 4.3, 3.1), 49, s)
    T = lambda y=0: mancha((-11.6, 77 + y), (-5, 81.4 + y), (5, 81.4 + y), (11.6, 77 + y), (10.4, 66), (9.8, 48, 1), (0, 46.6), (-9.8, 48, 1), (-10.4, 66))
    pan = lambda *p: _pantalon(*p, bajo=4)[1][0]
    a, b = pi(-4.6, -5.4, -1), pi(4.6, 5.4, 1)
    d = {}
    d["cruzados"] = [(PIEL, 0, junta([_cara(0, 91, 1.05), tubo((0, 84, 3.2), (0, 79, 4)), *a, *b])), (VAQUERO, 1, pan(a[0], b[0])), (JERSEY, 1.6, T()), (_mezcla(JERSEY, "#FFFFFF", .10), 2.6, junta([tubo((-12.6, 73, 3.8), (-12.6, 64.4, 3.5), (6, 68, 2.8)), tubo((12.6, 73, 3.8), (12.8, 64, 3.5), (-5, 63.4, 2.9))], .2)), (PELO, 1, PELO_CARA(0, 91))]
    d["manos"] = [(PIEL, 0, junta([_cara(0, 91, 1.05), tubo((0, 84, 3.2), (0, 79, 4)), *a, *b, *_brazo((-10, 74), (-20.5, 83), (-8, 95), r=(3.6, 3, 2.3)), *_brazo((10, 74), (20.5, 83), (8, 95), r=(3.6, 3, 2.3))])), (VAQUERO, 1, pan(a[0], b[0])), (JERSEY, 1.6, junta([T(), tubo((-10, 74, 4.2), (-20.5, 83, 3.6), (-13.4, 90, 3)), tubo((10, 74, 4.2), (20.5, 83, 3.6), (13.4, 90, 3))])), (PELO, 1, PELO_CARA(0, 91))]
    d["arriba"] = [(PIEL, 0, junta([_cara(0, 91, 1.05), tubo((0, 84, 3.2), (0, 79, 4)), *a, *b, *_brazo((-10, 75), (-18, 88), (-21, 102), r=(3.6, 3, 2.3)), *_brazo((10, 75), (18, 88), (21, 102), r=(3.6, 3, 2.3))])), (VAQUERO, 1, pan(a[0], b[0])), (JERSEY, 1.6, junta([T(), tubo((-10, 75, 4.2), (-18, 88, 3.6), (-20.4, 97, 3)), tubo((10, 75, 4.2), (18, 88, 3.6), (20.4, 97, 3))])), (PELO, 1, PELO_CARA(0, 91))]
    x, y = [*G._paso((.6, 49), (3.6, 28), (4, 7))], [*G._paso((-1.4, 49), (-3.4, 28), (-6, 7))]
    tp = mancha((-6.4, 79.6), (-1, 82.6), (4.4, 79.6), (7, 71), (6.4, 60), (6.4, 47, 1), (-1, 45.6), (-7.4, 47, 1), (-7.2, 62), (-8, 72))
    d["pregunta"] = [(PIEL, 0, junta([_perfil(3.4, 91.2, 1.05, 10), tubo((.4, 84, 3), (-.8, 79, 3.6)), *x, *y, tubo((0, 75, 3.4), (12, 71.6, 3), (17.6, 85, 2.3)), tubo((17.6, 86, 1.9), (18.6, 93.6, 1.2))])), (VAQUERO, 1, pan(x[0], y[0])), (JERSEY, 1.6, tp), (_mezcla(JERSEY, "#FFFFFF", .10), 2.4, tubo((0, 75, 4), (12, 71.6, 3.5), (16.2, 81.6, 2.9))), (PELO, 1, _pelo_perfil(3.4, 91.2, 1.05, 10))]
    d["salta"] = [(PIEL, 0, junta([_perfil(9, 84, 1.05, -8), tubo((6, 77, 2.8), (3, 72, 3.6)), tubo((-1, 46, 5.6), (17, 47, 4.2), (30, 36, 2.9)), tubo((31, 34, 2.7), (36.6, 38, 2)), tubo((-2, 46, 5.6), (-18, 38, 4.2), (-31, 44, 2.9)), tubo((-33, 45, 2.6), (-36, 39.6, 2)), *_brazo((3, 70), (15, 78), (24, 91), r=(3.5, 2.9, 2.2)), *_brazo((1, 70), (-11, 76), (-19, 88), r=(3.5, 2.9, 2.2))])),
                  (VAQUERO, 1, junta([tubo((-1, 46, 5.8), (17, 47, 4.6), (26, 39, 3.6)), tubo((-2, 46, 5.8), (-18, 38, 4.6), (-26.6, 42, 3.6))])), (JERSEY, 1.6, junta([mancha((-4, 73), (2, 77), (8, 73), (8.6, 62), (5, 46, 1), (-7, 44, 1), (-7, 60)), tubo((3, 70, 4), (15, 78, 3.5), (21, 86, 3)), tubo((1, 70, 4), (-11, 76, 3.5), (-16.6, 84, 3))])), (PELO, 1, _pelo_perfil(9, 84, 1.05, -8))]
    d["sentado"] = [(PIEL, 0, junta([_perfil(3.6, 73, 1.05, 0), tubo((.6, 66, 3), (-1, 61, 3.8)), tubo((-3.4, 32.6, 5.8), (15, 32.6, 4.4), (17, 7.4, 2.9)), tubo((16.8, 3.6, 2.5), (23.4, 2.2, 1.9)), *_brazo((-1, 57), (3, 45), (13.6, 50.6), r=(3.5, 3, 2.3))])),
                    (VAQUERO, 1, tubo((-3.4, 32.6, 5.9), (15, 32.6, 4.7), (16.8, 10, 3.5))), (JERSEY, 1.6, mancha((-6.6, 61.4), (-1, 64.4), (4.4, 61.4), (6.6, 53), (5.4, 43), (5.4, 30.4, 1), (-4, 27), (-10.4, 31), (-9, 46))), (_mezcla(JERSEY, "#FFFFFF", .10), 2.4, tubo((-1, 57, 4), (3, 45, 3.6), (10.4, 49, 3))), (PELO, 1, _pelo_perfil(3.6, 73, 1.05, 0))]
    return d


def yo(pose="cruzados", en=(0, 0, 0), gira=0, alto=.045, pie=True, inclina=-1.2):
    """Tú: jersey verde apagado, vaquero oscuro. Poses: cruzados, manos (a la cabeza), arriba (los brazos), pregunta (de perfil, mira a la derecha), salta, sentado (el asiento, a 27 unidades)."""
    p, f = vacio("yo-" + pose, en, gira), vacio("figura")
    k = alto / 100
    o = lam("yo-" + pose, lambda: _poses()[pose], (0, 0, .0001), caja_=(-44, -3, 44, 112), k=k, h=1.0)
    cuelga(f, o)
    f.rotation_euler.x = grados(inclina)
    cuelga(p, f)
    if pie:
        cuelga(p, lam("pie-yo", [(PIEL, 0, junta([losa(0, 5, 17, 13, 3)]))], (0, 0, 0), k=k, plano="suelo", h=1.0))
    return p


def tumbado(k=.00062):
    """Tú en una hamaca de tela cruda, con una mano detrás de la cabeza. El origen está a la altura de las manos que la sujetan; los extremos, en x = ±84 k."""
    p = vacio("hamaca")
    lecho = [(-66, -34), (-52, -46), (-34, -55), (-12, -60), (12, -60), (34, -55), (52, -46), (66, -34)]
    tela = tubo(*[(x, y, 2.6) for x, y in lecho])
    delante = lambda X, Y: np.maximum(mancha((-64, -33), (-40, -46.5), (-14, -51.5), (12, -51.5), (40, -46.5), (64, -33), (52, -48), (30, -58), (0, -62.6), (-30, -58), (-52, -48))(X, Y), -9)
    cuerpo = junta([_perfil(-37, -35.4, 1.1, 62), tubo((-29, -40, 3.2), (-24, -44, 3.8)), tubo((-4, -52, 6), (19, -33, 4.6), (30, -50, 3.2)), tubo((-4, -53, 6), (22, -49, 4.4), (44, -41, 3)), tubo((45, -40, 2.8), (46.4, -33.6, 2)), tubo((-24, -42, 3.4), (-39, -48, 3), (-46, -39, 2.4))])
    capas = [(PIEL, 0, cuerpo), (VAQUERO, 1, junta([tubo((-4, -52, 6.2), (19, -33, 5), (29, -47, 4)), tubo((-4, -53, 6.2), (22, -49, 4.8), (39, -43, 3.8))])), (JERSEY, 1.6, junta([mancha((-27, -36.4), (-20, -37.6), (-8, -43), (2, -46), (2, -57), (-10, -57), (-22, -51), (-30, -44)), tubo((-23, -42, 4), (-38, -47.4, 3.6))])), (_mezcla(JERSEY, "#FFFFFF", .10), 2.4, tubo((-20, -42, 3.6), (-8, -50.4, 3.2), (2, -47, 2.7))), (PIEL, 2.4, tubo((3.4, -46.6, 2.2), (7, -45.6, 1.9))), (PELO, 1, _pelo_perfil(-37, -35.4, 1.1, 62))]
    cj = (-90, -70, 90, 6)
    cuelga(p, lam("tu-tumbado", capas, caja_=cj, k=k, h=1.0), lam("hamaca-tela", [(CREMA, -2.2, tela), (HUESO, 3, delante), *[(KRAFT, 3.8, lambda X, Y, a=a: np.maximum(delante(X, Y) + 1.0, np.abs(X - a) - 1.6)) for a in (-44, -26, -9, 9, 26, 44)]], caja_=cj, k=k, h=1.0))
    for s in (-1, 1):
        for a in (-37, -31):
            cuelga(p, G.hilo([(s * 84 * k, 0, 0), (s * 63 * k, 0, a * k)], .0006, KRAFT, 0))
    return p


# ── la noche ───────────────────────────────────────────────────────────
def noche(hacia=(0, 0, .05), luz=.62, fondo=True, y=.50, lado=-1):
    """La oficina de noche: la mesa, una luz de ventana y, lejos y desenfocada, la ciudad de cartulina."""
    m = G.plato_papel(hacia, luz, lado)
    if fondo:
        r = random.Random(5)
        v = liso("#E9DCC0", .6, nombre="ventanitas")
        b = v.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1, .82, .60, 1), .55
        x = -.36
        while x < .36:
            w, h = r.uniform(.05, .085), r.uniform(.07, .15)
            caja("bloque", (w, .02, h), cartulina(NOCHE, .05), (x + w / 2, y + r.uniform(0, .04), 0), r=.0005)
            for _ in range(4):
                caja("luz", (.007, .001, .009), v, (x + w / 2 + r.uniform(-.38, .38) * w, y - .012, r.uniform(.25, .9) * h), r=.0001)
            x += w + .004
    return m
