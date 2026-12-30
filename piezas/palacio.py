"""El palacio de «200 euros en IA»: una sala de piedra y yeso de 10 metros de ancho y 14 de alto, con bóveda de casetones, ventanales a la izquierda y un sol de tarde.

Todo en metros de verdad. El eje de la sala es y (hacia el fondo), el suelo z = 0. Las monedas van a K veces su tamaño real.
Escenas: doscientos, setecientos, cincomil (la misma sala y el mismo encuadre), cartas y dibujitos.
"""
import math
import random

import bmesh
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

import taller
from taller import *
from piezas import laton as L_
from piezas.laton import _grafo, _una
from piezas.munecos import padre, pega

ANCHO, CORNISA, TRAMO, NT = 10.0, 9.0, 4.6, 8  # la sala: ancho, altura donde arranca la bóveda, largo de cada tramo, cuántos tramos
FONDO = -9.70 + TRAMO * NT
SOL = Vector((1, -.36, -.86)).normalized()  # hacia dónde viaja la luz
K = 1.6


# ── materiales ─────────────────────────────────────────────────────────
def _foto(pon, N, L, vec, nombre, mide, cual="color", caja_=True):
    n = N.new("ShaderNodeTexImage")
    n.image = D.images.load(str(ACT / "texturas" / nombre / f"{cual}.jpg"), check_existing=True)
    if cual != "color":
        n.image.colorspace_settings.name = "Non-Color"
    if caja_:
        n.projection, n.projection_blend = "BOX", .25
    L.new(pon("VectorMath", vec, (1 / mide,) * 3, aj=dict(operation="MULTIPLY")), n.inputs[0])
    return n.outputs[0]


def _cara(pon, cuenta, p):
    """Las dos coordenadas de la pared, el suelo o el techo en que cae el punto, en metros del mundo: sin estirones aunque la pieza esté girada."""
    x, y, z = pon("SeparateXYZ", p).node.outputs
    a, _, c = pon("SeparateXYZ", pon("NewGeometry", sale=1)).node.outputs
    de_lado, tumbado = [cuenta("GREATER_THAN", cuenta("ABSOLUTE", q), .7) for q in (a, c)]
    return pon("CombineXYZ", cuenta("ADD", x, cuenta("MULTIPLY", de_lado, cuenta("SUBTRACT", y, x))), cuenta("ADD", z, cuenta("MULTIPLY", tumbado, cuenta("SUBTRACT", y, z))), 0)


def _piedra(claro="#D6CDBD", sucio="#6F675A", mide=2.6, sillar=0.0, nombre="piedra"):
    """Yeso y piedra viejos: la mugre de una foto real, manchas grandes, chorretones y, con `sillar`, las juntas de las hiladas."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    p = pon("NewGeometry")
    g = pon("RGBToBW", _foto(pon, N, L, _cara(pon, cuenta, p), "white_plaster_02", mide, caja_=False))
    s = pon("SeparateXYZ", p)
    z = s.node.outputs[2]
    nube = pon("TexNoise", p, Scale=.55, Detail=3, Roughness=.62)
    cae = pon("TexNoise", pon("VectorMath", p, (2.2, 2.2, .16), aj=dict(operation="MULTIPLY")), Scale=1, Detail=3, Roughness=.6)
    grano = pon("TexNoise", p, Scale=38, Detail=3, Roughness=.7)
    f = cuenta("MULTIPLY", tramo(g, .16, .42, .25, 1), tramo(nube, .36, .60, .62, 1))
    f = cuenta("MULTIPLY", f, tramo(cae, .36, .52, .80, 1))
    f = cuenta("MULTIPLY", f, tramo(z, 0, 1.1, .55, 1))
    alto = cuenta("ADD", cuenta("MULTIPLY", g, .8), cuenta("MULTIPLY", grano, .22))
    if sillar:
        j = cuenta("ABSOLUTE", cuenta("SUBTRACT", cuenta("FRACT", cuenta("DIVIDE", z, sillar)), .5))
        r = tramo(j, .478, .492, 1, 0)
        f = cuenta("MULTIPLY", f, tramo(r, 0, 1, .35, 1))
        alto = cuenta("ADD", alto, cuenta("MULTIPLY", r, 3))
    return final(Base_Color=tinte(f, rgb(sucio), rgb(claro)), Roughness=tramo(g, .2, .5, .95, .7), Normal=pon("Bump", Strength=.55, Distance=.012, Height=alto))


def piedra(sillar=0.0, **k):
    return _una(f"piedra{sillar}" + "".join(map(str, k.values())), _piedra, sillar=sillar, **k)


def _damero(lado=.8, claro="#C4BAA8", oscuro="#2E2A26", nombre="damero"):
    """Suelo de losas de mármol, gastado por el centro: cada losa con su tono, su veta y su junta."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    p = pon("VectorMath", pon("NewGeometry"), (lado / 2, .13, 0))
    q = pon("VectorMath", p, (1 / lado,) * 3, aj=dict(operation="MULTIPLY"))
    c = pon("VectorMath", q, aj=dict(operation="FLOOR"))
    s, cs = pon("SeparateXYZ", q).node.outputs, pon("SeparateXYZ", c).node.outputs
    par = tramo(cuenta("ABSOLUTE", cuenta("MODULO", cuenta("ADD", cs[0], cs[1]), 2)), .4, .6)
    azar = pon("TexWhiteNoise", c)
    veta_ = pon("TexNoise", pon("VectorMath", p, pon("VectorMath", pon("CombineXYZ", azar, azar, azar), (7, 13, 3), aj=dict(operation="MULTIPLY"))), Scale=1.9, Detail=9, Roughness=.68, Distortion=.35)
    veta = tramo(cuenta("ABSOLUTE", cuenta("SUBTRACT", veta_, .5)), 0, .022, 1, 0)
    fino = pon("TexNoise", p, Scale=22, Detail=4, Roughness=.7)
    uso = pon("RGBToBW", _foto(pon, N, L, p, "white_plaster_02", 1.7, caja_=False))
    mugre = pon("TexNoise", p, Scale=1.3, Detail=4, Roughness=.65)
    a = tinte(cuenta("MULTIPLY", veta, .40), rgb(claro), rgb("#8F8575"))
    b = tinte(cuenta("MULTIPLY", veta, .13), rgb(oscuro), rgb("#7D766B"))
    col = tinte(par, a, b)
    val = cuenta("MULTIPLY", tramo(azar, 0, 1, .74, 1.08), cuenta("MULTIPLY", tramo(uso, .2, .42, .72, 1.05), cuenta("MULTIPLY", tramo(mugre, .35, .6, .75, 1.05), tramo(fino, .3, .7, .86, 1.1))))
    j = [cuenta("ABSOLUTE", cuenta("SUBTRACT", cuenta("FRACT", x), .5)) for x in (s[0], s[1])]
    junta = tramo(cuenta("MAXIMUM", *j), .4935, .4975)
    val = cuenta("MULTIPLY", val, tramo(junta, 0, 1, 1, .25))
    h = pon("HueSaturation", None, None, val, None, col)
    rug = cuenta("ADD", tramo(uso, .2, .45, .40, .20), cuenta("ADD", cuenta("MULTIPLY", junta, .5), cuenta("ADD", tramo(mugre, .4, .7, 0, .16), tramo(fino, .35, .65, -.05, .07))))
    alto = cuenta("ADD", cuenta("MULTIPLY", junta, -1), cuenta("ADD", cuenta("MULTIPLY", azar, .25), cuenta("MULTIPLY", uso, .2)))
    return final(Base_Color=h, Roughness=rug, Normal=pon("Bump", Strength=.35, Distance=.004, Height=alto))


