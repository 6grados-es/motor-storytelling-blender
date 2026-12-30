"""La barraca de feria de «no pagues ni una IA más»: madera torneada, latón y un solo color vivo, el rojo carmín.

  tragafichas(...)            la cabezota de feria que se come las fichas: p["tapa"] abre la boca (bocado), p["palanca"], p["ojoi"], p["ojod"]
  mano(...)                   una mano articulada de madera, de las de dibujar, con su puño de paño
  puesto("Claude", ...)       un cajón con trampilla de latón y su placa; p["puerta"] se abre
  candidato("claude", ...)    los seis que se presentan, cada uno con lo suyo en la cabeza. Solo Claude, el maestro de pista, va de rojo
  toldo(...), guirnalda(...)  el fondo de rayas y las bombillas
  riada(...)                  el río de fichas que corre por un camino y se atasca cuando le cierran la boca
"""
import math
import random

import numpy as np

from taller import *
from piezas import atrezzo as A, fichas as Fi
from piezas.atrezzo import RC, ZC, _suavon, alambre, barra, bola, casquete, gastada, metal, mueble, rejilla, suave, tela
from piezas.cuatro import placa
from piezas.insignias import clava
from piezas.munecos import madera, padre, pega
from piezas.v200_mini import corona, figura

rad = math.radians
ROJO, CREMA, VERDE = "#C4161C", "#E9DDC2", "#43655B"
_ya = {}


def una(nombre, hace):
    """El material `nombre`, hecho una sola vez por escena."""
    if nombre not in D.materials:
        hace().name = nombre
    return D.materials[nombre]


laton = lambda: una("v113-laton", lambda: metal("#D8AE5C", .27, .5, "v113-laton"))
marfil = lambda: una("v113-marfil", lambda: liso("#EFE3C8", .28, mancha=.10, grano=260, barniz=.5, nombre="v113-marfil"))
rojo = lambda: una("v113-rojo", lambda: madera(ROJO, "v113-rojo"))
nogal = lambda: una("v113-nogal", lambda: mueble("walnut_veneer", .11, .78, 1.0, .10, 0, (.28, .5)))
roble = lambda: una("v113-roble", lambda: mueble("oak_veneer_01", .12, .70, .9, .10, 0, (.34, .55)))
haya = lambda: una("v113-haya", lambda: madera(None, "v113-haya"))
negro = lambda: una("v113-negro", lambda: liso("#0B0807", .9, nombre="v113-negro"))


# ── formas ─────────────────────────────────────────────────────────────
def ovalado(nombre, perfil, w, f, mat, exp=.80, n=120, en=(0, 0, 0), angulo=40):
    """Como el torno, pero de planta ovalada de `w` x `f` metros: perfil = [(cuánto de la planta, altura)…]."""
    pol = lambda v: math.copysign(abs(v) ** exp, v)
    P = np.array(perfil, float)
    m = len(P) - 1

    def g(u, v):
        s, z = P[round(v * m)]
        a = 2 * math.pi * u
        return w / 2 * s * pol(math.cos(a)), f / 2 * s * pol(math.sin(a)), z
    return rejilla(nombre, g, n, m, mat, cerrada=True, angulo=angulo, en=en)


def planta(a, w, f, exp=.80):
    """El punto del borde de esa planta a `a` grados del frente (−y), y hacia dónde mira."""
    pol = lambda v: math.copysign(abs(v) ** exp, v)
    g = lambda q: (w / 2 * pol(math.sin(rad(q))), -f / 2 * pol(math.cos(rad(q))))
    (x, y), (x1, y1), (x0, y0) = g(a), g(a + 1), g(a - 1)
    return x, y, math.degrees(math.atan2(y1 - y0, x1 - x0))


# ── el tragafichas ─────────────────────────────────────────────────────
W, F, BASE, ALTO = .168, .136, .046, .112


def lengua(y0=.030, y1=-.215, ancho=.076, z=BASE):
    """La lengua: sale de la boca, baja por encima del labio y se tumba en la mesa, como una alfombra."""
    c = suave([(y0, z - .004), (-.030, z + .0010), (-.062, z + .0030), (-.085, z - .010), (-.105, .016), (-.130, .0050), (-.170, .0040), (y1, .0036)], 81)

    def g(u, v):
        i = round(v * 80)
        y, h = c[i]
        k = 1 if v < .80 else math.sqrt(max(0, 1 - ((v - .80) / .20) ** 2))
        x = (u - .5) * 2
        return ancho / 2 * x * k, y, h + .0022 * abs(x) ** 2.2 * (v < .97) - .0014 * math.exp(-(x / .10) ** 2)
    o = rejilla("lengua", g, 32, 80, una("v113-lengua", lambda: liso("#C8141C", .34, mancha=.12, relieve=.25, grano=300, barniz=.45, nombre="v113-lengua")), grueso=.0040, funde=False, angulo=70)
    _ya["lengua"] = [tuple(float(x) for x in q) for q in c]
    return o


def camino_lengua(alza=.0022, cada=6):
    """Por dónde suben las fichas: la lengua, de la punta a la garganta."""
    return [(0, y, z + alza) for _, y, z in ([(0, a, b) for a, b in _camino_yz()])[::-1][3::cada]]


def _camino_yz():
    return [(q[0], q[1]) for q in _ya["lengua"]]


def _ojo(r=.0205):
    p = padre("ojo-grande")
    cap = lambda n, k, g0, m, w=48: torno(n, [(k * r * math.sin(rad(a)), -k * r * math.cos(rad(a))) for a in np.linspace(0, g0, 14)] , m, vueltas=w, gira=(-90, 0, 0))
    pega(p, bola("globo", r, marfil()), cap("iris", 1.008, 31, laton()), cap("pupila", 1.020, 19, una("v113-pupila", lambda: liso("#0D0A09", .12, barniz=.9, nombre="v113-pupila"))))
    b = bola("brillo", r * .13, marfil(), (-.20 * r, -1.0 * r, .16 * r))
    return pega(p, b)


