"""El bot de WhatsApp hecho autómata: madera torneada y latón, para la mesa de nogal. Sale de una copia de piezas/automata.py (que era todo de latón y para otra mesa), con las maderas de los muñecos y con camisetas en vez de vestidos.

  automata(…)      cuerpo de nogal con la maquinaria a la vista y cabeza de haya con cúpula de cristal. Se le quitan y ponen cerebro, ojos y cajón
  mueve, brazo, cabecea, mira_a, habla, vuelo     lo que hace. Todo va fotograma a fotograma y con un temblor que no se ve: lo que se para de golpe sale negro
  camiseta, colgada, cliente, tecla, cero, fanal, pluma, estante, muelle, tarjeta, escaparate     lo demás

A tamaño real, en metros: mide 14 cm con la cúpula. El único color vivo es el AZUL: el cerebro, los ojos y la camiseta que se vende.
"""
from mathutils import noise

from piezas.atrezzo import Plancha, brilla, rejilla, tela
from piezas.laton import *
from piezas import atrezzo as A
from piezas.laton import _con_luz, _graba, _plana, _tornillo, _una

rad = math.radians
AZUL, CREMA, OSCURO = "#1C4FC4", "#EDE4D0", "#090706"
APAGADOS = ("#A08E76", "#6E5549", "#B9AD98", "#5E655C", "#8C6A66", "#CDBFA6")
LETRA = F + "SuperClarendon.ttc"

esmalte = lambda c=CREMA, r=.16: _una(f"esmalte{c}{r}", liso, c, r, barniz=.8, mancha=.05)
haya = lambda: _una("haya", lambda nombre: madera(None, nombre))
nogal = lambda: _una("nogal-fino", lambda nombre: madera("#8A5531", nombre))
azul = lambda: _una("madera-azul", lambda nombre: madera(AZUL, nombre))
negro = lambda: _una("hueco", liso, OSCURO, .85)
trapo = lambda c: _una("trapo" + c, lambda nombre: tela(c, nombre=nombre, mide=.03))


# ── moverse ────────────────────────────────────────────────────────────
_blando = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))


