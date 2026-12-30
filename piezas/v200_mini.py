"""Las piezas de «vertical-m-200-euros-ia» que no existían: los tres empleados, Claude (el muñeco naranja), los precios de latón que se levantan, el remolino de fichas, el dominó y la catapulta.

  empleado("editor"|"webs"|"marketing", en, gira)   muñeco con su oficio encima, sobre su peana con la placa de latón
  claude(en, gira, alto)                            el muñeco naranja encapuchado, el único color vivo del vídeo
  precio(c, "500 €", en, t)                         la cifra de latón, tumbada, que se pone de pie en el segundo t
  remolino(c), domino(c), lluevefichas(...)         fichas que se mueven solas, calculadas aquí
"""
import math
import random

import numpy as np

from taller import *
from piezas import atrezzo as A, fichas as Fi, laton as La
from piezas.atrezzo import RC, ZC, _suavon, alambre, barra, casquete, gafas, metal, mueble
from piezas.cuatro import PEANA, placa
from piezas.munecos import madera, muneco, padre, pega

rad = math.radians
NARANJA = "#F0690C"
lado = lambda a: min(a % 360, 360 - a % 360)


# ── los muñecos ────────────────────────────────────────────────────────
def figura(n, alto, ropa=None, en=(0, 0, 0), gira=0):
    """Un muñeco liso con la cabeza suelta: p["cabeza"] gira, p["entero"] salta o se inclina. p["pon"](objeto) lo cuelga de la cabeza."""
    p = muneco(n, alto, ropa, en, gira)
    k, hijos = alto / .07, list(p.children)
    cu, ca = padre(n + "-entero"), padre(n + "-cabeza-eje", (0, 0, .0440 * k))
    for o in hijos:
        if o.name.split(".")[0].endswith("-cuerpo"):
            o.parent = cu
        else:
            o.parent = ca
            o.location.z -= .0440 * k
    pega(cu, ca), pega(p, cu)
    p["cabeza"], p["entero"], p["k"] = ca, cu, k
    return p


def corona(p, *os):
    """Cuelga de la cabeza lo que está hecho con el origen en su centro."""
    for o in os:
        o.location.z += (ZC - .0440) * p["k"]
        o.parent = p["cabeza"]


def peana(p, nombre, letra=.0056, ancho=None):
    k = p["k"]
    w, f = ancho or 2 * .0138 * k + .0090, 2 * .0138 * k + .0050
    b = padre("peana")
    pega(b, caja("peana", (w, f, PEANA), mueble("walnut_veneer", .07, .62, 1.05, .08, 0, (.30, .5)), r=.0011), placa(nombre, w - .0045, PEANA - .0020, (0, -f / 2, PEANA / 2), letra))
    pega(p, b)
    p["entero"].location.z = PEANA
    p["peana"] = b
    return p


def cascos(k):
    """Los cascos de quien edita: arco de latón y dos almohadillas."""
    p, la, ne = padre("cascos"), metal("#C9A25A", .28, .4, "arco"), liso("#1D1A18", .5, relieve=.2, nombre="almohadilla")
    r = RC + .0030
    pega(p, alambre("arco", [[(r * math.cos(a) * k, .0006, r * math.sin(a) * k * 1.04) for a in np.linspace(.05, math.pi - .05, 40)]], .00085 * k, la, lados=5))
    for s in (-1, 1):
        q = torno("almohadilla", [(0, -.0022), (.0040, -.0022), (.0050, -.0014), (.0050, .0004), (.0040, .0012), (.0030, .0020), (0, .0022)], ne, (s * (RC + .0018) * k, 0, -.0004), 40, (0, 90 * s, 0))
        q.scale = (k,) * 3
        pega(p, q)
    return p


