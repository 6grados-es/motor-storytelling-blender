"""Las escenas de «la IA que te da la razón». Mundo: la corte de un rey pequeño, de papel recortado, con el suelo de losas de cartulina y casi negro detrás. El rey es la persona que pregunta; los cortesanos, la IA que se dobla ante él; el consejero de la gorguera, la que no cede. El granate es solo del rey y de lo suyo (y de los halagos, que son para él).

Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
from taller import *
from piezas import gente_papel as G
from piezas import p200_papel as Q
from piezas.gente_papel import HUESO, KRAFT, TINTA, TOSTADO, cartulina, cuelga, vacio
from piezas.p115_corte import (ASIENTO, CANA, HONDO, ORO, U, VIVO, alfombra, anda, asoma, barra, bota, cae, cartel, cayado, claves, cofre, consejero, cortesano, dobla, empuja, esconde, estrella, gorro, grados, halago, lam, olla, paleta,
                              pergamino, pluma, puesto, reverencia, rey, rey_perfil, sala, telon, trono)


def _tarima(y, alto=.030, ancho=.15, n=3, fondo=.10):
    """Los escalones del trono: `n`, con el último a `alto`."""
    for i in range(n):
        caja("escalon", (ancho - .030 * i, fondo - .012 * i, alto / n), cartulina(("#8A7565", "#9A8473", "#AA9481")[i % 3], .05), (0, y - .004 * (n - 1 - i), alto / n * i), r=.0008)


def _solio(y, alto=.030, k=2.0, kr=1.9):
    """El trono sobre su tarima, con el rey sentado. Devuelve el rey."""
    _tarima(y, alto, .075 * k + .02)
    trono((0, y + .010, alto), 0, k)
    return rey((0, y + .004, alto + ASIENTO * k), 0, kr, sentado=True)


def _brazos(r, *q):
    """Los dos brazos del rey de frente: (segundo, grados); 0 abajo, 150 arriba."""
    for a, s in zip(r.brazo, (-1, 1)):
        for t, g in q:
            clave(a, t, rotation_euler=(0, grados(-s * g), 0))
        ritmo(a, "SINE", "EASE_IN_OUT")


def corte(c):
    """EL SEGUNDO 0. Una sala con cientos de cortesanos a los dos lados de una alfombra granate y, al fondo, en un trono enorme, un rey diminuto. La ola de reverencias ya viene corriendo hacia él: se doblan todos por la cintura, fila a fila, y él levanta los brazos."""
    sala(hacia=(0, .02, .04), luz=1.05, zona=(-.40, -.40, .40, .50))
    alfombra(0, -.46, .30, .040)
    r = _solio(.34, .030, 2.3, 2.3)
    _brazos(r, (0, 24), (.22, 24), (.48, 150), (.66, 138), (c.dura + .3, 150))
    a = random.Random(8)
    for i in range(19):
        y = -.250 + .0290 * i
        for s in (-1, 1):
            for j in range(6):
                x = .0415 + .041 * j + a.uniform(-.0015, .0015) + (.004 if i % 2 else 0)
                if y > .255 and x < .11:
                    continue
                q = cortesano((s * x, y + .0085 * (j % 2), 0), izq=s > 0, tono=(i * 5 + j * 3 + (s > 0)) % 4, escala=a.uniform(.95, 1.05))
                dobla(q, -.46 + .056 * i + .015 * j + a.uniform(-.015, .015), .30, 78, r=a)
    foco((0, .10, .42), (0, .35, .10), 1.6, .06, 4300, nombre="solio")
    rodada(c, (0, -.50, .165), (0, .10, .133), 50, 9, (0, .10, .05), empuje=.13)


def cadena(c):
    """Una cola en zigzag que se pierde en el fondo se dobla como fichas de dominó, cada uno con la nariz en la espalda del siguiente; el primero, pegado a la capa del rey, que ni mira."""
    sala(hacia=(0, .04, .03), luz=1.05, zona=(-.35, -.30, .35, .60))
    r = rey_perfil((.048, -.068, 0), 0, 1.55)
    claves(r.cabeza, "y", (0, 0), (.4, -7), (c.dura + .2, -9))
    claves(r.brazos, "y", (0, 62), (.5, 50), (c.dura + .2, 58))
    x, y, s, k = .002, -.066, -1, 0
    for i in range(29):
        q = cortesano((x, y, 0), izq=s > 0, tono=i, gira=20 * s, escala=1.05)
        dobla(q, -.34 + .046 * i, .26, 74, r=random.Random(i))
        k += 1
        if k == (3 if i < 3 else 4):
            s, k = -s, 0
            y += .042
            x += .010 * s
        else:
            x, y = x + s * .0325 * math.cos(grados(20)), y + .0325 * math.sin(grados(20))
    recorrido(c, (0, (.050, -.430, .190), (0, .02, .066)), (c.dura + .1, (.020, -.395, .172), (0, .02, .066)), lente=54, f=10)


def precipicio(c):
    """El rey sigue a saltitos la alfombra que le han puesto; los cortesanos se inclinan a su paso y le señalan el camino, y la alfombra se acaba en el vacío. Con «malas» se le va el pie."""
    m = sala(hacia=(0, 0, .03), zona=(-.42, -.02, -.04, .02))
    m.location.z = -.55
    z = .30
    caja("tablado", (.60, .20, z), cartulina("#5A4B42", .06), (.055 - .30, .02, -z - .0022), r=.0012)
    caja("filo", (.602, .0012, .006), cartulina(ORO, .03), (.055 - .30, -.081, -.0115), r=.0003)
    for j in (-1, 1, 2):
        for i in range(9):
            caja("losa", (.0453, .0453, .0016), cartulina(("#51433B", "#3F342E")[(i + j) % 2], .09, 1.2), (.0315 - .046 * i, .046 * j, -.0018), r=.0003)
    alfombra(0, -.40, .0565, .040, a_lo_ancho=True)
    q = alfombra(0, -.24, 0, .040)
    q.location, q.rotation_euler = (.0567, 0, -.12), (grados(90), 0, grados(90))
    r = rey_perfil((-.040, 0, 0), 0, 1.5)
    t = c.en("malas", si_no=1.85)
    anda(r.p, -.12, t - .12, (.040, 0), .25, .0035, 4)
    a = Vector((.040, 0, 0))
    for u, x, h, g in ((t - .12, 0, 0, 0), (t + .06, .008, .001, 10), (t + .22, .013, 0, 26), (t + .42, .021, -.007, 52), (t + .62, .030, -.030, 88)):
        clave(r.p, u, location=a + Vector((x, 0, h)), rotation_euler=(0, grados(g), 0))
    ritmo(r.p, "SINE", "EASE_IN_OUT")
    claves(r.brazos, "y", (0, 14), (.5, -4), (1, 12), (t, 0), (t + .16, -62), (t + .34, -20), (t + .5, -70))
    for i, x in enumerate((-.112, -.074, -.036, .002)):
        k = cortesano((x, .036, 0), tono=i + 1)
        dobla(k, -.10 + .40 * i, .34, 74, r=random.Random(i))
    rodada(c, (.165, -.330, .115), (.026, 0, .024), 50, 8, (.03, 0, .025), empuje=.12, lado=-.03)


def cola(c):
    """Pasan en fila, a saltitos, con su respuesta en alto: un bocadillo con rayas cada uno."""
    sala(hacia=(0, 0, .04), zona=(-.40, -.20, .40, .40))
    alfombra(0, -.5, .5, .036, a_lo_ancho=True)
    for i in range(8):
        q = cortesano((-.200 + .050 * i, .0015 * (i % 2), 0), tono=i, escala=random.Random(i).uniform(.96, 1.05))
        h = cartel(halago("raya", (.028, .024, .030, .026)[i % 4], izq=i % 3 == 1), (.052, .058, .050, .055)[i % 4], (.0055, .0030, 0), disco=False)
        cuelga(q.p, h)
        anda(q.p, -.12 - .05 * (i % 3), c.dura + .25, (-.120 + .050 * i, .0015 * (i % 2)), .24, .0035, 4)
    for i in range(7):
        q = cortesano((-.17 + .056 * i, .11, 0), izq=True, tono=i + 2)
        anda(q.p, -.2 - .06 * (i % 2), c.dura + .25, (-.23 + .056 * i, .11), .26, .0035, 4)
    rodada(c, (-.050, -.280, .066), (.004, 0, .054), 55, 7, (0, 0, .04), empuje=.06, lado=.060)


def juez(c):
    """Se abre el telón y detrás está él: el rey en su trono, que levanta la paleta con la estrella."""
    sala(hacia=(0, 0, .05), zona=(-.30, -.20, .30, .30))
    barra(-.094, .094, -.034, .117)
    a = max(.12, c.en("humano") - .62)
    for x in (-.088, .088):
        telon(c, x, 0, -.034, .115, (0, .84), (a, .76), (a + .55, .44), (c.dura + .3, .41))
    _tarima(.03, .012, .13, 2, .09)
    trono((0, .040, .012), 0, 1.30, .92)
    r = rey((0, .035, .012 + ASIENTO * 1.30), 0, 1.65, sentado=True)
    t = c.en("califica")
    cuelga(r.brazo[1], paleta())
    claves(r.brazo[1], "y", (0, -20), (t - .22, -26), (t + .02, -140), (t + .14, -126), (t + .28, -132), (c.dura + .3, -128))
    claves(r.brazo[0], "y", (0, 0), (c.dura, 8))
    foco((.05, -.30, .20), (0, .03, .06), 2.0, .06, 5200, nombre="dentro")
    rodada(c, (.030, -.400, .070), (0, .01, .068), 58, 8, (0, .03, .05), empuje=.13, lado=-.02)


def razon(c):
    """De cerca: el cortesano dice que sí con todo el cuerpo, arriba y abajo, y el rey da saltos de contento."""
    sala(hacia=(0, 0, .035), zona=(-.20, -.20, .20, .40))
    k = cortesano((-.036, 0, 0), tono=0, escala=1.12)
    reverencia(k, (-.1, 30), (.10, 78), (.32, 34), (.54, 82), (.76, 36), (.98, 82), (1.24, 60), (c.dura + .3, 80))
    r = rey((.026, .004, 0), -8, 1.45)
    bota(r.p, -.06, c.dura + .18, .0075, .30)
    _brazos(r, (0, 60), (.2, 146), (.4, 112), (.62, 152), (.84, 118), (1.06, 150), (c.dura + .3, 130))
    h = asoma(cartel(halago("corazon", .030), .060, (-.026, .034, 0)), c.en("razón", si_no=.8) - .55, .10, .26)
    rodada(c, (-.020, -.370, .034), (-.004, 0, .058), 64, 6, (0, 0, .04), empuje=.09, lado=.045)


def puntua(c):
    """Al que se dobla le crecen detrás cinco estrellas de latón, en abanico. Al consejero, que está de pie al lado, ninguna."""
    sala(hacia=(0, 0, .04), zona=(-.25, -.25, .25, .40))
    k = cortesano((-.030, 0, 0), tono=1, escala=1.1)
    dobla(k, -.16, .34, 76, r=random.Random(2))
    consejero((.040, .004, 0), -6, 1.15)
    for i in range(5):
        a = grados(-36 + 17 * i)
        e = cartel(estrella(.0095), .062, (-.026 + .002 * i, .014 + .0012 * i, 0), disco=False)
        e.rotation_euler.y = a
        t = -.17 + .15 * i
        for u, s in ((t, .02), (t + .14, 1.16), (t + .22, .95), (t + .30, 1)):
            clave(e, u, scale=(s,) * 3)
        ritmo(e, "SINE", "EASE_IN_OUT")
        esconde(e, t)
    rodada(c, (.030, -.420, .055), (-.003, 0, .060), 62, 8, (0, 0, .035), empuje=.10, lado=-.04)


def _mar(c, alzan, bajan=None, semilla=3):
    """El rey en su tarima redonda y, alrededor, la corte entera con sus halagos en alto. `alzan` y `bajan`: función de la distancia al rey que da el segundo, o None."""
    sala(hacia=(0, .02, .05), luz=1.2, zona=(-.35, -.30, .35, .50))
    obj("tarima", G._torno("tarima-redonda", [(0, 0), (.036, 0), (.0365, .0006), (.0365, .0094), (.036, .010), (0, .010)], cartulina("#9A8473"), 72))
    obj("tapiz", G._torno("tapiz-redondo", [(0, 0), (.030, 0), (.030, .0008), (0, .0008)], cartulina(VIVO, .02), 72), None, (0, 0, .010))
    r, a = rey((0, .002, .0108), 0, 1.75), random.Random(semilla)
    for i in range(11):
        y = -.115 + .033 * i
        for s in (-1, 1):
            for j in range(5):
                x = .024 + .046 * j + (.020 if i % 2 else 0) + a.uniform(-.002, .002)
                if x < .062 and y < .05:
                    continue
                d = math.hypot(x, y)
                k = cortesano((s * x, y, 0), izq=s > 0, tono=a.randrange(4), escala=a.uniform(.95, 1.06))
                reverencia(k, (0, a.uniform(-3, 5)), (c.dura * .5, a.uniform(-3, 8)), (c.dura + .2, a.uniform(-3, 5)))
                z = .058 + a.uniform(-.004, .012)
                h = cartel(halago("corazon", a.uniform(.024, .029), izq=a.random() < .5), z, (s * (x - .011), y + .0045, 0), disco=False)
                asoma(h, alzan and alzan(d) + a.uniform(-.03, .03), z + .036, .26, bajan and bajan(d) + a.uniform(-.03, .03))
    return r


def halagos(c):
    """La corte entera levanta halagos: los corazones salen en ola alrededor del rey."""
    r = _mar(c, lambda d: -.30 + 5.2 * d)
    _brazos(r, (0, 60), (.4, 140), (.7, 120), (1.0, 148), (1.4, 124), (c.dura + .2, 145))
    rodada(c, (.02, -.470, .185), (0, .04, .052), 50, 9, (0, 0, .045), empuje=.13, lado=-.03)


def silencio(c):
    """Con «nada», se acaban: todos los corazones se hunden a la vez y el rey se queda con los brazos en alto, y los baja."""
    t = max(.05, c.en("nada", si_no=.05))
    r = _mar(c, None, lambda d: t + .02 + 1.1 * d, 9)
    _brazos(r, (0, 146), (t + .2, 150), (t + .55, 24), (c.dura + .2, 18))
    rodada(c, (-.05, -.380, .085), (0, .02, .050), 52, 8, (0, 0, .045), empuje=.10, lado=.03)


def cayados(c):
    """En el teatro de la corte: mientras el pelota hace reverencias, entra el gancho por un lado, lo engancha y se lo lleva."""
    sala(hacia=(0, 0, .04), zona=(-.30, -.20, .30, .10))
    telon(c, -.16, .003, .050, .108, n=13)
    telon(c, .16, -.003, .050, .108, n=13)
    barra(-.17, .17, .050, .110)
    k = cortesano((-.004, 0, 0), tono=0, escala=1.45)
    t = c.en("sacar", si_no=.45) + .16
    reverencia(k, (-.1, 20), (.12, 64), (.34, 14), (t, 26), (t + .14, -6), (t + .6, 12))
    g = cayado()
    g.scale = (1.45,) * 3
    x, z = -.0035, 47 * U * 1.45
    for u, d, h in ((-.2, .115, .012), (t - .06, .010, .006), (t + .04, 0, 0), (t + .16, 0, 0), (t + .30, .018, 0), (t + .80, .125, .002), (t + 1.0, .20, .003)):
        clave(g, u, location=(x + d, -.0034, z + h))
    ritmo(g, "SINE", "EASE_IN_OUT")
    for u, d, a in ((-.2, 0, 0), (t + .16, 0, 0), (t + .30, .018, -13), (t + .80, .125, -24), (t + 1.0, .20, -26)):
        clave(k.p, u, location=(-.004 + d, 0, 0), rotation_euler=(0, grados(a), 0))
    ritmo(k.p, "SINE", "EASE_IN_OUT")
    foco((0, -.34, .26), (0, 0, .03), 1.1, .03, 4600, nombre="canon")
    rodada(c, (-.02, -.380, .062), (.004, 0, .062), 56, 7, (0, 0, .04), empuje=.10, lado=.03)


def receta(c):
    """Una olla de cobre al fuego. El cortesano, con gorro de cocinero, remueve; el rey espera con los brazos por delante. Con «da igual», reverencia."""
    sala(hacia=(0, 0, .04), zona=(-.22, -.20, .22, .40))
    _, ll = olla((0, 0, 0), 1.0)
    for i, o in enumerate(ll):
        k = o.scale.x
        for j in range(12):
            clave(o, -.1 + .16 * j + .03 * i, scale=(k, k, k * random.Random(i * 31 + j).uniform(.75, 1.25)))
    q = cortesano((-.043, .002, 0), tono=2, escala=1.12)
    cuelga(q.torso, gorro())
    t = c.en("igual", si_no=1.0)
    reverencia(q, (0, 16), (.35, 22), (.7, 15), (t - .10, 18), (t + .22, 52), (c.dura + .3, 50))
    v = vacio("cuchara", (0, .001, .036))
    cuelga(v, G._palo("mango", (0, 0, -.014), (0, 0, .046), .0011, cartulina("#8A6237"), .0014), obj("bola", G._torno("bola-cuchara", [(.0024 * math.sin(math.pi * i / 12), .0024 - .0024 * math.cos(math.pi * i / 12)) for i in range(13)], cartulina("#8A6237"), 20), None, (0, 0, .045)))
    for j in range(24):
        a = -.6 + j * .9
        clave(v, -.1 + .1 * j, rotation_euler=(.20 * math.sin(a), -.24 + .20 * math.cos(a), 0))
    r = rey_perfil((.047, .002, 0), 0, 1.35, izq=True)
    claves(r.brazos, "y", (0, -6), (.4, 14), (.8, -4), (t, 12), (c.dura + .3, -14))
    claves(r.cuerpo, "y", (0, 0), (.4, -5), (.8, 0), (t + .1, -6), (c.dura + .3, 0))
    rodada(c, (.030, -.375, .085), (.002, 0, .050), 55, 8, (0, 0, .035), empuje=.10, lado=-.05)


def firma(c):
    """El rey, pluma en mano, a punto de firmar un papel enorme. A su alrededor el suelo se va hundiendo, columna a columna, con las torres de monedas encima."""
    m = sala(hacia=(0, 0, .02), zona=(0, 0, -1, -1), luz=1.1)
    m.location.z = -.62
    r, L, H = random.Random(4), .050, .60
    caja("isla", (L * 1.96, L * 1.96, H), cartulina("#A08B78", .06), (0, 0, -H), r=.0010)
    for i in range(-4, 5):
        for j in range(-3, 7):
            x, y = (i + .5) * L, (j + .5) * L
            if abs(x) < L and abs(y) < L:
                continue
            p = vacio("columna", (x, y, 0))
            cuelga(p, caja("col", (L * .965, L * .965, H), cartulina(("#8A7565", "#6E5C50")[(i + j) % 2], .08), (0, 0, -H), r=.0010))
            d = max(abs(x), abs(y)) / L
            n = {(-2, 0): 9, (1, 1): 12, (-1, 1): 7, (1, -1): 6, (-3, 2): 10, (2, 2): 8, (-2, -2): 5}.get((i, j), 0)
            if n:
                cuelga(p, *Q.pila(n, (0, 0, 0), r=.0135, gorda=1.5))
            cae(p, -.42 + (4.6 - d) * .34 + r.uniform(-.13, .13) + (.10 if y > 0 else 0))
    h = lam("presupuesto", [(HUESO, 0, G.losa(0, 0, 150, 120, 2)), ("#7A6A58", 0, G.junta([G.tubo((-60, 44 - 13 * i, 1.4), (-60 + w, 44 - 13 * i, 1.4)) for i, w in enumerate((70, 112, 96, 118, 84))], .1), "tinta"), (TINTA, 0, G.tubo((4, -40, .9), (62, -40, .9)), "tinta")], (0, -.020, .0012), (-90, 0, 0), caja=(-80, -64, 80, 64), paso=.5)
    q = rey((-.010, .018, 0), 0, 1.45)
    v = vacio("puno", (0, -.0006, -17 * U))
    f = pluma()
    f.location, f.rotation_euler = (.0010, -.0012, -.0060), (grados(16), grados(66), 0)
    cuelga(v, f)
    cuelga(q.brazo[1], v)
    claves(q.brazo[1], "y", (0, -44), (.3, -30), (.55, -42), (.8, -26), (1.1, -40), (c.dura + .2, -24))
    claves(q.cabeza, "y", (0, 4), (.6, 9), (c.dura + .2, 5))
    foco((-.20, -.30, .34), (0, 0, 0), 2.6, .06, 5200, nombre="isla")
    rodada(c, (.090, -.345, .200), (0, .010, .014), 48, 9, (0, 0, .015), empuje=.13, lado=-.06)


def pasos(c):
    """Cinco peldaños salen del suelo, uno detrás de otro, y arriba espera el consejero."""
    sala(hacia=(0, .03, .04), zona=(-.25, -.25, .25, .40))
    for i in range(5):
        p = vacio("peldano", (0, -.050 + .024 * i, 0))
        h = .0115 * (i + 1)
        cuelga(p, caja("cuerpo", (.098, .024, h), cartulina(("#A8927F", "#8A7565")[i % 2], .06), r=.0008), caja("tira", (.034, .0246, .0008), cartulina(VIVO, .02), (0, -.0002, h), r=.0002), caja("tabica", (.034, .0008, h), cartulina(VIVO, .02), (0, -.0124, 0), r=.0002))
        t = -.16 + .10 * i
        for u, z in ((t, -h - .001), (t + .13, .003), (t + .20, -.0008), (t + .26, 0)):
            clave(p, u, location=(0, -.050 + .024 * i, z))
        ritmo(p, "SINE", "EASE_IN_OUT")
    caja("rellano", (.098, .06, .0573), cartulina("#A8927F", .06), (0, .088, 0), r=.0008)
    consejero((0, .078, .0575), 0, 1.0)
    rodada(c, (.075, -.330, .115), (0, .02, .066), 58, 9, (0, 0, .04), empuje=.10, lado=-.03)


def seca(c):
    """A elegir: tres consejeros en sus peanas. Los dos de los halagos se caen de espaldas y sube, sobre granate, el de la cara seria."""
    sala(hacia=(0, 0, .05), zona=(-.25, -.25, .25, .40))
    t = c.en("seca")
    for i, x in enumerate((-.045, 0, .045)):
        p = vacio("peana", (x, 0, 0))
        cuelga(p, obj("peana", G._torno("peana-corte", [(0, -.05), (.0185, -.05), (.0190, -.0494), (.0190, .0094), (.0185, .010), (0, .010)], cartulina("#9A8473"), 64)))
        if i == 1:
            cuelga(p, obj("tapiz", G._torno("tapiz-peana", [(0, 0), (.0165, 0), (.0165, .0008), (0, .0008)], cartulina(VIVO, .02), 64), None, (0, 0, .010)))
            q = consejero((0, 0, .0108), 0, 1.05)
            cuelga(p, q.p)
            for u, z in ((-.1, 0), (t - .02, 0), (t + .24, .031), (t + .34, .028), (c.dura + .3, .029)):
                clave(p, u, location=(0, 0, z))
            ritmo(p, "SINE", "EASE_IN_OUT")
            continue
        g = vacio("cae", (x, .002, .010))
        k = cortesano((0, 0, 0), izq=i == 2, tono=i, escala=1.0)
        h = cartel(halago("corazon", .022, izq=i == 0), .050, (0, .004, 0), disco=False)
        h.location.x = -.004 if i == 0 else .004
        cuelga(g, k.p, h)
        reverencia(k, (-.1, 40), (.12, 8), (.30, 44), (t, 10), (c.dura + .3, 0))
        s = t + .10 + .10 * (i > 0)
        for u, a in ((-.1, 0), (s, 0), (s + .10, 7), (s + .42, -84), (s + .50, -78), (s + .58, -83)):
            clave(g, u, rotation_euler=(grados(a), 0, 0))
        ritmo(g, "SINE", "EASE_IN_OUT")
    rodada(c, (-.030, -.440, .078), (0, 0, .062), 56, 8, (0, 0, .045), empuje=.13, lado=.05)


def caja_(c):
    """El rey se asoma a una caja de cartón: se abre la tapa y sale una hoja escrita, con su lacre."""
    sala(hacia=(0, 0, .05), zona=(-.25, -.25, .25, .40))
    _, t = cofre((.016, 0, 0), -8)
    for u, a in ((-.2, 0), (0, -12), (.26, -124), (.36, -108), (.46, -113)):
        clave(t, u, rotation_euler=(grados(a), 0, 0))
    ritmo(t, "SINE", "EASE_IN_OUT")
    h = vacio("hoja", (.016, -.002, 0))
    cuelga(h, pergamino())
    u0 = max(.16, c.en("instrucciones", si_no=.3) - .22)
    for u, z, a in ((-.2, -.012, 0), (u0, -.012, 0), (u0 + .30, .036, 5), (u0 + .42, .031, -3), (u0 + .56, .0325, 0), (c.dura + .3, .034, 2)):
        clave(h, u, location=(.016, -.002, z), rotation_euler=(0, grados(a), 0))
    ritmo(h, "SINE", "EASE_IN_OUT")
    esconde(h, u0)
    r = rey_perfil((-.042, -.008, 0), 0, 1.3)
    claves(r.cuerpo, "y", (0, 9), (.26, -8), (.5, 0), (c.dura + .3, 7))
    claves(r.brazos, "y", (0, 0), (.26, -34), (.6, -10), (c.dura + .3, -24))
    rodada(c, (-.050, -.385, .110), (.002, 0, .052), 54, 8, (0, -.01, .035), empuje=.10, lado=.06)


def argumento(c):
    """El consejero planta un bocadillo enorme con un aspa y tumba el del corazón; el cortesano retrocede."""
    sala(hacia=(0, 0, .05), zona=(-.25, -.25, .25, .40))
    t = c.en("argumento", si_no=.4) + .12
    k = cortesano((-.050, .003, 0), tono=1, escala=1.1)
    reverencia(k, (-.1, 40), (.18, 16), (t, 30), (t + .16, -14), (t + .5, -8), (c.dura + .3, -10))
    h = cartel(halago("corazon", .030), .052, (-.030, .010, 0))
    for u, a in ((-.1, -3), (.2, 4), (t, 0), (t + .16, -44), (t + .28, -38), (c.dura + .3, -41)):
        clave(h, u, rotation_euler=(0, grados(a), 0))
    ritmo(h, "SINE", "EASE_IN_OUT")
    q = consejero((.044, .002, 0), -5, 1.15)
    empuja(q, (0, -3), (t - .1, -9), (t + .06, 9), (t + .3, 0), (c.dura + .3, 2))
    b = cartel(halago("aspa", .047, izq=True), .050, (.075, -.006, 0))
    for u, x, a in ((-.1, .066, 14), (t - .16, .050, 18), (t, .012, -7), (t + .14, .016, 4), (t + .3, .015, 0), (c.dura + .3, .013, 1)):
        clave(b, u, location=(x, -.006 + .016, 0), rotation_euler=(0, grados(a), 0))
    ritmo(b, "SINE", "EASE_IN_OUT")
    foco((.12, -.30, .20), (.014, .01, .075), 1.8, .06, 5200, nombre="aspa")
    rodada(c, (.020, -.400, .044), (-.002, 0, .058), 55, 8, (0, 0, .045), empuje=.10, lado=-.04)


def nose(c):
    """El cortesano destapa la fuente con toda la ceremonia y debajo no hay nada: el plato vacío."""
    sala(hacia=(0, 0, .04), zona=(-.25, -.25, .25, .40))
    caja("mesa", (.074, .046, .022), cartulina(VIVO, .03), (.014, 0, 0), r=.0012)
    caja("ribete", (.0744, .0464, .003), cartulina(ORO, .03), (.014, 0, .0004), r=.0004)
    plata = G.metal("#C9CDD2", .22, .08)
    obj("plato", G._torno("plato-corte", [(0, 0), (.0150, 0), (.0215, .0020), (.0217, .0025), (.0205, .0023), (.0145, .0009), (0, .0008)], cartulina(CANA, .02), 72), None, (.014, -.002, .0222))
    t = c.en("dato", si_no=.4)
    b = vacio("bisagra", (.014 - .0190, -.002, .0246))
    n = 14
    perfil = [(.0182 * math.cos(math.pi / 2 * i / n), .0165 * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    dentro = [(max(0, x - .0006), z - .0006) for x, z in reversed(perfil)]
    cuelga(b, obj("campana", G._torno("campana-corte", perfil + dentro[1:-1] + [(.0176, 0)], plata, 72), None, (.0190, 0, 0)), obj("pomo", G._torno("pomo-campana", [(0, 0), (.0010, .0002), (.0010, .0016), (.0024, .0030), (.0026, .0044), (.0014, .0056), (0, .0058)], plata, 28), None, (.0190, 0, .0163)))
    for u, a in ((-.1, 0), (t - .30, -2), (t - .02, -88), (t + .10, -74), (t + .22, -78), (c.dura + .3, -80)):
        clave(b, u, rotation_euler=(0, grados(a), 0))
    ritmo(b, "SINE", "EASE_IN_OUT")
    k = cortesano((-.046, .012, 0), tono=0, escala=1.15)
    reverencia(k, (-.1, 34), (t - .3, 30), (t, 4), (t + .4, 12), (c.dura + .3, 20))
    r = rey_perfil((.067, .004, 0), 0, 1.3, izq=True)
    claves(r.cuerpo, "y", (0, 0), (t, 0), (t + .22, -13), (c.dura + .3, -11))
    claves(r.brazos, "y", (0, 30), (t, 30), (t + .3, -10), (c.dura + .3, 4))
    rodada(c, (.030, -.395, .115), (.013, 0, .046), 53, 9, (.01, 0, .028), empuje=.12, lado=-.04)


def contraria(c):
    """El rey empuja al consejero con las dos manos. Se ladea como un tentetieso y vuelve a su sitio, con los brazos cruzados."""
    sala(hacia=(0, 0, .04), zona=(-.25, -.25, .25, .40))
    q = consejero((.018, 0, 0), 0, 1.3)
    empuja(q, (-.1, 12), (.10, 19), (.42, -9), (.66, 4), (.86, 0), (1.06, 20), (1.40, -10), (1.66, 5), (1.9, -2), (c.dura + .3, 0))
    r = rey_perfil((-.036, 0, 0), 0, 1.35)
    for u, x, a in ((-.1, -.028, 13), (.10, -.024, 16), (.42, -.046, -10), (.70, -.045, -3), (.90, -.040, 6), (1.06, -.026, 17), (1.40, -.048, -14), (1.7, -.047, -5), (c.dura + .3, -.047, -8)):
        clave(r.p, u, location=(x, 0, .002 if a < -8 else 0), rotation_euler=(0, grados(a), 0))
    ritmo(r.p, "SINE", "EASE_IN_OUT")
    claves(r.brazos, "y", (-.1, -8), (.1, -10), (.42, 24), (.9, -6), (1.06, -10), (1.4, -56), (1.7, 10), (c.dura + .3, 24))
    rodada(c, (-.035, -.390, .040), (-.012, 0, .055), 66, 7, (0, 0, .038), empuje=.10, lado=.05)


def nocedas(c):
    """La misma sala y la misma ola, pero en mitad de la alfombra está el consejero: todos se doblan y él no."""
    sala(hacia=(0, .0, .05), luz=1.15, zona=(-.40, -.30, .40, .50))
    alfombra(0, -.46, .34, .044)
    r = _solio(.36, .030, 1.8, 1.7)
    _brazos(r, (0, 20), (c.dura, 30))
    a = random.Random(5)
    for i in range(13):
        y = -.060 + .030 * i
        for s in (-1, 1):
            for j in range(5):
                x = .056 + .042 * j + (.006 if i % 2 else 0)
                if y > .27 and x < .12:
                    continue
                q = cortesano((s * x, y + .009 * (j % 2), 0), izq=s > 0, tono=a.randrange(4), escala=a.uniform(.96, 1.05))
                dobla(q, -.14 + .020 * i + .035 * j + a.uniform(-.02, .02), .30, 78, r=a)
    consejero((0, -.075, 0), 0, 1.25)
    rodada(c, (.028, -.420, .078), (0, .0, .071), 54, 8, (0, -.075, .045), empuje=.13, lado=-.03)


def _idea(x=0.0, y=.02, k=1.0):
    return puesto((x, y, 0), -6, k)


def antes(c):
    """El rey enseña su idea, un puesto de mercado. Con «¡qué bien!» toda la corte se dobla y salen los corazones."""
    sala(hacia=(0, 0, .04), zona=(-.30, -.25, .30, .40))
    _idea(.012, .012, 1.05)
    r = rey((-.040, -.014, 0), 6, 1.35)
    t = c.en("qué", si_no=1.6)
    claves(r.brazo[1], "y", (0, -20), (.35, -86), (.7, -70), (1.1, -88), (t, -80), (t + .25, -150), (c.dura + .3, -140))
    claves(r.brazo[0], "y", (0, 0), (t, 0), (t + .25, 134), (c.dura + .3, 124))
    bota(r.p, t + .05, c.dura + .16, .005, .28)
    a = random.Random(6)
    for i, (x, y) in enumerate(((-.076, .030), (.076, .000), (-.058, .066), (.066, .060), (-.104, .052), (.108, .036), (-.022, .096), (.030, .100), (-.088, .100), (.092, .100))):
        k = cortesano((x, y, 0), izq=x > 0, tono=i, escala=1.05)
        reverencia(k, (-.1, 0), (.5, 5), (t - .14, 2), (t + .14 + .02 * i, 84), (t + .28 + .02 * i, 74), (c.dura + .3, 79))
        z = .062 + .006 * (i % 3)
        h = cartel(halago("corazon", .026, izq=i % 2 == 0), z, (x + (.012 if x < 0 else -.012), y + .004, 0), disco=False)
        asoma(h, t - .02 + .035 * i, z + .036, .26)
    rodada(c, (.030, -.370, .100), (-.003, .010, .050), 50, 8, (0, 0, .035), empuje=.13, lado=-.05)


def margen(c):
    """El mismo puesto, y delante una torre de monedas. El consejero la mira y se va casi toda: quedan tres."""
    sala(hacia=(0, 0, .04), zona=(-.25, -.25, .25, .40))
    _idea(.030, .050, 1.05)
    ms = Q.pila(14, (.006, -.020, 0), r=.0145, gorda=1.5)
    t, n = c.en("operativo", si_no=.45) - .10, len(ms)
    r = random.Random(7)
    for i, m in enumerate(ms):
        if i < 3:
            continue
        a, s = Vector(m.location), t + .034 * (n - 1 - i)
        w = m.rotation_euler.z
        clave(m, -1, location=a, rotation_euler=(0, 0, w))
        clave(m, s, location=a, rotation_euler=(0, 0, w))
        clave(m, s + .16, location=a + Vector((.030, -.006, .003)), rotation_euler=(.1, .25, w + .6))
        clave(m, s + .44, location=a + Vector((.150, -.040 + r.uniform(-.02, .02), -a.z * .5)), rotation_euler=(.4, 1.2, w + 2))
        ritmo(m, "SINE", "EASE_IN")
    q = consejero((-.036, -.008, 0), 10, 1.2)
    empuja(q, (0, 0), (t, 0), (t + .2, 5), (t + .6, 0), (c.dura + .3, 3))
    rodada(c, (-.020, -.370, .085), (.002, 0, .050), 58, 9, (0, -.012, .025), empuje=.13, lado=.05)
