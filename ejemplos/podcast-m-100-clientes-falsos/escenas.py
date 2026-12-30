"""Las escenas de «mil clientes de papel». Mundo: cemento gris, gente de cartulina, y el rojo solo para lo que importa. Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
import math

from taller import *
from piezas import gente_papel as G
from piezas.gente_papel import ROJO, balancea, etiqueta, figura, globo, levanta, multitud, perro, persona, plato_papel, salta, trota
from piezas.munecos import padre, pega


def espejo(c):
    """Una sola persona delante de un espejo negro. En el reflejo hay una multitud que en la mesa no está."""
    plato_papel(hacia=(0, -.03, .05))
    t = c.en("predijo", si_no=.5)
    G.espejo()
    persona("mochila", (-.010, -.048, 0), 24, color=ROJO)
    G.gentio_reflejado(ola=(-.42, t + .55))
    rodada(c, (.042, -.455, .140), (0, 0, .071), 70, 8, (0, .02, .05), empuje=.12, lado=-.02)


def estrellas(c):
    """Ochenta mil estrellas caen sobre la marca de GitHub y la van enterrando."""
    from piezas import papel_mas as N
    plato_papel(hacia=(0, .01, .02))
    N.disco_github((0, .006, .0155), -7, .0175, 50)
    G.estrellas((0, .004, 0), None, 20, n=70)
    k = 160 / 30 / (c.dura * .95)
    G.estrellas((0, -.004, 0), -.55, ritmo=k)
    G.estrellas((.006, .030, 0), -.30, 70, ritmo=k)
    rodada(c, (.05, -.235, .175), (0, .006, .013), 70, 4.5, (0, -.002, .016), empuje=.14, lado=-.04)


def red(c):
    """La red, vista desde arriba: gente repartida por la mesa y un hilo rojo que los va uniendo desde el del medio."""
    plato_papel()
    q = [(0, 0), (-.040, .022), (.038, .030), (-.022, .066), (.020, .072), (.058, .078), (-.060, .076), (-.044, -.030), (.034, -.034), (-.006, -.066), (-.052, -.080), (.050, -.082), (.004, -.116)]
    for i, (x, y) in enumerate(q):
        persona((i * 5 + 2) % 18, (x, y, 0), color=ROJO if i == 0 else None)
    G.red([(x + .004, y - .006) for x, y in q], t=0, cada=.036, dura=.26)
    rodada(c, (.05, -.32, .45), (0, .034, .008), 72, 6, (0, 0, .02), empuje=.10, lado=-.03, giro=4)


def multitud_(c):
    """Uno solo, en rojo, y a su alrededor se levantan miles."""
    plato_papel()
    multitud(1700, (-.55, .03, .55, 1.4), ola=(0, .85), desde=(0, .06), hueco=[(0, .055, .035)])
    persona("movil", (0, .055, 0), color=ROJO)
    rodada(c, (0, -.30, .155), (0, .12, .022), 66, 4, (0, .055, .03), empuje=-.14, sube=.03)


def tipos(c):
    """De todo tipo, de edad, de lugares: la cámara va a ras de mesa y se para en cada pareja cuando se la nombra: una guitarra y una silla de ruedas, una niña y su abuela, dos que viajan."""
    plato_papel()
    e, l = c.en("edad"), c.en("lugares")
    for q, x, y, t in (("guitarra", -.002, .002, -.30), ("ruedas", .026, -.002, -.12), ("afro", .012, .050, -.2), ("gorra", .046, .046, .1),
                       ("nina", .078, -.004, e - .38), ("abuela", .102, .004, e - .24), ("embarazada", .090, .054, e - .2), ("baston", .122, .050, e),
                       ("mochila", .154, .002, l - .40), ("sombrero", .182, -.004, l - .24), ("panuelo", .166, .052, l - .2), ("mono", .200, .056, l)):
        levanta(persona(q, (x, y, 0), -6 + int(abs(x) * 900) % 13, color=ROJO if q == "abuela" else None), t, .34)
    m = lambda t, x, y=-.205: (t, (x - .020, y, .014), (x, 0, .030), (x, 0, .03))
    recorrido(c, m(0, .010), m(e - .42, .014, -.203), m(e - .02, .088, -.198), m(l - .42, .093, -.194), m(l, .166, -.192), m(c.dura, .171, -.184), lente=60, f=5)


def comentan(c):
    """Desde el suelo: a cada uno le salta su bocadillo por encima de la cabeza y tapan el cielo."""
    plato_papel(hacia=(0, 0, .05))
    foco((.05, -.16, .02), (0, 0, .07), .42, .12, 5200, nombre="desde-abajo")
    for j, (i, x, y, d, f, an, al) in enumerate((("mochila", -.004, -.030, "estrella", "nube", .030, .006), ("bolso", -.030, -.006, "corazon", "redondo", .027, .004), ("gorra", .025, -.004, "texto", "cuadro", .026, .010), ("afro", -.012, .036, "pregunta", "ovalo", .026, .018), ("baston", .044, .040, "corto", "nube", .024, .022), ("nina", -.050, .040, "corto", "redondo", .024, .030), ("guitarra", .014, .070, "corazon", "ovalo", .024, .036))):
        a = persona(i, (x, y, 0), 6 - 4 * (j % 4), color=ROJO if j == 0 else None)
        g = globo((x, y + .006, 0), d, f, a["alto"] + al, an)
        t = .02 + .11 * j
        salta(g, t, .55)
        for o in [g, *g.children_recursive]:
            clave(o, 0, hide_render=True)
            clave(o, t + .05, hide_render=False)
    rodada(c, (.030, -.245, .010), (-.001, 0, .052), 58, 5, (0, -.02, .05), empuje=.12, lado=-.03)


def tienda(c):
    """Por encima del hombro de la dueña: se encienden las luces de su tienda y en el escaparate hay un perro vestido."""
    plato_papel(hacia=(0, 0, .06), luz=.75)
    G.enciende(G.tienda(encendida=False), max(.04, c.en("tienda") - .22))
    persona("movil", (-.0715, -.268, 0), 172, color=ROJO)
    rodada(c, (-.086, -.44, .046), (-.010, 0, .060), 70, 15, (-.03, -.05, .06), empuje=.07, lado=.002, sube=.004)


def perfiles(c):
    """Empieza cerca de unos pocos perfiles y la cámara sube: tapan la mesa entera."""
    from piezas import papel_mas as N
    plato_papel()
    foco((-.7, .2, .22), (0, 0, 0), 9, .10, 5200, nombre="rasante")
    N.tapete(c, 18, 8, antes=9, hasta=c.dura - .35, gira=9)
    recorrido(c, (0, (.02, -.075, .34), (0, 0, 0)), (c.dura + .5, (-.02, -.20, 1.02), (0, .01, 0)), lente=70, f=7)


def dino(c):
    """Mi perro, un dinosaurio: entra a saltitos hasta el objetivo y detrás su dueña se enamora."""
    plato_papel(hacia=(0, 0, .025))
    a = persona("bolso", (.0165, .040, 0), -10, color=ROJO)
    d = perro("salchicha", "dinosaurio", (-.062, -.030, 0), 14, largo=.060)
    trota(d, 0, max(.8, c.en("mi") - .1), (-.021, -.026))
    g = globo((.0165, .046, 0), "corazon", "redondo", a["alto"] + .005, .027)
    t = c.en("gusta") - .08
    salta(g, t)
    for o in [g, *g.children_recursive]:
        clave(o, 0, hide_render=True)
        clave(o, t + .04, hide_render=False)
    k = c.en("mi")
    recorrido(c, (0, (.040, -.200, .013), (.010, 0, .036), (.0165, .04, .03)), (t + .3, (.037, -.194, .013), (.010, 0, .036), (.0165, .04, .03)), (k + .1, (.030, -.192, .014), (-.002, -.006, .033), (.004, -.024, .022)), (c.dura, (.022, -.176, .014), (-.0005, -.008, .032), (.004, -.024, .022)), lente=62, f=5)


def caro(c):
    """La etiqueta, enorme, cuelga delante del cliente. La mira, dice que no y se va."""
    plato_papel(hacia=(0, 0, .04))
    q = padre("cuelga", (-.0125, -.040, .150))
    e = etiqueta((0, 0, -.082), 8, .034, texto="€€€", color=ROJO, tinta="#F1E6D2", hebra=[(0, .0011, -.0006), (.0004, .0006, .02), (0, 0, .05), (0, 0, .10)])
    pega(q, e)
    balancea(q, -.25, 3.2, 3.4, 1.0)
    a = persona("cruzados", (.0115, .004, 0), -14)
    t = c.en("ese")
    trota(a, t, c.dura + .9, (.085, .035))
    clave(a, 0, rotation_euler=(0, 0, math.radians(-14)))
    clave(a, t - .05, rotation_euler=(0, 0, math.radians(-14)))
    clave(a, t + .18, rotation_euler=(0, 0, math.radians(40)))
    recorrido(c, (0, (.012, -.232, .016), (.001, 0, .040), (-.0125, -.040, .05)), (t - .5, (.010, -.226, .016), (.001, 0, .040), (-.0125, -.040, .05)), (t - .1, (.008, -.222, .016), (.002, 0, .040), (.0115, .004, .04)), (c.dura, (.006, -.212, .016), (.004, 0, .039), (.016, .006, .04)), lente=64, f=5)


def favorito(c):
    """El caniche vestido de abeja, en lo alto de su peana y a oscuras: se le enciende un foco encima."""
    plato_papel(hacia=(0, 0, .05), luz=.16)
    t = c.en("favorito") - .30
    foco((-.05, .20, .16), (0, 0, .05), 3.2, .05, 6400, nombre="contraluz")
    for en, w, k in (((-.035, -.10, .235), 1.25, 4300), ((.10, -.20, .08), .28, 5200)):
        l = foco(en, (0, 0, .040), w, .035, k, nombre="canon")
        for u, x in ((0, .02), (t, .02), (t + .07, 1.25), (t + .22, 1)):
            l.data.energy = w * x
            l.data.keyframe_insert("energy", frame=1 + u * FPS)
    pe = G._torno("peana-gana", [(0, 0), (.0240, 0), (.0245, .0006), (.0245, .0150), (.0236, .0160), (0, .0160)], G._veta("#8A5B3A"), 72)
    obj("peana", pe) if not hasattr(pe, "location") else None
    d = perro("caniche", "abeja", (-.004, 0, .0160), 8, largo=.054)
    trota(d, t, t + .5, (-.001, 0))
    rodada(c, (.040, -.215, .014), (.001, 0, .049), 60, 6, (0, -.004, .045), empuje=.09, lado=-.045)


def avalancha(c):
    """Miles y miles y miles: los bocadillos caen y le llegan al cuello."""
    plato_papel()
    persona("movil", color=ROJO)
    G.avalancha(t=-.35, ritmo=5.4 / (c.dura + .25))
    rodada(c, (.05, -.29, .245), (0, -.002, .020), 66, 5, (0, -.004, .034), empuje=.13, lado=-.05, giro=5)


def compra(c):
    """Se abre la puerta de la tienda y el perro sale con su disfraz, directo hacia su comprador."""
    plato_papel(hacia=(.02, -.04, .05), luz=.8)
    G.tienda(vestido=("bulldog", "capa"))
    pu = next(o for o in D.objects if o.name.startswith("puerta"))
    t = c.en("compra")
    clave(pu, max(0, t - .50), rotation_euler=(0, 0, math.radians(6)))
    clave(pu, max(.2, t - .05), rotation_euler=(0, 0, math.radians(112)))
    ritmo(pu, "CUBIC", "EASE_OUT")
    a = persona("sombrero", (.006, -.098, 0), 24, color=ROJO)
    d = perro("salchicha", "dinosaurio", (.056, .022, .0112), 52, izquierda=True, largo=.046)
    t0, t1 = t - .10, min(c.dura - .25, t + 1.15)
    A, B, n = Vector((.056, .022)), Vector((.026, -.074)), max(4, round((t1 - t0) / .24))
    for i in range(2 * n + 1):
        u = i / (2 * n)
        u = u * u * (3 - 2 * u)
        q = A.lerp(B, u)
        z = .0112 * min(1, max(0, (q.y + .030) / .014))
        clave(d, t0 + (t1 - t0) * i / (2 * n), location=(q.x, q.y, z + (.0036 if i % 2 else 0)))
    ritmo(d, "SINE", "EASE_IN_OUT")
    g = globo((.006, -.092, 0), "corazon", "redondo", a["alto"] + .005, .024)
    salta(g, t1 - .05)
    for o in [g, *g.children_recursive]:
        clave(o, 0, hide_render=True)
        clave(o, t1, hide_render=False)
    foco((.16, -.30, .10), (.02, -.06, .03), 1.2, .12, 4800, nombre="cara")
    recorrido(c, (0, (.150, -.505, .060), (.018, -.02, .080), (.02, -.06, .04)), (t + .15, (.140, -.480, .058), (.018, -.024, .076), (.02, -.07, .03)), (c.dura, (.118, -.325, .046), (.014, -.080, .034), (.012, -.088, .028)), lente=62, f=8)


def entrevista(c):
    """El comprador, con su perro delante, y un micrófono que se le acerca: le salta la respuesta."""
    plato_papel(hacia=(0, 0, .03))
    a = persona("sombrero", (-.004, .006, 0), 4, color=ROJO)
    perro("salchicha", "dinosaurio", (-.0215, -.012, 0), 8, largo=.036)
    t = c.en("entrevistar")
    m = G.microfono((.034, -.040, 0), 0, alto=.037, tam=1.45)
    for u, x in ((0, .046), (max(.25, t - .1), .0200), (c.dura, .0195)):
        clave(m, u, location=(x, -.040, 0))
    ritmo(m, "CUBIC", "EASE_OUT")
    g = globo((-.004, .012, 0), "texto", "redondo", a["alto"] + .002, .030)
    salta(g, t - .02, .6)
    for o in [g, *g.children_recursive]:
        clave(o, 0, hide_render=True)
        clave(o, t + .03, hide_render=False)
    rodada(c, (.030, -.222, .024), (.003, 0, .042), 60, 8, (0, -.012, .035), empuje=.10, lado=-.03)


def ideal(c):
    """De la multitud caen todos menos uno, el cliente ideal, con su perro."""
    plato_papel()
    t = c.en("ideal")
    multitud(760, (-.30, -.10, .30, .50), tumba=(max(.1, t - .55), t + .35), desde=(.30, -.1), hueco=[(-.004, .028, .026)])
    persona("sombrero", (-.008, .030, 0), color=ROJO)
    perro("salchicha", "dinosaurio", (.020, .026, 0), -4, izquierda=True, largo=.040)
    rodada(c, (.03, -.40, .135), (0, .045, .036), 70, 4.2, (0, .030, .03), empuje=.24, lado=-.03, sube=-.02)


def estudiante(c):
    """De noche, pegados a las manos del estudiante: solo le alumbra el portátil. La cámara se abre y detrás se levanta la gente que ha creado."""
    from piezas import papel_mas as N
    plato_papel(luz=.13)
    G.silla((-.012, 0, 0))
    persona("teclea", (-.012, 0, 0), pie=None, color=ROJO)
    G.mesita((-.012, 0, 0))
    G.portatil((.0024, 0, .0182), luz=.030, t=None, cara=(-.0125, -.010, .0135))
    N.libros((-.030, .012, 0), -20, 6, 5)
    u = c.en("IA", si_no=c.dura - .8)
    multitud(520, (-.26, .050, .26, .50), ola=(max(.3, c.en("chino") - .15), u - .05), desde=(0, .05), gira=0)
    foco((-.22, .10, .24), (0, .14, .02), 2.4, .2, 6400, nombre="gente")
    q = max(.5, c.en("chino") - .1)
    recorrido(c, (0, (.034, -.098, .032), (.000, 0, .0235), (-.002, -.002, .024)), (q, (.030, -.112, .034), (-.001, 0, .0245), (-.002, -.002, .026)), (c.dura, (.016, -.232, .056), (0, .01, .034), (-.002, .010, .028)), lente=64, f=6.5)


def nuca(c):
    """Por detrás del estudiante: su pantalla encendida y, al otro lado de la mesa, la gente que se levanta."""
    plato_papel(luz=.13)
    G.silla((-.012, 0, 0))
    persona("teclea", (-.012, 0, 0), pie=None, color=ROJO)
    G.mesita((-.012, 0, 0))
    G.portatil((.0024, 0, .0182), luz=.030, t=None, cara=(-.0125, -.010, .0135))
    multitud(560, (-.05, .040, .52, .52), ola=(-.1, c.dura * .72), desde=(.02, .03), gira=-24)
    foco((-.16, .06, .24), (.10, .16, .02), 2.6, .2, 6400, nombre="gente")
    rodada(c, (-.092, -.122, .046), (.006, .010, .029), 62, 6.5, (-.004, 0, .026), empuje=-.22, lado=.012)


def destrozo(c):
    """A la idea, el perro disfrazado, le cae encima una lluvia de aspas y pulgares hacia abajo: el primero la tumba."""
    from piezas import papel_mas as N
    plato_papel()
    d = perro("salchicha", "dinosaurio", (0, 0, 0), 8, largo=.056, pie=None)
    f, g, h = figura(d), .22, .030
    b = G.bocadillo("aspa", "redondo", (.05, -.012, .08), -10, .034)
    for t, en, r in ((0, (.056, -.016, .110), (10, 40, -10)), (g, (.022, -.004, .024), (6, -12, -6)), (g + .12, (.034, -.022, .018), (-30, -50, -20)), (g + .30, (.044, -.036, .0010), (-88, -8, -34)), (c.dura + .2, (.044, -.036, .0010), (-88, -8, -34))):
        clave(b, t, location=en, rotation_euler=[math.radians(a) for a in r])
    ritmo(b, "SINE", "EASE_IN")
    x, _, z = f.rotation_euler
    for t, a, bota in ((0, 0, 0), (g, 0, 0), (g + .13, -72, .012), (g + .30, -163, .002), (g + .39, -176, .005), (g + .50, -168, 0), (c.dura + .1, -168.5, 0)):  # patas arriba
        q = math.radians(a)
        clave(f, t, location=(.003 * min(1, -a / 160), 0, h * math.sin(q / 2) ** 2 + .008 * abs(math.sin(q)) + bota + .0002), rotation_euler=(x, q, z))
    ritmo(f, "SINE", "EASE_IN_OUT")
    N.lluvia_mala(t=.05, ritmo=5.2 / max(.5, c.dura - .45))
    rodada(c, (.046, -.290, .187), (-.005, 0, .014), 62, 6, (0, -.010, .012), empuje=.10, lado=-.03, giro=-4)


def millones(c):
    """Sigue en su mesa y le llueve el dinero encima."""
    from piezas import papel_mas as N
    from piezas import laton as Y
    plato_papel(luz=.8)
    Y.reflejos((0, 0, .03))
    G.silla((-.012, .020, 0))
    persona("teclea", (-.012, .020, 0), pie=None, color=ROJO)
    G.mesita((-.012, .020, 0))
    G.portatil((.0063, .020, .0182), luz=.05)
    N.libros((-.030, .032, 0), -20, 6, 5)
    t = -.55
    for k, (x, y, g, n) in enumerate(((.005, .115, 0, 240), (.118, .030, 130, 240), (-.128, .025, 60, 240), (.075, -.085, 200, 70), (-.085, -.080, 290, 60))):
        Y.monton(n, (x, y, 0), g, t0=t + .06 * k)
    recorrido(c, (0, (.052, -.215, .040), (-.001, .01, .028), (-.004, .018, .028)), (c.dura, (.030, -.290, .110), (0, .01, .026), (-.002, .012, .024)), lente=62, f=5)


def oleada(c):
    """Desde arriba y con la luz rasante: alrededor de uno rojo se levantan todos, con sus sombras largas."""
    plato_papel(luz=.5)
    foco((-.9, .25, .20), (0, .02, .02), 26, .05, 4600, nombre="rasante")
    multitud(1100, (-.34, -.30, .34, .50), ola=(-.12, c.dura * .72), desde=(0, 0), hueco=[(0, .004, .034)])
    persona("movil", (0, 0, 0), color=ROJO)
    rodada(c, (.03, -.24, .335), (0, .004, .012), 58, 7, (0, 0, .02), empuje=-.45, giro=-7)


def cadena(c):
    """De forma humana: una guirnalda de muñecos de papel se abre y todos van de la mano."""
    from piezas import papel_mas as N
    plato_papel(hacia=(0, 0, .03), luz=.55)
    foco((-.26, .30, .22), (0, 0, .02), 5, .05, 4400, nombre="contraluz")
    N.guirnalda(11, (0, 0, 0), -7, .030, t0=-.12, t1=min(.75, c.dura * .75), roja=5)
    rodada(c, (.045, -.262, .016), (.002, 0, .037), 62, 6, (0, -.01, .03), empuje=.12, lado=-.045)