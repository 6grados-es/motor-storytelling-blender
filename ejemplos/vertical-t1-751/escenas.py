"""Las escenas de «Grok Bot»: un móvil de cuna de nubes de algodón sobre una mesa de nogal, y en cada nube un trabajador azul cielo con su portátil. Cada función monta una y recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

Las nubes, los muñecos y las cosas salen de piezas/v112_nubes.py; la mesa y su luz, de piezas/mesa.py. Lo único vivo es el azul cielo. Tú, siempre el mismo: camisa clara y pelo oscuro.
"""
import math
import random

import numpy as np

from taller import *
from piezas import atrezzo as A, fichas as Fi, laton as La, v100_gente as G
from piezas.cuatro import sacude
from piezas.mesa import ligera, mesa_nogal
from piezas.v112_nubes import *
from piezas.v112_nubes import _blando, _va, _canto
from piezas.v112_nubes import nube as sola  # `nube` es también el nombre de una escena

golpe = lambda t, t0, k=14, w=60: math.exp(-k * (t - t0)) * math.sin(w * (t - t0)) if t > t0 else 0.0
llega = lambda u: 1 - math.exp(-5 * u) * math.cos(9 * u) * (1 - u) if u < 1 else 1.0


def _plato(hacia, **k):
    """La mesa de siempre, con la luz puesta a la altura de lo que se mira."""
    ligera()
    d = k.pop("destello", 1.0)
    m = mesa_nogal(hacia, **k)
    from piezas.vbot_automata import destellos
    destellos(hacia, d)
    return m


def _al_fondo(c, *sitios, escala=1.0, semilla=0):
    """Otras nubes, detrás, cada una a lo suyo."""
    for i, (x, y, z, g) in enumerate(sitios):
        p = puesto((x, y, z), g, (i + 1 + semilla) % 4, escala, vuelto=(-58, 62, -70, 55)[i % 4])
        mece(p, c, gira=g, fase=1.3 * i + semilla), teclea(p, c, 4.6 + .4 * (i % 3), i)


# ── los tres arranques ─────────────────────────────────────────────────
def multitud(c):
    """Una multitud de madera con la barbilla levantada, bañada de azul: del cielo bajan nubes de algodón y en cada una un trabajador que no levanta la vista de su portátil."""
    _plato((0, .02, .13), gira=5, luz=.95, contra=.8, relleno=1.6)
    T = G.tiempo(c)
    S = G.panal(-.60, .60, -.27, .95, .0300, .0034, 3)
    d = np.hypot(S[:, 0], S[:, 1] - .01)
    S = S[(np.abs(S[:, 0]) < .075 + .33 * (S[:, 1] + .66) * .62) & (d > .058)]
    x, y = S[:, 0][None], S[:, 1][None]
    r = np.random.default_rng(5).uniform(-1, 1, (3, 1, len(S)))
    u = G.suave01((T + .25 - .35 * np.abs(r[0])) / .9)
    h, l = G.anda_(T, 1.5 + .5 * r[1], 5 * r[2], .55, .0030, .055)
    P = np.stack([x + 0 * T, y + 0 * T, h], -1)
    mirones(c, P, G.hacia(-x, .01 - y) + .16 * r[1] + .10 * r[2] * np.sin(2 * T), -.05 - .11 * u, l, 32)
    p = puesto((0, 0, .2), 0, 0, 1.42, vuelto=62, luz=1.2)
    alumbra(p, .24, .13)
    baja = lambda t: (.004 * math.sin(1.3 * t), 0, .232 - .046 * _blando(.12 + .88 * t / c.dura))
    mece(p, c, baja, lambda t: -14 + 9 * t, .4, 1.2), teclea(p, c, 5.4)
    _al_fondo(c, (-.185, .30, .235, 12), (.195, .37, .262, -14), (-.215, .68, .335, 5), (.17, .74, .365, -6), (.42, .80, .27, 0), (-.44, .86, .28, 10), escala=1.05)
    luz_cielo((-.17, .30, .145), (-.15, .28, 0), .40, .10), luz_cielo((.18, .36, .165), (.16, .34, 0), .40, .10)
    rodada(c, (.030, -.640, .150), (0, 0, .208), 38, 6.3, (0, -.01, .19), empuje=-.055, lado=-.035, sube=.030)


def reunion(c):
    """Cinco personas en su reunión, sin mirar arriba; encima, tres trabajadores en sus nubes que suben uno detrás de otro y teclean sin parar."""
    _plato((0, 0, .10), gira=-6, luz=1.0, relleno=1.4)
    mesa_reunion().scale = (1.25,) * 3
    for i in range(5):
        a = rad(-90 + 72 * i + 36)
        o = G.cliente((0, 1, 7, 5, 2)[i], (.0830 * math.cos(a), .0830 * math.sin(a), 0), math.degrees(float(G.hacia(-math.cos(a), -math.sin(a)))), alto=(.057, .061, .055, .060, .057)[i])
        habla_ = i in (1, 3)
        mueve(o["cabeza"], c, None, lambda t, i=i, q=habla_: ((6 * math.sin(9 * t + i) if q else 3 * math.sin(3 * t + i)), 0, 16 * math.sin(1.6 * t + 1.9 * i)))
        mueve(o["entero"], c, None, lambda t, i=i, q=habla_: (4 + (4 * math.sin(4.5 * t + i) if q else 0), 0, 0))
    for i, (x, y, z, g, v) in enumerate(((-.066, -.012, .158, 10, 60), (.070, .004, .184, -10, -62), (.000, .085, .226, 0, 58))):
        p = puesto((x, y, z), g, i, .76, vuelto=v)
        t0 = -.42 + .30 * i
        mece(p, c, lambda t, x=x, y=y, z=z, t0=t0: (x, y, z - .085 * (1 - llega(min(1, max(0, (t - t0) / .95))))), g, 1.7 * i), teclea(p, c, 5.0 + .5 * i, 1.1 * i)
    luz_cielo((0, 0, .092), (0, 0, 0), .10, .10)
    rodada(c, (.045, -.560, .190), (0, .008, .160), 41, 6.3, (0, -.01, .12), empuje=.06, lado=-.060)