def _frente(x, z):
    """El punto de la frente del monstruo a esa altura y a ese lado: para lo que va pegado a ella."""
    k = max(.05, math.cos(math.asin(min(.999, max(0, (z - .010) / (ALTO - .010)))))) ** .62
    c = min(.98, abs(x) / (W / 2 * k)) ** (1 / .80)
    return Vector((x, -F / 2 * k * math.sqrt(1 - c * c) ** .80, z))


def tragafichas(en=(0, 0, 0), gira=0, abre=36, color=VERDE):
    """La cabezota: mandíbula en la mesa, tapa con bisagra atrás, dientes de marfil (uno de latón), lengua roja y una palanca a su izquierda (a la derecha de la foto)."""
    p = padre("tragafichas", en, gira)
    pin = una("v113-pintura", lambda: gastada(color, "#B58A58", .35, "v113-pintura"))
    den = una("v113-boca", lambda: liso("#3A1312", .7, mancha=.2, nombre="v113-boca"))
    la = laton()
    # la mandíbula
    ab = [(0, 0), (.93, 0), (.985, .0025), (1.0, .008), (1.0, BASE - .0050), (.985, BASE - .0010), (.95, BASE)]
    pega(p, ovalado("mandibula", ab + [(.88, BASE), (.86, BASE - .002)], W, F, pin), ovalado("boca-abajo", [(.865, BASE - .001), (.84, .016), (.76, .011), (0, .010)], W, F, den))
    pega(p, ovalado("aro-abajo", [(1.0, .0085), (1.018, .0090), (1.024, .0115), (1.018, .0140), (1.0, .0145)], W, F, la))
    r = random.Random(7)
    diente = lambda a, z, baja, h, m, k=.955: _diente(a, z, baja, h, m, k, r)
    for a in (-88, -71, -55, -40, 40, 55, 71, 88):
        pega(p, diente(a, BASE - .003, False, .0165, marfil()))
    pega(p, lengua())
    # la tapa, con su bisagra atrás
    eje = padre("tapa", (0, F * .44, BASE + .004))
    dy, dz = -F * .44, 0
    t = padre("tapa-dentro", (0, dy, dz))
    pega(eje, t), pega(p, eje)
    fi = np.linspace(0, 1, 22)
    cup = [(max(0, math.cos(q * math.pi / 2)) ** .62, .010 + (ALTO - .010) * math.sin(q * math.pi / 2)) for q in fi]
    pega(t, ovalado("craneo", [(.88, .002), (.89, 0), (.95, 0), (.985, .001), (1.0, .005), *cup], W, F, pin), ovalado("boca-arriba", [(.885, .001), (.86, .030), (.70, .062), (.40, .076), (0, .080)], W, F, den))
    pega(t, ovalado("aro-arriba", [(1.0, .0055), (1.018, .0060), (1.024, .0085), (1.018, .0110), (1.0, .0115)], W, F, la))
    for i, a in enumerate((-84, -66, -49, -33, -16.5, 0, 16.5, 33, 49, 66, 84)):
        pega(t, diente(a, .003, True, .0200 if abs(a) < 20 else .0175, la if i == 7 else marfil()))
    ojos = []
    for s in (-1, 1):
        q = padre("cuenca", (s * .0345, -F * .385, .0775))
        cu = torno("cuenca", [(.0190, -.004), (.0245, -.004), (.0262, 0), (.0250, .0040), (.0212, .0052), (.0200, .0040)], la, vueltas=64, gira=(76, 0, 9 * s))
        o = _ojo()
        lid = padre("parpado")
        cas = torno("parpado", [(.0222 * math.sin(rad(a)), .0222 * math.cos(rad(a))) for a in np.linspace(0, 92, 18)] + [(.0208, -.0004)], pin, vueltas=56)
        pega(lid, cas), pega(q, cu, o, lid), pega(t, q)
        lid.rotation_euler = (rad(-34), rad(-5 * s), 0)
        ce = alambre("ceja-gorda", [suave([tuple(_frente(s * .0345 + x * s, .0775 + z) - Vector((s * .0345, -F * .385, .0775)) + Vector((0, -.0010, 0))) for x, z in ((-.027, .0205), (-.008, .0268), (.012, .0262), (.026, .0150))], 20)], .0056, nogal(), [.55 + .55 * math.sin(math.pi * (i + 3) / 25) for i in range(20)], lados=8)
        pega(q, ce)
        ojos.append((o, lid, ce))
        # los cuernos
        c = suave([(s * .050, .004, .095), (s * .066, .004, .112), (s * .078, .001, .132), (s * .076, -.004, .152)], 26)
        pega(t, alambre("cuerno", [c], .0105, una("v113-cuerno", lambda: madera("#D8C29A", "v113-cuerno")), [1 - .86 * (i / 25) ** 1.3 for i in range(26)], lados=10), torno("aro-cuerno", [(.0100, -.002), (.0122, -.0016), (.0126, .001), (.0122, .0034), (.0096, .004)], la, (s * .0525, .004, .0985), 48, (0, 42 * s, 0)))
    for s in (-1, 1):
        pega(t, torno("fosa", [(.0024, .0014), (.0036, .0016), (.0046, .0004), (.0046, -.003), (0, -.003)], la, (s * .0085, -F * .498, .046), 32, (84, 0, 5 * s)), bola("hondo", .0030, negro(), (s * .0085, -F * .497, .046)))
    # la palanca
    w = padre("palanca", (W / 2 + .016, -.004, .040))
    pega(p, caja("caja-palanca", (.022, .050, .062), nogal(), (W / 2 + .010, 0, 0), r=.0022), torno("cubo", [(0, 0), (.0135, 0), (.0145, .001), (.0145, .005), (.0110, .0072), (0, .0072)], la, (W / 2 + .0205, -.004, .040), 56, (0, 90, 0)))
    pega(w, barra("vara", (.0100, 0, 0), (.0100, 0, .102), .0034, .0028, la), bola("pomo", .0125, una("v113-pomo", lambda: liso("#C8141C", .16, barniz=.8, nombre="v113-pomo")), (.0100, 0, .110)))
    pega(p, w)
    Fi.brilla(*[o for o in p.children_recursive if o.type in ("MESH", "CURVE") and o.data.materials and o.data.materials[0] == la])
    p["tapa"], p["palanca"], p["ojoi"], p["ojod"], p["lidi"], p["lidd"], p["cejai"], p["cejad"] = eje, w, ojos[0][0], ojos[1][0], ojos[0][1], ojos[1][1], ojos[0][2], ojos[1][2]
    eje.rotation_euler.x = rad(-abre)
    return p


