"""El taller de los trabajadores de cuerda: muñecos de madera con abrigo verde, brazos, piernas y una llave de latón en la espalda, y el jefe (tú), de camisa clara y sin llave.

  figura(quien, en, gira, alto)   "obrero" (verde, gorra y llave) o "jefe". Mira a −y. p["entero"], p["cabeza"], p["hombroi"], p["hombrod"], p["piernai"], p["piernad"], p["llave"]
  brazo, cabeza, tronco, cuerda, marcha, sentado   lo que hace: todo fotograma a fotograma, y con temblor (lo que se para de golpe sale negro)
  noche(...)                      la mesa de nogal, de noche: la lámpara a un lado y, desenfocado detrás, el estante del taller
  reloj_gigante, relojitos, boton, caja_sorpresa, microfono, telefono, lupa, sello, tobogan, bandeja, bocadillo   lo demás

A tamaño real, en metros. El único color vivo es el VERDE.
"""
import math
import random
from pathlib import Path

import numpy as np
from taller import *
from piezas import atrezzo as A, fichas as Fi, v100_gente as V1
from piezas.automata import llave as _llave
from piezas.laton import alambre, funde, laton, _con_luz, _una
from piezas.mesa import mesa_nogal, ventana
from piezas.munecos import madera, padre, pega
from piezas.vbot_automata import _blando, _va, bota, destellos, mueve, muelle

VERDE, CREMA, CAMISA = "#12904A", "#EDE4D0", "#DCCFB6"
rad = math.radians
ZC, RC = .0555, .0124


def pintada(c, barniz=.45):
    def hace(nombre):
        m = madera(c, nombre)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value, b.inputs["Roughness"].default_value = barniz, .14, .40
        return m
    return _una("pintada" + c, hace)


haya = lambda: _una("haya-cuerda", lambda nombre: madera(None, nombre))
nogal = lambda: _una("nogal-claro", lambda nombre: madera("#8A5531", nombre))
oscuro = lambda: _una("nogal-hondo", lambda nombre: madera("#4A2C1B", nombre))
tinta = lambda c="#17120E": _una("tinta" + c, liso, c, .25, barniz=.6)


# ── los muñecos ────────────────────────────────────────────────────────
def _malla(nombre, hace):
    """La malla `nombre`, hecha una vez por escena: la comparten todos los muñecos."""
    return D.meshes.get(nombre) or funde(nombre, hace(), 40)


def _ojos():
    q = []
    for s in (-1, 1):
        a = rad(21) * s
        q.append(torno("ojo", [(0, 0), (.00150, .0001), (.00125, .0007), (0, .0010)], tinta(), (RC * math.sin(a), -RC * math.cos(a) * .99, .0564), 20, (90, 0, math.degrees(a))))
        b = rad(37) * s
        q.append(torno("mejilla", [(0, 0), (.0019, .0001), (.0017, .00025), (0, .0003)], _una("mejilla", liso, "#C8795C", .55), (RC * math.sin(b), -RC * math.cos(b) * .985, .0528), 20, (90, 0, math.degrees(b))))
    q.append(A.bola("nariz", .0018, _una("nariz", lambda nombre: madera("#C98A5E", nombre)), (0, -RC * 1.03, .0548)))
    q.append(alambre("boca", [(.0034 * math.sin(t), -math.sqrt(max(0, RC ** 2 - (.0034 * math.sin(t)) ** 2 - .0058 ** 2)) - .0001, .0511 - .0011 * math.cos(t)) for t in np.linspace(-1.2, 1.2, 12)], .00032, tinta()))
    return q


def _cabeza():
    c = torno("cara", [(RC * math.sin(a), ZC - RC * 1.04 * math.cos(a)) for a in np.linspace(0, math.pi, 34)], haya())
    return [c, torno("cuello", [(.0052, .0425), (.0052, .0455)], haya()), *_ojos()]


def _gorra():
    v, n = pintada(VERDE), oscuro()
    m = [(-math.cos(t) * .0118, -math.sin(t) * .0118) for t in np.linspace(.35, math.pi - .35, 24)]
    f = [(math.cos(t) * .0150, -math.sin(t) * .0190) for t in np.linspace(.30, math.pi - .30, 24)]
    return [torno("copa", [(.0100, .0600), (.0127, .0600), (.0131, .0607), (.0131, .0632), (.0128, .0636), (.0142, .0672), (.0141, .0690), (.0128, .0702), (0, .0709)], v, gira=(-7, 0, 0), en=(0, -.0070, .0005)),
            torno("cinta", [(.0130, .0608), (.0134, .0610), (.0134, .0630), (.0130, .0632)], n, gira=(-7, 0, 0), en=(0, -.0070, .0005)),
            recorte("visera", [f + m], .0011, n, (0, -.0005, .0606), (9, 0, 0), .0003),
            A.bola("chapa", .0017, laton(), (0, -.0142, .0650), .8)]