def _tira_dinero(c, n, w, a0, sale=74, por=13):
    """Las fichas que coge cada cuchara de la noria por detrás y suelta por delante al pasar por arriba, en metros de la noria. Cámara lenta: g = 1,5."""
    r, F, g, E = np.random.default_rng(3), round(c.dura * FPS) + 3, 1.5, .0015
    T = np.arange(F) / FPS
    P, Q = [], []
    for j in range(8):
        for v in range(-2, 7):
            ts = (math.degrees(a0) + 45 * j - sale + 360 * v) / math.degrees(w)
            if not -.75 < ts < c.dura + .5:
                continue
            for i in range(por):
                q = r.uniform(-1, 1, 6)
                a = a0 + rad(45 * j) - w * T
                t1 = ts + .035 * (i / por) + .02 * q[0]
                s = np.maximum(T - t1, 0)
                b = np.minimum(a, 1e9)
                aa = np.where(T < t1, b, a0 + rad(45 * j) - w * t1)
                tg = np.stack([np.sin(aa), 0 * aa, -np.cos(aa)], 1)
                p = np.stack([n["R"] * np.cos(aa), 0 * aa, n["eje"] + n["R"] * np.sin(aa)], 1) + tg * (.0035 + .0014 * i) + np.array([.004 * q[1], .0045 * q[2], .003 * q[3]])
                p = p + np.stack([(.34 + .10 * q[1]) * s, .055 * q[2] * s, (.20 + .05 * q[3]) * s - .5 * g * s * s], 1)
                toca = np.argmax(p[:, 2] < E) if (p[:, 2] < E).any() else F
                giro = s * (7 + 3 * q[4])
                if toca < F:
                    x0, k = p[toca].copy(), np.maximum(np.arange(F) - toca, 0) / FPS
                    desl = (1 - np.exp(-6 * k)) / 6
                    p[toca:, 0], p[toca:, 1] = x0[0] + .30 * desl[toca:], x0[1] + .05 * q[2] * desl[toca:]
                    p[toca:, 2] = E * (.6 + .9 * r.random()) + .016 * np.abs(np.sin(11 * k[toca:])) * np.exp(-6 * k[toca:])
                    m = round(giro[toca] / math.pi) * math.pi
                    giro[toca:] = m + (giro[toca] - m) * np.exp(-9 * k[toca:])
                antes = aa > rad(212)  # todavía en el cajón de atrás
                p[antes] = (-.062 + .008 * q[1], .010 * q[2], .012)
                P.append(p), Q.append(Fi._quat([("z", np.full(F, 3.1 * q[5])), ("x", giro + np.where(T < t1, .5 * q[4], 0)), ("z", np.full(F, 2.0 * q[0]))]))
    return np.stack(P, 1), np.stack(Q, 1)


def noria(c):
    """Le das a la manivela y la noria no hace otra cosa que coger tu dinero y tirarlo: las cucharas de latón lo lanzan a puñados hacia la cámara y se pierde por la mesa."""
    from piezas import v112_nubes as N
    _plato((.02, -.02, .07), gira=6, luz=1.25, relleno=1.5, destello=1.2)
    Fi.brillos((.02, -.04, .07), 1.1)
    g = -52
    n = N.noria((.004, .030, 0), g)
    w, a0 = rad(150), rad(20)
    mueve(n["rueda"], c, None, lambda t: (0, math.degrees(w * t) + math.degrees(-a0), 0))
    P, Q = _tira_dinero(c, n, w, a0)
    o = Fi.monton("dinero", P, Q)
    o.parent = n
    Fi.corre(o, 0)
    pega(n, caja("cajon", (.050, .044, .020), nogal(), (-.066, 0, 0), r=.0014))
    r = np.random.default_rng(8)
    m = np.stack([r.uniform(-.021, .021, 90), r.uniform(-.018, .018, 90), np.zeros(90)], 1)
    m[:, 2] = .0195 + .011 * (1 - np.hypot(m[:, 0] / .026, m[:, 1] / .023)) + r.uniform(-.002, .002, 90)
    pega(n, Fi.monton("copete", (m + (-.066, 0, 0))[None], Fi._quat([("z", r.uniform(0, 6, 90)), ("x", r.uniform(-.5, .5, 90)), ("y", r.uniform(-.5, .5, 90))])[None]))
    # tú, subido a un taco, dándole a la manivela
    pega(n, caja("taco", (.040, .040, .034), roble(), (-.036, -.058, 0), r=.0016))
    man = lambda t: np.array([.0125 * math.cos(-(w * t - a0)), -.0400, n["eje"] + .0125 * math.sin(-(w * t - a0))])
    p = tu((-.036, -.052, .034), 78)
    p.parent = n
    mueve(p, c, lambda t: (-.034 + .35 * man(t)[0], -.052, .034 + .0012 * abs(math.sin(w * t))), lambda t: (0, 0, 78))
    for i in (0, 1):
        tiende(p, i, c, lambda t, i=i: man(t) + (0, -.002 + .004 * i, 0))
    mueve(p["cabeza"], c, None, lambda t: (-6 + 8 * math.sin(2 * w * t), 0, -22 + 10 * math.sin(w * t)))
    q = r.normal(0, 1, (170, 2))
    s = np.stack([.066 + .034 * q[:, 0], -.078 + .042 * q[:, 1], .0015 + .0030 * np.exp(-np.hypot(q[:, 0], q[:, 1]) ** 2) * r.integers(0, 5, 170)], 1)
    s = s[(np.hypot(s[:, 0] + .058, s[:, 1] - .024) > .050) & (s[:, 1] < .0)]
    Fi.monton("perdido", s[None], Fi._quat([("z", r.uniform(0, 6, len(s))), ("x", r.uniform(-.16, .16, len(s)))])[None])
    rodada(c, (.115, -.450, .190), (.006, -.020, .090), 45, 8, (.0, -.01, .09), empuje=.07, lado=-.035)