def megafono(k=1.0):
    """Una bocina de latón que mira a −y, con la boquilla en el origen."""
    p = padre("megafono")
    q = torno("bocina", [(0, 0), (.0022, 0), (.0024, .0014), (.0021, .0030), (.0031, .0090), (.0050, .0160), (.0086, .0222), (.0106, .0246), (.0110, .0252), (.0104, .0251), (.0080, .0222), (.0044, .0160), (.0020, .0085), (0, .0080)], metal("#D8B062", .26, .4, "laton-bocina"), vueltas=72, gira=(90, 0, 0))
    q.scale = (k,) * 3
    return pega(p, Fi.brilla(q))


OFICIO = dict(editor=(.071, "#36553F"), webs=(.064, "#CDBB97"), marketing=(.074, "#2C3B55"))


def empleado(q, en=(0, 0, 0), gira=0, base=True, bocina=True):
    alto, ropa = OFICIO[q]
    p = figura(q, alto, ropa, en, gira)
    k = p["k"]
    if q == "editor":
        pe = "#241812"
        corona(p, casquete("pelo", k, lambda a: 62 + 44 * _suavon((lado(a) - 36) / 26), lambda a, th: .0010 + .0008 * _suavon((th - 60) / 40), madera(pe, "pelo-editor"), surcos=46, onda=1.0), A.cejas(k, pe, 13, .0008), cascos(k))
    if q == "webs":
        pe = "#B98A45"
        corona(p, casquete("melena", k, lambda a: 60 + 74 * _suavon((lado(a) - 33) / 20), lambda a, th: .0010 + .0024 * _suavon((th - 55) / 55) * _suavon((lado(a) - 30) / 25), madera(pe, "pelo-webs"), surcos=52, onda=.9, hondo=.0003, canto=.09), A.cejas(k, pe, 14, .0006), gafas(k, metal("#2A2522", .4, .2, "pasta")))
    if q == "marketing":
        pe = "#5B4636"
        bo = torno("boina", [(0, .0098), (.0012, .0097), (.0013, .0085), (.0080, .0078), (.0140, .0052), (.0158, .0030), (.0150, .0012), (.0122, .0002), (.0116, -.0012), (0, -.0012)], A.tela("#4A4038", mide=.03, nombre="boina"), (.0012 * k, .0010, .0070 * k), 72, (-8, 9, 0))
        bo.scale = (k,) * 3
        corona(p, casquete("pelo", k, lambda a: 66 + 40 * _suavon((lado(a) - 48) / 24), lambda a, th: .0011, madera(pe, "pelo-marketing"), surcos=46), A.bigote(k, pe, .6), A.cejas(k, pe, 12, .0009), bo)
        if bocina:
            m = megafono(k)
            m.location, m.rotation_euler = (0, -(RC + .0002) * k, -.0046 * k), (rad(-10), 0, 0)
            corona(p, m)
            p["bocina"] = m
    if base:
        peana(p, q, dict(editor=.0060, webs=.0064, marketing=.0046)[q], .0400 if q == "marketing" else None)
    return p


def capucha(k):
    return casquete("capucha", k, lambda a: 58 + 78 * _suavon((lado(a) - 34) / 24), lambda a, th: .0014 + .0010 * _suavon((th - 60) / 50), madera(NARANJA, "capucha"), canto=.07, estira=1.06, n=180)


def claude(en=(0, 0, 0), gira=0, alto=.062, base=False):
    """Claude: un muñeco torneado, naranja de la capucha a los pies."""
    p = figura("claude", alto, NARANJA, en, gira)
    corona(p, capucha(p["k"]))
    return peana(p, "claude", .0060) if base else p


def peon(alto=.056, en=(0, 0, 0), gira=0):
    """La gente: madera cruda, sin pintar."""
    return figura("peon", alto, None, en, gira)


def clona(p, en, gira):
    """Otro igual, con las mismas mallas. Antes de animar el primero."""
    m = {o: o.copy() for o in [p, *p.children_recursive]}
    for o, q in m.items():
        bpy.context.scene.collection.objects.link(q)
        if o.parent in m:
            q.parent = m[o.parent]
    n = m[p]
    n["cabeza"], n["entero"] = m[p["cabeza"]], m[p["entero"]]
    n.location, n.rotation_euler = en, (0, 0, rad(gira))
    return n


