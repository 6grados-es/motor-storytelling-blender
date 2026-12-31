"""El taller: con qué se construye una maqueta y cómo se fotografía. Corre DENTRO de Blender (gratis, en local, sin límite).

Todo va a tamaño real, en metros: una piscina de juguete mide 0,24. Así el desenfoque, las sombras y la luz salen solos como en una foto macro.
La mesa es z = 0. Mirando desde la cámara: x a la derecha, y hacia el fondo, z arriba.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import os

import bpy
from mathutils import Euler, Matrix, Vector

CASA = Path(__file__).resolve().parent.parent
ACT = CASA / "activos"
D = bpy.data
FPS = 30


# ── arrancar ───────────────────────────────────────────────────────────
def tipografia(f):
    """Las letras de Apple no están en Windows: Georgia sí, con otro nombre, y en vez de Helvetica va una libre que es casi igual."""
    f = str(f)
    if os.path.exists(f):
        return f
    n, w = os.path.basename(f), os.path.join(os.environ.get("SystemRoot", "C:/Windows"), "Fonts")
    q = {"Georgia.ttf": "georgia.ttf", "Georgia Bold.ttf": "georgiab.ttf", "Georgia Italic.ttf": "georgiai.ttf", "SuperClarendon.ttc": "georgiab.ttf"}.get(n)
    return os.path.join(w, q) if q else str(Path(__file__).resolve().parent.parent / "tipos/TeXGyreHeros-Bold.otf")


def tarjeta(p):
    """Con qué se rueda aquí: la gráfica del Mac, la NVIDIA, la AMD o la Intel. Sin ninguna, el procesador, que va muchísimo más despacio."""
    hay = {x[0] for x in p.get_device_types(bpy.context)}
    for x in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        if x in hay:
            p.compute_device_type = x
            p.get_devices()
            if any(d.type == x for d in p.devices):
                return x
    return "NONE"


def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = tipo = tarjeta(p)
    # Sin esto, Blender compila un programa a medida de CADA escena antes de la primera foto: de 1 a 4 minutos con el Mac ocupado. El genérico ya está compilado y guardado.
    p.kernel_optimization_level = os.environ.get("OPTIMIZA", "OFF")
    p.get_devices()
    for d in p.devices:
        d.use = d.type == tipo
    s.cycles.device = "CPU" if tipo == "NONE" else "GPU"
    s.render.fps = FPS
    s.world = D.worlds.new("mundo")
    return s


def calidad(ancho=720, muestras=48, limpio=True):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = ancho, ancho * 16 // 9
    s.render.resolution_percentage = 100
    c = s.cycles
    c.samples = muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .03
    c.use_denoising = limpio
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = True
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 8, 3, 3, 8, 12, 0
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = .5
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.compression = 15


# ── materiales ─────────────────────────────────────────────────────────
def _nuevo(n):
    m = D.materials.new(n)
    m.use_nodes = True
    t = m.node_tree
    return m, t, t.nodes, t.links, t.nodes["Principled BSDF"]


def _img(t, f, dato=False):
    n = t.nodes.new("ShaderNodeTexImage")
    n.image = D.images.load(str(f), check_existing=True)
    if dato:
        n.image.colorspace_settings.name = "Non-Color"
    return n


def rgb(h):
    """Un color #RRGGBB, en lineal."""
    h = h.lstrip("#")
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def foto(nombre, mide=.5, gira=0, oscuro=1.0, satura=1.0, brillo=None, relieve=1.0, caja=False):
    """Material con una textura fotografiada de `activos/texturas`. `mide`: cuántos metros cubre la foto. `caja`: para objetos con volumen."""
    m, t, N, L, b = _nuevo(nombre)
    c, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / mide,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(gira))
    L.new(c.outputs["Object"], mp.inputs["Vector"])
    d = ACT / "texturas" / nombre
    ims = {k: _img(t, d / f"{k}.jpg", k != "color") for k in ("color", "normal", "rugoso") if (d / f"{k}.jpg").exists()}
    for i in ims.values():
        L.new(mp.outputs[0], i.inputs[0])
        if caja:
            i.projection, i.projection_blend = "BOX", .2
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = satura, oscuro
    L.new(ims["color"].outputs[0], h.inputs["Color"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    if "rugoso" in ims:
        if brillo is None:
            L.new(ims["rugoso"].outputs[0], b.inputs["Roughness"])
        else:
            r = N.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = brillo
            L.new(ims["rugoso"].outputs[0], r.inputs["Value"])
            L.new(r.outputs[0], b.inputs["Roughness"])
    if "normal" in ims and not caja:
        q = N.new("ShaderNodeNormalMap")
        q.inputs["Strength"].default_value = relieve
        L.new(ims["normal"].outputs[0], q.inputs["Color"])
        L.new(q.outputs[0], b.inputs["Normal"])
    elif "normal" in ims:
        q = N.new("ShaderNodeBump")
        q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = .25 * relieve, .0006
        L.new(ims["color"].outputs[0], q.inputs["Height"])
        L.new(q.outputs[0], b.inputs["Normal"])
    return m


def liso(color, rugoso=.5, metal=0.0, relieve=0.0, grano=400, mancha=.0, barniz=0.0, nombre="liso"):
    """Pintura, plástico, metal o cerámica. `relieve` (0 a 1) le da poro; `mancha`, que el color no sea perfecto."""
    m, t, N, L, b = _nuevo(nombre)
    b.inputs["Base Color"].default_value = rgb(color)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rugoso, metal
    b.inputs["Coat Weight"].default_value = barniz
    c = N.new("ShaderNodeTexCoord")
    if mancha:
        r = N.new("ShaderNodeTexNoise")
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = grano / 10, 6
        L.new(c.outputs["Object"], r.inputs["Vector"])
        h = N.new("ShaderNodeHueSaturation")
        h.inputs["Color"].default_value = rgb(color)
        q = N.new("ShaderNodeMapRange")
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = .3, .7
        q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = 1 - mancha, 1 + mancha * .5
        L.new(r.outputs[0], q.inputs["Value"])
        L.new(q.outputs[0], h.inputs["Value"])
        L.new(h.outputs[0], b.inputs["Base Color"])
    if relieve:
        r = N.new("ShaderNodeTexNoise")
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = grano, 5
        L.new(c.outputs["Object"], r.inputs["Vector"])
        q = N.new("ShaderNodeBump")
        q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = relieve, .0005
        L.new(r.outputs[0], q.inputs["Height"])
        L.new(q.outputs[0], b.inputs["Normal"])
    return m


def papel(color="#F1E7D3", nombre="papel", fibra=1.0):
    """Cartulina: mate, con fibra que se ve de cerca y un poco de luz que la atraviesa."""
    m, t, N, L, b = _nuevo(nombre)
    c = N.new("ShaderNodeTexCoord")
    a, g = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value, a.inputs["Roughness"].default_value = 900, 8, .7
    g.inputs["Scale"].default_value, g.inputs["Detail"].default_value = 60, 3
    for r in (a, g):
        L.new(c.outputs["Object"], r.inputs["Vector"])
    h, q = N.new("ShaderNodeHueSaturation"), N.new("ShaderNodeMapRange")
    h.inputs["Color"].default_value = rgb(color)
    q.inputs["From Min"].default_value, q.inputs["From Max"].default_value, q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = .3, .7, .9, 1.04
    L.new(g.outputs[0], q.inputs["Value"])
    L.new(q.outputs[0], h.inputs["Value"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .92
    b.inputs["Specular IOR Level"].default_value = .2
    b.inputs["Sheen Weight"].default_value = .15
    z = N.new("ShaderNodeBump")
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .35 * fibra, .0004
    L.new(a.outputs[0], z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


def cristal(color="#FFFFFF", rugoso=0.0, ior=1.45, nombre="cristal"):
    """Cristal que deja pasar la luz a su sombra (sin esto, la sombra de un vaso sale negra)."""
    m, t, N, L, b = _nuevo(nombre)
    b.inputs["Base Color"].default_value = rgb(color)
    b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value, b.inputs["Transmission Weight"].default_value = rugoso, ior, 1
    l, tr, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    tr.inputs[0].default_value = tuple(.82 * x for x in rgb(color)[:3]) + (1,)
    L.new(l.outputs["Is Shadow Ray"], mx.inputs[0])
    L.new(b.outputs[0], mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def cristal_fino(color="#F6FBFA", nombre="cristal-fino", filo=.32):
    """Cristal de vaso: se ve lo de detrás limpio y solo el filo y los brillos dicen que es cristal. El de `cristal` dobla la luz de verdad y, sobre un fondo oscuro, sale negro."""
    m, t, N, L, b = _nuevo(nombre)
    w, g, tr, mx = N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeBsdfGlossy"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    l, r = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMath")
    w.inputs["Blend"].default_value = filo
    g.inputs["Color"].default_value, g.inputs["Roughness"].default_value = (1, 1, 1, 1), .03
    tr.inputs[0].default_value = rgb(color)
    r.operation, r.inputs[1].default_value = "MULTIPLY", .75
    q = N.new("ShaderNodeMath")
    q.operation = "SUBTRACT"
    q.inputs[0].default_value = 1
    L.new(l.outputs["Is Shadow Ray"], q.inputs[1])
    s = N.new("ShaderNodeMath")
    s.operation = "MULTIPLY"
    L.new(w.outputs["Fresnel"], r.inputs[0])
    L.new(r.outputs[0], s.inputs[0])
    L.new(q.outputs[0], s.inputs[1])
    L.new(s.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(g.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def azulejo(color="#2E9C9A", junta="#DDE8E2", lado=.006, nombre="azulejo"):
    m, t, N, L, b = _nuevo(nombre)
    c, k = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexBrick")
    k.offset, k.squash = 0, 1
    k.inputs["Scale"].default_value = 1
    k.inputs["Brick Width"].default_value = k.inputs["Row Height"].default_value = lado
    k.inputs["Mortar Size"].default_value, k.inputs["Mortar Smooth"].default_value = lado * .05, .2
    a = rgb(color)
    k.inputs["Color1"].default_value, k.inputs["Color2"].default_value = a, tuple(min(1, x * 1.55 + .01) for x in a[:3]) + (1,)
    k.inputs["Mortar"].default_value = rgb(junta)
    L.new(c.outputs["UV"], k.inputs["Vector"])
    L.new(k.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .12
    z = N.new("ShaderNodeBump")
    z.invert = True
    z.inputs["Strength"].default_value, z.inputs["Distance"].default_value = .8, .0004
    L.new(k.outputs["Fac"], z.inputs["Height"])
    L.new(z.outputs[0], b.inputs["Normal"])
    return m


# ── formas ─────────────────────────────────────────────────────────────
def obj(nombre, malla, mat=None, en=(0, 0, 0), gira=(0, 0, 0)):
    o = D.objects.new(nombre, malla)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = en, [math.radians(x) for x in gira]
    if mat:
        o.data.materials.append(mat)
    return o


def suaviza(o, angulo=35):
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new("bordes", "EDGE_SPLIT") if False else None
    o.data.set_sharp_from_angle(angle=math.radians(angulo))
    return o


def bisel(o, r=.0006, n=3):
    m = o.modifiers.new("bisel", "BEVEL")
    m.width, m.segments, m.limit_method = r, n, "ANGLE"
    return o


def caja(nombre, tam, mat, en=(0, 0, 0), gira=(0, 0, 0), r=.0008):
    """Una caja apoyada: `en` es el centro de su base."""
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    bmesh.ops.scale(b, vec=tam, verts=b.verts)
    bmesh.ops.translate(b, vec=(0, 0, tam[2] / 2), verts=b.verts)
    me = D.meshes.new(nombre)
    b.to_mesh(me)
    return bisel(obj(nombre, me, mat, en, gira), r)


def torno(nombre, perfil, mat, en=(0, 0, 0), vueltas=96, gira=(0, 0, 0)):
    """Una pieza de revolución (vaso, moneda, cuenco): `perfil` = [(radio, altura)…]."""
    b = bmesh.new()
    an = [[b.verts.new((r * math.cos(2 * math.pi * k / vueltas), r * math.sin(2 * math.pi * k / vueltas), z)) for k in range(vueltas)] if r > 1e-6 else [b.verts.new((0, 0, z))] for r, z in perfil]
    for p, q in zip(an, an[1:]):
        for k in range(vueltas):
            j = (k + 1) % vueltas
            v = [p[k % len(p)], p[j % len(p)], q[j % len(q)], q[k % len(q)]]
            v = list(dict.fromkeys(v))
            if len(v) > 2:
                b.faces.new(v)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = D.meshes.new(nombre)
    b.to_mesh(me)
    return suaviza(obj(nombre, me, mat, en, gira), 40)


def redondo(ancho, largo, r, n=12):
    """El contorno de un rectángulo de esquinas redondas, centrado."""
    p = []
    for cx, cy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            t = math.radians(a + 90 * k / n)
            p.append((cx * (ancho / 2 - r) + r * math.cos(t), cy * (largo / 2 - r) + r * math.sin(t)))
    return p


def recorte(nombre, contornos, grueso, mat, en=(0, 0, 0), gira=(0, 0, 0), r=.00025):
    """Un recorte de cartulina: uno o varios contornos cerrados (los de dentro hacen agujero), con su canto."""
    c = D.curves.new(nombre, "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution = max(1e-5, grueso / 2 - r), r, 1
    for q in contornos:
        s = c.splines.new("POLY")
        s.points.add(len(q) - 1)
        for p, (x, y) in zip(s.points, q):
            p.co = (x, y, 0, 1)
        s.use_cyclic_u = True
    return obj(nombre, c, mat, en, gira)


def letras(texto, fuente, alto, mat, en=(0, 0, 0), gira=(0, 0, 0), grueso=.0006, junta=1.0, centro=True):
    c = D.curves.new("letras", "FONT")
    c.body, c.size, c.extrude, c.space_character = texto, alto, grueso / 2, junta
    c.font = D.fonts.load(tipografia(fuente), check_existing=True)
    c.align_x, c.align_y = ("CENTER" if centro else "LEFT"), "CENTER"
    return obj("letras", c, mat, en, gira)


def trae(nombre, en=(0, 0, 0), gira=0, alto=None, solo=None):
    """Un objeto de `activos/modelos`, apoyado en `en` y con `alto` metros. Devuelve su padre (se mueve y gira él)."""
    antes = set(D.objects)
    bpy.ops.import_scene.gltf(filepath=str(ACT / "modelos" / nombre / f"{nombre}.gltf"))
    q = [o for o in D.objects if o not in antes]
    if solo is not None:
        fuera = [o for o in q if o.type == "MESH" and solo not in o.name]
        q = [o for o in q if o not in fuera]
        for o in fuera:
            D.objects.remove(o)
    bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in q if o.type == "MESH" for c in o.bound_box]
    a, b = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
    k = alto / (b.z - a.z) if alto else 1
    e = D.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(e)
    dentro = D.objects.new(nombre + "-dentro", None)
    bpy.context.scene.collection.objects.link(dentro)
    dentro.parent = e
    for o in q:
        if o.parent is None:
            o.parent = dentro
    dentro.scale = (k,) * 3
    dentro.location = (-k * (a.x + b.x) / 2, -k * (a.y + b.y) / 2, -k * a.z)
    e.location, e.rotation_euler = en, (0, 0, math.radians(gira))
    return e


# ── luz y cámara ───────────────────────────────────────────────────────
def mira(o, a):
    o.rotation_euler = (Vector(a) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()


def kelvin(k):
    k /= 100
    r = 1 if k <= 66 else 1.293 * (k - 60) ** -.1332
    g = .39 * math.log(k) - .632 if k <= 66 else 1.13 * (k - 60) ** -.0755
    b = 1 if k >= 66 else (0 if k <= 19 else .5432 * math.log(k - 10) - 1.196)
    return [max(0, min(1, x)) ** 2.2 for x in (r, g, b)]


def foco(en, a, w, tam=.3, k=3600, alto=None, nombre="foco"):
    l = D.lights.new(nombre, "AREA")
    l.shape, l.size = ("RECTANGLE", tam) if alto else ("DISK", tam)
    if alto:
        l.size_y = alto
    l.energy, l.color = w, kelvin(k)
    o = D.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = en
    mira(o, a)
    return o


def ambiente(hdr="brown_photostudio_02", fuerza=.05, gira=0):
    t = bpy.context.scene.world.node_tree or (setattr(bpy.context.scene.world, "use_nodes", True) or bpy.context.scene.world.node_tree)
    N, L = t.nodes, t.links
    N.clear()
    e, m, c, b, o = [N.new(x) for x in ("ShaderNodeTexEnvironment", "ShaderNodeMapping", "ShaderNodeTexCoord", "ShaderNodeBackground", "ShaderNodeOutputWorld")]
    e.image = D.images.load(str(ACT / "luces" / f"{hdr}.hdr"), check_existing=True)
    m.inputs["Rotation"].default_value[2] = math.radians(gira)
    b.inputs["Strength"].default_value = fuerza
    L.new(c.outputs["Generated"], m.inputs[0])
    L.new(m.outputs[0], e.inputs[0])
    L.new(e.outputs[0], b.inputs[0])
    L.new(b.outputs[0], o.inputs[0])


def camara(en, a, lente=70, f=4.0, enfoca=None):
    """Una cámara de cine: `lente` en mm (sensor de 36 de alto), `f` el diafragma (menos = más desenfoque), `enfoca` el punto nítido."""
    c = D.cameras.new("camara")
    c.sensor_fit, c.sensor_height, c.lens = "VERTICAL", 36, lente
    c.clip_start, c.clip_end = .005, 50
    c.dof.use_dof, c.dof.aperture_fstop, c.dof.aperture_blades = True, f, 9
    o = D.objects.new("camara", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = en
    mira(o, a)
    c.dof.focus_distance = (Vector(enfoca or a) - Vector(en)).length
    bpy.context.scene.camera = o
    return o


def rodada(c, en, a, lente=70, f=3.5, enfoca=None, empuje=.05, lado=0.0, sube=0.0, giro=0.0):
    """La cámara de un plano entero: de `en` mirando a `a`, y a lo largo de la escena se acerca un `empuje` (.05 = un 5 %; negativo, se aleja), se corre `lado` metros y sube `sube`, sin dejar de mirar.
    Va a velocidad constante: es una cámara sobre raíl, no un efecto."""
    k = camara(en, a, lente, f, enfoca)
    A, V0 = Vector(a), Vector(en)
    foco_en = Vector(enfoca or a)
    for t in (0, c.dura):
        u = t / c.dura
        k.location = V0 + (A - V0) * empuje * u + Vector((lado * u, 0, sube * u))
        mira(k, A)
        k.rotation_euler.z += math.radians(giro * u)
        k.keyframe_insert("location", frame=1 + t * FPS)
        k.keyframe_insert("rotation_euler", frame=1 + t * FPS)
        k.data.dof.focus_distance = (foco_en - k.location).length
        k.data.dof.keyframe_insert("focus_distance", frame=1 + t * FPS)
    ritmo(k, "LINEAR")
    for q in curvas(k.data.animation_data.action):
        for p in q.keyframe_points:
            p.interpolation = "LINEAR"
    return k


def recorrido(c, *paradas, lente=70, f=3.5):
    """La cámara va de una parada a otra con arranque y frenada suaves: (segundo, desde dónde, a dónde mira[, qué está nítido]). Entre dos paradas iguales no se queda clavada: pon la segunda un pelo más cerca."""
    q = [(t, Vector(en), Vector(a), Vector(e[0] if e else a)) for t, en, a, *e in paradas]
    k = camara(q[0][1], q[0][2], lente, f, q[0][3])
    N = round(c.dura * FPS)
    for n in range(N + 1):
        t = n / FPS
        i = max([j for j, z in enumerate(q) if z[0] <= t] or [0])
        A, B = q[i], q[min(i + 1, len(q) - 1)]
        u = 0 if B[0] <= A[0] else min(1, max(0, (t - A[0]) / (B[0] - A[0])))
        u = u * u * (3 - 2 * u)
        en, a, e = [A[j].lerp(B[j], u) for j in (1, 2, 3)]
        k.location = en
        mira(k, a)
        k.keyframe_insert("location", frame=1 + n)
        k.keyframe_insert("rotation_euler", frame=1 + n)
        k.data.dof.focus_distance = (e - en).length
        k.data.dof.keyframe_insert("focus_distance", frame=1 + n)
    ritmo(k, "LINEAR")
    return k


def salta(o, t, hasta, alto=.02, dura=.32, vueltas=0):
    """`o` da un salto desde donde está y cae en `hasta` en el segundo `t + dura`."""
    a, b, g = Vector(o.location), Vector(hasta), o.rotation_euler.copy()
    N = max(2, round(dura * FPS))
    for n in range(N + 1):
        u = n / N
        clave(o, t + n / FPS, location=a.lerp(b, u) + Vector((0, 0, alto * 4 * u * (1 - u))), rotation_euler=(g.x, g.y + math.radians(360 * vueltas) * u, g.z))
    ritmo(o, "LINEAR")
    return o


def anda(ob, *claves):
    """Gira algo (la cabeza de un muñeco) a lo largo del tiempo: (segundo, arriba o abajo, a un lado) en grados."""
    for t, x, z in claves:
        clave(ob, t, rotation_euler=(math.radians(-x), 0, math.radians(z)))
    ritmo(ob)
    return ob


def mesa(textura="dark_wood", mide=.9, tam=6, **k):
    me = D.meshes.new("mesa")
    t = tam / 2
    me.from_pydata([(-t, -t, 0), (t, -t, 0), (t, t, 0), (-t, t, 0)], [], [(0, 1, 2, 3)])
    return obj("mesa", me, foto(textura, mide, **k))


# ── mover ──────────────────────────────────────────────────────────────
def clave(o, t, **k):
    """Un fotograma clave en el segundo `t`: clave(o, 0.4, location=(…), rotation_euler=(…), scale=(…))."""
    for q, v in k.items():
        setattr(o, q, v)
        o.keyframe_insert(q, frame=1 + t * FPS)


def ritmo(o, modo="BEZIER", sale="EASE_IN_OUT"):
    a = o.animation_data.action
    for c in curvas(a):
        for p in c.keyframe_points:
            p.interpolation = modo
            p.easing = sale


def curvas(a):
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])):
        return list(a.fcurves)
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]


def saca(sal, desde, hasta, cada=1):
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.frame_step = desde, hasta, cada
    s.render.filepath = str(sal) + "/"
    bpy.ops.render.render(animation=True)


def iguala():
    """Blender vuelve a compilar su programa (de 1 a 9 minutos) cada vez que una escena usa una mezcla distinta de capacidades: cera, humo, transparencias, cosas que se mueven…
    Con estas tres motas, bajo la mesa y fuera de plano, todas las escenas piden la misma, y se compila una vez y ya está."""
    if "mota" in D.objects:
        return
    m, t, _, _, p = _nuevo("mota")
    p.inputs["Subsurface Weight"].default_value = .3
    p.inputs["Emission Strength"].default_value = .001
    r, v = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "SMOOTH_F1"
    b = t.nodes.new("ShaderNodeBump")
    t.links.new(r.outputs[0], b.inputs["Height"])
    t.links.new(b.outputs[0], p.inputs["Normal"])
    t.links.new(v.outputs[0], p.inputs["Alpha"])
    t.links.new(t.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], p.inputs["Emission Strength"])
    o = caja("mota", (.001, .001, .001), m, (0, 0, -3), r=.0001)
    h, th, _, _, _ = _nuevo("mota-humo")
    w = th.nodes.new("ShaderNodeVolumePrincipled")
    w.inputs["Density"].default_value = .01
    th.links.new(w.outputs[0], next(n for n in th.nodes if n.type == "OUTPUT_MATERIAL").inputs["Volume"])
    caja("mota-humo", (.001, .001, .001), h, (.01, 0, -3), r=.0001)
    k = D.collections.new("mota-luz")
    k.objects.link(o)
    foco((0, .05, -3), (0, 0, -3), .0001, .01, nombre="mota-luz").light_linking.receiver_collection = k
    for f, z in ((-50, -3), (3000, -4)):
        o.location.z = z
        o.keyframe_insert("location", frame=f)
    ritmo(o, "LINEAR")


MOTAS = True  # el modo rápido las quita: con el programa genérico (OPTIMIZA=OFF) ya no hacen falta y encarecen cada muestra hasta un 40 %


def suelta(sal, f=1):
    s = bpy.context.scene
    if MOTAS:
        iguala()
    s.frame_set(f)
    s.render.filepath = str(sal)
    bpy.ops.render.render(write_still=True)


# ── los platós: un solo mundo por vídeo ────────────────────────────────
def plato(cual="nogal", luz=1.0, hacia=(0, 0, .03), lado=-1, fondo=True):
    """Mesa, luz y ambiente de un mundo. Un vídeo usa UNO de principio a fin. `lado`: −1 la luz entra por la izquierda, 1 por la derecha. `hacia`: a dónde apunta.

    nogal    mesa de nogal oscuro, luz de lámpara baja, algo cálida, con el contraluz frío para que cada color sea el suyo, y detrás una pared en penumbra con el halo de la lámpara
    cemento  hormigón gris azulado, luz fría de ventana
    cuero    tapete de cuero verde oscuro sobre madera, latón y luz de flexo
    lino     tela cruda clara, luz de ventana de mañana
    """
    x, y, z = hacia
    q = dict(nogal=dict(t=("smoked_walnut_veneer", 1.5, dict(oscuro=.17, satura=.5, brillo=(.3, .6))), k=4600, c=7200, a=.04, sube=1.65, relleno=2.4),
             cemento=dict(t=("concrete_wall_008", 1.1, dict(oscuro=.42, satura=.5, brillo=(.55, .9))), k=5200, c=7200, a=.05),
             cuero=dict(t=("brown_leather", .28, dict(oscuro=.4, satura=.6, brillo=(.35, .6))), k=3900, c=6800, a=.035),
             lino=dict(t=("rough_linen", .35, dict(oscuro=.8, satura=.7)), k=4600, c=6500, a=.12))[cual]
    m = mesa(q["t"][0], q["t"][1], 5, **q["t"][2])
    if cual == "cuero":
        for n in m.active_material.node_tree.nodes:
            if n.type == "HUE_SAT":
                n.inputs["Hue"].default_value = .74
    luz *= q.get("sube", 1)
    if cual == "nogal" and fondo:  # la pared: sin ella, el tercio de arriba es negro y la escena se ve apagada al lado de las de la referencia
        caja("pared", (6, .02, 3), liso("#4A4038", .95, relieve=.15, grano=60, mancha=.25, nombre="pared"), en=(x, y + 1.25, -.1), r=0)
        foco((x + lado * .55, y + .75, z + .75), (x + lado * .16, y + 1.24, z + .34), 5.5 * luz, .10, 3300, nombre="halo")
    foco((x + lado * .5, y - .02, z + .4), hacia, 6.4 * luz, .11, q["k"], nombre="principal")
    foco((x - lado * .38, y + .5, z + .26), (x, y, z + .01), 3.2 * luz, .2, q["c"], nombre="contra")
    foco((x - lado * .1, y - .6, z + .5), hacia, .45 * luz * q.get("relleno", 1), .5, q["k"] + 900, nombre="relleno")
    ambiente(fuerza=q["a"])
    return m