# ── el cuerpo ──────────────────────────────────────────────────────────
def distinta(c):
    """Todas las demás, iguales y clavadas en la mesa; en medio, una distinta sube en su nube, y las otras se giran a mirarla."""
    _plato((0, .02, .05), gira=-8, luz=1.1, relleno=1.5)
    T = G.tiempo(c)
    S = np.array([(x * .0365, y * .0365 - .010) for y in range(-3, 4) for x in range(-4, 5)])
    S = S[(np.hypot(S[:, 0] / 1.15, S[:, 1]) > .058)]
    x, y = S[:, 0][None], S[:, 1][None]
    t = c.en("distinta", si_no=.5)
    u = G.suave01((T - t + .10 - .5 * np.hypot(x, y)) / .34)
    a = G.hacia(-x, -y)
    G.turba(c, np.stack([x + 0 * T, y + 0 * T, .006 * np.sin(math.pi * u)], -1), a * u * .85, -.10 * u, 0, tipo=np.full(len(S), 3))
    p = puesto((0, 0, .06), 0, 0, .86, vuelto=60, luz=1.1)
    alumbra(p, .16, .08)
    mece(p, c, lambda s: (0, 0, .058 + .054 * _blando((s + .25) / 1.5)), lambda s: -14 + 10 * s, .5), teclea(p, c)
    rodada(c, (.060, -.440, .335), (0, .012, .068), 49, 6.3, (0, -.01, .08), empuje=.07, lado=-.05)


def cohete(c):
    """Un coche de madera entra rodando y frena, y detrás despega un cohete de juguete sobre una humareda de algodón."""
    from piezas import v112_nubes as N
    _plato((0, .02, .08), gira=5, luz=1.15, relleno=1.3)
    t1, t2 = c.en("Tesla", si_no=.8), c.en("SpaceX", si_no=1.18)
    k = N.coche((0, -.045, 0), 0, 1.05)
    X = lambda t: -.128 + .083 * (1 - (1 - min(1, max(0, (t + .15) / (t1 + .20)))) ** 2)
    mueve(k, c, lambda t: (X(t), -.045, 0), lambda t: (0, 2.2 * golpe(t, t1, 9, 26), -4))
    for i in range(4):
        mueve(k[f"rueda{i}"], c, None, lambda t: (0, math.degrees(X(t) / .0082), 0))
    r, x0, y0 = N.cohete((.048, .055, 0), 1.0), .048, .055
    sube = lambda t: .0015 + .5 * .36 * max(0, t - t2 + .08) ** 2
    mueve(r, c, lambda t: (x0 + .0006 * math.sin(47 * t) * min(1, 3 * t), y0, sube(t)), lambda t: (.5 * math.sin(41 * t), .6 * math.sin(37 * t), 40 * t))
    R = random.Random(6)
    for i in range(15):  # el humo del suelo: rueda hacia fuera y crece
        a, d, s = 2 * math.pi * i / 15 + R.uniform(-.2, .2), R.uniform(.7, 1.25), R.uniform(.62, 1.0)
        o = copo((0, 0, 0))
        u = lambda t, i=i: _blando((t - t2 + .42 + .02 * (i % 4)) / .85)
        mueve(o, c, lambda t, a=a, d=d, s=s, u=u: (x0 + (.014 + .046 * d * u(t)) * math.cos(a), y0 + (.012 + .038 * d * u(t)) * math.sin(a), .006 + .013 * s * u(t)), lambda t, i=i: (30 * u(t), 50 * i, 70 * i + 40 * u(t)))
        _crece(o, c, lambda t, s=s, u=u: s * (.30 + .75 * u(t)))
    for i in range(8):  # y la columna que va dejando
        z = .006 + .0165 * i
        nace = t2 - .08 + math.sqrt(2 * (z + .012) / .36)
        o = copo((0, 0, 0))
        mueve(o, c, lambda t, z=z, i=i: (x0 + .004 * math.sin(2.4 * i), y0 + .004 * math.cos(1.9 * i), z - .002 if t > nace - .05 else -.2), lambda t, i=i: (40 * i, 70 * i, 95 * i + 12 * t))
        _crece(o, c, lambda t, n=nace, i=i: max(.02, (.52 + .05 * (i % 3)) * _blando((t - n + .05) / .22)))
    foco((x0, y0 - .03, .012), (x0, y0, .03), .05, .03, 2600, nombre="fuego")
    rodada(c, (-.030, -.520, .060), (0, .004, .083), 44, 6.3, (0, .0, .06), empuje=.05, lado=.030, sube=.012)