def _va(claves, t, curva=_blando):
    """El valor en `t` de una lista [(segundo, (x, y, z)[, curva]), …], con arranque y frenada entre clave y clave."""
    if t <= claves[0][0]:
        return np.array(claves[0][1], float)
    for a, b in zip(claves, claves[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            f = b[2] if len(b) > 2 else curva
            return np.array(a[1], float) + (np.array(b[1], float) - np.array(a[1], float)) * f(u)
    return np.array(claves[-1][1], float)


acelera, frena, recto = (lambda u: u * u), (lambda u: 1 - (1 - u) ** 2), (lambda u: u)
bota = lambda u: 1 - math.exp(-6 * u) * math.cos(11 * u) * (1 - u)  # llega, se pasa un poco y se queda


def mueve(o, c, en=None, gira=None):
    """Mueve `o` toda la escena. `en` (metros) y `gira` (grados): una función del segundo o una lista de claves. Nunca se queda clavado del todo: tiembla una centésima de milímetro."""
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    f = lambda q: q if callable(q) else (lambda t: _va(q, t))
    k = {}
    if en is not None:
        k["location"] = [np.array(f(en)(t), float) + (0, 0, 1e-5 * (i % 2)) for i, t in enumerate(T)]
    if gira is not None:
        k["rotation_euler"] = [np.radians(np.array(f(gira)(t), float) + (.004 * (i % 2), 0, 0)) for i, t in enumerate(T)]
    _graba(o, -1 / FPS, **k)
    return o


def arco(a, b, t0, t1, alto=.03):
    """Un salto de `a` a `b` entre t0 y t1. Antes espera en `a` y después se queda en `b`."""
    a, b = np.array(a, float), np.array(b, float)

    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        return a + (b - a) * _blando(u) ** .9 + np.array([0, 0, alto * 4 * u * (1 - u)])
    return f


def brazo(p, c, lado, *claves):
    """claves: (segundo, alza, abre[, codo]) en grados. alza 0 colgando, 90 al frente, 170 arriba; abre: hacia fuera."""
    s = -1 if lado == "i" else 1
    mueve(p["hombro" + lado], c, None, [(t, (-a, -s * b, 0)) for t, a, b, *_ in claves])
    mueve(p["codo" + lado], c, None, [(t, (-(e[0] if e else 18), 0, 0)) for t, _, _, *e in claves])
    return p


def cabecea(p, c, *claves):
    """La cabeza: (segundo, abajo, a la derecha de cámara[, ladea]) en grados."""
    return mueve(p["cabeza"], c, None, [(t, (x, y[0] if y else 0, z)) for t, x, z, *y in claves])


def mira_a(p, c, *claves):
    """Los ojos: (segundo, abajo, a la derecha de cámara) en grados."""
    for o in (p["ojoi"], p["ojod"]):
        mueve(o, c, None, [(t, (x, 0, z)) for t, x, z in claves])
    return p


def habla(p, c, t0, t1, cada=.15, semilla=1):
    """La mandíbula sube y baja como la de un cascanueces."""
    r, q = random.Random(semilla), p["quijada"]
    y, z, k, t, K = q["y"], q["z"], 0, t0, [(t0, (0, q["y"], q["z"]))]
    while t < t1:
        t += cada * r.uniform(.42, .60)
        k += 1
        K.append((min(t, t1), (0, y, z - .0046 * (r.uniform(.6, 1) if k % 2 and t < t1 else r.uniform(0, .12)))))
    return mueve(q, c, K + [(t1 + .08, (0, y, z))])


def boca(p, c, *claves):
    """Cuánto abre la boca: (segundo, de 0 a 1)."""
    q = p["quijada"]
    return mueve(q, c, [(t, (0, q["y"], q["z"] - .0052 * v)) for t, v in claves])


def gira_ruedas(p, dura, v=.35, arranca=0):
    mueve_tren(p["tren"], 0, dura + .1, v, arranca)
    return p


def vuelo(o, c, en, v, w, desde=.10, lento=.5, g=.55, suelo=.0, tumbado=None):
    """Sale despedido a cámara lenta desde `en` con velocidad `v`, girando `w` grados por segundo; cae, bota y acaba plano. `desde`: lo que ya lleva volando en el primer fotograma. `tumbado`: el giro (x, y) con el que descansa."""
    P, V, R, W, ps, rs = np.array(en, float), np.array(v, float), np.array([math.degrees(x) for x in o.rotation_euler]), np.array(w, float), [], []
    N, h, toca = round(c.dura * FPS) + 4, lento / FPS / 8, False

    def paso(dt):
        nonlocal toca
        V[2] -= g * dt
        P[:] = P + V * dt
        R[:] = R + W * dt
        if P[2] < suelo and V[2] < 0:
            P[2], toca = suelo, True
            V[:] = V * (.5, .5, -.28)
            W[:] = W * .35
        if toca and tumbado is not None:
            for i in (0, 1):
                m = tumbado[i] + 360 * round((R[i] - tumbado[i]) / 360)
                R[i] += (m - R[i]) * min(1, dt * 30)
    for _ in range(20):
        paso(desde / 20)
    for n in range(N):
        ps.append(P + (0, 0, 1e-5 * (n % 2))), rs.append(np.radians(R))
        for _ in range(8):
            paso(h)
    _graba(o, -1 / FPS, location=ps, rotation_euler=rs)
    return o


def suelta(*os):
    """Desengancha piezas de su padre sin moverlas de donde están: desde aquí se mueven en metros de la mesa."""
    bpy.context.view_layer.update()
    w = [o.matrix_world.copy() for o in os]
    for o, m in zip(os, w):
        o.parent = None
        o.matrix_world = m
    return os


def grados(o):
    return np.degrees(np.array(o.rotation_euler, float))


def despiece(p):
    """Las piezas grandes del autómata, sueltas y cada una en su sitio: un diccionario."""
    cab = [o for o in p["cara"].children if o.name.split(".")[0] == "cabeza"][0]
    q = {n: p[n] for n in ("cajon", "hombroi", "hombrod", "quijada", "ojoi", "ojod", "cejai", "cejad", "cerebro", "cupula")}
    q["cabeza"] = cab
    q.update({f"rueda{i}": r for i, r in enumerate(o for o in p["maquina"].children)})
    suelta(*q.values())
    return q


def mano_en(p, a, b, codo=18, lado="d"):
    """Dónde queda el centro de los dedos (metros de la mesa) con el brazo en `alza` a, `abre` b y ese codo. Para un autómata sin girar."""
    from mathutils import Matrix
    s, k = (-1 if lado == "i" else 1), p.scale.x
    R = Matrix.Rotation(rad(-s * b), 3, "Y") @ Matrix.Rotation(rad(-a), 3, "X")
    v = Vector((s * .0268, 0, .0555)) + R @ Vector((0, 0, -.0195)) + R @ (Matrix.Rotation(rad(-codo), 3, "X") @ Vector((0, 0, -.0225)))
    return Vector(p.location) + v * k


# ── la luz del latón sobre el nogal ────────────────────────────────────
def destellos(hacia=(0, 0, .06), fuerza=1.0, lado=-1, frente=1.0):
    """Como laton.reflejos(), pero sin que las tablas de la mesa ni la pared los reciban: solo se ven en el latón, el barniz y el cristal."""
    x, y, z = hacia
    g = D.collections.new("sin-destello")
    for o in D.objects:
        if o.name.split(".")[0].split("-")[0] in ("mesa", "tabla", "pared", "bajo"):
            g.objects.link(o)
    for q in g.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for e, w, a, b, k in (((x + lado * .34, y - .30, z + .10), 1.6, .12, .42, 3800), ((x - lado * .44, y - .12, z + .12), .9, .14, .40, 5000), ((x, y + .5, z + .5), 1.3, .6, .12, 4400), ((x + lado * .18, y - .95, z + .30), 2.6 * frente, .55, .40, 3900)):
        l = foco(e, hacia, w * fuerza, a, k, alto=b, nombre="destello")
        l.visible_diffuse = l.visible_transmission = l.visible_camera = False
        l.light_linking.receiver_collection = g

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
    me.materials.append(azul())
    return me


def ojo(en=(0, 0, 0)):
    """Un ojo de muñeca antigua: porcelana, iris azul y pupila. Mira a −y y gira por su centro."""
    p, R = padre("ojo", en), .0056
    arco = lambda a, b, r=R: [(r * math.sin(t), r * math.cos(t)) for t in np.linspace(rad(a), rad(b), 18)]
    pega(p, torno("pupila", arco(0, 21, R * 1.004), esmalte("#050505", .06), vueltas=48, gira=(90, 0, 0)),
         torno("iris", arco(20, 46, R * 1.002), _una("iris", lambda nombre: _con_luz(nombre, "#2E6BFF", .55, rugoso=.08, fondo="#2459D8")), vueltas=64, gira=(90, 0, 0)),
         torno("blanco", arco(45, 150), esmalte("#F4EEE2", .10), vueltas=64, gira=(90, 0, 0)))
    b = torno("brillo", [(0, .0004), (.0007, .0003), (.0009, 0)], brilla("#FFFFFF", 2.2, "brillo-ojo"), (-.0017, -R * .93, .0019), 20, (70, 0, -18))
    return pega(p, b)


def cajon(en=(0, 0, 0), k=1.0):
    """El cajoncito del catálogo. Sale hacia −y. Su fondo queda en z = 0."""
    p, l = padre("cajon", en), laton("laton", rugoso=.3)
    q = [bisel(caja("f", (.0318, .0022, .0110), haya(), (0, -.0126, 0)), .0006), _plana("marco", [redondo(.0318, .0110, .0012), redondo(.0286, .0078, .0008)], .0008, l, .0002)]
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
        z = torno("zapato", [(0, 0), (.0062, 0), (.0068, .0008), (.0068, .0020), (.0060, .0046), (.0040, .0064), (0, .0070)], nogal(), vueltas=48)
        z.scale, z.location = (1, 1.45, 1), (s * .0105, -.0022, 0)
        q += [z, torno("pierna", [(.0042, .0050), (.0044, .0062), (.0032, .0070), (.0030, .0120), (.0042, .0128), (.0045, .0142), (.0038, .0160), (0, .0160)], haya(), (s * .0105, 0, 0), 40)]
    # la caja: un reloj de carruaje
    q += [bisel(caja("base", (.0500, .0370, .0030), nogal(), (0, 0, .0158)), .0010, 4), bisel(caja("base2", (.0460, .0330, .0024), br, (0, 0, .0186)), .0007)]
    q += [caja("lado", (.0020, .0300, .0128), nogal(), (s * .0192, 0, .0208), r=.0003) for s in (-1, 1)] + [caja("fondo", (.0384, .0016, .0128), nogal(), (0, .0142, .0208), r=.0003), caja("suelo", (.036, .028, .0006), negro(), (0, 0, .0208), r=.0001)]
    q += [bisel(caja("medio", (.0460, .0330, .0024), nogal(), (0, 0, .0334)), .0008, 4)]
    col = [(.0024, 0), (.0024, .0014), (.0017, .0020), (.0016, .0030), (.0021, .0060), (.0021, .0140), (.0016, .0190), (.0017, .0202), (.0024, .0208), (.0024, .0222)]
    q += [torno("columna", col, lt, (x * .0194, y * .0132, .0357), 32) for x in (-1, 1) for y in (-1, 1)]
    q += [caja("trasera", (.0360, .0012, .0224), laton("negro", rugoso=.45), (0, .0118, .0357), r=.0002), torno("bocallave", [(.0034, 0), (.0040, .0008), (.0034, .0014), (.0021, .0012), (.0021, 0)], l, (0, .0124, .0465), 40, (-90, 0, 0))]
    q += [bisel(caja("tapa", (.0480, .0350, .0030), nogal(), (0, 0, .0578)), .0011, 4), bisel(caja("tapa2", (.0400, .0290, .0026), br, (0, 0, .0606)), .0012, 4)]
    q += [obj("t", _tornillo(.0013), None, (x * .0204, y * .0140, .0600), (0, 0, 40 * x + 17 * y)) for x in (-1, 1) for y in (-1, 1)]
    q += [torno("cuello", [(.0090, .0630), (.0092, .0642), (.0066, .0652), (.0058, .0664), (.0072, .0672), (.0058, .0680), (.0072, .0688), (.0058, .0696), (.0070, .0706), (.0050, .0716), (0, .0716)], lt, vueltas=56)]
    pega(p, obj("cuerpo", funde("cuerpo", q, 38)))
    # la maquinaria, a la vista
    tr = padre("maquina", (0, -.0010, .0468))
    tr.scale = (.42,) * 3
    rs = tren([(22, None, 0), (30, 0, 18), (14, 1, 250)], .0016, (-.0245, 0, -.004), metales=("laton", "cobre", "plata"))
    otra = rueda(34, .0016, (-.014, .012, .002), "bronce", eje=.006)
    pega(tr, *rs, otra), pega(p, tr)
    p["maquina"] = tr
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
                                                  torno("caña", [(.0030, -.0040), (.0024, -.0060), (.0024, -.0140), (.0032, -.0150), (.0032, -.0166), (0, -.0168)], haya(), vueltas=32)], 40)))
        dedos = [alambre("dedo", camino([(0, 0, -.0170), (x * .0036, y * .0036, -.0186), (x * .0050, y * .0050, -.0216), (x * .0036, y * .0036, -.0248), (x * .0012, y * .0012, -.0262)], 22), .00105, l) for x, y in ((1, 0), (-.5, .87), (-.5, -.87))]
        pega(d, obj("bajo", funde(f"bajo{lado}", [bola_(.0040, br), torno("caña", [(.0024, -.0030), (.0022, -.0050), (.0032, -.0120), (.0038, -.0146), (.0046, -.0150), (.0046, -.0170), (.0030, -.0178), (0, -.0180)], haya(), vueltas=32), *dedos], 40)))
        m = padre("mano" + lado, (0, 0, -.0230))
        pega(d, m)
        p["hombro" + lado], p["codo" + lado], p["mano" + lado] = h, d, m
        h.rotation_euler, d.rotation_euler = (rad(-a), rad(-s * b), 0), (rad(-e), 0, 0)
    # la cabeza: un despertador con esfera de esmalte
    cab, cara = padre("cabeza", (0, 0, .0700)), padre("cara", (0, 0, .0232))
    pega(p, cab), pega(cab, cara)
    p["cabeza"], p["cara"] = cab, cara
    q = [torno("tambor", [(0, -.0150), (.0170, -.0150), (.0196, -.0134), (.0216, -.0104), (.0226, -.0066), (.0226, .0096)], haya(), vueltas=128, gira=(90, 0, 0)),
         torno("bisel", [(.0222, .0092), (.0232, .0096), (.0234, .0102), (.0244, .0118), (.0244, .0136), (.0234, .0152), (.0220, .0154), (.0210, .0142), (.0207, .0112)], lt, vueltas=128, gira=(90, 0, 0)),
         torno("esfera", [(0, .0128), (.0100, .0127), (.0170, .0122), (.0209, .0112)], haya(), vueltas=128, gira=(90, 0, 0)),
         *[torno("oreja", [(0, .0080), (.0024, .0078), (.0036, .0064), (.0060, .0056), (.0074, .0040), (.0074, .0016), (.0060, 0), (0, 0)], lt, (s * .0216, 0, 0), 48, (0, 90 * s, 0)) for s in (-1, 1)],
         torno("collar", [(.0150, .0180), (.0152, .0216), (.0146, .0226), (.0132, .0226), (.0130, .0206), (0, .0206)], l, vueltas=80)]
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
    j = _plana("quijada", [redondo(.0160, .0066, .0022)], .0022, nogal(), .0005)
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
        c_ = _plana("ceja", [redondo(.0092, .0018, .0008)], .0014, nogal(), .0003)
        c_.rotation_euler, c_.location = (rad(90), rad(s * 7), 0), (s * .0084, -.0133, .0136)
        pega(cara, c_)
        p["ceja" + lado] = c_
    # el cerebro y su cúpula
    z = padre("cerebro", (0, 0, .0280))
    pega(z, obj("cerebro", malla_cerebro()))
    pega(cara, z)
    p["cerebro"] = z
    if luz_dentro and cerebro:
        g = foco((0, 0, 0), (0, 0, -1), .05, .004, 4200, nombre="luz-cerebro")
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
def patron(h=1.0):
    """El contorno de una camiseta de frente, centrado; de cuello a bajo mide `h`."""
    q = [(0, .385), (.050, .392), (.092, .420), (.125, .475), (.300, .425), (.400, .330), (.520, .130), (.395, .065), (.300, .200), (.292, -.10), (.302, -.480), (.150, -.496), (0, -.500)]
    return [(x * h, y * h) for x, y in q] + [(-x * h, y * h) for x, y in q[-2:0:-1]]


