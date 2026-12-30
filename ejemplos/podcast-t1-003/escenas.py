"""Las escenas de «cuatro modelos, cuatro personas». Cada función monta una y recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

La mesa y su luz salen de piezas/mesa.py; los muñecos con su placa y lo que se llena, se aplasta o se enciende, de piezas/cuatro.py.
Reglas de este vídeo: ninguna escena repite el encuadre de la anterior; del cielo solo caen los muñecos y las fichas.
"""
import math

from taller import *
from piezas.atrezzo import *
from piezas import atrezzo as A, excavadora as X, fichas as Fi, piscina as Pi
from piezas.cuatro import *
from piezas.fichas import brillos, ficha, ficha_gira, torre
from piezas.letrero import escrito
from piezas.mesa import ligera, mesa_nogal

rad = math.radians
from piezas.atrezzo import _suavon


def sobre(c):
    """Una pala de excavadora para abrir una carta: baja, la aplasta y salta el lacre. Picado corto, con la pala entrando por arriba."""
    mesa_nogal((0, 0, .02), gira=7)
    brillos((0, 0, .03), .5)
    s = sobre_lacrado((0, 0, 0), 9, .060, .042, .0084)
    t = .80
    aplasta(s, t - .02, .013)
    l = s["lacre"]
    a = l.location.copy()
    for q, en, g in ((0, a, (0, 0, 9)), (t, a, (0, 0, 9)), (t + .10, a + Vector((.008, -.022, .030)), (-150, 40, 40)), (t + .21, a + Vector((.015, -.038, .022)), (-290, 70, 80)), (t + .32, a + Vector((.019, -.047, -.0022)), (-364, 8, 110)), (t + .38, a + Vector((.020, -.049, .0010)), (-352, -5, 120)), (t + .44, a + Vector((.021, -.050, -.0024)), (-360, 0, 126))):
        clave(l, q, location=en, rotation_euler=[rad(x) for x in g])
    ritmo(l, "LINEAR")
    e = X.excavadora((-.266, .118, 0), 0, escala=1.75)
    for q, z, g in ((0, .112, -84), (.34, .058, -88), (.56, .064, -86), (t, .0010, -104), (t + .07, .0045, -103), (t + .14, .0010, -104), (c.dura, .0012, -104.4)):
        X.postura(e, q, **X.alcanza(e, (0, .004, z), g))
    for n in ("pluma", "balancin", "cazo", "torre"):
        for k in curvas(e[n].animation_data.action):
            for j, p in enumerate(k.keyframe_points):
                p.interpolation, p.easing = ("SINE", "EASE_OUT") if j < 1 else ("SINE", "EASE_IN_OUT") if j < 2 else ("QUAD", "EASE_IN")
    sacude(rodada(c, (.050, -.225, .150), (.002, -.014, .020), 56, 4.5, (0, -.012, .006), empuje=.06, lado=-.008), (t, .0032))


def cuatro(c):
    """Los cuatro caen uno detrás de otro junto al canto de la mesa, con la ventana al fondo. Plano general, algo por encima de sus ojos."""
    mesa_nogal((0, 0, .04), canto=.17, con_ventana=.30, gira=3, luz=1.25)
    brillos((0, -.03, .02), .6)
    escrito(c, "una _*persona*_ / distinta", (-.006, -.094), .0098, gira=-3, estira=2.2)
    for (q, x, y, g), t in zip((("haiku", -.046, -.040, 12), ("sonnet", .022, -.040, -6), ("fable", -.016, .026, 4), ("opus", .058, .014, -12)), (.06, .22, .38, .54)):
        p = quien(q, (x, y, 0), g)
        if q == "sonnet":
            p["birrete"].rotation_euler.z += rad(38)  # de canto, para no tapar al doctor
        cae(p, t, desde=.27, dura=.27, gira=(5, -4, 14), bote=.0014)
    sacude(rodada(c, (-.012, -.430, .128), (.004, -.014, .050), 54, 8.5, (0, -.056, .022), empuje=.07, lado=.014), (.06, .0006), (.22, .0007), (.38, .0009), (.54, .0010))


def haiku(c):
    """El chico de 15 años llega en monopatín y frena junto a su placa. Cámara a ras de mesa, mirando hacia arriba."""
    mesa_nogal((0, 0, .04), gira=9, contra=.8)
    brillos((0, -.03, .01), .7)
    cartela("haiku", (-.0170, -.022, 0), 8)
    p = quien("haiku", (0, .004, 0), 0, subido=True)
    rueda(p, 0, .72, (.013, .004, 0), desde=(-.050, .004, 0), sale="EASE_OUT", modo="CUBIC")
    anda(p["cabeza"], (.40, 0, 0), (.74, 0, 20), (1.05, 0, 20), (1.35, 2, -48))
    rodada(c, (.012, -.242, .0135), (.001, 0, .0385), 54, 5.6, (0, -.014, .030), empuje=.08, lado=-.010)


def sonnet(c):
    """La recién graduada lanza el birrete en «universidad». Picado: el birrete sube hacia la cámara y se le ve la cara."""
    mesa_nogal((0, 0, .03), gira=-8, lado=1, contra=.6)
    brillos((0, -.02, .01), .7)
    escrito(c, "de la / _*universidad*_", (.000, -.0385), .0066, gira=-4, estira=1.35)
    p = quien("sonnet", (0, 0, 0), 10)
    b, t = p["birrete"], c.en("universidad", si_no=1.0) - .10
    a, g = b.location.copy(), b.rotation_euler.copy()
    N = round((c.dura - t) * FPS) + 2
    for n in range(N + 1):
        s = n / FPS
        clave(b, t + s, location=a + Vector((.016 * s, .006 * s, .100 * s - .100 * s * s)), rotation_euler=(g.x - .9 * s, g.y + .5 * s, g.z + 6 * s))
    ritmo(b, "LINEAR")
    anda(p["cabeza"], (0, 4, -8), (t - .16, 4, -8), (t - .06, -6, -6), (t + .10, 16, -4), (c.dura, 20, -6))
    e = p["entero"]
    for q, z in ((t - .16, 0), (t - .05, -.0006), (t + .07, .0075), (t + .18, 0), (t + .24, .0012), (t + .30, 0)):
        clave(e, q, location=(0, 0, PEANA + max(0, z)))
    ritmo(e, "SINE")
    rodada(c, (.040, -.215, .200), (.002, -.010, .034), 58, 5.6, (0, -.022, .030), empuje=.07, lado=-.014)