def bota(p, t, alto=.010, dura=.24):
    """Un saltito en el sitio, del cuerpo entero."""
    e = p["entero"]
    z = PEANA if "peana" in p else 0
    for i in range(round(dura * FPS) + 1):
        u = i / round(dura * FPS)
        clave(e, t + i / FPS, location=(0, 0, z + alto * 4 * u * (1 - u)))
    ritmo(e, "LINEAR")


def niega(p, t, hasta, fuerza=24, hz=2.1, baja=0, desfase=0):
    """Dice que no con la cabeza desde `t` hasta `hasta`."""
    n = round((hasta - t) * FPS)
    for i in range(n + 1):
        s = i / FPS
        clave(p["cabeza"], t + s, rotation_euler=(rad(baja), 0, rad(fuerza * math.sin(2 * math.pi * hz * s + desfase))))
    ritmo(p["cabeza"], "LINEAR")


# ── el latón ───────────────────────────────────────────────────────────
def frente(hacia, fuerza=1.0, lado=-1):
    """Una tela clara delante, que solo ve el latón: sin ella, las cifras de pie salen negras."""
    x, y, z = hacia
    c = D.collections.get("brilla") or D.collections.new("brilla")
    for en, w, a, b, k in (((x + lado * .18, y - .95, z + .30), 3.4, .55, .40, 3500), ((x - lado * .44, y - .12, z + .12), 1.0, .14, .40, 4600)):
        l = foco(en, hacia, w * fuerza, a, k, alto=b, nombre="frente")
        l.visible_diffuse = l.visible_transmission = l.visible_camera = False
        l.light_linking.receiver_collection = c


def _temblor(o, desde, hasta, r):
    """Quieto del todo, un objeto que venía moviéndose sale negro en alguna foto. Las claves caen en fotogramas enteros: a medias entre dos, el temblor se anula."""
    for f in range(math.ceil(desde * FPS), math.ceil(hasta * FPS) + 2):
        clave(o, f / FPS, rotation_euler=(r[0] + rad(.02) * math.sin(1.7 * f), r[1], r[2]))


def vivo(c):
    """Al final de cada escena: todo lo que cuelga de un padre sin mover tiembla tres milésimas de milímetro, para que nada de lo que se para salga negro."""
    for o in list(D.objects):
        if o.type != "EMPTY" or o.parent or not o.children or o.name.split(".")[0] == "mesa":
            continue
        a = o.animation_data
        if a and a.action and any(q.data_path == "location" for q in curvas(a.action)):
            continue
        x, y, z = o.location
        for f in range(round(c.dura * FPS) + 3):
            clave(o, f / FPS, location=(x, y, z + 3e-6 * math.sin(1.7 * f)))


def precio(c, texto, en=(0, 0, 0), gira=0, t=0.0, alto=.022, sube=True, cae=None, apoyo=0):
    """La cifra de latón macizo. `sube`: espera tumbada boca arriba y se pone de pie de golpe en `t`. `apoyo`: grados que queda recostada, para que coja luz en los picados. `cae`: segundo en que la tumban de espaldas."""
    g = alto * .26
    q = La.cifra(texto, alto, grueso=g, peana=False)
    for o in q.children_recursive:
        if o.type == "MESH":
            Fi.brilla(o)
    p, eje = padre("precio", en, gira), padre("bisagra", (0, g / 2, 0))
    q.location = (0, -g / 2, 0)
    pega(eje, q), pega(p, eje)
    if sube:
        for s, a in ((0, -90), (t - .10, -90), (t + .02, 5 - apoyo), (t + .08, -3 - apoyo), (t + .14, -apoyo)):
            clave(eje, s, rotation_euler=(rad(a), 0, 0))
        fin = t + .14
        ritmo(eje, "SINE")
        _temblor(eje, fin + 1 / FPS, c.dura, (rad(-apoyo), 0, 0))
    if cae is not None:
        for s, a in ((0, 0), (cae - .02, 0), (cae + .05, -14), (cae + .17, -90), (cae + .22, -84), (cae + .27, -90)):
            clave(eje, s, rotation_euler=(rad(a), 0, 0))
        ritmo(eje, "SINE", "EASE_IN")
        _temblor(eje, cae + .27 + 1 / FPS, c.dura, (rad(-90), 0, 0))
    p["eje"], p["ancho"] = eje, q["ancho"]
    return p


