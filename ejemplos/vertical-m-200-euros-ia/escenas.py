"""Las escenas de «tres sueldos o una suscripción». Cada función monta una y recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

Una mesa de nogal junto a una ventana. Los tres empleados llevan colores apagados y su placa de latón; Claude es el único naranja, un robot de juguete de madera con pantalla y antena; el dinero es de latón.
"""
import math

import numpy as np

from taller import *
from piezas import atrezzo as A, fichas as Fi, laton as La
from piezas.cuatro import sacude
from piezas.fichas import brillos, torre
from piezas.mesa import ligera, mesa_nogal
from piezas.munecos import madera, padre, pega
from piezas.v200_mini import *

rad = math.radians

# ── Claude: un robot de juguete torneado, todo naranja. Sustituye al muñeco encapuchado de `v200_mini`, que se leía como una niña pelirroja ──
NARANJA = "#EB7606"  # un punto más dorado que el de `v200_mini`: con esta luz el otro se iba al rosa
CORTE, CUELLO = .026, .0385  # en un muñeco de 7 cm: por dónde se abre el grande (los pequeños llevan ahí la junta) y dónde gira la cabeza
BAJO = [(0, 0), (.0118, 0), (.0130, .0010), (.0132, .0032), (.0129, .0140), (.0126, CORTE - .0007), (.0120, CORTE - .0003)]
ALTO = [(.0120, CORTE + .0003), (.0126, CORTE + .0007), (.0124, .0300), (.0118, .0328), (.0102, .0348), (.0070, .0357), (0, .0357)]


def cabezon():
    """La cabeza: un taco de cantos redondos con su pantalla negra, dos ojos encendidos, un tapón a cada lado y la antena. El origen, en el cuello."""
    p, na, w, f, h = padre("cabezon"), madera(NARANJA, "naranja-cabeza"), .0300, .0220, .0205
    t = caja("taco-cabeza", (w, f, h), na, r=.0040)
    t.modifiers["bisel"].segments, t.modifiers["bisel"].harden_normals = 8, True
    for q in t.data.polygons:
        q.use_smooth = True
    z, luz = h * .50, liso("#FFE4BC", .4, nombre="ojo-encendido")
    b = luz.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FFE4BC"), 2.6
    luz.cycles.emission_sampling = "NONE"
    pega(p, t, recorte("pantalla", [redondo(.0242, .0136, .0040)], .0012, liso("#0D0B0A", .24, barniz=.4, nombre="pantalla"), (0, -f / 2, z), (90, 0, 0), .0003))
    for s in (-1, 1):
        pega(p, recorte("ojo", [redondo(.0032, .0060, .0015)], .0008, luz, (s * .0058, -f / 2 - .0007, z), (90, 0, 0), .0002),
             torno("tapon", [(0, 0), (.0044, 0), (.0048, .0004), (.0048, .0016), (.0042, .0022), (0, .0024)], na, (s * (w / 2 - .0003), 0, z), 48, (0, 90 * s, 0)))
    pega(p, torno("varilla", [(0, 0), (.0026, 0), (.0024, .0008), (.0009, .0012), (.0009, .0064), (0, .0064)], madera(None, "haya"), (0, 0, h - .0002), 32),
         torno("bola", [(.0029 * math.sin(math.pi * i / 16), -.0029 * math.cos(math.pi * i / 16)) for i in range(17)], na, (0, 0, h + .0080), 40))
    return p


def cuello():
    return torno("cuello", [(0, .0350), (.0048, .0350), (.0048, .0392), (0, .0392)], madera(None, "haya"), vueltas=48)


def talla(k, *os, en=(0, 0, 0)):
    """Lo hecho a la medida de un muñeco de 7 cm, a su tamaño."""
    p = pega(padre("talla", en), *os)
    p.scale = (k,) * 3
    return p


