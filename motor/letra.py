"""La letra: lo que se dice, palabra a palabra, en la voz tranquila del reel. Sans gorda y pequeña, y serif itálica fina para la palabra con carga.

En el guion, cada plano puede llevar `letra="…"` con el texto tal como se lee, en orden (las palabras se casan solas con su segundo; así también se corrige lo mal oído):

    /      línea nueva dentro del bloque            |      bloque nuevo (se borra lo anterior)
    _x_    serif itálica                            *x*    grande          _*x*_   grande y serif
    ~x~    se dice pero no se escribe               +      une dos palabras que se dicen y se escriben como una (150+mil)

Desde el 27-12-2026 (el autor): CADA palabra que se dice sale escrita, de una a tres a la vez. Lo que va entre ~ ya no se calla: sale pequeño y sin adorno, y lo demás manda por tamaño y cursiva.
Lo que ya está escrito dentro de la escena no se repite: `V.escrito = {"escena": "sus palabras"}`. Lo que se dice mientras está el título y el título no lleva, sale debajo de él.

Sin `letra`, agrupa sola de una a tres palabras. `letra=False` no escribe nada.
Otros ajustes del plano: `pos=(x, y)` el centro del bloque en tanto por uno; `alinea` "escalera" (cada línea entra más a la derecha), "centro" o "izq"; `tam` en píxeles; `tinta` color; `apaga` lo que ya se dijo se atenúa.
"""
import difflib
import re
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TIPOS = Path(__file__).resolve().parent.parent / "tipos"
SANS = ("/System/Library/Fonts/Helvetica.ttc", 1) if Path("/System/Library/Fonts/Helvetica.ttc").exists() else (str(TIPOS / "TeXGyreHeros-Bold.otf"), 0)
SERIF = (str(TIPOS / "STIXTwoText-Italic.ttf"), 0)
# Medido letra sobre letra en los vídeos de la referencia
TAM, GRANDE, MEDIA, SERIF_K, ESTRECHA = 56, 1.85, 1.3, 1.25, .94  # el cuerpo normal, cuánto crece lo grande (*x*), cuánto lo marcado solo en cursiva (_x_), cuánto se sube la serif y cuánto se estrecha
CLARO = .40  # por encima de esta luz (0 a 1), el fondo se oscurece detrás de la letra
TITULO_LOGOS = 484  # con los logos arriba (`logos=(…)` en el título), dónde empieza la promesa
PARPADEO = .27  # segundos: menos que esto no se lee
TOPE, TOPE_TITULO = 3, 4  # palabras a la vez en pantalla (el autor, 27-12: nunca mucho texto). la referencia: una el 40 % del tiempo, percentil 95 entre 3 y 4
COMPLETA = True  # cada palabra dicha, escrita
ENTRA, CRECE = 6, .28  # las que importan entran en 6 fotogramas, creciendo desde el 72 % (el autor, 27-12: «salen en más grande y con algún efecto, nada más»)
JUNTAS, CABEN = 4, 19  # si un bloque duraría un parpadeo se junta con el de al lado hasta estas palabras; letras que caben en una línea sin cansar
NOMBRES = set("claude github whatsapp haiku sonnet opus fable anthropic google instagram japón chrome gmail excel".split())  # los únicos que llevan mayúscula a media frase
limpia = lambda p: re.sub(r"[^\wáéíóúüñ%€]", "", p.lower())
FLOJAS = set("a al y e o u de del el la los las lo un una unos unas en con por para que se te me le les nos su sus tu tus mi mis es si pues".split())  # solas no dicen nada: esperan a la palabra siguiente y salen juntas
TIBIAS = set("más ese esa este esta esto sobre toda todo muy luego cada".split())  # estas esperan solo si la siguiente está cerca


@lru_cache(300)
def fuente(serif, tam):
    f, i = SERIF if serif else SANS
    return ImageFont.truetype(f, tam, index=i)