def _diente(a, z, baja, h, m, k, r):
    x, y, g = planta(a, W * k, F * k)
    o = caja("diente", (.0158, .0085, h * r.uniform(.94, 1.06)), m, (x, y, z), (180 if baja else 0, 0, g + r.uniform(-3, 3)), r=.0030)
    o.modifiers["bisel"].segments = 5
    return suaviza(o, 60)


POMO = Vector((W / 2 + .026, -.004, .040))


def pomo_en(g, largo=.110):
    """Dónde está el pomo (metros, con el tragafichas sin mover) con la palanca a `g` grados hacia la cámara."""
    return POMO + Vector((0, -largo * math.sin(rad(g)), largo * math.cos(rad(g))))


# ── la mano de madera ──────────────────────────────────────────────────
def _hueso(a, b, r0, r1, mat):
    """Una falange: un palo de puntas redondas de `a` a `b`."""
    a, b = Vector(a), Vector(b)
    h = (b - a).length
    q = [(r0 * math.sin(t), r0 * .7 - r0 * .7 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)] + [((r0 + r1) / 2 * 1.05, h / 2)] + [(r1 * math.cos(t), h - r1 * .7 + r1 * .7 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
    o = torno("falange", q, mat, a, 28)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def mano(cierra=(52, 62, 44), pulgar=1.0, k=1.0, manga="#2B2724", abre=0.0, brazo_=.30):
    """La mano, palma abajo y dedos hacia −y; el antebrazo sale hacia +y. `cierra`: grados que dobla cada nudillo. Origen, el centro de la palma por debajo."""
    p, m, la = padre("mano"), haya(), laton()
    r = lambda u, v: _palma(u, v)
    pega(p, rejilla("palma", r, 48, 24, m, cerrada=True, angulo=80))
    for i, (x, l, g) in enumerate(((-.0185, .92, -7), (-.0063, 1.04, -2), (.0063, 1.0, 3), (.0182, .80, 9))):
        a = Vector((x, -.0240 + .003 * abs(i - 1.3), .0085))
        th, az = 0, rad(g * (1 + abre))
        for j, (h, q) in enumerate(zip((.0210, .0155, .0125), cierra)):
            th += rad(q)
            d = Vector((math.sin(az) * math.cos(th), -math.cos(az) * math.cos(th), -math.sin(th)))
            b = a + d * h * l
            s = (.0060, .0054, .0049, .0043)
            pega(p, _hueso(a + d * .0010, b - d * .0004, s[j], s[j + 1], m), bola("nudillo", s[j] * .93, la if j else m, a))
            a = b
    a = Vector((.0215, .0060, .0050))
    for j, (d, h) in enumerate(((Vector((.62, -.62, -.28 * pulgar)), .0200), (Vector((.10, -.80, -.58 * pulgar)), .0165), (Vector((-.38, -.66, -.62 * pulgar)), .0135))):
        d.normalize()
        b = a + d * h
        s = (.0074, .0064, .0058, .0048)
        pega(p, _hueso(a + d * .001, b, s[j], s[j + 1], m), bola("nudillo", s[j] * .93, la if j else m, a))
        a = b
    pega(p, bola("muneca", .0118, la, (0, .0320, .0085)), barra("antebrazo", (0, .0360, .0085), (0, .080, .0085), .0118, .0150, m, .003))
    te = una("v113-manga", lambda: tela(manga, "cotton_jersey", .03, nombre="v113-manga"))
    pu = torno("puno", [(.0150, 0), (.0215, 0), (.0228, .0012), (.0232, .0040), (.0232, .0190), (.0224, .0210), (.0205, .0216), (.0215, .060), (.0250, brazo_)], una("v113-puno", lambda: tela("#D9CCB0", "cotton_jersey", .03, nombre="v113-puno")), (0, .0560, .0085), 64, (-90, 0, 0))
    mg = torno("manga", [(.0200, 0), (.0262, 0), (.0274, .0014), (.0278, .0040), (.0300, .10), (.0330, brazo_), (0, brazo_)], te, (0, .0690, .0085), 64, (-90, 0, 0))
    pega(p, pu, mg)
    pega(p, bola("gemelo", .0030, la, (0, .0660, .0085 + .0232)))
    p.scale = (k,) * 3
    return p


def _palma(u, v):
    """Una almohadilla de cantos redondos: 47 mm de ancho, 56 de largo, 19 de grueso, más estrecha en la muñeca."""
    a, b = 2 * math.pi * u, math.pi * (v - .5)
    pol = lambda q, e: math.copysign(abs(q) ** e, q)
    y = -.0280 * pol(math.sin(a), .62) * pol(math.cos(b), .62) if False else .0290 * pol(math.sin(b), .75)
    c = pol(math.cos(b), .52)
    w = .0238 * (1 - .22 * max(0, y / .029))
    return w * c * pol(math.cos(a), .72), y, .0085 + .0098 * c * pol(math.sin(a), .72)


# ── el río de fichas ───────────────────────────────────────────────────
def riada(c, camino, carriles=8, v=.34, tope=None, para=None, tam=1.25, capas=2, semilla=3, ancho=None, entra=0.0, suelto=.35):
    """Las fichas corren en fila por `camino` (puntos x, y, z del suelo, de principio a fin), cada carril a su paso, y al llegar al final desaparecen. Con `para` (segundo) y `tope` (metros antes del final) se atascan: la cola crece hacia atrás.
    `entra`: segundos que llevaba ya corriendo."""
    g = np.random.default_rng(semilla)
    q = suave([tuple(x) for x in camino], 400)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    L, d = s[-1], 2 * Fi.R * tam * 1.02
    F_ = round(c.dura * FPS) + 3
    t = np.arange(F_) / FPS
    X, Q = [], []
    tan = np.gradient(q, axis=0)
    tan /= np.linalg.norm(tan, axis=1)[:, None]
    lat = np.stack([-tan[:, 1], tan[:, 0], 0 * tan[:, 0]], 1)
    lat /= np.linalg.norm(lat, axis=1)[:, None]
    nor = np.cross(lat, tan)
    nor *= np.sign(nor[:, 2:3])
    en = lambda A_, S: np.stack([np.interp(S, s, A_[:, i]) for i in range(3)], -1)
    for capa in range(capas):
        for j in range(carriles - capa):
            x = (j - (carriles - capa - 1) / 2)
            ve = v * (1 - .30 * abs(x / (carriles / 2)) ** 2) * (1 + .12 * capa)
            hueco = d * (1 + suelto * (1 + 1.6 * capa) * g.random(400))
            s0 = np.cumsum(hueco) - d
            s0 = s0[s0 < L + ve * (c.dura + 1)]
            s0 = L + .004 - s0 + ve * 0  # de delante hacia atrás
            S = s0[None] + ve * t[:, None]
            if para is not None:
                fila = np.arange(len(s0))
                fr = L - tope
                pasa = s0 + ve * para > fr  # las que ya han entrado
                k0 = pasa.sum()
                cola = fr - (fila - k0) * d * 1.02 - g.uniform(0, .001, len(s0))
                S = np.where(pasa[None], S, np.minimum(S, cola[None]))
            else:
                pasa = np.ones(len(s0), bool)
            P = en(q, S)
            n, l = en(nor, S), en(lat, S)
            z = Fi.E * tam * (.5 + 1.02 * capa) + .0002
            ola = .0012 * np.sin(S * 90 + 3 * j) * capa
            P = P + l * (x * d * .985 + g.normal(0, .0004, len(s0))[None])[..., None] + n * (z + ola)[..., None]
            fuera = (S > L) | (S < 0)
            P[fuera] = (0, 0, -.5)
            inc = np.where(capa, .30, .07) * np.sin(S * 60 + g.uniform(0, 6, len(s0))[None])
            az = g.uniform(0, 6.28, len(s0))[None] + S * 9
            ex = np.stack([np.cos(az), np.sin(az)], -1)
            T_ = en(tan, S)
            T_ /= np.linalg.norm(T_, axis=-1)[..., None]
            up = n + l * inc[..., None]
            up /= np.linalg.norm(up, axis=-1)[..., None]
            a = l * ex[..., :1] + T_ * ex[..., 1:]
            a -= up * (a * up).sum(-1)[..., None]
            a /= np.linalg.norm(a, axis=-1)[..., None]
            X.append(P), Q.append((a, np.cross(up, a), up))
    P = np.concatenate(X, 1)
    ej = [np.concatenate([k[i] for k in Q], 1) for i in range(3)]
    o = Fi.monton("riada", P / tam, cuats(*ej))
    o.scale = (tam,) * 3
    return Fi.corre(o, 0)


def cuats(x, y, z):
    """De tres ejes (F, N, 3) a cuaterniones (F, N, 4), de una vez."""
    m = np.stack([x, y, z], -1)
    t = np.einsum("...ii", m)
    r = np.empty(t.shape + (4,))
    w = np.sqrt(np.maximum(0, 1 + t)) / 2
    a = np.sqrt(np.maximum(0, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2])) / 2
    b = np.sqrt(np.maximum(0, 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2])) / 2
    c = np.sqrt(np.maximum(0, 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2])) / 2
    r[..., 0], r[..., 1], r[..., 2], r[..., 3] = w, np.copysign(a, m[..., 2, 1] - m[..., 1, 2]), np.copysign(b, m[..., 0, 2] - m[..., 2, 0]), np.copysign(c, m[..., 1, 0] - m[..., 0, 1])
    return r / np.linalg.norm(r, axis=-1)[..., None]


