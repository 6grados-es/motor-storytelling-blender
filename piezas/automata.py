"""El banco del relojero: un autómata de latón que se monta por piezas, y lo que hay en su tienda de ropa.

  banco(hacia, …)      el tapete verde con la lámpara encendida detrás: el mundo del vídeo
  automata(…)          cuerpo de reloj de carruaje y cabeza de esfera esmaltada. Se le quitan y ponen cerebro, ojos y cajón
  habla, mira_a, brazo, cabecea, gira_ruedas     lo que hace
  clienta, vestido, maniqui, perchero, bocadillo, tecla, coche, contador, escaparate, campanilla, sello, llave     lo demás

Todo a tamaño real, en metros: el autómata mide 12,5 cm. El único color vivo es el AZUL del vestido.
"""
from mathutils import noise

from piezas.atrezzo import Plancha, brilla, rejilla, tela
from piezas.laton import *
from piezas.laton import _con_luz, _plana, _tornillo, _una

rad = math.radians
AZUL, CREMA, OSCURO = "#1C4FC4", "#EDE4D0", "#090706"
APAGADOS = ("#A08E76", "#6E5549", "#B9AD98", "#5E655C", "#8C6A66", "#CDBFA6")
LETRA = F + "SuperClarendon.ttc"

esmalte = lambda c=CREMA, r=.16: _una(f"esmalte{c}{r}", liso, c, r, barniz=.8, mancha=.05)
negro = lambda: _una("hueco", liso, OSCURO, .85)
trapo = lambda c: _una("trapo" + c, lambda nombre: tela(c, nombre=nombre, mide=.03))


# ── el mundo ───────────────────────────────────────────────────────────
def banco(hacia=(0, 0, .06), luz=1.0, lado=-1, lamp=(-.16, .30), halo=1.0, trastos=True, frente=1.0):
    """El banco de noche. `lamp`: dónde está la lámpara encendida, respecto a `hacia` (None: no sale)."""
    x, y, z = hacia
    plato("cuero", 1.9 * luz, hacia, lado)
    reflejos(hacia, .8 * luz, lado, frente)
    caja("pared", (6, .02, 3), liso("#54483A", .95, relieve=.15, grano=60, mancha=.25, nombre="pared"), en=(x, y + 1.05, -.1), r=0)
    foco((x + lado * .45, y + .60, z + .62), (x + lado * .10, y + 1.04, z + .20), 9 * luz * halo, .10, 3300, nombre="halo")
    if lamp:
        l = lampara((x + lamp[0], y + lamp[1], 0), 20, .25, encendida=True, enchufada=True, fuerza=.8 * luz, toma=(.3, .5, 0))
        for o in (l["toma"], l["clavija"], l["cable"]):
            for h in (o, *o.children_recursive):
                h.hide_render = True
    if trastos:  # al fondo, fuera de foco: ruedas y botes de relojero
        r = random.Random(4)
        for i in range(7):
            s = r.choice((-1, 1))
            obj("suelta", engranaje(r.choice((24, 36, 18)), .0016), None, (x + s * r.uniform(.07, .26), y + r.uniform(.12, .34), .0002), (0, 0, r.uniform(0, 90)))
    return D.objects["principal"]


def brazo(p, lado, *claves):
    """Mueve un brazo. claves: (segundo, alza, abre[, codo]) en grados. alza 0 colgando, 90 al frente, 170 arriba; abre: hacia fuera."""
    h, c = p["hombro" + lado], p["codo" + lado]
    s = -1 if lado == "i" else 1
    for t, a, b, *e in claves:
        clave(h, t, rotation_euler=(rad(-a), rad(-s * b), 0))
        clave(c, t, rotation_euler=(rad(-(e[0] if e else 18)), 0, 0))
    ritmo(h, "SINE"), ritmo(c, "SINE")
    return p


def cabecea(p, *claves):
    """La cabeza: (segundo, abajo, a su derecha de cámara, ladea) en grados."""
    for t, x, z, *y in claves:
        clave(p["cabeza"], t, rotation_euler=(rad(x), rad(y[0] if y else 0), rad(z)))
    ritmo(p["cabeza"], "SINE")
    return p


def mira_a(p, *claves):
    """Los ojos: (segundo, abajo, a la derecha de cámara) en grados."""
    for o in (p["ojoi"], p["ojod"]):
        for t, x, z in claves:
            clave(o, t, rotation_euler=(rad(x), 0, rad(z)))
        ritmo(o, "SINE")
    return p


def habla(p, t0, t1, cada=.15, semilla=1):
    """La mandíbula sube y baja como la de un cascanueces."""
    r, t, k = random.Random(semilla), t0, 0
    q = p["quijada"]
    z = q["z"]
    clave(q, t0, location=(0, q["y"], z))
    while t < t1:
        t += cada * r.uniform(.42, .60)
        k += 1
        clave(q, min(t, t1), location=(0, q["y"], z - .0042 * (r.uniform(.6, 1) if k % 2 and t < t1 else r.uniform(0, .12))))
    clave(q, t1 + .08, location=(0, q["y"], z))
    ritmo(q, "SINE")
    return p


def gira_ruedas(p, t0=0, dura=5, v=.35, arranca=.3):
    mueve_tren(p["tren"], t0, dura, v, arranca)
    return p