def _crece(o, c, f):
    """El tamaño, fotograma a fotograma."""
    La._graba(o, -1 / FPS, scale=[(f(n / FPS),) * 3 for n in range(-1, round(c.dura * FPS) + 3)])


def teclas(c):
    """Pegados a sus manos: teclea a toda velocidad en su portátil diminuto, con la cara encendida por la pantalla."""
    _plato((0, 0, .18), gira=9, luz=.8, relleno=1.3)
    p = puesto((0, 0, .16), 0, 0, 1.0, vuelto=0, luz=1.5)
    mece(p, c, gira=0, cuanto=.35), teclea(p, c, 7.5, 0, 1.5)
    _al_fondo(c, (-.16, .26, .17, 0), (.02, .40, .20, 20))
    rodada(c, (.108, -.118, .213), (.001, -.010, .1900), 60, 9, (0, -.012, .180), empuje=.05, lado=-.022)


def _tabla(p, ancho=.082, fondo=.050, y=0):
    """Un tablón sobre la nube, para lo que tiene que estar plano."""
    return pega(p, caja("tablon", (ancho, fondo, .0030), roble(), (0, y, -.0020), r=.0007))


def cuentas(c):
    """El de los presupuestos: pasa las cuentas de su ábaco, fila a fila, con sus torres de fichas al lado."""
    _plato((0, 0, .17), gira=6, luz=1.0, relleno=1.3)
    Fi.brillos((0, 0, .17), .8)
    p = sola((0, 0, .150), 0, 1)
    _tabla(p, .094, .046, -.002)
    a = La.abaco((.014, .004, .0010), -14, filas=4, viva=None)
    a.scale = (.40,) * 3
    pega(p, a)
    for f, t in enumerate((.02, .38, .74, 1.10)):
        La.mueve_cuentas(a, f, (6, 4, 7, 3)[f], t, .40)
    for x, y, n, s in ((.0425, -.016, 9, 1), (.0325, -.0185, 5, 2)):
        o = Fi.torre(n, (x, y, .0010), semilla=s)
        o.parent = p
    o = obrero((-.0300, -.010, .0010), 74)
    pega(p, o)
    for i, s in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 74 + (15 if i == 0 else 6) * math.sin(2 * math.pi * 2.75 * t + 2 * i), -6 + 16 * math.sin(2 * math.pi * 2.75 * t) * (i == 0)))
    mueve(o["cabeza"], c, None, lambda t: (4 + 5 * math.sin(5 * t), 0, -14 + 10 * math.sin(2.6 * t)))
    mueve(o["entero"], c, None, lambda t: (4 + 3 * math.sin(2 * math.pi * 2.75 * t), 0, 0))
    mece(p, c, gira=0, cuanto=.7)
    _al_fondo(c, (-.17, .34, .20, 10), (.19, .42, .16, -10))
    rodada(c, (.030, -.430, .185), (0, 0, .170), 56, 6.3, (0, -.01, .165), empuje=.07, lado=-.05)


def avisos(c):
    """El de los mensajes: los avisos le llegan por los hilos, uno tras otro, y él gira la cabeza a cada uno sin dejar de teclear."""
    _plato((0, 0, .17), gira=-7, luz=1.05, relleno=1.4)
    p = puesto((0, 0, .150), 0, 1, vuelto=0, luz=1.6)
    mece(p, c, gira=4, cuanto=.6), teclea(p, c, 6.5, cabeza=False)
    sigue(p["cabeza"], c, (0, (8, 0, -34)), (.16, (8, 0, -34)), (.30, (6, 0, 36)), (.50, (6, 0, 36)), (.66, (12, 0, -40)), (c.dura, (12, 0, -38)))
    for x, y, z, t0, k in ((-.049, -.004, .222, -.40, 1.0), (.050, .000, .214, -.12, 1.05), (-.036, -.050, .186, .22, .95)):
        o = aviso((x, y, z), .031 * k)
        mueve(o, c, lambda t, x=x, y=y, z=z, t0=t0: (x, y, z + .075 * (1 - llega(min(1, max(0, (t - t0) / .55))))), lambda t, x=x, t0=t0: (6 * math.sin(6 * t + 9 * x), 5 * math.sin(7 * t + 40 * x), 10 * math.sin(4 * t + 30 * x) + (12 if x < 0 else -12)))
    rodada(c, (-.020, -.330, .330), (0, -.004, .180), 48, 7.1, (0, -.015, .175), empuje=.09, lado=.03)