def opus(c):
    """Macro de sus herramientas gastadas; en «trabajador» el foco pasa a él, que levanta la cabeza. La cámara se abre y baja la mirada."""
    mesa_nogal((0, 0, .04), gira=5)
    brillos((0, -.03, .03), .8)
    escrito(c, "años de / _*experiencia*_", (-.002, -.0455), .0070, gira=-3, estira=2.0)
    p = quien("opus", (-.013, .006, 0), 10)
    A.caja_herramientas(.034).location = (.033, -.012, 0)
    h = next(o for o in D.objects if o.name.startswith("caja-herramientas"))
    h.rotation_euler.z = rad(-24)
    t, x = c.en("trabajador", si_no=.9), c.en("experiencia", si_no=1.9)
    anda(p["cabeza"], (0, -16, 30), (t - .05, -16, 30), (t + .35, 0, 10), (x, 0, 10), (x + .3, 2, -6))
    k = (.031, -.022, .016)
    recorrido(c, (0, (.058, -.165, .070), (.029, -.010, .017), k), (t - .30, (.055, -.162, .067), (.028, -.010, .018), k), (t + .35, (.022, -.262, .118), (.003, -.006, .036), (-.012, -.008, .050)), (x - .10, (.020, -.258, .117), (.003, -.007, .036), (-.012, -.008, .050)), (x + .12, (.020, -.262, .121), (.007, -.008, .035), (-.008, -.026, .028)), (c.dura, (.016, -.254, .119), (.006, -.009, .035), (-.008, -.026, .028)), lente=58, f=6.3)


def fable(c):
    """El doctor: contrapicado, y se le enciende la lámpara de su lado."""
    mesa_nogal((0, 0, .05), luz=.62, gira=11, lado=1, contra=.8)
    brillos((0, -.02, .03), .8, lado=1)
    p = quien("fable", (0, 0, 0), -7)
    l = foco((-.20, -.12, .22), (0, 0, .060), .001, .07, 3700, nombre="su-lampara")
    for t, w in ((.06, .001), (.12, .62), (.18, .3), (.26, .85)):
        l.data.energy = w
        l.data.keyframe_insert("energy", frame=1 + t * FPS)
    anda(p["cabeza"], (0, -20, 16), (.30, -20, 16), (.85, -9, -6), (c.dura, -8, -9))
    rodada(c, (-.036, -.222, .026), (.001, 0, .0545), 56, 3.6, (0, -.014, .062), empuje=.10, lado=.014, sube=.004)


def calendario(c):
    """Por encima del hombro de Haiku: el calendario con su 14; en «mañana» se le clava una chincheta roja, y en «Haiku» él se vuelve y el foco pasa a su cara."""
    mesa_nogal((0, 0, .04), gira=6)
    k = A.calendario((14, 15), (.020, .040, 0), -10)
    m, h = c.en("mañana", si_no=1.5), c.en("Haiku", si_no=2.0)
    cara = next(o for o in k.children if o.name.startswith("cara"))
    q = chincheta(alto=.017)
    pega(cara, q)
    en = Vector((.0150, -.0195, .0066))
    for t, z in ((0, .40), (m - .10, .40), (m + .06, 0), (m + .09, .0010), (m + .12, 0)):
        clave(q, t, location=en + Vector((z * .20, z * .30, z)))
    ritmo(q, "LINEAR")
    g = cara.rotation_euler.x
    for t, d in ((m + .05, 0), (m + .09, -1.6), (m + .15, .8), (m + .22, 0)):
        clave(cara, t, rotation_euler=(g + rad(d), 0, 0))
    p = quien("haiku", (-.030, -.050, 0), 164, subido=True)
    rueda(p, 0, .62, (-.030, -.050, 0), desde=(-.074, -.062, 0), sale="EASE_OUT", modo="CUBIC")
    cartela("haiku", (.0115, -.056, 0), -6)
    anda(p["cabeza"], (.3, 0, 0), (.62, 8, -10), (m + .10, 8, -10), (m + .24, 4, -4), (h - .02, 4, -4), (h + .30, 0, -146), (c.dura, 2, -150))
    n, z = (.022, .030, .042), (-.012, -.060, .035)
    recorrido(c, (0, (-.012, -.272, .106), (.005, .0, .043), n), (m - .15, (-.018, -.284, .108), (.001, 0, .042), n), (h, (-.020, -.284, .108), (.000, 0, .042), n), (h + .32, (-.022, -.280, .106), (-.002, 0, .042), z), (c.dura, (-.024, -.272, .104), (-.003, 0, .042), z), lente=56, f=4.0)


def mensaje(c):
    """Desde arriba: el sobre se abre y asoma la carta; en «foto» cae plana una polaroid; en «Sonnet» ella mira hacia la cámara."""
    mesa_nogal((0, 0, .0), gira=-7, altura=.24)
    escrito(c, "una / _*foto*_", (-.028, -.067), .0096, gira=-6, estira=1.1)
    s = sobre_lacrado((.006, -.004, 0), 7, .068, .046, .0080, pegado=True)
    t, v, n = c.en("mensaje", si_no=.5), c.en("foto", si_no=1.4), c.en("Sonnet", si_no=1.9)
    abre(s, t - .16, t + .28, 172, .026)
    q = polaroid((.024, -.066, .0004), -13, ancho=.044)
    fin, g = q.location.copy(), q.rotation_euler.z  # llega volando bajo, por la derecha y desde fuera del cuadro: nunca pasa por delante del objetivo
    for d, m, z, a, b, k in ((-.34, 1.0, .046, 14, -20, 50), (-.20, .52, .040, 9, 16, 28), (-.08, .16, .020, -7, -9, 9), (.0, .02, .0015, 2, -2, 1), (.05, 0, .0010, -1, 0, 0), (.10, 0, 0, 0, 0, 0)):
        clave(q, v + .06 + d, location=fin + Vector((.135 * m, -.030 * m, z)), rotation_euler=(rad(a), rad(b), g + rad(k)))
    p = quien("sonnet", (-.032, .056, 0), 18)
    anda(p["cabeza"], (t, -6, 20), (t + .4, -10, 22), (v, -10, 22), (v + .3, -12, 6), (n - .05, -12, 6), (n + .24, 46, 6), (c.dura, 47, 4))
    recorrido(c, (0, (.006, -.072, .312), (.002, .006, 0)), (v, (.004, -.078, .335), (.000, .002, 0)), (c.dura, (-.002, -.082, .335), (-.002, .003, 0)), lente=52, f=6.3)


