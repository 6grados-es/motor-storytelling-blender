"""El CLAUDITO en 3D: el cangrejito de Claude, en el material del vídeo. SIEMPRE que se diga «agente», «Claude trabajando» o «la IA lo hace», es él (el autor, 27-12-2026).

La forma es la oficial, celda a celda (24 × 21): caja con un escalón por esquina, cuatro patas y dos ojos. No se redibuja: se le da fondo.

  mundo("madera" | "papel")        en qué está hecho todo. Se dice una vez, al empezar la escena
  claudito(en, gira, alto, ojos)   mira a −y. Lleva lo mismo que los muñecos de v111_cuerda: p["entero"], p["cabeza"] (la caja), p["hombroi"], p["hombrod"], p["piernai"], p["piernad"], p["k"]
  caja_(p, c, f)                   ladea la caja: (abajo, a la derecha, ladea)
  parpadea(p, c, fase)             los ojos
"""
import math

import numpy as np
from taller import *
from piezas.laton import _una, funde, pap
from piezas.munecos import padre, pega
from piezas.vbot_automata import _blando, mueve

NARANJA, U = "#E0673A", .0019  # el naranja oficial y cuánto mide una celda a tamaño 1 (39,9 mm de alto)
M = dict(cual="madera")
FILAS = [(-11, 0), (11, 0), (11, 1), (12, 1), (12, 14), (11, 14), (11, 15), (9, 15), (9, 16), (-9, 16), (-9, 15), (-11, 15), (-11, 14), (-12, 14), (-12, 1), (-11, 1)]
OJOS = dict(normal=("00", "00", "00"), feliz=(".00.", "0..0"), triste=("0..0", ".00."), sorpresa=("000", "000", "000", "000"), plano=("000",))


def mundo(cual):
    """En papel, todo lo del taller de madera (muebles, latón, pintura) pasa a ser cartulina."""
    from piezas import v111_cuerda as V
    M["cual"], V.VERDE = cual, NARANJA
    if cual == "papel":
        from piezas.gente_papel import cartulina as q
        V.pintada = lambda c, barniz=0: q(c)
        V.haya, V.nogal, V.oscuro = (lambda: q("#EBCFA6")), (lambda: q("#C08F5C")), (lambda: q("#6A4B33"))
        V.laton, V.tinta = (lambda *a, **k: q("#DDAA45")), (lambda c=0: q("#1B1613"))
    return V


def pinta(color):
    """La pintura del mundo: madera pintada con su veta, o cartulina."""
    from piezas import v111_cuerda as V
    return V.pintada(color)


def _negro():
    return pap("#1B1613") if M["cual"] == "papel" else _una("tinta-claudito", liso, "#120D0A", .22, barniz=.7)


def _malla(nombre, hace):
    n = f"claudito-{M['cual']}-{nombre}"
    return D.meshes.get(n) or funde(n, hace(), 40)


def _cuerpo(color):
    q = [[(x * U, z * U) for x, z in FILAS]]
    if M["cual"] == "papel":  # la caja, doblada, y delante y detrás una cartulina con su canto claro: se ve que está recortado
        o = [recorte("c", [[(x * .985, z * .99 + .0001) for x, z in q[0]]], 10.4 * U, pinta(color), gira=(90, 0, 0), r=.0001)]
        for s in (-1, 1):
            o += [recorte("canto", q, .00050, pinta("#F6D9C4"), (0, s * 5.24 * U, 0), (90, 0, 0), .00008), recorte("cara", [[(x * .994, z * .994 + .0001) for x, z in q[0]]], .00036, pinta(color), (0, s * 5.42 * U, 0), (90, 0, 0), .00008)]
        return o
    return [recorte("c", q, 11 * U, pinta(color), gira=(90, 0, 0), r=.00055)]


def _pata(color, xs):
    r = .00016 if M["cual"] == "papel" else .0004
    return [caja("p", (3 * U, 3 * U, 5.6 * U), pinta(color), (x * U, y * U, -5 * U), r=r) for x, y in xs]


def _brazo(color, s):
    r = .00016 if M["cual"] == "papel" else .0004
    return [caja("b", (2.3 * U, 3 * U, 7.5 * U), pinta(color), (s * 1.25 * U, 0, -6.4 * U), r=r)]


def _ojo(cual):
    q = OJOS[cual]
    w, h = len(q[0]), len(q)
    return [caja("o", (U * 1.001, .7 * U, U * 1.001), _negro(), ((i - (w - 1) / 2) * U, 0, (h / 2 - 1 - j) * U), r=0) for j, f in enumerate(q) for i, x in enumerate(f) if x == "0"]


def claudito(en=(0, 0, 0), gira=0, alto=.040, ojos="normal", color=NARANJA):
    p, e, t = padre("claudito", en, gira), padre("entero"), padre("cabeza", (0, 0, 5 * U))
    k = alto / (21 * U)
    p.scale = (k,) * 3
    pega(p, e), pega(e, t)
    pega(t, obj("cuerpo-m", _malla("cuerpo" + color, lambda: _cuerpo(color))))
    p["ojos"] = []
    for s in (-1, 1):
        o = obj("ojo", _malla("ojo-" + ojos, lambda: _ojo(ojos)), en=(s * 4.6 * U, -5.6 * U, 9.5 * U))
        pega(t, o)
        p["ojos"] = [*p["ojos"], o]
    for s, l, xs in ((-1, "i", ((-8.5, -3.2), (2.5, 3.0))), (1, "d", ((8.5, -3.2), (-2.5, 3.0)))):
        z, b = padre("pierna" + l, (0, 0, 5 * U)), padre("hombro" + l, (s * 12 * U, -1.6 * U, 9.4 * U))
        pega(z, obj("patas-m", _malla("patas-" + l + color, lambda: _pata(color, xs))))
        pega(b, obj("brazo-m", _malla("brazo-" + l + color, lambda: _brazo(color, s))))
        pega(p, z), pega(t, b)
        b.rotation_euler = (math.radians(-6), math.radians(-s * 6), 0)
        p["pierna" + l], p["hombro" + l] = z, b
    p["entero"], p["cabeza"], p["k"] = e, t, k
    return p


def caja_(p, c, f):
    return mueve(p["cabeza"], c, None, lambda t: (f(t)[0], f(t)[2], f(t)[1]))


def parpadea(p, c, fase=0.0, cada=1.9):
    from piezas.laton import _graba
    f = lambda t: 1 - .9 * max(0, 1 - abs(((t + fase) % cada) - .10) / .075)
    for o in p["ojos"]:
        _graba(o, -1 / FPS, scale=[(1, 1, max(.08, f(n / FPS))) for n in range(-1, round(c.dura * FPS) + 3)])
    return p
