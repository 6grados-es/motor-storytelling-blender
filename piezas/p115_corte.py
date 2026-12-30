"""La corte de papel: el rey pequeño, los cortesanos que se doblan por la cintura, el consejero que no se dobla, el trono, el telón, los halagos y lo que hace falta para contar que una IA que te da la razón en todo es un cortesano.

El granate es solo del rey y de lo suyo. Se dibuja en unidades de gente_papel: un adulto mide 100, y con escala 1, 45 mm. Todo mira a −y; de perfil, a la derecha (o a la izquierda con `izq`).
"""
from types import SimpleNamespace

from taller import *
from piezas import botp_robot as B
from piezas import gente_papel as G
from piezas.botp_robot import claves
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, _cara, _hecha, _mezcla, _perfil, aro, arco, cartulina, cuelga, estrella5, junta, losa, mancha, ovalo, plato_papel, pon, quita, rizo, tubo, vacio

VIVO, HONDO = "#860A20", "#560817"
ORO, PIEL, CANA, CUERO, SOMBRA = "#C99B45", "#E6C39A", "#FBF4E6", "#4A3426", "#3B302A"
U = .00045  # metros por unidad de dibujo
grados = math.radians
_e = lambda f, izq: pon(f, espejo=True) if izq else f


def lam(nombre, capas, en=(0, 0, 0), gira=(0, 0, 0), k=U, caja=(-34, -8, 34, 112), paso=.45, izq=False, **q):
    """Láminas pegadas, con su nombre. `izq`: el dibujo, del revés."""
    capas = [(c, p + (1 if t else 0), _e(f, izq), *t) for c, p, f, *t in capas]  # la tinta de un piso va encima de su cartulina
    if izq:
        caja = (-caja[2], caja[1], -caja[0], caja[3])
    return B.lam(f"p115-{nombre}{'-izq' if izq else ''}", capas, en, gira, k=k, caja=caja, paso=paso, **q)


def esconde(o, hasta=None, desde=None):
    """No se ve antes de `hasta` ni a partir de `desde`."""
    for q in (o, *o.children_recursive):
        clave(q, -2, hide_render=hasta is not None)
        if hasta is not None:
            clave(q, hasta, hide_render=False)
        if desde is not None:
            clave(q, desde, hide_render=True)


# ── la sala ────────────────────────────────────────────────────────────
def sala(hacia=(0, 0, .03), luz=1.0, lado=-1, zona=(-.55, -.55, .55, .95), suelo=("#51433B", "#3F342E"), losa_=.046):
    """El suelo de palacio, de losas de cartulina oscura en damero, con la luz de los recortes. Su cara de arriba es z = 0."""
    m = plato_papel(hacia, luz, lado)
    m.location.z = -.0022

    def hace(color):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        bmesh.ops.scale(b, vec=(losa_ - .0007, losa_ - .0007, .0016), verts=b.verts)
        bmesh.ops.translate(b, vec=(0, 0, -.0008), verts=b.verts)
        bmesh.ops.bevel(b, geom=list(b.edges), offset=.0003, segments=2, profile=.6, affect="EDGES")
        me = D.meshes.new("losa")
        b.to_mesh(me)
        me.materials.append(cartulina(color, .09, 1.2))
        return me
    ms, r = [_hecha(("p115-losa", c, losa_), lambda c=c: hace(c)) for c in suelo], random.Random(5)
    for i in range(math.floor(zona[0] / losa_), math.ceil(zona[2] / losa_) + 1):
        for j in range(math.floor(zona[1] / losa_), math.ceil(zona[3] / losa_) + 1):
            obj("losa", ms[(i + j) % 2], None, (i * losa_, j * losa_, r.uniform(-.00015, 0)), (r.uniform(-.12, .12), r.uniform(-.12, .12), r.uniform(-.7, .7)))
    return m


def alfombra(x, y0, y1, ancho=.034, z=0.0, a_lo_ancho=False):
    """Una tira granate con dos filos dorados, tumbada."""
    l, c = y1 - y0, (y0 + y1) / 2
    p = vacio("alfombra", (c, x, z) if a_lo_ancho else (x, c, z), 90 if a_lo_ancho else 0)
    return cuelga(p, caja("tira", (ancho, l, .0007), cartulina("#5E0615", .02), r=.0002), *[caja("filo", (ancho * .06, l, .0009), cartulina(ORO, .02), (s * ancho * .41, 0, 0), r=.0002) for s in (-1, 1)])


# ── la corona ──────────────────────────────────────────────────────────
def corona(en=(0, 0, 0), r=8.8, k=U, puntas=7):
    """Una corona de latón con cuerpo: se ve bien desde cualquier lado. `en`: el centro de su aro."""
    def hace():
        b, n = bmesh.new(), puntas * 12
        filas = []
        for dentro in (0, 1):
            for alto in (0, 1):
                f = []
                for i in range(n):
                    a, u = 2 * math.pi * i / n, abs((i / 12) % 1 - .5) * 2
                    z = 0 if not alto else 4.6 + 7.2 * u ** 1.25
                    q = r * (1 + .022 * z) - dentro * .8
                    f.append(b.verts.new((q * math.cos(a + .22), q * math.sin(a + .22), z)))
                filas.append(f)
        fuera0, fuera1, dentro0, dentro1 = filas
        for i in range(n):
            j = (i + 1) % n
            for q in ((fuera0[i], fuera0[j], fuera1[j], fuera1[i]), (dentro0[j], dentro0[i], dentro1[i], dentro1[j]), (fuera1[i], fuera1[j], dentro1[j], dentro1[i]), (fuera0[j], fuera0[i], dentro0[i], dentro0[j])):
                b.faces.new(q)
        for i in range(puntas):
            a = 2 * math.pi * i / puntas + .22
            q = r * 1.26 - .4
            bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.75, matrix=Matrix.Translation((q * math.cos(a), q * math.sin(a), 12.6)))
        bmesh.ops.scale(b, vec=(k,) * 3, verts=b.verts)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        me = D.meshes.new("corona")
        b.to_mesh(me)
        me.materials.append(G.metal("#D9A640", .32, .1))
        for f in me.polygons:
            f.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35))
        return me
    p = vacio("corona", en)
    return cuelga(p, obj("aro", _hecha(("p115-corona", r, k, puntas), hace)))


