"""Las escenas de «el bot de las seis piezas». Mundo: mesa de cemento, casi negro detrás, gente y cosas de cartulina, y un muñeco articulado de cartón. El azul es solo del vestido que piden y de cada pieza que se le pone al bot.

Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
import math

import numpy as np

from taller import *
from piezas import botp_robot as B
from piezas import gente_papel as G
from piezas.botp_robot import CREMA, HUESO, K, KRAFT, TINTA, TOSTADO, VIVO, anda_bot, bot, claves, habla, lam, llega, maniqui, polaroid, vestido
from piezas.gente_papel import balancea, cartulina, cuelga, etiqueta, levanta, multitud, persona, plato_papel, trota, vacio

grados = math.radians


def esconde(o, t, antes=True):
    """`o` y lo suyo no se ven antes del segundo `t` (o, con antes=False, a partir de él)."""
    for q in (o, *o.children_recursive):
        clave(q, -1, hide_render=antes)
        clave(q, t, hide_render=not antes)


def alambre(padre, x, z, y=.0012, r=.00028):
    """El alambre y el disco que aguantan de pie algo que no llega a la mesa."""
    return cuelga(padre, G._palo("alambre", (x, y, 0), (x, y, z), r, G.metal("#B9BCC0", .3, .08)), obj("disco", G._torno("disco", [(0, 0), (.0034, 0), (.0035, .0003), (.0034, .0006), (0, .0006)], cartulina(TOSTADO), 28), None, (x, y, 0)))


def boca_en(b):
    """Dónde está la boca del bot, en la mesa."""
    s = b.p.scale.x
    return Vector(b.p.location) + Vector((0, -.004 * s, (30 * len(b.pierna) / 2 + 44 + B.BOCA[1]) * K * s))


def clienta(c):
    """La clienta con su móvil. Le salta un bocadillo con un vestido colgado dentro, y al decir «azul» el vestido gira y es azul."""
    plato_papel(hacia=(0, 0, .05))
    persona("movil", (.012, 0, 0), -6)
    g = vacio("bocadillo", (-.004, .004, 0))
    k, z = .0008, .0445
    f = G.junta([G.ovalo(0, 27, 26, 20.5), G.mancha((2, 10), (14, 12), (13, 5), (17, -2, 1), (7, 3))], 2)
    q = vacio("figura", (0, 0, z))
    cuelga(q, lam("bocadillo-hueco", [(HUESO, 0, G.quita(f, G.ovalo(0, 27, 21.5, 16.4)))], k=k, caja=(-32, -6, 32, 52), paso=.3))
    v = vacio("cuelga", (0, -.0004, 27 * k))
    kv = .00039
    cuelga(v, vestido(color=CREMA, k=kv, en=(0, -.0001, 0)), vestido(color=VIVO, k=kv, gira=180, en=(0, .0001, 0)), G.hilo([(0, 0, 27 * kv), (0, 0, 16.4 * k)], .00018, KRAFT, 0))
    cuelga(q, v)
    alambre(g, .0085, z + .008, .0006)
    cuelga(g, q)
    for t, a in ((0, -34), (.14, 9), (.28, -4), (.42, 1.5), (.56, 0)):
        clave(q, t, rotation_euler=(0, grados(a), 0))
    ritmo(q, "SINE", "EASE_IN_OUT")
    t = c.en("azul")
    claves(v, "z", (0, -30), (.35, 16), (.7, -10), (t - .30, -14), (t + .12, 196), (t + .34, 172), (t + .55, 182), (c.dura + .2, 178))
    rodada(c, (.030, -.232, .030), (.002, 0, .050), 54, 6, (.0, 0, .05), empuje=.10, lado=-.03)


def _menu(en, escala, camino, filas=8):
    b = bot(en, 0, escala)
    m = boca_en(b)
    L = B.Lengua([(m.x, m.y + .012 * escala, m.z), (m.x, m.y - .006 * escala, m.z), *[(m.x + x, y, z) for x, y, z in camino]], filas, K * escala)
    return b, L


def lengua(c):
    """Un bot enorme, sin ojos, le saca la lengua a la cámara: es el menú, 1, 2, 1, 2, y no se acaba. Los clientes se dan la vuelta y se van."""
    plato_papel(hacia=(0, -.02, .06))
    e = 2.3
    b, L = _menu((0, .045, 0), e, [(0, .018, .034), (0, -.030, .0012), (0, -.10, .0010), (.004, -.18, .0010), (.012, -.42, .0010)], 11)
    a = L.hasta(-.045)
    L.saca((-.6, a), (c.dura + .1, a + .215), modo="LINEAR")
    claves(b.cabeza, "y", (0, -2), (c.dura * .5, 2.5), (c.dura + .2, -1.5))
    for i, x, y, t, g in (("movil", -.040, -.030, .30, 20), ("gorra", .042, -.036, .05, -10), ("mochila", .062, .004, .5, 10), ("bolso", -.062, .002, .15, -14)):
        q = persona(i, (x, y, 0), g)
        s = 1 if x > 0 else -1
        trota(q, t, c.dura + 1.1, (x + s * .075, y - .012))
    rodada(c, (.030, -.400, .078), (.001, 0, .066), 56, 7, (0, .02, .06), empuje=.10, lado=-.025)


def menu(c):
    """De cerca y desde arriba: la tira sale a tirones, primero el 1 y luego el 2, delante de la clienta."""
    plato_papel(hacia=(0, -.05, .02))
    e = 1.7
    b, L = _menu((0, .022, 0), e, [(0, .004, .022), (0, -.026, .0010), (0, -.10, .0010), (0, -.34, .0010)], 7)
    t1, t2, y = c.en("1"), c.en("2"), -.074
    uno, dos = L.fila(0, y), L.fila(1, y)
    L.saca((-.1, uno - .030), (t1, uno), (t1 + .55, uno + .001), (t2 - .28, uno + .003), (t2, dos), (c.dura + .1, dos + .001))
    persona("movil", (.036, -.060, 0), 6)
    rodada(c, (.050, -.300, .160), (.006, -.030, .050), 58, 7, (0, y, .005), empuje=.12, lado=-.05)


def seva(c):
    """La clienta le da la espalda al bot, que se queda en primer plano con la lengua fuera, y se va a la tienda de enfrente."""
    plato_papel(hacia=(.01, .02, .05), luz=.85)
    B.tienda_ropa((.022, .085, 0), -10, pintura="#5B4A40", rojo="#9A8258", color=TOSTADO)
    b, L = _menu((-.024, -.110, 0), .8, [(.012, -.121, .012), (.022, -.129, .0008), (.05, -.145, .0008), (.09, -.165, .0008)], 4)
    a = L.hasta(-.136)
    L.saca((-.2, a + .014), (c.dura, a + .017))
    claves(b.cabeza, "y", (0, 0), (.5, -7), (c.dura, -8))
    q = persona("movil", (.004, -.062, 0), 178)
    trota(q, -.15, c.dura + .25, (.060, .040), paso=.24)
    rodada(c, (-.006, -.440, .064), (.010, 0, .066), 60, 11, (.01, -.06, .03), empuje=.07, lado=.012)


def boca(c):
    """Primera pieza: la boca azul entra de lado, encaja en el hueco y el bot se pone a hablar."""
    plato_papel(hacia=(0, 0, .045))
    b = bot((0, 0, 0), 0, 1.6, boca=True)
    t = c.en("IA")
    llega(b.boca, -.20, .20 + t, (.030, -.012, -.006), (0, 55, -30))
    d = vacio("mueve")
    b.boca.parent = d
    d.parent = b.cabeza
    hijo = [o for o in b.boca.children][0]
    r, u = random.Random(4), t + .22
    q = [(0, 1), (u, 1)]
    while u < c.dura:
        u += r.uniform(.075, .12)
        q.append((u, r.uniform(.25, .5) if len(q) % 2 else r.uniform(1, 1.25)))
    claves(hijo, "alto", *q)
    claves(b.cabeza, "y", (0, -3), (t - .08, -3), (t + .02, 4), (t + .22, 0), (t + .7, -5), (c.dura + .2, 5))
    rodada(c, (.050, -.215, .040), (.001, 0, .053), 72, 6, (0, -.004, .046), empuje=.10, lado=-.04)


def inventa(c):
    """Le preguntan el precio y se le abre detrás de la cabeza un abanico de etiquetas, cada una con una cosa distinta."""
    plato_papel(hacia=(0, 0, .06))
    e = 1.15
    b = bot((0, 0, 0), 0, e, boca=True)
    z = (44 + 16) * K * e
    ts, n = ["€", "€€€", "?", "€€", "€€€€", "?", "€", "€€€", "€€"], 9
    for i, x in enumerate(ts):
        q = vacio("varilla", (0, .0032 + .0009 * i, z))
        o = etiqueta((0, 0, .066), random.Random(i).uniform(-3, 3), .034, texto=x, color=VIVO if i in (1, 4, 7) else (CREMA, HUESO, TOSTADO)[i % 3], tinta=HUESO if i in (1, 4, 7) else TINTA)
        cuelga(q, o)
        fin = -84 + 21 * i
        for t, a in ((-.05, -96), (.05, -92), (.16 + .055 * i, fin + 5), (.30 + .055 * i, fin - 2), (.44 + .055 * i, fin), (c.dura + .4, fin + 2)):
            clave(q, t, rotation_euler=(0, grados(a), 0))
        ritmo(q, "SINE", "EASE_IN_OUT")
    habla(b, .05, c.dura, 3)
    claves(b.cabeza, "y", (0, -6), (.3, 6), (.6, -6), (.9, 6), (c.dura + .1, -4))
    claves(b.brazo[0], "y", (0, 10), (.45, 58), (.8, 50), (c.dura, 60))
    claves(b.brazo[1], "y", (0, -10), (.45, -58), (.8, -50), (c.dura, -60))
    rodada(c, (.030, -.330, .050), (0, 0, .066), 47, 8, (0, 0, .05), empuje=.09, lado=-.035)


def _salto(o, t0, t1, a, cima, z, gira=0):
    """De la mesa a la cabeza abierta: sube en arco hasta `cima` y cae dentro, donde ya no se ve."""
    a, m, z = Vector(a), Vector(cima), Vector(z)
    n = 14
    for i in range(n + 1):
        u = i / n
        w = u / .72
        p = a.lerp(m, w) + Vector((0, 0, .030 * 4 * w * (1 - w))) if w < 1 else m.lerp(z, ((u - .72) / .28) ** 1.4)
        clave(o, t0 + (t1 - t0) * u, location=p, rotation_euler=(0, grados(gira * (1 - min(1, w))), 0))
    ritmo(o, "LINEAR")
    esconde(o, t1 + .03, False)


def catalogo(c):
    """Con la tapa de la cabeza abierta, le entran de un salto el vestido, la etiqueta del precio y la caja."""
    plato_papel(hacia=(0, 0, .05))
    e = 1.45
    b = bot((0, 0, 0), 0, e, boca=True)
    claves(b.tapa, "y", (-.1, 60), (.14, 104), (.3, 94), (.5, 97), (c.dura + .1, 95))
    k, zt = K * e, (44 + 28) * K * e
    dentro, cima = (0, .0030, zt - 14 * k), (0, .0030, zt + 17 * k)
    v = vestido(k=.00046)
    x = etiqueta(alto=.021, texto="€", color=HUESO)
    s = caja("caja", (.017, .003, .015), cartulina(KRAFT), (0, 0, -.0075), r=.0004)
    s = cuelga(vacio("stock"), s, caja("cinta", (.0034, .0033, .0152), cartulina(TOSTADO), (0, 0, -.0076), r=.0002))
    for o, w, a, g in ((v, "catálogo", (-.034, -.004, .016), -50), (x, "precios", (.034, -.006, .021), 60), (s, "stock", (-.036, -.004, .008), -80)):
        t = c.en(w) + .12
        _salto(o, max(-.30, t - .52), t, a, cima, dentro, g)
    ts = [c.en(w) + .12 for w in ("catálogo", "precios", "stock")]
    claves(b.cabeza, "y", (0, 0), *[q for i, t in enumerate(ts) for q in ((t, 0), (t + .07, (3, -3, 3)[i]), (t + .2, 0))])
    foco((-.10, -.10, .20), (0, 0, zt), .5, .05, 4600, nombre="cabeza")
    rodada(c, (-.050, -.300, .135), (0, 0, .056), 58, 7, (0, 0, .06), empuje=.11, lado=.05)


def cerebro(c):
    """Segunda pieza: de la cabeza le asoma, y le crece hasta levantar la tapa, el segundo cerebro."""
    plato_papel(hacia=(0, 0, .06), luz=.9)
    e = 1.6
    b = bot((0, 0, 0), 0, e, boca=True, cerebro=True)
    t, h = c.en("cerebro"), 13.6 * K
    for o, k in ((b.seso, 1.25), (b.tapa, 1)):
        z = o.location.z
        for u, w in ((0, .78), (t - .34, .66), (t - .02, -.20), (t + .12, .05), (t + .26, 0), (c.dura + .3, -.03)):
            clave(o, u, location=(o.location.x, o.location.y, z - h * k * w))
        ritmo(o, "SINE", "EASE_IN_OUT")
    claves(b.tapa, "y", (0, 0), (t - .30, 0), (t, 13), (t + .16, -3), (t + .3, 0))
    claves(b.cabeza, "y", (0, 2), (t, -3), (c.dura + .2, 3))
    foco((.10, .16, .16), (0, 0, .07), 1.6, .05, 5200, nombre="contraluz")
    rodada(c, (-.045, -.300, .020), (0, 0, .056), 62, 7, (0, -.002, .062), empuje=.12, lado=.03)


def foto_(c):
    """No sabe el nombre: la clienta saca una foto del vestido, que gira y se planta delante de la cámara."""
    plato_papel(hacia=(0, -.02, .04))
    persona("movil", (.026, .030, 0), -8)
    p, t = vacio("foto"), c.en("foto")
    f = polaroid((0, 0, .034), 0, .00074)
    cuelga(p, f)
    alambre(p, 0, .030, .0014, .0004)
    for u, en, g in ((-.05, (.010, .022, 0), 84), (t - .34, (.004, .002, 0), 60), (t, (-.002, -.052, 0), -9), (t + .2, (-.002, -.056, 0), 3), (c.dura + .2, (-.002, -.058, 0), 0)):
        clave(p, u, location=en, rotation_euler=(0, 0, grados(g)))
    ritmo(p, "SINE", "EASE_IN_OUT")
    recorrido(c, (0, (.020, -.262, .040), (.008, 0, .044), (.018, .02, .035)), (t, (.012, -.256, .040), (.002, 0, .044), (0, -.05, .035)), (c.dura, (.006, -.248, .040), (0, 0, .043), (0, -.056, .035)), lente=60, f=5.6)


def ojos(c):
    """Tercera pieza, muy cerca: se le abren los dos ojos azules, miran a un lado, al otro y a ti."""
    plato_papel(hacia=(0, 0, .055))
    e = 1.6
    b = bot((0, 0, 0), 0, e, boca=True, cerebro=True, ojos=True)
    for j, o in enumerate(b.ojo):
        claves(o, "alto", (-.05, .05), (.06 + .05 * j, .08), (.20 + .05 * j, 1.12), (.30 + .05 * j, 1), (c.dura + .1, 1))
    for q in b.pupila:
        for t, x, z in ((0, 0, 0), (.32, 0, 0), (.38, -1.9, -.6), (.54, -2, -.6), (.63, 2, .2), (.8, 2, .2), (.88, 0, 0)):
            clave(q, t, location=(x * K, q.location.y, z * K))
        ritmo(q, "SINE", "EASE_IN_OUT")
    claves(b.cabeza, "y", (0, 0), (.32, 0), (.5, -5), (.75, 5), (1.0, 0))
    foco((-.03, -.18, .10), (0, 0, .055), .10, .03, 5600, nombre="brillo")
    rodada(c, (.004, -.180, .058), (0, 0, .0672), 72, 6, (0, -.004, .055), empuje=.06, lado=-.010)


def compara(c):
    """La foto recorre el perchero, vestido a vestido, hasta que da con el suyo, que se da la vuelta y se adelanta."""
    plato_papel(hacia=(.02, 0, .05))
    m = G._veta("#8A5B3A", "z")
    zb = .094
    cuelga(vacio("perchero"), G._palo("barra", (-.17, .004, zb), (.15, .004, zb), .0011, G.metal("#C9A04E", .3)), *[G._palo("pata", (x, .004, 0), (x, .004, zb + .004), .0018, m, .0014) for x in (-.165, .145)], *[caja("pie", (.006, .05, .003), G._veta("#8A5B3A", "y"), (x, .004, 0), r=.0006) for x in (-.165, .145)])
    cs, d, k = (CREMA, KRAFT, HUESO, "#7C6A56", TOSTADO, "#A98F6C"), .0235, .00056
    fin, t = 3 * d, c.en("tú") - .06
    for i in range(-6, 6):
        x = i * d
        q = vestido((x, .004, zb - 41.4 * k), 0, VIVO if i == 3 else cs[(i * 5) % 6], k, True)
        g = -24 + 9 * math.sin(i * 2.3)
        if i == 3:
            claves(q, "z", (0, g), (t - .1, g + 3), (t + .14, 14), (t + .32, -5), (t + .5, 0))
            for u, y in ((0, .004), (t - .1, .004), (t + .16, -.010), (c.dura, -.011)):
                clave(q, u, location=(x, y, q.location.z))
        else:
            claves(q, "z", (0, g), (1.2, g + 5), (c.dura + .3, g - 2))
    p = vacio("foto")
    cuelga(p, polaroid((0, 0, .0265), 0, .00056))
    alambre(p, 0, .022, .0014, .0004)
    x0 = -2.2 * d
    for u, x in ((-.1, x0), (.40, -1 * d), (.62, -1 * d + .003), (.98, d), (1.18, d + .003), (t - .02, fin + .002), (c.dura + .1, fin)):
        clave(p, u, location=(x, -.026, 0), rotation_euler=(0, 0, grados(4)))
    ritmo(p, "SINE", "EASE_IN_OUT")
    recorrido(c, (0, (x0 + .030, -.310, .056), (x0 + .012, 0, .060), (x0, -.012, .06)), (t, (fin + .006, -.290, .056), (fin, 0, .060), (fin, -.014, .06)), (c.dura, (fin - .004, -.268, .056), (fin, 0, .060), (fin, -.014, .06)), lente=62, f=6.3)


def pago(c):
    """Cuarta pieza: una mano azul con un brazo de tijera que se estira por la mesa y le pone el pago en la mano a la clienta."""
    plato_papel(hacia=(0, 0, .035))
    b = bot((-.036, .004, 0), 8, 1.0, boca=True, cerebro=True, ojos=True, mano=True)
    for o in b.brazo[1].children_recursive:
        o.hide_render = True
    b.brazo[1].hide_render = True
    persona("movil", (.040, -.002, 0), -8)
    t = c.en("link")
    p, u = B.tijera(6, .0165, (-.0225, -.0040, .0170), ((-.1, 79), (.25, 74), (t, 57.5), (t + .16, 60), (c.dura + .1, 59.4)))
    m = vacio("mano")
    cuelga(m, lam("mano-tijera", [(VIVO, 0, G.quita(G.ovalo(6, 0, 7), G.tubo((9, 0, 2.4), (18, 0, 3.4))))]))
    anillo = lambda x, g: G.pon(G.quita(G.losa(0, 0, 13, 7.4, 3.7), G.losa(0, 0, 8.4, 2.9, 1.4)), x, 0, 1, g)
    ta = vacio("pago", (.0085, -.0006, .0010))
    cuelga(ta, lam("pago", [(HUESO, 0, G.losa(0, 0, 34, 23, 2)), (VIVO, 1, anillo(-4.2, 0)), (VIVO, 2, anillo(4.2, 0))], k=.00052))
    cuelga(m, ta)
    cuelga(u, m)
    claves(ta, "y", (0, -9), (t - .3, 7), (t + .1, -5), (t + .35, 0))
    habla(b, 0, .8, 6)
    for q in b.pupila:
        q.location.x += 2 * K
    claves(b.cabeza, "y", (0, -3), (t, 4), (c.dura + .1, 1))
    rodada(c, (.026, -.262, .034), (-.001, 0, .038), 45, 6.5, (0, -.004, .03), empuje=.05, lado=-.03)


def sigue(c):
    """Quinta pieza: con sus piernas azules el bot vuelve a buscar a la clienta mientras detrás la noche gira y se hace de día."""
    plato_papel(hacia=(0, 0, .04))
    r, u = 104, .001
    a, z = .22, c.en("siguiente") - .05
    rueda = vacio("cielo", (.004, .070, 0))
    medio = lambda s: lambda X, Y: np.maximum(np.hypot(X, Y) - r, -s * Y)
    cj = (-112, -112, 112, 112)
    luna = G.quita(G.ovalo(-18, 62, 17), G.ovalo(-9, 67, 15))
    sol = G.junta([G.ovalo(16, -60, 15)] + [G.tubo((16 + 19.5 * math.cos(i * math.pi / 6), -60 + 19.5 * math.sin(i * math.pi / 6), 1.5), (16 + 26 * math.cos(i * math.pi / 6), -60 + 26 * math.sin(i * math.pi / 6), .9)) for i in range(12)], .1)
    est = G.junta([G.estrella5(x, y, q, .42) for x, y, q in ((-66, 40, 5), (-50, 74, 4), (22, 82, 5), (48, 56, 6), (74, 30, 4), (8, 40, 4))], .1)
    cuelga(rueda, lam("cielo", [("#2C3038", 0, medio(1)), (HUESO, 1, luna), (TOSTADO, 1, est), ("#E6D3AC", 0, medio(-1)), ("#C8933A", 1, sol)], k=u, caja=cj, paso=.9))
    for t, g in ((-.1, 12), (a, 4), (z, -178), (z + .18, -184), (z + .34, -181)):
        clave(rueda, t, rotation_euler=(0, grados(g), 0))
    ritmo(rueda, "SINE", "EASE_IN_OUT")
    b = bot((-.052, -.012, 0), 0, .86, boca=True, cerebro=True, ojos=True, mano=True, piernas=True)
    anda_bot(b, -.12, c.dura - .28, (-.006, -.018))
    for q in b.pupila:
        q.location.x += 2 * K
    persona("movil", (.036, -.006, 0), -10)
    rodada(c, (.030, -.300, .026), (.002, 0, .052), 54, 7, (0, -.014, .03), empuje=.09, lado=-.03)


def mil(c):
    """Mil piezas: alrededor de un solo señor se levanta un mar de vestidos azules."""
    plato_papel()
    multitud(1300, (-.50, -.03, .50, 1.25), ola=(-.25, .85), desde=(0, .05), quienes=[B.en_multitud()], color=VIVO, abre=34, hueco=[(0, .048, .030)])
    persona("sombrero", (0, .050, 0), 4)
    rodada(c, (.012, -.290, .130), (0, .11, .041), 64, 5, (0, .05, .03), empuje=-.10, lado=-.024)


def humano(c):
    """Sexta pieza: la campana. El bot la agita en alto y la persona se levanta."""
    plato_papel(hacia=(0, 0, .04))
    b = bot((-.010, .002, 0), 4, 1.0, boca=True, cerebro=True, ojos=True, mano=True, piernas=True, campana=True)
    a, k, h = b.brazo[0], b.codo[0], b.campana
    claves(a, "y", (0, 118), (.18, 132), (c.dura + .2, 126))
    q = [(.11 * i, (24 if i % 2 else -24)) for i in range(int(c.dura / .11) + 3)]
    claves(k, "y", *[(t, 34 + g) for t, g in q])
    claves(h, "y", *[(t + .03, -150 - g * 1.9) for t, g in q])
    claves(b.cabeza, "y", *[(t * 2, g / 9) for t, g in q])
    for p in b.pupila:
        p.location.x += 2 * K
    levanta(persona("cruzados", (.036, -.004, 0), -10), c.en("un") - .34, .55)
    rodada(c, (-.024, -.262, .024), (.002, 0, .048), 47, 6.5, (0, 0, .04), empuje=.07, lado=.035)


def decide(c):
    """Las decisiones claves son de la persona: mueve el rey, y el rey contrario se cae."""
    plato_papel(hacia=(0, 0, .03))
    d = .021
    for i in range(-4, 5):
        for j in range(-3, 6):
            caja("casilla", (d - .0003, d - .0003, .0012), cartulina(HUESO if (i + j) % 2 else "#4A3B2F", .06), (i * d, j * d, 0), (0, 0, random.Random(i * 9 + j).uniform(-.8, .8)), .0002)
    z, t, fin = .0012, c.en("decisiones"), c.en("claves")
    r = B.rey((0, -d, z), 14, .00078)
    p = persona("cruzados", (-.016, -d - .012, z), 26)
    for o, y in ((r, 0), (p, 0)):
        A = Vector(o.location)
        for u, w in ((0, -.25), (t - .22, 0), (t + .12, 1), (c.dura, 1)):
            clave(o, u, location=A + Vector((0, w * d, 0)))
        ritmo(o, "SINE", "EASE_IN_OUT")
    e = B.rey((.004, 2 * d, z), -20, .00078, "#C7AE82")
    for u, g in ((0, 0), (t + .10, 0), (t + .2, 9), (fin + .06, 84), (fin + .14, 79), (fin + .2, 83.5)):
        clave(e, u, rotation_euler=(0, grados(g), grados(-20)))
    ritmo(e, "SINE", "EASE_IN")
    for i, j, q in ((-2, 2, 1), (2, 1, 1), (3, 3, 1), (-3, 3, 0)):
        B.rey((i * d, j * d, z), 30 * i, .00052, "#C7AE82" if q else TOSTADO)
    rodada(c, (.075, -.270, .125), (.002, .006, .026), 62, 7, (0, -.006, .03), empuje=.11, lado=-.035)


def montaje(c):
    """Las seis piezas azules, colgando de hilos alrededor del bot vacío, entran una detrás de otra y encajan. Con la última, saluda."""
    plato_papel(hacia=(0, 0, .055))
    e = 1.15
    b = bot((0, 0, 0), 0, e, boca=True, cerebro=True, ojos=True, mano=True, piernas=True, campana=True)
    k = K
    clavo = G.metal("#6E7176", .4, .08)

    def viene(o, t1, de, gira, dura=.42):
        """Cuelga quieta de su hilo, meciéndose, hasta `t1 - dura`; entra; y el hilo se suelta hacia arriba."""
        p, r = Vector(o.location), o.rotation_euler.copy()
        de = Vector(de) * k
        for u, w in ((-.1, 1.05), (max(.0, t1 - dura), 1), (t1 - .08, -.05), (t1, 0)):
            clave(o, u, location=p + de * w, rotation_euler=[a + grados(g) * w for a, g in zip(r, gira)])
        ritmo(o, "SINE", "EASE_IN_OUT")
        h = G._palo("hebra", (0, 0, 0), (0, 0, .30), .00016, clavo)
        h.parent = o.parent
        for u, w in ((-.1, 1.05), (max(.0, t1 - dura), 1), (t1 - .08, -.05), (t1, 0)):
            clave(h, u, location=p + de * w)
        clave(h, t1 + .20, location=p + Vector((0, 0, .16)))
        ritmo(h, "SINE", "EASE_IN_OUT")
    viene(b.boca, .34, (52, -14, -30), (0, 40, 0), .40)
    for s, o in zip((-1, 1), b.ojo):
        viene(o, .60 + .05 * s, (s * 34, -10, 22 + 14 * s), (0, s * 30, 0))
    viene(b.seso, .80, (-50, -6, 30), (0, -30, 0))
    z = b.tapa.location.z
    for u, w in ((0, 0), (.50, 0), (.66, 24), (.86, 12.6), (.94, 13.6)):
        clave(b.tapa, u, location=(b.tapa.location.x, b.tapa.location.y, z + (w - 13.6) * k))
    ritmo(b.tapa, "SINE", "EASE_IN_OUT")
    for s, o, t in zip((-1, 1), b.pierna, (.94, 1.02)):
        viene(o, t, (s * 34, -8, -1), (0, s * -24, 0))
    viene(b.codo[1], 1.14, (24, -10, 14), (0, -70, 0))
    viene(b.codo[0], 1.24, (-22, -10, 4), (0, 50, 0))
    a = b.brazo[1]
    claves(a, "y", (0, 0), (1.18, 0), (1.38, -128), (1.52, -108), (1.66, -134), (1.80, -110), (1.96, -130))
    claves(b.cabeza, "y", (0, -2), (.30, -2), (.36, 3), (.62, -3), (.84, 3), (1.14, 0), (1.4, 6), (1.9, 3))
    claves(b.raiz, "y", (0, 0), (.92, 1), (1.0, -1.6), (1.1, 1), (1.3, 0))
    sosten = G._palo("alambre", (0, .006, 0), (0, .006, .050), .0005, clavo)
    clave(sosten, 1.0, location=(0, .006, 0)), clave(sosten, 1.2, location=(0, .006, -.06))
    rodada(c, (.030, -.335, .066), (0, 0, .034), 54, 8, (0, -.004, .05), empuje=.10, lado=-.03)


def diez(c):
    """Dos dependientas de papel, de la mano. Se abre la guirnalda y a cada lado salen cuatro bots: diez."""
    plato_papel(hacia=(0, .04, .03))
    t = c.en("10", si_no=2.6)
    B.corro(c, (0, .070, 0), t0=t - 1.65, t1=t + .10, curva_=24)
    recorrido(c, (0, (.012, -.120, .040), (0, .07, .034), (0, .07, .03)), (t - 1.7, (.006, -.140, .046), (0, .068, .034), (0, .07, .03)), (t - .25, (0, -.315, .235), (0, .010, .034), (0, .02, .03)), (c.dura, (-.004, -.300, .228), (0, .010, .034), (0, .02, .03)), lente=42, f=10)


def sola(c):
    """La tienda contesta sola: por la puerta abierta sale a borbotones un chorro de bocadillos, y dentro no hay nadie."""
    plato_papel(hacia=(.02, -.03, .06), luz=.75)
    p = B.tienda_ropa((0, .03, 0), 6)
    pu = next(o for o in p.children if o.name.startswith("puerta"))
    for t, g in ((-.1, 100), (.25, 118), (.6, 104), (1.1, 116), (1.6, 108)):
        clave(pu, t, rotation_euler=(0, 0, grados(g)))
    ritmo(pu, "SINE", "EASE_IN_OUT")
    tipos = [("redondo", "texto", None), ("nube", "corto", None), ("redondo", None, VIVO), ("cuadro", "texto", None), ("redondo", "corto", None), ("ovalo", "corazon", VIVO), ("redondo", "texto", None), ("ovalo", "pregunta", None)]
    r, N, g = random.Random(8), 110, .62
    for i in range(N):
        f, q, col = tipos[i % len(tipos)]
        o = obj("bocadillo", G._bocadillo(f, q, col))
        s = r.uniform(.62, 1.05)
        o.scale = (s,) * 3
        t0 = -1.0 + (c.dura + 1.0) * i / N
        a = Vector((.050 + r.uniform(-.006, .008), .026, r.uniform(.022, .070)))
        v = Vector((r.gauss(-.055, .075), -r.uniform(.10, .30), r.uniform(-.01, .17)))
        cae = (v.z + math.sqrt(v.z ** 2 + 2 * g * a.z)) / g
        gi, fin = [r.uniform(-2.4, 2.4) for _ in range(3)], (-math.pi / 2, 0, r.uniform(-1.2, 1.2))
        n = 9
        for j in range(n + 1):
            u = j / n
            t = cae * u
            w = u * u * (3 - 2 * u)
            z = a.z + v.z * t - g * t * t / 2
            clave(o, t0 + t, location=(a.x + v.x * t, a.y + v.y * t, max(.0008 + .00025 * (i % 14), z)), rotation_euler=[(b + 3 * d * (1 - u)) * w + d * (1 - w) for b, d in zip(fin, gi)])
        ritmo(o, "LINEAR")
        clave(o, -3, hide_render=True), clave(o, t0, hide_render=False)
    foco((.05, .045, .10), (.052, -.03, .02), .30, .02, 3500, nombre="puerta")
    rodada(c, (-.030, -.420, .072), (.010, 0, .078), 56, 8, (.02, -.03, .05), empuje=.11, lado=.03)


def balanza(c):
    """Una moneda de un euro contra un coche entero, en una balanza: la moneda pesa más y el coche sale para arriba."""
    from piezas import laton as Y
    plato_papel(hacia=(0, 0, .10))
    Y.reflejos((0, 0, .10))
    b = Y.balanza((0, 0, 0), 0)
    co = B.coche((0, -.010, .0030), 0, .00066)
    Y.carga(b, "der", co)
    mo = Y.moneda("grande", (0, 0, 0))
    q = vacio("moneda")
    cuelga(q, mo)
    mo.location, mo.rotation_euler = (0, 0, .0150), (grados(82), 0, grados(8))
    mo.scale = (1.25,) * 3
    Y.carga(b, "izq", q)
    clave(q, -.12, location=(0, 0, .066)), clave(q, .26, location=(0, 0, .0006)), clave(q, .33, location=(0, 0, .0030)), clave(q, .40, location=(0, 0, .0006))
    ritmo(q, "SINE", "EASE_IN")
    Y.inclina(b, -.2, 13), Y.inclina(b, .26, 13)
    Y.inclina(b, .29, -14, max(1.0, c.dura - .3))
    rodada(c, (.060, -.860, .150), (0, 0, .118), 62, 6, (0, -.02, .10), empuje=.10, lado=-.05)
