"""La mesa de las miniaturas: tablas de nogal viejo de verdad (cada una su pieza, con su junta), arañadas y con el barniz comido, y la luz de una ventana que la barre de lado.

  tablero(...)       solo la mesa: tablas, juntas y, si se quiere, el canto de atrás
  mesa_nogal(...)    la mesa con su luz y su fondo: lo que sustituye a plato("nogal")
  ventana(...)       una ventana de cuarterones, al fondo, para que la cámara la desenfoque
"""
import math
import random

from taller import *
from taller import _img, _nuevo

_veta = {}


def _mat(N, L, op, a, b=None, sujeta=False):
    n = N.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, sujeta
    for i, q in enumerate((a, b)):
        if q is None:
            continue
        if isinstance(q, (int, float)):
            n.inputs[i].default_value = q
        else:
            L.new(q, n.inputs[i])
    return n.outputs[0]


def _rampa(N, L, v, a, b, c=0.0, d=1.0):
    q = N.new("ShaderNodeMapRange")
    q.interpolation_type = "SMOOTHSTEP"
    for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        q.inputs[k].default_value = x
    L.new(v, q.inputs["Value"])
    return q.outputs[0]


def nogal_viejo(mide=.42, oscuro=.30, satura=.80, desgaste=1.0):
    """Nogal hondo a escala de miniatura: la veta de una foto, cada tabla con un trozo distinto de ella, y encima lo que hacen los años: arañazos finos en dos sentidos, el canto de cada tabla comido y el barniz a manchas."""
    m, t, N, L, b = _nuevo("nogal-viejo")
    c, o = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeObjectInfo")
    azar = o.outputs["Random"]
    # cada tabla coge otro trozo de la foto
    s = N.new("ShaderNodeCombineXYZ")
    L.new(_mat(N, L, "MULTIPLY", azar, 7.3), s.inputs[0]), L.new(_mat(N, L, "MULTIPLY", azar, 19.7), s.inputs[1])
    v = N.new("ShaderNodeVectorMath")
    L.new(c.outputs["Object"], v.inputs[0]), L.new(s.outputs[0], v.inputs[1])
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / mide,) * 3
    L.new(v.outputs[0], mp.inputs["Vector"])
    d = ACT / "texturas" / "wood_table_worn"
    im = {k: _img(t, d / f"{k}.jpg", k != "color") for k in ("color", "normal", "rugoso")}
    for i in im.values():
        L.new(mp.outputs[0], i.inputs[0])

    def ruido(escala, vec=None, det=3, gira=0, estira=(1, 1, 1)):
        q = N.new("ShaderNodeMapping")
        q.inputs["Rotation"].default_value, q.inputs["Scale"].default_value = (0, 0, math.radians(gira)), estira
        L.new(v.outputs[0], q.inputs["Vector"])
        r = N.new("ShaderNodeTexNoise")
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = escala, det
        L.new(q.outputs[0], r.inputs["Vector"])
        return r.outputs[0]

    # el tono: la foto, más oscura, y cada tabla un pelo distinta
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Saturation"].default_value = satura
    L.new(_mat(N, L, "MULTIPLY", _mat(N, L, "ADD", _mat(N, L, "MULTIPLY", azar, .55), .72), oscuro), h.inputs["Value"])
    L.new(im["color"].outputs[0], h.inputs["Color"])
    # la fibra del nogal: hebras oscuras a lo largo de la tabla
    hebra = _rampa(N, L, ruido(1, det=5, estira=(14, 420, 1)), .38, .62, .55, 1.12)
    # arañazos: rayas finas en dos sentidos, solo a ratos
    donde = _rampa(N, L, ruido(9, det=2), .46, .66)
    r1 = _rampa(N, L, ruido(1, det=1, gira=24, estira=(9, 620, 1)), .675, .715)
    r2 = _rampa(N, L, ruido(1, det=1, gira=-52, estira=(12, 760, 1)), .685, .725)
    raya = _mat(N, L, "MULTIPLY", _mat(N, L, "MAXIMUM", r1, r2), donde)
    # el canto comido: a menos de 3 mm de la junta y a mordiscos
    y = N.new("ShaderNodeSeparateXYZ")
    L.new(c.outputs["Object"], y.inputs[0])
    w = N.new("ShaderNodeSeparateColor")
    L.new(o.outputs["Color"], w.inputs[0])
    borde = _mat(N, L, "SUBTRACT", w.outputs[0], _mat(N, L, "ABSOLUTE", y.outputs[1]))
    canto = _mat(N, L, "MULTIPLY", _rampa(N, L, borde, .0001, .0021, 1, 0), _rampa(N, L, ruido(120, det=5), .47, .64))
    # calvas: manchas donde ya no queda barniz
    calva = _mat(N, L, "MULTIPLY", _rampa(N, L, ruido(26, det=6, estira=(.45, 1.6, 1)), .60, .70), _rampa(N, L, ruido(300, det=3, estira=(.12, 1, 1)), .48, .56))
    claro = _mat(N, L, "MULTIPLY", _mat(N, L, "MAXIMUM", _mat(N, L, "MAXIMUM", _mat(N, L, "MULTIPLY", raya, .55), canto), _mat(N, L, "MULTIPLY", calva, .5)), .62 * desgaste, True)
    f = N.new("ShaderNodeMix")
    f.data_type, f.blend_type = "RGBA", "MULTIPLY"
    f.inputs[0].default_value = 1
    g = N.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(hebra, g.inputs[i])
    L.new(h.outputs[0], f.inputs[6]), L.new(g.outputs[0], f.inputs[7])
    e = N.new("ShaderNodeMix")
    e.data_type = "RGBA"
    L.new(claro, e.inputs[0]), L.new(f.outputs[2], e.inputs[6])
    e.inputs[7].default_value = rgb("#8F7355")
    L.new(e.outputs[2], b.inputs["Base Color"])
    # el brillo: barniz viejo, a ratos pulido y a ratos mate
    bri = _mat(N, L, "ADD", _rampa(N, L, im["rugoso"].outputs[0], .55, .90, .26, .46), _rampa(N, L, ruido(16, det=4), .35, .65, -.04, .16))
    L.new(_mat(N, L, "ADD", bri, _mat(N, L, "MULTIPLY", claro, .35), True), b.inputs["Roughness"])
    # el relieve: la veta de la foto, la fibra y los arañazos hundidos
    n = N.new("ShaderNodeNormalMap")
    n.inputs["Strength"].default_value = .7
    L.new(im["normal"].outputs[0], n.inputs["Color"])
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .5, .00025
    L.new(_mat(N, L, "SUBTRACT", _mat(N, L, "MULTIPLY", hebra, .6), raya), z.inputs["Height"])
    L.new(n.outputs[0], z.inputs["Normal"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def tablero(en=(0, 0), gira=0, canto=None, ancho=(.056, .078), semilla=5, largo=1.7, delante=1.0, detras=1.7, junta=.0011):
    """Tablas a lo largo de x, con su junta. `canto`: a cuántos metros por detrás de `en` se acaba la mesa (None = no se ve el final). `gira`: grados, para que las juntas no salgan paralelas al cuadro."""
    r, m = random.Random(semilla), nogal_viejo()
    p = D.objects.new("mesa", None)
    bpy.context.scene.collection.objects.link(p)
    p.location, p.rotation_euler = (en[0], en[1], 0), (0, 0, math.radians(gira))
    y, fin, k = (canto if canto is not None else detras), -delante, 0
    tope = y
    while y > fin:
        w = r.uniform(*ancho)
        x0 = r.uniform(-.03, .03)
        o = caja(f"tabla-{k}", (2 * largo, w - junta, .022), m, en=(x0, y - w / 2, -.022 - r.uniform(0, .00025)), r=.0011)
        o.color = ((w - junta) / 2, 0, 0, 1)
        o.parent = p
        y -= w
        k += 1
    q = caja("bajo-mesa", (2 * largo, tope - fin - .004, .03), liso("#0B0806", .9, nombre="bajo-mesa"), en=(0, (tope + fin) / 2 - .002, -.056), r=0)
    q.parent = p
    return p


def _luz(color, fuerza, nombre):
    m, t, N, L, b = _nuevo(nombre)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*color[:3], 1), fuerza
    return m, N, L, b


def ventana(en=(0, 1.9, -.15), ancho=.95, alto=1.25, hojas=(2, 3), fuerza=1.6, gira=0, color="#B9C8C4", marco="#C9C4B8"):
    """Una ventana con sus cuarterones y, detrás, un jardín que solo es una mancha: de fondo, desenfocada."""
    p = D.objects.new("ventana", None)
    bpy.context.scene.collection.objects.link(p)
    p.location, p.rotation_euler = en, (0, 0, math.radians(gira))
    m, N, L, b = _luz(rgb(color), fuerza, "jardin")
    c, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise")
    r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = 5, 3
    L.new(c.outputs["Object"], r.inputs["Vector"])
    q = N.new("ShaderNodeValToRGB")
    e = q.color_ramp.elements
    e[0].position, e[0].color = .36, rgb("#4E6152")
    e[1].position, e[1].color = .62, rgb(color)
    L.new(r.outputs[0], q.inputs[0]), L.new(q.outputs[0], b.inputs["Emission Color"])
    v = caja("jardin", (ancho, .004, alto), m, en=(0, .03, 0), r=0)
    w = liso(marco, .5, nombre="marco")
    g = .045
    q = [caja("marco", (g if i in (0, hojas[0]) else g * .55, .03, alto + g), w, en=(-ancho / 2 + ancho * i / hojas[0], 0, -g / 2), r=.002) for i in range(hojas[0] + 1)]
    q += [caja("marco", (ancho + g, .032, g if i in (0, hojas[1]) else g * .55), w, en=(0, 0, alto * i / hojas[1] - g / 2), r=.002) for i in range(hojas[1] + 1)]
    q.append(caja("repisa", (ancho + .3, .12, .03), w, en=(0, -.05, -.05), r=.004))
    for o in [v, *q]:
        o.parent = p
    return p


def mesa_nogal(hacia=(0, 0, .03), luz=1.0, lado=-1, gira=5, canto=None, con_ventana=None, halo=1.0, sombra=1.0, altura=.34, semilla=5, relleno=1.0, contra=1.0, **k):
    """La mesa de nogal viejo con la luz de una ventana baja a un lado. Sustituye a plato("nogal").

    hacia        a dónde apunta la luz: el protagonista
    lado         −1, la ventana está a la izquierda; 1, a la derecha
    gira         grados que se tuerce la mesa respecto al cuadro (las juntas en diagonal)
    canto        metros por detrás de `hacia` donde se acaba la mesa (None: no se ve)
    con_ventana  x de la ventana que se ve desenfocada al fondo (None: pared a oscuras con su halo)
    altura       lo alta que está la luz: baja, sombras largas
    """
    x, y, z = hacia
    p = tablero((x, y), gira, canto, semilla=semilla, **k)
    luz *= 1.0
    if con_ventana is None:
        caja("pared", (6, .02, 3), liso("#3A2F28", .95, relieve=.15, grano=60, mancha=.3, nombre="pared"), en=(x, y + 1.75, -.6), r=0)
        if halo:
            foco((x + lado * .50, y + 1.25, z + .85), (x + lado * .10, y + 1.74, z + .30), 5.0 * luz * halo, .10, 3500, nombre="halo")
    else:
        caja("pared", (6, .02, 3), liso("#2A2420", .95, nombre="pared"), en=(x, y + 2.1, -.9), r=0)
        ventana((x + con_ventana, y + 2.0, z - .12), fuerza=1.1 * luz)
    # la ventana de verdad, la que ilumina: un rectángulo alto y estrecho, de lado y un poco por delante
    foco((x + lado * .56, y - .10, z + altura), (x, y, z), 13.0 * luz, .13, 4700, alto=.26, nombre="principal")
    # la que entra rasante por detrás: es la que dibuja la veta, las juntas y los brillos del barniz
    foco((x - lado * .30, y + .95, z + .34), (x, y + .05, 0), 6.0 * luz * contra, .55, 6200, alto=.24, nombre="contra")
    foco((x - lado * .20, y - .75, z + .42), hacia, .62 * luz * relleno, .5, 5000, nombre="relleno")
    ambiente(fuerza=.018)
    return p


def prueba(c):
    """La mesa, con dos muñecos para la escala: a ras, en picado y cenital."""
    from piezas.atrezzo import personaje
    mesa_nogal((0, 0, .03))
    personaje("haiku", (-.03, -.01, 0), 10, al_lado=False), personaje("fable", (.03, .02, 0), -8, al_lado=False)
    recorrido(c, (0, (.02, -.36, .05), (0, 0, .045)), (c.dura / 2, (.02, -.34, .24), (0, .01, .03)), (c.dura, (0, -.05, .50), (0, .0, .0)), lente=60, f=4)


def prueba2(c):
    """El canto de la mesa y la ventana detrás."""
    from piezas.atrezzo import personaje
    mesa_nogal((0, 0, .03), canto=.20, con_ventana=.25)
    personaje("sonnet", (-.03, -.01, 0), 10, al_lado=False), personaje("opus", (.03, .02, 0), -8, al_lado=False)
    recorrido(c, (0, (.02, -.36, .06), (0, 0, .055)), (c.dura, (.02, -.40, .17), (0, .01, .045)), lente=60, f=3.2)


def ligera(umbral=.05, vidrio=5, parte=.78):
    """Para las escenas cargadas de fichas, metal o cristal: menos rebotes y algo menos de muestras (`parte` de las pedidas). Se nota en el reloj, no en la foto. Se llama desde la escena."""
    r = bpy.context.scene.cycles
    r.samples = max(8, round(r.samples * parte))
    r.adaptive_threshold = umbral
    r.max_bounces, r.diffuse_bounces, r.glossy_bounces, r.transmission_bounces, r.transparent_max_bounces = vidrio, 2, 2, vidrio, 8