def claude(en=(0, 0, 0), gira=0, alto=.062, base=False):
    """Se mueve como los demás muñecos: p["cabeza"] gira y p["entero"] salta."""
    p, cu, k = padre("claude", en, gira), padre("claude-entero"), alto / .07
    ca = pega(padre("claude-cabeza-eje", (0, 0, CUELLO * k)), talla(k, cabezon()))
    pega(cu, talla(k, torno("claude-tronco", BAJO + ALTO, madera(NARANJA, "naranja-tronco")), cuello()), ca), pega(p, cu)
    p["cabeza"], p["entero"], p["k"] = ca, cu, k
    return peana(p, "claude", .0060) if base else p


def matrioska(en=(0, 0, 0), gira=0, alto=.21):
    """El mismo robot, en grande y hueco: se parte por la junta de la cintura. p["tapa"] es la mitad de arriba, con su cabeza; dentro caben tres muñecos."""
    p, k = padre("matrioska", en, gira), alto / .07
    m, hay, g, r = madera(NARANJA, "naranja-tronco"), madera(None, "haya"), .0011, BAJO[-1][0]
    hueco = [(r - g, CORTE), (.0126 - g, CORTE - .002), (.0129 - g, .0140), (.0130 - g, .0040), (0, .0040)]
    abajo = talla(k, torno("abajo", BAJO, m, vueltas=128), torno("forro", [(r, CORTE - .0003), *hueco], hay, vueltas=128),
                  torno("labio", [(r - g * .45, CORTE - .0015), (r - g * .45, CORTE + .0018), (r - g, CORTE + .0018), (r - g, CORTE - .0015)], hay, vueltas=128))
    techo = [(r - g, CORTE + .0003), (.0124 - g, .0300), (.0112 - g, .0325), (.0080, .0340), (0, .0345)]
    arriba = talla(k, torno("arriba", ALTO, m, vueltas=128), torno("forro-tapa", [(r, CORTE + .0003), *techo], hay, vueltas=128), cuello(), en=(0, 0, -CORTE * k))
    ca = pega(padre("cabeza-eje", (0, 0, (CUELLO - CORTE) * k)), talla(k, cabezon()))
    t = pega(padre("tapa", (0, 0, CORTE * k)), arriba, ca)
    pega(p, abajo, t)
    p["tapa"], p["cabeza"], p["corte"] = t, ca, CORTE * k
    return p


vibra = lambda f: 3e-6 * math.sin(1.7 * f)  # lo que ya ha llegado a su sitio no se queda quieto del todo: saldría negro (ver `vivo`)


def desague(c):
    """Las fichas se van por un desagüe abierto en la mesa y arrastran a un muñeco. En marcha desde el primer fotograma. Picado."""
    ligera()
    mesa_nogal((0, 0, .02), gira=6, luz=1.25, altura=.40)
    brillos((0, 0, .01), 1.5)
    agujero()
    d = peon(.050)
    remolino(c, muneco_=d)
    anda(d["cabeza"], (0, 14, -30), (.5, 18, 30), (1.0, 10, -34), (1.6, 16, 30), (c.dura + .1, 10, -20))
    rodada(c, (.012, -.330, .335), (.002, .030, 0), 50, 7.1, (0, -.010, .006), empuje=.11, lado=-.012)
    vivo(c)


def empleados(c):
    """Los tres, cada uno con su oficio y su placa. Cámara baja, y dan su saltito por turnos."""
    mesa_nogal((0, 0, .04), gira=5, luz=1.15)
    brillos((0, -.02, .02), .8)
    frente((0, 0, .03), .7)
    for i, (q, x, y, g) in enumerate((("editor", -.051, .006, 12), ("webs", -.008, -.014, 2), ("marketing", .050, .004, -12))):
        p = empleado(q, (x, y, 0), g)
        t = .02 + .24 * i
        bota(p, t, .011)
        g2 = (0, 0, -34)[i]
        anda(p["cabeza"], (0, -4, 16 - 14 * i if i < 2 else g2), (t + .15, 6, g2), (t + .55, 0, g2 - 4 + 4 * i))
    rodada(c, (-.020, -.450, .068), (0, 0, .042), 52, 6.3, (0, -.016, .040), empuje=.09, lado=.024)
    vivo(c)