# ── los puestos, con su trampilla ──────────────────────────────────────
AN, FO, HU = .054, .056, .0370  # ancho y fondo de un puesto y lado de su trampilla
PLACA = dict(perplexity="Perplexity", chatgpt="ChatGPT", meta="Meta IA", claude="Claude", manus="Manus", gemini="Gemini")


def bombilla(en=(0, 0, 0), r=.0021, fuerza=7.0):
    """Una bombillita de feria, encendida."""
    if "bombilla" not in D.meshes:
        b = una("v113-bombilla", lambda: A.brilla("#FFC98A", fuerza, "v113-bombilla"))
        b.cycles.emission_sampling = "NONE"
        q = bola("bombilla-molde", 1, b)
        q.data.name = "bombilla"
        D.objects.remove(q)
    o = obj("bombilla", D.meshes["bombilla"], None, en)
    o.scale = (r,) * 3
    return o


def puesto(q=None, en=(0, 0, 0), gira=0, alto=.040, luces=True, liston=None):
    """Un cajón de feria con su trampilla en la tapa y, delante, la placa de latón con el nombre. p["puerta"] cae hacia dentro al abrir(); el suelo queda a p["alto"]."""
    p, m, la, g = padre("puesto", en, gira), roble(), laton(), .0036
    pega(p, recorte("tapa", [redondo(AN, FO, .0016, 3), redondo(HU, HU, .0010, 3)[::-1]], g, m, (0, 0, alto - g / 2), r=.0004))
    for x, y, a, b in ((0, -FO / 2 + .0021, AN - .0016, .0032), (0, FO / 2 - .0021, AN - .0016, .0032)):
        pega(p, caja("frente", (a, b, alto - g), m, (x, y, 0), r=.0006))
    for s in (-1, 1):
        pega(p, caja("lado", (.0032, FO - .008, alto - g), m, (s * (AN / 2 - .0025), 0, 0), r=.0006), caja("hondo", (.0008, HU + .008, alto - g - .001), negro(), (s * (HU / 2 + .0022), 0, 0), r=0))
    pega(p, caja("hondo", (HU + .006, .0008, alto - g - .001), negro(), (0, HU / 2 + .0024, 0), r=0), caja("hondo", (HU + .006, HU + .006, .0006), negro(), (0, 0, .0004), r=0))
    pega(p, recorte("marco", [redondo(HU + .0050, HU + .0050, .0016, 3), redondo(HU - .0002, HU - .0002, .0008, 3)[::-1]], .0011, la, (0, 0, alto + .0004), r=.0003))
    d = padre("puerta", (0, HU / 2 - .0004, alto - .0008))
    pega(d, caja("hoja", (HU - .0016, HU - .0016, .0026), m, (0, -HU / 2 + .0006, -.0022), r=.0004), *[barra("bisagra", (x - .004, 0, -.0003), (x + .004, 0, -.0003), .0010, .0010, la) for x in (-.010, .010)])
    pega(p, d)
    pega(p, caja("zocalo", (AN + .002, FO + .002, .0040), nogal(), (0, 0, 0), r=.0008), caja("liston", (AN + .0016, .0016, .0026), la, (0, -FO / 2 - .0002, alto - .0052), r=.0004))
    if q:
        n = PLACA[q]
        pega(p, placa(n, AN - .0065, .0118, (0, -FO / 2, alto - .0145), min(.0082, .0435 / (len(n) * .80))))
    if luces:
        pega(p, *[bombilla((x, -FO / 2 - .0014, alto - .0238)) for x in np.linspace(-AN / 2 + .006, AN / 2 - .006, 6)])
    for o in p.children_recursive:
        if o.type in ("MESH", "CURVE") and o.data.materials and o.data.materials[0] == la:
            Fi.brilla(o)
    p["puerta"], p["alto"] = d, alto
    return p