# ── fichas que se mueven solas ─────────────────────────────────────────
def _quats(x, y, z):
    """De tres ejes (…, 3) a cuaterniones (…, 4)."""
    s = x.shape[:-1]
    M = np.stack([x, y, z], -1).reshape(-1, 3, 3)
    return np.array([tuple(Matrix(m.tolist()).to_quaternion()) for m in M], "f").reshape(*s, 4)


def _tumbado(ang, eje, az):
    """Giro de una ficha: az sobre sí misma y luego `ang` alrededor de un eje horizontal en dirección `eje`."""
    a, b = ang / 2, az / 2
    w1, x1, y1 = np.cos(a), np.sin(a) * np.cos(eje), np.sin(a) * np.sin(eje)
    w2, z2 = np.cos(b), np.sin(b)
    return np.stack([w1 * w2, x1 * w2 + y1 * z2, y1 * w2 - x1 * z2, w1 * z2], -1)


HOYO = .0225


def agujero(r=HOYO):
    """Un desagüe de latón en mitad de la mesa: corta las tablas de verdad."""
    k = torno("broca", [(0, -.2), (r, -.2), (r, .02), (0, .02)], None, vueltas=72)
    k.hide_render = True
    for o in list(D.objects):
        if o.name.split(".")[0].startswith(("tabla-", "bajo-mesa")):
            m = o.modifiers.new("hoyo", "BOOLEAN")
            m.operation, m.object, m.solver = "DIFFERENCE", k, "EXACT"
    la = metal("#C79F52", .30, .6, "laton-desague")
    Fi.brilla(torno("aro", [(r + .0062, 0), (r + .0060, .0006), (r + .0046, .0011), (r + .0010, .0009), (r - .0006, .0002), (r - .0010, -.0020), (r - .0010, -.060), (r + .0004, -.060), (r + .0004, 0)], la, vueltas=96))
    torno("fondo", [(0, -.059), (r, -.059)], liso("#050403", 1, nombre="negro-fondo"))