def editor(c):
    """El editor, con la bobina girando y la película corriendo por la mesa. En «500€» la cifra de latón se pone de pie."""
    ligera()
    mesa_nogal((0, 0, .04), gira=-7, luz=1.1)
    brillos((0, -.03, .03), 1)
    frente((0, -.05, .02), 1.9)
    p = empleado("editor", (-.036, .012, 0), 16)
    b = La.bobina(.062, (.032, .034, 0), 0, "plata", .8)
    Fi.brilla(b["gira"])
    La.gira_rueda(b, 0, c.dura, -2.2, "LINEAR")
    f = La.pelicula([(.063, .034, .031), (.061, .026, .010), (.052, .004, .0010), (.020, -.020, .0006), (-.040, -.030, .0010), (-.110, -.012, .0030)], ancho=.013, eje=None)
    La.corre(f, 0, c.dura, -.16, False)
    t = c.en("500€", si_no=1.6)
    precio(c, "500 €", (.004, -.066, 0), -5, t, .027, apoyo=10)
    anda(p["cabeza"], (0, -6, 26), (.5, -8, 32), (1.0, -4, 24), (t - .06, -4, 24), (t + .14, -18, 6), (c.dura, -16, 2))
    sacude(rodada(c, (.026, -.350, .122), (.000, -.006, .030), 54, 8, (0, -.044, .022), empuje=.09, lado=-.020), (t + .04, .0009))
    vivo(c)


def webs(c):
    """Páginas web de cartulina que se levantan de la mesa como un libro desplegable alrededor de quien las hace. Picado, y luego la cifra."""
    ligera()
    mesa_nogal((0, 0, .04), gira=8, lado=1, luz=1.1)
    brillos((0, -.05, .02), .9, lado=1)
    frente((0, -.05, .02), 1.9, lado=1)
    for i, (s, x, y, g, w, h, t) in enumerate(((0, -.002, .052, 2, .062, .084, -.30), (2, -.056, .030, 24, .050, .066, -.08), (3, .056, .026, -24, .050, .066, .16), (1, .078, .076, -14, .050, .072, .36))):
        q = La.pagina(s, w, h, (x, y, 0), g, cae=84)
        La.levanta(q, t, .42)
    p = empleado("webs", (-.004, -.002, 0), 4)
    t = c.en("700€", si_no=1.3)
    anda(p["cabeza"], (0, 4, 30), (.30, 6, 34), (.55, 6, -34), (t - .05, 4, -34), (t + .16, -18, 0), (c.dura, -14, 4))
    precio(c, "700 €", (.004, -.062, 0), 5, t, .027, apoyo=26)
    sacude(rodada(c, (-.024, -.330, .205), (.002, .006, .030), 50, 9, (0, -.036, .024), empuje=.09, lado=.022), (t + .04, .0009))
    vivo(c)