def lamina():
    """Una diapositiva bien diseñada: un círculo, tres barras y renglones de pega. No dice nada."""
    from math import cos, pi, sin
    P = A.Plancha(.084, .0622, "#F3EADB", 900)
    circulo = lambda x, y, r: [(x + r * cos(a * pi / 40), y + r * sin(a * pi / 40)) for a in range(80)]
    P.forma(circulo(.019, .002, .0165), "#C9603B").forma(circulo(.0245, -.0035, .0068), "#F3EADB")
    for i, (h, q) in enumerate(((.010, "#D9C7A6"), (.017, "#8FA39A"), (.026, "#22384A"))):
        x = -.033 + i * .0105
        P.forma([(x, -.021), (x + .008, -.021), (x + .008, -.021 + h), (x, -.021 + h)], q)
    P.raya(-.033, .021, -.006, .021, .0034, "#22384A").raya(-.033, .0145, -.013, .0145, .0014, "#9C9180")
    return P


def slides(c):
    """La lupa sobre los papeles de la investigación; en «slides» el foco pasa a la pantalla encendida, con Opus al lado."""
    mesa_nogal((0, 0, .04), luz=.8, gira=4)
    s = A.pantalla_cine((-.016, .062, 0), 5, ancho=.094, imagen=lamina(), fuerza=.75)
    e = s["lienzo"].active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    t, o = c.en("slides", si_no=1.0), c.en("Opus", si_no=1.7)
    for q, v in ((0, .34), (t - .12, .34), (t + .02, .72)):  # sin parpadeo: en un plano tan corto parece un fallo
        e.default_value = v
        e.keyframe_insert("default_value", frame=1 + q * FPS)
    foco((-.010, .040, .085), (.02, -.10, .02), .10, .07, 5200, nombre="reflejo-pantalla")
    A.papeles(18, (-.022, -.070, 0), 16, ancho=.050, alto=.066, con_clip=False)
    l = trae("magnifying_glass_01", (0, 0, 0), 0)

    def caja_de():
        bpy.context.view_layer.update()
        P = [w.matrix_world @ Vector(q) for w in l.children_recursive if w.type == "MESH" for q in w.bound_box]
        return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
    a, b = caja_de()
    fino = min(range(3), key=lambda i: b[i] - a[i])
    l.scale = tuple(q * .070 / max(b[i] - a[i] for i in range(3)) for q in l.scale)
    l.rotation_euler = ((rad(90), 0, 0), (rad(90), 0, 0), (0, 0, 0))[fino] if fino else (0, rad(90), 0)
    m = padre("lupa", (0, 0, 0))
    l.parent = m
    m.rotation_euler.z = rad(-52)
    a, b = caja_de()
    m.location = (-.010 - (a[0] + b[0]) / 2, -.080 - (a[1] + b[1]) / 2, .0068 - a[2])
    p = quien("opus", (.044, .022, 0), -14)
    anda(p["cabeza"], (0, 0, 40), (t, 0, 40), (t + .3, 3, 44), (o - .20, 3, 42), (o + .06, 0, -2))
    k = (-.014, -.084, .010)
    recorrido(c, (0, (-.030, -.232, .112), (-.012, -.068, .010), k), (t - .30, (-.024, -.236, .108), (-.011, -.066, .012), k), (t + .25, (.010, -.385, .084), (.010, .02, .066), (-.016, .060, .075)), (o - .15, (.010, -.372, .082), (.009, .02, .065), (-.016, .060, .075)), (o + .1, (.007, -.364, .080), (.002, .02, .062), (.038, .010, .060)), (c.dura, (.007, -.360, .080), (.002, .02, .062), (.038, .010, .060)), lente=54, f=3.2)


def atasco(c):
    """Opus, enredado en el ovillo rojo: tira, dice que no y se cae redondo. Macro bajo, con el ovillo enorme delante."""
    ligera()
    mesa_nogal((0, 0, .04), gira=-9, lado=1)
    brillos((0, -.02, .02), .6, lado=1)
    x, a0 = .0225, .022
    eje = padre("vuelco", (a0 - x, 0, 0))
    p = quien("opus", (x, 0, 0), 12)
    pega(eje, p)
    v = [(-.0212 * math.sin(a) * k, -.0208 * math.cos(a) * k, z) for a, z, k in [(math.radians(q), .017 + .030 * i / 26 + .0035 * math.sin(i * 1.9), 1.0 - .20 * i / 26) for i, q in enumerate(range(-40, 1040, 40))]]
    v = [(.034, -.040, .010), (.030, -.030, .008)] + v + [(-.012, -.018, .058), (-.004, -.0205, .066), (.012, -.016, .073), (.018, .004, .074)]
    pega(p["entero"], enredo([(a, b, z - PEANA) for a, b, z in v], .00105, pelos=500))
    o = ovillo((.047, -.054, 0), 20, radio=.0235, vueltas=130, grosor=.00105)
    n, q = c.en("no", si_no=1.1), c.en("consigue", si_no=1.5) - .12
    N = round(c.dura * FPS)
    for f in range(N + 2):
        t = f / FPS
        tira = math.sin(t * 2 * math.pi * 3.1) * min(1, t * 6) * (1 if t < n else max(0, 1 - (t - n) * 5))
        cae_ = min(1, max(0, (t - q) / .30)) ** 2.2
        bota = 5 * math.exp(-(t - q - .30) * 14) * abs(math.sin((t - q - .30) * 26)) if t > q + .30 else 0
        clave(eje, t, rotation_euler=(rad(1.5 * math.sin(t * 17) * abs(tira)), -rad(max(0, 4.0 * tira) + 94 * cae_ - bota), 0))
        clave(o["bola"], t, rotation_euler=(rad(9 * tira), rad(6 * tira - 8 * cae_), rad(7 * math.sin(t * 9))))
    ritmo(eje, "LINEAR"), ritmo(o["bola"], "LINEAR")
    anda(p["cabeza"], (0, -10, -16), (.35, -14, 14), (.7, -8, -18), (n, 0, 0), (n + .11, 0, 24), (n + .22, 0, -24), (n + .33, 0, 18), (q + .05, 2, 0), (q + .4, 2, 20))
    k = (.018, -.018, .045)
    sacude(recorrido(c, (0, (.066, -.205, .050), (.022, 0, .036), k), (q, (.056, -.200, .050), (.020, 0, .037), k), (q + .30, (.004, -.275, .078), (-.030, 0, .027), (-.045, -.018, .026)), (c.dura, (.002, -.270, .078), (-.030, 0, .027), (-.045, -.018, .026)), lente=48, f=4.5), (q + .30, .0016))


