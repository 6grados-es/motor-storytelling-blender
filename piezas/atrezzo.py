"""Atrezzo: los cuatro personajes de madera (Haiku, Sonnet, Opus, Fable) con su ropa y sus cosas, y los objetos de mesa.

Cada función construye UNA pieza a tamaño real (metros), apoyada en z = 0 y mirando a la cámara (−y), y devuelve su padre: se coloca, gira y anima el padre.
Lo que se mueve por separado cuelga del padre y se pide por su nombre: p["birrete"], p["pulsador"], p["hoja0"]…
Los movimientos hechos (caer, rodar, arrancar, tocar, tensar, encender) son funciones que piden el segundo en que pasan.
"""
import re

import numpy as np

import taller as T
from taller import *
from piezas.munecos import madera, muneco, padre, pega

SERIF = "/System/Library/Fonts/Supplemental/Georgia.ttf"
NEGRA = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
CURSIVA = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"


# ── materiales ─────────────────────────────────────────────────────────
def _pon(t, tipo, **k):
    """Un nodo con sus valores: _pon(t, "TexNoise", Scale=300, Detail=6)."""
    n = t.nodes.new("ShaderNode" + tipo)
    for q, v in k.items():
        n.inputs[q.replace("_", " ")].default_value = v
    return n


def _ruido(t, escala, detalle=6, estira=(1, 1, 1), a=0.0, b=1.0, de=.35, hasta=.65):
    """Un ruido en coordenadas del objeto, llevado al rango a…b. Devuelve la salida."""
    c, m = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = estira
    n, r = _pon(t, "TexNoise", Scale=escala, Detail=detalle), t.nodes.new("ShaderNodeMapRange")
    for q, v in (("From Min", de), ("From Max", hasta), ("To Min", a), ("To Max", b)):
        r.inputs[q].default_value = v
    t.links.new(c.outputs["Object"], m.inputs[0])
    t.links.new(m.outputs[0], n.inputs["Vector"])
    t.links.new(n.outputs[0], r.inputs["Value"])
    return r.outputs[0]


def _mezcla(t, fac, a, b):
    """Mezcla de dos colores (hex o salida de un nodo) según `fac`."""
    n = t.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for q, v in ((6, a), (7, b)):
        if isinstance(v, str):
            n.inputs[q].default_value = rgb(v)
        else:
            t.links.new(v, n.inputs[q])
    t.links.new(fac, n.inputs[0])
    return n.outputs[2]


def _relieve(t, altura, fuerza, hondo):
    n = _pon(t, "Bump", Strength=fuerza, Distance=hondo)
    t.links.new(altura, n.inputs["Height"])
    t.links.new(n.outputs[0], t.nodes["Principled BSDF"].inputs["Normal"])


def _tono(color, q):
    """El mismo color, más oscuro (q < 1)."""
    return "#" + "".join(f"{min(255, int(int(color[i:i + 2], 16) * q)):02X}" for i in (1, 3, 5))


def metal(color="#D2A75E", rugoso=.30, usado=.5, nombre="laton"):
    """Latón, acero (#B4B2AC) o hierro (#5A5650) tocado: brillo desigual, una pátina leve y arañazos finos."""
    m, t, N, L, b = T._nuevo(nombre)
    b.inputs["Metallic"].default_value = 1
    L.new(_mezcla(t, _ruido(t, 70, 5, a=0, b=.8 * usado, de=.38, hasta=.75), color, _tono(color, .66)), b.inputs["Base Color"])
    L.new(_ruido(t, 240, 8, a=rugoso * .85, b=rugoso * (1.05 + .5 * usado), de=.3, hasta=.7), b.inputs["Roughness"])
    _relieve(t, _ruido(t, 30, 3, estira=(60, 60, 4), de=.2, hasta=.8), .04 + .05 * usado, .0001)
    return m