# ── el rey ─────────────────────────────────────────────────────────────
def _motas(*xy):
    return junta([mancha((x, y + 1.5), (x + .8, y - 1), (x - .8, y - 1)) for x, y in xy], .1)


def cara_rey():
    """De frente, con el cuello en (0, 0): barba blanca, bigote y dos ojos de punto."""
    barba = mancha((-8.6, 12), (-9, 5), (-6.6, -3), (0, -8), (6.6, -3), (9, 5), (8.6, 12), (5.6, 8.4), (0, 9.6), (-5.6, 8.4))
    bigote = junta([tubo((.4, 8.2, 2.1), (4.8, 7, 2), (8.8, 9.6, .8)), tubo((-.4, 8.2, 2.1), (-4.8, 7, 2), (-8.8, 9.6, .8))], .8)
    ojos = junta([ovalo(-3.4, 14, 1, 1.3), ovalo(3.4, 14, 1, 1.3)], .1)
    cejas = junta([tubo((-6.4, 16.8, .8), (-2, 17.8, .9)), tubo((6.4, 16.8, .8), (2, 17.8, .9))], .1)
    pelo = junta([ovalo(-9, 12, 3.4, 5.4), ovalo(9, 12, 3.4, 5.4)], .1)
    return [(CANA, -.2, pelo), (PIEL, 0, _cara(0, 11.6, 1.42)), (CANA, 1, barba), (PIEL, 1.6, ovalo(0, 10.8, 2.3, 2)), (CANA, 2, bigote), (TINTA, 1, ojos, "tinta"), (CANA, 1, cejas)]


def rey(en=(0, 0, 0), gira=0, escala=1.0, sentado=False, corona_=True):
    """El rey pequeño, de frente: con corona mide 40 mm. Devuelve sus partes: p, cuerpo, cabeza, corona, brazo (izquierdo y derecho de la imagen). Sentado, su asiento queda en z = 0."""
    r = SimpleNamespace(p=vacio("rey", en, gira))
    r.p.scale = (escala,) * 3
    r.cuerpo = vacio("cuerpo", (0, 0, -9 * U if sentado else 0))
    capa = mancha((-11, 47), (-17.6, 40), (-22, 24), (-26, 2, 1), (-9, .6), (9, .6), (26, 2, 1), (22, 24), (17.6, 40), (11, 47))
    tunica = mancha((-10, 45), (10, 45), (16.6, 30), (16.4, 17), (13, 9, 1), (-13, 9, 1), (-16.4, 17), (-16.6, 30))
    filo = junta([tubo((-10, 45, 2.6), (-18.4, 26, 2.8), (-21, 3.4, 3)), tubo((10, 45, 2.6), (18.4, 26, 2.8), (21, 3.4, 3))], .1)
    cuello = mancha((-14.4, 43), (-9, 49.4), (9, 49.4), (14.4, 43), (11.4, 36.4), (0, 33.6), (-11.4, 36.4))
    if sentado:
        capa, filo = B.corte(capa, desde=9), B.corte(filo, desde=9)
        pies = [(CUERO, 3, junta([ovalo(-7.6, 11, 4.8, 5.6), ovalo(7.6, 11, 4.8, 5.6)], .1)), ("#6B4B36", 4, junta([ovalo(-7.6, 11, 3.6, 4.4), ovalo(7.6, 11, 3.6, 4.4)], .1), "tinta")]
    else:
        pies = [(CANA, -.4, junta([tubo((-6, 12, 3.6), (-6.2, 4, 3.2)), tubo((6, 12, 3.6), (6.2, 4, 3.2))], .1)), (CUERO, .3, junta([mancha((-2.4, .2, 1), (-2.2, 5), (-6, 6.6), (-10, 5), (-13.4, 1.8), (-13, .2, 1)), mancha((2.4, .2, 1), (2.2, 5), (6, 6.6), (10, 5), (13.4, 1.8), (13, .2, 1))], .1))]
    motas = _motas((-14.6, 35), (-17.4, 28), (-19, 20), (-20.4, 12), (14.6, 35), (17.4, 28), (19, 20), (20.4, 12))
    cuelga(r.cuerpo, lam("rey" + "-sentado" * sentado, [(VIVO, -1, capa), ("#E9D3A6", 0, tunica), (CANA, .4, filo), (TINTA, .4, motas, "tinta"), (ORO, 1, losa(0, 22, 32, 3.8, 1)), (HONDO, 1.6, losa(0, 22, 6, 5.6, 1)),
                                                        (ORO, 1, junta([ovalo(0, y, 1.1) for y in (28, 16)], .1), "tinta"), (CANA, 2, cuello), (TINTA, 2, _motas((-9.6, 42), (-4, 38), (3, 40.6), (9.4, 41.4), (-1, 45), (6, 37.4)), "tinta"), *pies], paso=.36))
    r.cabeza = vacio("cabeza", (0, -.0015, 45 * U))
    cuelga(r.cabeza, lam("cara-rey", cara_rey(), caja=(-16, -12, 16, 26), paso=.22))
    r.corona = corona((0, .0004, 19.6 * U))
    if corona_:
        cuelga(r.cabeza, r.corona)
    cuelga(r.cuerpo, r.cabeza)
    r.brazo = []
    for s in (-1, 1):
        a = vacio("brazo", (s * 13 * U, -.0021, 41 * U))
        cuelga(a, lam("brazo-rey", [(VIVO, 0, tubo((0, 0, 4.8), (0, -10, 4.4))), (CANA, .5, losa(0, -13, 10.4, 4.6, 1.8)), (PIEL, -.2, ovalo(0, -17.4, 3, 3.4))], caja=(-10, -26, 10, 8), paso=.3))
        a.rotation_euler.y = grados(-s * 14)
        r.brazo.append(a)
        cuelga(r.cuerpo, a)
    return cuelga(r.p, r.cuerpo) and r