def web(c):
    """El de la web: de un martillazo encaja en su sitio la pieza azul de una página de madera."""
    from piezas import v112_nubes as N
    _plato((0, 0, .17), gira=8, luz=1.1, relleno=1.6)
    p = sola((0, 0, .150), 0, 0)
    _tabla(p, .090, .070, -.006)
    w = N.pagina((.006, .016, .0050), 0, .078, .060)
    pega(p, w)
    t = [.20, .62, c.en("mejoras", si_no=.74) + .22]
    b = w["bloque4"]
    sitio = np.array(b.location)
    hondo = lambda s: -.0125 + sum(.0042 * _blando((s - q) / .05) for q in t)
    mueve(b, c, lambda s: sitio + (0, hondo(s), 0), lambda s: (0, 9 * (1 - _blando((s - t[0]) / .05)) - 5 * (1 - _blando((s - t[1]) / .05)), 0))
    mueve(w, c, None, lambda s: (sum(-1.2 * golpe(s, q, 13, 45) for q in t), 0, 0))
    o = obrero((-.004, -.0275, .0010), 176)
    o["insignia"].rotation_euler.z = rad(142)  # el logo, hacia la cámara, que aquí mira desde la izquierda
    pega(p, o)
    m = martillo(.82)
    m.rotation_euler, m.location = (rad(-78), 0, 0), (0, 0, -.0245 * o["k"])
    m.parent = o["brazo1"]

    def pega_(s):  # sube despacio, cae de golpe
        a = 66
        for q in t:
            if q - .24 < s <= q:
                u = (s - q + .24) / .24
                return 66 + 74 * (math.sin(math.pi * .5 * min(1, u / .66)) if u < .66 else (1 - ((u - .66) / .34) ** 2))
            if q < s < q + .12:
                a = 66 + 10 * math.sin(math.pi * (s - q) / .12)
        return a
    mueve(o["brazo1"], c, None, lambda s: alza(1, pega_(s), -4))
    mueve(o["brazo0"], c, None, lambda s: alza(-1, 70, 14 + 4 * math.sin(3 * s)))
    mueve(o["entero"], c, None, lambda s: (6 - .10 * (pega_(s) - 66), 0, 0))
    mueve(o["cabeza"], c, None, lambda s: (4, 0, 24 + 8 * math.sin(4 * s)))
    mece(p, c, gira=0, cuanto=.6)
    _al_fondo(c, (.22, .28, .19, -10), (.02, .50, .21, 10), semilla=1)
    rodada(c, (-.255, -.285, .218), (.002, -.004, .1765), 58, 7.1, (0, -.01, .175), empuje=.08, lado=.040)


def apagado(c):
    """Tu portátil, grande y encendido: la tapa se cierra de golpe, la luz se apaga y tú te quedas mirando."""
    _plato((0, 0, .05), gira=-5, luz=.80, relleno=1.0)
    p = G.portatil((0, .010, 0), -10, luz=1.5)
    p.scale = (.80,) * 3
    f = tapa_grande(p)
    t = c.en("portátil", si_no=.58)
    cae = lambda s: -12 + 5 * _blando(s / t) + 97 * min(1, max(0, (s - t + .24) / .28)) ** 2.4 - 3.5 * abs(golpe(s, t + .04, 14, 34))
    mueve(f, c, None, lambda s: (cae(s), 0, 0))
    G.prende(p, (0, 1), (t - .16, 1.05), (t + .02, .10), (t + .05, .001))
    o = tu((.080, -.092, 0), 148)
    salto = lambda s: .012 * max(0, math.sin(math.pi * min(1, max(0, (s - t - .06) / .20))))
    mueve(o, c, lambda s: (.080, -.092, salto(s)), lambda s: (-6 * _blando((s - t - .02) / .1), 0, 158 + 26 * _blando((s - t - .25) / .3)))
    sigue(o["cabeza"], c, (0, (-6, 0, 6)), (t - .1, (-4, 0, 6)), (t + .10, (6, 0, 0)), (c.dura, (-22, 0, -24)))
    for i, s_ in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda s, s_=s_: alza(s_, 10 + 60 * _blando((s - t - .04) / .12), 14 + 26 * _blando((s - t - .04) / .12)))
    sacude(rodada(c, (.085, -.520, .190), (.012, -.012, .052), 48, 5.6, (.02, -.03, .05), empuje=.08, lado=-.05), (t + .04, .0022))


def nube(c):
    """Cada uno tiene el suyo: arriba, en su nube, el trabajador abre su portátil diminuto y se le enciende la cara."""
    from piezas import v112_nubes as N
    _plato((0, 0, .19), gira=5, luz=.95, relleno=1.3)
    p = puesto((0, 0, .175), 0, 0, 1.0, vuelto=62, luz=1.9)
    mece(p, c, gira=lambda t: -12 + 9 * t, cuanto=1.1)
    abre = lambda t: 16 + 74 * (1 - _blando((t + .10) / .42)) - 4 * golpe(t, .32, 10, 30)
    mueve(p["tapa"], c, None, lambda t: (abre(t), 0, 0))
    for i, s in enumerate((-1, 1)):
        mueve(p[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 56 + 12 * (1 - _blando(t / .4)) + 9 * abs(math.sin(math.pi * 5.6 * t + i * math.pi / 2)) * _blando((t - .35) / .2), -10 + 4 * math.sin(3 * t + i)))
    mueve(p["cabeza"], c, None, lambda t: (13 - 8 * (1 - _blando(t / .5)), 0, 9 * math.sin(2.3 * t)))
    _al_fondo(c, (-.150, .26, .215, 10), (.165, .32, .170, -12), (-.05, .52, .150, 0), (.10, .60, .270, 8), (-.27, .62, .29, 8))
    rodada(c, (.055, -.440, .148), (0, 0, .184), 54, 5.6, (0, -.02, .19), empuje=.09, lado=-.09)