def _camiseta(color):
    n = "camiseta" + color
    if n not in D.meshes:
        m = A.tela(color, mide=.75, nombre="algodon" + color) if "algodon" + color not in D.materials else D.materials["algodon" + color]
        me = funde(n, [_plana("t", [patron()], .062, m, .024)], 50)
        pliegue = lambda x, y: .016 * math.sin(17 * x + 2.2 * y) * _blando((.30 - y) / .6) + .010 * math.sin(9 * y + 14 * abs(x)) - .10 * max(0, abs(x) - .26) ** 1.3 - .05 * x * x
        me = comba(me, pliegue, .045)
        cuello = [(x, y, pliegue(x, y) + .064) for x, y in [(-.125, .468), (-.092, .414), (-.050, .386), (0, .378), (.050, .386), (.092, .414), (.125, .468)]]
        o = obj("t", me)
        me = funde(n, [o, alambre("cuello", camino(cuello, 30), .013, m)], 60)
        me.name = n
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(60))
    return D.meshes[n]


def camiseta(color=AZUL, alto=.045, en=(0, 0, 0), gira=0, tumbada=False):
    """Una camiseta de algodón. De pie mira a −y y su origen es el centro; `tumbada`, sobre la mesa."""
    o = obj("camiseta", _camiseta(color), None, en, (0 if tumbada else 90, 0, gira))
    o.scale = (alto,) * 3
    return o