def rey_perfil(en=(0, 0, 0), gira=0, escala=1.0, izq=False):
    """El rey de perfil. `brazos` salen hacia delante y giran por el hombro."""
    s = -1 if izq else 1
    r = SimpleNamespace(p=vacio("rey", en, gira), s=s)
    r.p.scale = (escala,) * 3
    r.cuerpo = vacio("cuerpo")
    tunica = mancha((-6, 46), (5, 47), (12.6, 39), (17, 28), (14.6, 16), (10, 8.6, 1), (-9, 8.6, 1), (-10, 24), (-9.6, 38))
    capa = mancha((1, 49), (-8.4, 46.4), (-15, 35), (-20, 18), (-30, 1.6, 1), (-17, .6), (-3, 1.6, 1), (-1.6, 18), (3, 34), (6.4, 45))
    filo = tubo((-28.4, 3.6, 2.6), (-17, 2.8, 2.7), (-3.6, 3.6, 2.6))
    cuello = mancha((-9, 47.6), (0, 50.6), (8.6, 48.6), (11.6, 42), (4, 38), (-6, 39), (-10.6, 43))
    pies = [(CANA, -.4, junta([tubo((-3, 12, 3.6), (-4.4, 4, 3)), tubo((5, 12, 3.6), (7.6, 4, 3))], .1)), (CUERO, .3, junta([mancha((-8.4, .2, 1), (-8, 5), (-4, 6.4), (0, 4), (4.4, 2.4), (4.6, .2, 1)), mancha((4, .2, 1), (4.2, 5), (8, 6.4), (12, 4), (16.4, 2.4), (16.6, .2, 1))], .1))]
    cuelga(r.cuerpo, lam("rey-perfil", [("#E9D3A6", -.2, tunica), (ORO, .4, mancha((-9.6, 24, 1), (16.6, 24, 1), (16.4, 20, 1), (-9.6, 20, 1))), (VIVO, 1, capa), (CANA, 1.7, filo), (TINTA, 1.7, _motas((-24, 3.4), (-18, 2.8), (-12, 2.8), (-6.6, 3.2)), "tinta"), (CANA, 2, cuello), (TINTA, 2, _motas((-5, 44), (1, 46.4), (5, 42.4)), "tinta"), *pies], paso=.36, izq=izq))
    r.cabeza = vacio("cabeza", (s * 1.4 * U, -.0009, 46 * U))
    barba = mancha((8.6, 9.6), (12, 6), (11.4, -1), (7, -7.6), (2, -5), (-1.6, 2), (-1.4, 9), (2.4, 10.6), (4.4, 7.4))
    cuelga(r.cabeza, lam("cara-rey-perfil", [(PIEL, 0, _perfil(1.6, 12.4, 1.42, -2)), (CANA, 1, barba), (CANA, .8, mancha((-6.8, 19), (-9, 12), (-6.6, 5), (-2.4, 4), (-1.2, 9), (-2.4, 14), (0, 20))), (CANA, 1.7, tubo((10.6, 8.6, 2), (6.4, 7.6, 1.9), (3, 9.4, .8))), (TINTA, 0, ovalo(6.2, 14.6, 1, 1.3), "tinta"), (CANA, .8, tubo((4, 17.4, .8), (8, 17.8, .8)))], caja=(-16, -12, 18, 26), paso=.24, izq=izq))
    r.corona = corona((s * .4 * U, 0, 20.4 * U))
    cuelga(r.cabeza, r.corona)
    r.brazos = vacio("brazos", (s * 3 * U, -.0022, 39 * U))
    cuelga(r.brazos, lam("brazos-rey-perfil", [(VIVO, 0, tubo((0, 0, 5), (11, 0, 4.4))), (CANA, .5, losa(14, 0, 4.6, 10.4, 1.8)), (PIEL, -.2, ovalo(18.6, 0, 3.6, 3))], caja=(-8, -10, 26, 10), paso=.3, izq=izq))
    cuelga(r.cuerpo, r.cabeza, r.brazos)
    cuelga(r.p, r.cuerpo)
    return r