def experto(c):
    """Una ficha hunde el timbre, y el foco pasa del latón al doctor, que levanta la vista. Primer plano."""
    mesa_nogal((0, -.02, .03), luz=.8, gira=8)
    brillos((0, -.03, .04), 1)
    p = quien("fable", (.006, .066, 0), 2)
    k = A.timbre((-.004, -.036, 0), .050)
    t = .16
    toca(k, t)
    q, z = ficha((-.004, -.036, .0), (0, 0, 20), 1.35), .0345
    for s, en, g in ((0, (-.004, -.037, z + .128), (30, 10, 0)), (t, (-.004, -.036, z), (3, 0, 20)), (t + .05, (-.004, -.036, z - .0016), (0, 0, 22)), (t + .13, (.008, -.046, z + .006), (-110, 20, 60)), (t + .24, (.024, -.060, .018), (-250, 40, 110)), (t + .32, (.032, -.067, .0010), (-360, 0, 130)), (t + .38, (.034, -.069, .0040), (-350, 4, 140)), (t + .44, (.035, -.070, .0010), (-360, 0, 146))):
        clave(q, s, location=en, rotation_euler=[rad(a) for a in g])
    ritmo(q, "LINEAR")
    x = c.en("al", si_no=.7)
    anda(p["cabeza"], (0, -20, 14), (t + .10, -20, 14), (x, 4, 0), (c.dura, 6, -3))
    recorrido(c, (0, (.030, -.225, .074), (-.001, -.02, .036), (-.004, -.050, .030)), (t + .16, (.029, -.220, .074), (-.001, -.02, .038), (-.004, -.050, .030)), (x + .02, (.022, -.205, .080), (.003, .02, .060), (.006, .052, .072)), (c.dura, (.020, -.198, .081), (.003, .02, .062), (.006, .052, .072)), lente=56, f=2.8)


def crecen(c):
    """En fila de menor a mayor, que va creciendo hacia la cámara: contrapicado, y cada uno da su salto al pasarle el turno."""
    mesa_nogal((0, 0, .05), gira=-14, contra=.9)
    brillos((0, 0, .03), .6)
    for i, (q, x, y) in enumerate((("haiku", -.062, .088), ("sonnet", -.034, .046), ("opus", -.002, .004), ("fable", .037, -.043))):
        p = quien(q, (x, y, 0), 16)
        t = .12 + .22 * i
        salta(p, t, (x, y, 0), alto=.010 + .002 * i, dura=.24)
        anda(p["cabeza"], (t, -8, 0), (t + .12, 2, 0), (t + .32, -3, 12))
    recorrido(c, (0, (.052, -.285, .020), (-.006, 0, .048), (-.036, .036, .055)), (.55, (.060, -.280, .021), (.002, 0, .050), (-.010, -.010, .060)), (1.05, (.070, -.272, .023), (.012, 0, .052), (.037, -.057, .070)), (c.dura, (.073, -.264, .024), (.015, 0, .053), (.037, -.057, .070)), lente=48, f=5.6)


def montones(c):
    """Lo que gasta cada uno, a su lado: 1 ficha, 4, 10 y una torre más alta que el doctor. De frente y en picado; la cámara sube con la torre."""
    ligera()
    mesa_nogal((0, 0, .04), gira=4, contra=.6, canto=.20, con_ventana=-.43)
    brillos((0, -.04, .03), .9)
    escrito(c, "_*multiplica*_ / los tokens", (-.008, -.058), .0128, gira=-3, estira=2.1)
    for q, x, g in (("haiku", -.074, 9), ("sonnet", -.041, 5), ("opus", -.006, 2), ("fable", .060, -7)):
        quien(q, (x, .030, 0), g)
    torre(1, (-.070, -.010, 0), semilla=1)
    torre(4, (-.036, -.012, 0), semilla=2, cae=.08, cada=.05)
    torre(10, (.000, -.014, 0), semilla=4, cae=.16, cada=.03)
    torre(108, (.0275, .010, 0), desvio=.00030, semilla=9, cae=.18, cada=.0086)
    recorrido(c, (0, (.014, -.480, .176), (-.001, 0, .049), (0, -.016, .02)), (c.dura, (.006, -.460, .192), (-.001, 0, .064), (.02, -.010, .04)), lente=58, f=6.3)