def remolino(c, R0=.120, capas=(560, 250, 90), vacia=.0024, gira=6.4, muneco_=None, semilla=5):
    """Las fichas dan vueltas hacia el hoyo y se cuelan por él: el corro se va encogiendo. Todas van con la misma corriente y se empujan para no pisarse. `muneco_`: uno que va dentro, arrastrado."""
    g = np.random.default_rng(semilla)
    F, dt, sub = round(c.dura * FPS) + 3, 1 / FPS, 2
    n = sum(capas)
    capa = np.repeat(np.arange(len(capas)), capas)
    rr = np.sqrt(g.uniform((HOYO * 1.1) ** 2, 1, n) * (R0 * (1 - .20 * capa)) ** 2)
    th = g.uniform(0, 2 * math.pi, n)
    P = np.stack([rr * np.cos(th), rr * np.sin(th)], 1)
    z, vz, cae = np.zeros(n), np.zeros(n), np.zeros(n, bool)
    eje, az, base = g.uniform(0, 6.28, n), g.uniform(0, 6.28, n), np.where(capa == 0, g.uniform(0, .05, n), g.uniform(.05, .26, n))
    tum = base.copy()
    m = np.array([.066, .030])
    X, Q, C = [], [], []
    w = lambda r: gira * (HOYO / np.maximum(r, HOYO)) ** 1.35

    def empuja(veces):
        for _ in range(veces):
            for q in range(len(capas)):
                i = np.where((capa == q) & ~cae)[0]
                d = P[i, None] - P[None, i]
                l = np.sqrt((d ** 2).sum(-1)) + 1e-9
                np.fill_diagonal(l, 1)
                s = np.clip(2 * Fi.R * 1.01 - l, 0, None)
                np.fill_diagonal(s, 0)
                P[i] += (d / l[..., None] * (s * .42)[..., None]).sum(1)
            if muneco_ is not None:
                d = P - m
                l = np.hypot(*d.T) + 1e-9
                s = np.clip(.0185 - l, 0, None) * (~cae)
                P[:] += d / l[:, None] * s[:, None]
    empuja(30)
    for f in range(F):
        X.append(np.stack([P[:, 0], P[:, 1], Fi.E / 2 + .0002 + capa * Fi.E * 1.25 + base * .0030 + z], 1))
        Q.append(_tumbado(tum, eje, az))
        C.append(tuple(m))
        for _ in range(sub):
            h = dt / sub
            r = np.hypot(P[:, 0], P[:, 1]) + 1e-9
            u = P / r[:, None]
            ang = w(r) * h
            nr = np.where(cae, r * (1 - 2.5 * h), np.sqrt(np.maximum(r ** 2 - 2 * vacia * (1 + .5 * capa) * h, 1e-8)))
            co, se = np.cos(ang), np.sin(ang)
            P[:] = np.stack([u[:, 0] * co - u[:, 1] * se, u[:, 0] * se + u[:, 1] * co], 1) * nr[:, None]
            az, eje = az + ang, eje + ang
            cae |= nr < HOYO - .0010
            vz = np.where(cae, vz - 5.5 * h, 0)
            z = np.maximum(z + vz * h, -.075)
            tum = np.where(cae, np.minimum(tum + 9 * h, 1.4), tum)
            r_ = math.hypot(*m)
            a = float(w(np.array(r_))) * h
            k = math.sqrt(max(r_ ** 2 - .80 * vacia * h, 1e-6)) / r_
            m = np.array([m[0] * math.cos(a) - m[1] * math.sin(a), m[0] * math.sin(a) + m[1] * math.cos(a)]) * k
        empuja(2)
    o = Fi.monton("remolino", np.array(X), np.array(Q))
    Fi.corre(o, 0)
    if muneco_ is not None:
        for f, (x, y) in enumerate(C[:-1]):
            a = math.atan2(y, x)
            clave(muneco_, f / FPS, location=(x, y, .0004), rotation_euler=(rad(9) * math.sin(a), rad(-9) * math.cos(a), .5 * math.sin(a) + rad(6 * math.sin(f * .55))))
        ritmo(muneco_, "LINEAR")
    return o


def domino(c, camino, paso=1.02, t0=-.10, llega=1.05, tam=2.4, cae=.17):
    """Fichas de canto, una detrás de otra por `camino` (puntos x, y): la primera tira a la segunda y así hasta la última. `paso`: separación, en radios."""
    p = A.suave([(*q, 0) for q in camino], 600)[:, :2] / tam
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = int(s[-1] / (paso * Fi.R))
    q = np.linspace(0, s[-1], n)
    B = np.stack([np.interp(q, s, p[:, i]) for i in (0, 1)], 1)
    d = np.gradient(B, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    F = round(c.dura * FPS) + 3
    t = np.arange(F)[:, None] / FPS
    ti = t0 + (llega - t0) * np.linspace(0, 1, n)[None]
    u = np.clip((t - ti) / cae, 0, 1)
    fin = math.asin(min(1, Fi.E / (paso * Fi.R))) + .05
    fi = math.pi / 2 - (math.pi / 2 - fin) * u ** 1.7
    fi = fi + np.where(u >= 1, rad(3) * np.exp(-(t - ti - cae) * 22) * np.abs(np.sin((t - ti - cae) * 40)), 0)
    c_, s_ = np.cos(fi), np.sin(fi)
    X = np.stack([B[None, :, 0] + d[None, :, 0] * Fi.R * c_, B[None, :, 1] + d[None, :, 1] * Fi.R * c_, Fi.R * s_ + Fi.E / 2 * c_], -1)
    lat = np.broadcast_to(np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], -1)[None], X.shape)
    al = np.stack([d[None, :, 0] * c_, d[None, :, 1] * c_, s_], -1)
    o = Fi.monton("domino", X, _quats(lat, al, np.cross(lat, al)))
    o.scale = (tam,) * 3
    return Fi.corre(o, 0)