def abre(c, pu, t):
    """La trampilla se vence en `t`: cae de golpe, bota contra el fondo y se queda colgando."""
    d = pu["puerta"]
    for f in range(round(c.dura * FPS) + 3):
        s = f / FPS - t
        a = 0 if s <= 0 else min(91, 91 * (s / .10) ** 2) if s < .10 else 91 - 15 * math.exp(-7 * (s - .10)) * abs(math.sin(15 * (s - .10)))
        clave(d, f / FPS, rotation_euler=(rad(a + .004 * (f % 2)), 0, 0))
    ritmo(d, "LINEAR")
    return pu


def cae_por(c, p, pu, t, g=3.4, lento=.10, gorro=True):
    """El candidato `p`, de pie en el puesto `pu`, se va por la trampilla en `t`. Lo que lleva en la cabeza se queda un instante en el aire y cae detrás."""
    abre(c, pu, t)
    x, y, z = p.location
    q = p["tocado"] if gorro and "tocado" in p else None
    z0 = q.location.z if q else 0
    for f in range(round(c.dura * FPS) + 3):
        s = f / FPS - t - .035
        h = -.5 * g * max(0, s) ** 2
        clave(p, f / FPS, location=(x, y, z + max(h, -.40) + 1e-5 * (f % 2)))
        if q:
            h2 = .5 * g * max(0, s) ** 2 - .5 * g * max(0, s - lento) ** 2
            clave(q, f / FPS, location=(q.location.x, q.location.y, z0 + min(h2, .5) + .006 * math.sin(math.pi * min(1, max(0, s / .16)))))
    ritmo(p, "LINEAR")
    if q:
        ritmo(q, "LINEAR")


def salto(c, p, *ts, alto=.007, dura=.26, base=None):
    """Saltitos en el sitio en cada segundo de `ts`."""
    e = p["entero"]
    x, y, z = e.location
    for f in range(round(c.dura * FPS) + 3):
        s = f / FPS
        h = max([0] + [alto * 4 * u * (1 - u) for u in ((s - t) / dura for t in ts) if 0 < u < 1])
        clave(e, s, location=(x, y, z + h + 1e-5 * (f % 2)))
    ritmo(e, "LINEAR")
    return p


# ── los seis ───────────────────────────────────────────────────────────
ROPA = dict(perplexity="#6E6245", chatgpt="#4A4744", meta="#5C6872", claude=ROJO, manus="#8C6F3C", gemini="#71657A", gente=None)


def chistera(color="#1C1817", banda=ROJO):
    p = padre("chistera")
    fi = una("fieltro" + color, lambda: tela(color, "velour_velvet", .02, .3, "fieltro" + color, .5))
    pega(p, torno("chistera", [(.0096, .0074), (.0170, .0070), (.0186, .0079), (.0190, .0086), (.0184, .0088), (.0165, .0080), (.0112, .0088), (.0106, .0130), (.0106, .0185), (.0118, .0262), (.0114, .0270), (.0100, .0272), (0, .0270)], fi, vueltas=72))
    pega(p, torno("banda", [(.0108, .0092), (.0115, .0093), (.0112, .0132), (.0104, .0133)], una("banda" + banda, lambda: madera(banda, "banda" + banda)), vueltas=72))
    return p


def canotier(paja="#D8C294", banda="#3E342D"):
    p = padre("canotier")
    m = una("paja", lambda: tela(paja, "hessian_380", .03, .8, "paja", .1))
    pega(p, torno("canotier", [(.0096, .0072), (.0196, .0072), (.0202, .0078), (.0196, .0084), (.0116, .0086), (.0112, .0168), (.0104, .0176), (0, .0178)], m, vueltas=72), torno("banda", [(.0114, .0088), (.0121, .0089), (.0118, .0136), (.0110, .0137)], una("banda" + banda, lambda: madera(banda, "banda" + banda)), vueltas=72))
    return p


def boina(color="#4C4353"):
    m = una("boina" + color, lambda: tela(color, mide=.03, nombre="boina" + color))
    return torno("boina", [(0, .0098), (.0012, .0097), (.0013, .0085), (.0080, .0078), (.0140, .0052), (.0158, .0030), (.0150, .0012), (.0122, .0002), (.0116, -.0012), (0, -.0012)], m, (.0014, .0010, .0072), 72, (-8, 11, 0))