# ── los cortesanos ─────────────────────────────────────────────────────
TONOS = [("#DCC59A", "#B08D5C"), ("#C3A06C", "#8A6540"), ("#E8D8B8", "#B99A6C"), ("#A98458", "#6F4F33")]  # casaca y calzón


def _piernas(calzon):
    a, b = tubo((-1.4, 51, 6), (-2.6, 27, 4.2), (-4.4, 6, 2.6)), tubo((1.8, 51, 6), (6.6, 28, 4.1), (9.6, 6, 2.5))
    z = lambda x: mancha((x - 3.6, 0, 1), (x - 3.8, 4.6), (x, 6), (x + 3.4, 4), (x + 8.6, 2.6), (x + 9, 0, 1), (x - .6, 0, 1), (x - 1, 1.2, 1), (x - 1.8, 1.2, 1), (x - 2, 0, 1))
    pan = junta([tubo((-1.4, 51, 6.6), (-2.6, 27, 5.2)), tubo((1.8, 51, 6.6), (6.6, 28, 5.1))], .6)
    return [(CANA, -.3, a), (CANA, 0, b), (calzon, .7, B.corte(pan, 25, 53)), (CUERO, .5, junta([z(-4.4), z(9.6)], .1)), (ORO, .5, junta([losa(-2.2, 4.2, 2.4, 2, .4), losa(11.8, 4.2, 2.4, 2, .4)], .1), "tinta")]


def _torso(abrigo):
    """Con la cintura en (0, 0). Casaca de faldón, chorrera, peluca con coleta y un brazo cruzado sobre la tripa."""
    osc = _mezcla(abrigo, "#000000", .2)
    casaca = mancha((-6.4, 29), (-1, 32.4), (5, 30), (8.4, 23), (8.8, 14), (6.6, 5), (8.6, -4), (10.4, -12, 1), (2, -14), (-7, -19), (-16, -27, 1), (-19, -22, 1), (-11.6, -8), (-7.8, 2), (-8.4, 14), (-9, 23))
    peluca = mancha((11.4, 46.6), (9.4, 51.6), (3, 53.6), (-4, 52), (-8, 46), (-7.6, 38.6), (-4.4, 34.6), (-.6, 36.4), (.2, 42), (3.4, 46), (7.6, 47.8))
    rizos = junta([ovalo(-1.6, 40.4, 3.8, 2.3), ovalo(-1.6, 36, 3.6, 2.2)], .1)
    return [(osc, -1.1, tubo((-2, 25, 3.6), (-11, 17, 3.2), (-17.6, 11, 2.8))), (CANA, -.9, tubo((-17.6, 11, 3), (-19.4, 9.6, 2.8))),
            (PIEL, -.4, junta([_perfil(5.6, 41.8, 1.1, -4), tubo((1, 30, 3.4), (3, 36, 3.2))], 1)), (abrigo, 0, casaca), (CANA, .7, mancha((5, 32), (9, 28), (10.6, 22), (7.4, 18.6), (4.6, 25))),
            (CANA, .4, peluca), (CANA, 1, rizos), (CANA, .6, tubo((-7, 38, 2.2), (-11.4, 31, 2.8), (-11, 22, 1.5))), (CUERO, 1.2, mancha((-7.4, 37.6), (-5.4, 41.6, 1), (-9.4, 41.4, 1), (-7.6, 37.6), (-9.8, 33.6, 1), (-5.8, 34, 1))),
            (TINTA, -.4, arco(9.2, 43.8, 1.5, 200, 340, .5), "tinta"), (osc, 1, tubo((-1.6, 25.6, 4.4), (-5.6, 13.4, 4), (4.4, 10.8, 3.3))), (CANA, 1.4, tubo((5.6, 10.6, 3.6), (7.4, 11.2, 3.4))), (PIEL, .9, tubo((9.2, 11.8, 2.2), (12, 12.8, 1.8)))]


def cortesano(en=(0, 0, 0), izq=False, tono=0, gira=0, escala=1.0):
    """De pie y de perfil. `torso` gira por la cintura: con `reverencia` se dobla hacia donde mira."""
    t = tono % len(TONOS)
    c = SimpleNamespace(p=vacio("cortesano", en, gira), s=-1 if izq else 1, tono=t)
    c.p.scale = (escala,) * 3
    c.torso = vacio("torso", (0, -.0002, 50 * U))
    cuelga(c.torso, lam(f"torso{t}", _torso(TONOS[t][0]), caja=(-30, -34, 24, 60), paso=.4, izq=izq))
    pie = obj("pie", G._pie("pestaña", -7, 17, TONOS[t][1]), None)
    pie.scale.x = c.s
    cuelga(c.p, lam(f"piernas{t}", _piernas(TONOS[t][1]), caja=(-16, -2, 24, 60), paso=.4, izq=izq), c.torso, pie)
    return c


def reverencia(c, *q):
    """(segundo, grados): cuánto se dobla. 0 de pie, 80 la nariz en las rodillas."""
    for t, g in q:
        clave(c.torso, t, rotation_euler=(0, c.s * grados(g), 0))
    ritmo(c.torso, "SINE", "EASE_IN_OUT")
    return c