def agencia(c):
    """La agencia, subida a un cajón con su bocina, y delante la gente de espaldas. A ras del público; en «800€», la cifra. Habla siempre hacia un lado: de frente, la bocina le tapa la cara."""
    ligera()
    mesa_nogal((0, .02, .05), gira=4, luz=1.15)
    brillos((0, .03, .06), 1.1)
    frente((0, .02, .05), 1.9)
    H = .040
    caja("cajon", (.128, .052, H), mueble("oak_veneer_01", .12, .62, .85, .05), (.004, .050, 0), (0, 0, -3), r=.0016)
    p = empleado("marketing", (-.037, .048, H), 8, base=False)
    t = c.en("800€", si_no=.9)
    precio(c, "800 €", (.026, .036, H), -4, t, .023)
    anda(p["cabeza"], (0, 10, 40), (.45, 14, 54), (.85, 10, 42), (c.dura, 12, 50))
    bota(p, .30, .006, .20), bota(p, t, .007, .22)
    uno, sitios = peon(.050), []
    for f, (n, y) in enumerate(((5, -.022), (4, -.056))):
        sitios += [((i - (n - 1) / 2) * .037 + .004 * math.sin(3 * i + f), y + .004 * math.cos(5 * i), 180 + 12 * math.sin(7 * i + f)) for i in range(n)]
    gente = [clona(uno, (x, y, 0), g) for x, y, g in sitios]
    uno.location.x = 9
    for i, q in enumerate(gente):
        bota(q, .08 + .11 * ((i * 4) % 9), .004 + .002 * (i % 3), .20)
    rodada(c, (.016, -.300, .100), (.002, .02, .058), 50, 6.3, (0, .040, .062), empuje=.10, lado=-.024)
    vivo(c)


def quitar(c):
    """Claude pasa corriendo por delante de las tres cifras y, con cada «todo», una cae de espaldas. Cámara baja y de lado."""
    ligera()
    mesa_nogal((0, 0, .03), gira=-10, luz=1.2)
    brillos((0, 0, .02), 1.2)
    frente((0, 0, .02), 2.0)
    T = [c.en("Todo", v, si_no=.46 + .3 * v) for v in (1, 2, 3)]
    T[2] = max(T[2], T[1] + .20)
    T = [t - .08 for t in T]  # la última tiene que llegar al suelo antes del corte
    L = [("500 €", -.004, -.034, .026), ("700 €", .014, .030, .027), ("800 €", .032, .096, .028)]
    for (s, x, y, a), t in zip(L, T):
        precio(c, s, (x, y, 0), 8, 0, a, sube=False, cae=t)
    p = claude((0, 0, 0), 0, .056)
    en = [(-.046, -.098), *[(x - .034, y - .026) for _, x, y, _ in L], (.030, .070)]
    q = [0, *[t + .02 for t in T], T[2] + .34]
    n = round(c.dura * FPS) + 2
    for f in range(n):  # va dando saltitos de una a otra
        t = f / FPS
        i = max(j for j, a in enumerate(q) if a <= t)
        A_, B_ = en[i], en[min(i + 1, len(en) - 1)]
        u = min(1, (t - q[i]) / (q[i + 1] - q[i])) if i + 1 < len(q) else 0
        clave(p, t, location=(A_[0] + (B_[0] - A_[0]) * u, A_[1] + (B_[1] - A_[1]) * u, .017 * 4 * u * (1 - u) + vibra(f)), rotation_euler=(rad(-8 * math.sin(math.pi * u)), rad(10 * math.sin(math.pi * u)), rad(38)))
    ritmo(p, "LINEAR")
    k = rodada(c, (-.024, -.375, .200), (.004, .018, .016), 50, 8, (0, -.020, .02), empuje=.08, lado=.020)
    sacude(k, *[(t + .17, .0013) for t in T])
    vivo(c)