def salpica(c, P0, t0, v, g=2.0, semilla=2, tam=1.0):
    """Fichas que descansan en P0 (N, 3) hasta `t0` y salen volando con velocidad v (N, 3), a cámara lenta (gravedad `g`)."""
    r, F, n = np.random.default_rng(semilla), round(c.dura * FPS) + 3, len(P0)
    s = np.maximum(np.arange(F)[:, None] / FPS - t0, 0)
    X = P0[None] + v[None] * s[..., None]
    X[..., 2] = np.maximum(X[..., 2] - .5 * g * s ** 2, Fi.E / 2)
    a = s * r.uniform(4, 11, n)[None]
    q = _tumbado(a, np.broadcast_to(r.uniform(0, 6.28, n), a.shape), np.broadcast_to(r.uniform(0, 6.28, n), a.shape))
    o = Fi.monton("salpica", X / tam, q)
    o.scale = (tam,) * 3
    return Fi.corre(o, 0)


# ── la muñeca rusa ─────────────────────────────────────────────────────
def matrioska(en=(0, 0, 0), gira=0, alto=.21, corte=.026):
    """Claude en grande y hueco, partido por la cintura. p["tapa"] es la mitad de arriba (con su cabeza); dentro caben tres muñecos."""
    p = padre("matrioska", en, gira)
    k, e = alto / .07, .0030
    f = figura("claude-grande", alto, NARANJA)
    for o in list(f["entero"].children):
        if o.name.split(".")[0].endswith("-cuerpo"):
            D.objects.remove(o)
    corona(f, capucha(k))
    m, hay = madera(NARANJA, "matrioska", .10), madera(None, "haya", .06)
    z = corte * k
    r = lambda a: float(np.interp(a, [.004, .013, .026, .036, .0405, .0432, .0445], [.0138, .0130, .0112, .0094, .0080, .0062, .0056])) * k
    fuera = [(0, 0), (.0125 * k, 0), (.0138 * k, .0012 * k), *[(r(a), a * k) for a in np.linspace(.004, corte, 12)]]
    dentro = [(r(a) - e, a * k) for a in np.linspace(corte, .004, 10)] + [(0, .004 * k)]
    pega(p, torno("abajo", fuera, m, vueltas=128), torno("forro", [(r(corte), z), *dentro], hay, vueltas=128), torno("cuello", [(r(corte) - e * .45, z - .004), (r(corte) - e * .45, z + .0050), (r(corte) - e, z + .0050), (r(corte) - e, z - .004)], hay, vueltas=128))
    t = padre("tapa", (0, 0, z))
    alt = np.linspace(corte, .0445, 16)
    pega(t, torno("arriba", [*[(r(a), a * k - z) for a in alt], (0, .0445 * k - z)], m, vueltas=128), torno("forro-tapa", [(r(corte), 0), *[(max(.001, r(a) - e), a * k - z) for a in alt[:-3]], (0, alt[-4] * k - z)], hay, vueltas=128))
    f.location.z = -z
    pega(t, f), pega(p, t)
    p["tapa"], p["cabeza"], p["corte"] = t, f["cabeza"], z
    return p
