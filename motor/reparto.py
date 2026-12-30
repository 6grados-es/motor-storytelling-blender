"""Del guion del motor a las piezas de Edits, con la receta de cada versión: qué clip va dónde, con qué trozo de su fichero, a qué velocidad, con qué encuadre y qué texto. No abre Edits ni pinta nada.

  Pista principal: su plano, una pieza por cada vez que sale a cámara o cambia de toma. Lleva SU VOZ y sigue por debajo de las escenas (así alargar o acortar una escena no toca la voz).
  Encima: cada escena, un clip. Encima: la letra. Aparte: canción y efectos (`suena.py`).

    python reparto.py VIDEO [1 a 5]      lo que lleva esa versión
"""
import json
import math

import guion
import letra
import multiplica
import numpy as np
import persona

FPS, W, H = 30, 1080, 1920
r = lambda t: round(t * FPS)
alza = lambda t: math.ceil(t * FPS - 1e-6)


class Reloj:
    """Del fotograma del guion al de la versión: lo que se quita al principio, lo que pierde cada pausa (seguido, para que voz e imagen se corten a la vez) y la velocidad."""

    def __init__(self, V, h, R):
        self.R, self.T, o = R, {}, 0
        for t in (V.tramos[f"hook{h}"], V.tramos["cuerpo"]):
            a0, n = r(t.ini), r(t.fin) - r(t.ini)
            queda = np.ones(n, bool)
            if t.nombre == "cuerpo":
                cortes = [r(p.ini) for p in t.planos[1:]]
                for a, b, q in multiplica.pausas(V):
                    k, x, y = q[R["i"]], math.ceil((a + multiplica.MARGEN) * FPS), math.floor((b - multiplica.MARGEN) * FPS)
                    if k:
                        c = next((c for c in cortes if x <= c <= y), None)
                        x = c - min(k, c - x) if c is not None else max(x, min(y - k, round((a + b) / 2 * FPS - k / 2)))
                        queda[x - a0:x - a0 + k] = False
            else:
                queda[:R["salta"]] = False
            self.T[t.nombre] = a0, queda, np.r_[0, np.cumsum(queda)] + o
            o += int(queda.sum())
        self.n = int(o / R["vel"] + 1e-9)

    def __call__(self, tramo, f):
        a0, _, c = self.T[tramo]
        return min(self.n, math.floor(c[min(max(f - a0, 0), len(c) - 1)] / self.R["vel"] + .5))

    def trozos(self, tramo, a, b):
        """Lo que queda entre dos fotogramas del guion, en trozos seguidos."""
        a0, q, _ = self.T[tramo]
        o = []
        for f in range(a, b):
            if q[f - a0]:
                if o and o[-1][1] == f:
                    o[-1][1] = f + 1
                else:
                    o.append([f, f + 1])
        return o


ZONA_ARRIBA, ZONA_ABAJO, ZONA_TOPE = 285, 1425, 1490  # la base más baja de una letra, y hasta dónde puede bajar si es para no pisarle la barbilla

def encuadre(V, t, to, p, f, R=None):
    """El encuadre del motor (`Mesa.persona`) en el fotograma `f` del plano `p`: la matriz del bruto al cuadro."""
    k = {**getattr(V, "encuadre", {}), **p.k}
    m = persona.encuadre(to, k.get("cara", .235), k.get("ojos", .36), k.get("x", .5), k.get("zoom", 1), k.get("tope", 1.42))
    i0, i1, e = r(p.ini), r(p.fin), k.get("empuje", .012)
    z = 1 + e * (f - i0) / FPS if e >= 0 else 1 - e * (1 - (f - i0) / max(1, i1 - i0)) * p.dura
    if k.get("golpe") is not None and f / FPS >= k["golpe"]:
        z *= k.get("salto", 1.14)
    if sum(f >= r(c) for c in getattr(p, "saltos", ())) % 2:
        z *= 1.27 if k.get("zoom", 1) < 1.1 else 1 / 1.25
    if R:
        z *= multiplica.zoom_persona(R, t.planos.index(p), z * k.get("zoom", 1), k.get("zoom", 1), max(W / persona.PW, H / persona.PH) / (m[0, 0] * z))
    m = persona.acerca(m, z, (W * (.5 + (multiplica.lado_persona(R, t.planos.index(p)) if R else 0)), H * .4))
    if R and R["descentrado"]:
        m = m + np.float32([[0, 0, .0075 * W], [0, 0, .0045 * H]])
    if R:
        m = persona.dentro(m, to)
    return persona.llena(m)


