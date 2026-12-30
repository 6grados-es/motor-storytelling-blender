"""Las escenas de «tu primer agente». Mundo: una oficina de papel de noche. Un portátil de cartulina del que salen brazos que trabajan, y tú, pequeño, de verde apagado, delante.
El amarillo es solo de la IA: la luz de su pantalla, sus brazos y lo que pregunta ella.

Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
import math

from taller import *
from piezas import gente_papel as G
from piezas import p110_brazos as B
from piezas.p110_brazos import AMARILLO, GRIS, JERSEY, OCRE, PIEL, PIZARRA, Brazo, Portatil, brilla, burbuja, carpeta, enciende, escribe, factura, lam, lapiz, mece, monton, noche, pasos, sella, sello, suave, tumbada, va, visible, yo
from piezas.gente_papel import CREMA, HUESO, KRAFT, TINTA, TOSTADO, cartulina, cuelga, junta, losa, ovalo, quita, trota, tubo, vacio

grados = math.radians
ABAJO, ARRIBA = (0, -.25, -1), (0, -.1, 1)


def papel_en(b, v=0, marca=None, gira=90):
    """Una factura cogida por abajo: sale hacia los dedos."""
    return b.lleva(factura(v, marca), (.026, -.0022, 0), (0, gira, 0))


def brazos(c):
    """Una pantalla que es una oficina entera: decenas de brazos sellan, firman, archivan y pasan facturas a la vez. Delante, alguien pequeño que solo le hace una pregunta."""
    noche((0, 0, .07), .78)
    p = Portatil((0, .034, 0), 0, .165)
    D_ = c.dura
    # los de abajo: sellan y firman sobre la mesa
    for i, (x, y, fase) in enumerate(((-.030, -.046, .0), (.022, -.058, .45), (.070, -.040, .2))):
        monton(5 + 2 * i, (x, y, 0, (-5, 4, 9)[i]), 3 + i)
        z = .0010 + .0009 * (5 + 2 * i)
        Brazo(p.boca((-28, 14, 46)[i], 30 + 4 * i), .150, (.2 * (i - 1), 0, 1), .82).lleva(sello()).mueve(D_, sella((x, y + .004, z + .0205), .030, .58, fase), ABAJO)
    # los de los lados: llevan carpetas y facturas de un montón a otro
    for s, z, y, f, v in ((-1, 52, .010, .1, 0), (1, 56, .012, .55, 1), (-1, 70, .030, .7, 2), (1, 40, -.004, .3, 3)):
        b = Brazo(p.boca(s * 50, z), .120, (0, 0, 1), .80)
        b.lleva(carpeta((GRIS, KRAFT)[v % 2]), (.010, -.0022, 0), (0, 90, 0)) if v < 2 else papel_en(b, v)
        b.mueve(D_, va((s * .066, y, .052 + .0006 * z), (s * .094, y - .012, .030 + .0009 * z), 1.05, f, .022), (s * .55, -.1, 1))
    # los de arriba: un abanico que agita papeles, sellos y lápices por encima de la tapa
    for i in range(11):
        a = grados(166 - 15.2 * i)
        r = .088 + (.012 if i % 2 else 0)
        q = (r * math.cos(a) * .98, .030 - .003 * (i % 3), .078 + r * math.sin(a) * .74)
        b = Brazo(p.boca(48 * math.cos(a), 56 + 24 * math.sin(a)), .100 + .02 * (i % 2), ((-1) ** i, 0, .3), .74, "abierta" if i in (4, 8) else "pinza")
        if i in (1, 3, 6, 9):
            papel_en(b, i)
        elif i in (2, 7):
            b.lleva(lapiz(), (.012, -.003, 0), (0, -30, 0))
        elif i in (0, 10, 5):
            b.lleva(sello())
        b.mueve(D_, mece(q, .008, .008, 1.15 + .12 * (i % 3), i * .37), (math.cos(a) * .8, -.15, .35 + math.sin(a)))
    for i in range(6):  # y los del centro, que vienen hacia ti por delante de la pantalla
        a = grados(168 - 31.2 * i)
        q = (.058 * math.cos(a), -.012 - .004 * (i % 2), .066 + (.034 if i % 2 else .048) * math.sin(a))
        b = Brazo(p.boca(20 * math.cos(a), 44 + 12 * math.sin(a)), .070, ((-1) ** i, 0, -.5), .86, "abierta" if i == 3 else "pinza")
        if i in (0, 4, 6):
            papel_en(b, i + 1)
        elif i in (1, 5):
            b.lleva(sello())
        elif i == 2:
            b.lleva(lapiz(), (.012, -.003, 0), (0, -20, 0))
        b.mueve(D_, mece(q, .006, .008, 1.35 + .1 * (i % 3), i * .29), (math.cos(a), -.25, .3 + math.sin(a)))
    # facturas en el aire, de una mano a otra
    for i in range(5):
        o = factura(i)
        t0 = -.7 + .62 * i
        A, Z = Vector((-.075 + .036 * i, -.020, .115)), Vector((.06 - .034 * i, -.028, .10))
        for n in range(9):
            u = n / 8
            clave(o, t0 + 1.1 * u, location=A.lerp(Z, u) + Vector((0, 0, .05 * 4 * u * (1 - u))), rotation_euler=(.5 * math.sin(5 * u + i), 2.4 * u + i, .6 * math.cos(4 * u)))
        ritmo(o, "LINEAR")
        visible(o, (-2, False), (t0, True), (t0 + 1.1, False))
    yo("pregunta", (-.058, -.104, 0), 0, .046)
    g = burbuja((-.060, -.099, 0), "pregunta", "redondo", .0480, .026, HUESO)
    G.balancea(g, -.2, 6, 3.6, .8)
    rodada(c, (.034, -.560, .140), (0, 0, .100), 52, 10, (0, -.03, .06), empuje=.09, lado=-.05)


def trabajo(c):
    """Un edificio de oficinas a las tantas: se encienden las ventanas y en todas hay brazos trabajando. Son los agentes."""
    noche((0, 0, .10), .62)
    xs, zs = (-44, 0, 44), (84, 134, 184, 234)
    hueco = [losa(x, z, 34, 35, 1) for x in xs for z in zs]
    puerta = losa(0, 26, 28, 44, 1)
    lam("fachada", [(PIZARRA, 0, quita(losa(0, 134, 152, 268, 2), *hueco, puerta)), (B._mezcla(PIZARRA, "#FFFFFF", .12), 1, junta([losa(0, z, 156, 3.4, .8) for z in (55, 109, 159, 209, 262)], .1)),
                    (HUESO, 1, junta([quita(losa(x, z, 38, 39, 1.4), losa(x, z, 33, 34, 1)) for x in xs for z in zs], .1))], caja_=(-84, -4, 84, 274), paso=.7)
    caja("fondo", (.150, .002, .266), cartulina("#232B34"), (0, .036, 0))
    caja("tejado", (.156, .040, .004), cartulina(PIZARRA), (0, .018, .268))
    for s in (-1, 1):
        caja("lado", (.002, .036, .266), cartulina(PIZARRA), (s * .075, .018, 0))
    for z in (57, 109, 159, 209):
        caja("forjado", (.150, .036, .002), cartulina("#39434D"), (0, .018, z * .001))
    m = brilla(fuerza=.6)
    caja("puerta", (.028, .001, .044), m, (0, .010, .004), r=.0002)
    lam("marco-puerta", [(HUESO, 0, quita(losa(0, 25, 33, 48, 1), losa(0, 23, 27, 46, 1)))], (0, -.0016, 0))
    orden = (1, 5, 3, 7, 0, 4, 8, 2, 10, 6, 9, 11)
    for i, (z, x) in enumerate([(z, x) for z in zs for x in xs]):
        k = orden.index(i)
        t = -1 if k < 5 else .10 + .16 * (k - 5)
        m = brilla((1, .60, .10, 1), .34, "#B87A00")
        enciende(m, (0, .34 if t < 0 else .01), (max(.01, t), .34 if t < 0 else .01), (max(.02, t) + .07, .6), (max(.03, t) + .2, .34))
        caja("luz", (.040, .0008, .044), m, (x * .001, .030, (z - 22) * .001), r=.0001)
        l = foco((x * .001, .012, (z + 16) * .001), (x * .001, .010, (z - 16) * .001), .028, .02, 3000, nombre="lampara")
        l.data.color = (1, .74, .28)
        l.data.energy = .002 if t > 0 else .028
        l.data.keyframe_insert("energy", frame=1 + max(0, t) * FPS)
        l.data.energy = .028
        l.data.keyframe_insert("energy", frame=1 + (max(0, t) + .1) * FPS)
        caja("mesa", (.034, .016, .0016), cartulina(KRAFT), (x * .001, .010, (z - 12.4) * .001), r=.0002)
        for j in range(3):
            S = (x * .001 + (-.011, .011, .002)[j], .016 + .002 * j, (z - 15) * .001)
            f = i * .37 + j * .29
            b = Brazo(S, (.040, .036, .044)[j], ((-1, 1, 1)[j], 0, .4), .40)
            q = Vector((x * .001, 0, z * .001))
            if j == 0:
                b.lleva(sello()).mueve(c.dura, sella(q + Vector((-.005, -.002, -.0005)), .009, .5, f), ABAJO, 3)
            elif j == 1:
                papel_en(b, i + j).mueve(c.dura, mece(q + Vector((.010, -.010, .001)), .003, .004, 1.3, f), (.3, -.2, 1), 3)
            else:
                (papel_en(b, i) if i % 2 else b.lleva(lapiz(), (.012, -.003, 0), (0, 20, 0))).mueve(c.dura, mece(q + Vector((-.002, -.012, .004)), .004, .004, 1.1, f), (-.6, -.2, 1), 3)
    yo("pregunta", (-.056, -.050, 0), 0, .034)
    recorrido(c, (-.01, (.070, -.630, .075), (0, 0, .134), (0, 0, .12)), (c.dura + .3, (.026, -.565, .110), (0, 0, .163), (0, 0, .14)), lente=50, f=9)


def descarga(c):
    """La flecha de descarga, de cartulina y tan alta como tú, baja por su hilo hasta su bandeja y el portátil del escritorio se enciende."""
    noche((0, 0, .06), .75)
    t = max(.62, c.en("ChatGPT") - .10)
    p = Portatil((0, .034, 0), -7, .170)
    p.prende((0, .03), (t, .03), (t + .08, 1.25), (t + .26, 1))
    f = vacio("flecha", (0, 0, 0), -7)
    cuelga(f, lam("flecha", [(B.OCRE, -1, junta([losa(0, 34, 17, 36, 1.5), G.mancha((-22, 20, 1), (22, 20, 1), (0, -4, 1))], .5)), (AMARILLO, 0, junta([losa(0, 34, 15, 35, 1.2), G.mancha((-20, 19, 1), (20, 19, 1), (0, -2, 1))], .5))], (0, 0, 0), k=.00125, h=2.2))
    cuelga(f, *[G.hilo([(s * .0015, .001, .0625), (s * .36, .001, .098)], .0005, KRAFT, 0) for s in (-1, 1)])
    z0 = .034
    for u, z in ((-.2, .050), (t - .10, .010), (t, 0), (t + .09, .0055), (t + .19, 0), (c.dura + .2, 0)):
        clave(f, u, location=(-.002, -.006, z0 + z))
    ritmo(f, "SINE", "EASE_IN_OUT")
    b = lam("bandeja", [(HUESO, 0, junta([tubo((-31, 24, 4.2), (-31, 4, 4.2), (31, 4, 4.2), (31, 24, 4.2))], .3))], (-.002, -.012, .010), (0, 0, -7), k=.00115, h=5)
    for u, z in ((t - .04, .010), (t + .03, .0072), (t + .14, .010)):
        clave(b, u, location=(-.002, -.012, z))
    a = yo("cruzados", (.066, -.066, 0), -10, .048)
    trota(a, t, t + .5, (.064, -.066))
    monton(9, (-.070, -.050, 0, 16), 4)
    rodada(c, (-.150, -.520, .205), (.004, 0, .064), 52, 8, (0, -.01, .05), empuje=.13, lado=.045)


def codigo(c):
    """Tres puertas: charlar, dibujar y la del código. Eliges la tercera, se abre de luz y de dentro asoman las manos."""
    noche((.01, 0, .05), .72)
    t, ag = c.en("código"), c.en("agentes")
    X = (-52, 0, 52)
    lam("pared", [(PIZARRA, 0, quita(losa(0, 52, 176, 118, 1.5), *[losa(x, 40, 41, 80, .8) for x in X])), (HUESO, 1, junta([quita(losa(x, 41.5, 47, 86, 1.2), losa(x, 38, 41, 84, .8)) for x in X], .1))], caja_=(-92, -9, 92, 114), paso=.6)
    m = brilla(fuerza=.02)
    enciende(m, (t - .20, .02), (t + .10, .7), (c.dura, .7))
    caja("dentro", (.048, .001, .088), m, (.052, .030, 0), r=.0001)
    for s in (-1, 1):
        caja("jamba", (.001, .030, .084), cartulina(OCRE), (.052 + s * .0215, .015, 0), r=.0001)
    l = foco((.052, .006, .079), (.045, -.09, 0), .26, .035, 2300, .06, "puerta")
    l.data.color, l.visible_camera = (1, .70, .22), False
    for u, w in ((t - .20, .004), (t + .14, .26)):
        l.data.energy = w
        l.data.keyframe_insert("energy", frame=1 + u * FPS)
    signo = [
        [(HUESO, 1, G.pon(quita(G.junta(G.GLOBOS["redondo"][0], 2.5), *[ovalo(x, 24, 2.5) for x in (-9, 0, 9)]), 0, -14, .62))],
        [(HUESO, 1, quita(losa(0, 0, 27, 21, 1.6), losa(0, 0, 23, 17, .8))), (HUESO, 1, G.mancha((-11, -8, 1), (11, -8, 1), (11, -3.4, 1), (6, 2.4, 1), (1.6, -2.6, 1), (-4.4, 4.2, 1), (-11, -4, 1))), (HUESO, 1, ovalo(5.6, 5, 2.1))],
        [(HUESO, 1, junta([tubo((-7, 7, 1.7), (-14, 0, 1.7), (-7, -7, 1.7))], .1)), (HUESO, 1, junta([tubo((7, 7, 1.7), (14, 0, 1.7), (7, -7, 1.7))], .1)), (HUESO, 1, tubo((-2.8, -8.4, 1.6), (2.8, 8.4, 1.6)))]]
    for i, x in enumerate(X):
        h = vacio("bisagra", ((x + 20) * .001, .0005, .0012))
        cuelga(h, lam("puerta", [(GRIS, 0, losa(-20, 39, 39.4, 77, .8))], caja_=(-44, -2, 4, 82)), lam(f"signo{i}", signo[i], (-.020, .0002, .050)), obj("pomo", G._torno("pomo110", [(0, 0), (.0022, 0), (.0026, .0014), (.0014, .0028), (0, .003)], G.metal("#D0A558", .3, .1), 24), None, (-.035, -.0018, .034), (90, 0, 0)))
        if i == 2:
            for u, g in ((0, 0), (t - .22, 0), (t + .20, 118), (t + .38, 108), (c.dura + .1, 112)):
                clave(h, u, rotation_euler=(0, 0, grados(g)))
            ritmo(h, "SINE", "EASE_IN_OUT")
    a = yo("pregunta", (-.030, -.060, 0), 0, .046)
    trota(a, -.1, t - .1, (.008, -.050))
    for i, (sx, sz, q, d) in enumerate(((24, 42, (.044, -.026, .062), (.1, -.2, 1)), (81, 36, (.063, -.032, .052), (-.1, -.3, 1)), (26, 16, (.046, -.044, .027), (.8, -.3, .6)))):
        t0 = t + .16 + .13 * i
        Brazo((sx * .001, .016, sz * .001), .062, (0, 0, -1), .74, "abierta").mueve(c.dura, mece(q, .006, .003, 1.9, i * .3), d, crece=(t0, .30))
    recorrido(c, (-.01, (-.060, -.430, .072), (-.006, 0, .058), (0, 0, .05)), (t - .1, (-.030, -.420, .072), (.004, 0, .058), (.02, 0, .05)), (c.dura, (.000, -.350, .068), (.026, 0, .057), (.045, -.01, .05)), lente=50, f=9)


def micro(c):
    """Le hablas a un micrófono tan alto como tú: se enciende y le sueltas el problema, un enredo. Detrás, un brazo amarillo toma nota."""
    noche((0, 0, .05), .72)
    t = c.en("micrófono")
    p = Portatil((.030, .105, 0), -12, .150)
    k = monton(4, (-.004, .012, 0, -8), 6)
    Brazo(p.boca(-26, 44), .118, (-1, 0, .8), .80).lleva(lapiz(), (.012, -.003, 0), (0, 14, 0)).mueve(c.dura, escribe((-.002, .018, .0222), .008, 1.8), (-.3, -.35, -1))
    G.microfono((.022, -.030, 0), 0, .066, None, 36, 2.6)
    m = brilla(fuerza=.02)
    enciende(m, (0, .05), (t, .05), (t + .06, 1.6), (t + .22, .9))
    v = vacio("aro", (.022, -.030, .066))
    v.rotation_euler.y = grados(-36)
    r = .0036 * 2.6
    cuelga(v, obj("aro", G._torno("aro110", [(r * 1.0, -.0022), (r * 1.20, -.0018), (r * 1.20, .0014), (r * 1.0, .0018)], m, 56), None))
    a = yo("pregunta", (-.036, -.032, 0), 0, .074)
    f = G.figura(a)
    for i in range(12):
        clave(f, i * .28, rotation_euler=(grados(-1.2), grados((2.4, -1.2)[i % 2]), 0))
    ritmo(f, "SINE", "EASE_IN_OUT")
    g = burbuja((-.030, -.027, 0), "nudo", "nube", .0820, .050, HUESO)
    G.salta(g, c.en("cuentas") - .12, .8)
    visible(g, (-1, False), (c.en("cuentas") - .10, True))
    rodada(c, (.026, -.430, .070), (.001, 0, .068), 52, 8, (0, -.03, .06), empuje=.12, lado=-.04)


def malo(c):
    """El agente que te sale si se lo pides a la primera: sella la mesa, tira las facturas por encima del hombro y al final se le caen los brazos."""
    noche((0, 0, .05), .72)
    t = c.en("malo") - .16
    p = Portatil((.012, .040, 0), 10, .150, -13)
    p.prende((0, 1), (t - .3, 1), (t - .22, .35), (t - .14, .9), (t - .04, .25), (t + .1, .30))
    k = t - .02
    def rinde(f, suelo, d0, d1=(0, -1, -.35), dt=0.0):
        S = Vector(suelo)
        return (lambda u: f(u) if u < k + dt else Vector(f(k + dt)).lerp(S, min(1, ((u - k - dt) / .26)) ** 2) if u < k + dt + .26 else S + Vector((0, 0, .004 * abs(math.sin((u - k - dt) * 14)) * math.exp(-6 * (u - k - dt - .26))))), (lambda u: Vector(d0).lerp(Vector(d1), suave((u - k - dt) / .26)))
    q = [((-50, 34), (-.050, -.034, .0215), .040, ABAJO, sello(), .130, sella((-.050, -.034, .0215), .040, .40, .1)),
         ((-18, 60), (-.010, -.050, .004), .0, ARRIBA, None, .140, mece((-.026, -.010, .122), .020, .010, 1.7, .2)),
         ((24, 66), (.034, -.058, .004), .0, ARRIBA, None, .140, mece((.036, -.008, .128), .018, .012, 1.9, .6)),
         ((52, 36), (.080, -.036, .004), .0, (.6, -.2, .7), None, .120, mece((.092, .000, .066), .010, .022, 2.3, .1)),
         ((4, 40), (.062, -.074, .004), .0, (.2, -.5, -1), lapiz(), .150, mece((.024, -.060, .034), .026, .010, 1.6, .0))]
    for i, (s, suelo, _, d, o, L, f) in enumerate(q):
        b = Brazo(p.boca(*s), L, ((-1) ** i * .7, 0, .8), .84, "pinza" if o or i == 1 else "abierta")
        if o:
            b.lleva(o, *(((.012, -.003, 0), (0, 14, 0)) if i == 4 else ((0, 0, 0),)))
        F, W = rinde(f, (suelo[0], suelo[1], .004 + .002 * i), d, (.25 * (i - 2), -1, -.05), .05 * i)
        b.mueve(c.dura, F, W)
    r = random.Random(4)
    for i in range(16):  # facturas volando por encima del hombro
        o = factura(i % 6)
        t0 = -.7 + .16 * i
        A = Vector((r.uniform(-.03, .05), -.010, .135))
        Z = Vector((r.uniform(-.095, .100), r.uniform(-.120, .010), .0010 + .0004 * i))
        g = [r.uniform(-3, 3) for _ in range(3)]
        for n in range(11):
            u = n / 10
            w = u * u
            clave(o, t0 + .95 * u, location=A.lerp(Z, u) + Vector((0, 0, .055 * 4 * u * (1 - u))), rotation_euler=(g[0] * (1 - w) - math.pi / 2 * w, g[1] * (1 - w), g[2]))
        ritmo(o, "LINEAR")
        visible(o, (-3, False), (t0, True))
    yo("manos", (-.054, -.086, 0), 12, .052)
    rodada(c, (-.040, -.520, .125), (.002, 0, .062), 52, 8, (0, -.03, .04), empuje=.10, lado=.06)


def entrevista(c):
    """Los dos sentados, frente a frente, bajo una lámpara: el que pregunta es el portátil. Con su libreta, y las preguntas le van saltando."""
    noche((0, 0, .05), .42)
    foco((-.01, -.12, .30), (0, 0, .03), 1.5, .06, 5200, nombre="flexo")
    s = 1.78
    a = G.silla((-.046, 0, 0))
    a.scale = (s,) * 3
    y = yo("sentado", (-.046, 0, .0118 * s - 27 * .00080), 0, .080, pie=False)
    asiento = .0232
    m = G._veta("#8A5B3A", "x")
    q = vacio("taburete", (.040, .004, 0), -52)
    cuelga(q, caja("asiento", (.060, .046, .0030), m, (0, 0, asiento - .0030), r=.0010), caja("travesano", (.046, .0022, .0022), m, (0, -.017, .0085), r=.0005), *[G._palo("pata", (x * .0265, y * .0195, 0), (x * .022, y * .016, asiento - .002), .0017, m) for x in (-1, 1) for y in (-1, 1)])
    p = Portatil((.040, .004, asiento), -52, .062, -12, 1.5)
    # se inclina hacia ti cuando pregunta
    t = c.en("entreviste")
    Brazo(p.boca(-36, 40, 0), .046, (0, -.6, -1), .42).lleva(libreta(), (.012, -.003, 0), (0, 10, 0)).mueve(c.dura, mece((.004, -.022, .040), .0010, .0012, .7), (-.7, -.2, .5))
    Brazo(p.boca(30, 44, 0), .062, (.6, -.5, -1), .42).lleva(lapiz(), (.012, -.003, 0), (0, 10, 0)).mueve(c.dura, escribe((.014, -.031, .050), .0035, 2.4), (-1, -.1, -.35))
    for i, (u, x, z, w, f) in enumerate(((-.40, .030, .078, .028, "redondo"), (t - .05, .004, .092, .030, "ovalo"), (c.en("preguntas") - .10, .048, .104, .027, "cuadro"), (c.en("necesites") - .10, -.018, .116, .024, "redondo"))):
        g = burbuja((x, .030 + .004 * i, 0), "pregunta", f, z, w)
        G.salta(g, u, .7)
        visible(g, (-1, False), (u + .03, True)) if u > 0 else None
    f = G.figura(y)
    for u, g in ((0, 0), (t, 0), (t + .25, -3.4), (t + .6, -1.6), (c.dura + .1, -3)):
        clave(f, u, rotation_euler=(grados(-1.2), grados(g), 0))
    ritmo(f, "SINE", "EASE_IN_OUT")
    rodada(c, (.004, -.470, .060), (-.002, 0, .064), 55, 8, (0, -.01, .05), empuje=.08, lado=-.045)


def libreta():
    p = vacio("libreta")
    return cuelga(p, lam("libreta", [(OCRE, -1, losa(10, 0, 26, 34, 1.4)), (HUESO, 0, losa(10, 0, 23, 31, .8)), ("#8B8276", 1, junta([tubo((2, 9 - 4.4 * i, .5), (17 - 3 * (i % 2), 9 - 4.4 * i, .5)) for i in range(5)], .1), "tinta")], h=1.0))


def quiero(c):
    """Tú, con las manos en la cabeza, al pie de una torre de facturas que se dobla y empieza a caerse."""
    noche((0, 0, .08), .85)
    t, r = c.en("facturas") - .12, random.Random(3)
    N, paso = 190, .00086
    for i in range(N):
        h = i / N
        x, y, g = r.uniform(-.0028, .0028), r.uniform(-.0028, .0028), r.uniform(-16, 16)
        o = tumbada(factura(r.randrange(6)), (0, 0, 0), g)
        cae = i - (N - 26)
        for n in range(0, round(c.dura * FPS) + 8, 5):
            u = n / FPS
            am = .020 + .020 * suave(u / max(.3, t))
            dx = h ** 1.8 * am * math.sin(2.1 * u + .5) + .004 * math.sin(h * 9) * h
            en, gi = Vector((.012 + x + dx, .010 + y, .0008 + paso * i)), (grados(-90), grados(dx * 260 * h), grados(g))
            t0 = t - .30 + .03 * (25 - cae)
            if cae >= 0 and u > t0:  # las de arriba resbalan
                w = u - t0
                en += Vector(((.05 + .003 * cae) * w + .03 * w * w, -.05 * w, -.55 * w * w))
                gi = (gi[0] + (cae % 5 - 2) * w, gi[1] + (1.5 + .2 * (cae % 4)) * w, gi[2])
                en.z = max(.002 + .0006 * cae, en.z)
            clave(o, u, location=en, rotation_euler=gi)
        ritmo(o, "LINEAR")
    for q in ((-.062, .040, 0, 14, 60, 1), (.074, .052, 0, -20, 84, 2), (-.028, .080, 0, 8, 110, 5), (.066, -.030, 0, 30, 16, 6)):
        monton(q[4], q[:4], q[5], .00086)
    for i in range(9):
        tumbada(factura(i % 6), (r.uniform(-.09, .09), r.uniform(-.09, -.045), .0006 + .0003 * i), r.uniform(-60, 60))
    a = yo("manos", (-.036, -.040, 0), 10, .052)
    f = G.figura(a)
    for i in range(10):
        clave(f, i * .27, rotation_euler=(grados(-1.2), grados((3, -3)[i % 2]), 0))
    ritmo(f, "SINE", "EASE_IN_OUT")
    rodada(c, (-.050, -.470, .036), (.004, 0, .088), 50, 9, (0, -.02, .06), empuje=.09, lado=.04, sube=.012)


def cajones(c):
    """Dónde están las facturas: los brazos abren un cajón, otro, y en el tercero están todas."""
    noche((0, 0, .07), .72, False)
    w, h, C, F = .044, .034, 4, 4
    caja("mueble", (C * w + .008, .070, F * h + .010), cartulina(PIZARRA, .02), (0, .036, 0), r=.0008)
    t3 = c.en("almacenadas")
    abre = {(2, 3): (-.06, .30, .026, 0), (2, 1): (.38, .72, .028, 1), (1, 2): (t3 - .24, t3 + .10, .040, 2)}
    for i in range(C):
        for j in range(F):
            x, z = (i - (C - 1) / 2) * w, .004 + j * h
            d = vacio("cajon", (x, 0, z))
            fr = cartulina(GRIS if (i + j) % 3 else "#61707C", .05)
            cuelga(d, caja("frente", (w - .003, .0034, h - .003), fr, (0, -.0010, .0010), r=.0007), lam("tarjetero", [(HUESO, 0, losa(0, 0, 15, 6.4, .6)), ("#8B8276", 1, tubo((-4.6, 0, .55), (4, 0, .55)), "tinta")], (0, -.0028, h * .66), h=.5),
                   G._palo("tirador", (-.0062, -.0070, h * .30), (.0062, -.0070, h * .30), .0011, G.metal("#C9A04E", .3)), *[G._palo("tope", (s * .0055, -.0026, h * .30), (s * .0055, -.0072, h * .30), .0008, G.metal("#C9A04E", .3)) for s in (-1, 1)])
            if (i, j) in abre:
                t0, t1, sale, n = abre[i, j]
                m = cartulina("#39434D")
                cuelga(d, *[caja("costado", (.0012, .050, h - .012), m, (s * (w / 2 - .003), .026, .002), r=.0002) for s in (-1, 1)], caja("suelo", (w - .006, .050, .0010), m, (0, .026, .0016), r=.0002))
                if n == 2:
                    for k in range(15):
                        o = factura(k % 6)
                        o.location, o.parent = (.0010 * math.sin(k * 2.2), .004 + .0026 * k, .020 + .0014 * math.sin(k * 1.7)), d
                        o.rotation_euler = (grados(8), 0, 0)
                        for u, dz in ((t1 - .12, 0), (t1 + .10 + .02 * k, .013), (t1 + .26 + .02 * k, .010)):
                            clave(o, u, location=(o.location.x, o.location.y, .017 + .0014 * math.sin(k * 1.7) + dz))
                elif n == 1:
                    o = carpeta(KRAFT)
                    o.location, o.parent = (0, .010, .004), d
                for u, y in ((t0, 0), (t1, -sale), (t1 + .12, -sale * .95), (c.dura + .3, -sale * .97)):
                    clave(d, u, location=(x, y, z))
                ritmo(d, "SINE", "EASE_IN_OUT")
                s = (1, 1, -1)[n]
                asa = Vector((x + .001 * s, -.0055, z + h * .30))
                S = ((.165, -.100, .118), (.150, -.130, .010), (-.150, -.130, .040))[n]
                def f(t, t0=t0, t1=t1, sale=sale, asa=asa, S=Vector(S)):
                    y = sale * suave((t - t0) / (t1 - t0))
                    lejos = 1 - suave((t - t0 + .34) / .30)
                    return (asa + Vector((0, -y, 0)) - (asa - S).normalized() * .017).lerp(S, lejos * .5)
                Brazo(S, .215, (0, -.4, 1 if n != 2 else -1), 1.0).mueve(c.dura, f)
    foco((-.10, -.24, .22), (0, 0, .08), .6, .08, 5000, nombre="frente")
    rodada(c, (-.080, -.430, .150), (-.002, 0, .104), 52, 9, (0, -.02, .09), empuje=.13, lado=.05)


def informe(c):
    """El informe, como un desplegable: dos brazos lo sujetan y las barras se levantan de una en una."""
    noche((0, 0, .06), .85)
    t = c.en("informe")
    p = vacio("informe", (0, 0, .016))
    p.rotation_euler.x = grados(-7)
    cuelga(p, lam("hoja-informe", [(KRAFT, -1, losa(0, 56, 124, 122, 2)), (HUESO, 0, losa(0, 56, 118, 116, 1.2)), (PIZARRA, 1, junta([losa(-24, 103, 56, 6.4, 1)], .1)), ("#8B8276", 1, junta([losa(-30, 93, 44, 2, .8), losa(38, 103, 22, 2, .8), losa(38, 98, 22, 2, .8)], .1), "tinta"), (PIZARRA, 1, losa(0, 13, 104, 1.8, .4))], caja_=(-66, -9, 66, 122), paso=.6))
    for i, (h, col) in enumerate(((20, GRIS), (33, GRIS), (27, GRIS), (46, GRIS), (64, AMARILLO))):
        b = vacio("bisagra", ((-42 + 21 * i) * .001, -.0032, .0142))
        cuelga(b, lam(f"barra{h}", [(col, 0, losa(0, h / 2, 14.5, h, .6)), (B._mezcla(col, "#000000", .16), 1, losa(0, h - 2, 14.5, 4, .6))], caja_=(-9, -2, 9, 70)))
        u = -.25 + (t + .28) * i / 4
        for v, g in ((u, 88), (u + .24, -9), (u + .36, 5), (u + .48, 0)):
            clave(b, v, rotation_euler=(grados(g), 0, 0))
        ritmo(b, "SINE", "EASE_IN_OUT")
        cuelga(p, b)
    for u, z in ((0, .010), (.5, .017), (c.dura, .015)):
        clave(p, u, location=(0, 0, z))
    for s in (-1, 1):
        Brazo((s * .160, -.050, .040), .180, (s, 0, -.5), 1.15).mueve(c.dura, lambda t, s=s: Vector((s * .0705, .0062, .088 + .010 * suave(t / .5) - .002 * t)), (-s, 0, .12))
    yo("arriba", (-.052, -.090, 0), 12, .046)
    rodada(c, (.060, -.480, .060), (0, 0, .074), 52, 9, (0, -.01, .06), empuje=.10, lado=-.045)


def clics(c):
    """Cuatro teclas enormes. Saltas de una a otra y a cada pisotón salen más brazos de la pantalla: a la cuarta, el agente está entero."""
    noche((0, 0, .06), .70)
    p = Portatil((0, .064, 0), 0, .165, teclas=False)
    T = (-.25, .60, 1.32, 2.02)
    p.prende((-.3, .30), *[q for i, t in enumerate(T) for q in ((t + .05, .6 + .28 * i), (t + .2, .42 + .20 * i))])
    X = [(-.0585 + .039 * i) for i in range(4)]
    Y = -.030
    for i, (x, t) in enumerate(zip(X, T)):
        k = vacio("tecla", (x, Y, 0))
        cuelga(k, caja("tapa", (.0335, .0335, .0120), cartulina(HUESO, .03), (0, 0, .0045), r=.0030), caja("hoyo", (.0255, .0255, .0006), cartulina(CREMA, .03), (0, 0, .0163), r=.0002))
        for u, z in ((t - .03, 0), (t + .03, -.0050), (t + .16, -.0040), (t + .40, -.0040)):
            clave(k, u, location=(x, Y, z))
        m = brilla(fuerza=.01, base="#4C4636")
        enciende(m, (min(0, t), .01), (t, .01), (t + .05, 1.4), (t + .3, .8))
        caja("aro", (.0365, .0365, .0034), m, (x, Y, 0), r=.0010)
    a, b, w = yo("salta", (0, 0, 0), 0, .062, False), yo("arriba", (0, 0, 0), -4, .062, False), []
    z0 = .0125
    P = [(X[0] - .030, T[0] - .5)] + list(zip(X, T))
    for (x0, t0), (x1, t1) in zip(P, P[1:]):
        sale = t0 + .20
        for n in range(9):
            u = n / 8
            clave(a, sale + (t1 - sale) * u, location=(x0 + (x1 - x0) * u, Y, z0 + .034 * 4 * u * (1 - u)), rotation_euler=(0, grados(-8 + 16 * u), 0))
        w += [(sale, True), (t1, False)]
        clave(b, t1, location=(x1, Y, z0)), clave(b, t1 + .19, location=(x1, Y, z0))
    ritmo(a, "LINEAR"), ritmo(b, "CONSTANT")
    visible(a, (-1, False), *w)
    visible(b, (-1, False), *[(t, not v) for t, v in w])
    f = G.figura(b)
    for i, t in enumerate(T):
        clave(f, t, scale=(1.06, 1, .86)), clave(f, t + .10, scale=(1, 1, 1.03)), clave(f, t + .18, scale=(1, 1, 1))
    clave(f, T[3] + .35, rotation_euler=(0, grados(7), 0)), clave(f, T[3] + .55, rotation_euler=(0, grados(-7), 0)), clave(f, T[3] + .75, rotation_euler=(0, grados(6), 0))
    S = [(0, -52, 34, (-.098, .012, .056), (-1, -.2, .55), "sello"), (0, 52, 34, (.098, .012, .056), (1, -.2, .55), "carpeta"),
         (1, -44, 62, (-.090, .040, .108), (-.8, -.1, 1), "papel"), (1, 44, 62, (.090, .040, .108), (.8, -.1, 1), "lapiz"),
         (2, -24, 74, (-.050, .046, .146), (-.4, -.1, 1), "lapiz"), (2, 24, 74, (.050, .046, .146), (.4, -.1, 1), "papel"),
         (3, -6, 78, (-.014, .040, .160), (-.12, -.1, 1), "sello"), (3, 14, 58, (.018, .030, .132), (.2, -.2, 1), "mano"), (3, -30, 48, (-.056, .018, .086), (-.6, -.3, 1), "mano"), (3, 34, 48, (.056, .018, .086), (.6, -.3, 1), "papel")]
    for i, (n, x, z, q, d, que) in enumerate(S):
        B_ = Brazo(p.boca(x, z), .105, (-1 if x < 0 else 1, 0, -.1), .82, "abierta" if que == "mano" else "pinza")
        if que == "papel":
            papel_en(B_, i)
        elif que == "carpeta":
            B_.lleva(carpeta(GRIS), (.010, -.0022, 0), (0, 90, 0))
        elif que != "mano":
            B_.lleva(*((sello(),) if que == "sello" else (lapiz(), (.012, -.003, 0), (0, 0, 0))))
        t0 = T[n] + .05 + .03 * (i % 2)
        B_.mueve(c.dura, mece(q, .006, .007, 1.5, i * .31), d, crece=(t0, .26))
        for o in B_.m.children_recursive:
            visible(o, (-1, False), (t0, True))
    rodada(c, (.030, -.545, .160), (0, 0, .084), 52, 9, (0, -.02, .06), empuje=.09, lado=-.05)


def mano(c):
    """De forma humana: tu mano y la suya se encuentran y se dan un apretón."""
    noche((0, 0, .06), .85)
    t = c.en("IA") + .16
    k = .00125
    cj = (-120, -40, 60, 40)
    a, b = vacio("tuya", (0, 0, .072)), vacio("suya", (0, .0012, .072))
    manga = lambda col, col2, p0: [(col, p0, junta([tubo((-118, -22, 17), (-34, -4, 13))], .1)), (HUESO, p0 + .5, G.pon(losa(0, 0, 11, 31, 2), -34, -4.4, 1, 12)), (col2, p0 + 1.2, G.pon(losa(0, 0, 6, 34, 2), -41.6, -6, 1, 12))]
    dorso = lambda: junta([G.mancha((-32, 8), (-14, 13.4), (4, 11.6), (11, 5), (11.6, -6), (5, -13), (-12, -13), (-31, -11))], .1)
    # la tuya, delante: el dorso, los dedos por detrás de la suya y el pulgar por encima
    cuelga(a, lam("mano-tuya", [(PIEL, 1, dorso()), (PIEL, -1.2, junta([tubo((6, y, 4), (30, y * .8 - 3, 3.4)) for y in (8.6, 1.4, -5.6)], 1)), (PIEL, 2, junta([tubo((-14, 8.6, 5.2), (0, 16.4, 4.6), (12, 15.4, 3.7))], .2)), *manga(JERSEY, B._mezcla(JERSEY, "#000000", .15), 1)], caja_=cj, k=k, paso=.5))
    m = lam("mano-suya", [(AMARILLO, 0, dorso()), (AMARILLO, 1.0, junta([tubo((-15, 9, 5), (-2, 18, 4.4), (8, 19, 3.5))], .2)), *manga(AMARILLO, OCRE, 0)], (0, 0, 0), caja_=cj, k=k, paso=.5)
    m.scale.x = -1
    d = lam("dedos-suyos", [(B.AMARILLO2, 2.4, junta([tubo((x, -19, 3.7), (x - 1.6, -5.6, 3.5)) for x in (-15.4, -7.4, .6, 8.4)], .1))], caja_=cj, k=k, paso=.5)
    cuelga(b, m, d)
    for o, s in ((a, -1), (b, 1)):
        for u, x, z in ((-.1, .046, -.016), (t - .16, .012, .002), (t, 0, 0), (t + .16, 0, .0085), (t + .32, 0, -.0075), (t + .48, 0, .0055), (t + .64, 0, -.0030), (t + .80, 0, 0), (c.dura + .9, 0, 0)):
            clave(o, u, location=(s * x, o.location.y, .078 + z))
        ritmo(o, "SINE", "EASE_IN_OUT")
    visible(d, (-1, False), (t - .10, True))
    Portatil((.105, .200, 0), -24, .150)
    foco((.16, .06, .16), (0, 0, .08), 1.2, .08, 2600, nombre="calida")
    rodada(c, (-.020, -.360, .082), (0, 0, .083), 56, 7, (0, 0, .08), empuje=.12, lado=.04)


def hamaca(c):
    """Un agente que trabaja por ti: dos brazos te mecen en una hamaca y, por encima, los demás sellan, archivan y firman."""
    noche((0, 0, .07), .72)
    p = Portatil((0, .070, 0), 0, .170)
    k = .00080
    h = B.tumbado(k)
    zh = .092
    for u in range(9):
        t = -.1 + u * .34
        clave(h, t, location=(0, -.040, zh), rotation_euler=(grados(9 * (-1) ** u), grados(1.6 * (-1) ** u), 0))
    ritmo(h, "SINE", "EASE_IN_OUT")
    for s in (-1, 1):
        Brazo(p.boca(s * 54, 40), .170, (s, 0, .35), .95).mueve(c.dura, lambda t, s=s: Vector((s * .0745, -.034, zh + .012 + .001 * math.sin(t * 5))), (-s * .15, -.5, -1))
    L = [(-40, 78, (-.066, .030, .150), (-.7, -.1, 1), "papel"), (-20, 80, (-.036, .034, .168), (-.3, -.1, 1), "sello"), (4, 82, (.004, .030, .176), (0, -.1, 1), "papel"), (24, 80, (.040, .034, .166), (.4, -.1, 1), "lapiz"), (44, 76, (.070, .030, .148), (.7, -.1, 1), "carpeta"), (-8, 60, (-.018, .020, .138), (-.4, -.2, 1), "lapiz"), (14, 60, (.022, .020, .136), (.3, -.2, 1), "papel")]
    for i, (x, z, q, d, que) in enumerate(L):
        b = Brazo(p.boca(x, z), .105, (-1 if x < 0 else 1, 0, .1), .78)
        if que == "papel":
            papel_en(b, i)
        elif que == "carpeta":
            b.lleva(carpeta(KRAFT), (.010, -.0022, 0), (0, 90, 0))
        else:
            b.lleva(*((sello(),) if que == "sello" else (lapiz(), (.012, -.003, 0), (0, 0, 0))))
        b.mueve(c.dura, mece(q, .008, .008, 1.4, i * .37), d)
    for i, s in enumerate((-1, 1)):  # y dos más sellan en la mesa, por debajo de ti
        monton(8, (s * .044, -.050, 0, 6 * s), 5 + i)
        Brazo(p.boca(s * 22, 24), .150, (s * .8, 0, .5), .80).lleva(sello()).mueve(c.dura, sella((s * .044, -.046, .0290), .018, .52, .4 * i), ABAJO)
    rodada(c, (-.030, -.560, .110), (0, 0, .098), 52, 9, (0, -.04, .06), empuje=.12, lado=.05)