def talla(color, nombre="talla", veta=.12):
    """Madera tallada y pintada: el color casi entero, con la veta apenas marcada. Para pelo, barbas y blancos."""
    m, t, N, L, b = T._nuevo(nombre)
    h = _pon(t, "HueSaturation", Color=rgb(color))
    v = _ruido(t, 260, 7, estira=(1, 1, .12), a=1 - veta, b=1.03, de=.32, hasta=.68)
    L.new(v, h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .58, .10, .35
    _relieve(t, v, .3, .0002)
    return m


def tela(color, textura="cotton_jersey", mide=.05, relieve=.5, nombre="tela", pelusa=.4, nube=.10):
    """Tela de verdad (la trama es la foto de una) teñida de `color`, con pelusa que coge la luz de contra."""
    m, t, N, L, b = T._nuevo(nombre)
    c, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / mide,) * 3
    L.new(c.outputs["Object"], mp.inputs[0])
    i = T._img(t, ACT / "texturas" / textura / "altura.jpg" if (ACT / "texturas" / textura / "altura.jpg").exists() else ACT / "texturas" / textura / "color.jpg", True)
    i.projection, i.projection_blend = "BOX", .25
    L.new(mp.outputs[0], i.inputs[0])
    h = _pon(t, "HueSaturation", Color=rgb(color))
    hilo = N.new("ShaderNodeMapRange")  # la trama también se ve en el color, no solo en el relieve
    hilo.inputs["From Min"].default_value, hilo.inputs["From Max"].default_value = .25, .75
    hilo.inputs["To Min"].default_value, hilo.inputs["To Max"].default_value = .80, 1.06
    L.new(i.outputs[0], hilo.inputs["Value"])
    pr = N.new("ShaderNodeMath")
    pr.operation = "MULTIPLY"
    L.new(hilo.outputs[0], pr.inputs[0])
    L.new(_ruido(t, 160, 5, a=1 - nube, b=1 + nube * .5), pr.inputs[1])
    L.new(pr.outputs[0], h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .9, .15
    b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = pelusa, .4
    _relieve(t, i.outputs[0], relieve, .0006)
    return m


def cuero(color="#6B4226", mide=.045, nombre="cuero"):
    """Cuero con su grano y zonas gastadas más claras."""
    m = foto("fabric_leather_02", mide, satura=.45, caja=True, relieve=1.4, brillo=(.42, .72))
    t = m.node_tree
    h = next(n for n in t.nodes if n.type == "HUE_SAT")
    n = _pon(t, "Mix")
    n.data_type, n.blend_type = "RGBA", "MULTIPLY"
    n.inputs[0].default_value = 1
    n.inputs[7].default_value = tuple(min(4, x * 4.2) for x in rgb(color)[:3]) + (1,)
    t.links.new(h.outputs[0], n.inputs[6])
    t.links.new(n.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    m.name = nombre
    return m


def gastada(color="#C8922F", debajo="#5A5148", cuanto=.5, nombre="pintura-gastada"):
    """Pintura vieja: saltada en los cantos y con roces por donde se ve lo de debajo."""
    m, t, N, L, b = T._nuevo(nombre)
    g = N.new("ShaderNodeNewGeometry")
    r = N.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .54, .64
    L.new(g.outputs["Pointiness"], r.inputs["Value"])
    s = N.new("ShaderNodeMath")
    s.operation = "MULTIPLY"
    L.new(r.outputs[0], s.inputs[0])
    L.new(_ruido(t, 420, 6, a=0, b=1.2, de=.42, hasta=.6), s.inputs[1])
    q = N.new("ShaderNodeMath")
    q.operation, q.use_clamp = "ADD", True
    L.new(s.outputs[0], q.inputs[0])
    L.new(_ruido(t, 260, 9, estira=(1, .35, 1), a=0, b=1, de=.70 - .08 * cuanto, hasta=.72 - .08 * cuanto), q.inputs[1])
    claro = _mezcla(t, _ruido(t, 90, 5, a=0, b=.5), color, "#" + "".join(f"{int(int(color[i:i + 2], 16) * .62):02X}" for i in (1, 3, 5)))
    L.new(_mezcla(t, q.outputs[0], claro, debajo), b.inputs["Base Color"])
    L.new(_ruido(t, 300, 6, a=.32, b=.62), b.inputs["Roughness"])
    z = N.new("ShaderNodeMath")
    z.operation, z.inputs[0].default_value = "SUBTRACT", 1
    L.new(q.outputs[0], z.inputs[1])
    _relieve(t, z.outputs[0], .35, .0002)
    return m


def mueble(textura="oak_veneer_01", mide=.12, oscuro=.8, satura=.9, varia=.12, gira=0, brillo=(.38, .62)):
    """Madera de mueble (foto) que cambia de veta y de tono de un objeto a otro aunque compartan malla."""
    m = foto(textura, mide, gira, oscuro=oscuro, satura=satura, caja=True, relieve=.7, brillo=brillo)
    t = m.node_tree
    o, mp, h = t.nodes.new("ShaderNodeObjectInfo"), next(n for n in t.nodes if n.type == "MAPPING"), next(n for n in t.nodes if n.type == "HUE_SAT")
    v, q = t.nodes.new("ShaderNodeVectorMath"), t.nodes.new("ShaderNodeMapRange")
    v.operation = "SCALE"
    v.inputs[0].default_value = (3.7, 5.3, 2.9)
    q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = oscuro * (1 - varia), oscuro * (1 + varia)
    t.links.new(o.outputs["Random"], v.inputs["Scale"])
    t.links.new(v.outputs[0], mp.inputs["Location"])
    t.links.new(o.outputs["Random"], q.inputs["Value"])
    t.links.new(q.outputs[0], h.inputs["Value"])
    return m


def brilla(color, fuerza, nombre="luz"):
    """Material que da luz."""
    m, t, N, L, b = T._nuevo(nombre)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb(color), fuerza
    return m


# ── formas ─────────────────────────────────────────────────────────────
def rejilla(nombre, f, nu, nv, mat, cerrada=False, grueso=0, funde=True, angulo=50, en=(0, 0, 0), gira=(0, 0, 0)):
    """Una superficie: f(u, v) → (x, y, z) con u, v de 0 a 1. `cerrada`: u da la vuelta. `grueso`: le da canto. `funde=False` si va a llevar poses."""
    us = [i / nu for i in range(nu if cerrada else nu + 1)]
    w = len(us)
    me = D.meshes.new(nombre)
    me.from_pydata([f(u, j / nv) for j in range(nv + 1) for u in us], [], [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(nv) for i in range(nu)])
    uv = me.uv_layers.new(name="uv")
    uv.data.foreach_set("uv", [c for j in range(nv) for i in range(nu) for c in (i / nu, j / nv, (i + 1) / nu, j / nv, (i + 1) / nu, (j + 1) / nv, i / nu, (j + 1) / nv)])
    if funde:
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(me)
    o = suaviza(obj(nombre, me, mat, en, gira), angulo)
    if grueso:
        s = o.modifiers.new("canto", "SOLIDIFY")
        s.thickness, s.offset = grueso, 0
        bisel(o, grueso * .3, 2)
    return o


def suave(p, n=60, cerrada=False):
    """Una curva redonda que pasa por los puntos `p` (de 2 o 3 números), con `n` pasos."""
    p = np.array(p, float)
    q = np.vstack([p[-1:], p, p[:2]]) if cerrada else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    m, r = len(q) - 3, []
    for t in np.linspace(0, m, n, endpoint=not cerrada):
        i = min(int(t), m - 1)
        a, b, c, d = q[i:i + 4]
        t -= i
        r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r)


def alambre(nombre, caminos, radio, mat, radios=None, cerrada=False, lados=3, en=(0, 0, 0), gira=(0, 0, 0)):
    """Hilos o alambres redondos: `caminos` es una lista de listas de puntos. `radios`: engorde de cada punto (0 a 1), igual en todos."""
    c = D.curves.new(nombre, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", radio, lados, True
    for q in caminos:
        s = c.splines.new("POLY")
        s.points.add(len(q) - 1)
        for i, v in enumerate(q):
            s.points[i].co = (*v, 1)
            s.points[i].radius = 1 if radios is None else radios[i]
        s.use_cyclic_u, s.use_smooth = cerrada, True
    return obj(nombre, c, mat, en, gira)


def barra(nombre, a, b, r0, r1, mat, canto=.0003):
    """Un palo torneado de `a` a `b`, de radio r0 a r1."""
    a, b = Vector(a), Vector(b)
    h = (b - a).length
    c = min(canto, r0 * .5, r1 * .5)
    o = torno(nombre, [(0, 0), (r0 - c, 0), (r0, c), (r1, h - c), (r1 - c, h), (0, h)], mat, a, 28)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def bola(nombre, r, mat, en=(0, 0, 0), chata=1.0):
    return torno(nombre, [(r * math.sin(math.pi * i / 20), -r * chata * math.cos(math.pi * i / 20)) for i in range(21)], mat, en, 40)


def cinta(nombre, camino, ancho, mat, grueso=.00012, n=50):
    """Una tira de tela o papel que sigue `camino`; `ancho` es el vector (x, y, z) de lado a lado."""
    p, w = suave(camino, n + 1), np.array(ancho, float)
    return rejilla(nombre, lambda u, v: tuple(p[round(v * n)] + w * (u - .5)), 4, n, mat, grueso=grueso, funde=False)


def puntadas(nombre, camino, mat, largo=.0008, hueco=.0006, radio=.00011, n=400):
    """Un pespunte: puntadas cortas a lo largo de `camino` (puntos ya sobre la tela)."""
    p = suave(camino, n)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    en = lambda s: tuple(np.interp(s, d, p[:, i]) for i in range(3))
    return alambre(nombre, [[en(s), en(s + largo * .5), en(s + largo)] for s in np.arange(0, d[-1] - largo, largo + hueco)], radio, mat, lados=1)


def _suavon(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


# ── mover ──────────────────────────────────────────────────────────────
def _entrada(o, ruta, modos):
    """Cómo se va de cada clave a la siguiente en `ruta`: modos = [("QUAD", "EASE_IN"), …]."""
    for c in curvas((o.animation_data if hasattr(o, "animation_data") else o).action):
        if c.data_path == ruta:
            for p, (i, e) in zip(sorted(c.keyframe_points, key=lambda k: k.co.x), modos):
                p.interpolation, p.easing = i, e


def cae(o, t, desde=.12, dura=.34, gira=(14, -10, 25), bote=.0022, de_lado=(0, 0)):
    """`o` cae del cielo hasta el sitio donde está ahora y se posa con un bote pequeño. `t`: cuando TOCA."""
    r, g = Vector(o.location), Vector(o.rotation_euler)
    a = g + Vector([math.radians(x) for x in gira])
    clave(o, t - dura, location=r + Vector((*de_lado, desde)), rotation_euler=a)
    clave(o, t, location=r, rotation_euler=g + (a - g) * .12)
    clave(o, t + .08, location=r + Vector((0, 0, bote)), rotation_euler=g - (a - g) * .05)
    clave(o, t + .17, location=r, rotation_euler=g)
    m = [("QUAD", "EASE_IN"), ("QUAD", "EASE_OUT"), ("QUAD", "EASE_IN"), ("CONSTANT", "EASE_IN")]
    _entrada(o, "location", m)
    _entrada(o, "rotation_euler", m)
    return o


def lleva(o, t0, t1, hasta, desde=None, gira=None, modo="CUBIC", sale="EASE_IN_OUT"):
    """Desplaza `o` con arranque y frenada, de donde está (o `desde`) a `hasta`. `gira`: grados finales (x, y, z)."""
    if desde is not None:
        o.location = desde
    k = dict(location=hasta)
    if gira is not None:
        clave(o, t0, rotation_euler=tuple(o.rotation_euler))
        k["rotation_euler"] = [math.radians(x) for x in gira]
    clave(o, t0, location=tuple(o.location))
    clave(o, t1, **k)
    ritmo(o, modo, sale)
    return o


def apoya(o):
    """Baja (o sube) `o` hasta que su punto más bajo toque el suelo de su padre."""
    bpy.context.view_layer.update()
    base = o.parent.matrix_world.translation.z if o.parent else 0
    z = []
    for h in [o, *o.children_recursive]:
        if h.type == "MESH":
            v = np.empty(len(h.data.vertices) * 3, np.float32)
            h.data.vertices.foreach_get("co", v)
            M = np.array(h.matrix_world)
            z.append((v.reshape(-1, 3) @ M[2, :3] + M[2, 3]).min())
    o.location.z -= min(z) - base - .0002
    return o


# ── los personajes ─────────────────────────────────────────────────────
# Todo lo de vestir está dibujado sobre el muñeco de 7 cm y se multiplica por k = alto / 0,07.
RC, ZC = .0124, .0555  # radio y centro de la cabeza
PERFIL = [(0, .0138), (.004, .0138), (.0130, .0129), (.026, .0112), (.036, .0094), (.0405, .0080), (.0432, .0062), (.0445, .0056)]


def _rc(z):
    """El radio del cuerpo a la altura z (muñeco de 7 cm)."""
    return float(np.interp(z, [a for a, _ in PERFIL], [r for _, r in PERFIL]))


def _esf(az, el, r):
    """Un punto en la esfera de la cabeza: `az` 0 es la cara, 90 su izquierda (la derecha de la foto); `el` sube."""
    a, e = math.radians(az), math.radians(el)
    return (r * math.cos(e) * math.sin(a), -r * math.cos(e) * math.cos(a), r * math.sin(e))


def _cue(phi, z, alza, k):
    """Un punto sobre la ropa: `phi` grados desde el frente, altura z, separado `alza`."""
    r, a = _rc(z) + alza, math.radians(phi)
    return (k * r * math.sin(a), -k * r * math.cos(a), k * z)


def casquete(nombre, k, borde, grosor, mat, inicio=lambda a: 0, rango=(0, 360), surcos=0, hondo=.0002, onda=0, estira=1.0, n=150, m=36, extra=None, canto=.06):
    """Lo que cubre la cabeza (pelo, gorro, casco): de inicio(az) a borde(az), en grados desde la coronilla. `surcos`: golpes de gubia."""
    cerrada = rango[1] - rango[0] == 360

    def f(u, v):
        az = rango[0] + (rango[1] - rango[0]) * u
        a0, a1 = inicio(az), borde(az)
        th = a0 + (a1 - a0) * v
        g = grosor(az, th) if callable(grosor) else grosor
        fin = max(0, (v - (1 - canto)) / canto)
        g *= math.sqrt(max(0, 1 - fin ** 2))
        if a0 > 0:
            ini = max(0, (canto - v) / canto)
            g *= math.sqrt(max(0, 1 - ini ** 2))
        if not cerrada:
            w = min(u, 1 - u) / .16
            g *= math.sqrt(max(0, 1 - max(0, 1 - w) ** 2))
        g -= .0003 * (fin > .98)
        if surcos:
            x = math.radians(az) * surcos + onda * math.sin(v * 7 + az * .05) + .8 * math.sin(az * .31)
            g += hondo * (abs(math.sin(x / 2)) ** .7 - .5) * min(1, math.sin(math.radians(th)) * 1.6) * min(1, (1 - v) * 8)
        if extra:
            g += extra(az, th)
        x, y, z = _esf(az, 90 - th, (RC + g) * k)
        return x, y, z * (estira if z > 0 else 1)
    return rejilla(nombre, f, n, m, mat, cerrada=cerrada, angulo=70)


def tira(nombre, k, camino, ancho, mat, alza=.0007, grueso=.0005, n=70):
    """Una correa pegada al cuerpo: `camino` = [(phi, z)…]."""
    p = suave(camino, n + 1)

    def f(u, v):
        i = round(v * n)
        a, b = p[max(0, i - 1)], p[min(n, i + 1)]
        r = _rc(p[i][1])
        tx, tz = math.radians(b[0] - a[0]) * r, b[1] - a[1]
        q = math.hypot(tx, tz) or 1
        d = (u - .5) * ancho
        return _cue(p[i][0] + math.degrees(-tz / q * d / r), min(.0444, p[i][1] + tx / q * d), alza, k)
    return rejilla(nombre, f, 4, n, mat, grueso=grueso * k, funde=False)


def pano(nombre, k, borde, z0, z1, mat, alza=.0008, grueso=.0006, nu=60, nv=40, extra=None):
    """Un paño sobre el cuerpo, de la altura z0 a z1; borde(t) da los dos ángulos (t: 0 abajo, 1 arriba)."""
    def f(u, v):
        a, b = borde(v)
        ph, z = a + (b - a) * u, z0 + (z1 - z0) * v
        return _cue(ph, z, alza + (extra(ph, z) if extra else 0), k)
    return rejilla(nombre, f, nu, nv, mat, grueso=grueso * k, funde=False)


def bigote(k, color="#CFC7BA", cae=1.0, baja=0):
    p = padre("bigote")
    q, r = [(1.5, -17), (9, -16.5), (19, -19 - 2 * cae), (29, -24 - 5 * cae), (37, -27 - 9 * cae)], [.35, .95, 1, .6, .05]
    for s in (-1, 1):
        a = suave(q, 24)
        rr = np.interp(np.linspace(0, 4, 24), range(5), r)
        pega(p, alambre("medio-bigote", [[_esf(s * x, y - baja, (RC + .0004) * k) for x, y in a]], .00175 * k, talla(color, "canas"), rr, lados=6))
    return p


def cejas(k, color, alto=15, ancho=.0009, enfado=0):
    p = padre("cejas")
    for s in (-1, 1):
        a = suave([(11, alto + 1.5 - enfado), (19, alto + 3.5), (29, alto + .5)], 14)
        pega(p, alambre("ceja", [[_esf(s * x, y, (RC + .0002) * k) for x, y in a]], ancho * k, talla(color, "ceja"), np.interp(np.linspace(0, 1, 14), [0, .3, 1], [.6, 1, .15]), lados=5))
    return p


def barba(k, largo=.002, color="#CFC7BA", ancho=74, surcos=30, baja=0):
    """Barba tallada con gubia; `largo` es lo que cuelga por debajo de la barbilla (muñeco de 7 cm)."""
    def f(u, v):
        a = 2 * u - 1
        az, e0, e1 = a * ancho, -21 - baja + 34 * abs(a) ** (2.4 + baja * .3), -56 + 26 * a * a
        s = min(1, v / .55)
        t = max(0, (v - .55) / .45)
        el = e0 + (e1 - e0) * s
        g = (.0014 + .0016 * (1 - a * a)) * min(1, v * 7) ** .6 * (1 - abs(a) ** 8) - .0002 * (v == 0)
        g += .00030 * (abs(math.sin(a * surcos * .5 + 1.3 * math.sin(v * 8 + a * 2))) ** .7 - .5) * min(1, v * 9)
        x, y, z = _esf(az, el, RC + g)
        q = _suavon(t)
        return (x * (1 - .80 * t ** 1.5) * k, (y - (.0008 + .20 * largo) * q + .004 * a * a * t) * k, (z - largo * t * (1 - .5 * a * a)) * k)
    return rejilla("barba", f, 130, 60, talla(color, "canas"), grueso=.0008 * k, funde=False, angulo=80)


def gorra(k, tela1="#E0D3B8", tela2="#B4523A"):
    """Gorra de béisbol con la visera hacia −y. Origen en el centro de la cabeza."""
    p = padre("gorra")
    m1, m2 = tela(tela1, mide=.035, nombre="gorra-copa"), tela(tela2, mide=.035, nombre="gorra-visera")
    E = 72
    hueco = lambda az: E - 30 * math.sqrt(max(0, 1 - ((az - 180) / 27) ** 2)) if abs(az - 180) < 27 else E

    def costura(az, th):
        d = abs((az + 30) % 60 - 30) * math.sin(math.radians(th))
        return .00022 * math.exp(-(d / 1.6) ** 2) - .0002 * math.exp(-((d - 3) / 1.6) ** 2) + .00012 * math.sin(az * .11 + th * .07)
    copa = casquete("copa", k, hueco, lambda az, th: .0011 + .0010 * math.sin(math.radians(th)), m1, estira=1.10, n=240, m=40, extra=costura, canto=.02)
    copa.modifiers.new("canto", "SOLIDIFY").thickness = .0005 * k
    cierre = rejilla("cierre", lambda u, v: _esf(180 - 31 + 62 * u, 90 - E + 1 + 6.5 * v, (RC + .0021) * k), 24, 3, m2, grueso=.0005 * k)

    def vis(u, v):
        az = -60 + 120 * u
        x, y, z = _esf(az, 90 - E, RC + .0019)
        largo = .0112 * max(0, math.cos(math.radians(az * 1.34))) ** .55
        x *= 1 + .04 * v
        return (x * k, (y - largo * v) * k, (z * 1.0 - .0010 * v - 17 * x * x * (.35 + .65 * v) + .0006) * k)
    vi = rejilla("visera", vis, 60, 16, m2, grueso=.0009 * k, funde=False)
    pega(p, copa, cierre, vi, bola("boton", .0011 * k, m2, (0, 0, (RC + .0012) * 1.10 * k), .6))
    for q in (.0016, .0030, .0044):
        b = [vis(.5 + .5 * math.sin(a), 1 - q / .0112 * (1.0)) for a in np.linspace(-1.25, 1.25, 26)]
        pega(p, puntadas("pespunte", [(x, y, z + .00052 * k) for x, y, z in b], liso("#8E3D2A", .8, nombre="hilo-gorra"), .0007 * k, .0004 * k, .00008 * k))
    return p


def birrete(k, color="#26252D", oro="#C49A45"):
    """Birrete con su borla. Origen en el centro de la cabeza; p["borla"] cuelga de la esquina y se balancea girándola en x e y."""
    p = padre("birrete")
    m, h = tela(color, "velour_velvet", .03, .25, "birrete", .12), tela(oro, "rough_linen", .02, .5, "borla", .6)
    gorro = casquete("casquete", k, lambda az: 70 - 8 * math.cos(math.radians(az)), lambda az, th: .0023, m, canto=.03)
    zt = RC + .0030
    tabla = caja("tabla", (.0290 * k, .0290 * k, .0013 * k), m, (0, 0, zt * k), (0, 0, 45), .0004 * k)
    esq = [(math.cos(a) * .02035, math.sin(a) * .02035, zt + .0013) for a in np.arange(4) * math.pi / 2]
    cor = alambre("ribete", [[tuple(np.array(q) * k) for a, b in zip(esq, esq[1:] + esq[:1]) for q in np.linspace(a, b, 8, endpoint=False)]], .00030 * k, h, cerrada=True)
    boton = bola("boton", .0013 * k, h, (0, 0, (zt + .0016) * k), .5)
    c = suave([(0, 0, zt + .0020), (.004, -.0016, zt + .0017), (.009, -.0048, zt + .0016), (.0128, -.0076, zt + .0017), (.0138, -.0082, zt + .0008)], 40) * k
    cordon = alambre("cordon", [c], .00034 * k, h)
    b = padre("borla-eje", c[-1])
    r = random.Random(4)
    hilo = [(0, 0, 0), (.0001, 0, -.004), (0, -.0001, -.0075)]
    cu = alambre("caida", [suave(hilo, 12) * k], .00034 * k, h)
    nudo = torno("nudo", [(0, .0012), (.0008, .0010), (.0011, .0003), (.0008, -.0004), (.0010, -.0010), (.0012, -.0014), (0, -.0014)], h, (0, 0, -.0078 * k), 24)
    nudo.scale = (k,) * 3
    fl = [[(math.cos(a) * q * .55 * k, math.sin(a) * q * .55 * k, -.0088 * k), (math.cos(a) * q * k, math.sin(a) * q * k, -.0112 * k), (math.cos(a) * q * 1.12 * k, math.sin(a) * q * 1.12 * k, (-.0150 + r.uniform(-.0004, .0004)) * k)] for a, q in [(r.uniform(0, 6.283), .0015 * math.sqrt(r.random())) for _ in range(70)]]
    pega(b, cu, nudo, alambre("flecos", fl, .00013 * k, h, lados=1))
    plano = padre("plano")
    pega(plano, tabla, cor, boton, cordon, b)
    plano.rotation_euler.x = math.radians(7)
    pega(p, gorro, plano)
    p["borla"] = b
    return p


def diploma(largo=.030, radio=.0030, lazo="#8E2F2A"):
    """Diploma enrollado, tumbado a lo largo de x, con su cinta. Origen en el centro del rollo; para apoyarlo en la mesa, z = radio."""
    p = padre("diploma")

    def rollo(u, v):
        a = u * 2 * math.pi * 2.7 + 2.2
        r = radio * (.50 + .50 * u ** .8) + .00035 * max(0, (u - .95) / .05) ** 2
        return ((v - .5) * largo + .0007 * (1 - u) * math.sin(v * 3.1 + 1), r * math.cos(a), r * math.sin(a))
    pega(p, rejilla("rollo", rollo, 150, 6, papel("#EADDC0", "pergamino", .7), grueso=.00016, funde=False, angulo=60))
    m = tela(lazo, "crepe_satin", .02, .3, "cinta", .5)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .42
    w = .0024
    pega(p, rejilla("vuelta", lambda u, v: ((v - .5) * w, (radio + .00025) * math.cos(6.2832 * u), (radio + .00025) * math.sin(6.2832 * u)), 40, 3, m, cerrada=True, grueso=.00014))
    y = -(radio + .0006)
    for s in (-1, 1):
        pega(p, cinta("lazada", [(0, y, 0), (s * .0024, y - .0013, .0016), (s * .0052, y - .0012, .0022), (s * .0058, y - .0004, .0008), (s * .0032, y - .0002, -.0002), (0, y - .0003, 0)], (0, .0004, w * .8), m, n=40))
        pega(p, cinta("cabo", [(0, y - .0002, 0), (s * .0016, y - .0006, -.0022), (s * .0030, y - .0001, -.0052), (s * .0036, y - .0007, -.0076)], (w * .8, 0, w * .25 * s), m, n=30))
    pega(p, bola("nudo", .0010, m, (0, y - .0005, 0), .9))
    return p


def casco(k, color="#C9912E"):
    """Casco de obra con nervios y la pintura saltada. Origen en el centro de la cabeza."""
    p = padre("casco")
    m = gastada(color, "#6A5F52", .75, "casco")

    def nervio(az, th):
        x, y, _ = _esf(az, 90 - th, 1)
        q = _suavon((70 - th) / 16)
        c = lambda d, w: _suavon(1.5 - abs(x - d) / w)
        return q * (.00075 * c(0, .13) + .00045 * (c(.40, .07) + c(-.40, .07)))
    copa = casquete("copa", k, lambda az: 72, lambda az, th: .0026, m, estira=1.05, n=300, m=70, extra=nervio, canto=.01)

    def ala(u, v):
        az = 360 * u
        x, y, z = _esf(az, 18, RC + .0024)
        w = .0013 + .0044 * max(0, math.cos(math.radians(az))) ** 1.6
        q = math.hypot(x, y)
        return (x * (1 + w * v / q) * k, (y * (1 + w * v / q)) * k, (z - .0009 * v * (1 + max(0, math.cos(math.radians(az)))) + .0002) * k)
    a = rejilla("ala", ala, 160, 10, m, cerrada=True, grueso=.0009 * k)
    pega(p, copa, a)
    return p


def gafas(k, mat=None):
    """Gafas redondas de alambre, a la altura de los ojos. Origen en el centro de la cabeza."""
    p = padre("gafas")
    m = mat or metal(rugoso=.22, usado=.3, nombre="alambre")
    aros = []
    for s in (-1, 1):
        o = Vector(_esf(20.5 * s, 2.5, RC + .0011))
        d = Vector(_esf(13 * s, 0, 1))
        l = Vector((0, 0, 1)).cross(d).normalized()
        aros.append([(o + l * .0036 * math.cos(a) + Vector((0, 0, 1)) * .0036 * math.sin(a)) * k for a in np.linspace(0, 6.2832, 40, endpoint=False)])
    pega(p, alambre("aros", aros, .00030 * k, m, cerrada=True))
    x = .0009
    pega(p, alambre("puente", [suave([(-x, -(RC + .0012), .0010), (0, -(RC + .0017), .0018), (x, -(RC + .0012), .0010)], 12) * k], .00026 * k, m))
    pega(p, alambre("patillas", [suave([tuple(np.array(_esf(37.5 * s, 3.5, RC + .0010))), _esf(48 * s, 4, RC + .0014), _esf(70 * s, 4, RC + .0008), _esf(92 * s, 0, RC + .0006), _esf(100 * s, -10, RC + .0004)], 24) * k for s in (-1, 1)], .00026 * k, m))
    return p


def monopatin(largo=.052, ancho=.0170):
    """Monopatín de madera contrachapada. Apoyado en la mesa, la tabla queda a z = p["alto"]. p["rueda0"] a p["rueda3"] giran en y; lo hace solo rueda()."""
    p = padre("monopatin")
    R, z0 = .0032, .0074
    clara, lija = mueble("oak_veneer_01", .05, 1.0, .95), liso("#23211F", .95, relieve=.9, grano=5000, nombre="lija")

    def borde(x):
        e = max(0, (abs(x) - (largo / 2 - ancho / 2)) / (ancho / 2))
        return ancho / 2 * math.sqrt(max(.0004, 1 - e * e))

    def tabla(dz):
        def f(u, v):
            x = math.sin((u - .5) * math.pi) * largo / 2 * .9999
            y = (2 * v - 1) * borde(x)
            c = max(0, (abs(x) - largo * .30) / (largo * .20))
            return (x, y, z0 + dz + .0052 * c ** 1.6 + 9 * y * y)
        return f
    pintada = mueble("oak_veneer_01", .05, 1.0, .95)
    t = pintada.node_tree
    c, x, q = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB")
    t.links.new(c.outputs["UV"], x.inputs[0])
    t.links.new(x.outputs[1], q.inputs[0])
    q.color_ramp.interpolation = "CONSTANT"
    for i, (a, b) in enumerate(((0, 0), (.24, 1), (.42, 0), (.47, 2), (.60, 0))):
        e = q.color_ramp.elements[i] if i < 2 else q.color_ramp.elements.new(a)
        e.position, e.color = a, ((0, 0, 0, 0), (*rgb("#B4523A")[:3], 1), (*rgb("#E8DCC2")[:3], 1))[b]
    b = t.nodes["Principled BSDF"]
    t.links.new(_mezcla(t, q.outputs[1], b.inputs["Base Color"].links[0].from_socket, q.outputs[0]), b.inputs["Base Color"])
    # la tabla son tres chapas: canto claro, alma roja y canto claro; encima, la lija
    for i, (m, dz) in enumerate(((pintada, 0), (madera("#A8462F", "chapa-roja"), .00055), (clara, .0011), (lija, .0016))):
        c = rejilla("chapa", tabla(dz), 70, 14, m, grueso=.00056 if i < 3 else .0003, funde=False)
        pega(p, c)
    acero = metal("#9A9893", .3, .5, "acero")
    n = 0
    for x in (-largo * .27, largo * .27):
        pega(p, caja("base-eje", (.0058, .0066, .0007), acero, (x, 0, z0 - .0009), r=.0002), torno("goma", [(0, 0), (.0014, 0), (.0017, .0006), (.0014, .0012), (0, .0012)], liso("#C8A25A", .5, nombre="goma"), (x, 0, z0 - .0022), 24))
        pega(p, barra("eje", (x, -ancho * .55, R), (x, ancho * .55, R), .0006, .0006, acero), caja("triangulo", (.0022, ancho * .62, .0018), acero, (x, 0, R - .0004), r=.0006))
        for s in (-1, 1):
            r = padre("rueda", (x, s * ancho * .46, R))
            c = torno("neumatico", [(.0010, -.0013), (R * .72, -.0015), (R * .95, -.0011), (R, -.0005), (R, .0005), (R * .95, .0011), (R * .72, .0015), (.0010, .0013)], madera("#E6D6B4", "rueda"), gira=(90, 0, 0), vueltas=48)
            pega(r, c)
            for a in range(3):  # tres taladros: si no se ven girar, no parece que ruede
                q = torno("taladro", [(0, 0), (.0004, 0), (.0004, .0032), (0, .0032)], liso("#3A2A20", .8, nombre="taladro"), (.0017 * math.cos(a * 2.094), .0016, .0017 * math.sin(a * 2.094)), 12, (90, 0, 0))
                pega(r, q)
            pega(r, torno("tuerca", [(0, 0), (.0008, 0), (.0008, .0034), (0, .0034)], acero, (0, .0017, 0), 6, (90, 0, 0)))
            p[f"rueda{n}"] = r
            pega(p, r)
            n += 1
    p["alto"], p["radio"] = z0 + .0018, R
    return p


def rueda(p, t0, t1, hasta, desde=None, sale="EASE_IN_OUT", modo="QUAD"):
    """El monopatín `p` (o el muñeco subido en él) rueda en línea recta hasta `hasta`, y las ruedas giran lo que toca."""
    m = p if "rueda0" in p else p["monopatin"]
    lleva(p, t0, t1, hasta, desde, modo=modo, sale=sale)
    a = Vector(desde if desde is not None else p.location)
    d = Vector(hasta) - Vector(desde) if desde is not None else Vector(hasta) - a
    giro = d.length / m["radio"] * (1 if d.dot(p.rotation_euler.to_matrix() @ Vector((1, 0, 0))) > 0 else -1)
    for i in range(4):
        clave(m[f"rueda{i}"], t0, rotation_euler=(0, 0, 0))
        clave(m[f"rueda{i}"], t1, rotation_euler=(0, giro, 0))
        ritmo(m[f"rueda{i}"], modo, sale)
    return p


def mochila(k, color="#4B5A55"):
    """Mochila de lona a la espalda, con sus correas por delante."""
    p = padre("mochila")
    m, c = tela(color, "rough_linen", .03, .7, "lona"), cuero("#7A4E2C", .03)
    b = caja("saco", (.0165 * k, .0078 * k, .0190 * k), m, (0, .0150 * k, .0150 * k), (6, 0, 0), .0030 * k)
    b.modifiers["bisel"].segments = 6
    s = caja("bolsillo", (.0115 * k, .0040 * k, .0085 * k), m, (0, .0194 * k, .0160 * k), (6, 0, 0), .0017 * k)
    t = caja("tapa", (.0170 * k, .0088 * k, .0050 * k), c, (0, .0140 * k, .0300 * k), (6, 0, 0), .0022 * k)
    pega(p, b, s, t)
    for q in (-1, 1):
        pega(p, tira("correa", k, [(q * 148, .0390), (q * 105, .0412), (q * 62, .0408), (q * 40, .0368), (q * 36, .0300), (q * 50, .0215), (q * 88, .0165), (q * 135, .0150)], .0030, m, .0009, .0007))
        pega(p, tira("hebilla", k, [(q * 36.5, .0318), (q * 36.2, .0302), (q * 36.6, .0286)], .0041, metal(rugoso=.3, usado=.4, nombre="hebilla"), .0016, .0005, 10))
    return p


def mandil(k, color="#6E4B30"):
    """Mandil de cuero con pespunte y bolsillo."""
    p = padre("mandil")
    m, h = cuero(color, .05), liso("#D8BE8C", .8, nombre="hilo-crudo")
    z0, z1 = .0032, .0352

    def borde(t):
        z = z0 + (z1 - z0) * t
        q = _suavon((z - .0195) / .0050)
        a = 78 * (1 - q) + (36 - 5 * (z - .0245) / .011) * q
        if t < .06:
            a *= .90 + .10 * math.sqrt(max(0, 1 - ((.06 - t) / .06) ** 2))
        return -a, a
    pega(p, pano("cuero", k, borde, z0, z1, m, .0009, .0009, 70, 60))
    pega(p, pano("bolsillo", k, lambda t: (-33, 33), .0085, .0170, m, .0020, .0008, 40, 12))
    e = lambda s, d: [_cue(s * (borde((z - z0) / (z1 - z0))[1] - d), z, .0015, k) for z in np.linspace(z0 + .0012, z1 - .0010, 60)]
    for s in (-1, 1):
        pega(p, puntadas("pespunte", e(s, 5), h, .0009 * k, .0006 * k, .00012 * k))
        pega(p, puntadas("pespunte", [_cue(s * 30, z, .0025, k) for z in np.linspace(.0092, .0166, 12)], h, .0009 * k, .0006 * k, .00012 * k))
        pega(p, tira("tirante", k, [(s * 26, .0345), (s * 34, .0385), (s * 62, .0418), (s * 105, .0420), (s * 150, .0400)], .0026, m, .0009, .0007))
        pega(p, tira("lazada", k, [(s * 74, .0205), (s * 110, .0208), (s * 160, .0205)], .0022, m, .0009, .0007))
        r = torno("remache", [(0, .0004), (.0006, .0003), (.0008, 0), (0, 0)], metal(rugoso=.3, usado=.4, nombre="remache"), _cue(s * 27.5, .0338, .0015, k), 16, (90, 0, s * 27))
        r.scale = (k,) * 3
        pega(p, r)
    pega(p, puntadas("pespunte", [_cue(a, .0092, .0025, k) for a in np.linspace(-30, 30, 20)], h, .0009 * k, .0006 * k, .00012 * k))
    pega(p, puntadas("pespunte", [_cue(a, z1 - .0011, .0015, k) for a in np.linspace(-26, 26, 20)], h, .0009 * k, .0006 * k, .00012 * k))
    return p


def bata(k, color="#DDE0DE", corbata="#7A3B34"):
    """Bata blanca abierta, con solapas, botones, bolsillo con bolígrafos y corbata debajo."""
    p = padre("bata")
    m = tela(color, "rough_linen", .035, .5, "bata", .2, .05)
    z0, z1 = .0016, .0424
    abre = lambda z: 3 + 11 * _suavon((.016 - z) / .016) + 33 * _suavon((z - .0195) / .020) ** 1.1
    pliegue = lambda a, z: .00045 * math.sin(a * .115 + 1.1 * math.sin(z * 160)) * _suavon((.030 - z) / .028)
    pega(p, pano("pano", k, lambda t: (abre(z0 + (z1 - z0) * t), 360 - abre(z0 + (z1 - z0) * t)), z0, z1, m, .0013, .0009, 220, 60, pliegue))
    c = tela(corbata, "crepe_satin", .02, .3, "corbata", .4)
    pega(p, pano("corbata", k, lambda t: ((-1, 1)[0] * (1.5 + 9 * _suavon((1 - t) * 1.6) - 6.5 * _suavon((.12 - t) / .12)), 1.5 + 9 * _suavon((1 - t) * 1.6) - 6.5 * _suavon((.12 - t) / .12)), .0180, .0395, c, .0008, .0006, 12, 40))
    for s in (-1, 1):
        def sol(t, s=s):
            z = .0205 + (.0415 - .0205) * t
            a = abre(z) - .5
            w = 26 * _suavon(t * 2.1) * (1 - .35 * _suavon((t - .80) / .20)) + 1.5
            w *= .62 if .66 < t < .72 else 1
            return (s * a, s * (a + w))
        pega(p, pano("solapa", k, sol, .0205, .0415, m, .0024, .0008, 14, 50))
    for z in (.0175, .0120, .0065):
        b = torno("boton", [(0, .0003), (.0006, .0005), (.0009, .0004), (.0010, 0), (0, 0)], liso("#D8CDB4", .35, nombre="boton"), _cue(abre(z) + 7, z, .0018, k), 20, (90, 0, abre(z) + 7))
        b.scale = (k,) * 3
        pega(p, b)
    pega(p, pano("bolsillo", k, lambda t: (38 - 1.5 * (1 - t), 64 + 1.5 * (1 - t)), .0225, .0290, m, .0023, .0007, 14, 10))
    for a, col in ((46, "#2F3E5C"), (53, "#8E2F2A")):
        q = barra("boli", _cue(a, .0250, .0026, k), _cue(a, .0318, .0030, k), .00055 * k, .00050 * k, liso(col, .3, nombre="boli"))
        pega(p, q)
    return p


def caja_herramientas(largo=.030):
    """Caja de carpintero abierta, de madera usada, con martillo, llave, destornillador y lápiz. Mide 30 x 14 x 20 mm."""
    p, q = padre("caja-herramientas"), largo / .030
    m = mueble("walnut_veneer", .05, .62, 1.1, 0)
    A, H = .0135, .0092
    lado = [(-A / 2, 0), (A / 2, 0), (A / 2, H * .95), (.0026, .0185), (0, .0192), (-.0026, .0185), (-A / 2, H * .95)]
    for s in (-1, 1):
        pega(p, recorte("testero", [lado], .0014, m, (s * .0143, 0, 0), (90, 0, 90), .0002))
        pega(p, caja("costado", (.0274, .0011, H), m, (0, s * (A / 2 - .0008), 0), r=.0002))
    pega(p, caja("fondo", (.0274, A - .002, .0010), m, (0, 0, .0006), r=.0002), barra("asa", (-.0156, 0, .0166), (.0156, 0, .0166), .0013, .0013, madera("#B98A58", "asa")))
    ac, hi, mg = metal("#A5A39E", .28, .6, "acero"), metal("#55504A", .42, .7, "hierro"), madera("#C79B66", "mango")
    v, w = Vector((-.0085, -.0030, .0030)), Vector((-.0118, -.0046, .0215))
    d = (w - v).normalized()
    mart = pega(padre("martillo"), barra("mango", v, w, .0011, .0009, mg))
    cab = torno("cabeza", [(0, -.0040), (.0014, -.0040), (.0016, -.0036), (.0016, -.0022), (.0011, -.0016), (.0013, 0), (.0011, .0016), (.0006, .0044), (0, .0046)], hi, w - d * .0012, 24)
    cab.rotation_euler = Vector((1, .25, .12)).to_track_quat("Z", "Y").to_euler()
    pega(mart, cab)
    des = pega(padre("destornillador"), barra("mango", (.0050, -.0028, .0120), (.0072, -.0040, .0215), .0014, .0018, madera("#A8462F", "mango-rojo")), barra("vastago", (.0030, -.0018, .0030), (.0051, -.0028, .0124), .0006, .0006, ac))
    s = [(-.0009, 0), (.0009, 0), (.0008, .0150)] + [(.0026 * math.sin(a), .0178 - .0026 * math.cos(a)) for a in np.linspace(.5, 2.45, 9)] + [(.0009, .0186), (-.0009, .0186)] + [(.0026 * math.sin(a), .0178 - .0026 * math.cos(a)) for a in np.linspace(-2.45, -.5, 9)] + [(-.0008, .0150)]
    lla = recorte("llave", [s], .0009, ac, (.0000, .0022, .0030), (84, 9, 6), .00018)
    lap = barra("lapiz", (.0105, .0030, .0030), (.0120, .0046, .0200), .0008, .0008, liso("#C08A2C", .45, nombre="lapiz"))
    pega(p, mart, des, lla, lap, barra("punta", (.0120, .0046, .0200), (.01225, .00488, .0224), .0008, .0001, mg))
    p.scale = (q,) * 3
    return p


def telescopio(alto=.046, sube=28, gira=25):
    """Telescopio de latón sobre trípode de madera. p["tubo"] cabecea en x (grados negativos: mira más arriba)."""
    p, q = padre("telescopio"), alto / .046
    la, ro = metal(rugoso=.24, usado=.4), madera("#5B3322", "tripode")
    c = Vector((0, 0, .0265))
    for a in (90, 210, 330):
        pie = Vector((.0125 * math.cos(math.radians(a)), .0125 * math.sin(math.radians(a)), 0))
        arr = c + Vector((.0022 * math.cos(math.radians(a)), .0022 * math.sin(math.radians(a)), -.002))
        pega(p, barra("pata", pie + (arr - pie) * .06, arr, .0008, .0012, ro), barra("contera", pie, pie + (arr - pie) * .09, .0005, .0010, la))
        pega(p, barra("tirante", pie * .52 + Vector((0, 0, .0125)), Vector((0, 0, .0125)), .0004, .0004, la))
    pega(p, torno("rotula", [(0, 0), (.0034, 0), (.0036, .0006), (.0034, .0012), (.0016, .0016), (.0014, .0034), (.0021, .0040), (.0021, .0050), (0, .0054)], la, c - Vector((0, 0, .0026)), 40))
    e = padre("tubo-eje", c + Vector((0, 0, .0044)))
    per = [(0, -.0165), (.0013, -.0165), (.0019, -.0161), (.0019, -.0150), (.0014, -.0146), (.0014, -.0118), (.0021, -.0116), (.0022, -.0108), (.0019, -.0104), (.0019, -.0040), (.0027, -.0037), (.0028, -.0024), (.0025, -.0020), (.0025, .0120), (.0031, .0124), (.0033, .0132), (.0033, .0164), (.0030, .0168), (.0028, .0166), (.0028, .0150), (0, .0150)]
    t = torno("tubo", per, la, gira=(90, 0, 0), vueltas=56)
    v = torno("piel", [(.00255, -.0012), (.00268, -.0010), (.00268, .0110), (.00255, .0112)], cuero("#5A2F1E", .03), gira=(90, 0, 0), vueltas=56)
    l = torno("lente", [(0, .0159), (.0015, .0157), (.0028, .0152)], liso("#0E1A22", .04, barniz=1, nombre="lente"), gira=(90, 0, 0), vueltas=40)
    b = barra("mando", (.0024, .001, -.0018), (.0052, .001, -.0018), .0004, .0004, la)
    pega(e, t, v, l, b, bola("pomo", .0010, la, (.0056, .001, -.0018)))
    e.rotation_euler = (math.radians(-sube), 0, math.radians(gira))
    pega(p, e)
    p.scale = (q,) * 3
    p["tubo"] = e
    return p


QUIEN = dict(haiku=(.055, "#B4523A"), sonnet=(.064, "#3E6B66"), opus=(.072, "#2F3E5C"), fable=(.080, "#D9CFBB"))


def personaje(quien, en=(0, 0, 0), gira=0, al_lado=True, subido=False):
    """Un modelo de Claude hecho persona, siempre igual: "haiku" (15 años), "sonnet" (recién graduada), "opus" (oficio), "fable" (doctor).

    Mide 0,055 / 0,064 / 0,072 / 0,080 sin contar el sombrero. `al_lado`: lleva su objeto junto a él (monopatín, caja de herramientas, telescopio).
    `subido`: Haiku va encima del monopatín. Partes: p["cabeza"] (gira o cabecea con todo lo que lleva puesto), p["sombrero"] y
    haiku: gorra, mochila, monopatin · sonnet: birrete, borla, diploma · opus: casco, mandil, caja · fable: gafas, bata, telescopio.
    """
    q = quien.lower()
    alto, ropa = QUIEN[q]
    p = muneco(q, alto, ropa, en, gira)
    k, hijos = alto / .07, list(p.children)
    cuerpo = padre(q + "-entero")
    cab = padre(q + "-cabeza-eje", (0, 0, .0440 * k))
    ez = (ZC - .0440) * k
    for o in hijos:
        if o.name.split(".")[0].endswith("-cuerpo"):
            o.parent = cuerpo
        else:
            o.parent = cab
            o.location.z -= .0440 * k
    pega(cuerpo, cab)
    pega(p, cuerpo)
    p["cabeza"], p["entero"] = cab, cuerpo

    def en_cabeza(*os):
        for o in os:
            o.location.z += ez
            o.parent = cab

    if q == "haiku":
        pelo = "#4A2E1D"
        en_cabeza(casquete("pelo", k, lambda a: 64 + 44 * _suavon((min(a, 360 - a) - 34) / 26) + 10 * _suavon((min(a, 360 - a) - 100) / 50), lambda a, th: .0009 + .0009 * _suavon((th - 60) / 40), madera(pelo, "pelo-haiku"), surcos=44, onda=1.2))
        g = gorra(k)
        g.rotation_euler = (math.radians(-10), math.radians(4), math.radians(146))
        en_cabeza(g, cejas(k, pelo, 13, .0007))
        mo = mochila(k)
        pega(cuerpo, mo)
        p["gorra"], p["sombrero"], p["mochila"] = g, g, mo
        if al_lado or subido:
            m = monopatin()
            pega(p, m)
            p["monopatin"] = m
            if subido:
                cuerpo.location.z, cuerpo.rotation_euler.z = m["alto"], math.radians(28)
            else:  # de pie, apoyado en él, enseñando las ruedas
                m.location, m.rotation_euler = (.0182, .0005, .03), (0, math.radians(-79), math.radians(-114))
                apoya(m)
    if q == "sonnet":
        pelo = "#7A4A2A"
        lado = lambda a: min(a, 360 - a)
        en_cabeza(casquete("melena", k, lambda a: 60 + 5 * math.sin(math.radians(a * 2)) * (a < 180) + 74 * _suavon((lado(a) - 33) / 20), lambda a, th: .0010 + .0024 * _suavon((th - 55) / 55) * _suavon((lado(a) - 30) / 25) + .0004 * _suavon((40 - lado(a)) / 10), madera(pelo, "pelo-sonnet"), surcos=52, onda=.9, hondo=.0003, canto=.09))
        b = birrete(k)
        b.rotation_euler = (math.radians(5), math.radians(-4), math.radians(6))
        en_cabeza(b, cejas(k, pelo, 14, .0006))
        d = diploma(.027 * k, .0030 * k)
        d.location, d.rotation_euler = (.0010 * k, -(_rc(.0205) + .0033) * k, .0205 * k), (math.radians(-6), math.radians(-32), 0)
        pega(cuerpo, d)
        p["birrete"], p["sombrero"], p["borla"], p["diploma"] = b, b, b["borla"], d
    if q == "opus":
        cana = "#B4AEA5"
        en_cabeza(casquete("pelo", k, lambda a: 74 + 34 * _suavon((min(a, 360 - a) - 58) / 22), lambda a, th: .0008 + .0012 * _suavon((th - 75) / 20), talla(cana, "canas"), surcos=50, onda=.8))
        c = casco(k)
        c.rotation_euler = (math.radians(-9), math.radians(-3), math.radians(4))
        en_cabeza(barba(k, .0022, cana, baja=5), bigote(k, "#CCC6BC", baja=3), cejas(k, cana, 11, .0009, 1.5), c)
        d = mandil(k)
        pega(cuerpo, d)
        p["casco"], p["sombrero"], p["mandil"] = c, c, d
        if al_lado:
            h = caja_herramientas(.027)
            h.location, h.rotation_euler = (.0300, -.0060, 0), (0, 0, math.radians(14))
            pega(p, h)
            p["caja"] = h
    if q == "fable":
        blanco = "#ECE4D3"
        lado = lambda a: abs(a - 180)
        en_cabeza(casquete("pelo", k, lambda a: 112 + 8 * _suavon((90 - lado(a)) / 60), lambda a, th: (.0026 + .0006 * math.sin(a * .21) * math.sin(th * .13)) * (1 - .3 * _suavon((60 - lado(a)) / 60)), talla(blanco, "canas"), inicio=lambda a: 50 + 5 * math.sin(a * .12), rango=(64, 296), surcos=46, onda=3.2, hondo=.0008, canto=.42))
        g = gafas(k)
        en_cabeza(barba(k, .0120, blanco, surcos=24), bigote(k, "#F6F0E4", .8), cejas(k, blanco, 17, .0011), g)
        b = bata(k)
        pega(cuerpo, b)
        p["gafas"], p["bata"] = g, b
        if al_lado:
            t = telescopio()
            t.location, t.rotation_euler = (.0345, -.0040, 0), (0, 0, math.radians(20))
            pega(p, t)
            p["telescopio"] = t
    return p


# ── la imprenta: lo que va impreso en papel ────────────────────────────
class Plancha:
    """Un papel de `ancho` x `alto` metros donde se imprime: texto(), forma(), renglones(). El (0, 0) es el centro. imagen() la deja lista para impreso()."""

    def __init__(self, ancho, alto, fondo="#F1E7D3", px=900):
        self.an, self.al, self.e = ancho, alto, px / ancho
        self.a = np.empty((round(alto * self.e), px, 3), np.float32)
        self.a[:] = self._c(fondo)

    @staticmethod
    def _c(h):
        return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]

    def _tris(self, T, color, alfa=1.0):
        P = (np.asarray(T, float).reshape(-1, 3, 2) + [self.an / 2, self.al / 2]) * self.e
        H, W = self.a.shape[:2]
        x0, y0 = [max(0, int(v) - 1) for v in P.min((0, 1))]
        x1, y1 = min(W, int(P[..., 0].max()) + 2), min(H, int(P[..., 1].max()) + 2)
        if x1 <= x0 or y1 <= y0:
            return
        M = np.zeros(((y1 - y0) * 3, (x1 - x0) * 3), bool)
        for t in (P - [x0, y0]) * 3:
            a, b = np.maximum(np.floor(t.min(0)).astype(int), 0), np.ceil(t.max(0)).astype(int) + 1
            X, Y = np.meshgrid(np.arange(a[0], min(b[0], M.shape[1])) + .5, np.arange(a[1], min(b[1], M.shape[0])) + .5)
            if not X.size:
                continue
            d = [(t[(i + 1) % 3][0] - t[i][0]) * (Y - t[i][1]) - (t[(i + 1) % 3][1] - t[i][1]) * (X - t[i][0]) for i in range(3)]
            M[a[1]:a[1] + X.shape[0], a[0]:a[0] + X.shape[1]] |= ((d[0] >= 0) & (d[1] >= 0) & (d[2] >= 0)) | ((d[0] <= 0) & (d[1] <= 0) & (d[2] <= 0))
        m = M.reshape(y1 - y0, 3, x1 - x0, 3).mean((1, 3))[..., None] * alfa
        z = self.a[y0:y1, x0:x1]
        z[:] = z * (1 - m) + np.array(self._c(color)) * m

    def texto(self, s, x=0, y=0, alto=.01, color="#2A1C12", fuente=SERIF, alfa=.94):
        o = letras(s, fuente, alto, None, grueso=0)
        bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles()
        V = np.array([v.co[:2] for v in me.vertices])
        self._tris(V[np.array([t.vertices[:] for t in me.loop_triangles])] + [x, y], color, alfa)
        D.objects.remove(o)
        return self

    def forma(self, contorno, color, alfa=1.0):
        from mathutils.geometry import tessellate_polygon
        q = [Vector((*p, 0)) for p in contorno]
        self._tris([[q[i][:2] for i in t] for t in tessellate_polygon([q])], color, alfa)
        return self

    def raya(self, x0, y0, x1, y1, grueso, color, alfa=1.0):
        d = Vector((x1 - x0, y1 - y0)).normalized() * grueso / 2
        return self.forma([(x0 - d.y, y0 + d.x), (x1 - d.y, y1 + d.x), (x1 + d.y, y1 - d.x), (x0 + d.y, y0 - d.x)], color, alfa)

    def _letra(self, c, alto, fuente):
        """La mancha de una letra suelta (para estamparla mil veces): matriz, avance y dónde queda su base."""
        h = Plancha(alto * 2.2, alto * 2.2, "#FFFFFF", max(6, round(alto * 2.2 * self.e)))
        o = letras(c, fuente, alto, None, grueso=0, centro=False)
        o.data.align_y = "TOP_BASELINE"
        bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles()
        V = np.array([v.co[:2] for v in me.vertices])
        h._tris(V[np.array([t.vertices[:] for t in me.loop_triangles])] - [alto * .9, alto * .3], "#000000")
        an = V[:, 0].max() + alto * .055
        D.objects.remove(o)
        return 1 - h.a[..., 0], an

    def renglones(self, arriba, abajo, margen=.12, alto=.0019, salto=1.6, color="#3A3029", semilla=1, titulo=True, fuente=SERIF):
        """Texto de pega: letras sueltas en renglones. A la vista está escrito, pero no dice nada. `alto` es el cuerpo de la letra."""
        r, G = random.Random(semilla), {c: self._letra(c, alto, fuente) for c in "aeiournstlmdcpb"}
        x0, x1, y = -self.an * (.5 - margen), self.an * (.5 - margen), arriba
        tinta = np.array(self._c(color))
        if titulo:
            self.raya(x0, y + alto * .3, x0 + (x1 - x0) * .40, y + alto * .3, alto * .55, color, .85)
            y -= alto * salto * 2
        while y > abajo:
            x, fin = x0, x1 if r.random() > .18 else x0 + (x1 - x0) * r.uniform(.3, .8)
            while x < fin:
                w = [r.choice("rnstlmdcpb" if (i + k) % 2 else "aeeioua") for k in (r.randint(0, 1),) for i in range(r.randint(2, 9))]
                if x + sum(G[c][1] for c in w) > fin:
                    break
                for c in w:
                    M, an = G[c]
                    f = round((y - alto * .8 + self.al / 2) * self.e)
                    g = round((x - alto * .2 + self.an / 2) * self.e)
                    z = self.a[f:f + M.shape[0], g:g + M.shape[1]]
                    if z.shape[:2] == M.shape:
                        m = np.minimum(1, M[..., None] * 1.3) * .92
                        z[:] = z * (1 - m) + tinta * m
                    x += an
                x += alto * .27
            y -= alto * salto
        return self

    def imagen(self, nombre="impreso", grano=.012):
        a = np.clip(self.a + np.random.default_rng(3).normal(0, grano, self.a.shape[:2])[..., None], 0, 1).astype(np.float32)
        H, W = a.shape[:2]
        im = D.images.new(nombre, W, H)
        im.pixels.foreach_set(np.dstack([a, np.ones((H, W), np.float32)]).ravel())
        im.pack()
        return im


def paisaje(px=700):
    """La foto de la polaroid: un paisaje sencillo hecho aquí (cielo de tarde, sol bajo, cuatro lomas y un lago)."""
    r = np.random.default_rng(8)
    y, x = np.mgrid[0:1:px * 1j, 0:1:px * 1j]
    C = lambda h: np.array(Plancha._c(h))
    en = lambda v, p, c: np.dstack([np.interp(v, p, [C(q)[i] for q in c]) for i in range(3)])
    a = en(y, [.35, .52, .72, 1], ["#F0C890", "#E3B58C", "#A9B0A6", "#6F8C92"])
    d = np.hypot(x - .66, y - .60)
    a += np.exp(-(d / .16) ** 2)[..., None] * [.30, .20, .06]
    a = np.where((d < .055)[..., None], C("#FFF1CF"), a)
    loma = lambda z, q, s: z + q * sum(np.sin(x[0] * f * 6.28 + p) / f ** 1.1 for f, p in zip((1, 2.3, 4.1, 9, 17), r.uniform(0, 6.28, 5) + s))
    for z, q, c in ((.50, .045, "#8E9C93"), (.43, .040, "#64786F"), (.36, .034, "#43594F")):
        h = loma(z, q, z)
        a = np.where((y < h)[..., None], C(c) + (y - z)[..., None] * .5, a)
    agua = y < .27
    a = np.where(agua[..., None], a[::-1][round(px * .46):][:px] if False else en(y, [0, .27], ["#3E5154", "#B79F83"]), a)
    a += (agua * np.exp(-((x - .66) / (.03 + .25 * (.27 - y).clip(0))) ** 2) * (.5 + .5 * np.sin(y * 420 + 5 * np.sin(x * 25))))[..., None] * [.45, .33, .16]
    h = loma(.10, .05, 2.2)
    a = np.where((y < h)[..., None], C("#26302A"), a)
    for tx, ta in ((.12, .30), (.20, .20), (.27, .25), (.07, .17)):  # pinos en la orilla
        q = ((y - .08) / ta).clip(0, 1)
        w = ta * .20 * (1 - q) ** .85 * (.55 + .45 * (1 - (q * 9 + .35 * np.sin(x * 160)) % 1)) + .0015
        a = np.where(((abs(x - tx) < w) & (y > .05) & (y < .08 + ta))[..., None], C("#1E2822"), a)
    a = (a - .5) * .86 + .53
    a *= (1 - .38 * (np.hypot(x - .5, y - .5) / .7) ** 2.4)[..., None]
    p = Plancha(.05, .05, px=px)
    p.a[:] = np.clip(a + r.normal(0, .018, (px, px))[..., None], 0, 1)
    return p


def impreso(im, brillo=0.0, fibra=.8, nombre="impreso"):
    """Papel con una Plancha (o una imagen) impresa. `brillo` 1: papel de foto."""
    im = im.imagen() if isinstance(im, Plancha) else im
    m = papel(nombre=nombre, fibra=fibra * (1 - brillo))
    t = m.node_tree
    n = t.nodes.new("ShaderNodeTexImage")
    n.image, n.extension = im, "EXTEND"
    t.links.new(n.outputs[0], next(q for q in t.nodes if q.type == "HUE_SAT").inputs["Color"])
    if brillo:
        b = t.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Sheen Weight"].default_value = .38, 0
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .55 * brillo, .10
    return m


# ── papel que se dobla y objetos que comparten malla ───────────────────
def hornea(o):
    """Deja los modificadores hechos malla, para poder repetirla sin coste."""
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    return o


def copia(o, en=(0, 0, 0), gira=(0, 0, 0)):
    """Otro objeto con la misma malla."""
    return obj(o.name.split(".")[0], o.data, None, en, gira)


def pose(o, nombre, puntos):
    """Añade a `o` una pose (shape key) con sus vértices en `puntos`. Se anima con anima_pose()."""
    if not o.data.shape_keys:
        o.shape_key_add(name="reposo", from_mix=False)
    k = o.shape_key_add(name=nombre, from_mix=False)
    k.data.foreach_set("co", np.asarray(puntos, np.float32).ravel())
    k.slider_min, k.slider_max = -1, 1
    k.value = 0
    return k


def anima_pose(o, nombre, claves, modo="CUBIC", sale="EASE_IN_OUT"):
    """claves = [(segundo, valor)…]: cuánto hay de esa pose en cada momento (0 a 1)."""
    k = o.data.shape_keys
    for t, v in claves:
        k.key_blocks[nombre].value = v
        k.key_blocks[nombre].keyframe_insert("value", frame=1 + t * FPS)
    for c in curvas(k.animation_data.action):
        if f'"{nombre}"' in c.data_path:
            for p in c.keyframe_points:
                p.interpolation, p.easing = modo, sale


def hoja(nombre, ancho, alto, mat, comba=.0008, semilla=0, grueso=.00016, nu=16, nv=30, arriba=False, enrolla=0):
    """Una hoja tumbada (x, y), nunca plana del todo. `arriba`: el origen es su borde de arriba. `enrolla`: grados de la pose "enrolla" (se levanta desde abajo)."""
    r = random.Random(semilla)
    a, b, c, d = [r.uniform(0, 6.28) for _ in range(4)]
    alza = lambda u, v: comba * (.5 * math.sin(3.1 * u + a) * math.sin(2.7 * v + b) + .35 * math.sin(6 * u + 4 * v + c) + 1.2 * r_esq(u, v))
    r_esq = lambda u, v: max(0, abs(u - .5) + abs(v - .5) - .72) ** 1.5 * 3
    f = lambda u, v: ((u - .5) * ancho, (v - 1 if arriba else v - .5) * alto, alza(u, v))
    o = rejilla(nombre, f, nu, nv, mat, grueso=grueso, funde=False)
    if enrolla:
        P = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, A = i / nu, math.radians(enrolla) * (.86 + .28 * i / nu)
                s = np.linspace(0, 1 - j / nv, 24)
                g = A * s ** 1.4
                P.append(((u - .5) * ancho, -np.trapezoid(np.cos(g), s) * alto, np.trapezoid(np.sin(g), s) * alto))
        pose(o, "enrolla", P)
    return o


def cuerda(nombre, camino, radio, mat, cabos=3, paso=None, poses={}, lados=7, pelos=0):
    """Cuerda de verdad, de cabos retorcidos. `poses`: otros caminos con el mismo largo, {"tensa": puntos}. `pelos`: fibras sueltas."""
    paso = paso or radio * 6.5

    def reparte(p, n):
        p = np.asarray(p, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s = np.linspace(0, d[-1], n)
        return np.stack([np.interp(s, d, p[:, i]) for i in range(3)], 1), d[-1]
    largo = reparte(camino, 2)[1]
    n = max(12, int(largo / paso * 9))
    an = np.linspace(0, 2 * math.pi, lados, endpoint=False)

    def malla(p):
        p, _ = reparte(p, n)
        T = np.gradient(p, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        N = np.empty_like(p)
        a = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0))
        for i in range(n):
            a = a - T[i] * a.dot(T[i])
            a /= np.linalg.norm(a) + 1e-12
            N[i] = a
        B = np.cross(T, N)
        V = []
        for c in range(cabos):
            w = np.linspace(0, largo / paso * 2 * math.pi, n) + 2 * math.pi * c / cabos
            q = radio * (.52 if cabos > 2 else .50)
            e = p + (np.cos(w)[:, None] * N + np.sin(w)[:, None] * B) * q
            r = radio * (.56 if cabos > 2 else .52)
            V.append(e[:, None] + r * (np.cos(an)[None, :, None] * N[:, None] + np.sin(an)[None, :, None] * B[:, None]))
        return np.concatenate([v.reshape(-1, 3) for v in V])
    V = malla(camino)
    F = [(c * n * lados + i * lados + j, c * n * lados + i * lados + (j + 1) % lados, c * n * lados + (i + 1) * lados + (j + 1) % lados, c * n * lados + (i + 1) * lados + j) for c in range(cabos) for i in range(n - 1) for j in range(lados)]
    F += [tuple(c * n * lados + i * lados + j for j in range(lados)) for c in range(cabos) for i in (0, n - 1)]
    me = D.meshes.new(nombre)
    me.from_pydata(V.tolist(), [], F)
    o = suaviza(obj(nombre, me, mat), 60)
    for q, c in poses.items():
        pose(o, q, malla(c))
    if pelos:
        r = np.random.default_rng(5)
        i = r.integers(0, len(V), pelos)
        g = r.normal(0, 1, (pelos, 3))
        g /= np.linalg.norm(g, axis=1)[:, None]
        e = alambre("pelos", [[tuple(V[a]), tuple(V[a] + b * radio * .8 + (0, 0, radio * .1)), tuple(V[a] + b * radio * 1.5)] for a, b in zip(i, g)], radio * .035, mat, lados=0)
        e.parent = o
    return o


def fibra(color="#C9A877", nombre="canamo"):
    """Cáñamo o hilo de algodón: mate, con hebras finas a lo largo."""
    m, t, N, L, b = T._nuevo(nombre)
    L.new(_mezcla(t, _ruido(t, 900, 6, a=0, b=1), color, "#" + "".join(f"{int(int(color[i:i + 2], 16) * .58):02X}" for i in (1, 3, 5))), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value, b.inputs["Sheen Weight"].default_value = .95, .1, .5
    _relieve(t, _ruido(t, 2600, 4), .6, .0002)
    return m


# ── objetos de mesa ────────────────────────────────────────────────────
def calendario(dias=(1, 2, 3), en=(0, 0, 0), gira=0, ancho=.046, alto=.056, banda="#B4523A"):
    """Calendario de taco en su peana de madera (62 x 78 x 38 mm). Solo lleva el número del día: `dias`, el de arriba primero (hasta unos 12).

    p["hoja0"], p["hoja1"]… son las hojas sueltas; arranca(p, i, t) las arranca. Debajo queda un taco grueso con el último número.
    """
    p = padre("calendario", en, gira)
    w = mueble("walnut_veneer", .10, .55, 1.1, 0)
    incl, E = 13, .0058
    pega(p, caja("peana", (ancho + .016, .038, .0075), w, (0, .004, 0), r=.0012))
    c = padre("cara", (0, -.0045, .0085 + (alto + .004) * math.cos(math.radians(incl))))
    c.location.y += (alto + .004) * math.sin(math.radians(incl))
    c.rotation_euler.x = math.radians(90 - incl)
    t = caja("respaldo", (ancho + .009, alto + .017, .0045), w, (0, -alto / 2 + .0015, -.0045), r=.0010)
    canto = papel("#E9DFC9", "canto-taco")
    q = canto.node_tree
    co, wa = q.nodes.new("ShaderNodeTexCoord"), _pon(q, "TexWave", Scale=600, Distortion=1.2, Detail=2)
    wa.bands_direction = "Z"
    q.links.new(co.outputs["Object"], wa.inputs["Vector"])
    _relieve(q, wa.outputs[1], .5, .0002)
    pega(c, t, caja("taco", (ancho, alto, E), canto, (0, -alto / 2, 0), r=.0002))

    def cara(d, i):
        h = Plancha(ancho, alto, "#F3EAD7", 620)
        h.forma([(-ancho / 2, alto * .5), (ancho / 2, alto * .5), (ancho / 2, alto * .5 - .0125), (-ancho / 2, alto * .5 - .0125)], banda)
        h.texto(str(d), 0, -.0055, .041 if len(str(d)) < 3 else .030, "#2A211B", NEGRA)
        h.raya(-ancho * .40, -alto * .43, ancho * .40, -alto * .43, .0003, "#8A7A66", .8)
        return impreso(h, nombre=f"dia-{d}")
    for i, d in enumerate(dias):
        ultima = i == len(dias) - 1
        o = hoja(f"hoja-{d}", ancho, alto, cara(d, i), .0004, i, .00014, arriba=True, enrolla=0 if ultima else 175)
        o.location.z = E + .0003 + (len(dias) - 1 - i) * .00035
        o.location.x = random.Random(i).uniform(-.0002, .0002)
        pega(c, o)
        p[f"hoja{i}"] = o
    la = metal(rugoso=.28, usado=.5, nombre="laton-cal")
    z = E + .0004 + len(dias) * .00035
    pega(c, caja("regleta", (ancho + .0016, .0062, .0009), la, (0, -.0026, z), r=.0003))
    for s in (-1, 1):
        pega(c, torno("tornillo", [(0, .0011), (.0009, .0009), (.0015, .0002), (.0015, 0), (0, 0)], la, (s * ancho * .36, -.0026, z + .0009), 24))
    pega(p, c)
    return p


def arranca(p, i, t, dura=.75, hacia=(.05, .05, .13)):
    """Arranca la hoja `i` del calendario en el segundo `t`: se enrolla desde abajo, se suelta y sale volando hacia `hacia` (derecha, arriba, hacia cámara)."""
    o = p[f"hoja{i}"]
    a = Vector(o.location)
    anima_pose(o, "enrolla", [(t, 0), (t + dura * .42, .85), (t + dura, .35)], "SINE")
    clave(o, t + dura * .28, location=a, rotation_euler=(0, 0, 0))
    clave(o, t + dura * .50, location=a + Vector((.004, .008, .012)), rotation_euler=(-.25, .12, -.10))
    clave(o, t + dura, location=a + Vector(hacia), rotation_euler=(-1.0, .7, -.9))
    _entrada(o, "location", [("QUAD", "EASE_IN"), ("SINE", "EASE_IN_OUT")])
    _entrada(o, "rotation_euler", [("QUAD", "EASE_IN"), ("SINE", "EASE_IN_OUT")])
    return o


def lacre(r=.0066, color="#7C1D1A"):
    """Sello de lacre con el asterisco de Claude estampado. Tumbado; mide 13 mm."""
    p = padre("lacre")
    m = liso(color, .30, relieve=.12, grano=900, mancha=.25, barniz=.35, nombre="lacre")
    m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .08
    m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (.002, .0006, .0004)

    def f(u, v):
        a = 6.28318 * u
        R = r * (1 + .07 * math.sin(2 * a + .7) + .05 * math.sin(3 * a + 2) + .03 * math.sin(7 * a))
        q = v * R
        z = .00095 + .00085 * _suavon((q - r * .66) / (r * .13)) * math.sqrt(max(0, 1 - max(0, (v - .84) / .16) ** 2))
        z = z * (1 if v < .999 else 0) if v > .84 else z
        return (q * math.cos(a), q * math.sin(a), z)
    pega(p, rejilla("cera", f, 90, 36, m, cerrada=True, angulo=70))
    l = recorte("asterisco", contorno_claude(r * 1.02), .0005, m, (0, 0, .0011), (0, 0, 8), .00012)
    pega(p, l)
    return p


def sobre(en=(0, 0, 0), gira=0, ancho=.074, alto=.050, color="#CDB58C", dentro="#7E8F86", abierto=0, sello=True):
    """Sobre de cartas tumbado, visto por la solapa, con su carta dentro. p["solapa"] (la abre abre()), p["carta"] (sale hacia +y), p["lacre"] va pegado a la solapa.

    Para verlo de pie, gira el padre: p.rotation_euler.x = radianes(70).
    """
    p = padre("sobre", en, gira)
    m, f = papel(color, "kraft-claro", 1.3), papel(dentro, "forro")
    W, H, g = ancho / 2, alto / 2, .00035
    pega(p, recorte("trasera", [redondo(ancho, alto, .0012, 5)], g, m, (0, 0, g / 2), r=.0001))
    pega(p, recorte("forro", [redondo(ancho - .003, alto - .003, .001, 4)], .00012, f, (0, 0, g + .0001), r=.00003))
    h = Plancha(ancho - .006, alto - .005, "#F4EDDD", 800).renglones(alto * .36, -alto * .38, .10, .0021, 1.55, semilla=9)
    c = hoja("carta", ancho - .006, alto - .005, impreso(h, nombre="carta"), .0005, 3, .0002)
    c.location = (0, 0, g + .0008)
    pega(p, c)
    p["carta"] = c

    def ala(nombre, base, punta, z, comba=.0006, redonda=.12, monta=0):
        """Una solapa: triángulo de punta redonda que sale de la recta `base` y sube un poco en medio."""
        (ax, ay), (bx, by), (cx, cy) = base[0], base[1], punta

        def q(u, v):
            w = (1 - v) if v < 1 - redonda else redonda * math.sqrt(max(0, 1 - ((v - 1 + redonda) / redonda) ** 2)) * .9 + .0001
            mx, my = (ax + bx) / 2, (ay + by) / 2
            v2 = v if v < 1 - redonda else 1 - redonda + (v - 1 + redonda) * .75
            return (mx + (cx - mx) * v2 + (ax - bx) * (.5 - u) * w, my + (cy - my) * v2 + (ay - by) * (.5 - u) * w, z + monta * _suavon(v / .10) + comba * math.sin(math.pi * min(1, v * .9 + .05)) + .0004 * v)
        return rejilla(nombre, q, 20, 40, m, grueso=g, funde=False)
    z = g + .0016
    pega(p, ala("izquierda", ((-W + .0004, -H), (-W + .0004, H)), (-.004, 0), z), ala("derecha", ((W - .0004, H), (W - .0004, -H)), (.004, 0), z + .0002))
    pega(p, ala("abajo", ((W, -H + .0004), (-W, -H + .0004)), (0, H * .22), z + .0006))
    e = padre("solapa", (0, H - .0002, g * .5))
    s = ala("solapa-papel", ((-W, 0), (W, 0)), (0, -alto * .62), 0, .0008, .16, z + .0010)
    pega(e, s)
    if sello:
        l = lacre()
        l.location, l.rotation_euler.z = (.0004, -alto * .55, z + .0019), .2
        pega(e, l)
        p["lacre"] = l
    e.rotation_euler.x = -math.radians(abierto)
    pega(p, e)
    p["solapa"] = e
    return p


def abre(p, t0, t1, grados=172, carta=0.0):
    """Abre la solapa del sobre entre t0 y t1. `carta`: cuántos metros asoma después la carta (0,03 la saca más de la mitad)."""
    s = p["solapa"]
    clave(s, t0, rotation_euler=(s.rotation_euler.x, 0, 0))
    clave(s, t1, rotation_euler=(-math.radians(grados), 0, 0))
    ritmo(s, "CUBIC")
    if carta:
        c = p["carta"]
        lleva(c, t1 - .05, t1 + .45, tuple(Vector(c.location) + Vector((0, carta, .0006))))
    return p


def polaroid(en=(0, 0, 0), gira=0, ancho=.054, foto_=None, comba=1.0):
    """Polaroid tumbada (54 x 66 mm), un poco curvada. `foto_`: una Plancha o imagen cuadrada; si no, el paisaje."""
    p = padre("polaroid", en, gira)
    a, l = ancho, ancho * 1.216
    alza = lambda x, y: comba * (1.1 * x * x + .55 * (y + l * .1) ** 2) + .0005
    m = papel("#EFE9DB", "polaroid", .5)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    f = lambda w, h, cy, z: (lambda u, v: ((u - .5) * w, (v - .5) * h + cy, alza((u - .5) * w, (v - .5) * h + cy) + z))
    lado, cy = a * .80, l * .5 - a * .10 - a * .40
    pega(p, rejilla("marco", f(a, l, 0, 0), 16, 20, m, grueso=.0007, funde=False))
    pega(p, rejilla("borde", f(lado * 1.025, lado * 1.025, cy, .00037), 12, 12, liso("#1B1917", .4, nombre="borde-foto"), grueso=.00006, funde=False))
    pega(p, rejilla("foto", f(lado, lado, cy, .00043), 12, 12, impreso(foto_ or paisaje(), 1, nombre="foto"), grueso=.00006, funde=False))
    return p


def clip(largo=.020, mat=None):
    """Clip de alambre, tumbado, para morder el borde de arriba de un papel que está en z = 0. El borde del papel pasa por y = 0."""
    L, w = largo, largo * .30
    arco = lambda cx, cy, rx, a0, a1, z0, z1: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 14)), cy + abs(rx) * math.sin(math.radians(a0 + (a1 - a0) * i / 14)), z0 + (z1 - z0) * i / 14) for i in range(15)]
    d, h = .0007, .0006
    q = [(w * .25, -L * .24, d + h * .4)] + arco(-w * .05, -L * .70, w * .30, 0, -180, d, d) + arco(w * .03, L * .03, w * .38, 180, 0, d * .6, -d * .4) + arco(-w * .02, -L * .76, w * .43, 0, -180, -d, -d) + [(-w * .45, -L * .2, -d)]
    return alambre("clip", [suave(q, 160)], largo * .026, mat or metal("#B9B6AE", .18, .2, "clip"), lados=4)