def _pelo():
    q = V1._tocado("corto", 1, "#3A241A")
    for o in q:
        o.location.z += ZC
    return q


def _cuerpo(ropa, obrero):
    p = [(0, .0150), (.0120, .0150), (.0131, .0158), (.0133, .0180), (.0126, .026), (.0114, .034), (.0100, .0395), (.0076, .0428), (.0054, .0440), (0, .0440)]
    q = [torno("tronco", p, pintada(ropa))]
    if obrero:
        q += [torno("cinturon", [(.0128, .0196), (.0136, .0198), (.0135, .0222), (.0127, .0224)], oscuro()), caja("hebilla", (.0046, .0010, .0036), laton(), (0, -.0136, .0191), r=.0004)]
        q += [A.bola("boton", .0012, laton(), (0, -y, z), .8) for y, z in ((.0122, .0275), (.0113, .0335))]
    else:
        q += [torno("cinturilla", [(.0100, .0149), (.0133, .0149), (.0135, .0158), (.0135, .0186), (.0130, .0190)], pintada("#3C4047"))]
        q += [A.bola("boton", .0008, _una("nacar", liso, "#F4EEE0", .3), (0, -y, z), .8) for y, z in ((.0126, .0235), (.0120, .0290), (.0111, .0345))]
        for s in (-1, 1):
            q.append(recorte("cuello-camisa", [[(0, 0), (s * .0062, .0016), (s * .0050, -.0034)][::s]], .0009, pintada(CAMISA), (0, -.0086, .0415), (66, 0, 0), .0002))
    return q


def _pierna(ropa):
    s = A.bola("zapato", .0058, oscuro(), (0, -.0024, -.0150), .62)
    s.scale.y *= 1.42
    return [torno("pata", [(0, .003), (.0046, .002), (.0047, -.010), (.0044, -.0148), (0, -.0148)], pintada(ropa)), s]


def _manga(ropa):
    return [torno("manga", [(0, .0036), (.0026, .0030), (.0040, .0008), (.0038, -.008), (.0041, -.0142), (.0036, -.0150), (0, -.0150)], pintada(ropa)), A.bola("mano", .0039, haya(), (0, 0, -.0176))]


def _llave_malla():
    if D.meshes.get("llave-111"):
        return D.meshes["llave-111"]
    p = _llave(alto=.040)
    o = p.children[0]
    me = o.data
    me.name = "llave-111"
    D.objects.remove(o)
    D.objects.remove(p)
    return me


def figura(quien="obrero", en=(0, 0, 0), gira=0, alto=.066, con=("gorra", "llave")):
    """Uno de cuerda (verde, con su gorra y su llave) o el jefe (camisa clara, sin llave)."""
    ob = quien == "obrero"
    ropa, pant = (VERDE, "#5A4632") if ob else (CAMISA, "#3C4047")
    p, e, h = padre(quien, en, gira), padre("entero"), padre("cabeza", (0, 0, .0440))
    k = alto / .069
    p.scale = (k,) * 3
    cab = obj("cabeza-m", _malla("m-cabeza", _cabeza), en=(0, 0, -.0440))
    toca = None
    if not ob or "gorra" in con:
        toca = obj("tocado", _malla("m-gorra", _gorra) if ob else _malla("m-pelo", _pelo), en=(0, 0, -.0440))
        pega(h, toca)
    pega(h, cab)
    pega(e, obj("cuerpo-m", _malla("m-cuerpo-" + quien, lambda: _cuerpo(ropa, ob))), h)
    for s, l in ((-1, "i"), (1, "d")):
        b, z = padre("hombro" + l, (s * .0122, 0, .0372)), padre("pierna" + l, (s * .0060, 0, .0186))
        pega(b, obj("brazo-m", _malla("m-brazo-" + quien, lambda: _manga(ropa))))
        pega(z, obj("pierna-m", _malla("m-pierna-" + quien, lambda: _pierna(pant))))
        b.rotation_euler = (rad(-8), rad(-s * 14), 0)
        pega(e, b), pega(p, z)
        p["hombro" + l], p["pierna" + l] = b, z
    if ob and "llave" in con:
        q = padre("llave", (0, .0115, .0300))
        o = obj("llave-m", _llave_malla())
        pega(q, o), pega(e, q)
        p["llave"] = q
    pega(p, e)
    p["entero"], p["cabeza"], p["tocado"], p["k"] = e, h, toca, k
    return p


# ── lo que hacen ───────────────────────────────────────────────────────
def brazo(p, c, lado, q):
    """`q`: claves (segundo, alza, abre) o función(t) → (alza, abre). alza 0 colgando, 90 al frente, 170 arriba; abre: hacia fuera."""
    s = -1 if lado == "i" else 1
    f = q if callable(q) else (lambda t: _va([(k[0], k[1:3], *k[3:]) for k in q], t))

    def g(t):
        a, b = f(t)[:2]
        return -a, -s * b * math.cos(rad(a)), s * b * abs(math.sin(rad(a)))  # abre siempre hacia fuera, esté el brazo abajo, al frente o arriba
    return mueve(p["hombro" + lado], c, None, g)