@lru_cache(600)
def sello(texto, serif, tam, junta):
    """Una palabra ya pintada: (alfa, ancho de avance, x de más a la izquierda, línea de base dentro del dibujo)."""
    f = fuente(serif, tam)
    x, m = 0.0, tam // 2
    pos = []
    for i, c in enumerate(texto):
        pos.append(x)
        x += f.getlength(texto[i:i + 2]) - (f.getlength(texto[i + 1]) if i + 1 < len(texto) else 0) + junta * tam
    im = Image.new("L", (int(x) + 2 * m + tam // 2, int(tam * 1.75)), 0)
    d = ImageDraw.Draw(im)
    base = int(tam * 1.15)
    for c, p in zip(texto, pos):
        d.text((m + p, base), c, font=f, fill=255, anchor="ls")
    if serif:
        im = im.resize((round(im.width * ESTRECHA), im.height), Image.LANCZOS)
        x, m, junta = x * ESTRECHA, m * ESTRECHA, junta * ESTRECHA
    return np.asarray(im, np.float32) / 255, x - junta * tam, m, base


class Palabra:
    def __init__(self, texto, serif, grande, t, f, js=()):
        self.texto, self.serif, self.grande, self.t, self.f, self.js = texto, serif, grande, t, f, tuple(js)  # `js`: qué palabras de las dichas escribe (su puesto en el tramo)


def crece(w, k=None):
    """Cuánto manda esta palabra: 1 la que solo se dice, y más la que importa. El título lleva su propia escala (`k["escala"]`)."""
    g, m = (k or {}).get("escala", (GRANDE, MEDIA))
    return g if w.grande else m if w.serif else 1


def llana(x):
    """Una palabra tal como se oyó, para escribirla sin adorno: sin puntos ni comas y en minúscula, menos los nombres propios y las siglas."""
    x = re.sub(r"[.,;:…]+$", "", x.strip())
    q = re.sub(r"[^\wáéíóúüñ]", "", x)
    return x.lower() if q[1:] == q[1:].lower() and q.lower() not in NOMBRES and not q.isdigit() else x


def tapadas(T, ws, hasta=1e9):
    """Los puestos de las palabras dichas que ya se leen en `T`, iguales de verdad (200€ es 200 y €, «euros» es €)."""
    parte = lambda x: re.findall(r"€|[^€]+", "€" if limpia(x) in ("euro", "euros") else limpia(x))
    b = [(q, j) for j, w in enumerate(ws) if w["t"] < hasta for q in parte(w["p"])]
    a = [q for x in T for y in x.split("+") for q in parte(y)]
    si = {j0 + k for _, i0, i1, j0, j1 in (o for o in difflib.SequenceMatcher(None, a, [q for q, _ in b], autojunk=False).get_opcodes() if o[0] == "equal") for k in range(j1 - j0)}
    no = {j for k, (_, j) in enumerate(b) if k not in si}
    return {b[k][1] for k in si} - no


def casa(T, ws):
    """Qué palabras dichas escribe cada palabra del texto: [(ficha o None, [puestos en `ws`])], en orden y sin dejarse ninguna."""
    a = [(limpia(c), i) for i, q in enumerate(T) for c in q[0].split("+")]
    R = []

    def pon(i, js):
        if R and R[-1][0] == i and i is not None:
            R[-1][1].extend(j for j in js if j not in R[-1][1])
        else:
            R.append((i, list(js)))
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, [q for q, _ in a], [limpia(w["p"]) for w in ws], autojunk=False).get_opcodes():
        n, m = i1 - i0, j1 - j0
        if not n:
            for j in range(j0, j1):
                pon(None, [j])
        elif not m:
            for k in range(i0, i1):
                pon(a[k][1], [])
        elif n <= m:  # lo mal oído, corregido: cada palabra escrita se lleva las suyas
            for k in range(n):
                pon(a[i0 + k][1], range(j0 + k * m // n, j0 + (k + 1) * m // n))
        else:
            for k in range(n):
                pon(a[i0 + k][1], [j0 + k * m // n])
    return R


def lee(x):
    """El texto marcado, en bloques de líneas de (palabra, serif, grande, callada)."""
    B, s, g, c = [[[]]], False, False, False
    for q in re.findall(r"[/|]|[^\s/|]+", x):
        if q == "/":
            B[-1].append([])
            continue
        if q == "|":
            B.append([[]])
            continue
        a, z = re.match(r"([¿¡(]*[_*~]*)", q)[0], re.search(r"[_*~]*[.,?!)…]*$", q)[0]  # la marca puede ir antes o después del signo: _tokens_? y _tokens?_
        solo = lambda r: re.sub(r"[_*~]", "", r)
        s, g, c = s or "_" in a, g or "*" in a, c or "~" in a
        B[-1][-1].append((re.sub(r"[.,;:]+$", "", solo(a) + q[len(a):len(q) - len(z)] + solo(z)), s, g, c))  # sin puntos ni comas al final
        s, g, c = s and "_" not in z, g and "*" not in z, c and "~" not in z
    return [[l for l in b if l] for b in B if any(b)]


class Letra:
    def __init__(self, v, tramo):
        self.casa = dict(pos=(.5, .575), alinea="escalera", tam=TAM, tinta=(253, 251, 247), apaga=1.0, entra="corte", sombra=.30)
        self.casa.update(getattr(v, "estilo_letra", {}))
        self.v, self.tr, self.B, self.T, self.hasta, self.tapa = v, tramo, {}, None, -1, set()
        q = getattr(tramo, "titulo", None)
        if q:  # la primera frase, entera y grande desde el primer fotograma; cada palabra se enciende al decirse
            class Todo:
                ini, fin, k = tramo.ini, tramo.fin, dict(letra=q["letra"], queda=q.get("queda", .25), espera=1)
            a, z, L = self.bloques(Todo, tramo.palabras)[0]
            self.hasta = q.get("hasta", min(z, tramo.fin))  # `hasta`: en qué segundo se va el título, si no es cuando acaba de decirse
            self.tapa = tapadas([x[0] for b in lee(q["letra"]) for l in b for x in l if not x[3]], tramo.palabras, self.hasta - .03)  # lo que ya se lee en el título
            if q.get("dicho", True) is False:  # el título no es lo que está diciendo («usar ChatGPT es perder el tiempo», como el reel que ya funcionó): lo que dice se subtitula entero debajo
                self.tapa = set()
            self.T = L, {**self.casa, "tam": 100, "alinea": "escalera", "pos": (.45, .585), "sombra": .30, "escalon": .17, "espera": 1.0, "escala": (1.6, 1), **q}
        if COMPLETA:
            return self.todas()
        for p in tramo.planos:
            ws = [w for w in tramo.palabras if p.rodado[0] - .13 <= w["t"] < p.rodado[1] - .13]
            self.B[id(p)] = self.bloques(p, ws)

    # ── cada palabra dicha, escrita ─────────────────────────────────────
    def todas(self):
        W, P, de = self.tr.palabras, self.tr.planos, {}
        for j, w in enumerate(W):  # cada palabra, a su plano: el último que ha empezado cuando se dice
            if self.tr.nombre != "cuerpo" and w["t"] >= self.tr.fin - .15:  # la primera del cuerpo, que se cuela al final del hook: ya sale allí
                self.tapa.add(j)
                continue
            k = max((k for k, p in enumerate(P) if p.rodado[0] - .13 <= w["t"]), default=0)
            de.setdefault(k, []).append(j)
        for k, p in enumerate(P):
            self.B[id(p)] = self.reparte(p, de.get(k, []))
        for p in P:  # lo que empieza cuando el título se está yendo espera a que se vaya
            self.B[id(p)] = [(self.hasta if self.hasta - .2 < a < self.hasta and z - self.hasta >= PARPADEO else a, z, L) for a, z, L in self.B[id(p)]]
            if self.T and self.T[1].get("logos") and p.clase == "escena":  # bajo los logos y la promesa, lo que dice va en una sola línea
                self.B[id(p)] = [(a, z, [[w for l in L for w in l]] if a < self.hasta - .01 else L) for a, z, L in self.B[id(p)]]
        for p, q in zip(P, P[1:]):  # lo que se dice justo antes de un corte no se lee: pasa al plano siguiente
            A, Z = self.B[id(p)], self.B[id(q)]
            if A and p.fin - A[-1][0] < PARPADEO:
                a, z, L = A[-1]
                n = sum(map(len, L))
                hueco = (Z[0][0] if Z else q.fin) - q.ini
                if hueco >= PARPADEO:
                    Z.insert(0, (q.ini, min(q.ini + hueco, q.ini + .9), L))
                elif n + sum(map(len, Z[0][2])) <= JUNTAS:
                    Z[0] = (q.ini, Z[0][1], self.pega(L, Z[0][2]))
                elif len(A) > 1 and n + sum(map(len, A[-2][2])) <= JUNTAS:
                    A[-2:] = [(A[-2][0], p.fin, self.pega(A[-2][2], L))]
                    continue
                elif Z[0][1] - q.ini > 2.2 * PARPADEO:
                    Z[0] = (q.ini + PARPADEO, *Z[0][1:])
                    Z.insert(0, (q.ini, q.ini + PARPADEO - .01, L))
                else:
                    continue
                A.pop()
                if A:
                    A[-1] = (A[-1][0], p.fin, A[-1][2])

    def reparte(self, p, js):
        """Los bloques de un plano: los del guion, tal como están escritos, y entre ellos lo demás que se dice."""
        W, x = self.tr.palabras, p.k.get("letra")
        dentro = lee(getattr(self.v, "escrito", {}).get(getattr(p, "k", {}).get("usa") or getattr(p, "nombre", None), ""))
        ws = [W[j] for j in js]
        fuera = {js[j] for j in tapadas([y[0] for b in dentro for l in b for y in l], ws)} if dentro else set()
        B = lee(x) if x else []
        T = [(*q, b, l) for b, bl in enumerate(B) for l, li in enumerate(bl) for q in li]
        S, antes = [], (-1, 0)  # la frase entera en orden: (palabra, se ve en el guion, bloque, línea)
        for i, q in casa(T, ws):
            q = [js[j] for j in q]
            if i is not None and (not q or all(j in self.tapa | fuera for j in q)):
                continue  # ya se lee en el título o dentro de la escena (o no se dice)
            if i is None and q[0] in self.tapa | fuera:
                continue
            a, z = W[q[0]]["t"], W[q[-1]]["f"]
            if i is None:
                S.append((Palabra(llana(W[q[0]]["p"]), False, False, a, z, q), False, *antes))
            else:
                tx, s, g, c, b, l = T[i]
                antes = b, l
                S.append((Palabra((llana(tx) if c else tx).replace("+", " "), s and not c, g and not c, a, z, q), not c, b, l))
        # un bloque del guion que cabe entero se queda como está, con lo callado dentro; si no cabe, lo callado sale aparte, antes o después
        O, k = [], 0
        while k < len(S):
            n = k
            while n < len(S) and S[n][2] == S[k][2] and S[k][2] >= 0:
                n += 1
            n = max(n, k + 1)
            G = S[k:n]
            if any(g[1] for g in G) and len(G) <= TOPE and all(b[0].t - a[0].f < .5 for a, b in zip(G, G[1:])):
                O.append(("fijo", G))
            else:
                for g in G:
                    t = "fijo" if g[1] else "suelto"
                    if O and O[-1][0] == t and O[-1][1][-1] in G and (t == "suelto" or len(O[-1][1]) < TOPE):
                        O[-1][1].append(g)
                    else:
                        O.append((t, [g]))
            k = n
        U = []  # lo suelto seguido, aunque venga de dos bloques, se reparte junto
        for t, G in O:
            if t == "suelto" and U and U[-1][0] == "suelto":
                U[-1][1].extend(G)
            else:
                U.append((t, list(G)))
        R = []
        for i, (t, G) in enumerate(U):
            if t == "fijo":
                L = []
                for g in G:
                    if L and L[-1][0] == g[3]:
                        L[-1][1].append(g[0])
                    else:
                        L.append((g[3], [g[0]]))
                R.append([l for _, l in L])
            else:
                sig = U[i + 1][1][0][0].t if i + 1 < len(U) else p.fin
                R += [[q] for q in self.trocea([g[0] for g in G], sig)]
        return self.ritmo(p, R)

    @staticmethod
    def trocea(q, sig):
        """Una fila de palabras en trozos de una a tres que se leen bien: sin acabar en «de» o «la», sin saltarse una pausa ni una coma, y sin parpadeos."""
        n, mejor = len(q), {0: (0.0, None)}
        for z in range(1, n + 1):
            o = []
            for a in range(max(0, z - TOPE), z):
                b = q[a:z]
                k = (0, 1.6, .5, 0)[len(b)] + 9 * max(0, sum(len(w.texto) for w in b) + len(b) - 1 - CABEN)
                k += 2.5 * (limpia(b[-1].texto) in FLOJAS) + 6 * (((q[z].t if z < n else sig) - b[0].t) < PARPADEO)
                k += sum(5 * (y.t - x.f > .25) + 2 * (x.texto[-1:] in "?!") for x, y in zip(b, b[1:]))
                o.append((mejor[a][0] + k, a))
            mejor[z] = min(o)
        R, z = [], n
        while z:
            a = mejor[z][1]
            R.insert(0, q[a:z])
            z = a
        return R

    @staticmethod
    def pega(L, M):
        """Dos bloques en uno. En la misma línea si caben, y si no, uno debajo del otro."""
        junto = L[-1] + M[0]
        if not any(w.grande for w in junto) and sum(len(w.texto) + 1 for w in junto) <= CABEN:
            return L[:-1] + [junto] + M[1:]
        return L + M

    def ritmo(self, p, o):
        for L in o:
            q = [w for l in L for w in l]
            for w, z in zip(q[-2::-1], q[:0:-1]):  # «la» espera a su palabra, si viene enseguida
                if limpia(w.texto) in FLOJAS and z.t - w.t < .35:  # `z.t` ya lleva lo que espera ella
                    w.t = z.t
        ini = lambda L: min(w.t for l in L for w in l)
        cuenta = lambda L: sum(map(len, L))
        k = 0
        while k < len(o) - 1:  # nada dura menos de lo que se tarda en leerlo: se junta con lo de al lado
            if ini(o[k + 1]) - ini(o[k]) < PARPADEO:
                if cuenta(o[k]) + cuenta(o[k + 1]) <= JUNTAS:
                    o[k:k + 2] = [self.pega(o[k], o[k + 1])]
                    k = max(0, k - 1)
                    continue
                if k and cuenta(o[k - 1]) + cuenta(o[k]) <= JUNTAS:
                    o[k - 1:k + 1] = [self.pega(o[k - 1], o[k])]
                    k = max(0, k - 1)
                    continue
            k += 1
        R, a = [], None
        for k, L in enumerate(o):
            a = max(ini(L), a or 0)
            sig = max(ini(o[k + 1]), a + PARPADEO) if k + 1 < len(o) else p.fin  # y si no se puede juntar, el siguiente espera un pelo
            R.append((a, min(sig - .01 if k + 1 < len(o) else sig, max(w.f for l in L for w in l) + p.k.get("queda", .9)), L))
            a = sig
        return R

    def gorda(self):
        """La promesa en mayúsculas gruesas y centrada bajo los logos, como en los reels publicados (`rotulo=[(texto, tamaño)…]` en el título; entre asteriscos, en amarillo): [(texto, tamaño, dónde se apoya)…]."""
        o, y = [], TITULO_LOGOS - 8
        for t, n in self.T[1]["rotulo"]:
            y += round(n * (.74 if not o else 1.04))
            o.append((t, n, y))
        return o

    def titular(self, im, t):
        import rotulo
        return rotulo.pinta(im, dict(escena=(self.gorda(), None), crece=self.T[1].get("crece", 99)), "escena", t)

    def bajo_titulo(self, p, gira):
        """El sitio de lo que se dice mientras está el título: justo debajo o, si no cabe por encima de los botones, justo encima."""
        if self.T[1].get("rotulo") and p.clase == "escena":
            return dict(pos=(.5, (self.gorda()[-1][2] + 92) / H), tam=52, alinea="centro", escala=(1.2, 1))
        o = self.monta(self.T[0], self.del_titulo(p, gira))
        y0, y1 = min(y - .78 * t for _, _, y, t, _ in o), max(y for _, _, y, _, _ in o)
        x = (min(x for _, x, _, _, _ in o) + max(x + sello(w.texto, w.serif, t, j)[1] for w, x, _, t, j in o)) / 2
        if self.T[1].get("logos") and p.clase == "escena":
            return dict(pos=(x / W, (y1 + 124) / H), tam=52, alinea="centro", escala=(1.2, 1))
        if self.T[1].get("antes") == "encima":  # «¿qué pasa cuando», antes de «le pides a Claude»: se lee de arriba abajo
            return dict(pos=(x / W, (y0 - 52) / H), tam=54, alinea="centro")
        return dict(pos=(x / W, (y1 + 104) / H if y1 + 104 < .765 * H else (y0 - 40) / H), tam=52, alinea="centro")

    def sitio(self, p):
        """Con logos en el título, el sitio que le queda a la escena: (dónde empieza y acaba lo importante de ella, `figura` en el título, y a qué altura tiene que empezar). None si no lleva."""
        if not self.T or p.clase != "escena" or p.ini >= self.hasta or not self.T[1].get("logos"):
            return None
        y1 = self.gorda()[-1][2] - 24 if self.T[1].get("rotulo") else max(y for _, _, y, _, _ in self.monta(self.T[0], self.del_titulo(p, False)))
        dice = any(a < self.hasta - .01 for a, _, _ in self.B.get(id(p), ()))
        return *self.T[1].get("figura", (.3, .9)), (y1 + (160 if dice else 48)) / H, self.T[1].get("limpio", False)

    def del_titulo(self, p, gira):
        L, k = self.T
        if p.clase == "persona":
            return k
        if k.get("logos"):  # los logos cuelgan arriba y la promesa va justo debajo, siempre a la misma altura
            k = {**k, "pos": (.5, .27), "tam": min(k["tam"], 94)}
            y0 = min(y - .74 * t for _, _, y, t, _ in self.monta(L, k))
            return {**k, "pos": (.5, .27 + (TITULO_LOGOS - y0) / H)}
        q = p.k.get("titulo", (.5, .235))
        k = {**k, "pos": q[:2], "tam": q[2] if len(q) > 2 else k["tam"]}
        return {**k, "pos": (1 - k["pos"][0], k["pos"][1])} if gira else k

    # ── como antes: el título, y todo si COMPLETA es False ──────────────
    def bloques(self, p, ws):
        x = p.k.get("letra")
        if x is False or not ws:
            return []
        if x is None:
            return self.solo(p, ws)
        B = lee(x)
        T = [q for b in B for l in b for q in l]
        a, b = [], []  # las fichas del texto y las de la voz, normalizadas
        for i, q in enumerate(T):
            for c in q[0].split("+"):
                a.append((limpia(c), i))
        b = [limpia(w["p"]) for w in ws]
        t = [None] * len(T)
        fin = [None] * len(T)
        for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, [q for q, _ in a], b, autojunk=False).get_opcodes():
            if i1 == i0:
                continue
            for k in range(i0, i1):
                i = a[k][1]
                if j1 > j0:
                    j = j0 + min(j1 - j0 - 1, int((k - i0) * (j1 - j0) / (i1 - i0)))
                    if tag == "replace" and (i1 - i0) > (j1 - j0):  # más palabras escritas que oídas: se reparten el tiempo
                        u = (k - i0) / (i1 - i0)
                        s = ws[j0]["t"] + u * (ws[j1 - 1]["f"] - ws[j0]["t"])
                    else:
                        s = ws[j]["t"]
                    t[i] = s if t[i] is None else t[i]
                    fin[i] = ws[j]["f"]
        for i in range(len(T)):
            if t[i] is None:
                t[i] = fin[i - 1] if i and fin[i - 1] else ws[0]["t"]
                fin[i] = t[i] + .2
        o, i = [], 0
        for bl in B:
            L = []
            for l in bl:
                q = []
                for tx, s, g, c in l:
                    if not c:
                        q.append(Palabra(tx.replace("+", " ") if "+" in tx else tx, s, g, t[i], fin[i]))
                    i += 1
                if q:
                    L.append(q)
            if L:
                o.append(L)
        return self.tiempos(p, o)

    def solo(self, p, ws):
        o, b = [], []
        for w in ws:
            if b and (len(b) == 3 or w["t"] - b[-1]["f"] > .22 or b[-1]["p"][-1:] in ".,?!:" or w["f"] - b[0]["t"] > .95 or sum(len(q["p"]) for q in b) + len(w["p"]) > 17):
                o.append(b)
                b = []
            b.append(w)
        o.append(b)
        return self.tiempos(p, [[[Palabra(w["p"].strip(".,¿?¡!:;"), False, False, w["t"], w["f"]) for w in b]] for b in o])

    @staticmethod
    def raciona(o, tope):
        """Ningún bloque pasa de `tope` palabras: lo que no cabe abre bloque nuevo, sin partir una línea si cabe entera."""
        R = []
        for L in o:
            b, n = [], 0
            for l in (l[i:i + tope] for l in L for i in range(0, len(l), tope)):
                if b and n + len(l) > tope:
                    R.append(b)
                    b, n = [], 0
                b.append(l)
                n += len(l)
            R.append(b)
        return R

    def tiempos(self, p, o):
        if "espera" not in p.k:
            o = self.raciona(o, TOPE)
        elif (n := sum(len(l) for l in o[0])) > TOPE_TITULO:
            raise SystemExit(f"título de {n} palabras, el tope es {TOPE_TITULO}: " + " ".join(w.texto for l in o[0] for w in l))
        if "espera" not in p.k:
            for L in o:
                q = [w for l in L for w in l]
                for w, z in zip(q[-2::-1], q[:0:-1]):
                    if limpia(w.texto) in FLOJAS or (limpia(w.texto) in TIBIAS and z.t - w.t < .9):
                        w.t = max(w.t, z.t)
            o = [L for L in o if any(limpia(w.texto) not in FLOJAS for l in L for w in l)]  # un bloque que solo tiene palabras flojas no se escribe
        R = []
        for k, L in enumerate(o):
            a = min(w.t for l in L for w in l)
            z = max(w.f for l in L for w in l)
            sig = min(w.t for l in o[k + 1] for w in l) - .01 if k + 1 < len(o) else p.fin
            R.append((a, min(sig, z + p.k.get("queda", .9)), L))
        k = 0
        while "espera" not in p.k and k < len(R) - 1:  # lo que duraría un parpadeo no da tiempo a leerse: se junta con lo siguiente si cabe y, si no, no se escribe
            a, z, L = R[k]
            if z - a < PARPADEO:
                b, y, M = R[k + 1]
                if sum(len(l) for l in L + M) <= TOPE:
                    R[k + 1] = (a, y, L + M)
                R.pop(k)
            else:
                k += 1
        while "espera" not in p.k and R and R[-1][1] - R[-1][0] < PARPADEO:  # lo mismo con lo último antes de un corte
            R.pop()
        return R

    def monta(self, L, k):
        """Dónde cae cada palabra del bloque, encogido si hace falta para que quepa en la zona segura (a la derecha, los botones de Instagram)."""
        while True:
            o, x0, x1 = self.coloca(L, k)
            if x1 - x0 <= 1.0 or k["tam"] < 34:
                return o
            k = {**k, "tam": k["tam"] * max(.8, min(.98, 1 / (x1 - x0)))}

    def coloca(self, L, k):
        F, o = [], []
        for l in L:
            x, f = 0.0, []
            alto = max(k["tam"] * crece(w, k) for w in l)
            for w in l:
                tam = round(k["tam"] * crece(w, k) * (SERIF_K if w.serif else 1))
                junta = -.03 if w.serif else 0.0
                _, av, _, _ = sello(w.texto, w.serif, tam, junta)
                f.append((w, x, tam, junta))
                x += av + tam * (.20 if w.serif else .26)
            F.append((f, x - tam * (.20 if w.serif else .26), alto))
        y, ys = 0.0, []
        for i, (l, _, _) in enumerate(F):  # la primera línea manda: su base no se mueve nunca, las demás cuelgan de ella, apretadas pero sin tocarse
            if i:
                sube = max(tam * (.74 if re.search(r"[A-ZÁÉÍÓÚÑ0-9bdfhkltáéíóúñ¡!?]", w.texto) else .53) for w, _, tam, _ in l)
                baja = max(tam * (.22 if re.search(r"[gjpqyç¿¡,]" + ("|f" if w.serif else ""), w.texto) else 0) for w, _, tam, _ in F[i - 1][0])
                y += sube + baja + .13 * k["tam"]
            ys.append(y)
        cx, cy = k["pos"][0] * W, k["pos"][1] * H
        tot, x = ys[-1], 0.0
        xs = []
        for i, (f, a, _) in enumerate(F):  # la escalera: cada línea entra un 39 % del ancho de la de arriba
            if k["alinea"] == "escalera" and i:
                x += min(.39 * F[i - 1][1], k.get("escalon", .32) * W / max(1, len(F) - 1))
            xs.append(x)
        if k["alinea"] == "centro":
            xs = [-a / 2 for _, a, _ in F]
        elif k["alinea"] == "izq":
            xs = [0.0] * len(F)
        d = min(xs), max(q + a for q, (_, a, _) in zip(xs, F))
        izq, der = 64, 900 if cy + tot > 880 else 1016
        ox = cx - (d[0] + d[1]) / 2 if k["alinea"] != "izq" else cx
        ox = max(min(ox, der - d[1]), izq - d[0])
        for q, yy, (f, _, _) in zip(xs, ys, F):
            o += [(w, ox + q + dx, cy + yy, tam, junta) for w, dx, tam, junta in f]
        return o, 0.0, (d[1] - d[0]) / (der - izq)

    def pinta(self, im, t, p, gira=False, sitios=None):
        """`gira`: lo de debajo va en espejo; la letra se lee al derecho, pero se va con su hueco al otro lado."""
        if sitios is not None:  # una versión de multiplicar: cada bloque ya trae su sitio (`edits/reparto.py`, `sitios`)
            for a, z, L, k in sitios:
                if t < z if a is None else a - .01 <= t < z:
                    im = self.titular(im, t) if a is None and self.T[1].get("rotulo") and p.clase == "escena" else self.bloque(im, t, L, k)
            return im
        lado = lambda k: {**k, "pos": (1 - k["pos"][0], k["pos"][1])} if gira else k
        if t < self.hasta:  # el título: bajo la cara cuando está la persona, arriba y sin pisar nada cuando hay escena (`titulo=(x, y[, tamaño])` en el plano para moverlo)
            if self.T[1].get("rotulo") and p.clase == "escena":
                im = self.titular(im, t)
            else:
                im = self.bloque(im, t, self.T[0], self.del_titulo(p, gira))
            if not COMPLETA:
                return im
        for a, z, L in self.B.get(id(p), ()):
            if a - .01 <= t < z:
                k = lado({**self.casa, **{q: p.k[q] for q in self.casa if q in p.k}})
                im = self.bloque(im, t, L, {**k, **self.bajo_titulo(p, gira)} if a < self.hasta - .01 else k)
        return im

    def bloque(self, im, t, L, k):
        """Escribe un bloque. Solo toca la caja de lo que está escrito (y lo que mancha su sombra)."""
        dichas, o = [w for l in L for w in l if w.t - .01 <= t], []
        for w, x, y, tam, junta in self.monta(L, k):
            u = (t - (w.t - .01)) * FPS
            if u < 0 and "espera" not in k:
                continue
            op, dy = 1.0, 0.0
            if "espera" in k:  # ya está escrita, a media luz, y se enciende al decirse
                op = k["espera"] + (1 - k["espera"]) * min(1, max(0, (u + 1) / 3))
            elif k["entra"] == "fundido":
                e = min(1, (u + 1) / 4)
                op, dy = e, (1 - e) * 7
            if k["apaga"] < 1 and dichas and w is not dichas[-1]:
                s = next((q.t for q in dichas if q.t > w.t), t)
                op *= 1 - (1 - k["apaga"]) * min(1, max(0, (t - s) * FPS / 5))
            al, _, mx, base = sello(w.texto, w.serif, tam, junta)
            if crece(w) > 1 and "espera" not in k and 0 <= u < ENTRA:  # la que importa entra creciendo, con una frenada suave
                e = 1 - (1 - (u + 1) / (ENTRA + 1)) ** 3
                op *= min(1, (u + 1) / 3)
                z = 1 - (1 - e) * CRECE
                an, cx = al.shape[1], al.shape[1] / 2
                al = cv2.warpAffine(al, np.float32([[z, 0, cx * (1 - z)], [0, z, (base - .3 * tam) * (1 - z)]]), (an, al.shape[0]), flags=cv2.INTER_LINEAR)
            o.append((al, op, int(round(x - mx)), int(round(y - base + dy)), round(y), tam / (SERIF_K if w.serif else 1)))
        if not o:
            return im
        m = 260 if k["sombra"] else 0
        # la caja, la del bloque entero aunque falten palabras por decirse: la mancha de detrás se calcula con todas y, si no, se cortaría recta
        todo = [(x - sello(w.texto, w.serif, tam, junta)[2], y - sello(w.texto, w.serif, tam, junta)[3], *sello(w.texto, w.serif, tam, junta)[0].shape[1::-1]) for w, x, y, tam, junta in self.monta(L, k)] + [(a[2], a[3], *a[0].shape[1::-1]) for a in o]
        X0, Y0 = max(0, int(min(a[0] for a in todo)) - m), max(0, int(min(a[1] for a in todo)) - m)
        X1, Y1 = min(W, int(max(a[0] + a[2] for a in todo)) + m + 1), min(H, int(max(a[1] + a[3] for a in todo)) + m + 1)
        if X1 <= X0 or Y1 <= Y0:
            return im
        im = im.copy() if not im.flags.writeable else im
        q = im[Y0:Y1, X0:X1].astype(np.float32)
        tinta, limpias = np.array(k["tinta"][::-1], np.float32), []
        if k["sombra"]:  # sobre algo claro (papel, piedra, una pantalla) el fondo baja un poco, muy difuminado, hasta que el blanco se lee; sobre lo oscuro no hace nada
            C = [(x - sello(w.texto, w.serif, tam, junta)[2], y - .8 * tam, sello(w.texto, w.serif, tam, junta)[0].shape[1], tam) for w, x, y, tam, junta in self.monta(L, k)]
            a, b = max(X0, int(min(c[0] for c in C))), max(Y0, int(min(c[1] for c in C)))
            d, e = min(X1, int(max(c[0] + c[2] for c in C))), min(Y1, int(max(c[1] + c[3] for c in C)))
            if d > a and e > b:
                luz = float(np.percentile(cv2.transform(q[b - Y0:e - Y0:4, a - X0:d - X0:4], np.float32([[.114, .587, .299]])), 75)) / 255
                baja = min(.55, max(0, 1 - CLARO / max(luz, .01)))
                if baja > .02:
                    s = np.zeros(((Y1 - Y0 + 7) // 8, (X1 - X0 + 7) // 8), np.float32)
                    cv2.ellipse(s, ((a + d) // 2 // 8 - X0 // 8, (b + e) // 2 // 8 - Y0 // 8), (max(4, (d - a + 60) // 16), max(4, (e - b + 50) // 16)), 0, 0, 360, 1, -1)
                    s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 7), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_CUBIC)
                    q *= (1 - baja * np.clip(s, 0, 1))[..., None]
        for linea in sorted({a[4] for a in o}, reverse=True):  # de abajo arriba: la sombra de cada línea ensucia la parte alta de la de debajo, y eso es parte de la firma
            tapa, S = np.zeros((Y1 - Y0, X1 - X0), np.float32), 0
            for al, op, x0, y0, l, s in o:
                if l != linea:
                    continue
                h, an = al.shape
                S = max(S, s)
                xa, ya, xb, yb = max(X0, x0), max(Y0, y0), min(X1, x0 + an), min(Y1, y0 + h)
                if xb > xa and yb > ya:
                    z = tapa[ya - Y0:yb - Y0, xa - X0:xb - X0]
                    np.maximum(z, al[ya - y0:yb - y0, xa - x0:xb - x0] * op, out=z)
            if k["sombra"]:  # abajo y a la derecha, como una luz de lámpara; arriba y a la izquierda, nada
                r = max(1, round(.14 * S))
                b = cv2.GaussianBlur(cv2.dilate(tapa, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (0, 0), .09 * S)
                d = np.float32([[1, 0, .26 * S], [0, 1, .26 * S]])
                q *= (1 - k["sombra"] * cv2.warpAffine(b, d, (b.shape[1], b.shape[0])))[..., None]
            limpias.append(tapa)  # todas las líneas igual de blancas: primero las sombras y encima la tinta
        for tapa in limpias:
            q = q * (1 - tapa[..., None]) + tinta * tapa[..., None]
        im[Y0:Y1, X0:X1] = q
        return im