def papeles(n=14, en=(0, 0, 0), gira=0, ancho=.056, alto=.076, con_clip=True, semilla=2):
    """Montón de papeles escritos, un poco desordenados, con su clip. Alto del montón: p["alto"]. p["papel0"] es el de abajo."""
    p, r = padre("papeles", en, gira), random.Random(semilla)
    base = [hoja("papel", ancho, alto, impreso(Plancha(ancho, alto, c, 760).renglones(alto * .40, -alto * .40, .13, .0022, 1.55, semilla=i), nombre=f"escrito-{i}"), .0009, i, .00018) for i, c in enumerate(("#F3ECDD", "#EDE4D0"))]
    for b in base:
        hornea(b)
    z = .0006
    for i in range(n):
        o = base[i % 2] if i < 2 else copia(base[i % 2])
        s = .4 if con_clip and i > n - 5 else 1
        o.location, o.rotation_euler.z = (r.uniform(-.0016, .0016) * s, r.uniform(-.0014, .0014) * s, z), math.radians(r.gauss(0, 1.5) * s)
        z += .00042
        pega(p, o)
        p[f"papel{i}"] = o
    p["alto"] = z
    if con_clip:
        c = clip()
        c.location, c.rotation_euler.z = (-ancho * .24, alto / 2 - .0008, z + .0002), math.radians(3)
        pega(p, c)
        p["clip"] = c
    return p


