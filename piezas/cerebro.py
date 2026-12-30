"""Cerebros de juguete, tallados en madera y pintados: dos mitades con sus surcos, el cerebelo rayado y un tronco corto.

  cerebro(en, gira, ancho)      un cerebro; mira a −y. Todos comparten malla, así que cuatro cuestan lo que uno
"""
import math

import bmesh
from mathutils import noise

from taller import *
from piezas.atrezzo import talla
from piezas.munecos import padre, pega

COLOR = "#D9663A"


def _paso(a, b, x):
    u = min(1, max(0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def _malla(nombre, nivel, punto):
    if nombre in D.meshes:
        return D.meshes[nombre]
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=nivel, radius=1)
    for v in b.verts:
        v.co = punto(v.co.normalized())
    me = D.meshes.new(nombre)
    b.to_mesh(me)
    b.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def _corteza(d):
    """Un punto de la corteza (mide 1 de ancho). Los surcos son las líneas donde un ruido retorcido pasa por cero: salen meandros, como los de verdad."""
    x, y, z = d
    lado = 7.3 if x > 0 else 0
    q = Vector((abs(x) * .52, y * .66, z * .52)) * 5.4 + Vector((lado, 0, 0))
    w = Vector((noise.noise(q * .9 + Vector((3, 1, 7))), noise.noise(q * .9 + Vector((9, 4, 2))), noise.noise(q * .9 + Vector((5, 8, 6)))))
    n = abs(noise.noise(q + w * 1.1))
    surco = 1 - _paso(.0, .17, n)
    raja = math.exp(-(x / .055) ** 2) * _paso(-.35, .1, z)  # la que separa las dos mitades
    silvio = math.exp(-((z + .18 - .28 * y) / .06) ** 2) * _paso(.45, .8, abs(x)) * _paso(.7, .2, abs(y))
    r = 1 - .115 * surco - .30 * raja - .10 * silvio
    p = Vector((x * .50 * (1 + .06 * (y > 0) * y), y * .62, z * (.47 if z > 0 else .30)))
    return p * r


def _cerebelo(d):
    s = .5 + .5 * math.cos(d.z * 30)
    return Vector((d.x * .30, d.y * .19, d.z * .15)) * (1 - .07 * s ** 3)


def cerebro(en=(0, 0, 0), gira=0, ancho=.03, color=COLOR):
    """`ancho`: de oreja a oreja, en metros; de alto mide unos tres cuartos. Se apoya en `en`. p["masa"] es lo que se gira o se menea."""
    p, g = padre("cerebro", en, gira), padre("masa")
    m = D.materials.get("cerebro-" + color) or talla(color, "cerebro-" + color, .10)
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .25
    a = obj("corteza", _malla("cerebro-corteza", 6, _corteza), m, (0, 0, .345))
    c = obj("cerebelo", _malla("cerebro-cerebelo", 5, _cerebelo), m, (0, .40, .14))
    pega(g, a, c)
    pega(p, g)
    p.scale = (ancho,) * 3
    p["masa"] = g
    return p


def prueba(c):
    from piezas.mesa import mesa_nogal
    mesa_nogal((0, 0, .02))
    cerebro((0, 0, 0), 25, .06)
    rodada(c, (.02, -.25, .10), (0, 0, .02), 60, 6)