def dobla(c, t, dura=.36, hasta=80, desde=0, r=None):
    """Una reverencia que se pasa un pelo y se queda abajo, respirando."""
    v = (r or random).uniform(-4, 4)
    return reverencia(c, (t, desde), (t + dura * .72, hasta + 7 + v), (t + dura, hasta - 3 + v), (t + dura * 1.4, hasta + v), (t + dura * 1.4 + 1.2, hasta - 5 + v), (t + dura * 1.4 + 2.4, hasta + v))


# ── el que no se dobla ─────────────────────────────────────────────────
def consejero(en=(0, 0, 0), gira=0, escala=1.0):
    """De frente, de oscuro, con gorguera, los brazos cruzados y la boca recta. Su base es redonda, como la de un tentetieso: `empuja` lo tumba y vuelve."""
    c = SimpleNamespace(p=vacio("consejero", en, gira))
    c.p.scale = (escala,) * 3
    toga = mancha((-11, 79), (-4, 83), (4, 83), (11, 79), (14.4, 62), (14.6, 34), (19, 5), (12, 1.4), (0, 0), (-12, 1.4), (-19, 5), (-14.6, 34), (-14.4, 62))
    osc, cla = "#4B4844", "#6A6660"
    brazos = [tubo((-13, 74, 4.2), (-13.8, 63.6, 4.2), (5, 67.4, 3.4)), tubo((13, 74, 4.2), (13.8, 63, 4.2), (-5, 62, 3.4))]
    pliegues = junta([tubo((x, 54, .5), (x * 1.5, 5, .6)) for x in (-7, 0, 7)], .1)
    c.cuerpo = vacio("cuerpo")
    cuelga(c.cuerpo, lam("consejero", [(osc, 0, toga), ("#33302D", 0, pliegues, "tinta"), (cla, 1, junta(brazos, .2)), ("#33302D", 1, tubo((-8, 64.8, .4), (6, 65, .4)), "tinta"), (PIEL, 1.8, junta([ovalo(8, 68.4, 2.6, 2.2), ovalo(-8, 61.8, 2.6, 2.2)], .1)),
                                       (PIEL, .8, _cara(0, 92.6, 1.12)), (HUESO, 1.6, rizo(0, 82, 11.6, 4.6, 13, .5)), ("#CFC4B2", 1.6, junta([tubo((x, 79, .35), (x * .8, 84.6, .35)) for x in (-8, -5, -2, 2, 5, 8)], .1), "tinta"),
                                       ("#5B4A3E", 1.3, mancha((-6.4, 93), (-6.8, 100), (0, 103), (6.8, 100), (6.4, 93), (5, 97.4), (-5, 97.4))), (osc, 2, mancha((-9.6, 99, 1), (9.6, 99, 1), (8, 105.4), (0, 106.6), (-8, 105.4))),
                                       (TINTA, .8, junta([ovalo(-2.7, 93.4, .85, .75), ovalo(2.7, 93.4, .85, .75)], .1), "tinta"), (TINTA, .8, junta([tubo((-4.6, 95.8, .55), (-1.4, 95.6, .55)), tubo((4.6, 95.8, .55), (1.4, 95.6, .55))], .1), "tinta"), (TINTA, .8, tubo((-2.6, 88, .55), (2.6, 88, .55)), "tinta")], caja=(-24, -2, 24, 112), paso=.3))
    c.pie = obj("pie", G._pie("pestaña", -9, 9, osc))
    cuelga(c.p, c.cuerpo, c.pie)
    return c


def empuja(c, *q, radio=42):
    """(segundo, grados): rueda sobre su base redonda; positivo, hacia la derecha."""
    R = radio * U
    for t, g in q:
        a = grados(g)
        clave(c.cuerpo, t, location=(R * a - R * math.sin(a), 0, R - R * math.cos(a)), rotation_euler=(0, a, 0))
    ritmo(c.cuerpo, "SINE", "EASE_IN_OUT")
    c.pie.hide_render = True
    return c


# ── el trono ───────────────────────────────────────────────────────────
def trono(en=(0, 0, 0), gira=0, escala=1.0, alto=1.0):
    """Un trono enorme para un rey pequeño. El asiento queda a 25 mm (`ASIENTO`) y el respaldo sube a 90."""
    p, m, h = vacio("trono", en, gira), cartulina(ORO, .04), 150 * alto
    p.scale = (escala,) * 3
    f = mancha((-20, 0, 1), (20, 0, 1), (20, h * .72), (17, h * .84), (7, h * .9), (0, h * .97), (-7, h * .9), (-17, h * .84), (-20, h * .72))
    boton = junta([ovalo(x + (6 if j % 2 else 0), h * .30 + j * 11, 1.2) for j in range(int(h * .5 / 11)) for x in (-12, 0, 12) if abs(x + (6 if j % 2 else 0)) < 14], .1)
    cuelga(p, lam(f"respaldo{alto}", [(ORO, 0, f), (VIVO, .7, pon(f, 0, h * .06, .80)), (ORO, 1.2, boton)], (0, .0125, .010), k=.0005, caja=(-26, -2, 26, h + 4), paso=.5),
           caja("asiento", (.040, .025, .009), m, (0, 0, .0105), r=.0008), caja("falda", (.0402, .0252, .0022), cartulina(HONDO), (0, 0, .0136), r=.0003), caja("cojin", (.034, .022, .0055), cartulina(VIVO), (0, -.0008, .0195), r=.0022),
           *[G._palo("pata", (x, y, 0), (x, y, .011), .0014, G.metal("#C99B45", .35, .1), .0021) for x in (-.017, .017) for y in (-.0095, .0095)],
           *[caja("brazo", (.0045, .021, .0028), m, (s * .0185, -.0005, .0345), r=.0008) for s in (-1, 1)], *[G._palo("poste", (s * .0185, y, .019), (s * .0185, y, .035), .0011, G.metal("#C99B45", .35, .1)) for s in (-1, 1) for y in (-.0085, .0075)],
           obj("remate", G._torno("remate-trono", [(.0040 * math.sin(a), .0040 - .0040 * math.cos(a)) for a in [math.pi * i / 16 for i in range(17)]], G.metal("#D9A640", .3, .1), 28), None, (0, .0122, .0095 + h * .97 * .0005)))
    return p