def cabeza(p, c, q):
    """claves (segundo, abajo, a la derecha de cámara, ladea) o función."""
    f = q if callable(q) else (lambda t: _va([(k[0], k[1:4], *k[4:]) for k in q], t))
    return mueve(p["cabeza"], c, None, lambda t: (f(t)[0], f(t)[2], f(t)[1]))


def cuerda(p, c, v=300, desde=0.0, a0=20):
    """La llave da vueltas a `v` grados por segundo (o las que diga una función de t)."""
    return mueve(p["llave"], c, None, (lambda t: (0, a0 + v(t), 0)) if callable(v) else (lambda t: (0, a0 + v * max(0, t - desde), 0)))


def marcha(p, c, en, gira=0, frec=2.3, fase=0.0, cuanto=1.0, brazos=True, da=30):
    """Anda por `en`(t) con las piernas y los brazos de un juguete de cuerda. `cuanto`: número o función de t (0 quieto)."""
    q = cuanto if callable(cuanto) else (lambda t: cuanto)
    w = lambda t: 2 * math.pi * frec * t / 2 + fase
    g = gira if callable(gira) else (lambda t: gira)
    mueve(p, c, lambda t: np.array(en(t), float) + (0, 0, .0022 * abs(math.sin(w(t))) * q(t)), lambda t: (0, 0, g(t)))
    mueve(p["entero"], c, None, lambda t: (3 * q(t), 5.0 * math.sin(w(t)) * q(t), 5 * math.cos(w(t)) * q(t)))
    for s, l in ((-1, "i"), (1, "d")):
        mueve(p["pierna" + l], c, None, lambda t, s=s: (s * da * math.sin(w(t)) * q(t), 0, 0))
        if brazos:
            brazo(p, c, l, lambda t, s=s: (8 + s * 34 * math.sin(w(t)) * q(t), 12))
    return p


def sentado(p, c, balancea=0.0, abre=6):
    """Las piernas al frente. El asiento queda a la altura de la cadera menos 5 mm (por su escala)."""
    for s, l in ((-1, "i"), (1, "d")):
        mueve(p["pierna" + l], c, None, lambda t, s=s: (-84 + balancea * math.sin(5 * t + s), 0, s * abre))
    return p


# ── la mesa, de noche ──────────────────────────────────────────────────
def noche(hacia=(0, 0, .04), luz=1.25, lado=-1, gira=5, estante=.52, semilla=2, x0=0.0, fuerza=1.0, brillo=1.0, luna=None, corre_=0.0, **k):
    """La mesa de nogal con la lámpara a un lado y el estante del taller detrás, fuera de foco: juguetes a medio hacer y dos farolillos. Con `luna` (x), en vez del estante, una ventana a oscuras."""
    x, y, _ = hacia
    mesa_nogal(hacia, luz=luz, lado=lado, gira=gira, halo=1.5, **k)
    destellos((hacia[0], y, max(.05, hacia[2])), fuerza, lado)
    if luna is not None:  # en vez del estante, la ventana del taller: es de noche
        ventana((x + luna, y + 1.0, -.24), .46, .46, (2, 2), .55, color="#4A6684", marco="#3A281B")
        foco((x + luna, y + .9, .20), (x, y, .05), .9, .30, 8200, nombre="luna").visible_glossy = False
        estante = None
    if estante:
        r, ye = random.Random(semilla), y + estante
        ma = [_una("fondo" + q, lambda nombre, q=q: madera(q, nombre)) for q in ("#6B4A30", "#8C7355", "#4E5347", "#7A4F38")]
        caja("balda", (3.2, .07, .012), oscuro(), (x, ye, .060), r=.001)
        caja("trasera", (3.2, .008, .17), oscuro(), (x, ye + .04, 0), r=.001)
        for i in range(17):
            u, m, z = x + corre_ - .40 + .05 * i + r.uniform(-.008, .008), ma[i % 4], (0, .072)[i % 2]
            h = r.uniform(.030, .046)
            if i % 3:
                torno("juguete", [(0, 0), (.012, 0), (.013, h * .1), (.009, h * .55), (.005, h * .6), (.010, h * .72), (.010, h * .88), (0, h)], m, (u, ye - .01, z), 24)
            else:
                caja("taco", (.026, .026, h * .8), m, (u, ye - .01, z), (0, 0, r.uniform(0, 80)))
        for u, w in ((x0 - .20, .9), (x0 + .24, .6)):  # dos farolillos: las manchas cálidas del fondo
            o = A.bola("farol", .012, _una("farolillo", lambda nombre: A.brilla("#FFB566", 9, nombre)), (x + u, ye - .035, .090))
            o.visible_shadow = False
            foco((x + u, ye - .06, .10), (x + u, ye + .03, .05), .22 * w * brillo, .03, 2700, nombre="farolillo")
    return k