def _pechera(k, color, z0=.0185):
    """La camisa que asoma, la pajarita y los botones."""
    p = padre("pechera")
    pega(p, A.pano("camisa", k, lambda t: (-25 * t ** 1.15 - .6, 25 * t ** 1.15 + .6), z0, .0425, una("camisa" + color, lambda: madera(color, "camisa" + color)), alza=.00045, grueso=.0005))
    return p


def _pajarita(k, color):
    p = padre("pajarita", (0, -.0077 * k, .0412 * k))
    m = una("pajarita" + color, lambda: madera(color, "pajarita" + color))
    for s in (-1, 1):
        pega(p, torno("lazo", [(0, 0), (.0010 * k, .0002), (.0026 * k, .0050 * k), (.0022 * k, .0058 * k), (0, .0056 * k)], m, gira=(0, 90 * s, 0), vueltas=24))
    return pega(p, bola("nudo", .0014 * k, m))


def _botones(k, zs, phi=0):
    la = laton()
    r = lambda z: float(np.interp(z, [a for a, _ in A.PERFIL], [b for _, b in A.PERFIL]))
    return [Fi.brilla(bola("boton", .00105 * k, la, (k * (r(z) + .0008) * math.sin(rad(phi)), -k * (r(z) + .0008) * math.cos(rad(phi)), z * k))) for z in zs]


LOGO = .0260  # lo que mide el logo de cada uno


def candidato(q, en=(0, 0, 0), gira=0, alto=.056, sube=.0030):
    """Uno de los seis, sin peana. p["cabeza"] gira, p["entero"] salta y p["tocado"] es lo que lleva en la cabeza. Gemini son dos: p["otro"] es el segundo."""
    if q == "gemini":
        p = padre("gemini", en, gira)
        a, b = [_gemelo(alto * .92, (s * .0112, -.0015 * s, 0), -5 * s) for s in (-1, 1)]
        pega(p, a, b)
        p["uno"], p["otro"], p["cabeza"], p["entero"] = a, b, a["cabeza"], a["entero"]
        return p
    p = figura(q, alto, ROPA[q], en, gira)
    k, cu = p["k"], p["entero"]
    t = padre("tocado")
    if q in ("claude", "chatgpt"):
        rojo_ = q == "claude"
        pega(cu, _pechera(k, "#EADFC8" if rojo_ else "#8B8680"), _pajarita(k, "#1C1817" if rojo_ else "#2A2826"), *(_botones(k, (.0165, .0115, .0065)) if rojo_ else []))
        pega(t, chistera() if rojo_ else chistera("#2E2C2A", "#57534F"))
    elif q == "perplexity":
        a, b = A.gorra(1, "#8A7A55", "#6B5D3F"), A.gorra(1, "#8A7A55", "#6B5D3F")
        b.rotation_euler.z, b.scale = math.pi, (.985,) * 3
        pega(t, a, b), pega(cu, _pajarita(k, "#3B3226"))
        corona(p, A.bigote(k, "#4A3423", .4))
    elif q == "meta":
        pega(t, canotier()), pega(cu, _pechera(k, "#CFC4AC"), _pajarita(k, "#3E342D"))
    elif q == "manus":
        pe = "#2B1C13"
        lado = lambda a: min(a % 360, 360 - a % 360)
        pega(t, casquete("pelo", 1, lambda a: 60 + 44 * _suavon((lado(a) - 36) / 26), lambda a, th: .0011, una("pelo-manus", lambda: madera(pe, "pelo-manus")), surcos=46, onda=.8))
        corona(p, A.gafas(k, una("pasta", lambda: metal("#2A2522", .4, .2, "pasta"))), A.cejas(k, pe, 14, .0007))
        pega(cu, _pechera(k, "#D9CCB0"), _pajarita(k, "#5B2F28"))
    t.scale = (k,) * 3
    corona(p, t)
    if q in ("claude", "chatgpt", "meta"):
        t.rotation_euler = (rad(-5), rad(4), 0)
    p["tocado"] = t
    p["insignia"] = clava(t, q, LOGO, gira, sube)  # su logo encima: se sabe quién es sin leer la placa
    return p


def _gemelo(alto, en, gira):
    p = figura("gemelo", alto, ROPA["gemini"], en, gira)
    k = p["k"]
    pe = "#7A4A2A"
    lado = lambda a: min(a % 360, 360 - a % 360)
    t = padre("tocado")
    pega(t, casquete("pelo", 1, lambda a: 64 + 46 * _suavon((lado(a) - 44) / 24), lambda a, th: .0011, una("pelo-gemelo", lambda: madera(pe, "pelo-gemelo")), surcos=40), boina())
    t.scale = (k,) * 3
    corona(p, t)
    pega(p["entero"], A.pano("babi", k, lambda t: (-34, 34), .006, .034, una("babi", lambda: tela("#D9CCB0", mide=.03, nombre="babi")), alza=.0008))
    p["tocado"] = t
    p["insignia"] = clava(t, "gemini", LOGO * .82, gira)
    return p


# ── el fondo ───────────────────────────────────────────────────────────
def toldo(en=(0, .10, 0), ancho=.62, alto=.26, rayas=22, claro="#CDBB97", oscuro="#5A4336", gira=0, faldon=True):
    """La lona de rayas de la barraca, con sus pliegues, y arriba el faldón de ondas con su barra de latón."""
    p = padre("toldo", en, gira)
    a, b = [una("lona" + x, lambda x=x: tela(x, "rough_linen", .06, .6, "lona" + x, .2)) for x in (claro, oscuro)]
    nu = rayas * 8
    o = rejilla("lona", lambda u, v: ((u - .5) * ancho, .0040 * math.cos(2 * math.pi * u * rayas) + .0015 * math.sin(9 * u + 4 * v), v * alto), nu, 14, a, funde=False, angulo=80)
    o.data.materials.append(b)
    for f in o.data.polygons:
        f.material_index = int((f.index % nu) / 8) % 2
    pega(p, o)
    if faldon:
        w = ancho / rayas * 1.35
        n = int(ancho / w)
        for i in range(n):
            x = (i - (n - 1) / 2) * w
            q = [(w * .5 * math.cos(t), -.020 + w * .42 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 16)] + [(w * .5, 0), (-w * .5, 0)]
            pega(p, recorte("faldon", [q], .0014, b if i % 2 else a, (x, -.0095, alto), (90, 0, 0), r=.0003))
        pega(p, Fi.brilla(barra("barra", (-ancho / 2, -.0105, alto), (ancho / 2, -.0105, alto), .0032, .0032, laton())))
        pega(p, *[bombilla(((i - n / 2) * w, -.0155, alto - .004), .0027) for i in range(n + 1)])
    return p