ASIENTO = .025


# ── halagos y estrellas ────────────────────────────────────────────────
CORAZON = junta([mancha((0, -8.4, 1), (7.4, -1.4), (9.2, 4), (5, 7.8), (0, 4.4, 1), (-5, 7.8), (-9.2, 4), (-7.4, -1.4))], .1)
DENTRO = dict(corazon=(VIVO, 1, CORAZON), aspa=(TINTA, 1, junta([tubo((-7, -7, 2.3), (7, 7, 2.3)), tubo((-7, 7, 2.3), (7, -7, 2.3))], .3)),
              raya=("#8D7A66", 0, junta([tubo((-11, 5, 1.1), (10, 5, 1.1)), tubo((-11, 0, 1.1), (11.6, 0, 1.1)), tubo((-11, -5, 1.1), (3.4, -5, 1.1))], .1), "tinta"))


def halago(dentro="corazon", ancho=.022, izq=False, forma="redondo"):
    """Un bocadillo de cartulina: con un corazón (el halago), con rayas (una respuesta) o con un aspa (el argumento en contra). Su origen es la punta."""
    fs, (x, y) = G.GLOBOS[forma]
    c, piso, f, *t = DENTRO[dentro]
    o = lam(f"halago-{forma}-{dentro}", [(CANA, 0, junta(fs, 2.5)), (c, piso, pon(f, -x if izq else x, y, 1.15), *t)], k=.0005, caja=(-32, -3, 32, 50), paso=.35, izq=izq)
    o.scale = (ancho / .022,) * 3
    return o


def cartel(o, alto, en=(0, 0, 0), disco=True):
    """Pone `o` en lo alto de un alambre con su pie. Devuelve el conjunto, que se mueve y gira por el suelo."""
    p = vacio("cartel", en)
    o.location = (0, 0, alto)
    cuelga(p, o, G._palo("alambre", (0, .0011, 0), (0, .0011, alto + .007), .00034, G.metal("#B9BCC0", .3, .08)))
    if disco:
        cuelga(p, obj("disco", G._torno("disco-corte", [(0, 0), (.0040, 0), (.0041, .0003), (.0040, .0006), (0, .0006)], cartulina(TOSTADO), 28), None, (0, .0011, 0)))
    return p


def asoma(p, t, alto, dura=.26, baja=None):
    """Un cartel sale del suelo hasta su sitio, se pasa un pelo y se queda. Con `baja`, se vuelve a hundir en ese segundo."""
    a = Vector(p.location)
    q = [(t, -alto), (t + dura * .7, alto * .10), (t + dura, -alto * .03), (t + dura * 1.4, 0)] if t is not None else [(-1, 0)]
    if baja is not None:
        q += [(baja, 0), (baja + .07, alto * .06), (baja + .24, -alto)]
    for u, z in q:
        clave(p, u, location=(a.x, a.y, a.z + z))
    ritmo(p, "SINE", "EASE_IN_OUT")
    if t is not None:
        esconde(p, t)
    return p


def estrella(radio=.0085):
    """Una estrella de latón de pie, mirando a la cámara."""
    p = vacio("estrella")
    return cuelga(p, G.estrella((0, 0, 0), (90, 0, 0), radio))


def paleta():
    """La paleta del que puntúa, con su estrella. Cuelga del puño: con el brazo en alto queda derecha."""
    return lam("paleta", [("#8A6237", -1, tubo((0, 6, 1.5), (0, -20, 1.5))), (CANA, 0, ovalo(0, -30, 14)), (ORO, 1, estrella5(0, -30, 10.5, .48, 180))], (0, -.0008, -18 * U), caja=(-18, -48, 18, 10), paso=.3)


# ── los demás trastos ──────────────────────────────────────────────────
def anda(o, t0, t1, a, paso=.24, bote=.0035, ladea=5):
    """A saltitos, como lo mueve una mano: de donde está hasta `a` (x, y), entre `t0` y `t1`."""
    p, q = Vector(o.location), Vector((a[0], a[1], o.location.z))
    n = max(1, round((t1 - t0) / paso))
    g = o.rotation_euler.copy()
    for i in range(2 * n + 1):
        u = i / (2 * n)
        e = g.copy()
        e.y = g.y + grados(ladea) * (0 if i % 2 == 0 else (1 if i % 4 == 1 else -1))
        clave(o, t0 + (t1 - t0) * u, location=p.lerp(q, u) + Vector((0, 0, bote if i % 2 else 0)), rotation_euler=e)
    ritmo(o, "SINE", "EASE_IN_OUT")
    return o


def bota(o, t0, t1, alto=.006, paso=.26):
    """Saltos en el sitio, de contento."""
    return anda(o, t0, t1, o.location[:2], paso, alto, 4)