def cara(en=(0, 0, .06), w=.5, lado=-1):
    """Una luz pequeña de frente, para que las caras no se queden a oscuras."""
    x, y, z = en
    return foco((x + lado * .12, y - .34, z + .12), en, w, .07, 4600, nombre="cara")


# ── las cosas ──────────────────────────────────────────────────────────
RR, RE = .0095, .0050  # radio y grueso de un relojito


def malla_reloj():
    """Un relojito de latón con esfera por las dos caras: a medio centímetro de cámara o a medio metro, es un reloj."""
    def hace():
        l, e, t = laton(), _una("esfera", liso, "#F6EEDB", .35, barniz=.4), tinta()
        q = [torno("caja-reloj", [(RR * .84, -RE / 2), (RR * .90, -RE / 2 - .0004), (RR * .98, -RE / 2), (RR, -RE * .2), (RR, RE * .2), (RR * .98, RE / 2), (RR * .90, RE / 2 + .0004), (RR * .84, RE / 2)], l, vueltas=36),
             torno("corona", [(0, 0), (.0012, 0), (.0012, .0022), (0, .0024)], l, (0, RR * .97, 0), 12, (-90, 0, 0))]
        for s in (-1, 1):
            z = s * (RE / 2 - .0004)
            q.append(torno("esfera", [(0, z), (RR * .86, z)], e, vueltas=36))
            for i in range(12):
                a, g = math.pi * i / 6, .0009 if i % 3 == 0 else .0005
                q.append(caja("hora", (g, .0017, .0003), t, (RR * .70 * math.sin(a), RR * .70 * math.cos(a), z + s * .0002 - .00015), (0, 0, -math.degrees(a)), r=0))
            for a, u, g in ((52, .0040, .0012), (-28, .0060, .0009)):
                b = rad(a)
                q.append(caja("aguja", (g, u, .0004), t, (u / 2 * math.sin(b), u / 2 * math.cos(b), z + s * .0005 - .0002), (0, 0, -a), r=0))
            q.append(torno("eje", [(0, z + s * .0009), (.0010, z + s * .0006), (.0010, z)], l, vueltas=12))
        return q
    return _malla("m-relojito", hace)


ZN, HB = .161, .137  # la cintura del reloj de arena gigante, y lo que hay de ella a cada tapa


def radio(z):
    t = min(1, abs(z - ZN) / HB)
    return .0128 + .0655 * (1 - (1 - t) ** 2.3) ** .85 * (1 - .24 * max(0, (t - .80) / .20) ** 2)


def reloj_gigante():
    """Un reloj de arena de 32 cm, de nogal y latón, con el cristal limpio. El suelo de dentro está a z = .030."""
    m, l = nogal(), laton("laton", .6)
    p = padre("reloj-gigante")
    tapa = [(0, 0), (.0860, 0), (.0890, .0020), (.0895, .0060), (.0870, .0085), (.0835, .0100), (.0850, .0125), (.0850, .0165), (.0800, .0190), (.0700, .0205), (.0690, .0240), (0, .0240)]
    pega(p, torno("tapa", tapa, m, vueltas=128), torno("tapa", [(r, .322 - z) for r, z in tapa], m, vueltas=128))
    for z in (.0150, .322 - .0150):
        pega(p, torno("aro", [(.0846, z - .0016), (.0862, z - .0012), (.0862, z + .0012), (.0846, z + .0016)], l, vueltas=128))
    for g in (90, 211, 329):
        q = [(.0050, .016), (.0062, .020), (.0062, .028), (.0036, .034), (.0032, .046), (.0044, .080), (.0052, .110), (.0040, .140), (.0062, .150), (.0070, .161)]
        q += [(r, .322 - z) for r, z in q[-2::-1]]
        x, y = .0790 * math.cos(rad(g)), .0790 * math.sin(rad(g))
        pega(p, torno("columna", q, m, (x, y, 0), 36), torno("anilla", [(.0070, .156), (.0078, .158), (.0078, .164), (.0070, .166)], l, (x, y, 0), 36))
    zs = np.linspace(ZN - HB, ZN + HB, 90)
    pega(p, torno("cristal", [(radio(z), z) for z in zs], cristal_fino("#F3FAF7", filo=.17), vueltas=128))
    for a, b in ((ZN - HB, 1), (ZN + HB, -1)):
        r = radio(a) + .0006
        pega(p, torno("collar", [(r, a), (r + .0028, a), (r + .0028, a + b * .0075), (r, a + b * .0085)], l, vueltas=128))
    pega(p, torno("fondo", [(0, .0300), (radio(.030) - .0008, .0300)], m), torno("gola", [(.0136, ZN - .0036), (.0152, ZN - .003), (.0152, ZN + .003), (.0136, ZN + .0036)], l, vueltas=64))
    return p