# ── el tiovivo ─────────────────────────────────────────────────────────
def tiovivo(en=(0, 0, 0), R0=.104):
    """El tiovivo entero: tarima con bombillas, columna, seis varas de latón y el techo de lona de rayas. p["gira"]: lo que da vueltas; los que montan se cuelgan de p["gira"]["sitio0"]… (un padre por vara)."""
    p, g, la = padre("tiovivo", en), padre("gira"), laton()
    a, b = [una("lona" + x, lambda x=x: tela(x, "rough_linen", .06, .6, "lona" + x, .2)) for x in ("#CDBB97", "#5A4336")]
    pega(p, torno("zocalo", [(0, 0), (R0 + .004, 0), (R0 + .006, .002), (R0 + .006, .005), (R0, .008), (R0, .021), (R0 + .003, .0225), (R0 + .003, .025), (0, .025)], nogal(), vueltas=128))
    pega(p, Fi.brilla(torno("aro", [(R0 + .001, .0205), (R0 + .0045, .0208), (R0 + .0050, .0225), (R0 + .0045, .0244), (R0 + .001, .0246)], la, vueltas=128)))
    pega(p, *[bombilla((math.sin(q) * (R0 + .0012), -math.cos(q) * (R0 + .0012), .0145), .0025) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    pega(g, torno("suelo", [(0, .025), (R0 - .003, .025), (R0 - .003, .0275), (0, .0275)], haya(), vueltas=128))
    pega(g, torno("columna", [(.022, .0275), (.024, .029), (.022, .034), (.0165, .040), (.0150, .060), (.0165, .078), (.0150, .098), (.0165, .124), (.022, .132), (.026, .140), (0, .140)], roble(), vueltas=64))
    pega(g, *[Fi.brilla(torno("anillo", [(.0150, z - .002), (.0182, z - .0012), (.0186, z), (.0182, z + .0012), (.0150, z + .002)], la, vueltas=64)) for z in (.060, .098)])
    n, RT, z0 = 24, R0 + .010, .146
    q = rejilla("techo", lambda u, v: tuple([(RT * (1 - v) ** .86 + .004) * (1 + .010 * math.cos(2 * math.pi * u * n)) * t for t in (math.cos(2 * math.pi * u), math.sin(2 * math.pi * u))]) + (z0 + .052 * v ** 1.25,), n * 8, 14, a, cerrada=True, funde=False, angulo=70)
    q.data.materials.append(b)
    for f in q.data.polygons:
        f.material_index = (f.index % (n * 8) // 8) % 2
    pega(g, q, torno("techo-dentro", [(RT - .001, z0 - .001), (0, z0 + .012)], una("sombra-techo", lambda: liso("#3A2B22", .9, nombre="sombra-techo")), vueltas=96))
    w = 2 * math.pi * RT / n
    for i in range(n):
        t = 2 * math.pi * (i + .5) / n
        c = [(w * .5 * math.cos(k), -.009 + w * .46 * math.sin(k)) for k in np.linspace(math.pi, 2 * math.pi, 14)] + [(w * .5, .001), (-w * .5, .001)]
        pega(g, recorte("onda", [c], .0012, b if i % 2 else a, (RT * math.cos(t), RT * math.sin(t), z0), (90, 0, math.degrees(t) + 90), r=.0002))
        k = 2 * math.pi * i / n
        pega(g, bombilla((math.cos(k) * (RT + .0022), math.sin(k) * (RT + .0022), z0 - .001), .0025))
    pega(g, Fi.brilla(torno("aro-techo", [(RT - .001, z0 - .0012), (RT + .0016, z0 - .0010), (RT + .0016, z0 + .0016), (RT - .001, z0 + .0018)], la, vueltas=128)))
    pega(g, Fi.brilla(torno("remate", [(.0046, z0 + .050), (.0060, z0 + .052), (.0030, z0 + .056), (.0022, z0 + .062), (0, z0 + .062)], la, vueltas=40)), bola("bola-remate", .0058, una("v113-pomo", lambda: liso("#C8141C", .16, barniz=.8, nombre="v113-pomo")), (0, 0, z0 + .067)))
    for i in range(6):
        t = rad(60 * i)
        x, y = .072 * math.sin(t), -.072 * math.cos(t)
        s = padre("sitio", (x, y, .036), 60 * i)
        pega(g, Fi.brilla(barra("vara", (x * .985, y * .985, .0275), (x * .985, y * .985, z0 + .004), .0017, .0017, la)))
        pega(s, torno("taza", [(0, 0), (.0100, 0), (.0135, .0030), (.0158, .0090), (.0164, .0150), (.0152, .0154), (.0144, .0095), (0, .0075)], roble() if i % 2 else nogal(), vueltas=64), Fi.brilla(torno("filo", [(.0150, .0142), (.0168, .0146), (.0170, .0156), (.0160, .0162), (.0148, .0156)], la, vueltas=64)))
        pega(g, s)
        g[f"sitio{i}"] = s
    pega(p, g)
    p["gira"] = g
    return p


# ── cosas de la barraca ────────────────────────────────────────────────
def papelera(en=(0, 0, 0), alto=.074, r0=.031, r1=.043):
    """Una papelera de rejilla de latón, con unos papeles arrugados dentro."""
    p, la = padre("papelera", en), laton()
    n = 30
    q = [[(math.cos(t + d * .55 * v) * (r0 + (r1 - r0) * v), math.sin(t + d * .55 * v) * (r0 + (r1 - r0) * v), .002 + (alto - .002) * v) for v in np.linspace(0, 1, 12)] for t in np.linspace(0, 2 * math.pi, n, endpoint=False) for d in (-1, 1)]
    pega(p, Fi.brilla(alambre("rejilla", q, .00055, la, lados=2)))
    for r, z, g in ((r0, .0020, .0018), (r1, alto, .0022), (r0 + (r1 - r0) * .5, alto * .5, .0010)):
        pega(p, Fi.brilla(alambre("aro", [[(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]], g, la, cerrada=True)))
    pega(p, torno("culo", [(0, .0008), (r0, .0008), (r0, .002), (0, .002)], la))
    return p


def arrugado(r=.011, en=(0, 0, 0), semilla=1):
    """Una bola de papel arrugado."""
    from mathutils import noise
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=4, radius=1)
    for v in b.verts:
        q = v.co * 1.7 + Vector((semilla * 3.1, 0, 0))
        d = noise.cell_vector(q * 1.1)
        v.co = v.co * r * (.80 + .34 * abs(noise.noise(q * 1.3)) + .10 * d.x)
    me = D.meshes.new("arrugado")
    b.to_mesh(me)
    return obj("arrugado", me, una("papel-arrugado", lambda: papel("#E4D9C2", "papel-arrugado")), en)


def lupa(r=.0250):
    """La lupa: el aro de latón, el cristal que aumenta de verdad y el mango de nogal. Mira a −y; el origen es el centro del cristal y el mango baja hacia la derecha."""
    p, la = padre("lupa"), laton()
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=6, radius=1)
    for v in b.verts:
        v.co = v.co.x * r, v.co.y * .0042, v.co.z * r
    me = D.meshes.new("cristal")
    b.to_mesh(me)
    c = suaviza(obj("cristal", me, una("lente", lambda: cristal("#FFFFFF", 0, 1.5, "lente"))), 80)
    aro = torno("aro", [(r - .0008, -.0034), (r + .0022, -.0038), (r + .0034, -.0020), (r + .0034, .0020), (r + .0022, .0038), (r - .0008, .0034), (r - .0008, -.0034)], la, vueltas=96, gira=(90, 0, 0))
    d = Vector((math.cos(rad(-42)), 0, math.sin(rad(-42))))
    pega(p, c, Fi.brilla(aro), Fi.brilla(barra("cuello", d * (r + .002), d * (r + .016), .0030, .0036, la)), barra("mango", d * (r + .015), d * (r + .108), .0046, .0062, nogal(), .002))
    p["mango"] = tuple(d * (r + .080))
    return p


def taburete(en=(0, 0, 0), gira=0, alto=.021):
    p, m = padre("taburete", en, gira), roble()
    pega(p, torno("asiento", [(0, alto - .0036), (.0100, alto - .0036), (.0112, alto - .0026), (.0112, alto - .0010), (.0104, alto), (0, alto - .0004)], m, vueltas=48))
    for a in (30, 150, 270):
        c, s = math.cos(rad(a)), math.sin(rad(a))
        pega(p, barra("pata", (.0105 * c, .0105 * s, 0), (.0066 * c, .0066 * s, alto - .003), .0013, .0017, m))
    return p


def agente(en=(0, 0, 0), gira=0, alto=.040, caja_=False):
    """Uno de los agentes de Claude: haya sin pintar, casco de latón con su bolita roja y banda roja."""
    p = figura("agente", alto, None, en, gira)
    k = p["k"]
    t = padre("tocado")
    pega(t, Fi.brilla(torno("casco", [(.0134 * math.sin(rad(a)), .0138 * math.cos(rad(a))) for a in np.linspace(0, 78, 16)] + [(.0146, .0024), (.0146, .0014), (.0128, .0014)], laton(), vueltas=56)), bola("bolita", .0030, rojo(), (0, 0, .0158)))
    t.scale = (k,) * 3
    corona(p, t)
    pega(p["entero"], A.tira("banda", k, [(-62, .012), (-20, .026), (24, .0375), (60, .0415)], .0046, rojo(), alza=.0006))
    if caja_:
        q = caja("carga", (.022, .018, .015), roble(), (0, 0, .0760 * k), r=.0008)
        pega(p["entero"], q, *[caja("fleje", (.0024, .0184, .0153), nogal(), (x, 0, .0760 * k - .0001), r=.0002) for x in (-.006, .006)])
    p["tocado"] = t
    return p


def cajita(en=(0, 0, 0), gira=0):
    p = padre("cajita", en, gira)
    return pega(p, caja("carga", (.022, .018, .015), roble(), r=.0008), *[caja("fleje", (.0024, .0184, .0153), nogal(), (x, 0, -.0001), r=.0002) for x in (-.006, .006)])


def tumbona(en=(0, 0, 0), gira=0):
    """Una hamaca de playa de madera, con su lona de rayas. p["lona"] es el camino de la tela (y, z)."""
    p, m = padre("tumbona", en, gira), roble()
    for s in (-1, 1):
        x = s * .0165
        pega(p, barra("larguero", (x, .030, .052), (x, -.030, .002), .0017, .0017, m), barra("pata", (x * .88, -.026, .022), (x * .88, .026, .001), .0016, .0016, m))
    pega(p, *[barra("travesano", (-.0175, y, z), (.0175, y, z), .0016, .0016, m) for y, z in ((.030, .052), (-.026, .0225), (.025, .002), (-.030, .003))])
    c = suave([(.030, .0525), (.016, .030), (.002, .0155), (-.012, .0140), (-.026, .0225)], 41)
    a, b = [una("lona" + x, lambda x=x: tela(x, "rough_linen", .03, .6, "lona" + x, .2)) for x in ("#CDBB97", "#5A4336")]
    q = rejilla("lona", lambda u, v: ((u - .5) * .030, c[round(v * 40)][0], c[round(v * 40)][1]), 24, 40, a, grueso=.0005, funde=False, angulo=80)
    q.data.materials.append(b)
    for f in q.data.polygons:
        f.material_index = (f.index % 24 // 4) % 2
    return pega(p, q)
