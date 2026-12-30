"""Los tramos de voz de un bruto, sacados SOLO de la onda (motor de cero, 17-12-2026).

el editor: «yo podría cortar el vídeo sin escucharlo, solo viéndolo. Si la línea de voz va todo seguido es que no me he equivocado; si me
equivoco, me paro y vuelvo, y se ve un poco de silencio». Un tramo va de silencio a silencio. Nada de aquí mira la transcripción.

El umbral sale de cada bruto (su silencio y su voz), así que no hay números por persona ni por micro. Los dos únicos números fijos son
del habla: OCLUSION (dentro de una palabra, una «p», «t» o «k» calla la boca unas centésimas: eso no es una pausa) y VOZ_MIN (un golpe
más corto que una sílaba no es voz). AIRE es el que deja el editor cuando corta a mano (medido en tres copias suyas: 0,02-0,03 s antes de la
voz y 0,01-0,06 s después).

    python3 onda.py <bruto>            los tramos, en segundos del bruto
"""
import os, subprocess, sys
import numpy as np
from plantilla import PLANO_MIN   # 0,41 s: el editor, 10-12-2026, «plano de 0,4 s, únelo»

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SR = 16000
PASO, VENTANA = 0.01, 0.02
OCLUSION = 0.15
VOZ_MIN = 0.08
ALTURA = 0.35              # a qué altura entre el silencio y la voz del bruto empieza a contar como voz
ALTURA_VOZ = 0.65          # un golpe, una respiración o la ropa pasan de ALTURA pero no llegan aquí (medido: ruido hasta 0,62; voz desde 0,75)
AIRE = (0.03, 0.05)        # antes y después de la voz
ISLA = (0.35, 0.90)        # una palabra suelta entre dos silencios cortos, dentro de un tramo (más corto que eso es ruido o media palabra)
FONDO = 0.12               # un valle que baja hasta aquí (entre el silencio y la voz) es silencio, no el paso de una palabra a otra
PISA = 0.06                # lo que un borde puede entrar en la voz sin que se oiga (el editor, en sus copias a mano, hasta 0,04)
ALIENTO = 0.15             # más que esto entre el borde de un tramo y la voz plena no es una consonante: es respirar (el editor, 21-12-2026)
SUAVE = 0.18               # lo que se deja antes y después de la voz plena para la «s», la «f» o la «p» flojas de un principio o un final
GOLPE = 0.07               # lo que calla la voz entre un arranque en falso y la frase buena
CALLADO = 0.60             # más silencio que esto dentro de un plano, a la vista, es un fallo del corte
PLANO_LARGO = PLANO_MIN + 0.05   # a lo que se abre, hacia el silencio, un plano que se queda corto
PAUSA = 0.30               # el editor deja dentro del plano las pausas de hasta 0,3 s y quita las más largas (sus tres copias a mano)


