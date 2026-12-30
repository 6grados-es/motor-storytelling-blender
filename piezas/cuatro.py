"""Los cuatro modelos de Claude con su nombre grabado, y las cosas de «cuatro modelos, cuatro personas»: recipientes que se llenan delante de ti, la piscina sin fichas perdidas, el ovillo, el hilo, el interruptor…

Todo se construye con lo que ya hay en `piezas` (atrezzo, fichas, piscina), sin cambiarlo.

  quien("opus", en, gira)            el muñeco sobre su peana, con el nombre en una placa de latón. Opus lleva barba oscura; Fable, fonendoscopio
  cartela("haiku", en, gira)         la placa sola, en su taquito (para Haiku, que va en monopatín)
  llena_de("vaso", en, t)            un recipiente al que le caen dentro las fichas desde el segundo t
  bano(p, nivel, mueve)              las fichas de la piscina, solo las que están dentro
  ovillo, telefono, interruptor, chincheta, sobre_lacrado, aplasta, chorrea, sacude
"""
import math
import random

import numpy as np

import taller as T
from taller import *
from piezas import atrezzo as A, fichas as Fi, piscina as Pi
from piezas.atrezzo import _cue, _pon, _suavon, alambre, barra, bola, metal, mueble, personaje, rejilla, suave, talla
from piezas.munecos import madera, padre, pega

LETRA = "/System/Library/Fonts/Supplemental/SuperClarendon.ttc"
PEANA = .0090
G = 9.81


# ── los cuatro ─────────────────────────────────────────────────────────
def laton_mate(nombre="laton-placa"):
    """Latón cepillado de placa: siempre claro, dé donde dé la luz, para que el grabado oscuro se lea."""
    m = metal("#E3BE72", .40, .35, nombre)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = .72
    return m


def placa(texto, ancho, alto, en=(0, 0, 0), letra=None):
    """Una placa de latón de pie (mira a −y) con el nombre grabado y dos tornillos. `en`: el centro de su cara de atrás."""
    p = padre("placa", en)
    c = recorte("placa", [redondo(ancho, alto, alto * .16, 5)], .0009, laton_mate(), (0, -.00045, 0), (90, 0, 0), .00022)
    t = letras(texto.upper(), LETRA, letra or alto * .86, liso("#21150C", .6, nombre="grabado"), (0, -.00094, -alto * .015), (90, 0, 0), .00012, 1.06)
    pega(p, Fi.brilla(c), t)
    for s in (-1, 1):
        q = torno("tornillo", [(0, .0004), (.0004, .00036), (.00062, .0001), (.00062, 0), (0, 0)], laton_mate("tornillo"), (s * (ancho / 2 - alto * .19), -.0009, 0), 16, (90, 0, 0))
        pega(p, q)
    return p


def peana(nombre, ancho=.034, fondo=.030, alto=PEANA):
    """El taco de nogal claro con la placa por delante."""
    p = padre("peana-" + nombre)
    pega(p, caja("peana", (ancho, fondo, alto), mueble("walnut_veneer", .07, .62, 1.05, .08, 0, (.30, .5)), r=.0011))
    pega(p, placa(nombre, ancho - .0045, alto - .0022, (0, -fondo / 2, alto / 2)))
    return p


def cartela(nombre, en=(0, 0, 0), gira=0, ancho=.034, alto=.0105, cae=20):
    """La placa suelta, en un taquito con la cara inclinada hacia arriba, como la de un museo."""
    p = padre("cartela-" + nombre, en, gira)
    a, f = math.radians(cae), .012
    perfil = [(-f / 2, 0), (f / 2, 0), (f / 2, alto * .92), (-f / 2 + math.tan(a) * alto, alto)]
    b = recorte("taco", [[(x, z) for x, z in perfil]], ancho, mueble("walnut_veneer", .07, .62, 1.05, .08, 0, (.30, .5)), r=.0004)
    b.rotation_euler = (math.radians(90), 0, math.radians(90))
    q = placa(nombre, ancho - .004, alto - .0016, (0, -f / 2 + math.tan(a) * alto / 2 - .0004, alto / 2))
    q.rotation_euler.x = -a
    return pega(p, b, q)


def _tinta(o, color):
    """Cambia el color de una talla (barba, bigote, cejas, pelo) sin tocar la de los demás."""
    for i, s in enumerate(o.material_slots):
        m = s.material.copy()
        for n in m.node_tree.nodes:
            if n.type == "HUE_SAT":
                n.inputs["Color"].default_value = rgb(color)
        s.material = m