def colgada(color=AZUL, alto=.045, en=(0, 0, 0), gira=0):
    """La camiseta en su percha. El origen es de donde cuelga el gancho: al girarla, se balancea."""
    p = padre("colgada", en, gira)
    if "percha-c" not in D.meshes:
        l = laton("laton", .6)
        funde("percha-c", [alambre("gancho", camino([(0, 0, -.17), (0, 0, -.09), (.045, 0, -.055), (.045, 0, 0), (0, 0, .040), (-.042, 0, .012)], 30), .010, l), alambre("hombros", camino([(-.27, 0, -.215), (-.12, 0, -.165), (0, 0, -.145), (.12, 0, -.165), (.27, 0, -.215)], 30), .020, nogal())], 40).name = "percha-c"
    h = obj("percha", D.meshes["percha-c"])
    h.scale = (alto,) * 3
    return pega(p, h, camiseta(color, alto, (0, 0, -.635 * alto)))


def percha_de_pie(color=AZUL, alto=.060, en=(0, 0, 0), gira=0):
    """Un pie de latón con un brazo del que cuelga una camiseta. p["prenda"]."""
    p, l, H = padre("pie", en, gira), laton("laton", .6), alto * 1.42
    q = [torno("pie", [(0, 0), (.0170, 0), (.0176, .0010), (.0170, .0022), (.0060, .0036), (.0020, .0070), (.0017, H), (0, H)], l, (0, .0065, 0), 64), alambre("brazo", camino([(0, .0065, H - .002), (0, .0060, H + .005), (0, .0010, H + .006), (0, -.0040, H + .002)], 24), .0015, l)]
    pega(p, obj("pie", funde("pie", q, 40)))
    v = colgada(color, alto, (0, 0, H + .003))
    p["prenda"] = v
    return pega(p, v)