# ── el autómata ────────────────────────────────────────────────────────
def malla_cerebro():
    """Un cerebro de latón: dos mitades y surcos que serpentean, con la pátina en lo hondo."""
    if D.meshes.get("cerebro"):
        return D.meshes["cerebro"]
    V, H, nu, nv = [], [], 190, 110
    for j in range(nv + 1):
        for i in range(nu):
            a, b = 2 * math.pi * i / nu, math.pi * j / nv - math.pi / 2
            u = Vector((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
            q = Vector((abs(u.x) * 1.0, u.y, u.z)) * 2.5 + Vector((3.1, 7.7, 1.3) if u.x > 0 else (9.4, 2.2, 5.1))
            w = q + .55 * Vector((noise.noise(q * 1.7), noise.noise(q * 1.7 + Vector((5, 0, 0))), noise.noise(q * 1.7 + Vector((0, 9, 0)))))
            g = math.exp(-(noise.noise(w * 1.25) / .085) ** 2)
            f = math.exp(-(u.x / .075) ** 2) * (1 if u.z > -.35 else 0)
            r = 1 - .13 * g - .20 * f
            V.append((u.x * r * .0100, u.y * r * .0118, max(-.55, u.z * r) * .0098))
            H.append(min(1, .9 * g + f))
    me = D.meshes.new("cerebro")
    me.from_pydata(V, [], [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)])
    me.shade_smooth()
    me.attributes.new("hondo", "FLOAT", "POINT").data.foreach_set("value", np.array(H, "f"))
    me.materials.append(laton("laton", rugoso=.17, patina=.25))
    return me


def ojo(en=(0, 0, 0)):
    """Un ojo de muñeca antigua: porcelana, iris azul y pupila. Mira a −y y gira por su centro."""
    p, R = padre("ojo", en), .0056
    arco = lambda a, b, r=R: [(r * math.sin(t), r * math.cos(t)) for t in np.linspace(rad(a), rad(b), 18)]
    pega(p, torno("pupila", arco(0, 21, R * 1.004), esmalte("#050505", .06), vueltas=48, gira=(90, 0, 0)),
         torno("iris", arco(20, 46, R * 1.002), _una("iris", lambda nombre: _con_luz(nombre, "#2E6BFF", .55, rugoso=.08, fondo="#2459D8")), vueltas=64, gira=(90, 0, 0)),
         torno("blanco", arco(45, 150), esmalte("#F4EEE2", .10), vueltas=64, gira=(90, 0, 0)))
    b = obj("brillo", torno("b", [(0, .0004), (.0007, .0003), (.0009, 0)], brilla("#FFFFFF", 2.2, "brillo-ojo"), vueltas=20).data, None, (-.0017, -R * .93, .0019), (70, 0, -18))
    D.objects.remove(D.objects["b"])
    return pega(p, b)


def cajon(en=(0, 0, 0), k=1.0):
    """El cajoncito del catálogo. Sale hacia −y. Su fondo queda en z = 0."""
    p, l = padre("cajon", en), laton("laton", rugoso=.3)
    q = [bisel(caja("f", (.0318, .0022, .0110), esmalte(), (0, -.0126, 0)), .0006), _plana("marco", [redondo(.0318, .0110, .0012), redondo(.0286, .0078, .0008)], .0008, l, .0002)]
    q[1].rotation_euler, q[1].location = (rad(90), 0, 0), (0, -.0141, .0055)
    q += [torno("pomo", [(0, .0060), (.0016, .0058), (.0024, .0046), (.0021, .0032), (.0010, .0022), (.0010, 0)], l, (0, -.0137, .0055), 32, (90, 0, 0))]
    m = laton("bronce", rugoso=.4)
    q += [caja("b", (.0296, .0230, .0008), m, r=.0001)] + [caja("l", (.0009, .0230, .0085), m, (s * .0144, 0, 0), r=.0002) for s in (-1, 1)] + [caja("t", (.0296, .0009, .0085), m, (0, .0112, 0), r=.0002)]
    return pega(p, obj("cajon", funde("cajon", q, 35)))


def automata(en=(0, 0, 0), gira=0, cerebro=True, ojos=True, con_cajon=True, luz_dentro=True, escala=1.0, brazos=((8, 10, 24), (8, 10, 24))):
    p, l, br, ac = padre("automata", en, gira), laton("laton", rugoso=.24), laton("bronce", rugoso=.34), laton("acero")
    lt = laton("laton", .6)
    p.scale = (escala,) * 3
    q = []
    for s in (-1, 1):  # zapatos y piernas
        z = torno("zapato", [(0, 0), (.0062, 0), (.0068, .0008), (.0068, .0020), (.0060, .0046), (.0040, .0064), (0, .0070)], br, vueltas=48)
        z.scale, z.location = (1, 1.45, 1), (s * .0105, -.0022, 0)
        q += [z, torno("pierna", [(.0042, .0050), (.0044, .0062), (.0032, .0070), (.0030, .0120), (.0042, .0128), (.0045, .0142), (.0038, .0160), (0, .0160)], lt, (s * .0105, 0, 0), 40)]
    # la caja: un reloj de carruaje
    q += [bisel(caja("base", (.0500, .0370, .0030), l, (0, 0, .0158)), .0010, 4), bisel(caja("base2", (.0460, .0330, .0024), br, (0, 0, .0186)), .0007)]
    q += [caja("lado", (.0020, .0300, .0128), br, (s * .0192, 0, .0208), r=.0003) for s in (-1, 1)] + [caja("fondo", (.0384, .0016, .0128), br, (0, .0142, .0208), r=.0003), caja("suelo", (.036, .028, .0006), negro(), (0, 0, .0208), r=.0001)]
    q += [bisel(caja("medio", (.0460, .0330, .0024), l, (0, 0, .0334)), .0008, 4)]
    col = [(.0024, 0), (.0024, .0014), (.0017, .0020), (.0016, .0030), (.0021, .0060), (.0021, .0140), (.0016, .0190), (.0017, .0202), (.0024, .0208), (.0024, .0222)]
    q += [torno("columna", col, lt, (x * .0194, y * .0132, .0357), 32) for x in (-1, 1) for y in (-1, 1)]
    q += [caja("trasera", (.0360, .0012, .0224), laton("negro", rugoso=.45), (0, .0118, .0357), r=.0002), torno("bocallave", [(.0034, 0), (.0040, .0008), (.0034, .0014), (.0021, .0012), (.0021, 0)], l, (0, .0124, .0465), 40, (-90, 0, 0))]
    q += [bisel(caja("tapa", (.0480, .0350, .0030), l, (0, 0, .0578)), .0011, 4), bisel(caja("tapa2", (.0400, .0290, .0026), br, (0, 0, .0606)), .0012, 4)]
    q += [obj("t", _tornillo(.0013), None, (x * .0204, y * .0140, .0600), (0, 0, 40 * x + 17 * y)) for x in (-1, 1) for y in (-1, 1)]
    q += [torno("cuello", [(.0090, .0630), (.0092, .0642), (.0066, .0652), (.0058, .0664), (.0072, .0672), (.0058, .0680), (.0072, .0688), (.0058, .0696), (.0070, .0706), (.0050, .0716), (0, .0716)], lt, vueltas=56)]
    pega(p, obj("cuerpo", funde("cuerpo", q, 38)))
    # la maquinaria, a la vista
    tr = padre("maquina", (0, -.0010, .0468))
    tr.scale = (.42,) * 3
    rs = tren([(22, None, 0), (30, 0, 18), (14, 1, 250)], .0016, (-.0245, 0, -.004), metales=("laton", "cobre", "plata"))
    otra = rueda(34, .0016, (-.014, .012, .002), "bronce", eje=.006)
    pega(tr, *rs, otra), pega(p, tr)
    p["tren"] = rs
    # el cajón del catálogo
    c = cajon((0, 0, .0216))
    pega(p, c)
    p["cajon"] = c
    if not con_cajon:
        for o in c.children_recursive:
            o.hide_render = True
    # los brazos
    for lado, s, (a, b, e) in (("i", -1, brazos[0]), ("d", 1, brazos[1])):
        h, d = padre("hombro" + lado, (s * .0268, 0, .0555)), padre("codo" + lado, (0, 0, -.0195))
        pega(p, h), pega(h, d)
        bola_ = lambda r, k, z=0: torno("bola", [(r * math.sin(t), z - r * math.cos(t)) for t in np.linspace(0, math.pi, 22)], k, vueltas=40)
        pega(h, obj("alto", funde(f"alto{lado}", [bola_(.0052, l), torno("eje", [(0, -.0040), (.0026, -.0040), (.0026, .0040), (0, .0040)], ac, (-s * .0040, 0, 0), 24, (0, 90, 0)),
                                                  torno("caña", [(.0030, -.0040), (.0024, -.0060), (.0024, -.0140), (.0032, -.0150), (.0032, -.0166), (0, -.0168)], lt, vueltas=32)], 40)))
        dedos = [alambre("dedo", camino([(0, 0, -.0170), (x * .0036, y * .0036, -.0186), (x * .0050, y * .0050, -.0216), (x * .0036, y * .0036, -.0248), (x * .0012, y * .0012, -.0262)], 22), .00105, l) for x, y in ((1, 0), (-.5, .87), (-.5, -.87))]
        pega(d, obj("bajo", funde(f"bajo{lado}", [bola_(.0040, br), torno("caña", [(.0024, -.0030), (.0022, -.0050), (.0032, -.0120), (.0038, -.0146), (.0046, -.0150), (.0046, -.0170), (.0030, -.0178), (0, -.0180)], lt, vueltas=32), *dedos], 40)))
        m = padre("mano" + lado, (0, 0, -.0230))
        pega(d, m)
        p["hombro" + lado], p["codo" + lado], p["mano" + lado] = h, d, m
        h.rotation_euler, d.rotation_euler = (rad(-a), rad(-s * b), 0), (rad(-e), 0, 0)
    # la cabeza: un despertador con esfera de esmalte
    cab, cara = padre("cabeza", (0, 0, .0700)), padre("cara", (0, 0, .0232))
    pega(p, cab), pega(cab, cara)
    p["cabeza"], p["cara"] = cab, cara
    q = [torno("tambor", [(0, -.0150), (.0170, -.0150), (.0196, -.0134), (.0216, -.0104), (.0226, -.0066), (.0226, .0096), (.0234, .0102), (.0244, .0118), (.0244, .0136), (.0234, .0152), (.0220, .0154), (.0210, .0142), (.0207, .0112)], lt, vueltas=128, gira=(90, 0, 0)),
         torno("esfera", [(0, .0128), (.0100, .0127), (.0170, .0122), (.0209, .0112)], esmalte(), vueltas=128, gira=(90, 0, 0)),
         *[torno("oreja", [(0, .0080), (.0024, .0078), (.0036, .0064), (.0060, .0056), (.0074, .0040), (.0074, .0016), (.0060, 0), (0, 0)], lt, (s * .0216, 0, 0), 48, (0, 90 * s, 0)) for s in (-1, 1)],
         torno("collar", [(.0150, .0180), (.0152, .0216), (.0146, .0226), (.0132, .0226), (.0130, .0206), (0, .0206)], l, vueltas=80)]
    tic = [[(r * math.sin(a) + d * math.cos(a), r * math.cos(a) - d * math.sin(a)) for r, d in ((r0, -w), (r1, -w), (r1, w), (r0, w))] for k in range(60) for a in (k * math.pi / 30,) for r0, r1, w in (((.0176, .0196, .00030) if k % 5 == 0 else (.0184, .0194, .00012)),) if abs(k - 30) > 5]
    q += [_plana("tic", tic, .00012, pinta("#1B1512", .5), .00001)]
    q[-1].rotation_euler, q[-1].location = (rad(90), 0, 0), (0, -.01215, 0)
    for s in (-1, 1):
        q += [torno("cuenca", [(0, .0128), (.0058, .0128)], negro(), (s * .0082, 0, .0040), 48, (90, 0, 0)), torno("aro", [(.0074, .0118), (.0076, .0140), (.0070, .0153), (.0062, .0153), (.0057, .0143), (.0056, .0124)], l, (s * .0082, 0, .0040), 64, (90, 0, 0))]
    b = _plana("boca", [redondo(.0168, .0072, .0014)], .0006, negro(), .0001)
    b.rotation_euler, b.location = (rad(90), 0, 0), (0, -.0126, -.0096)
    d = _plana("dientes", [redondo(.0140, .0016, .0004)], .0008, esmalte("#F6F0E2"), .0002)
    d.rotation_euler, d.location = (rad(90), 0, 0), (0, -.0131, -.0068)
    lab = _plana("labio", [redondo(.0184, .0019, .0009)], .0016, l, .0004)
    lab.rotation_euler, lab.location = (rad(90), 0, 0), (0, -.0127, -.0055)
    q += [b, d, lab, torno("nariz", [(0, .0168), (.0010, .0165), (.0017, .0152), (.0018, .0126)], l, (0, 0, -.0012), 32, (90, 0, 0))]
    pega(cara, obj("cabeza", funde("cabeza", q, 38)))
    j = _plana("quijada", [redondo(.0160, .0066, .0022)], .0022, l, .0005)
    j.rotation_euler, j["z"], j["y"] = (rad(90), 0, 0), -.0098, -.0137
    j.location = (0, j["y"], j["z"])
    pega(cara, j)
    p["quijada"] = j
    for lado, s in (("i", -1), ("d", 1)):
        o = ojo((s * .0082, -.0098, .0040))
        pega(cara, o)
        p["ojo" + lado] = o
        if not ojos:
            for h in o.children_recursive:
                h.hide_render = True
        c_ = _plana("ceja", [redondo(.0088, .0014, .0007)], .0012, l, .0003)
        c_.rotation_euler, c_.location = (rad(90), rad(s * 7), 0), (s * .0084, -.0133, .0136)
        pega(cara, c_)
        p["ceja" + lado] = c_
    # el cerebro y su cúpula
    z = padre("cerebro", (0, 0, .0280))
    pega(z, obj("cerebro", malla_cerebro()))
    pega(cara, z)
    p["cerebro"] = z
    if luz_dentro and cerebro:
        g = foco((0, 0, 0), (0, 0, -1), .06, .004, 2500, nombre="luz-cerebro")
        g.data.type = "POINT"
        g.data.shadow_soft_size = .002
        g.location = (.0, -.0125, .0235)
        pega(cara, g)
        p["luz"] = g
    if not cerebro:
        for h in z.children_recursive:
            h.hide_render = True
    u = padre("cupula", (0, 0, .0224))
    R = .0134
    perf = [(R, 0), (R, .0060)] + [(R * math.cos(a), .0060 + R * .98 * math.sin(a)) for a in np.linspace(.08, math.pi / 2, 20)]
    pega(u, torno("cristal", perf, _una("cristal-fino", lambda nombre: cristal_fino(nombre=nombre, filo=.22)), vueltas=72),
         torno("pomo", [(.0024, .0190), (.0026, .0198), (.0014, .0206), (.0024, .0218), (.0027, .0230), (.0020, .0244), (0, .0250)], l, vueltas=36), torno("aro", [(R + .0002, 0), (R + .0010, .0004), (R + .0010, .0014), (R + .0002, .0018)], l, vueltas=72))
    pega(cara, u)
    p["cupula"] = u
    return p


def todo(p, ver):
    """Enseña u oculta una pieza entera desde el segundo 0."""
    for o in (p, *p.children_recursive):
        o.hide_render = not ver


# ── la tienda ──────────────────────────────────────────────────────────
def silueta(h=.04):
    """Un vestido de frente, en contorno."""
    q = [(0, .33), (.055, .39), (.075, .50), (.125, .50), (.125, .38), (.185, .28), (.120, .07), (.20, -.14), (.36, -.44), (.33, -.475), (.17, -.50), (0, -.505)]
    return [(x * h, y * h) for x, y in q] + [(-x * h, y * h) for x, y in q[-2:0:-1]]


def vestido(color=AZUL, alto=.050, en=(0, 0, 0), gira=0, plano=.72):
    """Un vestido de tela con vuelo y pliegues. El origen, en los hombros: cuelga hacia abajo."""
    n = f"vestido{color}{plano}"
    me = D.meshes.get(n)
    if not me:
        P = [(0, .176), (.05, .182), (.12, .186), (.22, .168), (.36, .122), (.42, .118), (.50, .165), (.62, .235), (.80, .325), (1, .400)]
        zs, r_ = zip(*P)

        def f(u, v):
            a, z = 2 * math.pi * u, v
            r = float(np.interp(z, zs, r_))
            k = max(0, (z - .42) / .58)
            r *= 1 + k * (.11 * math.cos(11 * a) + .05 * math.cos(17 * a + 1.3))
            hueco = .10 * math.exp(-((z) / .05) ** 2) * (1 + math.cos(2 * a) * .0) * (.6 + .4 * abs(math.cos(a)))
            return r * math.cos(a), r * math.sin(a) * (plano if z < .42 else plano + (1 - plano) * k * .4), -.10 - .90 * z + hueco * (-1 if abs(math.sin(a)) > .5 else 1) * .5
        o = rejilla("v", f, 132, 54, trapo(color), True, funde=False, angulo=80)
        q = [o]
        for s in (-1, 1):
            q.append(alambre("tirante", camino([(s * .135, -.100 * plano, -.125), (s * .125, -.060, -.045), (s * .118, 0, -.012), (s * .125, .060, -.045), (s * .135, .100 * plano, -.125)], 24), .012, trapo(color)))
        q.append(torno("cinto", [(.125, -.485), (.131, -.482), (.131, -.452), (.125, -.449)], trapo(color), vueltas=64))
        q[-1].scale.y = plano
        me = funde(n, q)
        me.name = n
        me.shade_smooth()
    o = obj("vestido", me, None, en, (0, 0, gira))
    o.scale = (alto,) * 3
    return o


def maniqui(color=AZUL, alto=.11, en=(0, 0, 0), gira=0, con_vestido=True):
    """Un busto de modista con su pie de latón y el vestido puesto. p["vestido"]."""
    p, k, l = padre("maniqui", en, gira), alto / .11, laton("laton", .6)
    if not D.meshes.get("maniqui"):
        b = torno("busto", [(0, .0905), (.0040, .0905), (.0044, .0890), (.0046, .0862), (.0075, .0840), (.0100, .0815), (.0102, .0770), (.0088, .0700), (.0068, .0640), (.0082, .0590), (.0108, .0540), (.0104, .0520), (0, .0520)], trapo("#CDBFA6"), vueltas=56)
        b.scale.y = .72
        funde("maniqui", [b, torno("remate", [(.0046, .0900), (.0050, .0908), (.0030, .0922), (.0022, .0935), (.0034, .0950), (.0030, .0972), (0, .0982)], l, vueltas=36),
                          torno("pie", [(0, 0), (.0190, 0), (.0196, .0010), (.0190, .0022), (.0120, .0032), (.0050, .0052), (.0030, .0076), (.0022, .0110), (.0022, .0560), (0, .0560)], l, vueltas=72)], 40).name = "maniqui"
    o = obj("maniqui", D.meshes["maniqui"])
    o.scale = (k,) * 3
    pega(p, o)
    if con_vestido:
        v = vestido(color, .0560 * k, (0, 0, .0890 * k))
        pega(p, v)
        p["vestido"] = v
    return p


def perchero(colores=(*APAGADOS[:3], AZUL, *APAGADOS[3:5]), en=(0, 0, 0), gira=0, ancho=.17, alto=.115, giro=52):
    """Una barra de latón con vestidos en sus perchas. p["v0"], p["v1"]…: cada percha, que gira y se mueve."""
    p, l = padre("perchero", en, gira), laton("laton", .6)
    q = [torno("poste", [(0, 0), (.0100, 0), (.0104, .0010), (.0090, .0024), (.0040, .0036), (.0022, .0060), (.0022, alto), (.0036, alto + .001), (.0036, alto + .004), (.0020, alto + .006), (0, alto + .0065)], l, (s * ancho / 2, 0, 0), 48) for s in (-1, 1)]
    q.append(torno("barra", [(0, -ancho / 2), (.0018, -ancho / 2), (.0018, ancho / 2), (0, ancho / 2)], l, (0, 0, alto - .004), 24, (0, 90, 0)))
    pega(p, obj("perchero", funde("perchero", q, 40)))
    if not D.meshes.get("percha"):
        funde("percha", [alambre("gancho", camino([(0, 0, -.012), (0, 0, -.006), (.0028, 0, -.0035), (.0030, 0, .0010), (0, 0, .0030), (-.0028, 0, .0012)], 26), .0006, l), alambre("hombros", camino([(-.0105, 0, -.0160), (-.005, 0, -.0130), (0, 0, -.0115), (.005, 0, -.0130), (.0105, 0, -.0160)], 24), .0011, _una("palo", lambda nombre: madera("#8A5A36", nombre)))], 40).name = "percha"
    n = len(colores)
    for i, c in enumerate(colores):
        h = padre("percha", (ancho * .82 * ((i + .5) / n - .5), 0, alto - .004), giro)
        pega(h, obj("percha", D.meshes["percha"]), vestido(c, .068, (0, 0, -.0125), plano=.55))
        pega(p, h)
        p[f"v{i}"] = h
    return p


def bocadillo(en=(0, 0, 0), gira=0, ancho=.060, alto=.060, cola=-1, color=AZUL, dibujo_=True, fondo=CREMA):
    """Un bocadillo de esmalte con canto de latón, de pie, y dentro el vestido en relieve. `cola`: de qué lado sale el pico."""
    p, w, h = padre("bocadillo", en, gira), ancho / 2, alto / 2
    r = redondo(ancho, alto, .012, 14)
    k = min(range(len(r)), key=lambda i: abs(r[i][0] - cola * w * .30) + (0 if r[i][1] < 0 else 9))
    pico = [(cola * w * .12, -h), (cola * w * .62, -h - .013), (cola * w * .52, -h)]
    r = r[:k + 1] + (pico if cola < 0 else pico) + r[k + 1:] if False else r
    i = max(j for j in range(len(r)) if r[j][1] <= -h + 1e-6 and r[j][0] <= -w + .0121)
    a, b = sorted((cola * w * .10, cola * w * .52))
    r = r[:i + 1] + [(a, -h), (cola * w * .60, -h - .014), (b, -h)] + r[i + 1:]
    m = lambda s: [(x * s, y * s) for x, y in r]
    q = [_plana("canto", [r, m(.93)], .0048, laton("laton", rugoso=.2), .0008), _plana("placa", [m(.945)], .0028, esmalte(fondo, .2), .0003, .0004)]
    if dibujo_:
        q.append(_plana("dibujo", [silueta(alto * .72)], .0018, esmalte(color, .2), .0005, .0030))
    o = obj("bocadillo", funde("bocadillo", q, 35), None, (0, 0, h + .014), (90, 0, 0))
    return pega(p, o)


def tecla(n="1", en=(0, 0, 0), r=.0125, alto=.030, vivo=False):
    """Una tecla de máquina de escribir, con su aro de latón y el número en marfil. p["pulsa"] baja y sube."""
    p, l, k = padre("tecla", en), laton("laton", .6), r / .0125
    pega(p, torno("camisa", [(0, 0), (.0110 * k, 0), (.0114 * k, .001), (.0110 * k, .0026), (.0060 * k, .0040), (.0050 * k, alto * .40), (.0036 * k, alto * .42)], laton("bronce", .5), vueltas=56))
    u = padre("pulsa")
    q = [torno("vastago", [(0, .004), (.0030 * k, .004), (.0030 * k, alto - .003), (.0080 * k, alto - .0022)], l, vueltas=36),
         torno("aro", [(.0080 * k, alto - .0024), (r, alto - .0016), (r * 1.03, alto), (r * 1.0, alto + .0018), (r * .90, alto + .0020), (r * .87, alto + .0010)], l, vueltas=80),
         torno("placa", [(0, alto + .0002), (r * .6, alto + .0003), (r * .90, alto + .0012)], esmalte("#17130F", .10), vueltas=80)]
    t = letras(n, LETRA, r * 1.45, esmalte("#F2E9D4", .3), (0, 0, alto + .0005), grueso=.0007)
    bpy.context.view_layer.update()
    B = [v[:] for v in t.bound_box]
    t.location = (-(min(v[0] for v in B) + max(v[0] for v in B)) / 2, -(min(v[1] for v in B) + max(v[1] for v in B)) / 2, alto + .0006)
    pega(u, obj("tecla", funde("tecla" + n, [*q, t], 40)))
    p["pulsa"] = u
    return pega(p, u)


def clienta(en=(0, 0, 0), gira=0, color="#8C6A66", alto=.080, viva=True):
    """Una figurita de porcelana de caja de música: sombrero, bolso y lazo azul. Mira a −y y se desliza por la mesa."""
    n = f"clienta{color}{viva}"
    if not D.meshes.get(n):
        v, piel, cinta = esmalte(color, .22), esmalte("#E8D2BC", .24), esmalte(AZUL if viva else "#4A4038", .2)
        f = lambda u, w: (lambda a, r, z: (r * math.cos(a), r * math.sin(a), z))(2 * math.pi * u, float(np.interp(w, (0, .12, .45, .8, 1), (.0190, .0186, .0140, .0082, .0060))) * (1 + .055 * (1 - w) * math.cos(12 * 2 * math.pi * u)), .003 + .035 * w)
        q = [torno("peana", [(0, 0), (.0200, 0), (.0206, .0008), (.0200, .0026), (.0184, .0034), (0, .0034)], laton("laton", .6), vueltas=80), rejilla("falda", f, 120, 26, v, True, angulo=70),
             torno("talle", [(.0062, .0374), (.0066, .0388), (.0060, .0400), (.0072, .0450), (.0084, .0490), (.0080, .0520), (.0056, .0545), (.0028, .0555), (0, .0556)], v, vueltas=64),
             torno("cinto", [(.0061, .0374), (.0070, .0380), (.0070, .0396), (.0061, .0402)], cinta, vueltas=64), torno("cuello", [(.0026, .0550), (.0024, .0600), (0, .0600)], piel, vueltas=32),
             torno("cabeza", [(.0078 * math.sin(t), .0660 - .0084 * math.cos(t)) for t in np.linspace(0, math.pi, 34)], piel, vueltas=64)]
        pelo = torno("pelo", [(.0084 * math.sin(t), -.0088 * math.cos(t)) for t in np.linspace(rad(70), math.pi, 26)], esmalte("#2E1D14", .3), (0, .0012, .0665), 64, (-24, 0, 0))
        mo = torno("moño", [(.0042 * math.sin(t), .0675 - .0042 * math.cos(t)) for t in np.linspace(0, math.pi, 24)], esmalte("#2E1D14", .3), (0, .0098, -.001), 40)
        som = torno("sombrero", [(0, .0098), (.0060, .0096), (.0074, .0080), (.0076, .0032), (.0150, .0012), (.0156, .0004), (.0076, .0010), (0, .0010)], esmalte(CREMA, .35), (0, .0010, .0712), 72, (-10, 6, 0))
        lz = torno("lazo", [(.0076, .0032), (.0082, .0034), (.0081, .0060), (.0075, .0062)], cinta, (0, .0010, .0712), 72, (-10, 6, 0))
        q += [pelo, mo, som, lz]
        for s in (-1, 1):
            q += [torno("ojo", [(0, .0004), (.0007, .0002), (.0009, 0)], esmalte("#0C0908", .1), (s * .0028, -.0073, .0664), 20, (90, 0, 20 * s))]
            q += [alambre("brazo", camino([(s * .0074, 0, .0515), (s * .0112, -.0010, .0450), (s * .0098, -.0068, .0405), (s * .0030, -.0098, .0400)], 30), .0017, v, suave=True)]
        q += [caja("bolso", (.0090, .0034, .0070), cinta, (0, -.0112, .0310), r=.0008), alambre("asa", [(.0030 * math.cos(t), -.0112, .0378 + .0042 * math.sin(t)) for t in np.linspace(0, math.pi, 16)], .0005, laton())]
        funde(n, q, 40).name = n
    p = padre("clienta", en, gira)
    o = obj("clienta", D.meshes[n])
    o.scale = (alto / .080,) * 3
    return pega(p, o)


def coche(en=(0, 0, 0), gira=0, largo=.075, color=AZUL):
    """Un coche de hojalata antiguo, de lado (su morro, a +x). p["ruedas"] giran."""
    p, k, l = padre("coche", en, gira), largo / .075, laton("laton", .6)
    s = padre("coche-k")
    s.scale = (k,) * 3
    pega(p, s)
    bajo = camino([(-.0370, 0, .0075), (-.0375, 0, .0150), (-.0330, 0, .0195), (-.0180, 0, .0205), (.0120, 0, .0205), (.0290, 0, .0185), (.0365, 0, .0150), (.0370, 0, .0075)], 60)
    alto_ = camino([(-.0270, 0, .0195), (-.0235, 0, .0290), (-.0160, 0, .0335), (-.0020, 0, .0335), (.0060, 0, .0290), (.0110, 0, .0195)], 44)
    e = esmalte(color, .14)
    q = [recorte("bajo", [[(x, z) for x, _, z in bajo]], .0300, e, gira=(90, 0, 0), r=.0026), recorte("alto", [[(x, z) for x, _, z in alto_]], .0250, e, gira=(90, 0, 0), r=.0030)]
    for y in (-1, 1):
        for a, b in ((-.0215, -.0098), (-.0075, .0055)):
            q.append(recorte("cristal", [[(a + .0018 * (a < -.02), .0212), (b + (.003 if b > 0 else 0), .0212), (b - (.0008 if b > 0 else 0), .0300), (a + (.0042 if a < -.02 else 0), .0300)]], .0010, esmalte("#141B22", .05), (0, y * .0156, 0), (90, 0, 0), .0003))
        q.append(torno("faro", [(0, .0030), (.0030, .0026), (.0036, .0016), (.0034, 0), (0, 0)], l, (.0370, y * .0095, .0140), 32, (0, 90, 0)))
        q += [torno("aleta", [(.0092, -.0030), (.0100, -.0030), (.0104, 0), (.0100, .0030), (.0092, .0030)], e, (x, y * .0150, .0070), 64, (90, 0, 0)) for x in (-.0225, .0225)]
    q += [caja("parachoques", (.0022, .0330, .0026), l, (x, 0, .0072), r=.0008) for x in (-.0400, .0400)]
    q.append(caja("filete", (.0700, .0312, .0008), l, (0, 0, .0100), r=.0002))
    pega(s, obj("coche", funde("coche" + color, q, 40)))
    rs = []
    for x in (-.0225, .0225):
        for y in (-1, 1):
            r = padre("rueda-coche", (x, y * .0150, .0076))
            pega(r, obj("rueda", D.meshes.get("rueda-coche") or funde("rueda-coche", [torno("goma", [(.0046, -.0024), (.0070, -.0026), (.0076, -.0014), (.0076, .0014), (.0070, .0026), (.0046, .0024)], pinta("#15120F", .6), vueltas=56, gira=(90, 0, 0)), torno("tapa", [(0, .0032), (.0014, .0030), (.0022, .0020), (.0050, .0022), (.0050, -.0022), (0, -.0030)], l, vueltas=40, gira=(90, 0, 0)), *[_plana("radio", [redondo(.0070, .0010, .0003)], .0012, laton("bronce"), .0002, .0020) for _ in (0,)]], 40)))
            pega(s, r)
            rs.append(r)
    p["ruedas"], p["r"] = rs, .0076 * k
    return p


def rueda_coche(p, t0, t1, metros, sale="EASE_IN_OUT", modo="SINE"):
    """Avanza hacia su morro."""
    a = Vector(p.location)
    d = Matrix.Rotation(p.rotation_euler.z, 3, "Z") @ Vector((metros, 0, 0))
    clave(p, t0, location=a), clave(p, t1, location=a + d)
    ritmo(p, modo, sale)
    for r in p["ruedas"]:
        clave(r, t0, rotation_euler=(0, 0, 0)), clave(r, t1, rotation_euler=(0, metros / p["r"], 0))
        ritmo(r, modo, sale)


def contador(n=4, en=(0, 0, 0), gira=0):
    """Un cuentavueltas de latón con n tambores de cifras a la vista. p["t0"]…: giran sobre x."""
    p, l, R, w = padre("contador", en, gira), laton("laton", rugoso=.24), .0170, .0150
    W = n * w + .004
    if not D.meshes.get("tambor-cifras"):
        q = [torno("t", [(0, -w * .47), (R - .0006, -w * .47), (R, -w * .44), (R, w * .44), (R - .0006, w * .47), (0, w * .47)], esmalte(), vueltas=100, gira=(0, 90, 0))]
        for i in range(10):
            a = 2 * math.pi * i / 10
            q.append(letras(str(i), LETRA, .0110, pinta("#17120E", .5), (0, -R * math.cos(a) * 1.002, R * math.sin(a) * 1.002), (90 - math.degrees(a), 0, 0), .0003))
        funde("tambor-cifras", q, 40).name = "tambor-cifras"
    H = 2 * R + .010
    q = [bisel(caja("base", (W + .026, .050, .006), l, (0, 0, 0)), .0014, 4), *[bisel(caja("lado", (.0060, .042, H), l, (s * (W / 2 + .0036), 0, .005)), .0016, 4) for s in (-1, 1)],
         *[bisel(caja("liston", (W + .008, .0040, .0090), laton("bronce", rugoso=.3), (0, -.0190, z)), .0010) for z in (.0060, H - .0070)], bisel(caja("tapa", (W + .020, .046, .005), l, (0, 0, H + .004)), .0014, 4),
         *[obj("t", _tornillo(.0026), None, (s * (W / 2 + .0036), -.0210, z), (90, 0, 30 * z * 900)) for s in (-1, 1) for z in (.012, H - .002)]]
    q += [torno("eje", [(0, 0), (.0040, 0), (.0040, .004), (.0024, .005), (.0024, .012), (0, .012)], l, (W / 2 + .0060, 0, H / 2 + .004), 32, (0, 90, 0)), torno("bola", [(.0062 * math.sin(t), -.0062 * math.cos(t)) for t in np.linspace(0, math.pi, 24)], esmalte("#17130F", .1), (W / 2 + .0225, 0, H / 2 + .004), 40)]
    pega(p, obj("contador", funde("contador", q, 38)))
    for i in range(n):
        t = padre("tambor", (w * (i - (n - 1) / 2), 0, H / 2 + .0045))
        pega(t, obj("tambor", D.meshes["tambor-cifras"]))
        pega(p, t)
        p[f"t{i}"] = t
    return p


def escaparate(en=(0, 0, 0), gira=0, alto=.13, fuerza=2.0):
    """La otra tienda: una fachadita de esmalte oscuro con toldo, puerta abierta y luz dentro."""
    p, k = padre("escaparate", en, gira), alto / .13
    f, l, m = esmalte("#4A3B34", .35), laton("laton", rugoso=.25), esmalte("#2B221E", .3)
    q = [caja("fondo", (.110, .004, .118), m, (0, .040, 0)), caja("izq", (.006, .080, .118), f, (-.055, 0, 0)), caja("der", (.006, .080, .118), f, (.055, 0, 0)), caja("techo", (.120, .086, .008), f, (0, 0, .116), r=.002), caja("cornisa", (.126, .090, .004), l, (0, 0, .124), r=.0012),
         caja("dintel", (.110, .006, .034), f, (0, -.038, .084)), caja("pilar", (.008, .006, .090), f, (-.004, -.038, 0)), caja("zocalo", (.050, .006, .022), f, (-.030, -.038, 0)), caja("escalon", (.124, .100, .003), l, (0, -.004, 0), r=.001),
         *[caja("junquillo", (.0016, .0070, .062), l, (x, -.038, .022), r=.0004) for x in (-.052, -.030, -.009)], caja("junquillo", (.046, .0070, .0016), l, (-.030, -.038, .0225), r=.0004), caja("junquillo", (.046, .0070, .0016), l, (-.030, -.038, .083), r=.0004)]
    n = 11
    for i in range(n):  # el toldo, a rayas
        x = -.056 + .112 * (i + .5) / n
        t = caja("toldo", (.112 / n, .040, .0014), esmalte(CREMA if i % 2 else "#7A4A3E", .5), r=.0003)
        t.location, t.rotation_euler = (x, -.058, .0935), (rad(28), 0, 0)
        b = caja("faldon", (.112 / n - .0004, .0012, .0080), esmalte(CREMA if i % 2 else "#7A4A3E", .5), (x, -.0752, .0770), r=.0005)
        q += [t, b]
    o = obj("escaparate", funde("escaparate", q, 35))
    g = padre("k")
    g.scale = (k,) * 3
    pega(p, g), pega(g, o)
    pega(g, _plana("luz", [redondo(.100, .100, .002)], .001, _con_luz("luz-tienda", "#FFC98A", fuerza), .0001))
    e = g.children[-1]
    e.rotation_euler, e.location = (rad(90), 0, 0), (0, .036, .055)
    for x, c in ((-.040, APAGADOS[2]), (-.021, APAGADOS[4])):
        pega(g, maniqui(c, .070, (x, -.012, .003)))
    w = foco((.02, -.01, .10), (.03, -.10, 0), .28, .03, 2900, nombre="luz-puerta")
    pega(g, w)
    p["luz"] = w
    return p


def campanilla(en=(0, 0, 0), alto=.030):
    """Una campanilla de mano: cuelga de z = 0 hacia abajo. p["badajo"]."""
    p, k, l = padre("campanilla", en), alto / .030, laton("laton", .6)
    q = [torno("campana", [(0, -.0100), (.0040, -.0102), (.0062, -.0118), (.0072, -.0150), (.0080, -.0200), (.0104, -.0246), (.0122, -.0262), (.0126, -.0272), (.0118, -.0276), (.0096, -.0250), (.0072, -.0206), (.0064, -.0150), (0, -.0112)], l, vueltas=88),
         torno("mango", [(0, .0060), (.0024, .0056), (.0034, .0040), (.0030, .0010), (.0022, -.0040), (.0032, -.0076), (.0036, -.0096), (.0026, -.0102)], esmalte("#17130F", .14), vueltas=40)]
    o = obj("campanilla", funde("campanilla", q, 40))
    b = torno("badajo", [(0, -.0120), (.0006, -.0120), (.0006, -.0250), (.0022, -.0262), (.0026, -.0282), (.0016, -.0300), (0, -.0304)], laton("bronce"), vueltas=24)
    for x in (o, b):
        x.scale = (k,) * 3
    p["badajo"] = b
    return pega(p, o, b)


def sello(en=(0, 0, 0), gira=0, alto=.085):
    """Un sello de caucho con mango de madera torneada y casquillo de latón. Su goma, en z = 0."""
    p, k = padre("sello", en, gira), alto / .085
    q = [torno("goma", [(0, 0), (.0190, 0), (.0194, .0008), (.0194, .0040), (0, .0040)], pinta("#1A1614", .7), vueltas=72), torno("base", [(0, .0040), (.0208, .0040), (.0212, .0050), (.0212, .0100), (.0200, .0118), (.0120, .0136), (.0080, .0160), (.0074, .0200), (.0082, .0212), (.0082, .0240), (.0070, .0252), (0, .0252)], laton("laton", .6), vueltas=96),
         torno("mango", [(.0064, .0250), (.0060, .0320), (.0066, .0420), (.0098, .0540), (.0142, .0650), (.0150, .0720), (.0136, .0790), (.0090, .0836), (0, .0850)], _una("mango", lambda nombre: madera("#6B2F22", nombre)), vueltas=88)]
    o = obj("sello", funde("sello", q, 40))
    o.scale = (k,) * 3
    return pega(p, o)


def llave(en=(0, 0, 0), gira=0, alto=.040):
    """La llave de dar cuerda: dos orejas y su caña. La caña apunta a −y y gira sobre y."""
    p, l, k = padre("llave", en, gira), laton("laton", rugoso=.2), alto / .040
    oreja = lambda s: [(s * x, z) for x, z in [(.0020, -.0020), (.0060, -.0060), (.0140, -.0100), (.0190, -.0060), (.0205, 0), (.0190, .0060), (.0140, .0100), (.0060, .0060), (.0020, .0020)]]
    q = []
    for s in (-1, 1):
        c = [(x, y) for x, y, _ in camino([(x, y, 0) for x, y in oreja(s)], 60)]
        h = _circulo_(.0042, s * .0130)
        q.append(recorte("oreja", [c, h], .0034, l, (0, .0205, 0), (90, 0, 0), .0008))
    q += [torno("caña", [(0, -.0250), (.0022, -.0250), (.0030, -.0238), (.0030, -.0020), (.0044, -.0010), (.0050, .0010), (.0044, .0030), (0, .0030)], laton("laton", .6), (0, .0185, 0), 48, (-90, 0, 0))]
    o = obj("llave", funde("llave", q, 38))
    o.scale = (k,) * 3
    return pega(p, o)


def _circulo_(r, x=0, y=0, n=40):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def tarjeta(color, en=(0, 0, 0), ancho=.0230, alto=.0215):
    """Una ficha del catálogo: cartulina con su vestido. De pie, mirando a −y."""
    n = "tarjeta" + color
    if not D.meshes.get(n):
        a = _plana("c", [redondo(ancho, alto, .0014, 5)], .0007, pap("#EFE6D2"), .0001)
        b = _plana("v", [silueta(alto * .74)], .0004, pinta(color, .6), .0001, .0007)
        funde(n, [a, b]).name = n
    o = obj("tarjeta", D.meshes[n], None, (0, 0, alto / 2), (90, 0, 0))
    return pega(padre("tarjeta", en), o)


def foto_vestido(lado=.05, color=AZUL):
    """La foto que manda la clienta: el vestido colgado, con la luz de su casa."""
    P = Plancha(lado, lado, "#B7A78E", 600)
    P.forma([(-lado, -lado * .24), (lado, -lado * .24), (lado, -lado), (-lado, -lado)], "#7C6A55")
    P.forma([(-.6 * lado, .5 * lado), (-.24 * lado, .5 * lado), (.10 * lado, -.24 * lado), (-.30 * lado, -.24 * lado)], "#D2C4AA", .6)
    s = silueta(lado * .80)
    P.forma([(x + .0016, y - .0012) for x, y in s], "#3A3028", .45)
    P.forma(s, color)
    for x0, x1 in ((-.05, -.17), (.0, .0), (.05, .17), (-.02, -.08), (.03, .09)):
        P.raya(x0 * lado * .8, .02 * lado, x1 * lado, -.36 * lado, .0007, "#143A96", .8)
    P.raya(-.095 * lado, .055 * lado, .095 * lado, .055 * lado, .0016, "#143A96")
    P.raya(0, .40 * lado, 0, .47 * lado, .0007, "#2A221C")
    return P
