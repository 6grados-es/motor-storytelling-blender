"""Las escenas del bot en seis piezas. Cada función monta una y recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

La mesa y su luz salen de piezas/mesa.py; el autómata y la tienda, de piezas/vbot_automata.py. El autómata mide 14 cm y mira a −y.
Un solo color vivo, el azul: la camiseta que se pide, el cerebro y los ojos. Ninguna escena repite el encuadre de la anterior y del cielo no cae nada.
"""
import math
import random

from taller import *
from piezas import vbot_automata as B
from piezas.vbot_automata import *
from piezas.vbot_automata import _blando, _con_luz, _graba, _plana, _una, _va
from piezas import atrezzo as A
from piezas.cuatro import sacude
from piezas.mesa import mesa_nogal

GRIS = ("#8E8478", "#6B625A", "#A39A8C")


def _gente(c, sitios, semilla=3):
    r = random.Random(semilla)
    return [cliente(ROPAS[i % len(ROPAS)], .062 + .012 * r.random(), (x, y, 0), 0) for i, (x, y) in enumerate(sitios)]


def en_la_cara(en=(0, 0, .095), w=.40, lado=-1):
    """Una luz pequeña de frente: sin ella la madera de la cara se queda a oscuras detrás del aro."""
    x, y, z = en
    return foco((x + lado * .10, y - .30, z + .11), en, w, .06, 4700, nombre="cara")


# ── los cinco arranques ────────────────────────────────────────────────
def revienta(c):
    """El autómata revienta a cámara lenta: la cabeza salta con los muelles detrás, y engranajes, ojos y tornillos vienen hacia la cámara. Ya está volando en el primer fotograma."""
    mesa_nogal((0, 0, .06), gira=8, luz=1.15)
    destellos((0, 0, .08))
    en_la_cara()
    p = automata(gira=6)
    p["luz"].data.energy *= 2
    b = despiece(p)
    r = random.Random(4)
    en = lambda o: tuple(o.location)
    # la cabeza sube con su cara: todo lo suyo va en un solo grupo menos los ojos, el cerebro y la cúpula
    cab = padre("vuela-cabeza", en(b["cabeza"]))
    bpy.context.view_layer.update()
    for n in ("cabeza", "quijada", "cejai", "cejad", "ojoi"):
        w = b[n].matrix_world.copy()
        b[n].parent = cab
        bpy.context.view_layer.update()
        b[n].matrix_world = w
    lento = .38
    vuelo(cab, c, en(cab), (-.055, -.065, .17), (-60, 50, 40), .10, lento, .55, .024, (-70, 10))
    vuelo(b["ojod"], c, en(b["ojod"]), (.12, -.52, .20), (260, 0, 300), .10, lento, .5, .006)
    vuelo(b["cerebro"], c, en(b["cerebro"]), (.10, -.12, .22), (120, 200, 60), .08, lento, .5, .009)
    vuelo(b["cupula"], c, en(b["cupula"]), (.16, .04, .20), (200, -160, 0), .10, lento, .5, .012, (0, 180))
    vuelo(b["cajon"], c, en(b["cajon"]), (.03, -.50, .16), (-160, 40, 30), .10, lento, .55, .001, (0, 0))
    vuelo(b["hombroi"], c, en(b["hombroi"]), (-.30, -.10, .22), (100, 300, 80), .08, lento, .55, .005, (90, 0))
    vuelo(b["hombrod"], c, en(b["hombrod"]), (.30, -.16, .20), (-200, -240, 60), .08, lento, .55, .005, (90, 0))
    for i, (n, v) in enumerate((n, v) for n, v in b.items() if n.startswith("rueda")):
        a = rad(200 + 38 * i)
        vuelo(v, c, en(v), (.34 * math.cos(a), -.30 - .06 * i, .20 + .05 * (i % 3)), (r.uniform(-500, 500), r.uniform(-300, 300), 400), .12, lento, .55, .004, (0, 0))
    for i in range(24):  # la morralla de dentro
        z, cual = r.choice((10, 12, 16, 20)), r.choice(("laton", "cobre", "bronce", "plata"))
        o = obj("suelta", engranaje(z, .0009, .0016, cual=cual)) if i % 4 else muelle(.0035, .017, 7, .0006, r.choice(("acero", "laton")))
        a = r.uniform(0, 2 * math.pi)
        o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), 0)
        vuelo(o, c, (r.uniform(-.015, .015), -.005, r.uniform(.03, .075)), ((.30 if i % 2 else .13) * math.cos(a), (.22 if i % 2 else .10) * math.sin(a) - .12, r.uniform(.10, .34)), (r.uniform(-700, 700), r.uniform(-700, 700), 300), r.uniform(.08, .16), lento, .55, .002, (0, 0))
    # el muelle del cuello, que se queda bailando sobre la caja
    m = muelle(.0070, .040, 8, .0009, "laton")
    m.location = (0, 0, .0615)
    mueve(m, c, None, lambda t: (13 * math.exp(-1.1 * t) * math.sin(15 * t + 1), 17 * math.exp(-1.1 * t) * math.cos(13 * t), 0))
    mueve(p, c, None, lambda t: (3.0 * math.exp(-2 * t) * math.sin(24 * t), 4 * math.exp(-2 * t) * math.cos(21 * t), 6))
    foco((0, .06, .14), (0, -.1, .06), .9, .10, 3100, nombre="chispazo")
    sacude(rodada(c, (.030, -.410, .092), (.002, 0, .114), 48, 5.6, (0, -.02, .085), empuje=.10, lado=-.03), (0, .0040))