def chupito(c):
    """Haiku y su chupito enano: con catorce fichas ya rebosa. Macro a ras de mesa, y el foco pasa de su cara al vasito."""
    ligera()
    mesa_nogal((0, 0, .03), gira=10)
    brillos((0, -.02, .02), 1)
    escrito(c, "un / _*chupito*_", (.0100, -.014), .0044, z=.0368, de_pie=True, gasta=.12)
    p = quien("haiku", (-.015, .002, 0), 14)
    t = c.en("chupito", si_no=.8)
    chupito_enano((.0165, -.018, 0), 0, t, 14, .030, c.dura - t + .3)
    anda(p["cabeza"], (0, -6, 10), (t - .3, -6, 10), (t - .1, -20, 34), (t + .55, -20, 34), (t + .75, 0, 2))
    recorrido(c, (0, (.020, -.166, .021), (.000, 0, .034), (-.010, -.014, .035)), (t - .25, (.020, -.162, .021), (.001, 0, .033), (-.010, -.014, .035)), (t + .05, (.019, -.158, .021), (.001, 0, .031), (.016, -.022, .012)), (c.dura, (.017, -.153, .022), (.001, 0, .030), (.016, -.022, .012)), lente=56, f=5.6)


def vaso(c):
    """Sonnet y su vaso, que le llega a la cintura. Picado: se ve por dentro cómo se llena."""
    ligera()
    mesa_nogal((0, 0, .03), gira=-6, lado=1, contra=.6)
    brillos((.01, -.02, .04), 1.1, lado=1)
    escrito(c, "un / _*vaso*_", (-.021, -.030), .0082, gira=-5, estira=1.6)
    p = quien("sonnet", (-.021, .016, 0), 12)
    t = c.en("un", si_no=.5)
    llena_de("vaso", (.020, -.018, 0), 10, t - .10, .28, c.dura - t + .5, .74)
    anda(p["cabeza"], (0, 0, 6), (t - .14, 0, 6), (t + .06, 14, 30), (t + .34, 14, 30), (c.dura, 2, 36))
    rodada(c, (.046, -.222, .164), (.000, -.006, .029), 56, 5.6, (.008, -.022, .036), empuje=.09, lado=-.012)


def cubo(c):
    """Opus y su cubo, más alto que él, que se colma. Contrapicado desde el suelo."""
    ligera()
    mesa_nogal((0, 0, .05), gira=7, contra=.9, luz=1.25)
    brillos((.03, 0, .10), 1.4)
    p = quien("opus", (-.036, -.024, 0), 10)
    t = c.en("un", si_no=.4)
    cubo_gigante((.028, .020, 0), 28, t - .24, .34, c.dura - t + .6)
    anda(p["cabeza"], (0, 0, 8), (t - .24, 0, 8), (t - .04, 9, 26), (c.dura, 9, 28))
    rodada(c, (-.030, -.258, .016), (.000, 0, .062), 40, 5.0, (-.030, -.036, .056), empuje=.09, lado=.012)


def excavadora(c):
    """El golpe: la pala sale de la piscina colmada, chorreando fichas, y debajo queda el azul vacío. General en picado y en tres cuartos, con la piscina delante y el doctor pequeño a un lado."""
    ligera()
    mesa_nogal((0, .06, .06), gira=4, altura=.46, luz=1.2)
    brillos((0, .05, .08), 1.5)
    escrito(c, "una / _*excavadora*_", (.012, -.150), .0172, gira=-3, estira=1.6)
    k, t = 1.45, c.en("excavadora", si_no=.7)
    p = Pi.piscina((0, 0, 0), 90)
    f = bano(p, .62, mueve=True)
    Pi.baja(f, 0, .62), Pi.baja(f, t - .26, .62), Pi.baja(f, t + .16, .02)
    n = f["fichas"]
    for i in range(8):  # y se lleva casi todas: el fondo queda azul
        Fi.cuenta(f, t - .20 + i * .045, round(n * (1 - i / 7) ** 1.3 + n * .035))
    H = .0452
    caja("taco", (.300, .170, H), mueble("walnut_veneer", .12, .62, .9, .08, 0, (.30, .5)), (-.055, .1035 + .085, 0), r=.0016)
    e = X.excavadora((-.074, .148, H), 0, escala=k)
    m = X.carga(e)
    for q in (m, colma(e)):
        Fi.cuenta(q, 0, 0), Fi.cuenta(q, t - .34, 0), Fi.cuenta(q, t - .22, q["fichas"])
    A_ = Vector((.020, .054, .168))
    for q, en, g, de in ((0, (.022, -.004, .022), -108, X.DIENTE), (t - .42, (.018, .010, .018), -118, X.DIENTE), (t - .20, (.016, .044, .070), -200, X.FONDO), (t + .05, A_ + Vector((0, 0, .004)), -224, X.FONDO), (t + .16, A_ - Vector((0, 0, .004)), -226, X.FONDO), (c.dura, A_, -226, X.FONDO)):
        X.postura(e, q, **X.alcanza(e, tuple(en), g, de=de))
    for n_ in ("pluma", "balancin", "cazo", "torre"):
        ritmo(e[n_], "SINE", "EASE_IN_OUT")
    chorrea(e, p, t - .16, c.dura, 560, tarda=1.1)
    d = quien("fable", (-.108, -.146, 0), 26)
    anda(d["cabeza"], (0, -8, 10), (t - .25, -8, 10), (t + .10, 6, 40), (c.dura, 7, 42))
    sacude(rodada(c, (-.100, -.675, .480), (-.004, .020, .076), 46, 6.3, (0, -.02, .07), empuje=.08, lado=.018), (t - .05, .0016))