def relojitos(c, jefe, sitio, dato, lento=.42, k=1.0):
    """Los relojes que caen por la cintura en vez de la arena, simulados de verdad una vez y guardados en `dato`. `jefe(t)`: cuánto se ha hundido en el segundo t. Devuelve los tres montones."""
    F0 = 46  # lo que se deja caer antes de empezar
    F = F0 + math.ceil(c.dura * FPS * lento) + 4
    nB, nA = 135, 170
    caen = 3
    nC = caen * (F - F0 + 12)
    f = Path(dato)
    if f.exists() and np.load(f)["P"].shape[0] >= F and np.load(f)["P"].shape[1] == nB + nA + nC:
        z = np.load(f)
        P, Q = z["P"][:F].astype(float), z["Q"][:F].astype(float)
    else:
        g, P0, su = np.random.default_rng(7), [], []
        por = 14
        for i in range(nB):  # el montón de abajo
            a, r = 2.39996 * i, .056 * math.sqrt((i % por + .5) / por)
            P0.append((r * math.cos(a), r * math.sin(a), .042 + .0085 * (i // por)))
        for i in range(nA):  # el de arriba, sobre un tapón
            j = i // por
            z = ZN + .040 + .0085 * j
            a, r = 2.39996 * i, (radio(min(z, ZN + HB * .9)) - .014) * math.sqrt((i % por + .5) / por)
            P0.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(nC):  # el chorro
            P0.append((*g.uniform(-.0036, .0036, 2), ZN - .010 + .011 * (i % caen)))
        su = np.r_[np.ones(nB + nA), F0 - 12 + np.arange(nC) // caen + 1]
        P0, Q0 = np.array(P0), Fi._quat([("x", g.uniform(0, 6.28, len(P0))), ("y", g.uniform(0, 6.28, len(P0)))])
        n = 40

        def tubo(zs, cierra, tapa=None):
            v = [(rr * math.cos(2 * math.pi * k / n), rr * math.sin(2 * math.pi * k / n), z) for z in zs for rr in (max(.002, radio(z) - .0014),) for k in range(n)]
            cs = [(j * n + (k + 1) % n, j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n) for j in range(len(zs) - 1) for k in range(n)]
            return v, cs, None
        plato_ = Fi.suelo(.0300, .08)
        tapon = ([(x, y, z) for z in (ZN - .004, ZN + .010) for x, y in ((-.02, -.02), (.02, -.02), (.02, .02), (-.02, .02))], Fi.suelo()[1], None, "CONVEX_HULL")
        x, y, k_ = *sitio, k
        cu = [(r * math.cos(2 * math.pi * k / 16) + 0, r * math.sin(2 * math.pi * k / 16), z) for r, z in ((.0135 * k_, -.02), (.0135 * k_, .040 * k_), (.0125 * k_, .052 * k_), (.007 * k_, .065 * k_)) for k in range(16)]
        cs = [(j * 16 + k, j * 16 + (k + 1) % 16, (j + 1) * 16 + (k + 1) % 16, (j + 1) * 16 + k) for j in range(3) for k in range(16)] + [tuple(range(48, 64)), tuple(range(15, -1, -1))]
        yo = (cu, cs, lambda q: ((x, y, .030 - jefe(max(0, (q - F0)) / FPS / lento)), (0, 0, 0)), "CONVEX_HULL")
        grupos = ([{0}] * nB + [{1}] * nA + [{0}] * nC, [{0}, {1}, {0}, {1}, {0}])
        zs = np.linspace(ZN - HB, ZN - .018, 40)
        zt = np.linspace(ZN + .001, ZN + HB, 40)
        r0, e0 = Fi.R, Fi.E
        Fi.R, Fi.E = RR, RE + .0008
        try:
            P, Q = Fi.simula(P0, Q0, [tubo(zs, 0), tubo(zt, 0), plato_, tapon, yo], F, sub=8, suelta=su, v0=.99, grupos=grupos, roce=.35, bote=.18, vueltas=10)
        finally:
            Fi.R, Fi.E = r0, e0
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, P=P.astype("f"), Q=Q.astype("f"))
    P, Q = P.copy(), Q.copy()
    # hasta que le toca salir por la cintura, cada uno espera dentro del montón de arriba
    for i in range(nC):
        k = F0 - 12 + i // caen
        P[:max(0, k - 1), nB + nA + i], Q[:max(0, k - 1), nB + nA + i] = P[max(0, k - 1), nB + nA + i], Q[max(0, k - 1), nB + nA + i]
    # el montón de arriba se vacía: baja hacia la cintura sin salirse del cristal
    U = P[F0, nB:nB + nA].copy()
    r0, a0 = np.hypot(U[:, 0], U[:, 1]), np.arctan2(U[:, 1], U[:, 0])
    g = np.random.default_rng(3)
    for q in range(F0, F):
        s = (q - F0) / (F - F0)
        z = U[:, 2] - .021 * s * (1.35 - .7 * r0 / .07)
        z = np.maximum(z, ZN + .004)
        tope = np.array([radio(v) for v in z]) - .0105
        ant = np.array([radio(v) for v in U[:, 2]]) - .0105
        r = np.minimum(r0 * np.clip(tope, .001, 1) / np.maximum(ant, .001), np.maximum(tope, .001))
        P[q, nB:nB + nA] = np.c_[r * np.cos(a0), r * np.sin(a0), z]
        Q[q, nB:nB + nA] = Q[F0, nB:nB + nA]
    o = Fi.monton("relojitos", P[F0:], Q[F0:])
    molde = D.objects.new("molde-relojito", malla_reloj())
    for n_ in o.modifiers["fichas"].node_group.nodes:
        if n_.bl_idname == "GeometryNodeObjectInfo":
            n_.inputs["Object"].default_value = molde
    Fi.corre(o, 0, velocidad=lento)
    return o


def boton(en=(0, 0, 0), r=.0165):
    """Un botón gordo de madera verde en su zócalo de nogal con aro de latón. p["pulsa"] baja 5 mm."""
    p, k, l = padre("boton", en), r / .0165, laton("laton", .6)
    pega(p, torno("zocalo", [(0, 0), (.0190 * k, 0), (.0196 * k, .001), (.0192 * k, .0056), (.0180 * k, .0066), (.0150 * k, .0066), (.0150 * k, .002)], oscuro()), torno("aro", [(.0150 * k, .0060), (.0152 * k, .0076), (.0172 * k, .0076), (.0176 * k, .0064)], l))
    u = padre("pulsa")
    a = np.linspace(0, math.pi / 2, 12)
    pega(u, torno("seta", [(.0146 * k, .001)] + [(.0110 * k + .0036 * k * math.cos(t), .0110 + .0034 * math.sin(t)) for t in a] + [(.006 * k, .0149), (0, .0151)], pintada(VERDE, .8)))
    p["pulsa"] = u
    return pega(p, u)


def pulsa(b, c, *ts, hondo=.0052, suelta=.16):
    def f(t):
        z = 0
        for q in ts:
            if t > q - .03:
                z = max(z, _blando((t - q + .03) / .05) * (1 - _blando((t - q - suelta) / .14)))
        return (0, 0, -hondo * z)
    return mueve(b["pulsa"], c, f)


def caja_sorpresa(en=(0, 0, 0), lado=.036, alto=.034, gira=0):
    """Una caja de madera sin fondo con la tapa a bisagra detrás: p["tapa"] abre girando x."""
    p, g, m = padre("caja-sorpresa", en, gira), .0024, nogal()
    for x, y, w, f in ((0, -1, lado, g), (0, 1, lado, g), (-1, 0, g, lado - 2 * g), (1, 0, g, lado - 2 * g)):
        pega(p, caja("lado", (w, f, alto), m, (x * (lado - g) / 2, y * (lado - g) / 2, 0), r=.0005))
    l = laton()
    for s in (-1, 1):
        for y in (-1,):
            pega(p, caja("cantonera", (.0050, .0008, .0050), l, (s * (lado / 2 - .0026), y * (lado / 2 + .0002), .0006), r=.0002), caja("cantonera", (.0050, .0008, .0050), l, (s * (lado / 2 - .0026), y * (lado / 2 + .0002), alto - .0058), r=.0002))
    t = padre("tapa", (0, lado / 2, alto))
    pega(t, caja("tapa-m", (lado + .002, lado + .002, .0030), m, (0, -lado / 2, 0), r=.0007), A.bola("tirador", .0022, l, (0, -lado - .001, .0015)))
    p["tapa"] = t
    return pega(p, t)


def microfono(en=(0, 0, 0), gira=0, alto=.098):
    """Un micro de los antiguos: peana de nogal, caña de latón y cápsula de rejilla. p["piloto"]: la luz verde, que se enciende con piloto()."""
    p, k, l = padre("microfono", en, gira), alto / .098, laton("laton", .6)
    n = oscuro()
    pega(p, torno("peana", [(0, 0), (.0270, 0), (.0280, .0015), (.0276, .0060), (.0240, .0085), (.0140, .0100), (.0070, .0115), (0, .0115)], n))
    pega(p, torno("cana", [(.0060, .0105), (.0066, .0130), (.0036, .0150), (.0030, .0200), (.0030, .0420), (.0050, .0440), (.0060, .0465), (0, .047)], l, vueltas=48))
    c = padre("capsula", (0, 0, .0470))
    q = []
    for i in range(61):
        z = .0500 * i / 60
        r = .0185 * (1 - abs(2 * z / .050 - 1) ** 4.2) ** .5 + .0006
        q.append((r - (.0011 if i % 4 in (1, 2) and 6 < i < 54 else 0), z))
    pega(c, torno("rejilla", q, l, vueltas=96), torno("faja", [(.0188, .0222), (.0206, .0226), (.0206, .0274), (.0188, .0278)], n))
    for s in (-1, 1):
        pega(c, caja("nervio", (.0030, .0400, .0500), n, (s * .0070, 0, .0003), r=.0010) if False else torno("tornillo", [(0, .0006), (.0024, .0006), (.0026, 0)], l, (s * .0205, 0, .025), 20, (0, s * 90, 0)))
    c.rotation_euler.x = rad(8)
    pega(p, c)
    m = _una("piloto", lambda nombre: A.brilla(VERDE, 1, nombre))
    b = torno("piloto", [(.0052, 0), (.0050, .0024), (.0034, .0042), (0, .0050)], m, (0, -.0190, .0070), 32, (28, 0, 0))
    a = torno("piloto-aro", [(.0050, -.0004), (.0064, -.0002), (.0062, .0014), (.0050, .0016)], l, (0, -.0190, .0070), 32, (28, 0, 0))
    f = foco((0, -.030, .030), (0, 0, .05), 1, .012, 5200, nombre="luz-piloto")
    f.data.color = rgb("#37FF8E")[:3]
    f.visible_camera = False
    pega(p, b, a, f)
    p["piloto"], p["luz"], p["capsula"] = m, f, c
    p.scale = (k,) * 3
    return p


def piloto(p, *claves, w=.09, fuerza=1.5):
    """claves (segundo, cuánto): enciende la luz verde."""
    e = next(s for n in p["piloto"].node_tree.nodes for s in n.inputs if s.name in ("Emission Strength", "Strength") and not s.is_linked)
    for t, v in claves:
        e.default_value = fuerza * v + .10
        e.keyframe_insert("default_value", frame=1 + t * FPS)
        p["luz"].data.energy = w * v + 1e-5
        p["luz"].data.keyframe_insert("energy", frame=1 + t * FPS)


def telefono(en=(0, 0, 0), gira=0, alto=.046):
    """Un teléfono de candelero, de nogal y latón. p["auricular"]: suelto, para llevarlo a la oreja; colgado queda a la izquierda."""
    p, k, l, n = padre("telefono", en, gira), alto / .046, laton("laton", .6), oscuro()
    pega(p, torno("base", [(0, 0), (.0135, 0), (.0140, .0010), (.0134, .0040), (.0100, .0062), (.0040, .0078), (.0028, .0100), (.0026, .0330), (.0040, .0345), (0, .035)], n))
    pega(p, torno("anilla", [(.0138, .0014), (.0145, .0018), (.0143, .0030), (.0136, .0034)], l), torno("bocina", [(.0016, 0), (.0024, .0010), (.0030, .0050), (.0050, .0090), (.0078, .0112), (.0070, .0106), (.0040, .0080), (0, .0060)], l, (0, -.001, .0375), 48, (78, 0, 0)), A.bola("cabezal", .0046, l, (0, .001, .0372)))
    pega(p, alambre("gancho", [(-.002, 0, .031), (-.0085, 0, .031), (-.0105, 0, .0325)], .0008, l))
    a = padre("auricular", (-.0105, 0, .0265))
    pega(a, torno("campana", [(0, -.0100), (.0052, -.0100), (.0056, -.0088), (.0032, -.0050), (.0026, .0020), (.0030, .0060), (.0016, .0074), (0, .0078)], n, vueltas=40), torno("filo", [(.0050, -.0101), (.0059, -.0098), (.0057, -.0086)], l, vueltas=40))
    pega(p, a)
    p["auricular"] = a
    p.scale = (k,) * 3
    return p


def lupa(r=.027, mango=.040):
    """Una lupa con aro de latón y mango torneado. De pie: el centro del cristal es el origen, mira a −y y el mango baja."""
    p, l = padre("lupa"), laton("laton", .6)
    n = 96
    pega(p, alambre("aro", [(r * math.cos(2 * math.pi * i / n), 0, r * math.sin(2 * math.pi * i / n)) for i in range(n)], .0024, l, cerrado=True))
    pega(p, torno("lente", [(r * math.cos(t), .0032 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 14)], cristal_fino("#EEF8F4", "cristal-lupa", .10), gira=(90, 0, 0)))
    pega(p, torno("mango", [(0, 0), (.0030, 0), (.0034, -.004), (.0024, -.007), (.0042, -.014), (.0046, -.024), (.0038, -mango + .003), (.0024, -mango), (0, -mango)], nogal(), (0, 0, -r - .0015), 40), torno("casquillo", [(.0034, .001), (.0040, 0), (.0038, -.0060), (.0030, -.0066)], l, (0, 0, -r - .0015), 40))
    return p


def sello(k=1.0):
    """Un sello de caucho con mango de nogal: su origen es la goma."""
    p = padre("sello")
    pega(p, torno("goma", [(0, 0), (.0066, 0), (.0068, .0016), (0, .0016)], pintada(VERDE), vueltas=40), torno("mango-sello", [(0, .0016), (.0072, .0016), (.0074, .0040), (.0050, .0056), (.0024, .0080), (.0030, .0120), (.0046, .0150), (.0040, .0180), (0, .0190)], nogal(), vueltas=40))
    p.scale = (k,) * 3
    return p


def papelito(w=.030, h=.040, n=0):
    """Una hoja escrita (letra de pega), con su malla ya hecha para repetirla."""
    q = f"papelito{n}{w}"
    if D.meshes.get(q):
        return obj("papelito", D.meshes[q])
    o = A.hoja("papelito", w, h, A.impreso(A.Plancha(w, h, ("#F4ECDC", "#EBE1CC")[n % 2], 420).renglones(h * .38, -h * .38, .13, w * .042, 1.6, semilla=n), nombre=f"escrito-{n}"), .0006, n, .00022, 10, 14)
    A.hornea(o)
    o.data.name = q
    return o


def malla_sobre(ancho=.034, alto=.023):
    """Un sobre cerrado, en una sola malla, con su lacre verde."""
    def hace():
        p = A.sobre(ancho=ancho * 2.2, alto=alto * 2.2, sello=False, color="#E6D6B6")
        p.scale = (1 / 2.2,) * 3
        bpy.context.view_layer.update()
        q = [o for o in p.children_recursive if o.type in ("MESH", "CURVE")]
        q.append(torno("lacre", [(0, .0018), (.0027, .0018), (.0030, .0024), (.0022, .0030), (0, .0029)], pintada(VERDE), (0, -.0020, 0), 24))
        return q
    return _malla("m-sobre", hace)


def bocadillo(color, ancho=.034, puntos=True, lado=1):
    """Un bocadillo de madera de pie: el origen es la punta del rabito. Dentro, tres bolitas de latón (nada escrito)."""
    p, h = padre("bocadillo"), ancho * .66
    q = [(x, y + h / 2 + ancho * .17) for x, y in redondo(ancho, h, h * .38, 8)]
    q[27:27] = [(-ancho * .15 * lado - .001, ancho * .17), (0, 0), (ancho * .10, ancho * .17)] if lado > 0 else [(-ancho * .10, ancho * .17), (0, 0), (ancho * .15, ancho * .17)]
    pega(p, recorte("bocadillo-m", [q], .0044, pintada(color), gira=(90, 0, 0), r=.0008))
    if puntos:
        for s in (-1, 0, 1):
            pega(p, A.bola("punto", ancho * .062, laton(), (s * ancho * .23, -.0024, h / 2 + ancho * .17), .7))
    return p


def surge(o, c, *claves):
    """Aparece y desaparece creciendo desde su origen: (segundo, tamaño)."""
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    K = [(t, (v, v, v), *e) for t, v, *e in claves]
    from piezas.laton import _graba
    _graba(o, -1 / FPS, scale=[np.maximum(.0005, _va(K, t)) for t in T])
    return o


def tobogan(f, ancho=.030, n=70, patas=(.12, .42)):
    """Un tobogán de haya por la curva `f`(u) → (x, y, z), con sus barandas verdes y patas de nogal."""
    P = [np.array(f(i / n), float) for i in range(n + 1)]

    def lado(i):
        d = P[min(n, i + 1)] - P[max(0, i - 1)]
        s = np.cross(d, (0, 0, 1))
        return s / np.linalg.norm(s)
    S = [lado(i) for i in range(n + 1)]

    def sup(u, v):
        i = min(n, round(v * n))
        w = (u - .5) * 2
        return tuple(P[i] + S[i] * w * ancho / 2 + np.array([0, 0, .0035 * abs(w) ** 5]))
    p = padre("tobogan")
    pega(p, A.rejilla("canal", sup, 14, n, haya(), grueso=.0018, angulo=60))
    for s in (-1, 1):
        pega(p, alambre("baranda", [tuple(P[i] + S[i] * s * ancho / 2 + np.array([0, 0, .0042])) for i in range(n + 1)], .0019, pintada(VERDE)))
    for u in patas:
        i = round(u * n)
        for s in (-1, 1):
            q = P[i] + S[i] * s * (ancho / 2 - .002)
            pega(p, torno("pata-tobogan", [(0, 0), (.0036, 0), (.0036, .002), (.0022, .004), (.0022, q[2] - .001), (0, q[2] - .001)], nogal(), (q[0], q[1], 0), 20))
    return p