def cae(o, t, hondo=.6):
    """Se hunde en el vacío, cada vez más deprisa."""
    a = Vector(o.location)
    clave(o, -1, location=a)
    for i in range(8):
        u = i / 7
        clave(o, t + .55 * u, location=a - Vector((0, 0, hondo * u * u)))
    ritmo(o, "LINEAR")
    return esconde(o, None, t + .56)


def cayado():
    """El gancho de los teatros, tumbado: el mango sale por la derecha y el gancho abraza lo que haya en su origen."""
    f = tubo((330, 13, 2.2), (4, 13, 2.2), *[(15 * math.cos(grados(a)), 13 * math.sin(grados(a)), 2.2) for a in range(80, 266, 15)], (5, -13.4, 2.1), (9, -10.4, 1.8))
    return lam("cayado", [("#8A6237", 0, f), (ORO, .3, losa(120, 13, 5, 5.6, .6)), (ORO, .3, losa(130, 13, 5, 5.6, .6))], caja=(-20, -20, 336, 20), paso=.5)


def puesto(en=(0, 0, 0), gira=0, escala=1.0):
    """Un puesto de mercado de cartulina, con su toldo a rayas: la idea de negocio. Mide 62 mm."""
    p = vacio("puesto", en, gira)
    p.scale = (escala,) * 3
    c, m, n = cartulina(KRAFT), cartulina(TOSTADO), 7
    cuelga(p, caja("cuerpo", (.050, .022, .019), c, r=.0006), caja("tabla", (.055, .028, .0022), m, (0, 0, .019), r=.0005), *[caja("liston", (.0135, .0006, .013), m, (x, -.0112, .003), r=.0003) for x in (-.0158, 0, .0158)],
           *[G._palo("poste", (x, y, .021), (x, y, z), .0010, G.metal("#C99B45", .35, .1)) for x in (-.024, .024) for y, z in ((-.010, .0475), (.010, .0590))], *[caja("caja", (w, .010, h), cartulina(k), (x, .001, .0212), r=.0005) for x, w, h, k in ((-.015, .011, .009, HUESO), (-.002, .009, .013, TOSTADO), (.013, .013, .007, HUESO))])
    t = vacio("toldo", (0, .012, .0605))
    t.rotation_euler.x = grados(26)
    w = .060 / n
    for i in range(n):
        k = VIVO if i % 2 == 0 else CANA
        x = -.030 + w * (i + .5)
        cuelga(t, caja("raya", (w, .032, .0007), cartulina(k, .02), (x, -.016, 0), r=.0002))
        f = lam(f"onda{i % 2}", [(k, 0, mancha((-w / 2 / U, 0, 1), (w / 2 / U, 0, 1), (w / 2 / U, -9), (0, -14), (-w / 2 / U, -9)))], (x, -.0318, .0006), caja=(-14, -18, 14, 3), paso=.3)
        f.rotation_euler.x = -grados(26)
        cuelga(t, f)
    return cuelga(p, t)


def olla(en=(0, 0, 0), escala=1.0):
    """Una olla de cobre sobre su trébede, con fuego de cartulina debajo. La boca queda a 38 mm. Devuelve (padre, llamas)."""
    p, h = vacio("olla", en), G.metal("#3A3634", .5, .1)
    p.scale = (escala,) * 3
    cobre = G.metal("#B9683C", .28, .1)
    cuelga(p, obj("cazo", G._torno("olla-corte", [(0, 0), (.0185, 0), (.0215, .0016), (.0228, .005), (.0232, .0225), (.0246, .0236), (.0246, .0245), (.0222, .0243), (.0218, .006), (0, .0035)], cobre, 72), None, (0, 0, .0140)),
           obj("caldo", G._torno("caldo-corte", [(0, 0), (.0216, 0), (.0216, .0004), (0, .0006)], cartulina("#D9B26A", .02), 48), None, (0, 0, .0335)),
           *[obj("asa", G._torno("asa-corte", [(0, 0), (.0030, .0002), (.0032, .0050), (0, .0052)], cobre, 24), None, (s * .0230, 0, .0310), (0, s * 90, 0)) for s in (-1, 1)],
           *[G._palo("pata", (.021 * math.cos(a), .021 * math.sin(a), 0), (.018 * math.cos(a), .018 * math.sin(a), .0142), .0011, h) for a in (.7, 2.4, 3.9, 5.5)])
    ll = []
    for i, (x, y, k) in enumerate(((-.010, -.006, .8), (.001, -.010, 1.0), (.011, -.005, .85), (-.004, .006, .9), (.007, .007, .8))):
        o = lam("llama", [(VIVO, 0, mancha((-8, 0, 1), (8, 0, 1), (10, 9), (5, 17), (4, 28, 1), (-1, 20), (-5, 23, 1), (-10, 10))), ("#E0884E", 1, mancha((-4, 0, 1), (4, 0, 1), (5, 6), (0, 14, 1), (-5, 6)))], (x, y, 0), caja=(-14, -2, 14, 32), paso=.35)
        o.scale = (k,) * 3
        cuelga(p, o)
        ll.append(o)
    return p, ll