def escalera(c):
    """Los cuatro en una escalera, y la tarea, un ovillo rojo delante de ellos: el que no puede se lo pasa al de arriba. La cámara sube con él."""
    mesa_nogal((0, 0, .07), gira=4)
    brillos((0, -.03, .06), .6)
    s = A.escalera(ancho=.044, fondo=.078, sube=.020)
    S = [Vector(s[f"sitio{i}"]) for i in range(4)]
    escrito(c, "_*abajo*_", (S[0].x - .001, S[0].y - .0398), .0056, z=S[0].z * .34, de_pie=True, gasta=.12)
    ps = [quien(n, tuple(S[i] + Vector((0, .018, 0))), 8 - 5 * i) for i, n in enumerate(("haiku", "sonnet", "opus", "fable"))]
    o = ovillo(radio=.0150)
    en = [tuple(q + Vector((.002, -.0215, 0))) for q in S]
    o.location = en[0]
    pasa = [c.en("Pasas", 1), c.en("Pasas", 2), c.en("Pasas", 3, si_no=c.dura - .7)]
    no = [c.en("consigue", 1), c.en("consigue", 2)]
    clave(o, 0, location=en[0])
    for i, t in enumerate(pasa):
        o.location = en[i]
        salta(o, t + .02, en[i + 1], alto=.030, dura=.40)
    for f in range(round(c.dura * FPS) + 2):  # rueda sobre sí mismo al saltar y, quieto, lo menean
        t = f / FPS
        g = sum(min(1, max(0, (t - q - .02) / .40)) for q in pasa) * 300
        clave(o["bola"], t, rotation_euler=(rad(3 * math.sin(t * 13)), rad(g + 5 * math.sin(t * 9)), rad(6 * math.sin(t * 7))))
    ritmo(o["bola"], "LINEAR")
    for i, q in enumerate(ps[:3]):  # lo mira, lo empuja dos veces, dice que no con la cabeza y mira al siguiente
        h, m = 0 if i == 0 else pasa[i - 1] + .36, pasa[i]
        z = no[i] - .25 if i < 2 else m - .5
        anda(q["cabeza"], (h, 0, 0), (h + .2, -18, 0), (z, -18, 0), (z + .12, -10, 24), (z + .24, -10, -24), (z + .36, -10, 20), (z + .48, -8, 0), (max(z + .54, m), 0, 24), (m + .3, 10, 36))
        w = q["entero"]
        for j, (d, a) in enumerate(((h + .22, 0), (h + .34, 7), (h + .46, 0), (h + .58, 8), (h + .70, 0))):
            if d < z:
                clave(w, d, rotation_euler=(rad(a), 0, w.rotation_euler.z))
        if w.animation_data:
            ritmo(w, "SINE")
        t0 = m + .42 if i < 2 else None  # y salta de alivio cuando ya no es suyo
        if t0 and t0 + .3 < c.dura:
            salta(q, t0, tuple(q.location), alto=.006, dura=.22)
    anda(ps[3]["cabeza"], (pasa[2] + .1, 0, -14), (pasa[2] + .45, -16, 0))
    cerca = lambda i, d, z, h=.055: ((S[i].x + .026, -d, S[i].z + h), (S[i].x + .010, 0, S[i].z + z), (S[i].x, -.018, S[i].z + .030))
    recorrido(c, (0, *cerca(0, .270, .034, .034)), (pasa[0], *cerca(0, .250, .034, .034)), (pasa[0] + .55, *cerca(1, .285, .036, .045)), (pasa[1], *cerca(1, .268, .036, .045)), (pasa[1] + .55, *cerca(2, .300, .038, .055)), (pasa[2] - .05, *cerca(2, .288, .038, .055)), (pasa[2] + .55, (.006, -.545, .096), (.000, 0, .074), (.050, -.02, .115)), (c.dura, (.006, -.525, .096), (.000, 0, .075), (.050, -.02, .115)), lente=54, f=3.6)


def advisor(c):
    """El interruptor de latón: baja la palanca y se enciende el rótulo. De frente, llenando el cuadro."""
    mesa_nogal((0, 0, .04), luz=.55, gira=6, contra=.7)
    brillos((0, -.02, .04), 1.1)
    i = interruptor("ADVISOR", (0, 0, 0), 5, cae=10)
    enciende_rotulo(i, c.en("Advisor", si_no=.2) + .04)
    rodada(c, (.014, -.240, .030), (0, 0, .041), 58, 4.0, (0, -.004, .050), empuje=.10)


def obreros(c):
    """Los que ejecutan: por turnos, uno manda un bloque y luego el otro, y el último queda torcido. Desde arriba, y la cámara baja hasta ellos."""
    ligera()
    mesa_nogal((0, 0, .04), gira=-5, contra=.6)
    escrito(c, "menos / _*caros*_", (.000, -.058), .0085, gira=-4, estira=1.7)
    s = A.torre(8, (0, .004, 0), 28)
    h, n = quien("haiku", (-.050, -.004, 0), 30), quien("sonnet", (.052, .0, 0), -28)
    # lo que espera, en dos montoncitos cruzados: de arriba abajo, en el orden en que se lo van llevando (desvío, giro y piso)
    PILA = ((0, 0, 24, 2), (0, .0125, 0, 1), (0, -.0125, 0, 1), (.0125, 0, 90, 0), (-.0125, 0, 90, 0))
    CEN = ((-.0405, -.061, 14), (.0425, -.057, -12))
    turnos = list(range(15, 24))
    paso = (c.dura - .75) / len(turnos)
    for j, i in enumerate(turnos):
        b = s[f"bloque{i}"]
        q, w = j % 2, j // 2
        fin, g = b.location.copy(), b.rotation_euler.copy()
        dx, dy, dg, piso = PILA[w]
        cx, cy, cg = CEN[q]
        z = Matrix.Rotation(rad(cg), 4, "Z") @ Vector((dx, dy, 0)) + Vector((cx, cy, 0))
        m = Matrix.Rotation(-rad(28), 4, "Z") @ Vector((z.x, z.y - .004, 0))  # del mundo a la torre
        ini, gi = Vector((m.x, m.y, piso * .00702)), rad(cg + dg - 28)
        gi += round((g.z - gi) / math.pi) * math.pi  # el giro más corto: un listón es igual del derecho que del revés
        t = .10 + j * paso
        if i == turnos[-1]:  # el último, torcido
            g.z += rad(17)
            fin += Vector((.004, -.003, 0))
        clave(b, 0, location=ini, rotation_euler=(0, 0, gi))
        N = 9
        for k in range(N + 1):
            u = k / N
            a = u * u * (3 - 2 * u)
            alto = max(fin.z + .016, .03)
            clave(b, t + k / FPS, location=(ini.x + (fin.x - ini.x) * a, ini.y + (fin.y - ini.y) * a, ini.z + (fin.z - ini.z) * a + (alto - fin.z * .5) * 4 * u * (1 - u) * .8), rotation_euler=(rad(-18) * math.sin(u * math.pi), 0, gi + (g.z - gi) * a))
        ritmo(b, "LINEAR")
    for p, q, w in ((h, 0, "Haiku"), (n, 1, "Sonnet")):
        r = p["entero"].rotation_euler.z
        cl, gz = [(0, 0)], []
        for j in range(q, len(turnos), 2):
            t = .10 + j * paso
            cl += [(max(.01, t - .10), 0), (t + .03, 13), (t + .22, 0)]
            gz += [(t - .05, -12, 0), (t + .18, 8, 14 * (1 if q == 0 else -1))]
        for t, a in cl:
            clave(p["entero"], t, rotation_euler=(rad(a), 0, r))
        ritmo(p["entero"], "SINE")
        t = c.en(w, si_no=c.dura - .6)
        anda(p["cabeza"], *[z for z in gz if z[0] < t - .1], (t, 4, 0), (t + .2, 10, -14 if q == 0 else 14))
    recorrido(c, (0, (.030, -.255, .310), (0, -.020, .010), (0, 0, .040)), (c.dura * .55, (.026, -.300, .240), (0, -.018, .018), (0, -.02, .030)), (c.dura, (.014, -.345, .165), (.002, -.012, .026), (0, -.028, .030)), lente=52, f=6.3)