def caja_(c):
    """Claude, en grande, se abre como una muñeca rusa: se parte por la cintura y de dentro salen los tres empleados. Abierta ya en el primer fotograma. De frente."""
    ligera()
    mesa_nogal((0, 0, .10), gira=5, luz=1.45, altura=.36)
    brillos((0, 0, .10), .6)
    m = matrioska((0, 0, 0), 0, .190)
    z = m["corte"]
    a = m["tapa"]
    n = round(c.dura * FPS) + 2
    for f in range(n):
        t = f / FPS
        u = A._suavon((t + .25) / 1.10)
        clave(a, t, location=(.004 * u, .006 * u, z + .080 * u + .0016 * math.sin(t * 4.2)), rotation_euler=(rad(-5 * u), rad(5 * u + 1.2 * math.sin(t * 3.1)), rad(-9 * (1 - u) + 1.5 * math.sin(t * 2.3))))
    ritmo(a, "LINEAR")
    r = .0142
    for i, (q, g) in enumerate((("webs", -90), ("editor", 150), ("marketing", 30))):
        p = empleado(q, (r * math.cos(rad(g)), r * math.sin(rad(g)) - .001, 0), (0, 14, -14)[i], base=False, bocina=False)
        p.scale = (.80,) * 3
        x, y = p.location.x, p.location.y
        sube, t0 = (.046, .062, .062)[i], (.0, .16, .34)[i]
        for f in range(n):
            t = f / FPS
            u = A._suavon((t - t0 + .22) / .55)
            b = .0050 * math.exp(-(t - t0 - .30) * 6) * math.sin((t - t0 - .30) * 16) if t > t0 + .30 else 0
            clave(p, t, location=(x, y, .010 + sube * u + b + vibra(f)))
        ritmo(p, "LINEAR")
        anda(p["cabeza"], (0, 0, (0, 20, -20)[i]), (t0 + .5, 8, (0, -26, 26)[i]), (t0 + 1.1, 2, (24, 10, -14)[i]), (t0 + 1.7, 4, (-20, -10, 16)[i]))
    rodada(c, (.020, -.655, .150), (.001, 0, .104), 54, 6.3, (0, -.020, .085), empuje=.10, lado=-.024)
    vivo(c)


def videos(c):
    """Bobinas de cine que cruzan rodando por tres carriles, sin parar, y Claude en medio mirándolas pasar. Tres cuartos."""
    ligera()
    mesa_nogal((0, .02, .03), gira=9, luz=1.25)
    brillos((0, 0, .04), 1.3)
    frente((0, 0, .03), 1.0)
    for j, (y, d, v, s, x0) in enumerate(((-.034, .044, .125, 1, -.215), (.030, .054, .105, -1, -.120), (.090, .062, .120, 1, -.250), (.150, .066, .100, -1, -.160))):
        for i in range(6):
            b = La.bobina(d, (0, y, 0), 0, ("plata", "laton", "plata")[(i + j) % 3], .55 + .12 * ((i * 2 + j) % 4))
            Fi.brilla(b["gira"])
            x = x0 + i * d * 1.32
            clave(b, 0, location=(x, y, 0)), clave(b, c.dura, location=(x + s * v * c.dura, y, 0))
            ritmo(b, "LINEAR")
            La.gira_rueda(b, 0, c.dura, -s * v * c.dura / (math.pi * d), "LINEAR")
    p = claude((-.010, -.078, 0), 6, .050)
    anda(p["cabeza"], (0, 0, -50), (.45, 2, 20), (.80, 0, -46), (1.25, 2, 34), (c.dura + .1, 0, -30))
    bota(p, .50, .005, .2)
    rodada(c, (.050, -.350, .150), (.002, .020, .024), 50, 6.3, (0, -.055, .030), empuje=.09, lado=-.030)
    vivo(c)


def pagamos(c):
    """Claude, en su peana con su placa, y a su lado lo que cuesta. En «700€» se levanta la cifra. Muy cerca, contrapicado."""
    mesa_nogal((0, 0, .04), gira=6, luz=1.15, lado=1)
    brillos((0, -.02, .02), 1, lado=1)
    frente((0, -.02, .02), 1.9, lado=1)
    t = c.en("700€", si_no=.55)
    p = claude((-.029, .008, 0), 10, .066, base=True)
    precio(c, "700 €", (.020, -.018, 0), -7, t, .0185)
    m = c.en("Claude", si_no=1.75)
    anda(p["cabeza"], (0, -8, 34), (t - .05, -10, 34), (t + .2, 0, 24), (m - .18, 2, 20), (m, 10, -6), (m + .3, 4, -4))
    bota(p, m - .10, .007, .22)
    rodada(c, (.030, -.290, .044), (-.002, 0, .040), 50, 5.6, (0, -.010, .040), empuje=.09, lado=-.018)
    vivo(c)