def monta(c):
    """Las piezas, flotando por la mesa, se juntan solas en el autómata: del cuerpo a la cúpula. Lo último, los ojos, que giran y miran a cámara."""
    mesa_nogal((0, 0, .06), gira=-6, lado=1, luz=1.1)
    destellos((0, 0, .08), lado=1)
    p = automata()
    en_la_cara(lado=1)
    b = despiece(p)
    w = p["luz"].data.energy
    F = 1.62  # cuándo está entero
    vienen = dict(cajon=((.012, -.090, .012), (20, 30, 60), .50), hombroi=((-.036, -.030, .020), (70, -120, 0), .72), hombrod=((.034, -.045, .030), (-60, 140, 30), .84),
                  cabeza=((.014, -.060, .008), (30, -70, 25), 1.04), quijada=((.046, -.070, -.052), (90, 160, 0), 1.20), cejai=((-.046, -.050, -.010), (120, 200, 0), 1.26), cejad=((.050, -.050, .000), (-120, 160, 0), 1.32),
                  ojoi=((-.040, -.090, -.040), (300, 0, -260), 1.40), ojod=((.024, -.110, -.062), (-300, 0, 320), 1.48), cerebro=((-.050, -.020, -.022), (60, 40, -120), 1.34), cupula=((.052, -.010, -.030), (40, 60, 0), F))
    for i, n in enumerate(k for k in b if k.startswith("rueda")):
        a = rad(150 + 62 * i)
        vienen[n] = ((.056 * math.cos(a), -.055 - .012 * (i % 2), .036 * math.sin(a) + .004), (120, 260 - 90 * i, 200), .34 + .08 * i)
    for i, (n, (d, g, t1)) in enumerate(vienen.items()):
        o = b[n]
        fin, giro, d, g, f = np.array(o.location, float), grados(o), np.array(d), np.array(g, float), 1.7 * i
        t0 = max(-.25, t1 - .72)

        def va(t, fin=fin, d=d, t0=t0, t1=t1, f=f):
            u = _blando((t - t0) / (t1 - t0))
            u = u ** 1.25
            flota = np.array([.0022 * math.sin(2.1 * t + f), 0, .0030 * math.sin(2.6 * t + 2 * f)])
            lado = np.array([0, -.016, .012]) * math.sin(math.pi * u)
            return fin + (d + flota) * (1 - u) + lado * (1 - u)

        def rota(t, giro=giro, g=g, t0=t0, t1=t1, f=f):
            u = _blando((t - t0) / (t1 - t0))
            return giro + g * (1 - u) + np.array([8, 10, 12]) * math.sin(1.9 * t + f) * (1 - u)
        if n[:3] == "ojo":  # ya en su sitio, miran arriba, a un lado y a cámara
            g0 = rota
            rota = lambda t, g0=g0: g0(t) + _va([(1.50, (0, 0, 0)), (1.72, (-26, 0, -24)), (1.95, (-26, 0, -24)), (2.10, (4, 0, 0))], t)
        mueve(o, c, va, rota)
    mueve(p, c, None, lambda t: (sum(1.1 * math.exp(-14 * (t - q)) * math.sin(60 * (t - q)) for q in (.72, .84, 1.04, F) if t > q), 0, 0))
    p["luz"].parent = None
    p["luz"].location = (0, -.0125, .1167)
    for t, k in ((0, .001), (F, .001), (F + .10, 2.4 * w), (F + .22, 1.1 * w), (F + .36, 1.7 * w)):
        p["luz"].data.energy = k
        p["luz"].data.keyframe_insert("energy", frame=1 + t * FPS)
    recorrido(c, (0, (-.075, -.390, .150), (0, -.02, .094)), (F, (-.020, -.400, .118), (0, 0, .096)), (c.dura, (.010, -.352, .108), (0, 0, .101)), lente=50, f=7)


def espaldas(c):
    """Toda la clientela nos mira y nos da la espalda en una ola, y se va resbalando a la otra tienda, la que tiene la luz encendida."""
    mesa_nogal((0, .06, .03), gira=4, contra=1.2, luz=.9)
    destellos((0, .05, .05), .7)
    s = (.040, .330)
    escaparate((*s, 0), -8, .145, .85)
    sitios = [(x + .010 * ((j % 2) - .5) * 2, y) for j, y in enumerate((-.040, -.004, .034, .074)) for x in (-.056, -.019, .019, .056)]
    r = random.Random(9)
    for i, o in enumerate(_gente(c, sitios)):
        x, y = sitios[i]
        g0 = r.uniform(-9, 9)
        al = math.degrees(math.atan2(s[0] - x, -(s[1] - y)))  # hacia la tienda, mirando a −y en cero
        vuelta = al if al > 0 else al + 360
        t = .02 + .16 * (y + .04) / .114 + 1.5 * (x + .066) * .9 + .05 * r.random()
        t = min(.42, max(-.06, t))
        d = np.array([s[0] - .012 + .76 * x - x, s[1] - .118 + .76 * (y - .017) - y, 0])  # llegan un poco más juntos, sin meterse unos en otros
        paso = .52 + .10 * r.random()

        def va(t_, t=t, x=x, y=y, d=d, paso=paso, f=i):
            u = max(0, t_ - t - .14)
            return np.array([x, y, 0]) + d * min(1, paso * u * u / (u + .30) * 1.6) + (0, 0, .0026 * abs(math.sin(13 * u + f)) * min(1, 5 * u))
        mueve(o, c, va, lambda t_, t=t, g0=g0, v=vuelta: (-5 * math.sin(math.pi * _blando((t_ - t) / .30)), 3 * math.sin(11 * max(0, t_ - t - .2)), g0 + (v - g0) * _blando((t_ - t) / .30)))
    recorrido(c, (0, (-.030, -.345, .128), (.002, .02, .088), (0, -.03, .045)), (.45, (-.028, -.335, .130), (.004, .03, .089), (0, -.02, .045)), (c.dura, (-.020, -.290, .136), (.012, .08, .090), (.02, .10, .04)), lente=46, f=4.5)