def perchero(tallas=((.032, "#A08E76"), (.040, "#6E5549"), (.050, AZUL)), en=(0, 0, 0), gira=0, ancho=.15, alto=.092):
    """Una barra con la misma camiseta en varias tallas, de menor a mayor. p["v0"]…: cada percha."""
    p, l = padre("perchero", en, gira), laton("laton", .6)
    q = [torno("poste", [(0, 0), (.0110, 0), (.0114, .0010), (.0100, .0024), (.0040, .0036), (.0022, .0060), (.0022, alto), (.0036, alto + .001), (.0036, alto + .004), (.0020, alto + .006), (0, alto + .0065)], l, (s * ancho / 2, 0, 0), 48) for s in (-1, 1)]
    q.append(torno("barra", [(0, -ancho / 2), (.0018, -ancho / 2), (.0018, ancho / 2), (0, ancho / 2)], l, (0, 0, alto - .004), 24, (0, 90, 0)))
    pega(p, obj("perchero", funde("perchero", q, 40)))
    w = [1.04 * t for t, _ in tallas]
    hueco = (ancho - .008 - sum(w)) / (len(w) + 1)
    x = -ancho / 2 + .004
    for i, (t, col) in enumerate(tallas):
        x += hueco + w[i] / 2
        v = colgada(col, t, (x, 0, alto - .003))
        x += w[i] / 2
        pega(p, v)
        p[f"v{i}"] = v
    return p