def balanza(c):
    """Lo que se paga pesa y baja el plato; en «valor» saltan al otro los agentes y la balanza se va de golpe para su lado. General, de frente."""
    ligera()
    mesa_nogal((0, 0, .09), gira=4, luz=1.7, altura=.44)
    brillos((0, 0, .10), 2.0)
    frente((0, 0, .10), 1.6)
    b = La.balanza((0, .0, 0), 0)
    for o in b.children_recursive:
        if o.type == "MESH":
            Fi.brilla(o)
    La.carga(b, "izq", *[Fi.torre(n, (x, y, .0008), semilla=i) for i, (n, x, y) in enumerate(((16, -.012, .004), (12, .000, -.010), (19, .002, .008), (10, .013, .000)))])
    v, a = c.en("valor", si_no=1.76), c.en("agentes", si_no=2.5)
    La.inclina(b, 0, -9), La.inclina(b, .01, -14, .9), La.inclina(b, v + .04, 14, max(.6, c.dura - v))
    for i, (x, y, t, g) in enumerate(((-.0145, -.003, v, 12), (.0135, -.002, v + .13, -10), (0, .013, v + .28, 0))):
        p = claude((0, 0, 0), g, .042)
        pega(b["der"], p)
        fin = Vector((x, y, .0008))
        N = 13
        for f in range(N + 1):
            u = f / N
            clave(p, t - (N - f) / FPS, location=fin + Vector((.150 * (1 - u), -.02 * (1 - u), .070 * 4 * u * (1 - u) + .03 * (1 - u))), rotation_euler=(0, rad(-16 * (1 - u)), rad(g)))
        ritmo(p, "LINEAR")
        anda(p["cabeza"], (t, 0, 20), (t + .4, 6, -8), (a, 4, 0), (a + .2, 14, 10 - 10 * i), (c.dura + .1, 6, 0))
    recorrido(c, (0, (-.050, -.780, .170), (-.016, 0, .108), (-.04, -.02, .09)), (v - .1, (-.030, -.740, .165), (-.012, 0, .108), (-.04, -.02, .09)), (v + .45, (.030, -.730, .150), (.002, 0, .104), (.05, -.02, .08)), (c.dura, (.034, -.710, .146), (.001, 0, .102), (.05, -.02, .07)), lente=54, f=6.3)
    vivo(c)


def quejando(c):
    """La gente en corro alrededor de una sola ficha, diciendo todos que no. Cenital que baja."""
    mesa_nogal((0, 0, .03), gira=-6, luz=1.2, lado=1)
    brillos((0, 0, .01), 1.2, lado=1)
    frente((0, 0, .015), 1.6, lado=1)
    uno = peon(.056)
    for i in range(5):
        a = rad(90 + 58 * (i - 2) + 5 * math.sin(3 * i))
        r = .047 + .003 * math.cos(5 * i)
        q = clona(uno, (r * math.cos(a), r * math.sin(a), 0), math.degrees(a) - 90)
        niega(q, 0, c.dura + .1, 26, 1.7 + .25 * (i % 3), -12, i * 1.9)
        e = q["entero"]
        for f in range(round(c.dura * FPS) + 2):
            s = f / FPS
            clave(e, s, rotation_euler=(rad(2 + 4 * math.sin(s * 7 + 2 * i)), 0, 0))
        ritmo(e, "LINEAR")
    uno.location.x = 9
    Fi.ficha_gira((0, -.006, 0), -.4, c.dura + 1.6, vueltas=11, tam=3.2)
    rodada(c, (.030, -.285, .232), (.002, .002, .024), 50, 6.3, (0, -.012, .034), empuje=.12, lado=-.030)
    vivo(c)