def escribe(c):
    """El autómata escribe con su pluma, como los de hace dos siglos: los ojos siguen la punta y levanta la vista hacia nosotros."""
    mesa_nogal((0, 0, .05), gira=6)
    destellos((0, -.02, .07))
    en_la_cara()
    p = automata(brazos=((44, -4, 46), (50, 0, 30)))
    gira_ruedas(p, c.dura, .55)
    zp = .0160
    caja("atril", (.078, .052, zp - .0012), nogal(), (.012, -.047, 0), r=.0012)
    hoja = A.hoja("hoja", .064, .044, pap("#EFE6D2"), .0004, 3)
    hoja.location = (.014, -.048, zp - .0004)
    # la mano dibuja lazos de izquierda a derecha; el brazo se calcula hacia atrás desde lo que tiene que tocar
    T = [n / FPS for n in range(-1, round(c.dura * FPS) + 3)]
    al, ab, tr = [], [], []
    for t in T:
        u = max(0, t) / 2.4
        a = 50 + 7.5 * math.cos(14 * t) + 2.5 * math.sin(2.2 * t)
        x = .0170 + .0185 * u + .0028 * math.sin(14 * t)
        k = .0195 * math.cos(rad(a)) + .0225 * math.cos(rad(a + 30))
        b = math.degrees(math.asin(max(-.95, min(.95, (x - .0268) / k))))
        al.append(a), ab.append(b)
        m = mano_en(p, a, b, 30)
        tr.append(np.array([m.x - .004, m.y - .007, zp]))
    _graba(p["hombrod"], -1 / FPS, rotation_euler=[(rad(-a), rad(-b), 0) for a, b in zip(al, ab)])
    v = pluma(.066)
    _graba(v, -1 / FPS, location=[q + (0, 0, 5e-5) for q in tr], rotation_euler=[(rad(-16 + 3 * math.sin(14 * t)), rad(16 + 4 * math.cos(14 * t)), rad(20)) for t in T])
    # el trazo va saliendo detrás de la punta, y delante de él ya hay otros dos renglones
    tinta = _una("tinta-azul", liso, "#143A96", .35)
    fina = [(np.interp(s, range(len(tr)), [q[0] for q in tr]), np.interp(s, range(len(tr)), [q[1] for q in tr]), zp + .0003) for s in np.linspace(1, len(tr) - 1, 6 * len(tr))]
    o = alambre("trazo", fina, .00026, tinta)
    o.data.bevel_factor_mapping_end = "SPLINE"
    for n in (0, c.dura):
        o.data.bevel_factor_end = max(.004, n / T[-1])
        o.data.keyframe_insert("bevel_factor_end", frame=1 + n * FPS)
    for q in curvas(o.data.animation_data.action):
        for z in q.keyframe_points:
            z.interpolation = "LINEAR"
    y0 = tr[0][1]
    for j in (1, 2):
        alambre("renglon", [(-.012 + .046 * s, y0 + .0075 * j + .0018 * math.cos(55 * s + j), zp + .0003) for s in np.linspace(0, .8 + .1 * j, 150)], .00036, tinta)
    # el tintero
    torno("tintero", [(0, 0), (.0090, 0), (.0096, .0010), (.0092, .0088), (.0060, .0110), (.0056, .0135), (.0066, .0142), (.0066, .0152), (.0048, .0152), (.0046, .0120), (0, .0115)], esmalte("#17253F", .08), (-.040, -.060, 0), 64)
    f = c.dura
    mira_a(p, c, (0, 20, 10), (.9, 20, 16), (1.30, 18, 20), (1.46, -2, 2), (1.95, -2, 2), (2.10, 20, 22), (f, 20, 24))
    cabecea(p, c, (0, 16, 8, 3), (1.0, 17, 15, 5), (1.30, 15, 17, 5), (1.52, 4, 6, -4), (1.95, 4, 6, -4), (2.15, 16, 18, 4), (f, 16, 18, 4))
    recorrido(c, (0, (.094, -.300, .178), (.006, -.020, .089), (.010, -.040, .040)), (1.2, (.076, -.306, .172), (.005, -.018, .091), (.012, -.035, .050)), (f, (.052, -.300, .164), (.004, -.016, .092), (.010, -.030, .060)), lente=38, f=5.6)


def cero(c):
    """Un cero de madera enorme entra rodando, se planta detrás del autómata y se le cae encima como un aro. Él se queda en medio."""
    mesa_nogal((0, 0, .07), gira=-5, contra=1.1)
    destellos((0, 0, .08))
    en_la_cara()
    H, G = .206, .024
    t1, t2 = .56, 1.02  # se planta y cae
    k = B.cero(H, .142, G)
    # rueda de canto por detrás, de izquierda a derecha, hasta quedar de pie; el giro va con lo que avanza
    R = .080
    x0 = -.27

    def rueda_en(t):
        u = 1 - (1 - min(1, max(0, (t + .22) / (t1 + .22)))) ** 1.7
        return x0 * (1 - u), u
    p = automata()
    piv = padre("pivote", (0, .052, 0))
    k.parent = piv
    k.children[0].location.z = 0

    def cae(t):
        if t < t1:
            return 0
        u = min(1, (t - t1 - .02) / (t2 - t1 - .02))
        b = 0 if t < t2 else 2.2 * math.exp(-13 * (t - t2)) * abs(math.sin(24 * (t - t2)))
        return (88.5 * max(0, u) ** 2.6 - b) if t > t1 + .02 else 0
    va = lambda t: rueda_en(t)[0] / R
    mueve(k, c, lambda t: (0, 0, math.hypot(.071 * math.sin(va(t)), H / 2 * math.cos(va(t)))), lambda t: (0, math.degrees(va(t)), 0))
    mueve(piv, c, lambda t: (rueda_en(t)[0], .052 + .046 * _blando((t - t1) / (t2 - t1)), .0245 * _blando((t - t1) / (t2 - t1))), lambda t: (cae(t), 0, 0))
    mira_a(p, c, (0, 2, -24), (.45, 2, -8), (.62, -4, 0), (t2 + .06, 0, 0), (t2 + .20, 24, -14), (t2 + .42, 24, 14), (c.dura, 8, 0))
    cabecea(p, c, (0, 0, -30, -4), (.50, 0, -6, 0), (.80, -4, 0, 0), (t2, -4, 0, 0), (t2 + .10, 12, 0, 6), (t2 + .32, 16, -8, -6), (c.dura, 10, 4, -9))
    brazo(p, c, "i", (0, 8, 10), (.7, 8, 10), (t2 - .06, 60, 60), (t2 + .14, 14, 22), (c.dura, 8, 14))
    brazo(p, c, "d", (0, 8, 10), (.7, 8, 10), (t2 - .06, 60, 60), (t2 + .14, 14, 22), (c.dura, 8, 14))
    mueve(p, c, lambda t: (0, 0, .010 * max(0, math.sin(math.pi * min(1, max(0, (t - t2) / .16))))))
    sacude(rodada(c, (.060, -.530, .262), (0, .005, .110), 48, 8, (0, 0, .08), empuje=.09, lado=-.03), (t2, .0045))


