"""El logo de cada marca, tallado en madera: suelto, o clavado en la cabeza de un muñeco para que se sepa quién es.
Regla del autor (28-12-2026): «siempre que nombres un nombre propio, me colocas ya sea una persona con el iconito arriba o el iconito directamente». Las formas, sacadas del logo oficial, en `datos/logos.json`.
Para una marca nueva: herramientas/logo_nuevo.py"""
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

from taller import *
from piezas.laton import laton
from piezas.munecos import madera, padre, pega

DATOS = Path(__file__).parent / "datos"
# ficha (None: el logo va recortado, sin ficha) · color del dibujo · cuánto ocupa · ancho y alto de la ficha
ESTILO = {"chatgpt": ("#3E8F84", "#F4ECDC", .68, 1, 1), "claude": (None, "#D9633E", 1.10, 1, 1), "grok": ("#1C1C20", "#F4E6C8", .74, 1, 1), "perplexity": ("#F3E3C2", "#1C9FB2", .72, 1, 1),
          "gemini": ("#F3E3C2", None, .84, 1, 1), "meta": ("#F3E3C2", "#0B6FEA", .78, 1.06, .86), "manus": ("#F3E3C2", "#1B1916", 1.34, 1.60, .62)}
if (DATOS / "estilos.json").exists():
    ESTILO |= json.loads((DATOS / "estilos.json").read_text())


def una(nombre, hace):
    """El material `nombre`, hecho una sola vez por escena."""
    if nombre not in bpy.data.materials:
        hace().name = nombre
    return bpy.data.materials[nombre]


def _tabla(color, nombre):
    """Madera pintada con la veta a lo largo de la cara, como una tabla, y no metida hacia el canto."""
    m = madera(color, nombre)
    for q in m.node_tree.nodes:
        if q.type == "MAPPING":
            e = list(q.inputs["Scale"].default_value)
            q.inputs["Scale"].default_value = (e[0] * 3.2, e[2] * 3.2, e[1] * 3.2)
    return m


def _gemini(mide):
    """La estrella con sus colores de verdad, pintados sobre la madera."""
    m = _tabla("#FFFFFF", "gemini")
    t = m.node_tree
    N, L = t.nodes, t.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    veta = b.inputs["Base Color"].links[0].from_socket
    c, mp, im, mx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexImage"), N.new("ShaderNodeMix")
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (1 / mide, 1 / mide, 1), (.5, .5, 0)
    im.image = bpy.data.images.load(str(DATOS / "gemini-color.png"), check_existing=True)
    mx.data_type, mx.blend_type, mx.inputs["Factor"].default_value = "RGBA", "MULTIPLY", .55
    L.new(c.outputs["Object"], mp.inputs[0]), L.new(mp.outputs[0], im.inputs[0])
    A = [s for s in mx.inputs if s.type == "RGBA"]
    L.new(im.outputs["Color"], A[0]), L.new(veta, A[1])
    L.new(next(s for s in mx.outputs if s.type == "RGBA"), b.inputs["Base Color"])
    return m


def tallado(q, lado=.026, dos_caras=True, grueso=None):
    """El logo de `q`, de pie y mirando a −y, con el origen en su centro. Devuelve su padre: p["alto"] es lo que levanta."""
    fondo, tinta, k, an, al = ESTILO[q]
    p, g = padre("logo-" + q), grueso or .15 * lado
    forma = json.loads((DATOS / "logos.json").read_text())[q]
    mat = una(f"logo-{q}-{lado:.4f}", lambda: _gemini(lado * k)) if q == "gemini" else una("logo-" + q, lambda: _tabla(tinta, "logo-" + q))
    corta = lambda n, F, gr, m, y, gira, r: pega(p, recorte(n, F, gr, m, (0, y, 0), gira, r))
    if fondo:
        corta("ficha", [redondo(an * lado, al * lado, .24 * lado * min(an, al))], g, una("ficha-" + q, lambda: _tabla(fondo, "ficha-" + q)), 0, (90, 0, 0), .022 * lado)
    F = [[(a * lado * k, b * lado * k) for a, b in z] for z in forma]
    for s in (0, 180) if dos_caras and fondo else (0,):
        d = 0 if not fondo else (-1 if s == 0 else 1) * (g / 2 + .012 * lado)
        corta("dibujo", F, g if not fondo else .06 * lado, mat, d, (90, 0, s), .004 * lado if fondo else .018 * lado)
    p["alto"] = (al if fondo else k) * lado
    return p


def clava(t, q, lado=.026, gira=0, sube=.0030):
    """Clava el logo de `q` encima de lo que lleva puesto en la cabeza (`t`: su gorro o su pelo, ya colocado), vuelto hacia la cámara aunque el muñeco mire a otro lado (`gira`, sus grados)."""
    bpy.context.view_layer.update()
    w = t.matrix_world.inverted()
    z = max((w @ (o.matrix_world @ Vector(v))).z for o in t.children_recursive if o.type in ("MESH", "CURVE") for v in o.bound_box)
    e = 1 / t.matrix_world.to_scale().z
    p, l = padre("insignia"), tallado(q, lado)
    l.location = (0, 0, sube + l["alto"] / 2 - .0006)
    pega(p, l, torno("espiga", [(0, -.004), (.0011, -.004), (.0011, sube + .001), (0, sube + .001)], laton(), vueltas=16))
    p.scale, p.location = (e,) * 3, (0, 0, z - .0004 * e)
    p["mira"] = -.92 * ((gira + 180) % 360 - 180)
    p.rotation_euler.z = math.radians(p["mira"])
    pega(t, p)
    return p