def final(c):
    """Claude subido a un taco, y los tres empleados delante aprendiendo de él, dando saltos. La cámara se abre."""
    mesa_nogal((0, 0, .05), gira=5, luz=1.25, canto=.30, con_ventana=-.30)
    brillos((0, 0, .03), .8)
    H = .040
    caja("taco", (.050, .042, H), mueble("oak_veneer_01", .10, .66, .9, .05), (0, .040, 0), (0, 0, 6), r=.0016)
    p = claude((0, .040, H), 0, .062)
    t = c.en("aprender", si_no=.3)
    bota(p, .02, .012, .30), bota(p, .42, .010, .28), bota(p, .84, .010, .28)
    anda(p["cabeza"], (0, 0, -20), (.4, -8, 22), (.8, -8, -16), (c.dura + .1, 0, 4))
    for i, (q, x, y, g) in enumerate((("editor", -.050, -.012, 150), ("webs", .0, -.030, 176), ("marketing", .052, -.010, 208))):
        s = empleado(q, (x, y, 0), g, base=False, bocina=False)
        anda(s["cabeza"], (0, 10, 0), (.5, 16, 10 - 10 * i), (c.dura + .1, 10, 0))
        bota(s, t + .10 * i, .009, .24), bota(s, t + .46 + .10 * i, .007, .22)
    rodada(c, (.030, -.385, .140), (.000, .006, .046), 50, 5.6, (0, .030, .070), empuje=-.10, lado=.020)
    vivo(c)


def catapulta(c):
    """Los tres empleados caen a la vez en un lado de un balancín y las fichas del otro salen volando hacia la cámara. Empieza en el golpe. A ras de mesa."""
    ligera()
    mesa_nogal((0, 0, .05), gira=-8, luz=1.4)
    brillos((0, 0, .06), 1.8)
    frente((0, 0, .05), 1.0)
    h, w, t0 = .020, .190, .10
    ta = mueble("oak_veneer_01", .12, .66, .9, .05)
    torno("rodillo", [(0, -.024), (h * .5 - .001, -.024), (h * .5, -.023), (h * .5, .023), (h * .5 - .001, .024), (0, .024)], ta, (0, 0, h * .5), 64, (90, 0, 0))
    eje = padre("balancin", (0, 0, h))
    pega(eje, caja("tabla-balancin", (w, .046, .0050), ta, r=.0010))
    a = math.degrees(math.asin(h / (w / 2))) * .93
    for t, g in ((0, -a), (t0, -a), (t0 + .10, a), (t0 + .16, a - 2.2), (t0 + .22, a), (t0 + .27, a - .7), (t0 + .32, a)):
        clave(eje, t, rotation_euler=(0, rad(g), 0))
    ritmo(eje, "SINE")
    for i, (q, x, y) in enumerate((("webs", .024, -.008), ("editor", .046, .004), ("marketing", .070, -.004))):
        p = empleado(q, (x, y, .0050), (8, -4, -16)[i], base=False, bocina=False)
        pega(eje, p)
        for t, z in ((0, .055 + .006 * i), (t0, .0050), (t0 + .12, .0050), (t0 + .20, .0110), (t0 + .30, .0050)):
            clave(p, t, location=(x, y, z))
        ritmo(p, "QUAD", "EASE_IN")
        anda(p["cabeza"], (0, 14, 0), (t0 + .05, -14, 0), (t0 + .35, 22, 34), (c.dura + .1, 26, 30))
    r = np.random.default_rng(3)
    n = 90
    ca = r.integers(0, 6, n)
    P0 = np.stack([-.074 + r.uniform(-.017, .017, n), r.uniform(-.018, .018, n), .0088 + ca * Fi.E * 1.1], 1)
    v = np.stack([r.uniform(-.05, .17, n), r.uniform(-.30, .06, n), r.uniform(.30, .72, n)], 1)
    salpica(c, P0, t0 + .02, v, 1.1)
    sacude(rodada(c, (-.030, -.520, .066), (.004, 0, .074), 48, 6.3, (0, -.02, .05), empuje=.06, lado=.012), (t0 + .02, .0026))
    vivo(c)