def pantalla_cine(en=(0, 0, 0), gira=0, ancho=.084, imagen=None, fuerza=1.6):
    """Pantalla de proyección con trípode (84 x 62 mm de lienzo, 118 de alto). `imagen`: Plancha o imagen que se ve proyectada, con luz propia."""
    p, H = padre("pantalla", en, gira), ancho * .74
    n, a = liso("#26262A", .45, relieve=.3, grano=1500, nombre="negro-mate"), metal("#A9A79F", .30, .5, "aluminio")
    z0 = .036
    if imagen:
        im = imagen.imagen() if isinstance(imagen, Plancha) else imagen
        m, t, N, L, b = T._nuevo("proyectado")
        i = N.new("ShaderNodeTexImage")
        i.image, i.extension = im, "EXTEND"
        L.new(i.outputs[0], b.inputs["Emission Color"])
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Emission Strength"].default_value = rgb("#8A8880"), .9, fuerza
    else:
        m = liso("#E6E1D4", .85, relieve=.35, grano=3000, nombre="lienzo")
    comba = lambda u, v: -.0012 * math.sin(math.pi * u) * math.sin(math.pi * v)
    b = .0030
    pega(p, rejilla("borde", lambda u, v: ((u - .5) * (ancho + 2 * b), -.0004 + comba(u, v), z0 + (v - .0) * (H + 2 * b)), 20, 16, n, grueso=.0003, funde=False))
    l = rejilla("lienzo", lambda u, v: ((u - .5) * ancho, -.0009 + comba(u, v), z0 + b + v * H), 20, 16, m, grueso=.0002, funde=False)
    pega(p, l)
    p["lienzo"] = l
    zt = z0 + H + 2 * b
    x = ancho / 2 + b + .002
    pega(p, barra("barra-alta", (-x, -.0002, zt), (x, -.0002, zt), .0013, .0013, a), barra("carcasa", (-x, .0010, z0 - .0022), (x, .0010, z0 - .0022), .0040, .0040, n, .0010))
    for s in (-1, 1):
        pega(p, barra("tapon", (s * x, .0010, z0 - .0022), (s * (x + .0022), .0010, z0 - .0022), .0043, .0040, a, .0008))
    y = .0075
    pega(p, barra("mastil", (0, y, .014), (0, y, zt + .007), .0014, .0012, a), barra("gancho", (0, y, zt + .0045), (0, -.0002, zt + .0005), .0008, .0008, a), bola("remate", .0020, n, (0, y, zt + .0080)), barra("abrazadera", (0, y, z0 - .0060), (0, y, z0 + .0010), .0030, .0030, n))
    for g in (-90, 30, 150):
        q = Vector((.030 * math.cos(math.radians(g)), y + .030 * math.sin(math.radians(g)), .0012))
        pega(p, barra("pata", (0, y, .0255), q, .0013, .0010, a), bola("taco", .0017, n, q), barra("tirante", (0, y, .0140), Vector((0, y, .0140)).lerp(q, .52) + Vector((0, 0, .0052)), .0006, .0006, a))
    return p