def fonendo(k):
    """Un fonendoscopio colgado del cuello: la campana a un lado y las dos olivas al otro."""
    p = padre("fonendo")
    g, ac = liso("#1E2A33", .38, barniz=.3, nombre="goma"), metal("#C9C7C0", .22, .25, "acero-fonendo")
    pega(p, alambre("tubo", [suave([_cue(a, z, al, k) for a, z, al in ((-35, .0165, .0036), (-37, .0225, .0040), (-46, .0300, .0043), (-66, .0372, .0044), (-100, .0412, .0040), (180 - 360, .0424, .0034), (-260, .0412, .0040), (-294, .0372, .0044), (-314, .0310, .0043), (-321, .0262, .0041))], 90)], .00118 * k, g, lados=5))
    n = Vector(_cue(-35, .0150, 1, 1)).normalized()
    c = torno("campana", [(0, .0008), (.0021, .0008), (.0027, .0004), (.0031, 0), (.0031, -.0009), (.0025, -.0014), (.0012, -.0017), (0, -.0017)], ac, _cue(-35, .0138, .0034, k), 40)
    c.rotation_euler = Vector((n.x, n.y, .08)).to_track_quat("Z", "Y").to_euler()
    c.scale = (k * 1.12,) * 3
    pega(p, Fi.brilla(c))
    for s in (-1, 1):
        q = suave([_cue(39, .0268, .0041, k), _cue(39 + 2 * s, .0236, .0041, k), _cue(39 + 9 * s, .0205, .0040, k), _cue(39 + 9.5 * s, .0160, .0040, k), _cue(39 + 5 * s, .0132, .0040, k)], 24)
        pega(p, alambre("arco", [q], .00055 * k, ac, lados=4), bola("oliva", .00115 * k, g, q[-1]))
    return p


def quien(q, en=(0, 0, 0), gira=0, base=True, subido=False):
    """Un modelo hecho persona, sobre su peana con el nombre. Partes: las de `personaje`, y p["peana"]. `subido`: Haiku, en el monopatín (sin peana)."""
    q = q.lower()
    p = personaje(q, en, gira, al_lado=False, subido=subido)
    k = p["k"]
    if q == "opus":
        for o in p.children_recursive:
            n = o.name.split(".")[0]
            if n in ("barba", "medio-bigote", "ceja", "pelo"):
                _tinta(o, dict(barba="#3B2719", pelo="#33221A", ceja="#2E1E15").get(n, "#4A3221"))
    if q == "fable":
        f = fonendo(k)
        pega(p["entero"], f)
        p["fonendo"] = f
    if base and not subido:
        b = peana(q, 2 * .0138 * k + (.0085 if q != "fable" else .0075), 2 * .0138 * k + .0050)
        pega(p, b)
        p["entero"].location.z = PEANA
        p["peana"] = b
    return p


FILA = (("haiku", -.0640), ("sonnet", -.0230), ("opus", .0205), ("fable", .0665))


