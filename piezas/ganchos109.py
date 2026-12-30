"""Los tres arranques nuevos del 109 («PAGAR IA AHORRA HORAS»), en cartulina de colores: la moneda en el reloj, la balanza y la caja fuerte. Reglas: docs/GUIA.md. Un objeto enorme, algo le pasa antes del segundo 1,3, nada quieto, y él entra por el propio objeto."""
import math
import random

import numpy as np
from taller import *
from piezas.agentes import *
from piezas.agentes import _palo
from piezas.gente_papel import cartulina
from piezas.laton import _graba
from piezas.munecos import padre, pega
from piezas.vbot_automata import _blando, arco, mueve

sen, cos = math.sin, math.cos
ROJO_, AZUL_, VERDE_, AMAR_, ROSA_, CREMA_, TINTA_, ORO_ = "#E4472F", "#2D6FD6", "#2FA66A", "#F5B82E", "#EC6FA0", "#FBF1DC", "#1D1A1C", "#F2B632"
VIVOS = (AMAR_, AZUL_, ROSA_, VERDE_, ROJO_)
q_ = lambda c: cartulina(c, .02)


def mesa_(hacia=(0, 0, .06), luz=1.0, semilla=2):
    mundo("papel")
    escenario(hacia, -1, semilla, luz)