def hilo(c):
    """Haiku, de espaldas y con el ovillo delante, llama por el teléfono de vasos: el hilo se tensa y tiembla hasta el doctor, y el foco va y vuelve por él."""
    ligera()
    mesa_nogal((0, .03, .04), gira=8)
    brillos((0, .10, .03), .6)
    a, b = (.004, -.040, .0185), (.012, .092, .0185)
    ll, i, m = c.en("llaman", si_no=.3), c.en("inteligentes", si_no=1.2), c.en("Cuando", si_no=1.8)
    telefono(a, b, c, .008, t_tensa=(ll - .05, ll + .25), late=(ll + .25, i - .35))
    h, f = quien("haiku", (-.030, -.062, 0), 150), quien("fable", (.016, .150, 0), -4)
    o = ovillo((.030, -.080, 0), 10, radio=.0165)
    for k in range(round(c.dura * FPS) + 2):
        t = k / FPS
        clave(o["bola"], t, rotation_euler=(rad(2 * math.sin(t * 11)), rad(3 * math.sin(t * 7) + (18 * _suavon((t - m) / .3))), 0))
    ritmo(o["bola"], "LINEAR")
    anda(h["cabeza"], (0, -10, 0), (ll - .1, -10, 0), (ll + .15, 6, 8), (m, 6, 8), (m + .3, -16, 62), (c.dura, -16, 64))
    anda(f["cabeza"], (0, -10, -30), (i - .30, -10, -30), (i + .05, 8, 0), (m + .3, 8, 0), (c.dura, 2, 4))
    H, F, O = (-.026, -.074, .055), (.016, .134, .078), (.032, -.084, .014)
    recorrido(c, (0, (.026, -.315, .092), (-.004, 0, .038), H), (i - .35, (.022, -.305, .092), (-.004, 0, .040), H), (i + .05, (.018, -.290, .092), (.000, .02, .044), F), (m, (.016, -.284, .092), (.000, .02, .044), F), (m + .35, (.020, -.285, .090), (-.002, 0, .037), O), (c.dura, (.020, -.275, .088), (-.002, 0, .035), O), lente=50, f=3.6)


def final(c):
    """La mesa entera desde arriba: la cámara sube desde ellos y aparece todo lo que ha salido."""
    ligera()
    mesa_nogal((0, 0, 0), gira=3, luz=2.3, altura=.85, sombra=1)
    brillos((0, 0, .03), 2)
    escrito(c, "sobre _IA_ / _*humana*_", (.016, -.140), .0200, gira=-3, estira=1.25)
    for (q, x), g in zip((("haiku", -.054), ("sonnet", -.018), ("opus", .019), ("fable", .058)), (12, 5, -4, -10)):
        quien(q, (x, -.040 - .008 * (q in ("sonnet", "opus")), 0), g)
    e = A.escalera(ancho=.034, fondo=.042, sube=.017)
    e.location, e.rotation_euler.z = (-.074, .092, 0), rad(10)
    p = Pi.piscina((.080, .120, 0), -7)
    bano(p, .0)
    p.scale = (.62,) * 3
    X.excavadora((-.050, .225, 0), -24, escala=.95)
    A.calendario((14,), (-.112, .010, 0), 18)
    sobre_lacrado((.116, -.020, 0), -14, .050, .035, .0068)
    polaroid((.112, -.076, 0), 12, ancho=.036)
    telefono((-.122, -.064, .0165), (-.072, -.082, .0165), c, .004, t_tensa=(0, .1))
    ovillo((-.098, -.140, 0), 30, radio=.0150)
    chupito_enano((.078, -.100, 0), 0, -3)
    sueltas((-.02, .020), (.040, .012), (.090, -.120), (-.085, -.048), (.02, .044), (.128, -.128), (.0, .215), (.05, .250), (-.030, .058), (.146, .030))
    recorrido(c, (0, (.006, -.175, .215), (0, -.030, .034)), (c.dura * .88, (.004, -.560, .800), (0, .030, .0)), (c.dura, (.004, -.565, .815), (0, .031, .0)), lente=56, f=8)


def caras(c):
    """Los cuatro ya puestos: la cámara pasa a ras por sus caras, de Haiku a Fable."""
    mesa_nogal((0, 0, .06), gira=6)
    brillos((0, -.02, .03), .6)
    L = [("haiku", -.063, .012), ("sonnet", -.023, .004), ("opus", .019, -.002), ("fable", .063, -.004)]
    for i, (q, x, y) in enumerate(L):
        p = quien(q, (x, y, 0), 6 - 3 * i)
        t = .02 + .28 * i
        anda(p["cabeza"], (t, -8, 22), (t + .30, 0, -6))
    N = min(c.dura, 1.12)
    recorrido(c, (0, (-.050, -.215, .044), (-.046, 0, .040), (-.050, -.008, .050)), (N, (.050, -.235, .058), (.042, 0, .053), (.058, -.018, .070)), (max(N + .1, c.dura), (.053, -.230, .059), (.043, 0, .054), (.058, -.018, .070)), lente=52, f=4.0)


