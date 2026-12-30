"""Muñecos de madera torneada, como los de un juego antiguo, con su atrezzo. Miden 6 a 8 cm. Se mueven por su padre (el objeto que se devuelve)."""
from taller import *

PIEL = "#D9B083"


def madera(color=None, nombre="madera-clara", veta=.035):
    """Haya clara con su veta a lo alto, o pintada con `color` dejando ver un poco la madera."""
    m, t, N, L, b = _m(nombre)
    c, w, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / veta * 6, 1 / veta * 6, 1 / veta * .35)
    w.inputs["Scale"].default_value, w.inputs["Detail"].default_value, w.inputs["Roughness"].default_value = 1.6, 7, .6
    L.new(c.outputs["Object"], mp.inputs[0])
    L.new(mp.outputs[0], w.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB")
    a, z = (rgb("#C99A67"), rgb("#EBCB9E")) if not color else [tuple(x * k for x in rgb(color)[:3]) + (1,) for k in (.72, 1.06)]
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .62
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = a, z
    L.new(w.outputs[0], r.inputs[0])
    L.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .48
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .18, .25
    q = N.new("ShaderNodeBump")
    q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = .25, .0002
    L.new(w.outputs[0], q.inputs["Height"])
    L.new(q.outputs[0], b.inputs["Normal"])
    return m


def _m(n):
    import taller
    return taller._nuevo(n)


def padre(nombre, en=(0, 0, 0), gira=0):
    e = D.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler = en, (0, 0, math.radians(gira))
    return e


def pega(p, *os):
    for o in os:
        o.parent = p
    return p


def muneco(nombre, alto=.07, cuerpo=None, en=(0, 0, 0), gira=0, ojos=True):
    """El cuerpo torneado: `cuerpo` es el color de la ropa. Mira hacia la cámara (−y)."""
    p = padre(nombre, en, gira)
    k = alto / .07
    per = [(0, 0), (.0125, 0), (.0138, .0012), (.0138, .004), (.0130, .012), (.0112, .026), (.0094, .036), (.0080, .0405), (.0062, .0432), (.0056, .0445), (0, .0445)]
    c = torno(nombre + "-cuerpo", [(r * k, z * k) for r, z in per], madera(cuerpo, "ropa-" + nombre) if cuerpo else madera())
    R = .0124
    cab = torno(nombre + "-cabeza", [(R * k * math.sin(a), (.0555 - R * 1.04 * math.cos(a)) * k) for a in [math.pi * i / 32 for i in range(33)]], madera())
    pega(p, c, cab)
    if ojos:
        for s in (-1, 1):
            o = torno("ojo", [(0, 0), (.00115 * k, .00005), (.0009 * k, .0005 * k), (0, .0007 * k)], liso("#17120E", .25, barniz=.6, nombre="ojo"), vueltas=20)
            a = math.radians(20) * s
            o.location = (R * k * math.sin(a), -R * k * math.cos(a) * .995, .0562 * k)
            o.rotation_euler = (math.radians(90), 0, a)
            o.parent = p
    p["k"] = k
    return p


def rotulo(texto, fuente, en=(0, 0, 0), gira=0, ancho=.03, alto=.011, cae=62, tinta="#2A1C12", color="#F1E7D3", letra=.0062):
    """Una tarjetita de cartulina doblada, de pie, con el nombre impreso."""
    p = padre("rotulo", en, gira)
    t = recorte("tarjeta", [redondo(ancho, alto, .0008, 4)], .0005, papel(color))
    a = math.radians(cae)
    t.rotation_euler, t.location = (a, 0, 0), (0, 0, alto / 2 * math.sin(a))
    d = recorte("detras", [redondo(ancho, alto, .0008, 4)], .0005, papel(color))
    d.rotation_euler, d.location = (math.pi - a, 0, 0), (0, alto * math.cos(a), alto / 2 * math.sin(a))
    l = letras(texto, fuente, letra, liso(tinta, .8, nombre="tinta"), grueso=.00004)
    n = Vector((0, -math.sin(a), math.cos(a)))
    l.rotation_euler, l.location = (a, 0, 0), Vector(t.location) + n * .00029
    pega(p, t, d, l)
    return p