# ── fichas que caen en un recipiente ───────────────────────────────────
def _aro(P, Q, n=12):
    """Los puntos del borde de cada ficha (N, 2n, 3)."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    b = np.concatenate([np.stack([Fi.R * np.cos(a), Fi.R * np.sin(a), np.full(n, s * Fi.E / 2)], -1) for s in (-1, 1)])
    w, v = Q[:, None, :1], Q[:, None, 1:]
    t = 2 * np.cross(v, b[None])
    return P[:, None] + b[None] + w * t + np.cross(v, t)


def _mete(P, Q, radio, tope, aire=.0003):
    """Las fichas que tocan o cruzan la pared, hacia dentro; las que no caben, fuera. `radio(z)`: el hueco a cada altura; por encima de `tope`, manda el de la boca."""
    P = P.copy()
    for _ in range(4):
        B = _aro(P, Q)
        r = np.hypot(B[..., 0], B[..., 1])
        sobra = (r - radio(np.minimum(B[..., 2], tope)) + aire).max(1)
        d = np.hypot(P[:, 0], P[:, 1]) + 1e-9
        m = np.clip(sobra, 0, d)
        P[:, 0] -= P[:, 0] / d * m
        P[:, 1] -= P[:, 1] / d * m
    B = _aro(P, Q)
    sobra = (np.hypot(B[..., 0], B[..., 1]) - radio(np.minimum(B[..., 2], tope))).max(1)
    return P, sobra < .0002


def dentro(cual):
    """Las fichas de un recipiente lleno, limpias: ninguna cruza el cristal ni la madera. Devuelve P (N, 3), Q (N, 4)."""
    P, Q, _ = Fi.lee("lleno-" + cual)
    P, Q = P[0], Q[0]
    if cual == "cubo":
        radio, H = lambda z: .0200 + .0032 * np.clip(z / .054, 0, 1), .054
    else:
        R_, H, e, fo, k, _n = Fi.CRISTAL[cual]
        radio = lambda z: R_ * (k + (1 - k) * z / H) - e
    if cual == "vaso":  # la tabla se queda en tres cuartos: otra capa encima, girada, lo colma
        a, m = math.radians(47), P[:, 2] > .033
        c, z = math.cos(a), math.sin(a)
        P = np.concatenate([P, P[m] @ np.array([[c, z, 0], [-z, c, 0], [0, 0, 1]]) + (0, 0, .0150)])
        g = np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)])
        w, v = Q[m][:, :1], Q[m][:, 1:]
        Q = np.concatenate([Q, np.concatenate([g[0] * w - g[3] * v[:, 2:], g[0] * v + w * g[None, 1:] + np.cross(g[1:], v)], 1)])
    if cual != "cubo":  # las de la orilla, hasta tocar el cristal
        B = _aro(P, Q)
        falta = (radio(np.minimum(B[..., 2], H)) - np.hypot(B[..., 0], B[..., 1])).min(1)
        d = np.hypot(P[:, 0], P[:, 1]) + 1e-9
        m = np.where((falta > 0) & (falta < .0016), falta, 0) / d
        P[:, 0] *= 1 + m
        P[:, 1] *= 1 + m
    P, vale = _mete(P, Q, radio, H, .00005)
    return P[vale], Q[vale]


def _lluvia(P, Q, llega, dura, alto=.60, boca=.35, semilla=4):
    """Posiciones y giros, foto a foto, de unas fichas que caen (con la gravedad de verdad) y acaban en P, Q: cada una toca en su segundo `llega`. Antes de caer esperan muy por encima del cuadro."""
    g = np.random.default_rng(semilla)
    F, N = int(dura * FPS) + 2, len(P)
    s = np.arange(F)[:, None] / FPS - llega[None]
    tf = math.sqrt(2 * alto / G)
    u = np.clip(s + tf, 0, tf)
    sube = np.where(s < 0, alto - .5 * G * u ** 2, 0)
    v = np.clip(u / tf, 0, 1)[..., None]
    sale = P[:, :2] * boca + g.normal(0, .0012, (N, 2))
    X = np.concatenate([sale[None] * (1 - v) + P[None, :, :2] * v, (P[None, :, 2] + sube + np.where((s >= 0) & (s < .08), .0012 * np.sin(np.clip(s, 0, .08) / .08 * math.pi), 0))[..., None]], -1)
    w = np.clip(-s, 0, tf) * g.uniform(9, 24, N)[None]
    e = g.normal(0, 1, (N, 3))
    e /= np.linalg.norm(e, axis=1)[:, None]
    r = np.concatenate([np.cos(w / 2)[..., None], np.sin(w / 2)[..., None] * e[None]], -1)
    q = np.broadcast_to(Q[None], r.shape)
    a, b, c, d = np.moveaxis(r, -1, 0)
    A_, B_, C_, D_ = np.moveaxis(q, -1, 0)
    Z = np.stack([a * A_ - b * B_ - c * C_ - d * D_, a * B_ + b * A_ + c * D_ - d * C_, a * C_ - b * D_ + c * A_ + d * B_, a * D_ + b * C_ - c * B_ + d * A_], -1)
    return X, Z


def chorro(P, Q, t, tarda, cola, en=(0, 0, 0), gira=0, quietas=0, **k):
    """Un montón que cae a chorro: las de abajo primero, desde el segundo `t` y en `tarda` segundos. `cola`: hasta cuándo dura la escena desde `t`. `quietas`: las que ya están."""
    o = np.argsort(P[:, 2] + np.random.default_rng(1).normal(0, .0015, len(P)))
    P, Q = P[o], Q[o]
    n = len(P)
    ini = math.sqrt(2 * k.get("alto", .60) / G)
    llega = np.where(np.arange(n) < quietas, -9, ini + np.clip((np.arange(n) - quietas) / max(1, n - quietas), 0, 1) * tarda)
    X, Z = _lluvia(P, Q, llega, ini + cola, **k)
    m = Fi.monton("chorro", X, Z, en, gira)
    return Fi.corre(m, t - ini)  # en `t` toca la primera


def llena_de(cual, en=(0, 0, 0), gira=0, t=0.0, tarda=.5, cola=2.0, escala=1.0, quietas=0):
    """Un vaso o un chupito de cristal al que le caen dentro las fichas: la primera toca en `t` y se colma en `tarda` segundos."""
    p = Fi.recipiente(cual, en, gira)
    p.children[0].material_slots[0].material = cristal_fino("#F6FCFB", "cristal-limpio", .16)  # con menos filo: las fichas se ven hasta la pared
    P, Q = dentro(cual)
    pega(p, chorro(P, Q, t, tarda, cola, quietas=quietas))
    p.scale = (escala,) * 3
    return p


ENANO = .86  # el tamaño de las fichas del chupito enano


def simula_enano(c, n=14):
    """Deja caer unas fichas en el chupito enano y guarda cómo quedan de verdad, apoyadas unas en otras (piezas/datos/lleno-enano.npz). Se corre una sola vez, con `./maqueta prueba`."""
    R_, e, fo, alto = .0079, .0008, .0030, .0165
    r = lambda z: (R_ * (.80 + .20 * z / alto) - e) / ENANO
    per = [(r(fo) - .0004, fo / ENANO), (r(fo), (fo + .0004) / ENANO), (r(alto), alto / ENANO), (r(alto), .06)]  # la pared sigue hacia arriba: ninguna se sale
    an = np.arange(40) * np.pi / 20
    v = [(q * math.cos(a), q * math.sin(a), z) for q, z in per for a in an]
    f = [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(3) for j in range(40)]
    P0, Q0 = Fi.al_azar(n, (0, 0, .010), .001, 11, alto=.8, loco=1.1)
    P, Q = Fi.simula(P0, Q0, [(v, f, None), Fi.suelo(fo / ENANO, .02)], 90, 16)
    o = P[-1, :, 2].argsort()
    print("MONTADA el enano, alturas en mm:", (P[-1, o, 2] * ENANO * 1000).round(1), flush=True)
    Fi.guarda("lleno-enano", P[-1:, o], Q[-1:, o])
    from piezas.mesa import mesa_nogal
    mesa_nogal((0, 0, .01))
    Fi.brillos((0, 0, .01), 1)
    chupito_enano((0, 0, 0), 0, -3, n)
    rodada(c, (.01, -.10, .035), (0, 0, .009), 70, 11)


def chupito_enano(en=(0, 0, 0), gira=0, t=0.0, n=5, cada=.075, cola=2.0, alto=.0165):
    """Un chupito de 16 mm en el que solo caben unas pocas fichas, que caen una a una."""
    p = padre("chupito-enano", en, gira)
    R_, e, fo = .0079, .0008, .0030
    r = lambda z: R_ * (.80 + .20 * z / alto)
    d = [(0, fo), (r(fo) - e - .0012, fo), (r(fo) - e, fo + .0010)] + [(r(z) - e, z) for z in np.linspace(fo + .003, alto - e * .5, 4)]
    l = [(r(alto) - e / 2 + e / 2 * math.cos(a), alto - e * .5 + e / 2 * math.sin(a)) for a in np.radians([135, 90, 45])]
    f = [(r(z), z) for z in np.linspace(alto - e * .5, .003, 4)] + [(r(0) - .0001, .0010), (r(0) - .0007, .0002), (r(0) - .0016, 0), (r(0) - .0022, .0002), (0, .0006)]
    pega(p, Fi.brilla(torno("chupito", d + l + f, cristal_fino("#F4FBFA", "cristal-chupito", .36), vueltas=96)))
    s = ENANO
    P, Q, _ = Fi.lee("lleno-enano")
    P, Q = P[0][:n] * s, Q[0][:n]
    ini = math.sqrt(2 * .5 / G)
    X, Z = _lluvia(P / s, Q, ini + np.arange(len(P)) * cada, ini + cola, alto=.5 / s, boca=.6)
    m = Fi.monton("cuatro-fichas", X, Z)
    m.scale = (s,) * 3
    pega(p, Fi.corre(m, t - ini))
    return p


def cubo_gigante(en=(0, 0, 0), gira=0, t=0.0, tarda=.4, cola=2.0, escala=1.95, quietas=0):
    """El cubo de madera, más alto que Opus, que se colma de fichas hasta hacer copete. Las fichas son del tamaño de siempre."""
    p = padre("cubo-gigante", en, gira)
    c = trae(Fi.CUBO["modelo"], alto=Fi.CUBO["alto"] * escala)
    c.parent = p
    H, r0 = .054 * escala, .0228 * escala
    P, Q, _ = Fi.lee("piscina-vaciado", slice(0, 1))
    P, Q = P[0], Q[0]
    capa = np.hypot(P[:, 0], P[:, 1]) < r0 + .004  # un disco de la piscina llena: así se apoyan unas en otras de verdad
    P, Q = P[capa] - (0, 0, .0425), Q[capa]
    P[:, 2] += .010 * np.clip(1 - np.hypot(P[:, 0], P[:, 1]) / r0, 0, 1) ** .8  # el copete
    P, vale = _mete(P, Q, lambda z: np.full_like(z, r0 - .0008), 9)
    P, Q = P[vale] + (0, 0, H - .0035), Q[vale]
    pega(p, chorro(P, Q, t, tarda, cola, quietas=quietas, alto=.5, boca=.45))
    p["borde"] = H
    return p


# ── la piscina, limpia ─────────────────────────────────────────────────
def bano(p, nivel="rebosa", mueve=False):
    """Como `piscina.llena`, sin las fichas que en la simulación se salieron y quedaban clavadas en el muro: solo las de dentro. Se baja con `piscina.baja`."""
    z = np.load(Fi.DATOS / "piscina-vaciado.npz")["nivel"]
    n = Pi.NIVELES.get(nivel, nivel)
    i = len(z) - 1 if n <= 0 else float(np.interp(-n, -z, np.arange(len(z))))
    P, Q, _ = Fi.lee("piscina-vaciado", slice(None) if mueve else slice(round(i), round(i) + 1))
    ok = ((np.abs(P[..., 0]) < Pi.A / 2 - .0030) & (np.abs(P[..., 1]) < Pi.LA / 2 - .0030)).all(0)
    P, Q = P[:, ok].copy(), Q[:, ok]
    P[..., 0], P[..., 1] = np.clip(P[..., 0], -Pi.A / 2 + .0046, Pi.A / 2 - .0046), np.clip(P[..., 1], -Pi.LA / 2 + .0046, Pi.LA / 2 - .0046)
    o = Fi.monton("fichas-piscina", P, Q)
    o.parent = p
    if mueve:
        o["niveles"] = z.tolist()
        o.modifiers["fichas"].node_group.nodes["fotograma"].outputs[0].default_value = i
    return o


def sueltas(*en, semilla=3):
    """Fichas tumbadas en la mesa, planas: (x, y)…"""
    g = random.Random(semilla)
    return [Fi.ficha((x, y, 0), (0, 0, g.uniform(0, 360))) for x, y in en]


# ── el ovillo y el hilo ────────────────────────────────────────────────
def ovillo(en=(0, 0, 0), gira=0, radio=.0165, color="#B23A2A", semilla=7, vueltas=115, grosor=.00090):
    """La tarea: una maraña de cuerda roja. El padre está en su centro de abajo; p["bola"] gira sobre sí misma."""
    p = padre("ovillo", en, gira)
    c = A.camino_marana(radio, vueltas, semilla, grosor)
    c = c[70:-70]  # los cabos, cortos
    o = A.cuerda("cuerda", c - np.array([0, 0, radio * .72]), grosor, A.fibra(color, "lana-roja"), 3, pelos=700, lados=5)
    b = padre("ovillo-eje", (0, 0, radio * .72))
    pega(b, o)
    pega(p, b)
    p["bola"] = b
    return p


def enredo(camino, radio=.0012, color="#B23A2A", pelos=300):
    """Una hebra de la misma lana por donde diga `camino` (puntos)."""
    return A.cuerda("hebra", suave(camino, 40 * len(camino)), radio, A.fibra(color, "lana-roja"), 3, pelos=pelos, lados=5)


def telefono(a, b, c, cuelga=.010, grosor=.00085, t_tensa=(.2, .6), late=(), color="#E6D3A6"):
    """Dos vasos de cartón unidos por un hilo beige que sale recto del centro de cada culo. Se tensa en `t_tensa` y vibra en cada segundo de `late`. Tiembla siempre un pelo: quieto del todo, saldría negro."""
    p, a, b = padre("telefono"), Vector(a), Vector(b)
    d = (b - a).normalized()
    u = np.linspace(0, 1, 90)[:, None]
    A_, B_ = np.array(a), np.array(b)
    recto = A_ + (B_ - A_) * u
    flojo = recto + np.array([0, 0, -1]) * cuelga * np.sin(np.pi * u) ** 2
    onda = recto + np.array([0, 0, 1]) * np.sin(u * 6 * math.pi) * .0045 * np.sin(u * math.pi) ** 1.2
    mat = liso(color, .85, mancha=.12, grano=2500, relieve=.4, nombre="hilo-beige")
    mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = rgb(color)
    mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .05
    h = A.cuerda("hilo", recto, grosor, mat, 2, .0034, dict(flojo=flojo, onda=onda), 6)
    pega(p, h)
    for i, (q, e) in enumerate(((a, -d), (b, d))):
        v = A.vaso()
        v.location, v.rotation_euler = q - e * .0021, e.to_track_quat("Z", "Y").to_euler()
        pega(p, v, bola("nudo", .0017, mat, q + e * .0012, .8))
        p[f"vaso{i}"] = v
    n = round(c.dura * FPS)
    fl, on = [], []
    for f in range(n + 2):
        s = f / FPS
        fl.append((s, 1 - _suavon((s - t_tensa[0]) / (t_tensa[1] - t_tensa[0])) + .004 * (-1) ** f))
        on.append((s, .010 * (-1) ** f + sum(.75 * math.exp(-(s - q) * 5) * math.cos((s - q) * 62) for q in late if s >= q)))
    A.anima_pose(h, "flojo", fl, "LINEAR")
    A.anima_pose(h, "onda", on, "LINEAR")
    p["hilo"] = h
    return p


# ── el interruptor ─────────────────────────────────────────────────────
def interruptor(texto="ADVISOR", en=(0, 0, 0), gira=0, cae=14):
    """Un interruptor de latón en su caja de nogal y, encima, un rótulo de latón calado con luz detrás. enciende_rotulo(p, t) baja la palanca y lo prende."""
    p = padre("interruptor", en, gira)
    e = padre("cuerpo", (0, 0, 0))
    e.rotation_euler.x = math.radians(-cae)
    nog, la, neg = mueble("walnut_veneer", .10, .50, 1.05, .08, 0, (.28, .5)), metal("#D8B062", .30, .45, "laton-inter"), liso("#15110E", .5, nombre="negro")
    W, H, F = .074, .078, .020
    pega(e, caja("caja", (W, F, H), nog, (0, F / 2, 0), r=.0024))
    chapa = lambda w, h, z, n: Fi.brilla(recorte(n, [redondo(w, h, .003, 6)], .0014, la, (0, -.0006, z), (90, 0, 0), .0004))
    # el rótulo: un hueco negro, la luz y las letras
    zr = H * .755
    pega(e, chapa(W - .008, .0235, zr, "marco-rotulo"))
    pega(e, recorte("hueco", [redondo(W - .0135, .0178, .0016, 5)], .0006, neg, (0, -.0012, zr), (90, 0, 0), .0001))
    luz, tl, N, L, b = T._nuevo("rotulo-luz")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = rgb("#6B5636"), .5
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = rgb("#FFC46B"), .02
    t = letras(texto, LETRA, .0104, luz, (0, -.0018, zr - .0002), (90, 0, 0), .0010, 1.04)
    pega(e, t)
    # la palanca
    zp = H * .315
    pega(e, chapa(.036, .040, zp, "chapa"))
    for s in (-1, 1):
        pega(e, torno("tornillo", [(0, .0009), (.0010, .0008), (.0015, .0002), (.0015, 0), (0, 0)], la, (0, -.0012, zp + s * .0155), 24, (90, 0, 0)))
    pega(e, Fi.brilla(torno("collar", [(.0066, 0), (.0066, .0016), (.0056, .0026), (.0040, .0030), (0, .0030)], la, (0, -.0012, zp), 48, (90, 0, 0))))
    q = padre("palanca", (0, -.0034, zp))
    pega(q, Fi.brilla(torno("palanca", [(0, 0), (.0019, 0), (.0017, .006), (.0021, .012), (.0032, .0165), (.0036, .0190), (.0032, .0212), (.0017, .0226), (0, .0228)], la, vueltas=48, gira=(90, 0, 0))))
    q.rotation_euler.x = math.radians(-34)
    pega(e, q)
    pega(p, e)
    l = foco((0, -.010, zr), (0, -.09, 0), .0001, .045, 2700, .012, "luz-rotulo")
    l.parent = e
    p["palanca"], p["luz"], p["foco"] = q, luz, l
    return p


def enciende_rotulo(p, t, fuerza=7.0, vatios=.20):
    """La palanca salta en `t` y el rótulo prende con un parpadeo."""
    q = p["palanca"]
    for s, g in ((t - .09, -34), (t, 36), (t + .05, 30), (t + .10, 34)):
        clave(q, s, rotation_euler=(math.radians(g), 0, 0))
    e = p["luz"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for s, v in ((t + .01, .02), (t + .04, .8), (t + .07, .25), (t + .12, 1.05), (t + .2, 1)):
        e.default_value = max(.02, v * fuerza)
        e.keyframe_insert("default_value", frame=1 + s * FPS)
        p["foco"].data.energy = max(.0001, v * vatios) if v > .1 else .0001
        p["foco"].data.keyframe_insert("energy", frame=1 + s * FPS)
    return p


# ── la chincheta, el sobre ─────────────────────────────────────────────
def chincheta(color="#C22F24", alto=.013):
    """Una chincheta de cabeza roja con la punta en su origen, apuntando a −z (el cuerpo sube por +z)."""
    p, k = padre("chincheta"), alto / .013
    m = liso(color, .22, barniz=.8, nombre="plastico-rojo")
    pega(p, torno("cabeza", [(0, .0042), (.0036, .0042), (.0040, .0046), (.0038, .0054), (.0026, .0062), (.0021, .0080), (.0024, .0100), (.0034, .0112), (.0037, .0122), (.0032, .0130), (0, .0131)], m, vueltas=48), barra("punta", (0, 0, 0), (0, 0, .0044), .00012, .00042, metal("#C9C7C0", .2, .1, "acero")))
    p.scale = (k,) * 3
    return p


def lacre_claude(r=.0085, cera="#A5321F", marca="#F1DDB8"):
    """El sello de lacre con el asterisco de Claude en claro, para que se lea de lejos."""
    p = padre("lacre")
    m = liso(cera, .28, relieve=.12, grano=900, mancha=.22, barniz=.4, nombre="lacre")

    def f(u, v):
        a = 6.28318 * u
        q = v * r * (1 + .06 * math.sin(2 * a + .7) + .045 * math.sin(3 * a + 2) + .025 * math.sin(7 * a))
        z = .0012 + .0011 * _suavon((q - r * .72) / (r * .11)) * math.sqrt(max(0, 1 - max(0, (v - .86) / .14) ** 2))
        return (q * math.cos(a), q * math.sin(a), z if v < .999 else 0)
    pega(p, rejilla("cera", f, 90, 36, m, cerrada=True, angulo=70))
    pega(p, recorte("asterisco", A.contorno_claude(r * 1.22), .0008, liso(marca, .55, nombre="asterisco-claro"), (0, 0, .0016), (0, 0, 8), .00014))
    return p


def sobre_lacrado(en=(0, 0, 0), gira=0, ancho=.058, alto=.040, r=.0072, pegado=False):
    """El sobre tumbado con el lacre de Claude: suelto, para que salte, o `pegado` a la solapa, para abrirlo con ella."""
    s = A.sobre(en, gira, ancho, alto, sello=False)
    l = lacre_claude(r)
    l.location, l.rotation_euler.z = (.0004, alto / 2 - alto * .55, .00035 + .0016 + .0014), .15
    if pegado:
        l.location = (.0004, -alto * .55, .00035 + .0016 + .0014 + .0002)
    pega(s["solapa"] if pegado else s, l)
    s["lacre"] = l
    return s


def _a_malla(o):
    """Una curva (un recorte), hecha malla en su sitio, para poder deformarla."""
    n = A.obj(o.name, D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    n.parent, n.matrix_parent_inverse = o.parent, o.matrix_parent_inverse.copy()
    n.location, n.rotation_euler, n.scale = o.location, o.rotation_euler, o.scale
    D.objects.remove(o)
    b = bmesh.new()  # un recorte solo tiene puntos en el borde: se corta a tiras para que pueda doblarse por medio
    b.from_mesh(n.data)
    P = [v.co for v in b.verts]
    for i in range(2):
        a, z = min(p[i] for p in P), max(p[i] for p in P)
        for q in np.linspace(a, z, 26 if i == 0 else 12)[1:-1]:
            e = [0, 0, 0]
            e[i] = 1
            bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=[q * k for k in e], plane_no=e)
    b.to_mesh(n.data)
    return n


def aplasta(s, t, hondo=.012, tarda=.06):
    """Algo muy pesado cae en medio del sobre `s` en el segundo `t`: se hunde por el centro y las puntas se levantan arrugadas."""
    bpy.context.view_layer.update()
    inv = s.matrix_world.inverted()
    q = [o for o in s.children_recursive if o.type in ("MESH", "CURVE") and "lacre" not in o.name and not any(z.name.startswith("lacre") for z in _padres(o))]
    q = [_a_malla(o) if o.type == "CURVE" else o for o in q]
    bpy.context.view_layer.update()
    W = max(abs((inv @ o.matrix_world @ v.co).x) for o in q for v in o.data.vertices)
    for o in q:
        if o.modifiers:
            A.hornea(o)
        M, Mi = inv @ o.matrix_world, (inv @ o.matrix_world).inverted()
        P = []
        for v in o.data.vertices:
            w = M @ v.co
            x = w.x / W
            z = w.z * .45 + hondo * abs(x) ** 1.7 + .0016 * abs(x) * math.sin(w.y * 420 + 5 * x) + .0010 * math.sin(w.x * 700 + w.y * 260) * min(1, abs(x) * 3)
            P.append(tuple(Mi @ Vector((w.x * (1 - .10 * abs(x)), w.y * (1 - .06 * abs(x)), max(z, .0002)))))
        A.pose(o, "aplastado", P)
        n = [(0, 0), (t, 0), (t + tarda, 1.12), (t + tarda + .07, .94), (t + tarda + .15, 1)]
        A.anima_pose(o, "aplastado", n + [(t + tarda + .15 + i / FPS, 1 + .003 * (-1) ** i) for i in range(1, 60)], "SINE")
    return s


def _padres(o):
    while o.parent:
        o = o.parent
        yield o


# ── lo que chorrea del cazo ────────────────────────────────────────────
def colma(e, alto=.0110):
    """El copete de fichas que asoma por encima de la boca del cazo, del tamaño de las de la piscina. Se añade a `excavadora.carga`."""
    from piezas import excavadora as X
    k = e.scale.x
    P, Q, _ = Fi.lee("piscina-vaciado", slice(0, 1))
    P, Q = P[0], Q[0]
    a, b = .0185 * k, .0170 * k  # media boca
    d = np.hypot(P[:, 0] / a, P[:, 1] / b)
    m = d < 1
    P, Q, d = P[m] - (0, 0, .0425), Q[m], d[m]
    P[:, 2] += (.0095 + alto * np.clip(1 - d ** 1.7, 0, 1)) * k  # el borde está a 11,6 mm del centro del hueco
    o = X.cuelga(e, Fi.monton("copete", P[None], Q[None]))
    o.scale = (1 / k,) * 3
    return o


def chorrea(e, p, t, dura, n=220, tarda=.75, fondo=.0075, semilla=6):
    """Fichas que rebosan del cazo de la excavadora `e` y caen a la piscina `p`: van en el cazo hasta el segundo `t`, se van soltando durante `tarda` segundos (casi todas al principio) y acaban tumbadas en el fondo."""
    from piezas import excavadora as X
    g = np.random.default_rng(semilla)
    F = int(round(dura * FPS)) + 2
    H = np.array([tuple(X.donde(e, "hueco", f / FPS)) for f in range(F)])
    bpy.context.scene.frame_set(1)
    M = np.array(p.matrix_world.inverted())
    k = e.scale.x
    suelta = t + tarda * g.uniform(0, 1, n) ** 1.6
    az = g.uniform(0, 2 * math.pi, n)  # esperan escondidas entre la carga y saltan por encima del borde, hacia todos los lados
    fu = np.stack([np.cos(az), np.sin(az)], 1)
    va, sube = g.uniform(.03, .26, n), g.uniform(.22, .42, n)
    fu[(va < .21) & (fu[:, 1] < .25), 1] *= -1  # las flojas, por detrás: la chapa de delante las tapa y no la cruzan
    fu[(va < .21) & (fu[:, 1] < .25), 1] = .25
    sube[va >= .21] = np.maximum(sube[va >= .21], .40)  # las que vienen hacia la cámara saltan el borde
    dx = np.concatenate([fu * g.uniform(.004, .011, (n, 1)) * k, g.uniform(.002, .007, (n, 1)) * k], 1)
    v0 = np.concatenate([fu * va[:, None], sube[:, None]], 1)
    P, W = np.zeros((F, n, 3)), np.zeros((F, n))
    z0 = p.matrix_world.translation.z
    for i in range(n):
        f0 = min(F - 1, int(suelta[i] * FPS))
        o, h = H[f0] + dx[i], z0 + fondo + g.uniform(0, .006)
        a = max(0, (v0[i, 2] + math.sqrt(max(0, v0[i, 2] ** 2 + 2 * G * max(0, o[2] - h)))) / G)
        for f in range(F):
            s = f / FPS - f0 / FPS
            if s <= 0:
                P[f, i] = H[f] + dx[i]
            else:
                u = min(s, a)
                P[f, i] = (*(o[:2] + v0[i, :2] * u), o[2] + v0[i, 2] * u - .5 * G * u * u)
            W[f, i] = min(max(s, 0), a)
    L = P @ M[:3, :3].T + M[:3, 3]  # al sitio de la piscina, para no salirse del vaso
    L[..., 0], L[..., 1] = np.clip(L[..., 0], -Pi.A / 2 + .007, Pi.A / 2 - .007), np.clip(L[..., 1], -Pi.LA / 2 + .007, Pi.LA / 2 - .007)
    ej = g.normal(0, 1, (n, 3))
    ej /= np.linalg.norm(ej, axis=1)[:, None]
    fin = np.array([W[-1, i] for i in range(n)])
    w = (fin[None] - W) * g.uniform(8, 20, n)[None]  # giran en el aire y caen de plano
    Q = np.concatenate([np.cos(w / 2)[..., None], np.sin(w / 2)[..., None] * ej[None]], -1)
    m = Fi.monton("chorreo", L, Q)
    m.parent = p
    return Fi.corre(m, 0)


# ── la cámara ──────────────────────────────────────────────────────────
def sacude(k, *golpes, freno=11, hz=11):
    """La cámara acusa cada golpe: (segundo, metros). Para una cámara de `rodada` o de `recorrido`."""
    s = bpy.context.scene
    n1 = max(int(p.co.x) for q in curvas(k.animation_data.action) for p in q.keyframe_points)
    en = []
    for f in range(1, n1 + 1):
        s.frame_set(f)
        en.append((f, k.location.copy()))
    for f, l in en:
        t = (f - 1) / FPS
        d = sum(a * math.exp(-(t - g) * freno) * math.cos((t - g) * 2 * math.pi * hz) for g, a in golpes if t >= g)
        k.location = l + Vector((d * .35, 0, -d))
        k.keyframe_insert("location", frame=f)
    ritmo(k, "LINEAR")
    return k


# ── pruebas ────────────────────────────────────────────────────────────
def prueba_cuatro(c):
    from piezas.mesa import mesa_nogal
    mesa_nogal((0, 0, .04)), Fi.brillos((0, 0, .03), .6)
    for i, (q, x) in enumerate(FILA):
        quien(q, (x, 0, 0), 7 - 5 * i)
    recorrido(c, (0, (-.03, -.42, .09), (-.03, 0, .045)), (c.dura, (.05, -.42, .09), (.045, 0, .05)), lente=80, f=5.6)


def prueba_llenos(c):
    from piezas.mesa import mesa_nogal
    mesa_nogal((0, 0, .04)), Fi.brillos((0, 0, .03), 1)
    llena_de("vaso", (-.05, 0, 0), 10, 0, .5, 2, .8), chupito_enano((-.005, -.02, 0), 0, 0), cubo_gigante((.06, .03, 0), 15, 0, .5)
    rodada(c, (.02, -.5, .2), (.01, 0, .05), 62, 6)


def prueba_cosas(c):
    from piezas.mesa import mesa_nogal
    mesa_nogal((0, 0, .04)), Fi.brillos((0, -.02, .03), .8)
    i = interruptor("ADVISOR", (-.035, .05, 0), 8)
    enciende_rotulo(i, .8)
    s = sobre_lacrado((.045, -.02, 0), 12)
    aplasta(s, .9)
    ovillo((-.04, -.05, 0)), cartela("haiku", (.01, -.085, 0), -5)
    q = chincheta()
    q.location = (.03, -.08, 0)
    rodada(c, (.02, -.45, .22), (.005, 0, .03), 66, 6)