def noche(c):
    """Es de noche: tu portátil está cerrado y tú duermes encima, y arriba las nubes siguen encendidas y tecleando."""
    _plato((0, .02, .10), gira=6, luz=.42, contra=.9, relleno=.7, halo=.8)
    p = G.portatil((0, -.015, 0), -7, luz=.001)
    p.scale = (.92,) * 3
    f = tapa_grande(p)
    mueve(f, c, None, lambda t: (90, 0, 0))
    o = tu((0, 0, 0), 0, .080)
    z = .0062 * .92 + .0052 * .92 + .0150
    mueve(o, c, lambda t: (.040, -.026, z + .0006 * math.sin(3.2 * t)), lambda t: (-90, 0, 82))
    mueve(o["cabeza"], c, None, lambda t: (-3 + 3 * math.sin(3.2 * t), 0, -62))
    for i, s in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda t, s=s: alza(s, 24 + 2 * math.sin(3.2 * t), 6))
    for i, (x, y, w, g, v, k) in enumerate(((-.076, -.015, .158, 12, 58, .92), (.078, .030, .184, -14, -62, .95), (.000, .150, .232, 0, 60, 1.0), (-.21, .32, .245, 10, 50, 1.0), (.23, .36, .27, -10, -55, 1.0))):
        q = puesto((x, y, w), g, i, k, vuelto=v, luz=2.0)
        mece(q, c, gira=g, fase=1.4 * i), teclea(q, c, 5 + .4 * i, i)
    luz_cielo((-.05, -.03, .085), (0, -.02, 0), .32, .10), luz_cielo((.07, .02, .108), (.03, -.02, 0), .32, .10)
    rodada(c, (-.030, -.600, .150), (0, 0, .128), 43, 5.6, (0, -.02, .08), empuje=.06, lado=.055)


def pregunta(c):
    """Desde abajo: el trabajador se asoma al borde de su nube y te va bajando una pregunta por un hilo."""
    from piezas import v112_nubes as N
    _plato((0, -.03, .22), gira=5, luz=1.0, relleno=1.8)
    foco((.06, -.30, .10), (0, -.04, .22), .35, .14, 5200, nombre="desde-abajo")
    p = sola((0, 0, .250), 0, 1)
    o = obrero((0, -.0225, -.0050), 0)
    pega(p, o)
    mueve(o["entero"], c, None, lambda t: (20 + 3 * math.sin(2.2 * t), 0, 0))
    mueve(o["cabeza"], c, None, lambda t: (20 + 4 * math.sin(2.7 * t), 0, 10 * math.sin(1.7 * t)))
    for i, s in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 62 + 13 * math.sin(7 * t + math.pi * i), -20))
    mece(p, c, gira=0, cuanto=.5)
    q = interrogacion((0, 0, 0), .040, hilo=False)
    z = lambda t: .214 - .026 * _blando((t + .30) / (c.dura + .30))
    mueve(q, c, lambda t: (.0015 * math.sin(2 * t), -.052, z(t)), lambda t: (3 * math.sin(3.1 * t), 4 * math.sin(2.6 * t), 24 * math.sin(2.2 * t + .3)))
    hilo_vivo(c, lambda t: (0, -.0445, .2655), lambda t: (.0015 * math.sin(2 * t), -.052, z(t)))
    _al_fondo(c, (-.18, .32, .36, 0), (.20, .40, .33, 10))
    rodada(c, (.050, -.350, .120), (0, -.022, .205), 46, 7.1, (0, -.045, .20), empuje=.06, lado=-.045)


def movil(c):
    """El aviso baja por su hilo hasta tu teléfono de madera, que está en la mesa: al tocarlo se enciende y tiembla, y tú te giras."""
    from piezas import v112_nubes as N
    _plato((0, 0, .03), gira=-9, luz=1.0, relleno=1.3)
    m = N.movil((0, 0, 0), 10)
    t = .74
    tm = c.en("móvil", si_no=1.44)
    tiembla = lambda s: sum(math.exp(-7 * (s - q)) * math.sin(95 * (s - q)) for q in (t, tm) if s > q)
    mueve(m, c, lambda s: (.0012 * tiembla(s), 0, 0), lambda s: (0, 0, 10 + 1.6 * tiembla(s)))
    enciende(m, (0, .001), (t - .02, .001), (t + .05, 1.25), (t + .22, .80), (tm - .02, .80), (tm + .05, 1.35), (tm + .3, .95))
    q = aviso((0, 0, .1), .040)
    baja = lambda s: .0535 + .060 * (1 - _blando((s + .22) / (t + .22))) + .0030 * abs(golpe(s, t, 7, 22))
    mueve(q, c, lambda s: (-.004, -.004, baja(s)), lambda s: (5 * math.sin(4 * s) * (s < t) + 5 * golpe(s, t, 5, 18), 0, 16 * math.sin(2.4 * s + .4)))
    o = tu((.055, .045, 0), -70)
    mueve(o, c, lambda s: (.055, .045, .013 * max(0, math.sin(math.pi * min(1, max(0, (s - t - .08) / .22))))), lambda s: (6 * _blando((s - t - .3) / .3), 0, 70 - 118 * _blando((s - t - .06) / .28)))
    sigue(o["cabeza"], c, (0, (0, 0, 20)), (t, (0, 0, 24)), (t + .16, (8, 0, -14)), (c.dura, (20, 0, 0)))
    for i, s_ in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda s, s_=s_: alza(s_, 8 + 50 * _blando((s - t - .08) / .16), 12 + 22 * _blando((s - t - .08) / .16)))
    rodada(c, (-.040, -.300, .315), (.008, .006, .022), 47, 7.1, (0, 0, .02), empuje=.08, lado=.035)