def caballete(laminas=(None,), en=(0, 0, 0), gira=0, ancho=.070, alto=.052):
    """Caballete de madera (120 mm) con cartulinas apoyadas. `laminas`: Planchas o imágenes, la de delante primero; None = en blanco. p["lamina0"]… se levantan con lleva()."""
    p = padre("caballete", en, gira)
    m, la = mueble("oak_veneer_01", .08, .72, .95, 0), metal(rugoso=.3, usado=.5, nombre="laton-cab")
    incl = math.radians(12)
    pata = lambda x0, x1: barra("pata", (x0, -.018, 0), (x1, .0075, .118), .0021, .0018, m)
    pega(p, pata(-.034, -.0085), pata(.034, .0085), barra("trasera", (0, .046, 0), (0, .0085, .112), .0021, .0018, m))
    for s in (-1, 1):
        pega(p, barra("tornillo", (s * .0095, .0035, .108), (s * .0095, .0110, .108), .0009, .0009, la))
    pega(p, caja("travesano", (.026, .0034, .0060), m, (0, .0040, .104), (-12, 0, 0), .0008))
    c = padre("cara", (0, -.0118, .046))
    c.rotation_euler.x = math.pi / 2 - incl
    pega(c, caja("repisa", (ancho * .95, .0032, .0110), m, (0, -.0016, -.0016), r=.0008), caja("tope", (ancho * .95, .0052, .0018), m, (0, .0004, .0078), r=.0006))
    for i, q in enumerate(laminas):
        mt = impreso(q, nombre=f"lamina-{i}") if q else papel("#EFE6D3", "lamina")
        o = hoja(f"lamina{i}", ancho, alto, mt, .0003, i, .0009)
        o.location, o.rotation_euler.z = (random.Random(i).uniform(-.0006, .0006), alto / 2 + .0004, .0012 + .0013 * (len(laminas) - 1 - i)), math.radians(random.Random(i + 5).uniform(-.5, .5))
        pega(c, o)
        p[f"lamina{i}"] = o
    pega(p, c)
    return p