def base(V, to, z=1.0):
    """El encuadre sin acercar: el que lleva pintado el fichero de la toma."""
    k = getattr(V, "encuadre", {})
    return persona.encuadre(to, k.get("cara", .235), k.get("ojos", .36), k.get("x", .5), z, k.get("tope", 1.42))


def sobre(m0, m):
    """Cómo se pone en Edits un fichero pintado con el encuadre `m0` para verse con el encuadre `m`: (x, y, escala) del centro del clip."""
    e = float(m[0, 0] / m0[0, 0])
    return (e * W / 2 + float(m[0, 2] - e * m0[0, 2])) / W, (e * H / 2 + float(m[1, 2] - e * m0[1, 2])) / H, e


def sobre_escena(R, p, f, V, tramo, plano):
    """Lo mismo para una escena: el encuadre y la cámara que le da la receta (`Mesa.escena`)."""
    k, x, y = multiplica.marco(V, tramo, plano, p, R, (f / FPS - p.ini) / max(.1, p.dura))
    return k / 2 + x, k / 2 + y, k


def trata(V, p):
    """Lo que cambia el tratamiento de su plano (no el encuadre): si dos planos de la misma toma lo llevan distinto, van en ficheros distintos."""
    k = {**getattr(V, "encuadre", {}), **p.k}
    return k.get("oscuro", .5), k.get("desenfoque", 11), k.get("luz", 1.0)


def tomas(d):
    return json.loads((d / "tramos.json").read_text())


def toma_de(T, f):
    return next((i for i, q in enumerate(T) if q["n"] and q["t"] <= f < q["t"] + q["n"]), len(T) - 1)


def gira(V, R, p):
    return multiplica.voltea(V, R, p)


def tramo(V, t, K, avisos):
    """Las piezas, las escenas y los textos de un tramo (un hook o el cuerpo). `a` y `b`, en fotogramas de la versión; `f0`, el fotograma del guion en que empieza; `mide`, cuántos del original ocupa."""
    R, T, a0, fin = K.R, tomas(t.d), r(t.ini), r(t.fin)
    corte = {a0}
    for p in t.planos:
        if p.clase == "persona":
            corte |= {r(p.ini)} | ({r(p.k["golpe"])} if p.k.get("golpe") is not None else set())
            if p.k.get("abre"):
                avisos.append(f"{t.nombre} {p.ini:.2f} s: el plano pide `abre` (empezar a media velocidad); en Edits entra a su velocidad")
    corte |= {q["t"] for q in T if q["n"] and a0 < q["t"] < fin}
    corte = sorted(c for c in corte if a0 <= c < fin) + [fin]
    Q, P, E, X = [], [], [], []
    en = lambda f: next(q for q in reversed(t.planos) if r(q.ini) <= f)
    for a, b in zip(corte, corte[1:]):
        p, i = en(a), toma_de(T, a)
        q = dict(toma=i, f=(a, b), ve=None, plano=None)
        if p.clase == "persona":  # `ve`: los fotogramas en que se le ve; el resto de la pieza lo tapa una escena
            q.update(plano=p, ve=(a, min(b, r(p.fin))))
        u = Q[-1] if Q else None
        if u and u["toma"] == i and u["ve"] is None:  # lo de antes es la misma toma y estaba tapado entero: no hace falta cortar ahí
            u.update(f=(u["f"][0], b), ve=q["ve"], plano=q["plano"])
        else:
            Q.append(q)
    for q in Q:
        for x, y in K.trozos(t.nombre, *q["f"]):
            a, b = K(t.nombre, x), K(t.nombre, y)
            if b > a:
                ve = q["ve"] and (max(x, q["ve"][0]), min(y, q["ve"][1]))
                ve = ve if ve and ve[1] > ve[0] else None
                P.append(dict(tramo=t.nombre, d=str(t.d), toma=q["toma"], n0=x - T[q["toma"]]["t"], f0=x, mide=y - x, a=a, b=b, ve=ve, plano=q["plano"] if ve else None, gira=bool(R["espejo"]), t=t))
    for k, p in enumerate(t.planos):
        if p.clase == "escena":
            f0, f1 = max(r(p.ini), a0 + (R["salta"] if t.nombre != "cuerpo" else 0)), r(p.fin)
            E.append(dict(tramo=t.nombre, k=k, nombre=p.nombre, f0=f0, mide=f1 - f0, a=K(t.nombre, f0), b=K(t.nombre, f1), gira=gira(V, R, p), plano=p))
    L = letra.Letra(V, t)
    if L.casa["apaga"] < 1:
        avisos.append("la letra pide `apaga`: en Edits lo ya dicho no se atenúa")
    for p in t.planos:
        g, i0, i1 = gira(V, R, p), r(p.ini), r(p.fin)
        for a, z, B, k in sitios(V, t, p, L, R, g):
            if a is None:
                if i0 < alza(z):
                    X += textos(L, B, k, i0, min(i1, alza(z)), t, K, f"{t.nombre}-titulo-{p.ini:.2f}")
            else:
                X += textos(L, B, k, max(i0, alza(a - .01)), min(i1, alza(z)), t, K, f"{t.nombre}-{a:.2f}")
    return P, E, junta(X)