def escalera(c):
    """Tú trepas por la escalera para ir a buscarlo y no llegas; entonces es él quien baja en su nube hasta ponerse a tu altura."""
    from piezas import v112_nubes as N
    _plato((0, 0, .13), gira=6, luz=1.1, relleno=1.4)
    k = N.escalera_tijera((.030, 0, 0), 0, .140, 6)
    t = c.en("sino", si_no=1.08)
    n, t1 = 5, t - .16
    paradas = [N.pisa(k, i) + (.030, 0, 0) for i in range(1, 7)]
    paso = t1 / n

    def en(s):
        i = min(n - 1, max(0, int(s / paso)))
        u = min(1, max(0, (s - i * paso) / (paso * .72)))
        a, b = paradas[i], paradas[i + 1]
        return a + (b - a) * _blando(u) + np.array([0, 0, .010 * math.sin(math.pi * u)]) + (0, 0, .0045 * abs(math.sin(9 * (s - t1))) * (t1 < s < t + .45))
    o = tu((.05, 0, .05), -90)
    mueve(o, c, en, lambda s: (4 * math.sin(math.pi * s / paso) * (s < t1), 0, -84))
    for i, s_ in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda s, i=i, s_=s_: alza(s_, *( (95 + 34 * math.sin(math.pi * s / paso + math.pi * i), 4) if s < t1 else (95 + 65 * _blando((s - t1) / .16) - 82 * _blando((s - t - .55) / .3) + 7 * math.sin(14 * s + i), 8))))
    sigue(o["cabeza"], c, (0, (-26, 0, 0)), (t, (-34, 0, 0)), (t + .55, (-6, 0, 0)), (c.dura, (0, 0, 6)))
    p = sola((0, 0, 0), 0, 0)
    d = obrero((.014, -.002, 0), 66)
    pega(p, d)
    q = portatil_mini()
    q.location, q.rotation_euler = (-.026, -.012, .0005), (0, 0, rad(40))
    pega(p, q)
    baja = lambda s: .262 - .110 * _blando((s - t + .10) / .72) + .004 * golpe(s, t + .62, 6, 14)
    mece(p, c, lambda s: (-.071, 0, baja(s)), 0, .6, .7)
    mueve(d["brazo0"], c, None, lambda s: alza(-1, 12 + 118 * _blando((s - t - .30) / .25), 12 + 22 * math.sin(15 * s) * _blando((s - t - .45) / .15)))
    mueve(d["brazo1"], c, None, lambda s: alza(1, 14 + 40 * _blando((s - t - .1) / .3), 10))
    mueve(d["cabeza"], c, None, lambda s: (10 * (1 - _blando((s - t) / .6)) + 3 * math.sin(4 * s), 0, 4 * math.sin(3 * s)))
    rodada(c, (.030, -.620, .150), (-.017, 0, .142), 43, 6.3, (0, -.01, .15), empuje=.06, lado=-.05)


def enredo(c):
    """Lo otro: tú metido hasta el cuello en una maraña de cuerda y engranajes, tirando de un cabo que no sale."""
    _plato((0, 0, .06), gira=-7, luz=1.4, relleno=1.4)
    o = tu((0, 0, .030), 6)
    mueve(o, c, lambda t: (.0022 * math.sin(11 * t), 0, .030 + .0012 * math.sin(14 * t)), lambda t: (3 * math.sin(7 * t), 6 * math.sin(9.5 * t), 6 + 14 * math.sin(4.2 * t)))
    mueve(o["cabeza"], c, None, lambda t: (4 + 9 * math.sin(6 * t), 0, 22 * math.sin(5.2 * t + 1)))
    for i, s in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 18, 122 + 20 * math.sin(9 * t + 2 * i)))
    m = A.marana((0, 0, 0), 20, .038, 105, .00125, "#8C7458", 7)
    mueve(m, c, None, lambda t: (1.6 * math.sin(9.5 * t), 2.2 * math.sin(9.5 * t + .4), 20 + 3 * math.sin(4.2 * t)))
    m.scale = (1.18,) * 3
    r = random.Random(4)
    for i, (az, el, z) in enumerate(((-150, 18, 16), (-112, -18, 22), (-62, 8, 18), (-30, -22, 14), (-18, 34, 12), (-128, 52, 14))):
        d = Vector((math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(az)) * math.cos(rad(el)), math.sin(rad(el))))
        g = obj("rueda", La.engranaje(z, .0012, .0024, cual=("laton", "cobre", "bronce")[i % 3]))
        q = padre("eje", tuple(Vector((0, 0, .043)) + d * .0445))
        g.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        g.parent = q
        mueve(q, c, None, lambda t, i=i: (3 * math.sin(9.5 * t + i), 3 * math.sin(8 * t + i), 0))
    rodada(c, (.045, -.330, .118), (0, 0, .064), 60, 7.1, (0, -.02, .07), empuje=.09, lado=-.05)


def _reloj():
    """El despertador, con sus mallas compartidas: devuelve una función que pone otro igual."""
    e = trae("alarm_clock_01", (0, 0, 0), 0, None)
    for m in D.materials:  # el cristal, transparente del todo: con pocos rebotes sale negro y tapa la esfera
        if "glass" in m.name.lower() and m.node_tree and "Principled BSDF" in m.node_tree.nodes:
            q = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
            for l in list(q.links):
                m.node_tree.links.remove(l)
            q.default_value = .0
    bpy.context.view_layer.update()
    hs = [o for o in e.children_recursive if o.type == "MESH"]
    P = [o.matrix_world @ Vector(v) for o in hs for v in o.bound_box]
    a, b = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
    t = b - a
    L = [(o.data, o.matrix_world.copy()) for o in hs]
    for o in [e, *e.children_recursive]:
        D.objects.remove(o)
    k, m = 1 / t.z, (a + b) / 2

    def otro(alto):
        p, d = padre("reloj"), padre("reloj-dentro", (0, 0, -alto / 2))
        for me, w in L:
            o = obj("esfera", me)
            o.parent = d
            o.matrix_local = Matrix.Scale(k * alto, 4) @ Matrix.Translation(-m) @ w
        return pega(p, d)
    return otro