def timbre(en=(0, 0, 0), diametro=.062):
    """Timbre de recepción de latón (62 mm de ancho, 41 de alto). p["pulsador"] baja 2,2 mm con toca()."""
    p, k = padre("timbre", en), diametro / .062
    la, ne = metal(rugoso=.24, usado=.12, nombre="laton-timbre"), liso("#1C1A19", .28, barniz=.5, mancha=.3, nombre="lacado")
    base = torno("base", [(0, 0), (.0290, 0), (.0305, .0012), (.0308, .0040), (.0290, .0062), (.0262, .0072), (.0255, .0084), (0, .0088)], ne)
    aro = torno("aro", [(.0262, .0072), (.0272, .0076), (.0272, .0086), (.0262, .0090)], la)
    cu = [(.0272 * math.cos(a) ** .82, .0118 + .0205 * math.sin(a)) for a in np.linspace(0, 1.40, 30)]
    per = [(.0262, .0112), (.0280, .0104), (.0288, .0110), (.0280, .0120)] + cu[1:] + [(.0042, .0322), (0, .0322)]
    camp = torno("campana", per, la, vueltas=128)
    eje = torno("collar", [(.0042, .0322), (.0044, .0330), (.0036, .0338), (.0026, .0340), (.0026, .0322)], la, vueltas=40)
    b = padre("pulsador")
    pega(b, torno("vastago", [(0, .0318), (.0017, .0318), (.0017, .0378), (.0046, .0381), (.0052, .0388), (.0050, .0398), (.0036, .0408), (0, .0411)], la, vueltas=48))
    c = padre("campana-eje")
    pega(c, camp, eje)
    pega(p, base, aro, c, b)
    p["pulsador"], p["campana"] = b, c
    p.scale = (k,) * 3
    return p