BARBILLA_NO = ("podcast-m-200-euros-ia",)  # el 101 ya estaba aprobado con la letra donde está
_mueve = {}


def mueve(V, t, p, L, B, k, R, a, z):
    """Dónde va de verdad un bloque de letra en esa versión. Lo usan Edits y el motor (`Mesa.fotograma`), para que salga igual por los dos caminos.
    Cada versión lleva su encuadre: en los más cerrados la barbilla baja, y la letra de debajo baja con ella para no pisarla. Y nada por debajo de 1425, que es la regla de la casa (REGLAS-edits.md): ahí tapan los botones y el texto de Instagram."""
    if V.nombre in BARBILLA_NO and not (R and R["i"]):  # solo la A, que es la aprobada; las demás sí se colocan
        return k
    c = (V.nombre, t.nombre, round(p.ini, 3), round(a, 3), R["num"] if R else 0, tuple(k["pos"]), k["tam"])
    if c not in _mueve:
        o = L.monta(B, k)
        alto, bajo, barbilla = min(y - .74 * tam for _, _, y, tam, _ in o), max(y for _, _, y, _, _ in o), None
        if p.clase == "persona":
            T = tomas(t.d)
            for f in {r(max(a, p.ini)), r((max(a, p.ini) + min(z, p.fin)) / 2), r(min(z, p.fin)) - 1}:
                i = toma_de(T, f)
                to = persona.Toma(t.d, i, T[i], None)
                m = encuadre(V, t, to, p, f, R)
                n = f - T[i]["t"]
                cejas, b = (m[1, 1] * y * persona.PH + m[1, 2] for y in (to.cara[1], to.barbilla(n - 6, n + 6)))
                if bajo > cejas:  # la que va por encima de la cabeza no es de aquí
                    barbilla = max(barbilla or 0, b + 10)
        d = 0
        if barbilla is not None and alto < barbilla:
            d = min(barbilla - alto, max(0, ZONA_TOPE - bajo))
        elif bajo > ZONA_ABAJO:
            d = ZONA_ABAJO - bajo if barbilla is None else max(ZONA_ABAJO - bajo, barbilla - alto)
        elif alto < ZONA_ARRIBA:  # la cabecera de Reels: por debajo de 235 siempre, y hasta 285 si no se come la figura
            hueco = multiplica.figura(V, t.nombre, p)[1] * H - 24 - bajo if p.clase == "escena" else 999
            d = min(ZONA_ARRIBA - alto, max(235 - alto, hueco, 0))
        _mueve[c] = d if abs(d) > 2 else 0
    return {**k, "pos": (k["pos"][0], k["pos"][1] + _mueve[c] / H)} if _mueve[c] else k