ROPAS = ("#8C6A66", "#5E655C", "#A08E76", "#6E5549", "#B9AD98", "#4B5560")
R_CAB = .0124


def cliente(color=ROPAS[0], alto=.066, en=(0, 0, 0), gira=0, pelo=None):
    """Un peón de haya con su ropa pintada, de los del otro vídeo. Todos los del mismo color comparten malla. Mira a −y."""
    n = f"cliente{color}{pelo}"
    if n not in D.meshes:
        q = [torno("cuerpo", [(0, 0), (.0125, 0), (.0138, .0012), (.0138, .004), (.0130, .012), (.0112, .026), (.0094, .036), (.0080, .0405), (.0062, .0432), (.0056, .0445), (0, .0445)], _una("ropa" + color, lambda nombre: madera(color, nombre)), vueltas=56),
             torno("cabeza", [(R_CAB * math.sin(a), .0555 - R_CAB * 1.04 * math.cos(a)) for a in np.linspace(0, math.pi, 30)], haya(), vueltas=56)]
        for s in (-1, 1):
            a = math.radians(20) * s
            q.append(torno("ojo", [(0, 0), (.00125, .00005), (.0010, .0005), (0, .0007)], esmalte("#17120E", .2), (R_CAB * math.sin(a), -R_CAB * math.cos(a) * .995, .0562), 20, (90, 0, 20 * s)))
        if pelo:
            q.append(torno("pelo", [(0, .0142)] + [((R_CAB + .0011) * math.sin(a), (R_CAB * 1.04 + .0011) * math.cos(a)) for a in np.linspace(.12, 1.42, 18)] + [(R_CAB * .985, .0010)], _una("pelo" + pelo, lambda nombre: madera(pelo, nombre)), (0, .0004, .0555), 56, (-24, 0, 0)))
        funde(n, q, 40).name = n
    o = obj("cliente", D.meshes[n], None, en, (0, 0, gira))
    o.scale = (alto / .068,) * 3
    return o


def tendero(en=(0, 0, 0), gira=0, alto=.084):
    """La persona de la tienda: mandil de cuero, bigote y pelo oscuro."""
    p, k = padre("tendero", en, gira), alto / .07
    o = cliente("#DCD2BE", .068 * k, pelo="#3B2719")
    b = padre("cara-tendero", (0, 0, .0562 * k))
    pega(b, A.bigote(k, "#3B2719"), A.cejas(k, "#2E1E15"))
    return pega(p, o, A.mandil(k), b)