# ── el cuerpo ──────────────────────────────────────────────────────────
def pregunta(c):
    """La misma camiseta en tres tallas, balanceándose en su barra, y una clienta que no sabe cuál es la suya."""
    mesa_nogal((0, 0, .05), gira=7)
    destellos((0, .02, .06))
    b = perchero(en=(0, .030, 0), gira=-6, ancho=.158, alto=.100)
    t = c.en("tallas", si_no=.80)
    for i in range(3):
        q = t - .05 + .16 * i
        mueve(b[f"v{i}"], c, None, lambda s, q=q, i=i: (0, 0, 7 * math.sin(1.7 * s + i) + (30 * math.exp(-2.2 * (s - q)) * math.sin(9 * (s - q)) if s > q else 0)))
    o = cliente(ROPAS[2], .074, (0, 0, 0), 0, pelo="#5B3A22")
    en = arco((.090, -.078, 0), (.040, -.050, 0), -.22, .30, .012)
    mueve(o, c, lambda s: en(s) if s < .5 else np.array(en(s)) + _va([(.62, (0, 0, 0)), (1.5, (-.074, -.004, 0))], s) + (0, 0, .0030 * abs(math.sin(11 * (s - .62))) * (.62 < s < 1.5)),
          [(0, (0, 0, 236)), (.40, (0, 0, 214)), (.62, (-7, 0, 206)), (1.1, (-7, 0, 180)), (1.5, (-8, 0, 156)), (1.78, (-8, 0, 156)), (c.dura, (0, 0, 40))])
    rodada(c, (-.055, -.335, .098), (0, .004, .060), 40, 5, (0, .015, .055), empuje=.10, lado=.040)


def teclas(c):
    """El cliente salta a la tecla del 1, se hunde con ella y rebota: nadie contesta. Picado sobre tres teclas enormes."""
    mesa_nogal((0, 0, .03), gira=-9, lado=1)
    destellos((0, 0, .04), lado=1)
    k = [tecla(str(i + 1), ((i - 1) * .058, .012 * (i % 2), 0), .0245, .040) for i in range(3)]
    t = c.en("1", si_no=.42)
    hunde = lambda s: 0 if s < t else -.0095 * (1 - math.exp(-30 * (s - t))) if s < t + .42 else -.0095 * abs(math.cos((s - t - .42) * 7.4)) ** .7
    mueve(k[0]["pulsa"], c, lambda s: (0, 0, hunde(s)))
    alto = .0416
    v = arco((-.058, -.110, 0), (-.058, .0, alto), t - .46, t, .055)
    o = cliente(ROPAS[0], .068)
    mueve(o, c, lambda s: v(s) + (0, 0, hunde(s) + (.026 * abs(math.sin((s - t - .42) * 7.4)) if s > t + .42 else 0)), [(0, (-8, 0, 180)), (t, (0, 0, 150)), (t + .10, (12, 0, 140)), (t + .30, (0, 0, 60)), (t + .8, (0, 0, -20)), (c.dura, (0, 0, 60))])
    for i in (1, 2):
        mueve(k[i]["pulsa"], c, lambda s, i=i: (0, 0, .0012 * math.sin(3 * s + 2 * i)))
    rodada(c, (.070, -.310, .240), (.004, .000, .048), 43, 6.3, (-.02, -.02, .045), empuje=.08, lado=-.012)


def cerebro(c):
    """Un brazo de latón le trae el cerebro por el lado y se lo posa en la cabeza abierta; en «IA» se enciende. Contrapicado cerca de la cara."""
    mesa_nogal((0, 0, .09), gira=5, luz=.85)
    destellos((0, 0, .10))
    en_la_cara(w=.34)
    p = automata()
    w, t = p["luz"].data.energy, c.en("IA", si_no=1.22)
    llega = t - .16
    for o in (p["cerebro"],):
        fin = np.array(o.location)
        pos = lambda s: fin + _va([(-.3, (.060, -.012, .034)), (llega - .22, (.0, 0, .020)), (llega, (0, 0, 0), acelera)], s)
        mueve(o, c, pos, [(-.3, (0, 0, 90)), (llega - .2, (0, 0, 0)), (c.dura, (0, 0, 0))])
    # la pinza: un aro de latón y su varilla, que sale por la derecha del cuadro
    l, z = laton("laton", rugoso=.2), padre("pinza")
    pega(z, alambre("aro", [(.0125 * math.cos(a), .0140 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 60)], .0011, l), alambre("varilla", [(.0125, 0, 0), (.030, 0, .004), (.30, 0, .030)], .0016, l), torno("nudo", [(0, -.004), (.0032, -.004), (.0038, 0), (.0032, .004), (0, .004)], l, (.0165, 0, .001), 32, (0, 90, 0)))
    base = np.array([0, 0, .0700 + .0232])
    mueve(z, c, lambda s: base + (pos(s) if s < llega else fin + _va([(llega, (0, 0, 0)), (llega + .30, (.004, 0, .024))], s)) + (0, 0, .0010))
    u = p["cupula"]
    a = np.array(u.location)
    mueve(u, c, [(0, tuple(a + (-.004, .030, .004))), (t + .06, tuple(a + (-.004, .030, .004))), (t + .30, tuple(a))], [(0, (-96, 0, 0)), (t + .06, (-92, 0, 0)), (t + .30, (0, 0, 0))])
    for s, k in ((0, .001), (t - .02, .001), (t + .06, 3.4 * w), (t + .16, 1.0 * w), (t + .28, 2.2 * w)):
        p["luz"].data.energy = k
        p["luz"].data.keyframe_insert("energy", frame=1 + s * FPS)
    mira_a(p, c, (0, -6, 26), (llega - .2, -30, 6), (t, -30, 0), (t + .14, 0, 0), (c.dura, 0, 0))
    boca(p, c, (0, 0), (llega, .5), (t, .9), (t + .2, .1))
    cabecea(p, c, (0, 0, 14, 4), (llega - .1, 5, 0, 0), (llega + .04, 9, 0, 0), (t + .1, 0, 0, 0), (c.dura, -3, 0, 0))
    rodada(c, (-.040, -.230, .098), (.002, 0, .110), 43, 4, (0, -.014, .108), empuje=.08, lado=.030, sube=.010)