def mitad(c):
    """Un bosque de torres de fichas; una regla de madera barre la mitad y la cámara se queda con las que quedan."""
    ligera()
    mesa_nogal((0, 0, .03), gira=5)
    brillos((0, 0, .03), 1)
    r = random.Random(3)
    t0, dura = .06, 1.45
    tabla = caja("tabla", (.0045, .084, .060), mueble("oak_veneer_01", .12, .8), r=.0008)
    en = lambda s: .078 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (s - t0) / dura))) - .0002
    for n in range(round(c.dura * FPS) + 2):
        s = n / FPS
        clave(tabla, s, location=(en(s) + .0001 * (n % 2), .006, .0004))
    ritmo(tabla, "LINEAR")
    k = 0
    for f, y in enumerate((-.018, -.003, .012, .027)):
        for i in range(6):
            x = (i - 2.5) * .0132 + r.uniform(-.0009, .0009) + (.0020 if i > 2 else -.0020)
            q = torre(r.randint(19, 27) + 4 * f, (x, y + r.uniform(-.0012, .0012), 0), semilla=k)
            k += 1
            if i > 2:  # las de la derecha esperan a que la tabla llegue, se inclinan un poco y se van delante
                hueco = .0078 + (i - 3) * .0106
                for n in range(round(c.dura * FPS) + 2):
                    d = en(n / FPS) + hueco - x
                    clave(q, n / FPS, location=(x + max(0, d), y, 0), rotation_euler=(0, rad(-min(7, max(0, d) * 900)), 0))
    recorrido(c, (0, (.036, -.250, .110), (.002, .004, .026), (0, -.022, .030)), (t0 + .1, (.034, -.248, .110), (.002, .004, .026), (0, -.022, .030)), (c.dura, (-.002, -.222, .098), (-.013, .004, .028), (-.018, -.020, .032)), lente=56, f=5)


def foco_(c):
    """Primero el chupito, enorme y nítido. La cámara se retira y detrás hay una excavadora."""
    ligera()
    mesa_nogal((0, 0, .04), gira=6, canto=.34, con_ventana=.20)
    brillos((0, -.04, .04), 1.1)
    llena_de("chupito", (-.006, -.115, 0), 10, -9, .1, .1, .74, quietas=999)
    e = X.excavadora((-.072, .070, 0), -30, escala=1.35)
    t = c.en("excavadora", si_no=1.6)
    for q, z, g in ((0, .135, -128), (t - .15, .130, -129), (t + .22, .004, -108), (t + .29, .008, -107), (t + .36, .004, -108)):
        X.postura(e, q, **X.alcanza(e, (.084, -.020, z), g))
    u = c.en("chupito", si_no=1.0)
    n = (-.006, -.124, .016)
    sacude(recorrido(c, (0, (.018, -.235, .036), (-.004, -.105, .019), n), (u - .60, (.017, -.228, .036), (-.004, -.105, .019), n), (u + .02, (.046, -.610, .132), (-.020, 0, .076), (-.004, -.06, .03)), (c.dura, (.040, -.585, .126), (-.019, 0, .076), (.0, -.03, .04)), lente=44, f=5.0), (t + .22, .0022))


def mediodia(c):
    """La esfera del despertador llega a las doce; la cámara baja y el foco pasa a la última ficha, que gira delante hasta caerse."""
    mesa_nogal((0, 0, .04), gira=5)
    brillos((0, -.04, .03), 1.1)
    k = trae("alarm_clock_01", (-.004, .040, 0), gira=0, alto=.105)
    for o in list(k.children_recursive):
        if o.type == "MESH" and any("glass" in (m.name.lower() if m else "") for m in o.data.materials) and len(o.data.materials) == 1:
            D.objects.remove(o)
    for m in D.materials:
        if "glass" in m.name.lower() and m.node_tree and "Principled BSDF" in m.node_tree.nodes:
            a = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
            for l in list(a.links):
                m.node_tree.links.remove(l)
            a.default_value = .0
    foco((-.05, -.20, .16), (-.004, .03, .055), .55, .10, 5200, nombre="esfera")
    t = c.en("mediodía", si_no=.1) + .40
    bpy.context.view_layer.update()
    for n, vueltas in (("minute_hand", 1), ("houd_hand", 1 / 12)):  # el modelo no viene en hora: se mide dónde apunta cada aguja y se lleva a las doce
        h = D.objects[n]
        o = h.matrix_world.translation.copy()
        p = max((h.matrix_world @ v.co - o for v in h.data.vertices), key=lambda q: q.length)
        eje = padre("eje-" + n, tuple(o))
        bpy.context.view_layer.update()
        w = h.matrix_world.copy()
        h.parent = eje
        h.matrix_world = w
        doce = -math.atan2(p.x, p.z)  # girar sobre Y en positivo es ir con las agujas, visto de frente
        clave(eje, 0, rotation_euler=(0, doce - rad(84) * vueltas, 0))
        clave(eje, t, rotation_euler=(0, doce, 0))
        ritmo(eje, "CUBIC", "EASE_IN_OUT")
    ficha_gira((.012, -.050, 0), 0, c.dura - .45, vueltas=8, tam=2.3)
    x = c.en("tokens", si_no=1.0)
    n = (.012, -.052, .010)
    recorrido(c, (0, (.018, -.268, .084), (-.002, 0, .064), (-.004, .020, .058)), (t, (.018, -.260, .082), (-.002, 0, .063), (-.004, .020, .058)), (x + .05, (.022, -.246, .062), (.003, 0, .050), n), (c.dura, (.022, -.236, .060), (.004, 0, .047), n), lente=54, f=3.2)