def cero(alto=.195, ancho=.140, grueso=.024, hilo=.024, en=(0, 0, 0)):
    """Un cero enorme de madera pintada, de pie. Su origen es el borde de abajo, por detrás: al girarlo sobre x cae hacia la cámara."""
    p = padre("cero", en)
    elipse = lambda a, b: [(a * math.copysign(abs(math.cos(t)) ** .86, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .86, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    o = _plana("cero", [elipse(ancho / 2, alto / 2), elipse(ancho / 2 - hilo, alto / 2 - hilo * .92)], grueso, azul(), .0030)
    o.rotation_euler, o.location = (rad(90), 0, 0), (0, -grueso / 2, alto / 2)
    return pega(p, o)


def fanal(en=(0, 0, 0), r=.054, alto=.172):
    """Un fanal de cristal de relojero, con su aro y su pomo de latón. Apoyado en z = 0."""
    p, l, c = padre("fanal", en), laton("laton", rugoso=.22), alto - r
    pega(p, torno("cristal", [(r, .001), (r, c)] + [(r * math.cos(a), c + r * math.sin(a)) for a in np.linspace(.06, math.pi / 2, 26)], _una("cristal-fanal", lambda nombre: cristal_fino(nombre=nombre, filo=.30)), vueltas=128),
         torno("aro", [(r - .0012, 0), (r + .0030, 0), (r + .0034, .0012), (r + .0026, .0040), (r + .0010, .0050), (r - .0012, .0050)], l, vueltas=128),
         torno("pomo", [(0, alto - .001), (.0050, alto - .0006), (.0052, alto + .0010), (.0024, alto + .0026), (.0022, alto + .0050), (.0058, alto + .0090), (.0062, alto + .0125), (.0040, alto + .0160), (0, alto + .0170)], l, vueltas=48))
    return p


def pluma(largo=.075):
    """Una pluma de ave con su plumilla: la punta en el origen y sube por +z."""
    p = padre("pluma")
    eje = lambda t: (.010 * t * t * (largo / .075), 0, largo * t)
    v, m = [], pap("#E9DFCB", .6)
    for s in (-1, 1):
        f = lambda u, w, s=s: (lambda t, a: (eje(t)[0] + s * a * u, .0016 * u * u + .0004 * math.sin(150 * t + 3 * u), eje(t)[2] - .010 * u * (1 - .4 * w)))(.24 + .74 * w, .0072 * math.sin(math.pi * min(1, w * .88 + .10)) ** .6 * (1 - .10 * (int(w * 46) % 9 == 4)))
        v.append(rejilla("barbas", f, 8, 70, m, grueso=.00022, angulo=70))
    pega(p, *v, alambre("caña", [eje(t) for t in np.linspace(.07, .97, 30)], .00075, _una("caña-pluma", liso, "#D9C9A4", .4)), torno("plumilla", [(0, 0), (.0003, .0006), (.0013, .0048), (.0014, .0066), (0, .0068)], laton("laton", rugoso=.2), vueltas=24))
    return p


def muelle(r=.006, alto=.03, vueltas=7, grosor=.0009, cual="acero"):
    """Un muelle de pie sobre z = 0. Se estira con scale.z."""
    n = 26 * vueltas
    return alambre("muelle", [(r * math.cos(2 * math.pi * vueltas * i / n), r * math.sin(2 * math.pi * vueltas * i / n), alto * i / n) for i in range(n + 1)], grosor, laton(cual))


def tarjeta(color, ancho=.0230, alto=.0205):
    """Una ficha del catálogo con su camiseta. Origen en el borde de abajo, mirando a −y."""
    n = "tarjeta" + color
    if n not in D.meshes:
        funde(n, [_plana("c", [redondo(ancho, alto, .0014, 5)], .0007, pap("#EFE6D2"), .0001), _plana("v", [patron(alto * .74)], .0005, pinta(color, .6), .0001, .0006)]).name = n
    p = padre("tarjeta")
    return pega(p, obj("tarjeta", D.meshes[n], None, (0, 0, alto / 2), (90, 0, 0)))


def estante(columnas=3, filas=4, celda=(.052, .054), hondo=.034, en=(0, 0, 0), gira=0):
    """El almacén: un casillero de roble. p["sitio"](columna, fila) es el centro de una casilla, delante de su fondo (la fila 0, abajo)."""
    p, m, (w, h), g = padre("estante", en, gira), A.mueble("walnut_veneer", .10, .75, 1.0, .10, 0, (.32, .5)), celda, .0034
    W, H = columnas * w + (columnas + 1) * g, filas * h + (filas + 1) * g
    pega(p, caja("fondo", (W, .003, H), A.mueble("oak_veneer_01", .12, .42, .8), (0, hondo / 2, 0), r=.0004), *[caja("montante", (g, hondo, H), m, (-W / 2 + g / 2 + i * (w + g), 0, 0), r=.0005) for i in range(columnas + 1)], *[caja("balda", (W, hondo + .001, g), m, (0, 0, i * (h + g)), r=.0005) for i in range(filas + 1)])
    return p, (lambda i, j: Vector((-W / 2 + g + w / 2 + i * (w + g), .004, g + h / 2 + j * (h + g)))), W, H


def foto_camiseta(lado=.05, color=AZUL):
    """La foto que manda el cliente: la camiseta colgada en su casa."""
    P = Plancha(lado, lado, "#C9BBA2", 600)
    P.forma([(-lado, -lado * .30), (lado, -lado * .30), (lado, -lado), (-lado, -lado)], "#8A775F")
    P.forma([(-.6 * lado, .5 * lado), (-.24 * lado, .5 * lado), (.10 * lado, -.30 * lado), (-.30 * lado, -.30 * lado)], "#E0D3BA", .6)
    s = patron(lado * .74)
    P.forma([(x + .0014, y - .0012) for x, y in s], "#3A3028", .45).forma(s, color)
    for x0, x1 in ((-.10, -.13), (.02, .05), (.13, .11)):
        P.raya(x0 * lado, .08 * lado, x1 * lado, -.33 * lado, .0007, "#143A96", .7)
    return P


def despertador(en=(0, 0, 0), alto=.105):
    """El despertador del otro vídeo con sus agujas sueltas. p["minutero"], p["horario"]: giran sobre y; p["doce"] es el giro con el que marcan las doce."""
    k = trae("alarm_clock_01", (0, 0, 0), 0, alto)
    for o in list(k.children_recursive):
        if o.type == "MESH" and any("glass" in (m.name.lower() if m else "") for m in o.data.materials) and len(o.data.materials) == 1:
            D.objects.remove(o)
    for m in D.materials:
        if "glass" in m.name.lower() and m.node_tree and "Principled BSDF" in m.node_tree.nodes:
            a = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
            for l in list(a.links):
                m.node_tree.links.remove(l)
            a.default_value = .0
    bpy.context.view_layer.update()
    p = padre("despertador")
    r = {}
    for n, q in (("minute_hand", "minutero"), ("houd_hand", "horario")):
        h = D.objects[n]
        o = h.matrix_world.translation.copy()
        v = max((h.matrix_world @ w.co - o for w in h.data.vertices), key=lambda z: z.length)
        e = padre("eje-" + n, tuple(o))
        bpy.context.view_layer.update()
        w = h.matrix_world.copy()
        h.parent = e
        h.matrix_world = w
        e.parent = p
        r[q], r[q + "-doce"] = e, -math.degrees(math.atan2(v.x, v.z))
    k.parent = p
    p.location = en
    return p, r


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
        t = caja("toldo", (.112 / n, .040, .0014), esmalte(CREMA if i % 2 else "#6A5A48", .5), r=.0003)
        t.location, t.rotation_euler = (x, -.058, .0935), (rad(28), 0, 0)
        b = caja("faldon", (.112 / n - .0004, .0012, .0080), esmalte(CREMA if i % 2 else "#6A5A48", .5), (x, -.0752, .0770), r=.0005)
        q += [t, b]
    o = obj("escaparate", funde("escaparate", q, 35))
    g = padre("k")
    g.scale = (k,) * 3
    pega(p, g), pega(g, o)
    pega(g, _plana("luz", [redondo(.100, .100, .002)], .001, _con_luz("luz-tienda", "#FFC98A", fuerza), .0001))
    e = g.children[-1]
    e.rotation_euler, e.location = (rad(90), 0, 0), (0, .036, .055)
    for x, c in ((-.040, APAGADOS[2]), (-.021, APAGADOS[4])):
        pega(g, colgada(c, .044, (x, -.012, .078)))
    w = foco((.02, -.01, .10), (.03, -.10, 0), .28, .03, 2900, nombre="luz-puerta")
    pega(g, w)
    p["luz"] = w
    return p