def toca(p, t, veces=1, cada=.22):
    """Toca el timbre en el segundo `t` (cuando el pulsador llega abajo). `veces`: din, din, din."""
    b, c = p["pulsador"], p["campana"]
    for i in range(veces):
        q = t + i * cada
        clave(b, q - .06, location=(0, 0, 0))
        clave(b, q, location=(0, 0, -.0022))
        clave(b, q + .10, location=(0, 0, 0))
        for j in range(8):  # la campana tiembla y se apaga
            clave(c, q + j * .034, rotation_euler=(math.radians(.55 * (-1) ** j * .72 ** j) * (j > 0), math.radians(.3 * (-1) ** (j // 2) * .7 ** j) * (j > 0), 0))
    ritmo(b, "SINE")
    return p


def vaso(alto=.036, color="#EDE3CF", rayas="#B4523A"):
    """Vaso de cartón de pie, con dos rayas y el borde enrollado. Mide 36 mm de alto y 32 de boca."""
    r0, r1, g = alto * .30, alto * .44, .0005
    m = papel(color, "vaso", .8)
    t = m.node_tree
    c, s = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(c.outputs["Object"], s.inputs[0])
    r = t.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, rgb(color), .30, rgb(rayas)
    for q, h in ((.58, color), (.66, rayas), (.72, color)):
        x = e.new(q)
        x.color = rgb(h)
    d = t.nodes.new("ShaderNodeMath")
    d.operation, d.inputs[1].default_value = "DIVIDE", alto
    t.links.new(s.outputs[2], d.inputs[0])
    t.links.new(d.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], next(q for q in t.nodes if q.type == "HUE_SAT").inputs["Color"])
    R = .0011
    aro = [(r1 + R * .3 + R * math.cos(a), alto - R + R * math.sin(a)) for a in np.linspace(-1.2, 3.4, 12)]
    p = padre("vaso")
    pega(p, torno("carton", [(0, .0020), (r0 - .0014, .0020), (r0 - .0010, 0), (r0, 0), (r0 + .0002, .0008), (r1, alto - 2 * R)] + aro + [(r1 - g, alto - 2 * R), (r0 - g, .0024), (0, .0024)], m, vueltas=80))
    pega(p, alambre("junta", [[(-.0003, -(r0 + .0002), .001), (-.0003, -(r1 + .0001), alto - 2 * R)]], .00016, m, lados=1))
    return p


def telefono(a=(-.075, 0, .016), b=(.075, 0, .016), cuelga=.02, estira=.010, hilo="#D8C49A"):
    """Dos vasos de cartón unidos por un hilo flojo. `a` y `b`: el centro del culo de cada vaso (las bocas miran hacia fuera). tensa() lo pone tirante.

    Sobre la mesa, z = 0,016. p["vaso0"], p["vaso1"], p["hilo"].
    """
    p, a, b = padre("telefono"), Vector(a), Vector(b)
    d = (b - a).normalized()
    u = np.linspace(0, 1, 60)[:, None]
    A, B = np.array(a), np.array(b)
    r = .00055
    flojo = A + (B - A) * u + np.array([0, 0, -1]) * cuelga * 4 * u * (1 - u) + np.array([0, .010, 0]) * np.sin(u * 7) * u * (1 - u) * 4 * min(1, cuelga / .02)
    flojo[:, 2] = np.maximum(flojo[:, 2], r * 1.3)
    A2, B2 = A - np.array(d) * estira, B + np.array(d) * estira
    recto = A2 + (B2 - A2) * u
    onda = flojo + np.array([0, 0, 1]) * np.sin(u * 5 * math.pi) * .004 * np.sin(u * math.pi)
    h = cuerda("hilo", flojo, r, fibra(hilo, "hilo"), 2, .0032, dict(tensa=recto, onda=onda), 6)
    pega(p, h)
    for i, (c, e) in enumerate(((a, -d), (b, d))):
        v = vaso()
        v.location = c - e * .0021
        v.rotation_euler = e.to_track_quat("Z", "Y").to_euler()
        w = bola("nudo", .0013, h.active_material, c + e * .0010, .8)
        pega(p, v, w)
        p[f"vaso{i}"] = v
        p[f"nudo{i}"] = w
    p["hilo"], p["estira"], p["dir"] = h, estira, tuple(d)
    return p


def tensa(p, t0, t1, tiembla=True):
    """Los dos vasos se separan y el hilo queda tirante entre t0 y t1; después vibra un poco."""
    anima_pose(p["hilo"], "tensa", [(t0, 0), (t1, 1)], "SINE")
    d = Vector(p["dir"]) * p["estira"]
    for i, s in ((0, -1), (1, 1)):
        for n in ("vaso", "nudo"):
            o = p[f"{n}{i}"]
            clave(o, t0, location=tuple(o.location))
            clave(o, t1, location=Vector(o.location) + d * s)
            ritmo(o, "SINE")
    if tiembla:
        vibra(p, t1, .5, .35)
    return p


def vibra(p, t, dura=.6, fuerza=.5):
    """La voz corre por el hilo: vibra desde `t` durante `dura`."""
    n = max(2, round(dura * FPS / 1.5))
    anima_pose(p["hilo"], "onda", [(t + i * dura / n, fuerza * (-1) ** i * (1 - i / n) * (i > 0)) for i in range(n + 1)], "SINE")
    return p


def escalera(n=4, en=(0, 0, 0), gira=0, ancho=.040, fondo=.044, sube=.018, madera_="oak_veneer_01"):
    """Escalera de bloques macizos que sube hacia la derecha: el peldaño i mide (i + 1) x `sube` de alto. Centrada en x.

    p["peldano0"]… y p["sitio0"]… (x, y, z del centro de cada peldaño, para poner al muñeco: Vector(p["sitio2"])).
    """
    p, r = padre("escalera", en, gira), random.Random(3)
    m = mueble(madera_, .13, .82, .95, .10, 0, (.35, .6))
    for i in range(n):
        x = (i - (n - 1) / 2) * (ancho + .0004)
        o = caja("peldano", (ancho, fondo + r.uniform(-.0006, .0006), sube * (i + 1)), m, (x, r.uniform(-.0004, .0004), 0), (0, 0, r.uniform(-.35, .35)), .0011)
        pega(p, o)
        p[f"peldano{i}"], p[f"sitio{i}"] = o, (x, 0, sube * (i + 1))
    return p


def flexo(alto=.044, color="#3C5A4C", vatios=.22):
    """Flexo de brazo articulado (44 mm) con luz de verdad. La base está en el origen y la pantalla cae hacia +x. p["luz"], p["bombilla"]; se enciende con enciende()."""
    p, k = padre("flexo"), alto / .044
    la, es = metal(rugoso=.25, usado=.5, nombre="laton-flexo"), liso(color, .30, barniz=.4, mancha=.2, nombre="esmalte")
    pega(p, torno("base", [(0, 0), (.0074, 0), (.0080, .0006), (.0078, .0016), (.0060, .0024), (.0020, .0030), (.0015, .0042), (0, .0042)], es, vueltas=56))
    a, b, c = Vector((0, 0, .0040)), Vector((-.0085, 0, .0225)), Vector((.0060, 0, .0405))
    for s in (-1, 1):
        y = Vector((0, s * .0011, 0))
        pega(p, barra("brazo", a + y, b + y, .0005, .0005, la), barra("antebrazo", b + y, c + y, .0005, .0005, la))
    for q in (a, b, c):
        pega(p, barra("rotula", q - Vector((0, .0020, 0)), q + Vector((0, .0020, 0)), .0012, .0012, la))
    mu = [a.lerp(b, .15 + .5 * i / 90) + Vector((.0013 + .0006 * math.cos(i * 1.05), .0006 * math.sin(i * 1.05), .0005)) for i in range(91)]
    pega(p, alambre("muelle", [mu], .00014, la, lados=1))
    h = padre("cabeza", c)
    pa = torno("pantalla", [(.0016, .0050), (.0022, .0046), (.0026, .0020), (.0040, -.0010), (.0076, -.0060), (.0080, -.0076), (.0077, -.0077), (.0073, -.0060), (.0037, -.0012), (.0022, .0018), (0, .0030)], es, vueltas=64)
    i = torno("reflector", [(.0074, -.0072), (.0071, -.0058), (.0036, -.0014), (.0021, .0012), (0, .0020)], liso("#EDE6D6", .4, nombre="reflector"), vueltas=48)
    bo = bola("bombilla", .0021, brilla("#FFD9A0", 0, "bombilla"), (0, 0, -.0034))
    l = D.lights.new("bombilla", "POINT")
    l.energy, l.color, l.shadow_soft_size = 0, kelvin(2900), .0016
    lo = D.objects.new("luz-flexo", l)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (0, 0, -.0062)
    pega(h, pa, i, bo, lo)
    h.rotation_euler.y = math.radians(-24)
    pega(p, h)
    p.scale = (k,) * 3
    p["luz"], p["bombilla"], p["cabeza"], p["vatios"] = lo, bo, h, vatios * k * k
    return p


def enciende(p, t=0, apaga=None):
    """Enciende el flexo (o el escritorio) en el segundo `t`, con el parpadeo de una bombilla vieja; `apaga`: cuándo se apaga."""
    p = p["flexo"] if "flexo" in p else p
    l, e = p["luz"].data, p["bombilla"].active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    pasos = [(t - .01, 0), (t, .7), (t + .05, .15), (t + .11, 1)] if t > 0 else [(0, 1)]
    if apaga:
        pasos += [(apaga, 1), (apaga + .07, 0)]
    for s, v in pasos:
        l.energy, e.default_value = v * p["vatios"], v * 14
        l.keyframe_insert("energy", frame=1 + s * FPS)
        e.keyframe_insert("default_value", frame=1 + s * FPS)
    return p


def escritorio(en=(0, 0, 0), gira=0, encendido=True):
    """Escritorio de muñeco (70 x 34 x 34 mm) con flexo, cuaderno, lápiz y un cajón. p["flexo"] y enciende(p, t); la superficie está en p["alto"]."""
    p = padre("escritorio", en, gira)
    m, la = mueble("walnut_veneer", .09, .70, 1.15, 0), metal(rugoso=.28, usado=.5, nombre="laton-esc")
    W, F, H = .070, .034, .034
    pega(p, caja("tablero", (W, F, .0026), m, (0, 0, H - .0026), r=.0007), caja("faldon", (W - .008, F - .007, .0068), m, (0, 0, H - .0094), r=.0004))
    for x in (-1, 1):
        for y in (-1, 1):
            pega(p, barra("pata", (x * (W / 2 - .0045), y * (F / 2 - .0045), 0), (x * (W / 2 - .0070), y * (F / 2 - .0062), H - .0030), .0011, .0022, m))
    pega(p, caja("cajon", (.026, .0012, .0052), m, (.013, -(F - .007) / 2 - .0004, H - .0086), r=.0004), bola("tirador", .0011, la, (.013, -(F - .007) / 2 - .0020, H - .0060)))
    f = flexo()
    f.location, f.rotation_euler.z = (-.0245, .0060, H), math.radians(-14)
    pega(p, f)
    q = hoja("cuaderno", .017, .021, impreso(Plancha(.017, .021, "#F3ECDD", 420).renglones(.0085, -.0085, .12, .0012, 1.6, semilla=4)), .0004, 1, .00018)
    q.location, q.rotation_euler.z = (.0015, -.0030, H + .0009), math.radians(7)
    pega(p, caja("tapa", (.0180, .0222, .0006), cuero("#5A2F1E", .03), (.0015, -.0030, H), (0, 0, 7), .0002), q)
    lz = pega(padre("lapiz", (.0150, -.0040, H + .0008)), barra("palo", (0, -.0080, 0), (0, .0070, 0), .0007, .0007, liso("#C08A2C", .4, nombre="lapiz")), barra("mina", (0, -.0080, 0), (0, -.0106, 0), .0007, .0001, madera()))
    lz.rotation_euler.z = math.radians(-24)
    pega(p, lz)
    lb = [(caja("libro", (.0150, .0105, .0026), tela(c, "rough_linen", .03, .6, "tapa-libro"), (.0250, .0075, H + .0026 * i), (0, 0, g), .0005)) for i, (c, g) in enumerate((("#3E6B66", 4), ("#8E3D2A", -6)))]
    pega(p, *lb)
    p["flexo"], p["alto"] = f, H
    if encendido:
        enciende(f, 0)
    return p


def camino_marana(radio=.024, vueltas=95, semilla=7, r=.0010):
    """Los puntos de una maraña apoyada en la mesa: la cuerda va de un lado a otro de una bola sin orden, y los dos cabos quedan fuera."""
    g = np.random.default_rng(semilla)
    d, P = np.array([1., 0, 0]), []
    for i in range(vueltas):
        while True:  # el punto siguiente cae a entre 45 y 130 grados del anterior: vueltas largas y quiebros
            e = g.normal(0, 1, 3)
            e /= np.linalg.norm(e)
            if -.64 < e.dot(d) < .70:
                break
        d = e
        P.append(d * radio * (1 - .55 * g.random() ** 2.2))
    q = suave(P, vueltas * 26)
    q *= np.minimum(1, radio * 1.05 / np.linalg.norm(q, axis=1))[:, None]
    q[:, 2] = q[:, 2] * .80 + radio * .70
    a = suave([(-radio * 2.6, -radio * .5, r), (-radio * 1.9, -radio * .75, r), (-radio * 1.25, -radio * .55, r), (-radio * .8, -radio * .5, r * 4), q[0]], 160)
    b = suave([q[-1], (radio * .8, -radio * .55, r * 5), (radio * 1.25, -radio * .8, r), (radio * 1.8, -radio * .6, r), (radio * 2.4, -radio * .95, r)], 160)
    q = np.vstack([a[:-1], q, b[1:]])
    q[:, 2] = np.where(q[:, 2] < 3 * r, r + 2 * r * np.exp((q[:, 2] - 3 * r) / (3 * r)), q[:, 2])
    for _ in range(3):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def marana(en=(0, 0, 0), gira=0, radio=.024, vueltas=95, grosor=.0010, color="#C4A06C", semilla=7):
    """Maraña de cuerda de unos 5 cm, apoyada en la mesa, con los dos cabos sueltos."""
    p = padre("marana", en, gira)
    o = cuerda("cuerda", camino_marana(radio, vueltas, semilla, grosor), grosor, fibra(color), 3, pelos=900, lados=5)
    pega(p, o)
    return p


# Un nudo simple de cuerda de radio 1, apretado con una simulación: ningún tramo se mete en otro.
NUDO = [(-51.9, 0.2, 2.6), (-50.4, -1.2, 1.4), (-48.9, -2.6, 0.5), (-47.2, -4.1, 0.1), (-45.5, -5.6, 0.0), (-43.8, -7.0, 0.0), (-42.0, -8.3, 0.0), (-40.1, -9.5, 0.0), (-38.1, -10.5, 0.0), (-36.1, -11.4, 0.0), (-34.0, -12.0, 0.0), (-31.8, -12.4, 0.0), (-29.6, -12.5, 0.0), (-26.9, -12.2, 0.0), (-24.7, -11.7, 0.0), (-22.7, -11.1, 0.0), (-20.6, -10.4, 0.0), (-18.6, -9.6, 0.0), (-16.6, -8.7, 0.0), (-14.6, -7.9, 0.0), (-12.6, -7.0, 0.0), (-10.7, -6.0, 0.0), (-9.0, -5.1, 0.9), (-7.3, -4.4, 2.1), (-5.5, -3.7, 1.3), (-4.0, -2.8, 0.0), (-2.2, -1.7, 0.0), (-0.2, -1.0, 0.0), (1.9, -0.7, 0.0), (3.8, 0.2, 0.0), (5.7, 1.4, 0.0), (7.1, 2.9, 0.0), (6.7, 4.9, 0.0), (4.7, 5.5, 0.0), (2.8, 4.6, 0.0), (1.0, 3.5, 0.1), (0.2, 2.3, 1.7), (-0.0, -0.3, 2.0), (-0.2, -2.3, 1.7), (-1.0, -3.5, 0.1), (-2.8, -4.6, 0.0), (-4.7, -5.5, 0.0), (-6.7, -4.9, 0.0), (-7.1, -2.9, 0.0), (-5.7, -1.4, 0.0), (-3.8, -0.2, 0.0), (-1.9, 0.7, 0.0), (0.2, 1.0, 0.0), (2.2, 1.7, 0.0), (4.0, 2.8, 0.0), (5.5, 3.7, 1.3), (7.3, 4.4, 2.1), (9.0, 5.1, 0.9), (10.7, 6.0, 0.0), (12.6, 7.0, 0.0), (14.6, 7.9, 0.0), (16.6, 8.7, 0.0), (18.6, 9.6, 0.0), (20.6, 10.4, 0.0), (22.7, 11.1, 0.0), (24.7, 11.7, 0.0), (26.9, 12.2, 0.0), (29.6, 12.5, 0.0), (31.8, 12.4, 0.0), (34.0, 12.0, 0.0), (36.1, 11.4, 0.0), (38.1, 10.5, 0.0), (40.1, 9.5, 0.0), (42.0, 8.3, 0.0), (43.8, 7.0, 0.0), (45.5, 5.6, 0.0), (47.2, 4.1, 0.1), (48.9, 2.6, 0.5), (50.4, 1.2, 1.4), (51.9, -0.2, 2.6)]


def nudo(en=(0, 0, 0), gira=0, grosor=.0020, color="#C4A06C"):
    """Una cuerda gorda con un nudo simple en medio (mide 52 veces su grosor de lado a lado: 10 cm)."""
    p = padre("nudo", en, gira)
    pega(p, cuerda("cuerda", suave(NUDO, 900) * grosor + [0, 0, grosor], grosor, fibra(color), 3, pelos=420))
    return p


def torre(pisos=9, en=(0, 0, 0), gira=0, largo=.036, textura="oak_veneer_01", semilla=1):
    """Torre de bloques de madera, tres por piso y cruzados (36 mm de lado, 7 de alto por piso). p["bloque0"]…: el piso i lleva 3i, 3i+1 y 3i+2. p["alto"]."""
    p, r = padre("torre", en, gira), random.Random(semilla)
    a, h = largo / 3, largo * .195
    b = hornea(caja("bloque", (largo * .995, a * .965, h * .985), mueble(textura, .10, .92, .95, .16), r=.0006))
    for i in range(pisos):
        g = 90 * (i % 2)
        for j in range(3):
            d = (j - 1) * a
            o = b if i == j == 0 else copia(b)
            o.location = ((d if g else 0) + r.gauss(0, .00035), (0 if g else d) + r.gauss(0, .00035), i * h)
            o.rotation_euler.z = math.radians(g + r.gauss(0, .55))
            pega(p, o)
            p[f"bloque{3 * i + j}"] = o
    p["alto"] = pisos * h
    return p


def reloj_arena(en=(0, 0, 0), gira=0, alto=.072):
    """Reloj de arena (72 mm): dos tapas y tres columnas de madera, cristal y arena que cae con corre()."""
    p, k = padre("reloj-arena", en, gira), alto / .072
    m, zc, H = madera("#6B3F26", "nogal-torneado"), .036, .0305
    tapa = [(0, 0), (.0200, 0), (.0212, .0008), (.0212, .0022), (.0196, .0030), (.0186, .0046), (0, .0046)]
    pega(p, torno("tapa", tapa, m), torno("tapa", [(r, .072 - z) for r, z in tapa], m))
    for g in (90, 210, 330):
        x, y = .0168 * math.cos(math.radians(g)), .0168 * math.sin(math.radians(g))
        pega(p, torno("columna", [(.0010, .0040), (.0017, .0060), (.0011, .0080), (.0013, .0200), (.0018, .0345), (.0021, .0360), (.0018, .0375), (.0013, .0520), (.0011, .0640), (.0017, .0660), (.0010, .0680)], m, (x, y, 0), 28))

    def R(z):
        t = min(1, abs(z - zc) / H)
        return .0011 + .0122 * (1 - (1 - t) ** 2.4) ** .85 * (1 - .22 * max(0, (t - .82) / .18) ** 2)
    zs = np.concatenate([np.linspace(zc - H, zc, 40) , np.linspace(zc, zc + H, 40)[1:]])
    pega(p, torno("cristal", [(R(z), z) for z in zs] + [(R(z) - .0005, z) for z in zs[::-1]] + [(R(zs[0]), zs[0])], cristal("#F4F8F4", nombre="cristal-reloj"), vueltas=80))
    q = liso("#EBC795", .95, relieve=.8, grano=6000, mancha=.15, nombre="arena")
    ra = lambda z: R(z) - .0008

    def arriba(f):
        h = .0004 + H * .74 * f ** .46
        b = [(ra(zc + h * i / 16) * (.98 if i else .5), zc + h * i / 16) for i in range(17)]
        r1 = b[-1][0]
        return [(0, zc - .0002)] + b + [(r1 * (1 - i / 10), b[-1][1] - min(h * .8, r1 * .42 * (i / 10) ** 1.3)) for i in range(1, 11)]

    def abajo(g):
        zf = zc - H + .0006
        za = zf + .0004 + H * .80 * g ** .45
        c = [z for z in np.linspace(zf, za, 200) if za - .50 * ra(z) <= z]
        zp = c[0] if c else za
        rb = min(ra(zp), (za - zf) / .50)
        lado = [(min(rb, ra(z)), z) for z in np.linspace(zf, zp, 14)]
        return [(0, zf)] + lado + [(rb * (1 - i / 12), zp + (za - zp) * (i / 12) ** 1.12) for i in range(1, 13)]
    N = 9
    for nombre, f in (("arena-arriba", lambda s: arriba(max(.0008, 1 - s))), ("arena-abajo", lambda s: abajo(max(.002, s)))):
        forma = [torno(nombre, f(i / (N - 1)), q, vueltas=56) for i in range(N)]
        o = forma[0]
        for i, w in enumerate(forma[1:], 1):
            pose(o, f"p{i}", [v.co for v in w.data.vertices])
            D.objects.remove(w)
        pega(p, o)
        p[nombre] = o
    h = torno("chorro", [(0, 0), (.00042, 0), (.00034, H * .5), (.00050, H), (0, H)], q, (0, 0, zc - H + .001), 12)
    pega(p, h)
    p["chorro"], p["pasos"] = h, N
    p.scale = (k,) * 3
    llena(p, .12)
    return p


def _arena(p, s):
    """Reparte el valor de las poses para una cantidad caída `s` (0 a 1)."""
    N = p["pasos"]
    x = s * (N - 1)
    for n in ("arena-arriba", "arena-abajo"):
        for i in range(1, N):
            p[n].data.shape_keys.key_blocks[f"p{i}"].value = max(0, 1 - abs(x - i))
            yield p[n].data.shape_keys.key_blocks[f"p{i}"]


def llena(p, s):
    """Deja el reloj parado con `s` (0 a 1) de la arena ya caída."""
    list(_arena(p, s))


def corre(p, t0, t1, desde=.05, hasta=.95):
    """La arena cae entre t0 y t1. El chorro solo se ve mientras cae."""
    n = max(2, round((t1 - t0) * 10))
    for j in range(n + 1):
        for b in _arena(p, desde + (hasta - desde) * j / n):
            b.keyframe_insert("value", frame=1 + (t0 + (t1 - t0) * j / n) * FPS)
    for o in ("arena-arriba", "arena-abajo"):
        for c in curvas(p[o].data.shape_keys.animation_data.action):
            for q in c.keyframe_points:
                q.interpolation = "LINEAR"
    c = p["chorro"]
    for t, v in ((t0 - .02, 0), (t0 + .08, 1), (t1, 1), (t1 + .1, 0)):
        clave(c, t, scale=(v or .001, v or .001, 1))
    return p


def vela(en=(0, 0, 0), alto=.040, palmatoria=True, encendida=True, vatios=.11):
    """Vela de cera a medio gastar en su palmatoria de latón (54 mm con llama). p["llama"], p["luz"]; titila(p, dura) le da vida."""
    p, r = padre("vela", en), .0088
    z0 = .0040 if palmatoria else 0
    m, t, N, L, b = T._nuevo("cera")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = rgb("#E9DCC0"), .42
    b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value = .55, (.006, .0035, .0018), 1
    b.inputs["Coat Weight"].default_value = .15
    _relieve(t, _ruido(t, 160, 4), .12, .0003)
    if encendida:  # la cera de arriba deja pasar la luz de la llama
        c, s, g = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange")
        L.new(c.outputs["Object"], s.inputs[0])
        L.new(s.outputs[2], g.inputs["Value"])
        g.inputs["From Min"].default_value, g.inputs["From Max"].default_value, g.inputs["To Max"].default_value = alto * .45, alto * 1.02, .09
        g.interpolation_type = "SMOOTHSTEP"
        L.new(g.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = rgb("#FF9A3C")
    lag = [(.6, .40, 1.1), (1.9, .62, .8), (3.4, .30, 1.0), (4.6, .55, 1.25), (5.5, .22, .8)]

    def f(u, v):
        a = 6.28318 * u
        borde = .0014 * math.sin(a + .5) + .0007 * math.sin(3 * a)
        if v < .62:
            z = (alto + borde) * v / .62
            q = r * (1 + .012 * math.sin(3 * a + z * 90))
            for g, hasta, w in lag:
                d = (a - g + math.pi) % 6.28318 - math.pi
                lar = 1 - _suavon((alto * (1 - hasta) - z) / .003 + .5) if False else _suavon((z - alto * (1 - hasta)) / .0016)
                got = math.exp(-((z - alto * (1 - hasta) - .0012) / .0016) ** 2)
                q += w * math.exp(-(d * r / .0011) ** 2) * (.0009 * lar + .0009 * got)
        elif v < .74:
            w = (v - .62) / .12
            q, z = r * (1 - .10 * w), alto + borde + .0007 * math.sin(w * math.pi / 1.3)
        else:
            w = (v - .74) / .26
            q, z = r * .90 * (1 - w), alto + borde * (1 - w) + .0005 - .0036 * _suavon(w * 1.7)
        return (q * math.cos(a), q * math.sin(a), z)
    pega(p, rejilla("cera", f, 110, 80, m, cerrada=True, en=(0, 0, z0), angulo=75))
    zt = z0 + alto - .0031
    me = suave([(0, 0, zt - .001), (.0001, 0, zt + .0030), (.0006, 0, zt + .0052), (.0014, .0002, zt + .0062)], 20)
    pega(p, alambre("mecha", [me], .00045, liso("#1A1412", .95, nombre="mecha")))
    if palmatoria:
        la = metal(rugoso=.24, usado=.6, nombre="laton-vela")
        pega(p, torno("plato", [(0, .0010), (.0150, .0008), (.0200, .0022), (.0226, .0052), (.0232, .0054), (.0234, .0048), (.0208, .0014), (.0160, 0), (0, 0)], la))
        pega(p, torno("cazoleta", [(.0094, .0010), (.0104, .0030), (.0100, .0096), (.0108, .0102), (.0106, .0108), (.0094, .0104), (.0092, .0010)], la))
        asa = [(.0215 + .0062 + .0062 * math.cos(a), 0, .0062 + .0062 * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(520), 30)]
        pega(p, alambre("asa", [asa], .0011, la))
    if encendida:
        q = padre("llama", (.0010, 0, zt + .0040))
        m, t, N, L, b = T._nuevo("llama")
        c, s = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
        g, ra = N.new("ShaderNodeMapRange"), N.new("ShaderNodeValToRGB")
        g.inputs["From Min"].default_value, g.inputs["From Max"].default_value = -.001, .0125
        L.new(c.outputs["Object"], s.inputs[0])
        L.new(s.outputs[2], g.inputs["Value"])
        L.new(g.outputs[0], ra.inputs[0])
        e = ra.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0, (.05, .12, .9, .10), 1, (1, .28, .04, .25)
        for x, col in ((.12, (.25, .16, .35, .25)), (.28, (1, .42, .08, .8)), (.50, (1, .72, .30, 1)), (.78, (1, .55, .15, .95))):
            w = e.new(x)
            w.color = col
        em, tr, mx, lw, ml = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMath")
        em.inputs["Strength"].default_value, lw.inputs["Blend"].default_value = 5.5, .35
        in_ = N.new("ShaderNodeMath")
        in_.operation, in_.inputs[0].default_value = "SUBTRACT", 1
        L.new(lw.outputs["Facing"], in_.inputs[1])
        ml.operation = "MULTIPLY"
        L.new(in_.outputs[0], ml.inputs[0])
        L.new(ra.outputs["Alpha"], ml.inputs[1])
        L.new(ra.outputs["Color"], em.inputs["Color"])
        L.new(ml.outputs[0], mx.inputs[0])
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
        ll = torno("fuego", [(0, -.0008)] + [(.0025 * math.sin(math.pi * x ** .62) ** .9 * (1 - .25 * x), -.0008 + .0135 * x) for x in np.linspace(.03, .97, 26)] + [(0, .0127)], m, vueltas=32)
        ll.visible_shadow = False
        lz = D.lights.new("vela", "POINT")
        lz.energy, lz.color, lz.shadow_soft_size = vatios, kelvin(1950), .0030
        lo = D.objects.new("luz-vela", lz)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (0, 0, .0055)
        pega(q, ll, lo)
        pega(p, q)
        p["llama"], p["luz"], p["vatios"] = q, lo, vatios
    return p


def titila(p, dura, semilla=2, fuerza=1.0):
    """La llama vive: baila y la luz sube y baja un poco durante `dura` segundos."""
    r, q, l = random.Random(semilla), p["llama"], p["luz"].data
    t = 0
    while t < dura + .2:
        a = r.uniform(-1, 1) * fuerza
        clave(q, t, scale=(1 - .06 * a, 1 - .06 * a, 1 + .13 * a), rotation_euler=(math.radians(r.gauss(0, 2.6) * fuerza), math.radians(r.gauss(0, 3.4) * fuerza), 0))
        l.energy = p["vatios"] * (1 + .11 * a)
        l.keyframe_insert("energy", frame=1 + t * FPS)
        t += r.uniform(.08, .20)
    return p


# ── el logo de Claude ──────────────────────────────────────────────────
CLAUDE_D = "M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z"


def contorno_claude(alto):
    """El asterisco de Claude como lista de contornos, centrado y con `alto` metros."""
    d = CLAUDE_D
    num, i, x, y, orden, q, fuera, ini = re.compile(r"[\s,]*(-?\d*\.?\d+)"), 0, 0.0, 0.0, "", [], [], (0, 0)

    def n():
        nonlocal i
        m = num.match(d, i)
        i = m.end()
        return float(m[1])

    def bandera():
        nonlocal i
        while d[i] in " ,":
            i += 1
        i += 1
        return d[i - 1]
    while i < len(d):
        while i < len(d) and d[i] in " ,\n":
            i += 1
        if i >= len(d):
            break
        if d[i].isalpha():
            orden, i = d[i], i + 1
        rel, o = orden.islower(), orden.lower()
        bx, by = (x, y) if rel else (0, 0)
        if o == "z":
            fuera.append(q)
            q, (x, y) = [], ini
            continue
        if o in "ml":
            x, y = bx + n(), by + n()
            if o == "m":
                ini, orden = (x, y), "l" if rel else "L"
        elif o == "h":
            x = bx + n()
        elif o == "v":
            y = by + n()
        elif o == "c":
            a, b, c, e, f, g = bx + n(), by + n(), bx + n(), by + n(), bx + n(), by + n()
            for t in (.2, .4, .6, .8):
                s = 1 - t
                q.append((s ** 3 * x + 3 * s * s * t * a + 3 * s * t * t * c + t ** 3 * f, s ** 3 * y + 3 * s * s * t * b + 3 * s * t * t * e + t ** 3 * g))
            x, y = f, g
        elif o == "a":  # los dos arcos del logo son casi rectos
            n(), n(), n(), bandera(), bandera()
            x, y = bx + n(), by + n()
        q.append((x, y))
    if q:
        fuera.append(q)
    k = alto / 24
    sal = []
    for q in fuera:
        w = [((a - 12) * k, (12 - b) * k) for a, b in q]
        sal.append([p for j, p in enumerate(w) if math.dist(p, w[j - 1]) > alto * 1e-4])
    return sal


def logo_claude(alto=.050, de="cartulina", en=(0, 0, 0), gira=0, de_pie=False, color="#D9683F", recuesta=9):
    """El asterisco de Claude recortado: `de` "cartulina" (naranja sobre alma blanca, 2,4 mm), "laton" (4 mm) o "madera". Tumbado o `de_pie` (recostado unos grados, que es como coge la luz)."""
    p, g = padre("logo-claude", en, gira), padre("logo-cara")
    c = contorno_claude(alto)
    if de == "cartulina":
        pega(g, recorte("alma", c, .0018, papel("#E9DDC6", "carton-pluma", 1.4), (0, 0, .0009), r=.00008), recorte("cartulina", c, .0006, papel(color, "naranja", 1.2), (0, 0, .0021), r=.00015))
    elif de == "laton":
        pega(g, recorte("laton", c, .0042, metal("#D9B06A", .34, .5, "laton-logo"), (0, 0, .0021), r=.00055))
        g.children[0].data.bevel_resolution = 3
    else:
        pega(g, recorte("madera", c, .0046, madera(color, "logo-madera"), (0, 0, .0023), r=.0005))
    if de_pie:
        g.rotation_euler.x = math.pi / 2 - math.radians(recuesta)
    pega(p, g)
    if de_pie:
        g.location.z = alto * .487 * math.cos(math.radians(recuesta))
    p["cara"] = g
    return p


# ── pruebas ────────────────────────────────────────────────────────────
def _mundo(cual="nogal", **k):
    if not D.objects.get("mesa"):
        plato(cual, **k)


def desfile(c, *cuadros):
    """Muchas pruebas en UN turno de Blender: cada cuadro es (prueba, momento de 0 a 1) y sale en un fotograma distinto. DURA = cuadros / 30."""
    s = bpy.context.scene
    _mundo()
    for i, (fn, u) in enumerate(cuadros):
        antes, acc, k = set(D.objects), set(D.actions), type("Momento", (), dict(dura=2, n=60, palabras=[]))()
        fn(k)
        sube = i + 1 - (1 + u * (k.n - 1))
        for a in set(D.actions) - acc:
            for v in curvas(a):
                for q in v.keyframe_points:
                    q.co.x += sube
                    q.handle_left.x += sube
                    q.handle_right.x += sube
        s.timeline_markers.new(f"c{i}", frame=i + 1).camera = s.camera
        e = padre("cuadro")
        for o in set(D.objects) - antes - {e}:
            if o.parent is None and o.type != "CAMERA":
                o.parent = e
        for f, y in ((-5, 40), (i + .5, 0), (i + 1.5, 40)):
            e.location = (0, y, 0)
            e.keyframe_insert("location", frame=f)
        ritmo(e, "CONSTANT")


def prueba_cuatro(c):
    _mundo()
    for i, (n, x) in enumerate((("haiku", -.060), ("sonnet", -.024), ("opus", .016), ("fable", .058))):
        personaje(n, (x, .002 * i, 0), 6 * (1.5 - i), al_lado=False)
    rodada(c, (0, -.62, .15), (0, 0, .040), 74, 4)


def _uno(c, n, x=-.008, a=.004):
    _mundo()
    p = personaje(n, (x, 0, 0), -6)
    rodada(c, (.02, -.36, .10), (a, 0, .040), 85, 4, (0, -.012, .045))
    return p


def prueba_haiku(c):
    _uno(c, "haiku")


def prueba_haiku_patina(c):
    """Haiku llega rodando en su monopatín."""
    _mundo()
    p = personaje("haiku", subido=True)
    rueda(p, 0, c.dura * .7, (.004, 0, 0), (-.16, 0, 0), "EASE_OUT")
    rodada(c, (.06, -.36, .09), (0, 0, .034), 80, 4)


def prueba_sonnet(c):
    """A Sonnet le cae el birrete del cielo y le encaja."""
    p = _uno(c, "sonnet")
    cae(p["birrete"], c.dura * .4)


def prueba_opus(c):
    _uno(c, "opus")


def prueba_fable(c):
    _uno(c, "fable")


def prueba_espalda(c):
    _mundo()
    personaje("haiku", (-.022, 0, 0), 215)
    personaje("fable", (.022, .004, 0), 150, al_lado=False)
    rodada(c, (0, -.40, .12), (0, 0, .040), 85, 4)


def prueba_calendario(c):
    _mundo()
    p = calendario((12, 13, 14), gira=-10)
    arranca(p, 0, c.dura * .3)
    rodada(c, (.02, -.38, .13), (0, 0, .040), 80, 4)


def prueba_sobre(c):
    """Sobre de pie que se abre y asoma la carta."""
    _mundo()
    p = sobre(gira=-6)
    p.rotation_euler.x, p.location.z = math.radians(58), .0215
    abre(p, c.dura * .3, c.dura * .55, carta=.024)
    rodada(c, (.01, -.36, .17), (0, .004, .026), 80, 4)


def prueba_papeles(c):
    _mundo()
    papeles(18, (-.022, .012, 0), 9)
    polaroid((.036, -.030, .001), -11)
    rodada(c, (.01, -.20, .36), (.004, -.004, 0), 75, 4)


def prueba_pantalla(c):
    _mundo()
    pantalla_cine((0, .01, 0), -14, imagen=paisaje())
    rodada(c, (0, -.52, .12), (0, 0, .058), 78, 4)


def prueba_caballete(c):
    _mundo()
    h = Plancha(.070, .052, "#EFE6D3").forma(contorno_claude(.034)[0], "#C9623F")
    p = caballete((h, None, None), gira=16)
    lleva(p["lamina0"], c.dura * .4, c.dura * .9, (.05, .06, .05))
    rodada(c, (0, -.52, .13), (0, 0, .058), 78, 4)


def prueba_timbre(c):
    _mundo()
    toca(timbre(), c.dura * .5, 2)
    rodada(c, (.03, -.33, .12), (0, 0, .020), 80, 4)


def prueba_telefono(c):
    _mundo()
    p = telefono((-.040, 0, .016), (.040, .010, .016))
    tensa(p, c.dura * .4, c.dura * .8)
    rodada(c, (.01, -.62, .20), (0, 0, .020), 72, 4)


def prueba_escalera(c):
    _mundo()
    p = escalera()
    for i, n in enumerate(QUIEN):
        personaje(n, tuple(p[f"sitio{i}"]), 8 - 5 * i, al_lado=False)
    rodada(c, (.02, -.80, .20), (0, 0, .070), 78, 4.5)


def prueba_escritorio(c):
    _mundo()
    p = escritorio(gira=10, encendido=False)
    enciende(p, c.dura * .5)
    rodada(c, (.03, -.40, .15), (0, 0, .036), 80, 4)


def prueba_marana(c):
    _mundo()
    marana()
    rodada(c, (0, -.34, .17), (0, 0, .016), 78, 4)


def prueba_nudo(c):
    _mundo()
    nudo(gira=8)
    rodada(c, (0, -.26, .20), (0, 0, .004), 78, 4)


def prueba_torre(c):
    _mundo()
    p = torre(9, gira=32)
    b = p["bloque13"]
    lleva(b, 0, c.dura * .8, tuple(Vector(b.location) + Vector((0, -.022, 0))))
    rodada(c, (0, -.42, .12), (0, 0, .034), 80, 4)


def prueba_reloj(c):
    _mundo()
    corre(reloj_arena(gira=20), 0, c.dura)
    rodada(c, (0, -.38, .10), (0, 0, .038), 80, 4)


def prueba_vela(c):
    _mundo(luz=.35)
    titila(vela(), c.dura)
    rodada(c, (0, -.34, .11), (0, 0, .032), 80, 4)


def prueba_logo(c):
    _mundo()
    logo_claude(.046, "cartulina", (-.018, -.012, 0), 7)
    logo_claude(.052, "laton", (.014, .030, 0), -16, de_pie=True)
    rodada(c, (.01, -.34, .19), (0, .006, .018), 80, 4.5)


def prueba_tanda1(c):
    desfile(c, (prueba_haiku, .5), (prueba_haiku_patina, .5), (prueba_sonnet, 1), (prueba_opus, .5), (prueba_fable, .5), (prueba_cuatro, .5), (prueba_espalda, .5), (prueba_escalera, .5))


def prueba_tanda2(c):
    desfile(c, (prueba_calendario, .42), (prueba_sobre, .1), (prueba_sobre, 1), (prueba_papeles, .5), (prueba_pantalla, .5), (prueba_caballete, .1), (prueba_timbre, .5), (prueba_telefono, 0))


def prueba_tanda3(c):
    desfile(c, (prueba_telefono, 1), (prueba_escritorio, 1), (prueba_marana, .5), (prueba_nudo, .5), (prueba_torre, 1), (prueba_reloj, .5), (prueba_vela, .5), (prueba_logo, .5))