def _madera(foto_="mocha_oak_veneer", mide=1.2, oscuro=.5, rugoso=(.35, .7), gira=90, nombre="madera"):
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    p = pon("Mapping", pon("TexCoord", sale=3), None, (0, math.radians(gira), 0))
    c = _foto(pon, N, L, p, foto_, mide)
    g = pon("RGBToBW", c)
    n = pon("TexNoise", p, Scale=2.1, Detail=6)
    h = pon("HueSaturation", None, .8, cuenta("MULTIPLY", tramo(n, .3, .7, .7, 1.15), oscuro), None, c)
    return final(Base_Color=h, Roughness=tramo(n, .3, .7, *rugoso), Normal=pon("Bump", Strength=.4, Distance=.003, Height=g))


def _brilla(color, fuerza, nombre="brilla"):
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    e = N.new("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), fuerza
    L.new(e.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return m


def _haz(fuerza=.05, color="#FFE6C4", nombre="haz"):
    """El rayo de sol en el aire: una lámina que solo suma luz, con los bordes deshechos y las sombras de los barrotes."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    s = pon("SeparateXYZ", pon("TexCoord", sale=2)).node.outputs
    borde = cuenta("MULTIPLY", tramo(s[1], 0, .10), tramo(s[1], 1, .82))
    barra = tramo(cuenta("ABSOLUTE", cuenta("SUBTRACT", cuenta("FRACT", cuenta("MULTIPLY", s[1], 5)), .5)), .5, .38, .55, 1)
    largo = cuenta("MULTIPLY", tramo(s[0], 0, 1, 1, .25), tramo(s[0], 1, .93))
    f = cuenta("MULTIPLY", cuenta("MULTIPLY", cuenta("MULTIPLY", borde, tramo(pon("CameraData", sale=2), 1.0, 5.5)), barra), largo)
    e, tr, su = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeAddShader")
    e.inputs[0].default_value = rgb(color)
    L.new(cuenta("MULTIPLY", f, fuerza), e.inputs[1])
    L.new(e.outputs[0], su.inputs[0])
    L.new(tr.outputs[0], su.inputs[1])
    L.new(su.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return m


def junta(nombre, os, angulo=40):
    """Varias piezas en un solo objeto."""
    return obj(nombre, L_.funde(nombre, os, angulo))


# ── albañilería ────────────────────────────────────────────────────────
def otra(o, en=None, gira=None, esc=None):
    """Una copia que comparte malla."""
    q = D.objects.new(o.name, o.data)
    bpy.context.scene.collection.objects.link(q)
    q.location, q.rotation_euler, q.scale = o.location if en is None else en, o.rotation_euler if gira is None else [math.radians(a) for a in gira], o.scale if esc is None else esc
    for m in o.modifiers:
        n = q.modifiers.new(m.name, m.type)
        if m.type == "BEVEL":
            n.width, n.segments, n.limit_method = m.width, m.segments, m.limit_method
    return q


def corrida(nombre, perfil, largo, mat, en=(0, 0, 0), gira=0):
    """Una moldura: el perfil [(vuelo, altura)…] corrido `largo` metros por y. El vuelo sale hacia +x."""
    v = [(x, y, z) for y in (0, largo) for x, z in perfil]
    n = len(perfil)
    c = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    me = D.meshes.new(nombre)
    me.from_pydata(v, [], c + [tuple(range(n))[::-1], tuple(range(n, 2 * n))])
    return obj(nombre, me, mat, en, (0, 0, gira))


def arco(ancho, z0, z1, m=0.0, n=28):
    """El contorno de un hueco: jambas de z0 a z1 y medio punto encima. `m` lo agranda."""
    r = ancho / 2 + m
    return [(-r, z0 - m), (r, z0 - m)] + [(r * math.cos(math.pi * i / n), z1 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def pilastra(alto=8.0, ancho=.95, vuelo=.34):
    """Una pilastra con su basa y su capitel, en una malla. El origen, en el suelo y en el plano de la pared; sale hacia +x."""
    m, q = piedra(), []
    def b(w, v, z, h, r=.02):
        q.append(caja("p", (v * 2, w, h), m, (0, 0, z), r=r))
    b(ancho + .36, vuelo + .16, 0, .42)
    b(ancho + .24, vuelo + .11, .42, .16, .06)
    b(ancho + .12, vuelo + .05, .58, .10, .03)
    b(ancho, vuelo, .68, alto - 1.5)
    b(ancho * .62, vuelo + .035, 1.05, alto - 2.3, .015)
    b(ancho + .10, vuelo + .05, alto - .82, .08, .03)
    b(ancho + .04, vuelo + .02, alto - .74, .34)
    b(ancho + .18, vuelo + .09, alto - .40, .12, .05)
    b(ancho + .32, vuelo + .16, alto - .28, .12, .05)
    b(ancho + .42, vuelo + .21, alto - .16, .16)
    return junta("pilastra", q, 40)


def boveda(ancho=ANCHO, largo=TRAMO, nx=11, ny=4):
    """Un tramo de medio cañón con casetones de dos escalones."""
    b, R = bmesh.new(), ancho / 2
    V = [[b.verts.new((-R * math.cos(math.pi * i / nx), largo * j / ny, R * math.sin(math.pi * i / nx))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            b.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    b.normal_update()
    for f in b.faces:  # que miren hacia dentro
        if f.normal.dot(Vector((0, largo / 2, 0)) - f.calc_center_median()) < 0:
            f.normal_flip()
    fs = list(b.faces)
    for g, h in ((.17, 0), (.03, -.16), (.09, 0), (.03, -.12), (.10, 0), (.02, .05)):
        bmesh.ops.inset_individual(b, faces=fs, thickness=g, depth=h, use_even_offset=True)
    me = D.meshes.new("boveda")
    b.to_mesh(me)
    return obj("boveda", me, piedra(claro="#C6BCAA"))


def sala(suelo="damero", haces=1.0, puerta=True, ciega=True, aire=1.0, tramos=NT, luz=1.0, Y0=-9.70):
    """La sala entera, con su sol."""
    q = bpy.context.scene.cycles
    q.max_bounces, q.diffuse_bounces, q.glossy_bounces, q.adaptive_threshold = 5, 2, 2, .1
    q.adaptive_min_samples, q.samples = 8, min(q.samples, 28)  # medido: 5 s por foto en vez de 11, y no se nota
    R = ANCHO / 2
    P, liso_, hierro = piedra(), piedra(sillar=.62), pinta_("#1A1613", .6)
    fondo = Y0 + TRAMO * tramos
    H = CORNISA
    # suelo
    me = D.meshes.new("suelo")
    me.from_pydata([(-R - 1, Y0, 0), (R + 1, Y0, 0), (R + 1, fondo + 6, 0), (-R - 1, fondo + 6, 0)], [], [(0, 1, 2, 3)])
    obj("suelo", me, _una("damero", _damero) if suelo == "damero" else suelo)
    # un tramo de pared con su ventanal
    vano = dict(ancho=2.3, z0=2.3, z1=6.2)
    hueco = arco(**vano)
    muro = recorte("muro", [[(-TRAMO / 2, 0), (TRAMO / 2, 0), (TRAMO / 2, H), (-TRAMO / 2, H)], hueco], .9, liso_, r=.03)
    aro = recorte("aro", [arco(**vano, m=.34), arco(**vano, m=.02)], .20, P, r=.03)
    aro2 = recorte("aro2", [arco(**vano, m=.22), arco(**vano, m=.10)], .32, P, r=.03)
    ciego = recorte("ciego", [arco(**vano, m=.05)], .1, piedra(claro="#8F877A"), r=.01)
    marco = recorte("marco", [[(-1.35, .62), (1.35, .62), (1.35, 1.72), (-1.35, 1.72)], [(-1.22, .75), (1.22, .75), (1.22, 1.59), (-1.22, 1.59)]], .10, P, r=.025)
    repisa = caja("repisa", (.55, 3.2, .16), P, r=.03)
    clave_ = caja("clave", (.44, .42, .80), P, r=.03)
    barras = [caja("b", (.07, .07, 5.2), hierro, (0, u, 2.3), r=.008) for u in (-.38, .38)] + [caja("b", (.06, 2.3, .06), hierro, (0, 0, 2.3 + .78 * i), r=.008) for i in range(1, 6)] + [caja("b", (.10, 2.3, .11), hierro, (0, 0, 6.15), r=.01)]
    reja = junta("reja", barras)
    cielo = recorte("cielo", [arco(**vano, m=.5)], .02, _una("cielo", _brilla, "#FFE3B4", 3.0 * luz))
    pil, bov = pilastra(), boveda()
    nervio = recorte("nervio", [[((R + .1) * math.cos(math.pi * i / 48), (R + .1) * math.sin(math.pi * i / 48)) for i in range(49)] + [((R - .32) * math.cos(math.pi * i / 48), (R - .32) * math.sin(math.pi * i / 48)) for i in range(48, -1, -1)]], .85, P, r=.03)
    molde = [muro, aro, aro2, ciego, marco, repisa, clave_, reja, cielo, pil, bov, nervio]
    for k in range(tramos):
        y = Y0 + TRAMO * (k + .5)
        for s in (-1, 1):
            g = (90, 0, 90)
            otra(muro, (s * (R + .45), y, 0), g)
            otra(aro, (s * R, y, 0), g)
            otra(aro2, (s * R, y, 0), g)
            otra(marco, (s * R, y, 0), g)
            otra(repisa, (s * R, y, 2.10), (0, 0, 0))
            otra(clave_, (s * R, y, 7.12), (0, 0, 0))
            if s > 0:
                otra(ciego, (s * (R + .55), y, 0), g)
            else:
                otra(reja, (-R - .62, y, 0), (0, 0, 0))
                c = otra(cielo, (-R - 1.6, y, 0), g)
                c.visible_shadow = c.visible_diffuse = False
        otra(bov, (0, y - TRAMO / 2, H), (0, 0, 0))
    for k in range(tramos + 1):
        y = Y0 + TRAMO * k
        for s in (-1, 1):
            otra(pil, (s * R, y, 0), (0, 0, 0))
        otra(nervio, (0, y, H), (90, 0, 0))
    for o in molde:
        D.objects.remove(o)
    # zócalo, cornisa y dentículos
    cor = [(0, 0), (.10, 0), (.10, .16), (.16, .18), (.16, .34), (.24, .40), (.24, .52), (.52, .60), (.56, .74), (.66, .80), (.70, .96), (0, 1.0)]
    zoc = [(0, 0), (.14, 0), (.14, .34), (.10, .40), (.06, .46), (0, .46)]
    for s in (-1, 1):
        for pe, z in ((cor, 8.0), (zoc, 0)):
            c = corrida("moldura", pe, fondo - Y0, P, (s * R, Y0, z))
            c.scale.x = -s
    die = caja("diente", (.16, .17, .15), P, r=.012)
    y, n = Y0 + .2, 0
    while y < fondo:
        for s in (-1, 1):
            otra(die, (s * (R - .30), y, 8.42))
        y += .34
    D.objects.remove(die)
    # el muro del fondo, con una puerta de persona: ella da la medida
    A = [(-R - .2, 0), (R + .2, 0), (R + .2, H)] + [((R + .2) * math.cos(math.pi * i / 40), H + (R + .2) * math.sin(math.pi * i / 40)) for i in range(1, 40)] + [(-R - .2, H)]
    vp = [(-.75, -.2), (.75, -.2), (.75, 2.7), (-.75, 2.7)]
    recorte("testero", [A, vp, arco(3.6, 4.6, 8.4)] if puerta else [A], .6, liso_, (0, fondo + .3, 0), (90, 0, 0), r=.02)
    if not puerta:
        corrida("moldura", cor, ANCHO, P, (-R, fondo, 8.0), -90)
    caja("espalda", (ANCHO + 2, .3, 15), P, (0, Y0 - .2, 0))
    if not puerta:
        recorte("luneto", [[(4.2 * math.cos(math.pi * i / 40), 4.2 * math.sin(math.pi * i / 40)) for i in range(41)], [(3.85 * math.cos(math.pi * i / 40), .3 + 3.6 * math.sin(math.pi * i / 40)) for i in range(41)]], .16, P, (0, fondo, H + .2), (90, 0, 0), r=.02)
    if not puerta and ciega:
        recorte("arcon", [arco(4.2, 0, 5.0, m=.45), arco(4.2, 0, 5.0)], .5, P, (0, fondo, 0), (90, 0, 0), r=.04)
    if puerta:
        gr = dict(ancho=3.6, z0=4.6, z1=8.4)
        recorte("arcon", [arco(**gr, m=.42), arco(**gr, m=.02)], .30, P, (0, fondo, 0), (90, 0, 0), r=.04)
        recorte("arcon", [arco(**gr, m=.28), arco(**gr, m=.12)], .46, P, (0, fondo, 0), (90, 0, 0), r=.04)
        caja("repisa", (4.7, .6, .2), P, (0, fondo - .05, 4.25), r=.03)
        junta("reja", [caja("b", (.09, .08, 6.0), hierro, (x, fondo + .35, 4.5), r=.01) for x in (-.6, .6)] + [caja("b", (3.7, .07, .08), hierro, (0, fondo + .35, 4.6 + .95 * i), r=.01) for i in range(1, 7)])
        g = recorte("cielo", [arco(**gr, m=.6)], .02, _una("cielo", _brilla, "#FFE3B4", 3.0 * luz), (0, fondo + 1.1, 0), (90, 0, 0))
        g.visible_diffuse = False
        g = foco((0, fondo - .3, 7), (0, 4, 0), 240 * luz, 3.2, 4700, alto=5, nombre="contraluz")
        g.visible_camera = g.visible_glossy = False
        for x in (-1, 1):
            caja("jamba", (.28, .24, 2.8), P, (x * .90, fondo - .02, 0), r=.02)
        caja("dintel", (2.3, .34, .30), P, (0, fondo - .04, 2.75), r=.03)
        caja("dintel2", (2.6, .46, .10), P, (0, fondo - .06, 3.05), r=.03)
        recorte("fronton", [[(-1.3, 0), (1.3, 0), (0, .62)], [(-.85, .10), (.85, .10), (0, .48)]], .4, P, (0, fondo - .02, 3.15), (90, 0, 0), r=.02)
        w = _una("puerta", _madera, "mocha_oak_veneer", 1.4, .30)
        for s, a in ((-1, 0), (1, 34)):
            h = padre("hoja", (s * .75, fondo + .12, 0), 0)
            q = [caja("t", (.74, .06, 2.68), w, (-s * .37, 0, 0), r=.006)] + [caja("t", (.50, .03, h_), w, (-s * .37, -.04, z_), r=.012) for z_, h_ in ((.22, .62), (1.0, .9), (2.02, .5))]
            pega(h, junta("hoja", q))
            h.rotation_euler.z = math.radians(-s * a)
        l = caja("luz", (3, .05, 3.2), _una("tras", _brilla, "#FFC978", 7.0 * luz), (0, fondo + 2.2, 0))
        l.visible_diffuse = True
    # rayos en el aire
    if haces:
        h = _una("haz", _haz, .034 * haces)
        t = 7.4 / -SOL.z
        for k in range(tramos):
            y = Y0 + TRAMO * (k + .5)
            for d in (.1,):
                p = [Vector((-R - .1, y + d, 2.4)), Vector((-R - .1, y + d, 7.2))]
                q = [v + SOL * (v.z / -SOL.z) for v in p]
                me = D.meshes.new("haz")
                me.from_pydata([p[0], q[0], q[1], p[1]], [], [(0, 1, 2, 3)])
                u = me.uv_layers.new(name="UVMap")
                for l, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    l.uv = c
                o = obj("haz", me, h)
                o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
    # el sol y el aire de la sala
    s = D.lights.new("sol", "SUN")
    s.energy, s.color, s.angle = 26 * luz, kelvin(4700), math.radians(.9)
    o = obj("sol", s)
    o.rotation_euler = SOL.to_track_quat("-Z", "Y").to_euler()
    for en, a, w, t, al, k in (((-R + .5, 10, 5), (R, 10, 4), 210, 26, 5, 5600), ((0, -5.5, 7), (0, 8, 2), 70, 5, 4, 5000)):
        f = foco(en, a, w * luz * aire, t, k, alto=al, nombre="aire")
        f.visible_camera = f.visible_glossy = False
    mundo = bpy.context.scene.world
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs[0].default_value = rgb("#CFC6B8")
    mundo.node_tree.nodes["Background"].inputs[1].default_value = .02


def pinta_(color, rugoso=.5, **k):
    return _una(f"pinta{color}{rugoso}", liso, color, rugoso, **k)


# ── el dinero ──────────────────────────────────────────────────────────
L_.METALES["oro"] = ("#EDC468", "#B98A38", "#4A3010")
L_.METALES["oro2"] = ("#DDAE4E", "#9C7029", "#3A230C")
for _t, _m in dict(grande="oro", corona="oro2", laton="oro", cobre="oro2").items():
    L_.MONEDAS[_t]["m"] = _m
    if "nucleo" in L_.MONEDAS[_t]:
        L_.MONEDAS[_t]["nucleo"] = "oro2" if _m == "oro" else "oro"
RM = .0112 * K


def _tipo(z):
    return z.choices(("grande", "corona", "laton"), (5, 3, 3))[0]


def _pon(tipo, p, n, z, bote=14):
    """Una moneda en el punto p, apoyada en una ladera de normal n, con su pequeño desorden."""
    o = obj("moneda", L_._malla_moneda(tipo), None, p)
    q = Vector((0, 0, 1)).rotation_difference(n) @ Euler((math.radians(z.gauss(0, bote)), math.radians(z.gauss(0, bote)), 0)).to_quaternion() @ Euler((math.pi if z.random() < .5 else 0, 0, z.uniform(0, 6.28))).to_quaternion()
    o.rotation_mode, o.rotation_quaternion, o.scale = "QUATERNION", q, (K,) * 3
    return o


def montones(n, en=(0, 0, 0), semilla=4, r200=.082, h200=.058):
    """Las n monedas de un montón, de la primera a la última: el de 700 es el de 200 con 500 encima. [(tipo, punto, normal)…]"""
    z, q, ult = random.Random(semilla), [], []
    for i in range(n):
        s = ((i + 12) / 200) ** (1 / 3)
        r, h = r200 * K * s, h200 * K * s
        if z.random() < .10:  # las que ruedan al pie
            a, d = z.uniform(0, 6.28), r * (1.02 + abs(z.gauss(0, .30)))
            q.append((_tipo(z), Vector((d * math.cos(a), d * math.sin(a), .0013 * K + .0005 * z.random())), Vector((0, 0, 1)), 2))
            continue
        mejor = None
        for _ in range(10):
            a, u = z.uniform(0, 6.28), math.sqrt(z.random())
            r_ = r * (1 + .07 * math.sin(3 * a + 1) + .05 * math.sin(5 * a))
            p = Vector((u * r_ * math.cos(a), u * r_ * math.sin(a), max(.0015 * K, h * (1 - u) ** .92 * (1 - .15 * math.exp(-(u / .2) ** 2)))))
            d = min([(p - w).length for w in ult[-90:]] or [1])
            if mejor is None or d > mejor[0]:
                mejor = d, p, Vector((h / r * math.cos(a), h / r * math.sin(a), 1 if u > .12 else 2)).normalized()
        ult.append(mejor[1])
        q.append((_tipo(z), mejor[1], mejor[2], 13))
    return [(t, p + Vector(en), m, b) for t, p, m, b in q]


def quieto(o, dura, z):
    """Un temblor de una milésima: sin él, lo que se para entre dos fotos puede salir negro."""
    p = Vector(o.location)
    clave(o, dura + .2, location=p + Vector((0, 0, -.00004)))


def reflejo_oro(os, hacia=(0, 0, .1), w=1.0):
    """Telas de luz que solo ve el dinero, para que el oro no refleje solo sala negra."""
    g = D.collections.new("oro")
    for o in os:
        g.objects.link(o)
    x, y, z = hacia
    for e, p, a, b, k in (((x - 1.6, y - .5, z + 1.0), 22, .9, 1.6, 4600), ((x + 1.5, y + .9, z + .8), 9, .5, 1.4, 5200), ((x, y + 2.2, z + 1.7), 16, 2.4, .5, 4800)):
        l = foco(e, hacia, p * w, a, k, alto=b, nombre="reflejo")
        l.visible_diffuse = l.visible_camera = False
        l.light_linking.receiver_collection = g


def encuadre(c):
    """El mismo plano para las tres cantidades: cámara casi en el suelo, recta, la sala entera encima."""
    k = camara((0, -1.30, .30), (0, 0, .30), 26, 5.6, (0, -.05, .05))
    k.data.clip_start, k.data.clip_end, k.data.shift_y = .03, 200, .085
    for t in (0, c.dura):
        clave(k, t, location=(0, -1.30 + .17 * t / 1.6, .30))
        k.data.dof.focus_distance = 1.25 - .17 * t / 1.6
        k.data.dof.keyframe_insert("focus_distance", frame=1 + t * FPS)
    ritmo(k, "LINEAR")
    return k


def doscientos(c):
    """La sala, enorme y vacía. En medio del suelo, 200 monedas."""
    sala()
    z = random.Random(1)
    q = [_pon(t, p, n, z, b) for t, p, n, b in montones(200)]
    # una rezagada llega rodando y se tumba al pie
    o, p = L_.moneda("grande"), padre("rezagada")
    pega(p, o)
    p.scale = (K,) * 3
    L_.rueda_moneda(o, (.112, -.052, 0), 205, .24, 0, min(1.35, c.dura * .88))
    q.append(o)
    reflejo_oro(q)
    encuadre(c)


def doscientos_cerca(c):
    """Las mismas 200 monedas a ras de suelo, con la sala inmensa detrás. «200 euros» está escrito en el mármol, delante del montón."""
    from piezas.archivo import viaje
    from piezas.letrero import escrito
    sala()
    z = random.Random(1)
    q = [_pon(t, p, n, z, b) for t, p, n, b in montones(200)]
    reflejo_oro(q)
    escrito(c, "_*200*_ euros", (.012, -.285), .046, gira=-4, estira=2.1, z=.0012, gasta=.12, grano=(9, 14), luz=1.25)
    u = lambda t: t / c.dura
    viaje(c, lambda t: Vector((.15 - .06 * u(t), -.80 + .07 * u(t), .118)), lambda t: Vector((.005, 0, .085)), 30, 5.6, lambda t: Vector((.02, -.20, .02)))


def setecientos(c):
    """La misma sala y el mismo plano: caen quinientas más, a chorro."""
    sala()
    z, q, N = random.Random(1), [], round(c.dura * FPS)
    todas = montones(700)
    for i, (t, p, n, b) in enumerate(todas):
        o = _pon(t, p, n, z, b)
        q.append(o)
        if i < 200:
            continue
        cae = (i - 200) / 500 * (c.dura + .36) - .06 + z.uniform(-.02, .02)
        if cae <= 0:
            continue
        a, e, w = z.uniform(0, 6.28), Quaternion(Vector((z.gauss(0, 1), z.gauss(0, 1), z.gauss(0, .4))).normalized(), 1), z.uniform(9, 22)
        fin, giro = p.copy(), o.rotation_quaternion.copy()
        eje = Vector((z.gauss(0, 1), z.gauss(0, 1), z.gauss(0, .4))).normalized()
        dx, dy = .035 * math.cos(a) * math.sqrt(z.random()) - p.x, .035 * math.sin(a) * math.sqrt(z.random()) - p.y
        f0, f1 = max(0, math.floor((cae - .62) * FPS)), min(N + 2, math.ceil((cae + .14) * FPS))
        for f in range(f0, f1 + 1):
            s = f / FPS - cae
            if s < 0:  # cayendo en arco desde la derecha: el centro de arriba queda libre para la letra
                pos = Vector((p.x + dx - 1.45 * s, p.y + dy - .25 * s, fin.z + .012 + .5 * -s + 4.9 * s * s))
                rot = Quaternion(eje, w * s) @ giro
            else:  # resbala por la ladera hasta su sitio
                u = min(1, s / .13)
                u = u * (2 - u)
                pos = Vector((p.x + dx * (1 - u), p.y + dy * (1 - u), fin.z + .012 * (1 - u) + .03 * math.sin(math.pi * u) * (1 - u)))
                rot = Quaternion(eje, .5 * (1 - u)) @ giro
            clave(o, f / FPS, location=pos, rotation_quaternion=rot)
        if f1 < N + 2:
            clave(o, c.dura + .3, location=fin + Vector((0, 0, -.0001)), rotation_quaternion=giro)
        ritmo(o, "LINEAR")
    reflejo_oro(q)
    encuadre(c)


def _duna(x, y):
    """La altura del dinero en cada punto de la sala: una playa a los pies, un valle en medio y laderas que suben hasta los ventanales."""
    d = np.maximum(0, y + 1.3)
    s = np.maximum(0, y + .05 - .12 * np.cos(x * 2.1 + .4) + .06 * np.sin(x * 5))
    e = -.23 + .40 * (1 - np.exp(-s / .75)) + .05 * np.minimum(1, s / 26)
    h = np.where(s > 0, np.maximum(0, .3 + e * d - .001), 0)
    k = np.minimum(1, s / 5)
    lados = np.minimum(1, np.abs(x) / 5.2) ** 1.7 * (1.9 + .5 * np.sin(y * .8 + np.sign(x))) * np.minimum(1, s / 9)
    return h + lados + k * (.20 * np.sin(x * .8 + 1.3 + y * .5) + .12 * np.sin(y * 1.3 + x * .7) + .06 * np.sin(x * 2.3 - y * .8)) * np.minimum(1, .3 + s / 9)


def _moneda_pobre(b, m, lados=20):
    """Una moneda de lejos: cara, reborde y canto."""
    r, g = .0112, .0011
    an = [(math.cos(2 * math.pi * i / lados), math.sin(2 * math.pi * i / lados)) for i in range(lados)]
    return [[m @ Vector((x * r * k, y * r * k, z)) for x, y in an] for k, z in ((1, -g), (1, g), (.90, g), (.86, g - .00035))]


def _manto(lado, n, semilla):
    """Un metro cuadrado de dinero, en una sola malla para repetirla."""
    z, V, C, L = random.Random(semilla), [], [], 20
    for i in range(n):
        x, y = z.uniform(-lado / 2, lado / 2), z.uniform(-lado / 2, lado / 2)
        m = Matrix.Translation((x, y, .010 * i / n * 2 + z.uniform(0, .012))) @ Euler((math.radians(z.gauss(0, 15)), math.radians(z.gauss(0, 15)), z.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Scale(K * z.choice((1, 1.07, .92)), 4)
        k = len(V)
        for a in _moneda_pobre(None, m):
            V += a
        for a in range(3):
            C += [(k + a * L + j, k + a * L + (j + 1) % L, k + (a + 1) * L + (j + 1) % L, k + (a + 1) * L + j) for j in range(L)]
        C.append(tuple(k + 3 * L + j for j in range(L)))
    me = D.meshes.new("manto")
    me.from_pydata([tuple(v) for v in V], [], C)
    me.materials.append(L_.laton("oro", .35))
    me.materials.append(L_.laton("oro2", .35))
    me.polygons.foreach_set("material_index", np.repeat(np.array([z.random() < .35 for _ in range(n)], "i"), 3 * L + 1))
    return me


def cincomil(c):
    """La misma sala, inundada de dinero hasta las ventanas, y sigue entrando."""
    sala()
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 18)  # tanto metal cuesta el doble por muestra
    z, q = random.Random(3), []
    mar = padre("mar")
    # cerca, monedas de verdad
    for t, p, n, b in montones(200):
        q.append(_pon(t, p, n, z, b))
    D_ = .02
    def normal(x, y):
        return Vector((-(_duna(x + D_, y) - _duna(x - D_, y)) / (2 * D_), -(_duna(x, y + D_) - _duna(x, y - D_)) / (2 * D_), 1)).normalized()
    n = 0
    while n < 6500:
        y = -1.0 + 2.6 * z.random() if n % 3 else z.uniform(-.12, .9)
        x = z.uniform(-1, 1) * (.55 + .46 * (y + 1))
        h = float(_duna(x, y))
        if h < .004 and z.random() < .80 + .12 * (y < -.5):
            n += 1
            continue
        o = _pon(_tipo(z), Vector((x, y, h + z.uniform(.002, .02) * min(1, h * 20) + .0022)), normal(x, y), z, 15 if h > .004 else 2)
        if h > .004:
            pega(mar, o)
        q.append(o)
        n += 1
    # lejos, mantos repetidos
    ms, lado = [_manto(1.15, 1900, s) for s in range(4)], .80
    y = .75
    while y < FONDO + .3:
        x = -ANCHO / 2 - .5
        while x < ANCHO / 2 + .6:
            X, Y = x + z.uniform(-.12, .12), y + z.uniform(-.12, .12)
            if abs(X) < 1.1 + .62 * (Y + 1.3) * 1.0:
                o = obj("manto", z.choice(ms), None, (X, Y, float(_duna(X, Y)) + .004))
                o.rotation_mode = "QUATERNION"
                o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(normal(X, Y)) @ Euler((0, 0, z.uniform(0, 6.28))).to_quaternion()
                pega(mar, o)
                q.append(o)
            x += lado
        y += lado
    # el fondo de la masa, para que no se vea el suelo entre moneda y moneda
    xs, ys = np.linspace(-5.4, 5.4, 60), np.linspace(-.2, FONDO + .4, 160)
    G = [(float(a), float(b), float(_duna(a, b)) - .02 - .005 * max(0, float(b))) for b in ys for a in xs]
    me = D.meshes.new("masa")
    me.from_pydata(G, [], [(j * 60 + i, j * 60 + i + 1, j * 60 + 61 + i, j * 60 + 60 + i) for j in range(159) for i in range(59)])
    me.shade_smooth()
    pega(mar, obj("masa", me, liso("#5E4115", .9, 0, nombre="masa")))
    clave(mar, 0, location=(0, .22, -.10))
    clave(mar, c.dura, location=(0, 0, 0))
    ritmo(mar, "LINEAR")
    # y sigue lloviendo
    for i in range(520):
        o = _pon(_tipo(z), (0, 0, 0), Vector((0, 0, 1)), z, 60)
        y = .5 + 9 * z.random() ** 1.7
        x, s0, w = z.uniform(-.36, .36) * (y + 1.3), z.uniform(-1.0, c.dura), z.uniform(6, 16)
        g0, e = o.rotation_quaternion.copy(), Vector((z.gauss(0, 1), z.gauss(0, 1), 0)).normalized()
        suelo = float(_duna(x, y))
        for f in range(-1, round(c.dura * FPS) + 2, 2):
            s = f / FPS - s0
            h = suelo + 7 - 1.0 * s - 4.9 * s * s if s > 0 else suelo + 14
            clave(o, f / FPS, location=(x, y, max(h, suelo - 2)), rotation_quaternion=Quaternion(e, w * s) @ g0)
        ritmo(o, "LINEAR")
        q.append(o)
    reflejo_oro(q, (0, .6, .3), 1.6)
    encuadre(c)


# ── gente ──────────────────────────────────────────────────────────────
def _loft(nombre, anillos, mat, n=20):
    """Una forma que pasa por elipses (z, radio x, radio y, centro x, centro y)."""
    V, C = [], []
    for z, a, b, x, y in anillos:
        V += [(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for k in range(len(anillos) - 1):
        C += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    C += [tuple(range(n))[::-1], tuple(range(len(V) - n, len(V)))]
    me = D.meshes.new(nombre)
    me.from_pydata(V, [], C)
    o = suaviza(obj(nombre, me, mat), 60)
    s = o.modifiers.new("sub", "SUBSURF")
    s.levels = s.render_levels = 2
    return o


def figura(en=(0, 0, 0), gira=0, alto=1.75):
    """Una persona de espaldas (mira hacia +y), con abrigo oscuro largo. Sin cara."""
    p, a, pan, pelo = padre("figura", en, gira), pinta_("#0E0C0B", .85, relieve=.4, grano=180), pinta_("#080706", .8), pinta_("#2A1B10", .6)
    p.scale = (alto / 1.75,) * 3
    for m in (a, pan, pelo):
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .12
    pega(p, _loft("abrigo", [(.42, .235, .165, 0, 0), (.60, .225, .155, 0, 0), (.95, .19, .13, 0, 0), (1.08, .175, .118, 0, 0), (1.25, .20, .125, 0, 0), (1.40, .215, .115, 0, 0), (1.465, .15, .085, 0, 0), (1.495, .070, .064, 0, .008), (1.53, .054, .054, 0, .012)], a))
    for s in (-1, 1):
        pega(p, _loft("brazo", [(.80, .030, .036, s * .205, .07), (.98, .042, .050, s * .206, .04), (1.20, .048, .058, s * .200, .01), (1.38, .056, .066, s * .182, 0), (1.44, .040, .05, s * .160, 0)], a))
        pega(p, _loft("pierna", [(.05, .045, .05, s * .085, 0), (.28, .062, .065, s * .09, 0), (.55, .075, .08, s * .09, 0)], pan))
        pega(p, _loft("zapato", [(0, .045, .13, s * .09, .05), (.035, .046, .13, s * .09, .05), (.075, .04, .07, s * .088, .01)], pan))
    pega(p, caja("abertura", (.007, .01, .46), pan, (0, -.156, .42), (-6, 0, 0), r=.002), caja("trabilla", (.19, .012, .035), pan, (0, -.121, 1.06), r=.004))
    piel = pinta_("#9A7358", .6)
    pega(p, _loft("nuca", [(1.50, .050, .052, 0, .014), (1.585, .050, .056, 0, .020)], piel))
    for s in (-1, 1):
        pega(p, _loft("oreja", [(1.590, .008, .012, s * .080, .020), (1.620, .010, .020, s * .086, .018), (1.650, .007, .014, s * .085, .016)], piel, 10))
    pega(p, _loft("cuello", [(1.45, .082, .078, 0, .005), (1.515, .064, .066, 0, .012)], a), _loft("cabeza", [(1.565, .045, .050, 0, .030), (1.59, .072, .086, 0, .018), (1.64, .081, .099, 0, .012), (1.69, .080, .097, 0, .008), (1.735, .062, .074, 0, .010), (1.752, .030, .034, 0, .012)], pelo))
    return p


# ── cartas ─────────────────────────────────────────────────────────────
def _sobre(doblez=.0, ancho=.34, alto=.235):
    """Un sobre crema con su solapa y su lacre dorado, combado como un ala. Una sola malla: se comparte."""
    W, H = ancho / 2, alto / 2
    m, m2 = papel("#E6DCC6", "sobre", 1.0), papel("#D3C7AD", "sobre-solapa", 1.0)
    q = [recorte("c", [redondo(ancho, alto, .006, 4)], .003, m, r=.001),
         recorte("c", [[(-W + .002, H - .002), (-W + .002, -H + .002), (-.01, -.004), (-.004, .004)]], .0012, m2, (0, 0, .0022), r=.0004),
         recorte("c", [[(W - .002, -H + .002), (W - .002, H - .002), (.004, .004), (.01, -.004)]], .0012, m2, (0, 0, .0023), r=.0004),
         recorte("c", [[(-W + .003, -H + .002), (W - .003, -H + .002), (.012, .012), (-.012, .012)]], .0014, m, (0, 0, .0034), r=.0004),
         recorte("c", [[(W - .002, H - .001), (-W + .002, H - .001), (-.014, -.022), (0, -.030), (.014, -.022)]], .0016, m, (0, 0, .0050), r=.0006),
         torno("c", [(0, .0098), (.012, .0096), (.0135, .0088), (.016, .0105), (.020, .0095), (.0215, .0060)], liso("#C99A3B", .32, .55, nombre="lacre-oro"), (0, -.020, 0), vueltas=28)]
    o = junta("sobre", q, 40)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .05], cuts=6, use_grid_fill=True)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
    for v in b.verts:
        v.co.z += doblez * (v.co.x / W) ** 2 * .05 + doblez * .012 * (v.co.y / H)
    b.to_mesh(o.data)
    return o


def cartas(c):
    """Cientos de sobres cruzan la sala como una bandada y se meten cada uno en su casilla."""
    sala(tramos=4, puerta=False, Y0=-7.45)
    z = random.Random(8)
    w = _una("casillero", _madera, "walnut_veneer", 1.5, .42)
    ow = _una("casillero-fondo", _madera, "walnut_veneer", 1.5, .16)
    Yc, A, Hc, nx, nz, z0 = 7.4, .46, .345, 15, 22, .75
    W = nx * A
    for i in range(nx + 1):
        caja("tabla", (.028, .42, nz * Hc), w, (-W / 2 + i * A, Yc + .21, z0), r=.004)
    for j in range(nz + 1):
        caja("balda", (W + .03, .43, .028), w, (0, Yc + .21, z0 + j * Hc - .014), r=.004)
    caja("trasera", (W, .03, nz * Hc), ow, (0, Yc + .43, z0))
    caja("zocalo", (W + .24, .52, z0 - .08), w, (0, Yc + .22, 0), r=.02)
    caja("zocalo2", (W + .34, .58, .08), w, (0, Yc + .22, z0 - .09), r=.02)
    for s in (-1, 1):
        caja("lado", (.16, .50, nz * Hc + .1), w, (s * (W / 2 + .09), Yc + .22, z0), r=.012)
    corona = corrida("corona", [(0, 0), (.06, 0), (.08, .1), (.18, .16), (.2, .26), (.30, .32), (.32, .42), (0, .44)], W + .7, w, (-W / 2 - .35, Yc, z0 + nz * Hc), -90)
    S = [_sobre(d) for d in (1.0, -.8, .35)]
    for o in S:
        o.location = (0, -30, 0)
    casilla = lambda i, j: Vector((-W / 2 + (i + .5) * A, Yc + .16, z0 + j * Hc + .13))
    libres = [(i, j) for i in range(nx) for j in range(nz)]
    z.shuffle(libres)
    libres = [q for q in libres if q[1] < 10 or z.random() < .5 - .12 * (q[1] - 9)]
    for i, j in libres[:105]:  # las que ya llegaron, de pie y un poco recostadas
        for k in range(z.randint(1, 3)):
            otra(S[2], casilla(i, j) + Vector((z.uniform(-.03, .03), .10 - .035 * k, z.uniform(-.012, .012))), (90 - z.uniform(4, 14), z.gauss(0, 3), 0), (1.0, 1.0, 1))
    van = sorted([q for q in libres[105:] + [(i, j) for i in range(nx) for j in range(nz)] * 6 if 1 <= q[1] <= 13 and 2 <= q[0] <= 12], key=lambda q: z.random())[:1500]
    vuelan = 0
    N = round(c.dura * FPS)
    for n, (i, j) in enumerate(van):
        if vuelan >= 170:
            break
        o = otra(z.choice(S[:2]))
        o.rotation_mode = "QUATERNION"
        fin = casilla(i, j)
        llega = .12 + (c.dura + .75) * z.random()  # las últimas no llegan: la bandada sigue
        largo = z.uniform(1.0, 1.35)
        lado = z.choice((-1, -1, -1, 1))
        ini = Vector((lado * z.uniform(.7, 3.2), z.uniform(-4.2, -2.0), z.uniform(.5, 4.4)))
        c1 = Vector((ini.x * .35 + z.uniform(-.5, .5), z.uniform(-.5, 1.5), z.uniform(1.3, 3.8)))
        c2 = Vector((fin.x + z.uniform(-.7, .7), Yc - z.uniform(1.6, 3.0), fin.z + z.uniform(-.1, 1.1)))
        C, mal = Vector((0, -2.3, 1.55)), z.random()
        for u in np.linspace(0, 1, 30):
            q = ini * (1 - u) ** 3 + c1 * 3 * (1 - u) ** 2 * u + c2 * 3 * (1 - u) * u * u + fin * u ** 3
            if q.y < C.y + .15:
                continue
            e = C + (q - C) * ((6.25 - C.y) / (q.y - C.y))  # dónde se ve, llevado al plano de la figura
            if (abs(e.x + 1.15) < .62 and .1 < e.z < 2.05) or (q - C).length < 1.25 or (abs(e.x) < 1.9 and e.z > 3.55 and mal > .12):
                mal = 9
                break
        if mal == 9:  # ni tapa a la figura, ni se come la cámara, ni pasa por donde va la letra
            o.hide_render = True
            continue
        vuelan += 1
        fase, ale = z.uniform(0, 6.28), z.uniform(2.6, 3.8)

        def pos(u):
            u = min(1, max(-.4, u))
            v = 1 - u
            return ini * v ** 3 + c1 * 3 * v * v * u + c2 * 3 * v * u * u + fin * u ** 3
        for f in range(-1, N + 2):
            t = f / FPS
            u = (t - llega + largo) / largo
            p = pos(u) + Vector((0, 0, .05 * math.sin(6.28 * ale * t + fase) * max(0, 1 - u) ** .5 if u < 1 else 0)) + Vector((0, .0004 * t, 0))
            d = (pos(u + .02) - pos(u - .02)) if u < .98 else Vector((0, 1, 0))
            d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
            entra = min(1, max(0, (u - .80) / .18))
            gira = (1 - entra) * (.55 * math.sin(6.28 * ale * t + fase) - 1.1 * d.x)
            base = d.to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), gira) @ Quaternion((1, 0, 0), (1 - entra) * (.75 + .35 * math.sin(6.28 * ale * t + fase + 1)))
            base = base.slerp(Euler((1.42, 0, 0)).to_quaternion(), entra * entra)
            clave(o, t, location=p, rotation_quaternion=base)
        ritmo(o, "LINEAR")
    for o in S:
        o.hide_render = True
    f = foco((-3.4, 1.4, 4.0), (.3, Yc, 1.7), 430, .9, 4500, nombre="casillas")
    f.visible_glossy = f.visible_camera = False
    figura((-1.15, Yc - 1.15, 0), 8)
    k = camina(c, (0, -2.6, 1.55), (0, Yc, 1.55), 26, 4.0, (0, 5.5, 1.6), anda=.55)
    k.data.shift_y = .10


def camina(c, en, a, lente=26, f=4.0, enfoca=None, anda=1.0):
    d = (Vector(a) - Vector(en)).length
    o = rodada(c, en, a, lente, f, enfoca, empuje=anda / d)
    o.data.clip_start, o.data.clip_end = .05, 200
    return o


# ── dibujitos ──────────────────────────────────────────────────────────
def _dibujo(nombre="dibujo"):
    """El dibujo de cera sobre lienzo, con los colores apagados menos el dorado. El nodo `pinta` va de 0 a 1: el sol se colorea solo."""
    m, N, L, pon, cuenta, tramo, tinte, final = _grafo(nombre)
    uv = pon("TexCoord", sale=2)
    i = N.new("ShaderNodeTexImage")
    i.image = D.images.load(str(L_.DATOS / "laton-cera.png"), check_existing=True)
    i.extension = "EXTEND"
    L.new(uv, i.inputs[0])
    s = pon("SeparateColor", i.outputs[0], aj=dict(mode="HSV")).node.outputs
    oro = cuenta("MULTIPLY", tramo(s[0], .045, .07), tramo(s[0], .18, .15))
    h = pon("HueSaturation", None, tramo(oro, 0, 1, .55, 1.12), tramo(oro, 0, 1, .82, 1.0), None, i.outputs[0])
    # el sol: se barre en redondo desde su centro
    q = pon("SeparateXYZ", pon("VectorMath", pon("VectorMath", uv, (-.819, -.766, 0)), (1.4, 1, 1), aj=dict(operation="MULTIPLY"))).node.outputs
    dist = cuenta("SQRT", cuenta("ADD", cuenta("MULTIPLY", q[0], q[0]), cuenta("MULTIPLY", q[1], q[1])))
    ang = tramo(cuenta("ARCTAN2", q[0], q[1]), -math.pi, math.pi)
    v = N.new("ShaderNodeValue")
    v.name = "pinta"
    v.outputs[0].default_value = 1
    vuelta = cuenta("ADD", cuenta("MULTIPLY", tramo(dist, 0, .29), .72), cuenta("MULTIPLY", ang, .28))
    tapa = cuenta("MULTIPLY", cuenta("LESS_THAN", dist, .29), cuenta("GREATER_THAN", vuelta, v.outputs[0]))
    col = tinte(tapa, h, rgb("#E9E0CB"))
    tela = pon("TexNoise", pon("TexCoord", sale=3), Scale=90, Detail=6, Roughness=.7)
    return final(Base_Color=pon("HueSaturation", None, None, tramo(tela, .3, .7, .86, 1.0), None, col), Roughness=.85, Normal=pon("Bump", Strength=.4, Distance=.004, Height=tela))


def caballete(en, ancho=3.9, alto=2.79, base=1.25):
    """Un caballete de taller de seis metros, con su lienzo. Mira hacia -y y se recuesta un poco."""
    w = _una("caballete", _madera, "walnut_veneer", 1.6, .62)
    p, q = padre("caballete", en), []
    for x in (-.62, .62):
        q.append(caja("t", (.17, .13, 4.55), w, (x, .16, .1), r=.012))
    q += [caja("t", (.22, .09, 4.5), w, (0, .20, .5), r=.012), caja("t", (3.1, .20, .17), w, (0, .16, .12), r=.015), caja("t", (1.7, .10, .16), w, (0, .16, 2.4), r=.012), caja("t", (1.7, .10, .16), w, (0, .16, 4.35), r=.012),
          caja("t", (4.1, .42, .10), w, (0, -.04, base - .10), r=.012), caja("t", (4.1, .05, .15), w, (0, -.25, base - .10), r=.012), caja("t", (.5, .34, .12), w, (0, -.02, base + alto + .01), r=.012), caja("t", (.30, .22, .34), w, (0, .06, base + alto + .10), r=.012)]
    for x in (-1.35, 1.35):
        q.append(caja("t", (.16, 1.9, .16), w, (x, .75, .0), r=.012))
    pega(p, junta("caballete", q))
    pata = caja("t", (.14, .12, 4.9), w, (0, 2.3, .05), (21, 0, 0), r=.012)
    pega(p, pata)
    pega(p, caja("lienzo", (ancho, .075, alto), papel("#CFC2A6", "canto", .6), (0, 0, base), r=.01))
    me = D.meshes.new("dibujo")
    a, h = ancho / 2 - .006, alto - .012
    nx = 2
    me.from_pydata([(-a, -.0385, base + .006), (a, -.0385, base + .006), (a, -.0385, base + h), (-a, -.0385, base + h)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name="UVMap")
    for l, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = c
    d = obj("dibujo", me, _dibujo())
    pega(p, d)
    p["dibujo"] = d
    p.rotation_euler.x = math.radians(-5)
    return p


def _cera_grande(color, en, gira, k=20, ladea=0):
    o = L_.cera(color, (0, 0, 0), 0)
    p = padre("cera", en, gira)
    pega(p, o)
    p.scale = (k,) * 3
    return p


def dibujitos(c):
    """Un palacio entero para un caballete de seis metros… con el dibujo de un niño. Alguien lo mira."""
    sala(tramos=4, puerta=False, ciega=False, haces=.8, aire=.45, Y0=-7.45, suelo=foto("herringbone_parquet", 2.6, 90, .55, .5, brillo=(.28, .6)))
    z = random.Random(5)
    Yc = 5.6
    p = caballete((0, Yc, 0))
    v = p["dibujo"].active_material.node_tree.nodes["pinta"].outputs[0]
    t = c.en("dibujitos", si_no=c.dura * .45)
    for s, x in ((min(.05, t - .4), .0), (min(c.dura, t + .55), 1.02)):
        v.default_value = x
        v.keyframe_insert("default_value", frame=1 + s * FPS)
    figura((-.95, Yc - 2.3, 0), 6)
    # lo demás del taller: lienzos vueltos contra la pared y ceras como troncos
    tela, bas = papel("#A89878", "lienzo-vuelto", .6), _una("bastidor", _madera, "oak_veneer_01", 1.2, .45)
    for x, y, a, h, g in ((-4.15, 8.4, 2.2, 2.9, 80), (-3.9, 7.0, 1.6, 2.1, 74), (4.2, 8.2, 2.4, 3.1, -82), (3.95, 6.6, 1.7, 1.9, -72), (3.4, 9.2, 1.5, 2.3, -30)):
        q = padre("vuelto", (x, y, 0), g)
        pega(q, junta("vuelto", [caja("t", (a, .02, h), tela, (0, .03, 0), r=.004)] + [caja("t", (a, .05, .09), bas, (0, 0, hh), r=.006) for hh in (0, h / 2, h - .09)] + [caja("t", (.09, .05, h), bas, (s * (a / 2 - .045), 0, 0), r=.006) for s in (-1, 1)]))
        q.rotation_euler.x = math.radians(-9)
    _cera_grande("#C99A3B", (1.05, Yc - 1.75, 0), 24, 17)
    _cera_grande("#7E3B2A", (1.75, Yc - 1.15, 0), -12, 17)
    _cera_grande("#5C6A45", (-2.2, Yc - 1.0, 0), 158, 17)
    k = camina(c, (0, -3.4, 1.35), (0, Yc, 1.35), 28, 4.0, (0, Yc, 2), anda=.6)
    k.data.shift_y = .11
    f = foco((-2.9, 2.7, 5.2), (.15, Yc, 2.6), 235, .9, 4800, nombre="lienzo")
    f.visible_glossy = f.visible_camera = False