def audio(bruto, desde=0.0, dura=None):
    """El audio del bruto en 16 kHz mono, con los sellos de tiempo del fichero (los segundos son los que usa Edits)."""
    import plantilla as P
    o = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{desde:.3f}"] if desde else []) + (["-t", f"{dura:.3f}"] if dura else [])
    o += ["-i", bruto, "-vn"] + ([] if desde else ["-af", P.AUDIO_POR_SELLOS]) + ["-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(o, capture_output=True, check=True).stdout, np.int16).astype(float) / 32768


def energia(x):
    """Energía en dB cada 10 ms (PURA)."""
    h, n = int(PASO * SR), int(VENTANA * SR); k = max(0, (len(x) - n) // h + 1)
    c = np.concatenate([[0.0], np.cumsum(x ** 2)]); i = np.arange(k) * h
    return 10 * np.log10((c[i + n] - c[i]) / n + 1e-12)


def umbral(e):
    """(silencio, voz, umbral) del propio bruto (PURA)."""
    s, v = float(np.percentile(e, 10)), float(np.percentile(e, 90))
    return s, v, s + (v - s) * ALTURA


def tramos(e, u, ruidos=False):
    """[(desde, hasta)] de voz seguida, de silencio a silencio, en segundos. Con ruidos=True, los que suenan y no son voz (PURA)."""
    on = np.concatenate([[0], (e > u).astype(int), [0]]); d = np.diff(on)
    out = []
    for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        if out and (a - out[-1][1]) * PASO < OCLUSION: out[-1][1] = b
        else: out.append([a, b])
    # la ventana que empieza en b-1 llega hasta VENTANA más allá
    s, v, _ = umbral(e)
    def voz(a, b): return sonoro(e, u, a, b) >= VOZ_MIN and np.percentile(e[a:b], 80) >= s + (v - s) * ALTURA_VOZ
    L = [(a, b) for a, b in out if voz(a, b) != ruidos]
    if not ruidos: alto = s + (v - s) * ALTURA_VOZ; L = [sin_aliento(e, x, y, alto) for a, b in L for x, y in por_pausas(e, a, b, alto)]
    return [(round(float(a * PASO), 3), round(float((b - 1) * PASO + VENTANA), 3)) for a, b in L]


def plena(e, a, b, alto):
    """(primera, última) ventana de voz plena entre a y b: la que pasa de `alto` y no es un chasquido suelto; None si no hay (PURA)."""
    on = e[a:b] >= alto; k = [i for i in range(len(on)) if on[i] and on[max(0, i - 4):i + 5].sum() >= 4]
    return (a + k[0], a + k[-1]) if k else None


def por_pausas(e, a, b, alto):
    """El tramo partido donde coge aire a mitad (PURA): esa bocanada pasa del umbral y tapaba la pausa. Solo si calla más de PAUSA después de
    contar lo que se deja a cada lado, y si las dos partes tienen voz para un plano."""
    k = np.where(e[a:b] >= alto)[0]; L = [a]
    for x, y in zip(k, k[1:]):
        if (y - x) * PASO > PAUSA + ALIENTO and a + x - L[-1] >= PLANO_MIN / PASO and b - a - y >= PLANO_MIN / PASO: L.append(a + int(x + y) // 2)
    return list(zip(L, L[1:] + [b]))


def sin_aliento(e, a, b, alto):
    """(a, b) sin la bocanada de aire de antes de hablar ni el soplido de después (PURA). el editor, 21-12-2026, tres notas en dos vídeos: «está en
    silencio, no empieza justo cuando empieza a hablar». Con el micro de cerca el aire pasa del umbral y, pegado a la frase, contaba como
    voz: el plano entraba hasta 0,8 s antes. La entrada va al punto más bajo que haya cerca de la voz plena (entre el aire y la voz la boca se
    cierra un momento), sin quitar la consonante floja (SUAVE)."""
    p = plena(e, a, b, alto)
    if not p: return a, b
    n, m = int(round(SUAVE / PASO)), int(round(ALIENTO / PASO)); x, y = a, b
    if p[0] - a > m: i = max(a, p[0] - n); z = e[i:p[0]]; x = i + int(len(z) - 1 - np.argmin(z[::-1]))
    if b - 1 - p[1] > m: y = min(b, p[1] + 1 + n)   # al final no se busca el punto bajo: caería antes de la «s» de «créditos»
    return x, y


def sonoro(e, u, a, b):
    """Segundos de voz de verdad entre dos ventanas, sin contar los huecos de dentro (PURA)."""
    return float((e[a:b] > u).sum() * PASO)


def bordes(T, i, dura):
    """(entrada, salida) del corte para el tramo i: la voz con su AIRE, sin pasar de la mitad del silencio de al lado (PURA)."""
    a, b = T[i]
    antes = T[i - 1][1] if i else 0.0
    luego = T[i + 1][0] if i + 1 < len(T) else dura
    return round(max(a - AIRE[0], (a + antes) / 2 if i else 0.0), 3), round(min(b + AIRE[1], (b + luego) / 2 if i + 1 < len(T) else dura), 3)


def vueltas(e, a, b):
    """Dónde vuelve a entrar la voz plena tras callar GOLPE s o más, dentro de un tramo: [(segundo, lo que llevaba sonando)] (PURA). Un plano
    que ENTRA ahí empieza en la palabra, aunque antes solo se respire y no baje al silencio. El segundo es el que deja sin_aire al cortar: si
    lo que vuelve es un chasquido suelto, el de la voz de detrás."""
    s, v, _ = umbral(e); i0 = int(round(a / PASO)); k = np.where(e[i0:int(round(b / PASO))] >= s + (v - s) * ALTURA_VOZ)[0]
    L = [(round(float((i0 + y) * PASO - AIRE[0]), 3), float((x - k[0]) * PASO)) for x, y in zip(k, k[1:]) if (y - x) * PASO >= GOLPE]
    return [(_sin_sobra(e, t, b, s + (v - s) * ALTURA_VOZ)[0], d) for t, d in L]


def golpes(e, a, b, tapa=()):
    """Las vueltas de la voz después de un primer golpe corto, al principio de un tramo: [segundo] (PURA). Son los sitios donde
    puede acabar un arranque en falso («Combínate, pero… lo que hace es»); si lo es o no, lo dice el oído (tramos.falso_arranque).
    En los de `tapa` (tramos.oidos), por largo que sea lo de antes."""
    return [t for t, d in vueltas(e, a, b) if 0.2 <= d and (d <= 1.2 or any(abs(t - h) <= 0.05 for h in tapa))]


def valles(e, a, b, u=None):
    """Los sitios entre a y b donde la voz baja más (entre dos palabras), de más hondo a menos: [(segundo, dB)] (PURA). Es donde se puede
    cortar dentro de un tramo sin partir una palabra."""
    i0, i1 = int(a / PASO), min(int(b / PASO), len(e)); z = np.convolve(e[i0:i1], np.ones(3) / 3, "same"); out = []
    for k in range(8, len(z) - 8):
        izq, der = z[max(0, k - 15):k].max(), z[k + 1:k + 16].max()
        if z[k] == z[max(0, k - 5):k + 6].min() and min(izq, der) - z[k] >= 10:
            if out and out[-1][1] == k - 1: out[-1][1] = k   # fondo plano: el sitio es su mitad
            else: out.append([k, k, float(z[k])])
    out = [(round((i0 + (x + y) / 2) * PASO + VENTANA / 2, 3), d) for x, y, d in out]
    return sorted(out, key=lambda x: x[1])


def hondos(e, a, b):
    """Los valles de un tramo que bajan hasta el silencio, en orden: [segundo] (PURA). Ahí ha parado de hablar un momento: ahí se busca lo dicho dos veces (24-12-2026)."""
    s, v, _ = umbral(e); return sorted(t for t, d in valles(e, a, b) if d <= s + (v - s) * FONDO)


def islas(e, a, b):
    """Los trozos cortos de un tramo que van entre dos silencios: [(desde, hasta)] (PURA). Ahí se esconden los «¿vale?» que la escucha se
    salta al oír la frase entera."""
    L = [a, *hondos(e, a, b), b]
    return [(x, y) for x, y in zip(L, L[1:]) if (x, y) != (a, b) and ISLA[0] <= y - x <= ISLA[1]]


def planos(T, elegidos, dura, recortes=None):
    """Los planos [(desde, hasta, [tramos])] de una lista de tramos en orden de montaje: los seguidos con una pausa corta van en el mismo
    plano; si no, se corta por el silencio. recortes {tramo: (desde, hasta)}: lo que queda de un tramo recortado por dentro (PURA)."""
    out, R = [], recortes or {}
    for i in elegidos:
        a, b = bordes(T, i, dura); r = R.get(i, T[i])
        ini, fin = r[0] > T[i][0], r[1] < T[i][1]
        if ini: a = r[0]
        if fin: b = r[1]
        if out and i == out[-1][2][-1] + 1 and T[i][0] - T[i - 1][1] <= PAUSA and not ini and not (i - 1 in R and R[i - 1][1] < T[i - 1][1]):
            out[-1] = (out[-1][0], b, out[-1][2] + [i])
        else: out.append((a, b, [i]))
    # un plano que no llega a PLANO_MIN es un parpadeo: se abre hacia el silencio de los lados, sin pasar de su mitad ni tocar un recorte
    for k, (a, b, ids) in enumerate(out):
        if b - a >= PLANO_MIN: continue
        i, j = ids[0], ids[-1]; falta = PLANO_LARGO - (b - a)
        izq = 0.0 if i in R and R[i][0] > T[i][0] else max(0.0, a - ((T[i][0] + T[i - 1][1]) / 2 if i else 0.0))
        der = 0.0 if j in R and R[j][1] < T[j][1] else max(0.0, ((T[j][1] + T[j + 1][0]) / 2 if j + 1 < len(T) else dura) - b)
        x = min(izq, max(falta / 2, falta - der)); y = min(der, falta - x)
        out[k] = (round(a - x, 3), round(b + y, 3), ids)
    return out


def partir(a, b, s, T, dura, valles_de=lambda a, b: []):
    """(fin de la primera parte, principio de la segunda) para partir el plano a-b cerca de s, la hora que da la transcripción (que se puede
    ir casi 1 s): el silencio entre dos tramos más cercano y, si ahí no hay ninguno, donde más baja la voz. None si no hay sitio (PURA)."""
    H = [i for i in range(1, len(T)) if T[i - 1][0] >= a - 0.1 and T[i][1] <= b + 0.1 and abs(T[i][0] - s) <= 1.0]
    if H: i = min(H, key=lambda i: abs(T[i][0] - s)); return bordes(T, i - 1, dura)[1], bordes(T, i, dura)[0]
    V = [v for v in valles_de(max(a, s - 0.5), min(b, s + 0.5)) if a + 0.2 < v < b - 0.2]
    return (V[0], V[0]) if V else None


def calla(e, x, lejos=0.15):
    """Cortar en x es cortar en un silencio (PURA): en x ya no hay voz plena y la energía
    baja sin volver a subir, a menos de `lejos` s, hasta quedar bajo el umbral de los tramos (callado). 22-12-2026 (el autor, partida de ChatGPT, 395,02 del IMG_0405): el tramo seguía
    porque se habla sin pausa larga, el valle medido caía en 395,10 y el borde que pide AIRE EN EL CORTE (como mucho 395,05) daba VOZ
    CORTADA: ningún final cumplía las dos. Un borde en la bajada hacia ese hueco no parte ninguna palabra. Con su bruto (umbral -56,2,
    alto -41,2): de 395,00 a 395,05 baja de -41,9 a -57,7 sin volver a subir."""
    s, v, fondo = umbral(e); alto = s + (v - s) * ALTURA_VOZ; k = int(round(x / PASO)); n = int(round(lejos / PASO))   # fondo = el umbral de los tramos
    if not 0 <= k < len(e) or e[k] >= alto: return False
    for paso in (1, -1):   # hacia el hueco, la voz solo baja (3 dB de margen) hasta el silencio
        m = e[k]
        for j in range(k, min(len(e), max(-1, k + paso * (n + 1))), paso):
            if e[j] > m + 3: break
            m = min(m, e[j])
            if e[j] <= fondo: return True
    return False


def parte_voz(x, lado, T, valles_de=lambda a, b: [], calla_en=None, vueltas_de=lambda a, b: []):
    """El tramo (desde, hasta) que parte un plano que «entra» o «sale» en x, o None si ahí se puede cortar (PURA)."""
    en = next(((u, w) for u, w in T if u + PISA < x < w - PISA), None)
    limpio = not en or any(abs(v - x) <= 0.05 for v in [*valles_de(*en), *(vueltas_de(*en) if lado == "entra" else [])]) or calla_en and calla_en(x)
    return None if limpio else en


def comprobar(P, T, valles_de=lambda a, b: [], calla_en=None, vueltas_de=lambda a, b: []):
    """Lo que el corte montado hace mal, mirando SOLO la onda (PURA). P: los planos del bruto principal en el orden del vídeo, {"a", "b" en
    el bruto, "t" en el vídeo, "bloque"}; T: los tramos de voz; valles_de(a, b): los segundos donde se puede cortar dentro de un tramo;
    vueltas_de(a, b): los segundos donde se puede ENTRAR en él, los mismos con que se quita un arranque en falso (24-12-2026, : el corte
    lo ponía ahí y el pintado lo paraba siempre). Sustituye a las reglas que medían con los segundos de la transcripción, que son los que fallan."""
    mal, visto = [], {}
    for i, p in enumerate(P):
        a, b = p["a"], p["b"]; ant, sig = P[i - 1] if i else None, P[i + 1] if i + 1 < len(P) else None
        suena = [(k, min(b, y) - max(a, x)) for k, (x, y) in enumerate(T) if min(b, y) - max(a, x) > 0.02]
        junto = any(q and abs(x - y) < 0.03 for q, x, y in ((ant, a, ant and ant["b"]), (sig, b, sig and sig["a"])))   # el mismo trozo, partido por un zoom
        if sum(d for _, d in suena) < VOZ_MIN and not junto: mal.append(f"TOMA SIN HABLAR {p['t']:.2f}: en el plano {a:.2f}-{b:.2f} del bruto no hay voz"); continue
        if b - a < PLANO_MIN - 1e-6 and not junto: mal.append(f"PLANO CORTO {p['t']:.2f}: el plano {a:.2f}-{b:.2f} del bruto dura {b - a:.2f} s, entre dos saltos")
        for x, vecino, lado in ((a, ant and ant["b"], "entra"), (b, sig and sig["a"], "sale")):
            if vecino is not None and abs(vecino - x) < 0.03: continue
            if en := parte_voz(x, lado, T, valles_de, calla_en, vueltas_de):
                mal.append(f"VOZ CORTADA {p['t'] + (b - a if lado == 'sale' else 0):.2f}: el plano {lado} en {x:.2f}, en medio de la voz ({en[0]:.2f}-{en[1]:.2f} del bruto)")
        for (k, _), (j, _) in zip(suena, suena[1:]):
            if T[j][0] - T[k][1] > CALLADO: mal.append(f"SILENCIO {p['t'] + T[k][1] - a:.2f}: {T[j][0] - T[k][1]:.2f} s callado dentro del plano")
        for k, d in suena:
            q = visto.setdefault((p["bloque"], k), []); u = (max(a, T[k][0]), min(b, T[k][1]))
            if any(min(u[1], w) - max(u[0], v) > 0.15 for v, w in q): mal.append(f"FRASE REPETIDA {p['t']:.2f}: el trozo {u[0]:.2f}-{u[1]:.2f} del bruto ya ha salido")
            q.append(u)
    return mal


def _aire(e, a, b, alto):
    """(segundos de aire antes de la voz plena, segundos de aire después) del plano a-b del bruto, o None si no hay voz plena (PURA)."""
    k = plena(e, int(round(a / PASO)), min(len(e), int(round(b / PASO))), alto)
    return (k[0] * PASO - a, b - k[1] * PASO) if k else None


TOPE_AIRE = SUAVE + max(AIRE) + 0.04   # más aire que esto entre el borde del plano y la voz plena es AIRE EN EL CORTE (con_aire y sin_aire)


def _junto(P, i, lado, a="a", b="b"):
    """El plano i sigue pegado al de al lado (el mismo trozo, partido por un zoom): ese borde no se mide (PURA)."""
    q = P[i - 1] if lado == "entra" and i else (P[i + 1] if lado == "sale" and i + 1 < len(P) else None)
    return bool(q) and abs((q[b] - P[i][a]) if lado == "entra" else (q[a] - P[i][b])) < 0.03


def _sin_sobra(e, a, b, alto):
    """(entrada, salida) del plano a-b del bruto con el aire que pasa de TOPE_AIRE dejado en SUAVE + AIRE de la voz plena (PURA). El plano corto se abre
    hacia el silencio a propósito (planos): no se toca."""
    r = _aire(e, a, b, alto) if b - a > PLANO_LARGO + 0.03 else None
    if not r: return a, b
    return round(a + r[0] - (SUAVE + AIRE[0]), 3) if r[0] > TOPE_AIRE else a, round(b - r[1] + (SUAVE + AIRE[1]), 3) if r[1] > TOPE_AIRE else b


def con_aire(P, e):
    """Los planos (los de comprobar) que entran antes de que se hable o se van después (PURA). Mide la distancia a la voz plena en la energía,
    sin usar los tramos: si los tramos vuelven a contar el aire como voz, esto lo dice (el editor, 21-12-2026). Avisa solo de lo que sin_aire quitaría: donde no
    hay sitio mejor, lo de después de la voz plena es habla floja (25-12-2026)."""
    s, v, _ = umbral(e); alto = s + (v - s) * ALTURA_VOZ; mal = []
    for p, q in zip(P, sin_aire(P, e, "a", "b")):
        if q["a"] > p["a"]: mal.append(f"AIRE EN EL CORTE {p['t']:.2f}: el plano entra {_aire(e, p['a'], p['b'], alto)[0]:.2f} s antes de que empiece a hablar")
        if q["b"] < p["b"]: mal.append(f"AIRE EN EL CORTE {p['t'] + p['b'] - p['a']:.2f}: el plano se va {_aire(e, p['a'], p['b'], alto)[1]:.2f} s después de acabar de hablar")
    return mal


def sin_aire(P, e, a="in", b="out"):
    """Los planos del corte con el borde que pasa de TOPE_AIRE llevado a SUAVE + AIRE de la voz plena: la MISMA medida que con_aire, para que
    lo que corta el motor no lo pare el pintado (PURA). 22-12-2026 (el autor, partida de ChatGPT): --cortar daba 0 MAL y el
    pintado paraba siempre con «el plano se va 0,31 s después de acabar de hablar». Lo que no es del bruto (negros, el cliente) no se toca ni
    cuenta como vecino, igual que en con_aire, que solo mira los planos del bruto. 25-12-2026: ni parte la voz (la del final de una frase baja y no llega a
    plena: el borde se iba del valle a mitad de una palabra) ni deja el plano más corto de lo que lo abre planos; el pintado paraba por eso y volver a
    cortar daba lo mismo (el autor, IMG_0402 en 245,34 y 319,65 y tres en la t1-005)."""
    s, v, u = umbral(e); alto = s + (v - s) * ALTURA_VOZ; out = [dict(p) for p in P]; T = []
    def vale(x, viejo, lado):
        T[:] = T or tramos(e, u); mide = (T, lambda *q: [t for t, _ in valles(e, *q)], lambda t: calla(e, t), lambda *q: [t for t, _ in vueltas(e, *q)])
        return not parte_voz(x, lado, *mide) or not parte_voz(viejo, lado, T) or bool(parte_voz(viejo, lado, *mide))   # solo se queda en un sitio limpio de dentro de la voz: el aire de fuera sale siempre
    k = [i for i, p in enumerate(out) if not p.get("negro") and not p.get("cliente")]; Q = [out[i] for i in k]
    for j, p in enumerate(Q):
        x, y = _sin_sobra(e, p[a], p[b], alto)
        if x > p[a] and not _junto(Q, j, "entra", a, b) and vale(x := min(x, round(p[b] - PLANO_LARGO, 3)), p[a], "entra"): p[a] = x
        if y < p[b] and not _junto(Q, j, "sale", a, b) and vale(y := max(y, round(p[a] + PLANO_LARGO, 3)), p[b], "sale"): p[b] = y
    return out


def medir(bruto):
    """{"silencio", "voz", "umbral", "dura", "tramos"} de un bruto."""
    x = audio(bruto); e = energia(x); s, v, u = umbral(e)
    return {"silencio": round(s, 1), "voz": round(v, 1), "umbral": round(u, 1), "dura": round(len(x) / SR, 3), "tramos": tramos(e, u)}


if __name__ == "__main__":
    m = medir(sys.argv[1])
    print(f"silencio {m['silencio']} dB · voz {m['voz']} dB · umbral {m['umbral']} dB · {m['dura']:.1f} s · {len(m['tramos'])} tramos")
    for k, (a, b) in enumerate(m["tramos"]): print(f"{k:4d} {a:8.2f} {b:8.2f}  {b - a:5.2f}")