def sitios(V, t, p, L, R, g):
    """Los bloques de letra de un plano, cada uno con su sitio en esa versión: (desde, hasta, líneas, cómo). El primero es el título, si lo hay en ese plano."""
    o, dy = [], 0
    if L.T and p.ini < L.hasta:
        k = L.del_titulo(p, g)
        q = mueve(V, t, p, L, L.T[0], k, R, p.ini, min(p.fin, L.hasta))
        dy = q["pos"][1] - k["pos"][1]
        if L.T[1].get("antes") == "encima":  # lo de encima no cabe bajo la cabecera de Reels: baja el título entero con ello, o se montan (114C, 27-12-2026)
            for a, z, B in L.B.get(id(p), ()):
                if a < L.hasta - .01:
                    c = {**L.casa, **L.bajo_titulo(p, g)}
                    c = {**c, "pos": (c["pos"][0], c["pos"][1] + dy)}
                    e = max(0, mueve(V, t, p, L, B, c, R, a, z)["pos"][1] - c["pos"][1])
                    q, dy = {**q, "pos": (q["pos"][0], q["pos"][1] + e)}, dy + e
        o.append((None, L.hasta, L.T[0], q))
    for a, z, B in L.B.get(id(p), ()):
        k = {**L.casa, **{q: p.k[q] for q in L.casa if q in p.k}}
        k = {**k, "pos": (1 - k["pos"][0], k["pos"][1])} if g else k
        if a < L.hasta - .01:  # lo que se dice mientras está el título va pegado a él: se mueve con él
            k = {**k, **L.bajo_titulo(p, g)}
            k = {**k, "pos": (k["pos"][0], k["pos"][1] + dy)}
        o.append((a, z, B, mueve(V, t, p, L, B, k, R, a, z)))
    return o


def textos(L, B, k, fa, fz, t, K, bloque):
    """Un bloque de letra en textos sueltos: las palabras seguidas de la misma línea, con la misma letra y que salen a la vez, van juntas; la que importa va sola, porque entra creciendo. `x` e `y`: dónde empieza y su línea de base, en píxeles del cuadro."""
    entera, o, u = "espera" in k, [], None
    for w, x, y, tam, sep in L.monta(B, k):
        s = fa if entera else max(fa, alza(w.t - .01))
        _, av, _, _ = letra.sello(w.texto, w.serif, tam, sep)
        crece = not entera and letra.crece(w) > 1
        g = (round(y, 2), w.serif, tam, s)
        if u and u["g"] == g and not crece and not u["crece"]:
            u["texto"] += " " + w.texto
            u["x1"] = x + av
        else:
            u = dict(g=g, texto=w.texto, serif=w.serif, tam=tam, x=x, x1=x + av, y=y, a=K(t.nombre, s), b=K(t.nombre, fz), bloque=bloque, tinta=list(k["tinta"]), sombra=k["sombra"], crece=crece)
            o.append(u)
    for q in o:
        q.pop("g")
    return [q for q in o if q["b"] > q["a"]]


def junta(X):
    """El mismo texto, en el mismo sitio, a un lado y otro de un corte: uno solo."""
    o = []
    for q in X:
        u = next((u for u in o if u["b"] == q["a"] and not q["crece"] and all(u[c] == q[c] for c in ("texto", "serif", "tam", "x", "y"))), None)
        if u:
            u["b"] = q["b"]
        else:
            o.append(q)
    return o


def version(nombre, h=1, V=None):
    """Todo lo de una versión, con su receta: `piezas` (su plano), `escenas`, `textos` y los avisos."""
    V = V or guion.carga(nombre)
    R, avisos = multiplica.receta(V, h), []
    K = Reloj(V, h, R)
    P, E, X = [], [], []
    for t in (V.tramos[f"hook{h}"], V.tramos["cuerpo"]):
        for l, x in zip((P, E, X), tramo(V, t, K, avisos)):
            l += x
    return dict(V=V, h=h, R=R, K=K, piezas=P, escenas=E, textos=X, avisos=avisos, n=K.n)