def habla(c):
    """Cara a cara: el autómata se inclina y le contesta a la clienta moviendo la quijada; ella asiente. De perfil, a la altura de sus ojos."""
    mesa_nogal((0, 0, .06), gira=-4, contra=1.3)
    destellos((-.02, 0, .07))
    en_la_cara((-.02, 0, .09), .45, 1)
    p = automata((-.033, .006, 0), 62)
    gira_ruedas(p, c.dura, .4)
    B.habla(p, c, .06, c.dura - .12)
    mueve(p, c, None, [(0, (0, 4, 62)), (.6, (0, 9, 62)), (c.dura, (0, 7, 60))])
    cabecea(p, c, (0, 10, -6, 0), (.35, 16, 4, 4), (.75, 12, -8, -4), (c.dura, 17, 2, 3))
    mira_a(p, c, (0, 10, -4), (c.dura, 12, 4))
    brazo(p, c, "d", (0, 24, 12, 40), (.4, 66, 20, 50), (.75, 48, 34, 30), (1.05, 70, 16, 50), (c.dura, 56, 24, 40))
    brazo(p, c, "i", (0, 12, 10, 20), (.5, 26, 16, 30), (c.dura, 18, 12, 30))
    caja("tarima", (.036, .036, .022), nogal(), (.038, -.006, 0), gira=(0, 0, 14), r=.0012)
    o = cliente(ROPAS[0], .070, (.038, -.006, .022), -64, pelo="#5B3A22")
    mueve(o, c, None, lambda s: (-3 - 7 * max(0, math.sin(9.5 * s - 1.2)), 3 * math.sin(4 * s), -66 + 5 * math.sin(3 * s)))
    rodada(c, (.020, -.335, .104), (.000, 0, .097), 46, 4.5, (0, -.004, .085), empuje=.11, lado=-.045)