def disco(nombre, r, g, mat, y=0.0, dientes=0):
    """Un círculo de cartulina de pie, mirando a −y."""
    n = 96
    f = lambda i: r * (1 + (.045 * (1 if (i // 2) % 2 else -1) if dientes else 0))
    return recorte(nombre, [[(f(i) * cos(2 * math.pi * i / n), f(i) * sen(2 * math.pi * i / n)) for i in range(n)]], g, mat, (0, y, 0), (90, 0, 0), min(.0003, g / 4))


def relojin(color, r=.0085):
    """Un reloj pequeño por las dos caras, de color. Se hace una vez por color y se comparte."""
    n = f"relojin-{color}-{r}"
    from piezas.laton import funde
    if not D.meshes.get(n):
        o = [disco("aro", r, .0032, q_(color))]
        for s in (-1, 1):
            o += [disco("esfera", r * .78, .0006, q_(CREMA_), s * .0017)]
            for a, l, w in ((60, .58, .15), (-20, .42, .19)):
                k = caja("aguja", (w * r, .0005, l * r), q_(TINTA_), (0, s * .0022, 0), r=0)
                k.rotation_euler.y = math.radians(a)
                o.append(k)
        for s in (-1, 1):
            t = disco("campana", r * .30, .0030, q_(color))
            t.location = (s * r * .66, 0, r * .90)
            o.append(t)
        funde(n, o, 40)
    return obj("relojin", D.meshes[n])


def euro(alto=.030, g=.0016, mat=None):
    """Un € gordo, de pie, centrado y mirando a −y."""
    p, m, r, n = padre("euro"), mat or q_("#7A3E0C"), alto / 2, 28
    a = [math.radians(48 + 264 * i / n) for i in range(n + 1)]
    pega(p, recorte("e", [[(r * cos(t) + r * .12, r * sen(t)) for t in a] + [(r * .66 * cos(t) + r * .12, r * .66 * sen(t)) for t in a[::-1]]], g, m, (0, 0, 0), (90, 0, 0), .0002))
    for s in (-1, 1):
        pega(p, caja("barra-e", (r * 1.10, g, r * .17), m, (-r * .52, -g / 2, s * r * .20 - r * .085), r=0))
    return p


def moneda_ia(r=.036, g=.0060):
    """Una moneda de un euro, gigante, por las dos caras: lo que pagas. De pie, centrada, mira a −y."""
    p = padre("moneda-ia")
    pega(p, disco("canto", r, g, q_(ORO_)))
    for s in (-1, 1):
        l = euro(r * 1.18, .0016)
        l.location = (0, s * (g / 2 + .0008), 0)
        l.rotation_euler.x = 0 if s < 0 else math.pi  # como en una moneda de verdad: al voltearla de arriba abajo, se lee
        pega(p, disco("cara", r * .84, .0009, q_("#FFD56B"), s * (g / 2 + .0003)), l)
    return p


def relojazo(color, r=.066):
    """El despertador grande, en una sola malla por color: para que haya muchos. Su origen, en el suelo."""
    from piezas.laton import funde
    n, z = f"relojazo-{color}", .080
    if not D.meshes.get(n):
        o = [disco("caja", r, .040, q_(color), .006), disco("canto", r * 1.03, .004, q_("#FFF6E4"), -.0150), disco("aro", r * 1.02, .008, q_(color), -.0175), disco("esfera", r * .92, .0022, q_(CREMA_), -.0222)]
        for s in (-1, 1):
            b = disco("campana", .0225, .022, q_(AMAR_ if color != AMAR_ else ROJO_), .004)
            b.location = (s * .047, .004, .062)
            o += [b, caja("pata", (.012, .016, .030), q_(TINTA_), (s * .040, .004, -.080), (0, s * 26, 0), r=.0008)]
        for i in range(12):
            a = math.radians(30 * i)
            m = caja("hora", (.0042, .0010, .0100 if i % 3 == 0 else .0062), q_(TINTA_), r=0)
            h = .0050 if i % 3 == 0 else .0031
            m.location, m.rotation_euler.y = (r * .74 * sen(a) - h * sen(a), -.0236, r * .74 * cos(a) - h * cos(a)), a
            o.append(m)
        for x in o:
            x.location.z += z
        funde(n, o, 40)
    return obj("relojazo", D.meshes[n])


def chorro(c, n, desde, t0, t1, hacia=(0, -.30, .42), abre=.34, G=1.25, r=.0090, semilla=3, suelo=.0, tam=(.8, 1.5)):
    """`n` relojes de colores que salen disparados de `desde`(t) entre t0 y t1, caen a la mesa y se quedan."""
    R = random.Random(semilla)
    for i in range(n):
        o, tn = relojin(VIVOS[i % 5], r), t0 + (t1 - t0) * (i / n) + R.uniform(-.02, .02)
        a = np.array(desde(tn) if callable(desde) else desde, float) + (R.uniform(-.01, .01), 0, R.uniform(-.01, .01))
        v = np.array(hacia, float) + (R.uniform(-abre, abre), R.uniform(-.16, .10), R.uniform(-.12, .16))
        w, k = [R.uniform(-520, 520) for _ in range(3)], R.uniform(*tam)
        zf = suelo + r * k * .25 + .0015 * R.random()
        tc = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * G * (a[2] - zf)))) / G

        def va(t, a=a, v=v, tn=tn, tc=tc, zf=zf):
            u = max(0, t - tn)
            if u <= tc:
                return a + v * u - (0, 0, .5 * G * u * u)
            b, e = a + v * tc - (0, 0, .5 * G * tc * tc), u - tc
            return np.array([b[0] + v[0] * .16 * (1 - math.exp(-6 * e)), b[1] + v[1] * .16 * (1 - math.exp(-6 * e)), zf + .020 * abs(sen(9 * e)) * math.exp(-5 * e)])

        def ga(t, w=w, tn=tn, tc=tc):
            u = max(0, t - tn)
            m = min(u, tc)
            fin = 90 * round((w[0] * tc / 90 - 1) / 2) * 2 + 90
            x = w[0] * m if u < tc else w[0] * tc + (fin - w[0] * tc) * (1 - math.exp(-8 * (u - tc)))
            return (x, w[1] * m * (1 if u < tc else math.exp(-8 * (u - tc))), w[2] * m)
        mueve(o, c, va, ga)
        T = [n_ / FPS for n_ in range(-1, round(c.dura * FPS) + 3)]
        _graba(o, -1 / FPS, scale=[(k * max(.001, _blando((t - tn + .02) / .09)),) * 3 for t in T])


# ── 1 · la moneda entra en el reloj y salen horas ──────────────────────
def ranura(c):
    """Un euro gigante entra por la ranura de un despertador enorme y el despertador se multiplica: de uno a decenas, hasta el horizonte, con las agujas a toda velocidad."""
    mesa_((0, 0, .08), 1.05, 2)
    t1, z = .42, .080
    T = [n_ / FPS for n_ in range(-1, round(c.dura * FPS) + 3)]
    loca = lambda t, a: a + 26 * t + 1500 * max(0, t - t1 + .02) ** 1.6

    def agujas(p, a0):
        for w, l, v, a in ((.0056, .046, 1, 40 + a0), (.0070, .032, .4, -60 + a0)):
            g = padre("aguja", (0, -.0262, z))
            pega(g, caja("aguja-m", (w, .0014, l), q_(AZUL_), (0, 0, -.006), r=.0003))
            pega(p, g)
            mueve(g, c, None, lambda t, v=v, a=a: (0, a + v * loca(t, 0), 0))
    e = padre("reloj-1")
    pega(e, relojazo(ROJO_), caja("tolva", (.052, .030, .010), q_(TINTA_), (0, .004, z + .064), r=.0008), caja("ranura", (.044, .0105, .0104), q_("#000000"), (0, .004, z + .0641), r=0))
    agujas(e, 0)
    tiem = lambda t: math.exp(-2.2 * max(0, t - t1)) * (t > t1 - .02)
    mueve(e, c, lambda t: (.0022 * sen(88 * t) * tiem(t), 0, .010 * abs(sen(17 * (t - t1))) * tiem(t)), lambda t: (0, 3.4 * sen(61 * t) * tiem(t) + 1.2 * sen(6 * t), 2 * sen(3 * t)))
    esc = lambda t: 1 - .12 * math.exp(-((t - t1 - .03) / .05) ** 2) + .08 * math.exp(-((t - t1 - .15) / .06) ** 2)
    _graba(e, -1 / FPS, scale=[(2 - esc(t), 1, esc(t)) for t in T])
    # el euro: entero en el fotograma 0, y se lo traga
    m, z1 = moneda_ia(.031, .0070), z + .069 + .031
    mueve(m, c, lambda t: (0, .004, z1 + .001 - .070 * min(1, max(0, (t + .03) / (t1 + .02))) ** 1.7), lambda t: (0, 0, 16 * (1 - _blando((t + .1) / .30))))
    surge(m, c, (0, 1), (t1 - .01, 1), (t1 + .03, 0), (c.dura, 0))
    # y los demás, en círculos desde el primero
    R, S = random.Random(5), []
    for j in range(-1, 6):
        for i in range(-4, 5):
            x, y = .158 * (i + .5 * (j % 2)), .150 * j
            if (abs(x) < .02 and j == 0) or (j == -1 and abs(x) < .10):  # el primero, y delante de él nadie
                continue
            S.append((x + R.uniform(-.012, .012), y + R.uniform(-.014, .014)))
    S.sort(key=lambda q: q[0] ** 2 + (q[1] * .8) ** 2)
    P1 = [(-.074, -.235), (.080, -.245), (.004, -.265), (-.140, -.262), (.150, -.258), (-.046, -.330), (.052, -.335), (-.112, -.345), (.118, -.350)]
    TN = [t1 + .05 + .92 * (i / len(S)) ** .85 for i in range(len(S))] + [1.02 + .072 * i for i in range(len(P1))]
    lejos = len(S)
    S += P1
    for i, (x, y) in enumerate(S):
        tn = TN[i]
        p = padre("reloj-n", (x, y, 0), R.uniform(-9, 9) - 40 * x)
        pega(p, relojazo((AZUL_, AMAR_, VERDE_, ROSA_, ROJO_)[(i * 2 + i // 5) % 5]))
        agujas(p, 73 * i)
        k = R.uniform(.88, 1.04) * (1 if i < lejos else .52)
        pop = lambda t, tn=tn: _blando((t - tn) / .10) * (1 + .34 * math.exp(-9 * max(0, t - tn - .06)) * cos(24 * max(0, t - tn - .06)))
        _graba(p, -1 / FPS, scale=[(k * max(.001, 2 * pop(t) - pop(t) ** 2 if pop(t) > 1 else pop(t)), k * max(.001, pop(t)), k * max(.001, pop(t))) for t in T])
        mueve(p, c, lambda t, x=x, y=y, tn=tn, i=i: (x, y, .016 * abs(sen(11 * (t - tn))) * math.exp(-2.5 * max(0, t - tn)) * (t > tn)))
    k = recorrido(c, (0, (.034, -.465, .200), (0, 0, .180), (0, -.02, .09)), (t1, (.016, -.460, .200), (0, 0, .180), (0, -.02, .08)), (1.15, (0, -.800, .420), (0, 0, .226), (0, -.02, .08)), (c.dura, (0, -.880, .470), (0, 0, .240), (0, -.02, .08)), lente=44, f=16)
    sacude(k, (t1, .0040), (t1 + .20, .0030))


# ── 2 · la balanza ─────────────────────────────────────────────────────
def balanza(c):
    """Una balanza enorme: en un plato, la moneda de lo que pagas; en el otro cae una montaña de horas, lo hunde de golpe y la moneda sale volando hacia nosotros."""
    mesa_((0, 0, .08), 1.05, 5)
    t1 = .26
    p = padre("balanza")
    pega(p, caja("pie", (.092, .044, .012), q_(TINTA_), r=.001), caja("pie2", (.062, .032, .010), q_(AZUL_), (0, 0, .012), r=.001), caja("columna", (.0190, .0150, .118), q_(AZUL_), (0, 0, .020), r=.0008))
    x0, zc = .064, .140
    cae = lambda t: _blando((t - t1) / .13)
    reb = lambda t: math.exp(-6 * max(0, t - t1 - .13)) * sen(26 * max(0, t - t1 - .13))
    ang = lambda t: -19 + 34 * cae(t) - 9 * reb(t) + 3.2 * sen(17 * t) * (1 - cae(t))  # al principio manda la moneda (izquierda)
    b = padre("brazo", (0, -.010, zc))
    pega(b, recorte("viga", [[(-x0 - .006, -.004), (0, -.0075), (x0 + .006, -.004), (x0 + .006, .004), (0, .0100), (-x0 - .006, .004)]], .0070, q_(ROJO_), gira=(90, 0, 0), r=.0004), disco("eje", .0165, .010, q_(AMAR_), -.002))
    pega(p, b)
    mueve(b, c, None, lambda t: (0, ang(t), 0))
    punta = lambda s, t: np.array([s * x0 * cos(math.radians(ang(t))), -.010, zc - s * x0 * sen(math.radians(ang(t)))])
    L = .060
    for s in (-1, 1):
        q = padre("plato")
        pega(q, V.torno("cuenco", [(0, -L), (.036, -L), (.0470, -L + .0090), (.0470, -L + .0112), (.036, -L + .0024), (0, -L + .0020)], q_(AMAR_ if s < 0 else VERDE_), vueltas=64))
        for a in (90, 210, 330):
            pega(q, alambre("cordel", [(0, 0, 0), (.0460 * cos(rad(a)), .0460 * sen(rad(a)), -L + .0100)], .0010, q_(CREMA_)))
        mueve(q, c, lambda t, s=s: punta(s, t), lambda t, s=s: (0, 5 * sen(6 * t + s) + 10 * reb(t), 0))
        if s < 0:
            izq = q
    # la moneda: en su plato, y al caer el otro sale despedida hacia la cámara
    m = moneda_ia(.0400, .0085)
    en0 = lambda t: punta(-1, t) + (0, -.004, -L + .0425)
    ts = t1 + .10
    a0 = en0(ts)
    fin = np.array([0, -.190, .112])

    def va(t):
        if t < ts:
            return en0(t)
        u = min(1, (t - ts) / (c.dura - .30 - ts))
        w = u ** 1.15
        return a0 + (fin - a0) * w + np.array([0, 0, .006 * 4 * u * (1 - u)])
    mueve(m, c, va, lambda t: (0, 8 * sen(5 * t), 0) if t < ts else (720 * (1 - (1 - min(1, (t - ts) / (c.dura - .34 - ts))) ** 1.6), 0, 0))
    # la montaña de horas, que cae de golpe y se queda en el plato
    R = random.Random(4)
    for i in range(54):
        o = relojin(VIVOS[i % 5], .0118)
        j, a, d = i // 11, R.uniform(0, 6.28), R.uniform(0, 1) ** .5
        rr = max(.007, .038 - .0062 * j)
        loc = np.array([rr * d * cos(a), rr * d * sen(a) * .8, -L + .0075 + .0108 * j])
        tl = t1 - .20 + .34 * (i / 54) ** 1.1
        g1 = (R.uniform(50, 130), R.uniform(-20, 20), R.uniform(0, 360))
        sale_ = np.array([.150 + .05 * R.random(), R.uniform(-.02, .02), .050 + .03 * R.random()])

        def va2(t, loc=loc, tl=tl, sale_=sale_):
            u = min(1, max(0, (t - tl + .30) / .30))
            return punta(1, t) + loc + sale_ * (1 - u * u)
        mueve(o, c, va2, lambda t, g1=g1, tl=tl: tuple(np.array(g1) + np.array([300, 120, 200]) * (1 - min(1, max(0, (t - tl + .30) / .30)))))
    chorro(c, 34, lambda t: punta(1, t) + (0, -.01, -.02), t1 + .10, t1 + .70, (.00, -.18, .16), .26, 1.2, .0112, 9)
    k = recorrido(c, (0, (-.040, -.515, .176), (0, 0, .164), (0, -.03, .09)), (t1, (-.018, -.508, .174), (0, 0, .165), (0, -.03, .09)), (c.dura, (0, -.468, .160), (0, 0, .154), (0, -.10, .10)), lente=44, f=12)
    sacude(k, (t1 + .10, .0045))


# ── 3 · la caja fuerte ─────────────────────────────────────────────────
def cajafuerte(c):
    """La llave de Claude abre una caja fuerte gigante: la puerta se abre de golpe y dentro hay horas hasta el techo, que se vienen encima."""
    mesa_((0, 0, .08), 1.05, 8)
    t1 = .34
    w, h, d, g = .150, .140, .070, .010
    n = q_(AZUL_)
    p = padre("caja-fuerte")
    for s in (-1, 1):
        pega(p, caja("lado", (g, d, h), n, (s * (w - g) / 2, d / 2, .008), r=.001), caja("pata", (.022, .030, .010), q_(TINTA_), (s * .050, .030, 0), r=.0008))
    pega(p, caja("techo", (w, d, g), n, (0, d / 2, .008 + h - g), r=.001), caja("suelo-c", (w, d, g), n, (0, d / 2, .008), r=.001), caja("fondo", (w, .006, h), q_("#FFD56B"), (0, d - .003, .008), r=0))
    for s in (-1, 1):  # el marco, con un canto claro
        pega(p, caja("canto", (.0035, .004, h), q_(CREMA_), (s * (w / 2 - .0018), -.002, .008), r=.0002))
    zc = .008 + h / 2
    q = padre("puerta", (-w / 2 + .010, -.002, zc))
    a = w - .020
    pega(q, caja("hoja", (a, .014, h - .020), q_("#3E82E8"), (a / 2, -.007, -(h - .020) / 2), r=.0014), caja("hoja2", (a * .84, .004, (h - .020) * .84), n, (a / 2, -.0158, -(h - .020) * .42), r=.0008))
    rueda_ = padre("volante", (a * .74, -.021, 0))
    pega(rueda_, moneda_ia(.0270, .0060))
    cerr = padre("cerradura", (a * .20, -.0185, .0))
    pega(cerr, disco("chapa", .0130, .0030, q_(CREMA_)), disco("ojo", .0042, .0036, q_(TINTA_)))
    pega(q, rueda_, cerr)
    ab = lambda t: .19 + .035 * sen(24 * t) * (t < t1) + .81 * _blando((t - t1) / .26) + .05 * math.exp(-5 * max(0, t - t1 - .26)) * sen(20 * max(0, t - t1 - .26))
    mueve(q, c, None, lambda t: (0, 0, -128 * ab(t)))
    mueve(rueda_, c, None, lambda t: (0, 5 * sen(20 * t), 0))
    pega(p, q)
    # la llave, con el sol de Claude de cabeza
    k_ = padre("llave")
    l = logo("claude", .054, .0060)
    l.location = (0, 0, 0)
    pega(k_, disco("cabeza-ll", .0310, .0050, q_(CREMA_), .0052), l)
    v_ = padre("vastago", (0, .0052, 0))
    pega(v_, caja("cana", (.0070, .046, .0070), q_(AMAR_), (0, .023, -.0035), r=.0004), caja("diente", (.0050, .0060, .0120), q_(AMAR_), (0, .042, -.0130), r=.0003), caja("diente", (.0050, .0060, .0090), q_(AMAR_), (0, .032, -.0100), r=.0003))
    pega(k_, v_)
    k_.parent = q
    mete = lambda t: _blando((t + .10) / .22)
    mueve(k_, c, lambda t: (a * .20, -.090 + .036 * mete(t), 0), lambda t: (0, 95 * _blando((t - .11) / .20) + 3 * sen(20 * t), 0))
    # dentro, horas hasta el techo
    R = random.Random(6)
    for i in range(156):  # 110 que llenan el fondo y no se mueven de sitio, y 46 delante que se van cayendo hasta el final
        o = relojin(VIVOS[(i * 3 + i // 7) % 5], .0100)
        x, z = -.0505 + .0112 * (i % 10) + R.uniform(-.002, .002), (.0275 + .0094 * (i // 10) if i < 110 else R.uniform(.045, .128)) + R.uniform(-.002, .002)
        y = R.uniform(.020, .040)
        cae_ = t1 + .14 + 1.45 * ((i - 110) / 46) ** 1.25
        if i in (110, 111, 112, 113):  # los primeros se escapan ya por la rendija
            x, z, cae_ = .046, .050 + .022 * (i - 110), -.02 + .13 * (i - 110)
        if i >= 110:  # los de delante se vienen abajo
            v = np.array([R.uniform(-.20, .20), R.uniform(-.44, -.20), R.uniform(.02, .20)])
            zf = .003 + .002 * R.random()
            tc = (v[2] + math.sqrt(v[2] ** 2 + 2 * 1.4 * (z - zf))) / 1.4

            def va(t, x=x, y=y, z=z, v=v, tn=cae_ - .16, tc=tc, zf=zf):
                u = max(0, t - tn)
                b = np.array([x, .006, z]) + v * min(u, tc) - (0, 0, .7 * min(u, tc) ** 2)
                return b + (0, 0, .016 * abs(sen(9 * (u - tc))) * math.exp(-5 * (u - tc)) if u > tc else 0)
            mueve(o, c, va, lambda t, i=i, tn=cae_ - .16, tc=tc: (lambda u: (180 * round(tc * 2) / tc * u + 90 * u / tc, 0, 40 * i + 200 * u))(min(tc, max(0, t - tn))))
        else:
            mueve(o, c, lambda t, x=x, y=y, z=z, i=i: (x, y, z + .0012 * sen(16 * t + i) * (t > t1)), lambda t, i=i: (8 * sen(3 * i), 30 * sen(2.1 * i) + 6 * sen(14 * t + i) * (t > t1), 14 * sen(5 * i)))
    lu = foco((0, -.030, zc + .02), (0, .06, zc), 1, .09, 3400, nombre="dentro")
    for t, e in ((0, .10), (t1, .12), (t1 + .15, .16), (c.dura, .18)):
        lu.data.energy = e
        lu.data.keyframe_insert("energy", frame=1 + t * FPS)
    k = recorrido(c, (0, (-.095, -.430, .185), (-.004, 0, .134), (-.03, -.05, .08)), (t1, (-.070, -.425, .172), (-.002, 0, .134), (0, -.02, .08)), (1.40, (.006, -.400, .140), (0, 0, .126), (0, .0, .08)), (c.dura, (.002, -.310, .110), (0, 0, .106), (0, .0, .08)), lente=44, f=12)
    sacude(k, (t1 + .24, .0040))