def gorro():
    """Un gorro de cocinero para un cortesano: va en su torso."""
    return lam("gorro", [(CANA, 1.6, junta([losa(0, 5, 16.5, 9, 1.4), rizo(0, 15, 12, 7.6, 5, .5)], .6)), ("#D8CCB6", 1.6, junta([tubo((x, 9.6, .3), (x * 1.2, 15, .3)) for x in (-4, 0, 4)], .1), "tinta")], (2.4 * U, 0, 47 * U), (0, 6, 0), caja=(-20, -4, 20, 28), paso=.3)


def cofre(en=(0, 0, 0), gira=0):
    """Una caja de cartón con tapa de bisagra. Devuelve (padre, tapa): la tapa se abre con rotation_euler.x negativo."""
    p, c, o = vacio("cofre", en, gira), cartulina(KRAFT), cartulina(ORO, .03)
    W, L, Z, g = .066, .040, .036, .0016
    cuelga(p, caja("fondo", (W, L, g), c, r=.0004), *[caja("largo", (W, g, Z), c, (0, y, 0), r=.0004) for y in (-L / 2, L / 2)], *[caja("corto", (g, L, Z), c, (x, 0, 0), r=.0004) for x in (-W / 2, W / 2)],
           caja("chapa", (.030, .0009, .011), cartulina(HUESO), (0, -L / 2 - .0010, .013), r=.0004), *[caja("cinta", (.0050, L + .0032, .0008), o, (x, 0, -.0002), r=.0002) for x in (-.024, .024)], *[caja("cinta", (.0050, .0009, Z), o, (x, -L / 2 - .0010, 0), r=.0002) for x in (-.024, .024)])
    t = vacio("tapa", (0, L / 2, Z))
    cuelga(t, caja("tapa", (W + .003, L + .003, .0022), c, (0, -L / 2, .0003), r=.0005), caja("labio", (W + .003, .0012, .008), c, (0, -L - .0008, -.0060), r=.0004), *[caja("cinta", (.0050, L + .0042, .0008), o, (x, -L / 2, .0024), r=.0002) for x in (-.024, .024)])
    return cuelga(p, t) and (p, t)


def pergamino():
    """Una hoja escrita (rayas, no letras) con su lacre granate. Su origen es el centro de abajo."""
    r = random.Random(3)
    rayas = junta([tubo((-20, 78 - 9 * i, .9), (-20 + r.uniform(28, 40), 78 - 9 * i, .9)) for i in range(6)], .1)
    return lam("pergamino", [(HUESO, 0, losa(0, 45, 56, 90, 1.5)), ("#7A6A58", 0, rayas, "tinta"), (VIVO, 1, rizo(13, 14, 8, 8, 11, .2)), (HONDO, 1, aro(13, 14, 4.6, .6), "tinta")], caja=(-32, -4, 32, 94), paso=.4)


def pluma():
    """Una pluma de escribir, larga. Su punta está en (0, 0) y sube."""
    v = mancha((0, 14), (6, 26), (9, 46), (7, 68), (1, 84, 1), (-5, 70), (-7, 48), (-5, 28))
    return lam("pluma", [(CANA, 0, v), (TINTA, 1, tubo((0, 0, .5), (0, 14, 1), (1, 80, .5)))], caja=(-14, -2, 14, 90), paso=.35)


# ── el telón ───────────────────────────────────────────────────────────
def telon(c, x0, x1, y, alto, *q, n=9, z=0.0, color=VIVO):
    """Media cortina plegada en acordeón, clavada en `x0`, que llega hasta `x1`. `q`: (segundo, parte del ancho que tapa: 1 cerrada)."""
    s, L = (1 if x1 > x0 else -1), abs(x1 - x0)
    w = L / (n * math.cos(grados(38)))
    p, os = vacio("telon", (x0, y, z)), []
    ma, ga = cartulina(color, .03), cartulina(ORO, .03)
    q = q or ((0, 1),)
    for i in range(n):
        v = vacio("pliegue")
        cuelga(v, caja("pano", (w * 1.01, .0007, alto), ma, r=.0003), caja("galon", (w * 1.01, .0012, alto * .035), ga, (0, 0, alto * .035), r=.0002))
        cuelga(p, v)
        os.append(v)
    for f in range(0, round(c.dura * FPS) + 3):
        t = f / FPS
        i = max([j for j, k in enumerate(q) if k[0] <= t] or [0])
        A, Z = q[i], q[min(i + 1, len(q) - 1)]
        u = 0 if Z[0] <= A[0] else min(1, max(0, (t - A[0]) / (Z[0] - A[0])))
        fr = A[1] + (Z[1] - A[1]) * u * u * (3 - 2 * u)
        d = L * fr / n
        th = math.acos(min(.999, d / w))
        for i, v in enumerate(os):
            b = th + .06 * math.sin(t * 3.1 + i * .9)
            v.location, v.rotation_euler = (s * d * (i + .5), 0, 0), (0, 0, b if i % 2 else -b)
            v.keyframe_insert("location", frame=1 + f)
            v.keyframe_insert("rotation_euler", frame=1 + f)
    for v in os:
        ritmo(v, "LINEAR")
    return p


def barra(x0, x1, y, z):
    m = G.metal("#C99B45", .35, .1)
    return cuelga(vacio("barra"), G._palo("barra", (x0, y, z), (x1, y, z), .0017, m), *[obj("pomo", G._torno("pomo-barra", [(.0036 * math.sin(a), .0036 - .0036 * math.cos(a)) for a in [math.pi * i / 16 for i in range(17)]], m, 28), None, (x, y, z - .0036)) for x in (x0, x1)])