def catalogo(c):
    """Del pecho le sale un cajón lleno de fichas, una por camiseta, y van asomando: catálogo, precios, stock. Muy cerca."""
    mesa_nogal((0, 0, .04), gira=8)
    destellos((0, -.02, .04))
    en_la_cara((0, 0, .06), .34)
    p = automata(brazos=((8, 16, 24), (8, 16, 24)))
    gira_ruedas(p, c.dura, .6)
    k = p["cajon"]
    a = np.array(k.location)
    mueve(k, c, lambda s: a + (0, -.0245 * min(1.06, bota(min(1, max(0, (s + .02) / .42)))), 0))
    q = [c.en("catálogo", si_no=.22), c.en("precios", si_no=.94), c.en("stock", si_no=1.42)]
    colores = (AZUL, GRIS[0], GRIS[1], ROPAS[2], GRIS[2], ROPAS[0])
    for i, col in enumerate(colores):
        f = tarjeta(col, .0250, .0230)
        pega(k, f)
        t = q[min(2, (5 - i) // 2)] + .07 * (i % 2)
        y = -.0088 + .0036 * i
        sube = lambda s, t=t: 0 if s < t else bota(min(1, (s - t) / .5))
        mueve(f, c, lambda s, y=y, i=i, sube=sube: (0, y, .0014 + .0003 * i + .0034 * i * sube(s)), lambda s, i=i, sube=sube: (-88 + (86 + 1.8 * (2.5 - i) + 2 * math.sin(3 * s + i)) * sube(s), 0, 0))
    cabecea(p, c, (0, 4, 0), (.5, 20, 0), (c.dura, 22, 0))
    recorrido(c, (0, (.030, -.208, .098), (0, -.004, .036), (0, -.015, .032)), (.5, (.024, -.203, .102), (0, -.012, .037), (0, -.026, .038)), (c.dura, (.004, -.186, .100), (0, -.014, .038), (0, -.028, .042)), lente=45, f=6.3)


def jaula(c):
    """Quiere irse y a su alrededor sube del suelo una valla de madera, tabla a tabla, en una ola: de ahí no sale. Picado."""
    mesa_nogal((0, 0, .03), gira=-7, luz=1.1)
    destellos((0, 0, .08))
    en_la_cara(w=.5)
    p = automata()
    R, N = .066, 30
    tabla_ = lambda: _plana("tabla-valla", [[(-.0052, 0), (.0052, 0), (.0052, .034), (0, .041), (-.0052, .034)]], .0028, haya(), .0005)
    for i in range(N):
        a = 2 * math.pi * i / N - math.pi / 2
        v = padre("valla", (R * math.cos(a), R * math.sin(a), 0), math.degrees(a) + 90)
        o = tabla_()
        o.rotation_euler = (rad(90), 0, 0)
        g = padre("sube")
        pega(g, o), pega(v, g)
        t = .10 + .62 * ((i / N + .12) % 1)
        mueve(g, c, lambda s, t=t: (0, 0, -.046 + .046 * (0 if s < t else bota(min(1, (s - t) / .42)))))
    mueve(p, c, [(0, (0, 0, 0)), (.55, (.030, -.012, 0)), (.75, (.034, -.014, 0)), (.92, (.012, -.004, 0)), (c.dura, (0, 0, 0))], lambda s: (3 * math.sin(16 * s) * (s < .75), 3.4 * math.sin(16 * s + 1) * (s < .75), _va([(0, (0, 0, 40)), (.75, (0, 0, 46)), (1.15, (0, 0, -8))], s)[2]))
    cabecea(p, c, (0, 0, 10), (.70, 6, 10), (.95, 14, -30), (1.2, 12, 24), (c.dura, -10, 4))
    mira_a(p, c, (0, 4, 10), (.75, 14, 6), (1.0, 18, -14), (1.25, 4, 14), (c.dura, -6, 0))
    brazo(p, c, "d", (0, 30, 12), (.35, -14, 12), (.70, 40, 14), (1.0, 10, 20), (c.dura, 8, 12))
    brazo(p, c, "i", (0, -14, 12), (.35, 30, 12), (.70, 10, 14), (1.0, 14, 20), (c.dura, 8, 12))
    rodada(c, (-.060, -.410, .345), (0, -.004, .098), 48, 8, (0, 0, .07), empuje=.09, lado=.05)


def ojos(c):
    """Primerísimo plano de la cara con las cuencas vacías; los dos ojos llegan por delante de la cámara girando y encajan en «ojos»: miran."""
    mesa_nogal((0, 0, .09), gira=5, luz=.95)
    destellos((0, 0, .095), 1.1)
    p = automata()
    t = c.en("ojos", si_no=1.32)
    for n, s_, t1 in (("ojoi", -1, t - .06), ("ojod", 1, t + .02)):
        o = p[n]
        a = np.array(o.location)

        def va(s, s_=s_, t1=t1, a=a):
            u = _blando(min(1, max(0, (s + .1) / (t1 + .1 - .16))))
            g = 2.6 * (1 - u) + (0 if s_ > 0 else math.pi)
            d = np.array([.030 * (1 - u) * math.cos(g), -.072 * (1 - u) - .012 * (s < t1) * (1 if s < t1 - .16 else 1 - acelera((s - t1 + .16) / .16)), .026 * (1 - u) * math.sin(g) - .010 * (1 - u)])
            return a + d
        mueve(o, c, va, lambda s, t1=t1, s_=s_: (540 * (1 - min(1, max(0, (s + .1) / (t1 + .1)))), 0, s_ * 200 * (1 - _blando((s + .1) / (t1 + .1)))))
    cabecea(p, c, (0, -4, -10, 5), (.7, -2, 8, -5), (t - .1, 0, 0, 0), (t, -5, 0, 0), (t + .12, 1, 0, 0), (c.dura, 0, 0, 0))
    boca(p, c, (0, .3), (t - .1, .5), (t + .08, 1), (c.dura, .5))
    b = foco((-.06, -.20, .13), (0, 0, .095), .16, .05, 4800, nombre="cara")
    b.visible_camera = False
    rodada(c, (.016, -.190, .092), (0, 0, .1175), 49, 4.5, (0, -.016, .097), empuje=.12, lado=-.020)


def inventario(c):
    """La foto que manda el cliente resbala hasta nosotros; el foco pasa al almacén, y de todas las camisetas grises sale la azul de su casilla."""
    mesa_nogal((0, .02, .05), gira=4, luz=1.05)
    destellos((0, .03, .07))
    e, sitio, W, H = estante(5, 2, (.050, .050), .036, (0, .060, 0), 0)
    r = random.Random(2)
    azul_ = None
    foco((-.12, -.34, .24), (0, .04, .06), 1.5, .16, 4600, nombre="almacen")
    for i in range(5):
        for j in range(2):
            v = sitio(i, j)
            es = (i, j) == (2, 1)
            o = camiseta(AZUL if es else GRIS[(i + 2 * j) % 3], .041, tuple(v + Vector((0, .006, -.0015))), r.uniform(-5, 5))
            pega(e, o)
            if es:
                azul_ = o
    f, h = c.en("foto", si_no=.66), c.en("producto", si_no=1.74)
    q = A.polaroid((0, 0, 0), 0, ancho=.052, foto_=foto_camiseta())
    z = padre("foto")
    q.parent = z
    mueve(z, c, [(-.30, (.115, -.120, .004)), (f - .08, (-.004, -.088, .0008), frena), (h - .5, (-.004, -.086, .0008)), (c.dura, (-.004, -.086, .0008))], [(-.30, (0, 0, 64)), (f - .02, (0, 0, -9)), (h - .5, (0, 0, -7)), (c.dura, (0, 0, -6))])
    a = np.array(azul_.location)
    mueve(azul_, c, lambda s: a + _va([(h - .12, (0, 0, 0)), (h + .22, (0, -.046, .004)), (c.dura, (0, -.052, .005))], s), lambda s: (90, 0, 360 * _blando((s - h - .02) / .50) + 5 * math.sin(3 * s)))
    n = (0, -.086, .001)
    recorrido(c, (0, (.026, -.262, .200), (0, -.086, .012), n), (f + .3, (.014, -.258, .196), (0, -.080, .016), n), (h - .58, (.012, -.258, .192), (0, -.076, .018), n), (h - .06, (.002, -.290, .118), (0, .010, .090), (0, .035, .078)), (c.dura, (-.010, -.266, .110), (0, .012, .092), (0, .006, .080)), lente=47, f=5)


def reloj(c):
    """Las agujas del despertador dan veinticuatro horas en un segundo y medio, y el cliente que esperaba al lado se va. A ras de mesa."""
    mesa_nogal((0, 0, .05), gira=5)
    destellos((0, 0, .06), .9)
    p, r = despertador((-.010, .020, 0), .105)
    foco((-.05, -.24, .16), (-.010, .01, .055), .55, .10, 5200, nombre="esfera").visible_glossy = False
    f = c.dura - .12
    avance = lambda s: _blando(min(1, max(0, (s + .12) / (f + .12)))) * .7 + .3 * min(1, max(0, (s + .12) / (f + .12)))
    mueve(r["horario"], c, None, lambda s: (0, r["horario-doce"] + 720 * avance(s), 0))
    mueve(r["minutero"], c, None, lambda s: (0, r["minutero-doce"] + 720 * 12 * avance(s), 0))
    mueve(p, c, None, lambda s: (0, 1.6 * math.sin(38 * s), 0))
    o = cliente(ROPAS[3], .062)
    mueve(o, c, [(0, (.036, -.044, 0)), (.75, (.036, -.044, 0)), (c.dura + .2, (.100, -.066, 0), acelera)], [(0, (0, 0, 150)), (.42, (0, 0, 130)), (.74, (0, 0, 60)), (c.dura, (0, 6, 80))])
    rodada(c, (.045, -.300, .040), (.004, 0, .058), 46, 3.6, (-.008, 0, .058), empuje=.10, lado=-.03, sube=.012)


def humano(c):
    """Lo que ha quedado de él: el cuerpo con el muelle fuera y la cabeza en la mesa. Aún le da al timbre, y aparece el tendero con su mandil."""
    mesa_nogal((0, .01, .05), gira=9)
    destellos((0, 0, .05))
    en_la_cara((-.02, -.05, .035), .45)
    p = automata((-.030, .010, 0), 24)
    k = p["cabeza"]
    suelta(k)
    k.location = (-.022, -.066, .0010)
    # el eje de la cabeza está en su base: tumbada de lado, el centro queda a un radio de la mesa
    mueve(k, c, lambda s: (-.0060 + .0012 * math.sin(6 * s), -.066, .0250), lambda s: (6, -74 + 5 * math.sin(6 * s) * math.exp(-1.2 * s), 14))
    mira_a(p, c, (0, -8, -6), (.28, -8, -6), (.44, 24, 16), (c.dura, 26, 18))
    m = muelle(.0070, .038, 8, .0009, "laton")
    m.location = (0, 0, .0615)
    pega(p, m)
    mueve(m, c, None, lambda s: (14 * math.sin(9 * s), 16 * math.cos(8 * s), 0))
    t = .13
    brazo(p, c, "i", (0, 14, 26, 20), (c.dura, 10, 18, 20))
    v = mano_en(p, 40, 4, 6, "d")
    g = Matrix_z(24)
    d = g @ (v - Vector(p.location)) + Vector(p.location)
    b = A.timbre((d.x, d.y - .002, 0), .036)
    A.toca(b, t, 1)
    brazo(p, c, "d", (0, 66, 4, 6), (t - .02, 41, 4, 6), (t + .10, 58, 4, 10), (c.dura, 40, 10, 16))
    h = c.en("humano", si_no=.32)
    n = tendero((0, 0, 0), 0, .098)
    mueve(n, c, lambda s: np.array(_va([(h - .22, (.150, .060, 0)), (h + .22, (.055, .018, 0)), (c.dura, (.052, .014, 0))], s)) + (0, 0, .0030 * abs(math.sin(15 * s)) * (s < h + .22)), [(h - .22, (0, -8, -70)), (h + .16, (0, 6, -40)), (h + .34, (-8, 0, -46)), (c.dura, (-10, 0, -44))])
    r = random.Random(8)
    for i in range(7):
        o = obj("suelta", engranaje(r.choice((10, 12, 16, 20)), .0009, .0016, cual=r.choice(("laton", "cobre", "bronce"))), None, (r.uniform(-.07, .06), r.uniform(-.10, -.05), .0002), (0, 0, i * 50))
    rodada(c, (.034, -.350, .150), (.001, -.012, .060), 40, 6.3, (.0, -.02, .05), empuje=.09, lado=-.035)


def Matrix_z(g):
    from mathutils import Matrix
    return Matrix.Rotation(rad(g), 3, "Z")


def archivo(c):
    """Las fichas de todos los clientes van saltando de la mesa a un cajón de madera, una detrás de otra, y el cajón se cierra."""
    mesa_nogal((0, .01, .04), gira=-8, lado=1)
    destellos((0, 0, .05), lado=1)
    w, l = A.mueble("walnut_veneer", .10, .75, 1.0, .10, 0, (.32, .5)), laton("laton", .6)
    X, Z = .072, .046
    y0 = .030
    caja("suelo", (X + .010, .100, .004), w, (0, y0 + .050, 0), r=.0008), caja("techo", (X + .014, .106, .005), w, (0, y0 + .050, Z + .004), r=.0014)
    for s in (-1, 1):
        caja("lado", (.005, .100, Z), w, (s * (X / 2 + .0025), y0 + .050, .004), r=.0006)
    k = padre("cajon-grande", (0, y0, .0046))
    m = A.mueble("oak_veneer_01", .12, .42, .8)
    pega(k, bisel(caja("frente", (X - .001, .005, Z - .002), nogal(), (0, -.002, 0)), .0010), caja("fondo", (X - .006, .092, .002), m, (0, .046, 0), r=.0002), *[caja("lado", (.002, .092, Z * .62), m, (s * (X / 2 - .004), .046, 0), r=.0003) for s in (-1, 1)],
         torno("pomo", [(0, .0150), (.0050, .0146), (.0068, .0120), (.0060, .0086), (.0026, .0060), (.0028, 0)], l, (0, -.0045, Z * .46), 48, (90, 0, 0)))
    cierra = c.dura - .26
    mueve(k, c, lambda s: (0, y0 - .062 * (1 - (0 if s < cierra else acelera(min(1, (s - cierra) / .20)))), .0046))
    r = random.Random(5)
    N = 11
    for i in range(N):
        f = tarjeta(AZUL if i == 6 else (*GRIS, *ROPAS)[i % 9], .044, .036)
        t0 = -.30 + i * (cierra + .02) / N
        t1 = t0 + .34
        a, b = np.array([r.uniform(-.05, .05), -.150 - .004 * i, .001]), np.array([r.uniform(-.004, .004), y0 - .062 + .052 - .0042 * i, .0070])
        v = arco(a, b, t0, t1, .062)
        mueve(f, c, lambda s, v=v, t1=t1, b=b: v(s) if s < cierra else np.array(v(s)) + (0, .062 * acelera(min(1, (s - cierra) / .20)), 0), [(t0, (-90, 0, r.uniform(-20, 20))), (t0 + .12, (-60, 0, 10)), (t1 - .04, (-4, 0, 0)), (t1 + .08, (-9, 0, 0)), (c.dura, (-9, 0, 0))])
    rodada(c, (-.085, -.305, .195), (0, -.012, .062), 45, 6.3, (0, -.01, .04), empuje=.09, lado=.045)


def vendedor(c):
    """El menú de teclas se cae y, donde estaba, el autómata le da a la clienta su camiseta azul en la mano."""
    mesa_nogal((0, 0, .06), gira=6, luz=1.1)
    destellos((0, 0, .07))
    en_la_cara((-.02, 0, .08), .45, 1)
    p = automata((-.036, .016, 0), 38)
    gira_ruedas(p, c.dura, .5)
    t = .42
    for i in range(3):
        k = tecla(str(i + 1), (-.030 + .038 * i, -.066 - .003 * i, 0), .0165, .030)
        q = t - .34 + .10 * i
        a, b = np.array(k.location), (lambda s, q=q: 0 if s < q else 84 * acelera(min(1, (s - q) / .26)) - (5 * math.exp(-14 * (s - q - .26)) * abs(math.sin(26 * (s - q - .26))) if s > q + .26 else 0))
        mueve(k, c, lambda s, a=a, b=b: a + (0, 0, .0155 * math.sin(rad(b(s)))), lambda s, b=b, i=i: (0, b(s), -30 + 6 * i))
    brazo(p, c, "d", (0, 22, 6, 30), (.22, 40, 6, 30), (.68, 82, 2, 6), (c.dura, 78, 2, 8))
    brazo(p, c, "i", (0, 12, 10, 24), (.7, 26, 14, 40), (c.dura, 20, 12, 30))
    v = colgada(AZUL, .040, (0, 0, -.0215))
    pega(p["codod"], v)
    # cuelga siempre a plomo: deshace el giro del brazo
    alza = lambda s: _va([(0, (22, 30, 0)), (.22, (40, 30, 0)), (.68, (82, 6, 0)), (c.dura, (78, 8, 0))], s)
    mueve(v, c, None, lambda s: (alza(s)[0] + alza(s)[1] + 9 * math.sin(7 * s) * math.exp(-.8 * s), 0, 0))
    cabecea(p, c, (0, 6, 0), (.5, 14, 6), (.8, 10, -6), (c.dura, 16, 2, 6))
    o = cliente(ROPAS[0], .076, (.048, -.026, 0), -58, pelo="#5B3A22")
    en = arco((.064, -.034, 0), (.046, -.024, 0), .30, .62, .010)
    mueve(o, c, lambda s: np.array(en(s)) + (0, 0, .0060 * abs(math.sin(10 * (s - .72))) * (s > .72)), lambda s: (-7, 0, -62 + 5 * math.sin(5 * s)))
    rodada(c, (.030, -.375, .130), (.005, -.012, .092), 45, 6.3, (0, -.01, .07), empuje=.09, lado=-.018)


def final(c):
    """La mesa entera desde lo alto: el autómata y el tendero, codo con codo, y toda la clientela alrededor. La cámara baja girando."""
    mesa_nogal((0, 0, .03), gira=-10, luz=1.15, altura=.42)
    destellos((0, 0, .08))
    en_la_cara((0, 0, .08), .6)
    p = automata((-.026, .012, 0), 6)
    gira_ruedas(p, c.dura, .4)
    n = tendero((.034, .006, 0), -8, .098)
    mueve(n, c, None, lambda s: (-3 + 5 * math.sin(4 * s), 3 * math.sin(3 * s), -10 + 12 * math.sin(2.4 * s)))
    cabecea(p, c, (0, -8, -10), (.5, -14, 12), (1.0, -22, 4, 6), (c.dura, -24, 0))
    mira_a(p, c, (0, 0, 0), (.6, -14, 0), (c.dura, -20, 0))
    brazo(p, c, "i", (0, 10, 14), (.35, 150, 26, 10), (.6, 150, 6, 10), (.85, 150, 30, 10), (1.1, 150, 6, 10), (1.35, 150, 28, 10), (c.dura, 150, 12, 10))
    brazo(p, c, "d", (0, 20, 30, 10), (c.dura, 24, 34, 10))
    r = random.Random(6)
    for i in range(13):
        a = rad(-90 + 360 * (i + .5) / 13 + r.uniform(-6, 6))
        R = .080 + .020 * (i % 2)
        x, y = R * math.cos(a), R * .95 * math.sin(a) + .004
        o = cliente(ROPAS[i % 6], .058 + .010 * r.random(), pelo=(None, "#5B3A22", "#2E1E15")[i % 3])
        q = math.degrees(math.atan2(-x, y))
        fuera = np.array([x, y, 0]) * 1.5
        t = -.35 + .05 * i
        mueve(o, c, lambda s, fuera=fuera, x=x, y=y, t=t, i=i: fuera + (np.array([x, y, 0]) - fuera) * _blando((s - t) / .7) + (0, 0, .0040 * abs(math.sin(9 * s + i))), lambda s, q=q, i=i: (-5, 3 * math.sin(6 * s + i), q))
        if i in (2, 5, 9):
            w = camiseta(AZUL, .034, (0, 0, 0), 0)
            pega(o, w)
            w.location = (0, -.0165, .0290)
    rodada(c, (-.050, -.330, .480), (.002, -.016, .012), 47, 9, (0, 0, .06), empuje=.13, lado=.060)