def calderilla(c):
    """Un dominó de fichas que serpentea por la mesa y se viene hacia la cámara. Bajo, con mucho fondo."""
    ligera()
    mesa_nogal((0, 0, .02), gira=7, luz=1.4)
    brillos((0, 0, .01), 1.8)
    frente((0, 0, .01), 1.2)
    domino(c, ((-.090, .250), (.030, .205), (.085, .150), (.020, .095), (-.055, .050), (-.045, .000), (.015, -.035), (.034, -.078), (.004, -.118)))
    recorrido(c, (0, (-.010, -.300, .135), (.006, .060, .0), (.03, .10, .01)), (c.dura, (.012, -.275, .098), (.006, .020, .002), (.010, -.070, .012)), lente=50, f=5.0)
    vivo(c)


def sombra(c):
    """Claude, pequeño, delante de una pared; la lámpara le saca tres sombras enormes: las de los tres empleados, cada una a lo suyo. De frente."""
    mesa_nogal((0, 0, .04), gira=0, luz=.34, halo=0, contra=.5, relleno=.6)
    y = .115
    m = caja("pared-cerca", (1.6, .02, 1.0), liso("#B7A893", .92, relieve=.25, grano=90, mancha=.18, nombre="yeso"), (0, y + .01, -.01), r=0)
    caja("zocalo", (1.6, .008, .012), mueble("walnut_veneer", .2, .5, 1, .05), (0, y - .004, 0), r=.0012)
    p = claude((0, -.030, 0), 0, .048)
    f = foco((-.020, -.200, .012), (0, y, .070), 1.15, .007, 4000, nombre="lampara")
    f.visible_camera = f.visible_glossy = False
    quien = D.collections.new("proyectan")
    solo = D.collections.new("pared-sola")
    solo.objects.link(m)
    f.light_linking.receiver_collection, f.light_linking.blocker_collection = solo, quien
    otras = [o for o in D.objects if o.type == "LIGHT" and o is not f]
    abre = 1.05
    for i, (q, x) in enumerate((("editor", -.047), ("webs", -.007), ("marketing", .029))):
        s = empleado(q, (0, .010, .001), (0, 0, 62)[i], base=False)
        s.scale = (1.12,) * 3
        for o in s.children_recursive:
            if o.type in ("MESH", "CURVE"):
                quien.objects.link(o)
                o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        for k in range(round(c.dura * FPS) + 2):
            t = k / FPS
            u = 1 - (1 - min(1, (t + .16) / abre)) ** 3
            clave(s, t, location=((x - .004) * u, .010, .001 + .0035 * abs(math.sin(t * 5.2 + i * 1.1)) * u))
        ritmo(s, "LINEAR")
        anda(s["cabeza"], (0, 0, 0), (.6, (-12, 10, 8)[i], (24, -30, 6)[i]), (1.1, (4, -8, -6)[i], (-20, 26, -10)[i]), (1.6, (-12, 10, 10)[i], (20, -24, 8)[i]), (2.3, 0, 0))
    fuera = D.collections.new("no-proyectan")
    for o in quien.objects:
        fuera.objects.link(o)
    for q in fuera.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for l in otras:
        l.light_linking.blocker_collection = fuera
    foco((-.10, -.24, .16), (0, -.03, .025), .55, .05, 3800, nombre="cara")
    anda(p["cabeza"], (0, 0, -14), (.6, 6, 10), (1.2, 0, -12), (1.8, 6, 10), (2.4, 0, 0))
    bota(p, .30, .004, .2), bota(p, 1.45, .005, .2), bota(p, 1.80, .005, .2)
    rodada(c, (.012, -.455, .070), (.0, .02, .076), 50, 7.1, (0, .0, .05), empuje=.08, lado=-.016)
    vivo(c)
