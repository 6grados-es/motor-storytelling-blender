"""Letra que está DENTRO de la escena, como en las miniaturas de la referencia: escrita con luz sobre la mesa o el suelo, en perspectiva, se desenfoca con lo demás y los objetos la tapan.

    escrito(c, "Haiku / _*chupito*_", (0, -.06), alto=.009)

Las marcas son las de la letra de pantalla: / línea nueva, _x_ cursiva con remates, *x* grande, ~x~ se dice pero no se escribe. Cada palabra aparece cuando se dice.
Las palabras que se escriben aquí NO se repiten en pantalla: en el guion, ese plano lleva letra="" (o solo lo demás).
"""
import re

from taller import *

CASA = Path(__file__).resolve().parent.parent
SANS, SERIF = CASA / "tipos/HelveticaBold-local.ttf", CASA / "tipos/STIXTwoText-Italic.ttf"
_limpia = lambda p: re.sub(r"[^\wáéíóúüñ%€]", "", p.lower())
_mats = {}


def tinta(luz=1.0, gasta=.3, color="#FFFFFF", grano=(18, 700)):
    """Blanco que brilla un poco y deja ver lo de debajo por donde está gastado. `grano`: cómo de largas y finas son las rayas, por la veta."""
    k = (luz, gasta, color, grano)
    if k in _mats:
        return _mats[k]
    m = _mats[k] = D.materials.new("tinta-de-luz")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    n = lambda t, **q: [N.new(t), *[None]][0]
    s, mez, tr, em, co, ma, r, e = n("ShaderNodeOutputMaterial"), n("ShaderNodeMixShader"), n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission"), n("ShaderNodeTexCoord"), n("ShaderNodeMapping"), n("ShaderNodeTexNoise"), n("ShaderNodeMapRange")
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = rgb(color), luz
    ma.inputs["Scale"].default_value = (grano[0], grano[1], 1)
    r.inputs["Scale"].default_value, r.inputs["Detail"].default_value, r.inputs["Roughness"].default_value = 1, 8, .7
    for a, v in zip(("From Min", "From Max", "To Min", "To Max"), (.36, .60, 1 - 2.6 * gasta, 1.0)):
        e.inputs[a].default_value = v
    L.new(co.outputs["Object"], ma.inputs["Vector"])
    L.new(ma.outputs[0], r.inputs["Vector"])
    L.new(r.outputs[0], e.inputs["Value"])
    L.new(e.outputs[0], mez.inputs[0])
    L.new(tr.outputs[0], mez.inputs[1])
    L.new(em.outputs[0], mez.inputs[2])
    L.new(mez.outputs[0], s.inputs["Surface"])
    return m


def escrito(c, texto, en=(0, 0), alto=.008, gira=0, estira=1.7, de_pie=False, z=.0005, luz=1.0, gasta=.3, color="#FFFFFF", hasta=None, ya=False, alinea="escalera", grano=(18, 700), entre=1.16):
    """Un bloque de letra centrado en `en` (x, y), tumbado en la mesa y legible desde −y. `alto`: el cuerpo de la letra normal, en metros. `estira`: cuánto se alarga hacia el fondo, para que la perspectiva no la aplaste.
    `gira`: grados sobre la mesa. `de_pie`: en vertical, plantada en `en` a la altura `z`. `ya`: escrita desde el principio, sin esperar a la voz. `hasta`: segundo en que se borra."""
    p = D.objects.new("letrero", None)
    bpy.context.scene.collection.objects.link(p)
    p.location, p.rotation_euler = (en[0], en[1], z), (math.radians(90) if de_pie else 0, 0, math.radians(gira))
    p.scale = (1, 1 if de_pie else estira, 1)
    voz, k = [(_limpia(w), t) for w, t in c.palabras], 0
    F, s, g, cal = [[]], False, False, False
    m = tinta(luz, gasta, color, grano)
    for q in texto.split():
        if q == "/":
            F.append([])
            continue
        a, b = re.match(r"([¿¡(]*[_*~]*)", q)[0], re.search(r"[_*~]*[.,?!)…]*$", q)[0]
        solo = lambda r: re.sub(r"[_*~]", "", r)
        s, g, cal = s or "_" in a, g or "*" in a, cal or "~" in a
        w = re.sub(r"[.,;:]+$", "", solo(a) + q[len(a):len(q) - len(b)] + solo(b))
        i = next((i for i in range(k, len(voz)) if voz[i][0] == _limpia(w)), None)
        t = 0 if ya or i is None else max(0, voz[i][1] - .01)
        k = k if i is None else i + 1
        if not cal:
            tam = alto * (1.6 if g else 1) * (1.25 if s else 1)
            o = letras(w, SERIF if s else SANS, tam, m, grueso=.00002, junta=.97, centro=False)
            o.data.align_y = "BOTTOM_BASELINE"
            o.visible_shadow = False
            o.scale.x = .94 if s else 1
            o.parent = p
            if t > 0:
                clave(o, 0, hide_render=True)
                clave(o, t, hide_render=False)
            if hasta:
                clave(o, hasta, hide_render=True)
            if o.animation_data:
                ritmo(o, "CONSTANT")
            F[-1].append((o, tam, s))
        s, g, cal = s and "_" not in b, g and "*" not in b, cal and "~" not in b
    bpy.context.view_layer.update()
    y, x, L = 0.0, 0.0, []
    for i, l in enumerate(q for q in F if q):
        cuerpo = max(t for _, t, _ in l)
        if i:
            y -= cuerpo * entre * .80
        X = 0.0
        for o, tam, serif in l:
            o.location = (X, y, .00003 * i)
            X += o.dimensions.x + tam * (.16 if serif else .22)
        L.append((l, x, X))
        x += .32 * X if alinea == "escalera" else 0
    izq, der = min(a for _, a, _ in L), max(a + b for _, a, b in L)
    for l, a, b in L:
        for o, _, _ in l:
            o.location.x += a - (izq + der) / 2 if alinea != "centro" else -b / 2
            o.location.y -= y / 2
    return p


def prueba(c):
    """Cómo queda sobre la mesa, con cosas delante."""
    from piezas.atrezzo import personaje
    plato("nogal")
    c.palabras = [("Haiku", .1), ("te", .2), ("quita", .3), ("un", .4), ("chupito", .5)]
    personaje("haiku", (-.03, -.03, 0), 12)
    escrito(c, "Haiku / un _*chupito*_", (.008, -.055), .010, gira=-4)
    rodada(c, (.0, -.40, .16), (0, -.02, .03), 60, 4, (0, -.03, .02))
