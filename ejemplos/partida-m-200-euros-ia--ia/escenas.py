"""Las escenas de «lo que pago de IA son sueldos». Mundo: cemento gris y gente de cartulina. Naranja, la IA y solo la IA; las personas, crema; el dinero, monedas de cartón. Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
import math

from taller import *
from piezas import gente_papel as G
from piezas import p200_papel as Z
from piezas.gente_papel import HUESO, KRAFT, figura, globo, levanta, multitud, persona, plato_papel, trota, vacio
from piezas.p200_papel import NARANJA


def bota(g, t):
    """Un bocadillo salta en `t`; hasta entonces no se ve."""
    G.salta(g, t, .55)
    for o in [g, *g.children_recursive]:
        clave(o, 0, hide_render=True)
        clave(o, t + .05, hide_render=False)


def reloj(c):
    """Los agentes empujan las agujas de un reloj del tamaño de una plaza y le dan la vuelta al tiempo."""
    plato_papel(hacia=(0, -.02, .03), luz=1.1)
    _, mi, ho = Z.reloj()
    for ag, a0, a1, rs in ((mi, -128, -62, ((.036, "mochila"), (.063, "mochila"), (.092, "mochila"))), (ho, 34, 40, ((.050, "mochila"),))):
        clave(ag, 0, rotation_euler=(0, 0, math.radians(a0)))
        clave(ag, c.dura + .1, rotation_euler=(0, 0, math.radians(a1)))
        ritmo(ag, "LINEAR")
        for k, (r, q) in enumerate(rs):
            a = persona(q, (r, -.0150, .0046), 90, color=NARANJA, pie=None, alto=(.056, .060, .054)[k])
            a.parent = ag
            f = figura(a)
            x, y, z = f.rotation_euler
            for i in range(int(c.dura / .15) + 3):
                clave(f, i * .15 + .05 * k, rotation_euler=(x, y + math.radians(9 + 3.5 * (-1) ** i), z), location=(0, 0, .0001 + (.0016 if i % 2 else 0)))
            ritmo(f, "SINE", "EASE_IN_OUT")
    rodada(c, (.040, -.390, .150), (0, -.018, .046), 54, 7, (0, -.07, .03), empuje=.13, lado=-.06)


def oficina(c):
    """La pantalla de un ordenador se levanta y sobre el teclado hay una oficina entera trabajando."""
    plato_papel(hacia=(0, 0, .05), luz=.50)
    Z.ordenador(abre=(-.10, .85, 40), fuerza=1.25)
    foco((0, .066, .085), (0, -.06, .01), .85, .15, 7600, .11, nombre="pantalla")
    for k, (x, y, g) in enumerate(((-.090, .030, 0), (-.016, .034, 0), (.090, .032, 180), (-.052, -.044, 0), (.062, -.050, 180))):
        Z.puesto((x, y, .0098 if y > 0 else .0078), g, late=.03 * k)
    for q, x, y, g, t in (("mochila", -.098, -.046, 0, None), ("hombros", .006, -.036, -8, .30), ("mono", .100, -.030, 8, .45), ("bolso", .012, -.066, 6, .60)):
        a = persona(q, (x, y, .0078), g, color=NARANJA)
        if t:
            levanta(a, t, .4)
        else:
            trota(a, 0, c.dura, (x + .022, y))
    rodada(c, (.030, -.600, .225), (0, .004, .108), 51, 8, (0, -.01, .03), empuje=.20, lado=-.06)


def tijeras(c):
    """Unas tijeras enormes, naranjas, cortan una cadena de gente cogida de la mano: media cadena se cae."""
    from piezas import papel_mas as N
    plato_papel(hacia=(0, 0, .04))
    t, w = c.en("quitar", si_no=1.3), .036
    m = 4 * w * math.cos(math.radians(16)) / 2
    A, B = (N.guirnalda(4, (s * m, 0, 0), 0, w, t0=-2, t1=-1) for s in (-1, 1))
    for q, s in ((A, -1), (B, 1)):  # el corte la sacude; la mitad de la derecha se va al suelo
        clave(q, 0, rotation_euler=(0, 0, 0))
        clave(q, t, rotation_euler=(math.radians(-.6), 0, 0))
    for u, g, x in ((.10, 6, .002), (.42, -70, .010), (.52, -87, .012), (.60, -83, .012), (.68, -87.5, .012)):
        clave(B, t + u, rotation_euler=(math.radians(g), 0, math.radians(-x * 300)), location=(m + x, 0, .0004))
    for u, g in ((.10, -9), (.30, 6), (.50, -4), (.72, 2), (.95, 0)):
        clave(A, t + u, rotation_euler=(math.radians(g), 0, math.radians(g * .5)))
    ritmo(A, "SINE"), ritmo(B, "SINE")
    T = Z.tijeras((.046, -.011, .092), .165)
    p = T[0]
    ro = (0, math.radians(-50), 0)
    clave(p, 0, location=(.074, -.011, .124), rotation_euler=ro)
    clave(p, t - .30, location=(.046, -.011, .092), rotation_euler=ro)
    clave(p, t + .10, location=(.043, -.011, .088), rotation_euler=ro)
    clave(p, c.dura, location=(.050, -.013, .097), rotation_euler=ro)
    ritmo(p, "SINE")
    Z.abre_tijeras(T, (0, 9), (t - .60, 20), (t - .14, 21), (t + .03, 1), (t + .4, 1.5), (c.dura + .1, 6))
    rodada(c, (-.075, -.365, .060), (.004, 0, .062), 60, 9, (0, -.004, .04), empuje=.10, lado=.05)


def espiral(c):
    """Desde arriba: alrededor de una torre de monedas se van levantando los agentes, en espiral."""
    plato_papel(luz=.75)
    foco((-.7, .20, .22), (0, .02, .02), 11, .05, 5000, nombre="rasante")
    Z.pila(6, (0, .004, 0), r=.0135, gorda=1.9)
    q = []
    for i in range(74):
        a = .62 * math.sqrt(i * 14 + 26)
        r = .0062 * a + .006
        q.append((r * math.cos(a + 2.2), .004 + r * math.sin(a + 2.2)))
    multitud(puntos=q, ola=(-.42, c.dura * .74), desde=(0, .004), color=NARANJA, abre=14, alto=.036, sube=.42)
    rodada(c, (.02, -.285, .345), (0, .047, .010), 50, 7, (0, 0, .02), empuje=-.10, giro=-9)


def marcha(c):
    """Los agentes desfilan y cada uno trae su propia moneda sobre la cabeza."""
    plato_papel(hacia=(0, 0, .05))
    for k, (x, y, q) in enumerate(((-.150, 0, "mochila"), (-.102, .002, "mochila"), (-.054, 0, "mochila"), (-.006, -.002, "mochila"), (.042, .001, "mochila"),
                                   (-.128, .062, "mochila"), (-.076, .058, "mochila"), (-.026, .062, "mochila"), (.026, .058, "mochila"), (.074, .062, "mochila"))):
        p = vacio("porteador", (x, y, 0))
        a = persona(q, (0, 0, 0), 0, color=NARANJA, pie=None, alto=(.045, .049, .043, .047)[k % 4])
        m = Z.moneda((.0010, -.0004, a["alto"] + .0145), (0, 0, 0), .0145, "frente")
        G.cuelga(p, a, m)
        v = .105
        for i in range(int((c.dura + .2) / .13) + 2):
            t = i * .13
            u = (i + k) % 2
            clave(p, t, location=(x + v * t, y, .0034 if u else 0), rotation_euler=(0, math.radians(3 if u else -1), 0))
            clave(m, t + .03, location=(.0010, -.0004, a["alto"] + .0140 + (.0022 if u else 0)), rotation_euler=(0, math.radians((-1) ** i * 7), 0))
        ritmo(p, "SINE"), ritmo(m, "SINE")
    rodada(c, (.030, -.310, .026), (.002, 0, .052), 52, 7, (0, 0, .05), empuje=.12, lado=-.03)


def torre(c):
    """Seis monedas gordas en una torre y una sola en la otra: lo que se va a cada sitio."""
    plato_papel(hacia=(0, 0, .03))
    Z.pila(6, (-.023, 0, 0), t=.02, cada=.12, de=(-.12, -.03), r=.0190, ya=2, gorda=2.7)
    Z.pila(1, (.029, -.004, 0), t=max(.1, c.en("100") - .20), de=(.12, -.02), r=.0190, gorda=2.7)
    a = persona("cruzados", (.006, .046, 0), 4, color=NARANJA, alto=.060)
    levanta(a, -.30, .55)
    rodada(c, (.060, -.330, .068), (.001, 0, .037), 58, 8, (0, -.01, .03), empuje=.14, lado=-.06)


def plataformas(c):
    """Cuatro páginas de internet, de pie, se caen una detrás de otra, y detrás había un equipo."""
    from piezas import laton as Y
    plato_papel(hacia=(0, 0, .05))
    for i, (e, x, y) in enumerate(((2, .004, -.050), (0, -.008, -.022), (3, .010, .006), (1, -.004, .034))):
        p = Y.pagina(e, .078, .102, (x, y, 0), (-3, 2, -2, 3)[i])
        b, t = p["bisagra"], .10 + .21 * i
        for u, g in ((-.2, 84), (0, 86), (.14, 104), (.34, 168), (.40, 178 - 1.2 * i), (.46, 174), (.52, 178 - 1.2 * i)):
            clave(b, max(-.2, t + u), rotation_euler=(math.radians(g), 0, 0))
        ritmo(b, "SINE", "EASE_IN_OUT")
    for q, x, y, g in (("cruzados", 0, .066, 0), ("mochila", -.026, .076, 6), ("mono", .027, .074, -6), ("bolso", -.050, .090, 4), ("gorra", .052, .092, -6), ("afro", .014, .100, 0), ("hombros", -.014, .104, 0)):
        persona(q, (x, y, 0), g, color=NARANJA, alto=.056)
    rodada(c, (.050, -.400, .098), (0, .02, .043), 55, 8, (0, .03, .04), empuje=.14, lado=-.05)


def reparto(c):
    """Desde arriba: las tareas llegan al jefe y él las reparte a sus agentes."""
    plato_papel(luz=.9)
    foco((-.6, .16, .24), (0, .02, .02), 7, .06, 5200, nombre="rasante")
    persona("cruzados", (0, .008, 0), 0, color=NARANJA, alto=.066)
    ag = [(-.050, .060), (.004, .086), (.054, .058), (.064, .004), (-.064, .008), (-.050, -.052), (.052, -.054), (.002, -.084)]
    for i, (x, y) in enumerate(ag):
        persona(("mochila", "bolso", "gorra", "movil", "panuelo", "afro", "mono", "hombros")[i], (x, y, 0), 0, color=NARANJA, alto=.040)
    r = random.Random(4)
    t = c.en("reparto", si_no=1.2) - .06
    for i, (x, y) in enumerate(ag):
        o, z, g = Z.tarea(ancho=.0195), .0006 + .0009 * i, r.uniform(-.3, .3)
        s, sale = -.12 + .125 * i, t + .065 * i
        d0, d1 = Vector((r.uniform(-.02, .02), -.24, .010)), Vector((r.uniform(-.004, .004), -.014 + r.uniform(-.003, .003), z))
        fin = Vector((x + .001, y - .0125, .0006))
        for u, l, h in ((s, d0, g - 1.4), (s + .26, d1 + Vector((0, 0, .001)), g - .1), (s + .32, d1, g), (sale, d1, g), (sale + .15, d1.lerp(fin, .5) + Vector((0, 0, .026)), g * .5), (sale + .30, fin, r.uniform(-.2, .2))):
            clave(o, u, location=l, rotation_euler=(0, 0, h))
        ritmo(o, "SINE", "EASE_IN_OUT")
    rodada(c, (.05, -.330, .360), (0, .004, .010), 58, 7, (0, 0, .02), empuje=.10, lado=-.03, giro=2)


def noticias(c):
    """Un agente desenrolla el periódico de la mañana como si fuera una alfombra."""
    plato_papel(hacia=(0, -.02, .02))
    L, y0 = .215, .120
    _, ro = Z.periodico((0, y0, 0), 0, L, (-.05, c.dura + .1))
    for q, dx in (("gorra", -.014), ("bolso", .016)):
        a = persona(q, (dx, y0 - L * .28 + .021, .0006), 0, color=NARANJA, pie=None, alto=.050)
        f = figura(a)
        x, y, z = f.rotation_euler
        for i in range(int(c.dura / .14) + 3):
            t = i * .14
            u = .28 + .72 * (t + .05) / (c.dura + .15)
            clave(a, t, location=(dx, y0 - L * u + .021, .0006 + (.0028 if i % 2 else 0)))
            clave(f, t, rotation_euler=(x + math.radians(7), y + math.radians(2.5 * (-1) ** i), z))
        ritmo(a, "SINE"), ritmo(f, "SINE")
    rodada(c, (.085, -.300, .205), (0, .012, .020), 54, 9, (0, -.02, .02), empuje=.10, lado=-.04)


def videos(c):
    """Una película larguísima pasa haciendo eses, y un agente la va cortando."""
    plato_papel(hacia=(0, 0, .03), luz=1.15)
    Z.pelicula(((-.26, -.030), (-.13, -.024), (-.01, -.018), (.062, .010), (.046, .046), (-.02, .056), (-.072, .078), (-.050, .116), (.04, .130), (.14, .150), (.30, .180)), c.dura, .085, n=44)
    persona("mono", (.030, -.062, 0), -6, color=NARANJA, alto=.050)
    T = Z.tijeras((.0075, -.058, .026), .052)
    T[0].rotation_euler = (0, math.radians(14), math.radians(-24))
    Z.abre_tijeras(T, *[(i * .21, 17 if i % 2 == 0 else 2) for i in range(int(c.dura / .21) + 3)])
    rodada(c, (.045, -.300, .098), (0, .012, .024), 50, 8, (0, -.03, .025), empuje=.12, lado=-.05)


def atril(c):
    """Un agente pasa las láminas de su presentación delante de los clientes."""
    plato_papel(hacia=(0, 0, .06))
    Z.atril((-.010, 0, 0), 4, (.26, .82))
    a = persona("mono", (.046, -.012, 0), -4, color=NARANJA, alto=.060)
    f = figura(a)
    x, y, z = f.rotation_euler
    for i in range(12):
        clave(f, i * .2, rotation_euler=(x, y + math.radians(2.2 * (-1) ** i), z))
    ritmo(f, "SINE")
    multitud(puntos=[(-.056 + .028 * i + (.012 if j else 0), -.082 - .030 * j) for j in range(2) for i in range(5)], gira=180, abre=8, alto=.036, quienes=(1, 2, 7, 8, 10, 11, 12, 13))
    rodada(c, (.030, -.350, .078), (.006, 0, .054), 52, 7, (0, -.01, .06), empuje=.10, lado=-.03)


def mensajes(c):
    """Al agente le saltan los mensajes por todos lados y, cuando se dice correo, llegan los sobres."""
    plato_papel(hacia=(0, 0, .05))
    a = persona("movil", (0, -.012, 0), 0, color=NARANJA, alto=.050)
    foco((.05, -.16, .03), (0, 0, .07), .35, .12, 5200, nombre="desde-abajo")
    for j, (x, y, d, f, al, an) in enumerate(((-.030, .004, "texto", "redondo", .050, .026), (.027, .002, "corto", "cuadro", .056, .024), (-.004, .012, "texto", "ovalo", .073, .026), (.040, .030, "pregunta", "redondo", .074, .025), (-.044, .030, "corto", "nube", .078, .026),
                                              (.020, .040, "corto", "ovalo", .100, .024), (-.026, .044, "pregunta", "cuadro", .102, .024), (.040, .008, "texto", "cuadro", .030, .021), (-.042, .006, "corto", "ovalo", .027, .021))):
        bota(globo((x, y, 0), d, f, al, an), -.42 + .15 * j)
    t = c.en("correo") - .16
    for k, (x, y, g, l) in enumerate(((-.027, -.030, 12, -1), (.024, -.032, -10, 1), (.001, -.046, 3, -1))):
        o = Z.sobre((x, y, .0086), g, .025, de_pie=True)
        s = t + .055 * k
        for u, dx, z, v in ((0, .10 * l, .030, 50 * l), (.13, .045 * l, .036, 25 * l), (.25, 0, .0084, -4 * l), (.31, 0, .0100, 3 * l), (.38, 0, .0085, 0)):
            clave(o, s + u, location=(x + dx, y, z), rotation_euler=(math.radians(-9), math.radians(v), math.radians(g)))
        ritmo(o, "SINE")
        Z.esconde(o, s)
    rodada(c, (.030, -.290, .022), (0, 0, .054), 52, 8, (0, -.02, .05), empuje=.10, lado=-.04)


def roles(c):
    """Una persona en cada puesto, y al lado de cada una crece la torre de lo que cuesta."""
    plato_papel(hacia=(.02, 0, .04))
    d = .064
    for i, q in enumerate(("sombrero", "bolso", "gorra", "panuelo", "cruzados")):
        x = -.086 + d * i
        persona(q, (x, .002, 0), 5 - 3 * i, alto=.054)
        Z.pila(8, (x + .0275, -.006, 0), t=-.55 + .30 * i, cada=.075, de=(.03, .16), r=.0118, semilla=i, gorda=2.3)
    recorrido(c, (0, (-.052, -.270, .046), (-.066, 0, .034)), (c.dura + .35, (.085, -.262, .046), (.072, 0, .036)), lente=54, f=7)


def balancin(c):
    """Setecientos euros en una punta. En la otra se sube una sola persona, y el dinero sale por los aires."""
    plato_papel(hacia=(0, 0, .04))
    h = .024
    _, ta = Z.balancin(largo=.128, alto=h)
    t, g0, g1 = c.en("pagas", si_no=1.4) + .10, math.radians(-10.6), math.radians(10.6)
    for u, g in ((0, g0), (t, g0 * .995), (t + .10, g1 * 1.03), (t + .17, g1 * .84), (t + .25, g1), (c.dura + .3, g1 * .99)):
        clave(ta, u, rotation_euler=(0, g, 0))
    ritmo(ta, "SINE")
    r = random.Random(6)
    for i, m in enumerate(Z.pila(7, (-.047, 0, 0), r=.0125, gorda=2.0)):
        m.parent = ta
        l, w = Vector(m.location), m.rotation_euler.z
        clave(m, 0, location=l, rotation_euler=(0, 0, w))
        clave(m, t + .03, location=l, rotation_euler=(0, 0, w))
        k = .010 + .0085 * i
        dx, dy, a, b = r.uniform(-.004, .012), r.uniform(-.010, .010), r.uniform(-.8, .8), r.uniform(-.9, .9)
        clave(m, t + .26, location=l + Vector((dx * .6, dy * .6, k)), rotation_euler=(a, b, w + .4))
        clave(m, t + .26 + .25, location=l + Vector((dx, dy, k * .72)), rotation_euler=(a * 2, b * 2, w + .8))
        clave(m, t + .26 + .55, location=l + Vector((dx * 1.3, dy * 1.3, -.001 + .0015 * i)), rotation_euler=(a * 2.4, b * 2.4, w + 1))
        ritmo(m, "SINE", "EASE_IN_OUT")
    p = persona("cruzados", (0, 0, 0), 0, pie=None, alto=.062)
    p.parent = ta
    z0 = p.rotation_euler.z
    R = Matrix.Rotation(-g0, 3, "Y")
    suelo = lambda x, z: R @ (Vector((x, 0, z)) - Vector((0, 0, h)))
    for u, l, g in ((0, suelo(.079, 0), -g0), (t - .52, suelo(.078, 0), -g0), (t - .42, suelo(.077, .001), -g0 + .06), (t - .20, suelo(.064, .066), -g0 - .05), (t, Vector((.045, 0, 0)), 0), (t + .12, Vector((.045, 0, .0004)), -g1 * .8), (t + .30, Vector((.045, 0, 0)), -g1 * .55), (c.dura + .3, Vector((.045, 0, 0)), -g1 * .6)):
        clave(p, u, location=l, rotation_euler=(0, g, z0))
    ritmo(p, "SINE")
    rodada(c, (.030, -.345, .052), (.002, 0, .046), 41, 9, (0, 0, .03), empuje=.07, lado=-.03)


def rueda(c):
    """El equipo humano, cada uno corriendo dentro de su rueda, sin llegar a ningún sitio."""
    plato_papel(hacia=(0, 0, .04))
    for k, (x, y, v, q) in enumerate(((0, 0, 1.0, "corre"), (.082, .085, .85, "mochila"), (-.080, .100, .92, "corre"), (.016, .200, .8, "mochila"))):
        p, g = Z.rueda((x, y, 0), .036)
        for t in (0, c.dura + .2):
            clave(g, t, rotation_euler=(0, 2 * math.pi * v * t + k, 0))
        ritmo(g, "LINEAR")
        a = persona(q, (x + .001, y - .001, .0080), 0, pie=None, alto=.088 if q == "corre" else .055)
        f = figura(a)
        ex, ey, ez = f.rotation_euler
        for i in range(int(c.dura / .12) + 3):
            clave(f, i * .12, rotation_euler=(ex, ey + math.radians(4 + 5 * (-1) ** i), ez), location=(0, 0, .0001 + (.0030 if i % 2 else 0)))
        ritmo(f, "SINE")
    rodada(c, (.070, -.300, .058), (0, 0, .042), 56, 8, (0, -.005, .04), empuje=.11, lado=-.05)


def cadena(c):
    """De forma humana: una guirnalda de muñecos de papel se abre y todos van de la mano."""
    from piezas import papel_mas as N
    plato_papel(hacia=(0, 0, .03), luz=.62)
    foco((-.26, .30, .22), (0, 0, .02), 5, .05, 4400, nombre="contraluz")
    N.guirnalda(11, (0, 0, 0), -7, .030, t0=-.12, t1=.80)
    rodada(c, (.045, -.262, .016), (.002, 0, .037), 62, 6, (0, -.01, .03), empuje=.12, lado=-.045)


def mostrador(c):
    """Un puesto de mercado: el paquete pasa al cliente y al cliente le salta el corazón."""
    plato_papel(hacia=(0, 0, .05))
    foco((.02, -.10, .10), (.01, .01, .045), .22, .08, 3600, nombre="puesto")
    Z.mostrador((.012, 0, 0))
    persona("sombrero", (.022, .020, 0), -6, alto=.060)
    a = persona("abuela", (-.052, -.016, 0), 4, alto=.054)
    q = Z.paquete((.024, -.002, .0262))
    for t, x in ((0, .024), (.18, .023), (.62, -.018), (c.dura + .2, -.019)):
        clave(q, t, location=(x, -.002, .0262))
    ritmo(q, "CUBIC", "EASE_IN_OUT")
    trota(a, 0, .62, (-.046, -.016))
    bota(globo((-.052, -.008, 0), "corazon", "redondo", a["alto"] + .005, .026, color=KRAFT), c.en("cliente") - .22)
    rodada(c, (-.050, -.310, .052), (-.012, 0, .046), 45, 8, (-.01, -.01, .04), empuje=.10, lado=.045)


def delante(c):
    """Dos personas se acercan hasta quedar una delante de la otra, a la misma luz."""
    plato_papel(hacia=(0, 0, .03), luz=.42)
    foco((0, .24, .13), (0, 0, .03), 4.2, .05, 4200, nombre="contraluz")
    foco((-.05, -.18, .10), (0, 0, .035), .55, .08, 4600, nombre="cara")
    for q, g, x0, x1, al in (("embarazada", 0, -.032, -.0150, .056), ("mochila", 180, .034, .0165, .058)):
        a = persona(q, (x0, 0, 0), g, alto=al)
        trota(a, 0, .88, (x1, 0), .22, .0030)
        clave(a, c.dura + .3, location=(x1 * .93, 0, 0), rotation_euler=a.rotation_euler)
        ritmo(a, "SINE")
    rodada(c, (.030, -.215, .022), (0, 0, .034), 58, 6, (0, -.002, .04), empuje=.14, lado=-.045)
