"""Sitios reales a tamaño real, para meterse dentro con la cámara. Todo en METROS de verdad (una moneda gigante, una puerta de 2,1).

De cada sitio hay dos ficheros libres (Poly Haven, CC0) en `activos/sitios`: NOMBRE.jpg, la foto de 360 grados, y NOMBRE.hdr, su luz.
`sitio()` no pone la foto de fondo sin más, que al mover la cámara se nota plana: la proyecta sobre una sala con suelo, paredes y techo,
desde el punto donde se hizo. Así el suelo pasa por debajo, lo que se apoya en él da sombra y la cámara puede andar.
"""
import math

import bmesh
import bpy
from mathutils import Vector

from taller import ACT, D, foco, _nuevo

# alto: a qué altura estaba la cámara de la foto; sala: lo que mide (ancho, fondo, alto); gira: qué parte de la foto queda delante
SITIOS = dict(
    ballroom=dict(alto=1.6, sala=(14, 18, 5.5), gira=0),
    old_hall=dict(alto=1.6, sala=(14.4, 11.4, 9.6), gira=0),
    mirrored_hall=dict(alto=1.6, sala=(16, 22, 7), gira=0),
    vestibule=dict(alto=1.6, sala=(18, 24, 8), gira=0),
    georgentor=dict(alto=1.6, sala=(12, 20, 6), gira=0),
    solitude_interior=dict(alto=1.6, sala=(14, 20, 6), gira=0),
    pretville_cinema=dict(alto=1.5, sala=(14, 16, 6), gira=0),
    large_corridor=dict(alto=1.6, sala=(9, 16, 5), gira=0),
    artist_workshop=dict(alto=1.5, sala=(8, 9, 4), gira=0),
    reading_room=dict(alto=1.5, sala=(9, 10, 3.2), gira=0))


def _proyecta(t, nombre, desde, gira):
    """La foto de 360 grados vista desde `desde`: a cada punto de la sala le toca el color que se veía en esa dirección."""
    N, L = t.nodes, t.links
    g, r, m, e = [N.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeVectorMath", "ShaderNodeMapping", "ShaderNodeTexEnvironment")]
    r.operation = "SUBTRACT"
    r.inputs[1].default_value = desde
    m.inputs["Rotation"].default_value[2] = math.radians(gira)
    e.image = D.images.load(str(ACT / "sitios" / f"{nombre}.jpg"), check_existing=True)
    L.new(g.outputs["Position"], r.inputs[0])
    L.new(r.outputs[0], m.inputs[0])
    L.new(m.outputs[0], e.inputs[0])
    return e


def _luz(nombre, gira, fuerza):
    w = bpy.context.scene.world
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    c, m, e, b, o = [N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld")]
    m.inputs["Rotation"].default_value[2] = math.radians(gira)
    e.image = D.images.load(str(ACT / "sitios" / f"{nombre}.hdr"), check_existing=True)
    b.inputs["Strength"].default_value = fuerza
    for p, q in ((c.outputs["Generated"], m.inputs[0]), (m.outputs[0], e.inputs[0]), (e.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])):
        L.new(p, q)


def sitio(nombre, gira=None, luz=1.0, oscuro=.55, suelo=1.0, brillo=.35, tono=(1, 1, 1), en=(0, 0)):
    """Monta el sitio. La foto se hizo en `en`; delante de la cámara (hacia el fondo, +y) queda el lado que diga `gira`.
    `oscuro` baja las paredes (las escenas de la referencia van más oscuras que la persona), `suelo` iguala el suelo con ellas, `brillo` lo rugoso que es el suelo (0 espejo), `tono` tiñe."""
    q = SITIOS[nombre]
    gira = q["gira"] if gira is None else gira
    (a, f, h), z = q["sala"], q["alto"]
    x0, x1, y0, y1 = en[0] - a / 2, en[0] + a / 2, en[1] - f / 2, en[1] + f / 2
    _luz(nombre, gira, luz)
    # paredes y techo: solo se ven, ni tapan la luz ni la dan
    m, t, N, L, p = _nuevo("sala")
    e = _proyecta(t, nombre, (*en, z), gira)
    k, em = N.new("ShaderNodeVectorMath"), N.new("ShaderNodeEmission")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = [oscuro * c for c in tono]
    L.new(e.outputs[0], k.inputs[0])
    L.new(k.outputs[0], em.inputs["Color"])
    L.new(em.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    for v in b.verts:
        v.co = ((x0, x1)[v.co.x > 0], (y0, y1)[v.co.y > 0], (0, h)[v.co.z > 0])
    bmesh.ops.delete(b, geom=[c for c in b.faces if all(v.co.z < .001 for v in c.verts)], context="FACES_ONLY")
    me = D.meshes.new("sala")
    b.to_mesh(me)
    b.free()
    sala = D.objects.new("sala", me)
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(sala)
    sala.visible_diffuse = sala.visible_shadow = sala.visible_transmission = False
    # el suelo sí recibe luz y sombra: su color es el de la foto
    m, t, N, L, p = _nuevo("suelo")
    e = _proyecta(t, nombre, (*en, z), gira)
    k = N.new("ShaderNodeVectorMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = [suelo * c for c in tono]
    L.new(e.outputs[0], k.inputs[0])
    L.new(k.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = brillo
    me = D.meshes.new("suelo")
    me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [], [(0, 1, 2, 3)])
    s = D.objects.new("suelo", me)
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(s)
    return sala, s


def ventana(en, a, w=900, tam=2.0, k=5200):
    """La luz que entra por un lado y dibuja la sombra: sin ella, lo que se pone en la sala flota."""
    return foco(en, a, w, tam, k, nombre="ventana")


def camina(c, en, a, lente=26, f=4.0, enfoca=None, anda=1.2, lado=0.0, sube=0.0):
    """La cámara avanza `anda` metros hacia `a` en lo que dura la escena, a paso constante."""
    from taller import rodada
    d = (Vector(a) - Vector(en)).length
    o = rodada(c, en, a, lente, f, enfoca, empuje=anda / d, lado=lado, sube=sube)
    o.data.clip_start, o.data.clip_end = .05, 500
    return o


# ── pruebas ────────────────────────────────────────────────────────────
def prueba_salas(c):
    """Un sitio por fotograma no cabe en una escena: se elige con la variable SITIO (y GIRA)."""
    import os
    from taller import liso, torno
    sitio(os.environ.get("SITIO", "ballroom"), gira=float(os.environ.get("GIRA", 0)))
    ventana((-3.5, 2, 3.6), (0, 4, 0))
    torno("bola", [(0, 0)] + [(.5 * math.sin(math.pi * i / 24), .5 - .5 * math.cos(math.pi * i / 24)) for i in range(1, 24)] + [(0, 1.0)], liso("#C99A3B", .25, 1.0), (0, 4.2, 0))
    camina(c, (0, -2.2, 1.25), (0, 4.2, .9), anda=1.6)