def horas(c):
    """Las horas se van de tu mesa: el trabajador tira de los hilos y se lleva hacia arriba un racimo de despertadores."""
    _plato((0, 0, .11), gira=5, luz=1.15, relleno=1.6, destello=1.2)
    otro = _reloj()
    foco((-.10, -.45, .16), (0, 0, .07), .9, .16, 5200, nombre="esferas")
    sube = lambda t: .030 * (t + .15) / (c.dura + .15) + .0035 * math.sin(2 * math.pi * 1.5 * t)
    p = sola((0, 0, .2), 0, 1, escala=1.05)
    d = obrero((0, -.020, -.0040), 0)
    pega(p, d)
    mueve(p, c, lambda t: (0, 0, .186 + sube(t) * .55), lambda t: (0, 1.2 * math.sin(2 * t), 0))
    mueve(d["entero"], c, None, lambda t: (10 + 9 * math.sin(2 * math.pi * 1.5 * t), 0, 0))
    mueve(d["cabeza"], c, None, lambda t: (16 + 6 * math.sin(2 * math.pi * 1.5 * t), 0, 6 * math.sin(2 * t)))
    for i, s in enumerate((-1, 1)):
        mueve(d[f"brazo{i}"], c, None, lambda t, i=i, s=s: alza(s, 62 + 26 * math.sin(2 * math.pi * 1.5 * t + math.pi * i), -14))
    r = random.Random(3)
    for i, (x, y, z, k) in enumerate(((-.046, -.020, .092, .030), (.044, -.022, .082, .031), (-.002, -.034, .070, .033), (-.030, .012, .054, .029), (.026, .008, .046, .030), (-.056, .004, .030, .029), (.056, .010, .028, .028), (0, .016, .108, .027), (-.018, -.026, .020, .030), (.030, -.030, .012, .029))):
        k *= 1.15
        o = otro(k)
        f = r.uniform(0, 6)
        va = lambda t, x=x, y=y, z=z, f=f: (x + .0015 * math.sin(2.3 * t + f), y, z + k + 1.5 * sube(t))
        mueve(o, c, va, lambda t, f=f: (4 * math.sin(3 * t + f), 7 * math.sin(2.6 * t + f), 26 * math.sin(1.9 * t + f)))
        hilo_vivo(c, lambda t, x=x, y=y: (x * .80, y * .6, .160 + sube(t) * .55), va, .00042)
    rodada(c, (.040, -.560, .150), (0, 0, .104), 49, 7.1, (0, -.02, .09), empuje=.05, lado=-.055)


def final(c):
    """El móvil de cuna entero, girando despacio encima de ti: cada trabajador sube y baja su piececita, todos a la vez, una y otra vez."""
    from piezas import v112_nubes as N
    _plato((0, 0, .13), gira=5, luz=1.15, relleno=1.5)
    R, H, n = .108, .285, 5
    va = lambda t: -20 + 24 * t
    a = N.aro((0, 0, H), R)
    mueve(a, c, None, lambda t: (1.0 * math.sin(1.4 * t), 1.0 * math.sin(1.1 * t), va(t)))
    bate = lambda t: .5 - .5 * math.cos(2 * math.pi * 1.45 * t + .7)
    for i in range(n):
        an = lambda t, i=i: rad(va(t) + 360 * i / n - 90)
        z = .150 + .010 * (i % 2)
        p = puesto((0, 0, z), 0, i, .72, vuelto=0, luz=1.4, techo=(H - z) / .72)
        mece(p, c, lambda t, z=z, an=an: (R * math.cos(an(t)), R * math.sin(an(t)), z), lambda t, an=an: math.degrees(an(t)) + 90, 1.3 * i, .35), teclea(p, c, 5, i)
        cubo = caja("piececita", (.0135, .0135, .0135), haya(), r=.0011)
        zc = lambda t, z=z: .0005 + (.048 + .3 * (z - .15)) * bate(t)
        mueve(cubo, c, lambda t, an=an, zc=zc: (R * math.cos(an(t)), R * math.sin(an(t)), zc(t)), lambda t, an=an: (0, 0, math.degrees(an(t))))
        hilo_vivo(c, lambda t, an=an, z=z: (R * math.cos(an(t)), R * math.sin(an(t)), z - .022), lambda t, an=an, zc=zc: (R * math.cos(an(t)), R * math.sin(an(t)), zc(t) + .0132))
    o = tu((0, 0, 0), 12)
    mueve(o["cabeza"], c, None, lambda t: (-26 + 3 * math.sin(2 * t), 0, 34 * math.sin(1.9 * t)))
    for i, s in enumerate((-1, 1)):
        mueve(o[f"brazo{i}"], c, None, lambda t, s=s: alza(s, 12 + 4 * math.sin(2 * t), 14))
    luz_cielo((0, 0, .12), (0, 0, 0), .22, .16)
    rodada(c, (.040, -.800, .325), (0, 0, .130), 51, 7.1, (0, -.04, .12), empuje=.06, lado=-.06)
