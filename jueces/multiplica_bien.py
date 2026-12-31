"""¿Está bien multiplicado? Mide los cinco ficheros YA exportados de un vídeo y dice BIEN o MAL, regla a regla.

    python -B jueces/multiplica_bien.py VIDEO [CARPETA]      CARPETA: salida/VIDEO/entrega; vale salida/VIDEO/edits (NUMERO-LETRA.mp4)

Acaba en 1 si hay algún MAL. Solo mira: no cambia nada del vídeo. De `entrega.json` solo lee las canciones de los OTROS vídeos.
Cómo mide, sin fiarse de lo que apuntó el motor:
  la voz       cada frase del fichero se busca en el corte (por su espectro, cada 5 ms). De ahí salen el hook, la velocidad, los fotogramas quitados al principio, los que pierde cada silencio y el tono;
               y también el reloj que dice qué fotograma del guion toca en cada instante, sin mirar la receta
  la imagen    un fotograma de CADA plano, del hook y del cuerpo, contra el bruto de la persona o la escena rodada: si va volteado, cuánto se ha acercado y si va a la vez que la voz
  la letra     la que manda el guion se busca en el fotograma al derecho y del revés
  el color     punto por punto contra el mismo instante de la versión que MIDE velocidad 1,00 (la receta 1, la que no lleva cambio)
  la canción   cada una de las previstas se busca dentro del sonido por su onda; y en los silencios, lo que queda por encima del ruido del corte
Las reglas: RESPUESTA-EDICION-27DIC.md (2, 3, 4 y 6) y `receta_multiplicar.py`, que se importa. El parecido entre parejas sale solo como AVISO: no tiene umbral oficial.
"""
import functools
import itertools
import json
import os
import re
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
sys.dont_write_bytecode = True
CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "motor"))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import audio  # noqa: E402
import equipo  # noqa: E402
import guion  # noqa: E402
import letra  # noqa: E402
import multiplica as Q  # noqa: E402
import persona  # noqa: E402
from scipy import fft  # noqa: E402
from scipy.ndimage import uniform_filter1d  # noqa: E402
from scipy.signal import fftconvolve  # noqa: E402

FPS, LETRAS, SR, PASO = 30, "ABCDE", 16000, 80  # la voz se mira cada 5 ms
AN, AL = 270, 480  # a este tamaño se buscan los planos
REPARTO = CASA / "reparto-canciones.json"  # opcional: las canciones que ya llevan los vídeos de la misma tanda hechos con los otros motores
BOLI = CASA / "entrega-boli.json"  # opcional: el entrega.json de el corte de esa tanda
cv2.setNumThreads(1)


# ── leer ──────────────────────────────────────────────────────────────────────

def ficha(f):
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)
    v, a = (next((s for s in q["streams"] if s["codec_type"] == t), {}) for t in ("video", "audio"))
    return dict(v=v, a=a, f=q["format"], n=int(v.get("nb_frames") or 0), fecha=q["format"].get("tags", {}).get("creation_time") or v.get("tags", {}).get("creation_time"))


def oye(f):
    """El sonido en mono a 16 kHz, y los LUFS y el pico de verdad, medidos ya en AAC."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vn", "-af", f"ebur128=peak=true:framelog=quiet,aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True)
    t = p.stderr.decode(errors="ignore")
    return np.frombuffer(p.stdout, np.float32), float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]), float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", t)[-1])


def onda(f, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def ve(f, ks):
    """Los fotogramas `ks` en YCbCr a 540x960, {k: (Y, Cb, Cr)}, y los trozos en negro. Lo descomprime la tarjeta gráfica (2 s de procesador en vez de 21); si no puede, el procesador."""
    ks, o = sorted(set(ks)), b""
    s = "blackdetect=d=0.03:pic_th=.98:pix_th=.06,select='" + "+".join(f"eq(n,{k})" for k in ks) + "'"
    for antes, pasa in ((["-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld"], "scale_vt=540:960,hwdownload,format=nv12,"), (["-threads", "2"], "scale=540:960:flags=area,")):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *antes, "-i", str(f), "-an", "-vf", f"{pasa}scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,{s}", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True)
        o = p.stdout
        if len(o) == len(ks) * 540 * 960 * 3 // 2:
            break
    else:
        raise SystemExit(f"{f.name}: no se dejan leer sus fotogramas ({len(o) / 777600:.0f} de {len(ks)})")
    o = np.frombuffer(o, np.uint8).reshape(len(ks), -1)
    return {k: (x[:518400].reshape(960, 540), x[518400:648000].reshape(480, 270), x[648000:].reshape(480, 270)) for k, x in zip(ks, o)}, re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", p.stderr.decode(errors="ignore"))


# ── la voz ────────────────────────────────────────────────────────────────────

BANDAS = np.geomspace(150, 6000, 25)


def espectro(x):
    """24 bandas cada 5 ms, en dB, con el suelo a 45 dB de lo más fuerte: la música de fondo casi no cuenta."""
    n = (len(x) - 400) // PASO
    X = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 400)[::PASO][:n] * np.hanning(400), 512)) ** 2
    f = np.fft.rfftfreq(512, 1 / SR)
    B = np.stack([X[:, (f >= a) & (f < b)].mean(1) if ((f >= a) & (f < b)).any() else X[:, np.argmin(abs(f - a))] for a, b in zip(BANDAS, BANDAS[1:])], 1)
    d = 10 * np.log10(B + 1e-12)
    return np.maximum(d, np.percentile(d, 99) - 45).astype(np.float32)


def busca(T, E, de=0, hasta=None):
    """Dónde cae el trozo `T` dentro de `E` (en pasos de 5 ms, con decimales) y cuánto se parece, de 0 a 1."""
    de, hasta = max(0, int(de)), min(len(E), int(hasta if hasta is not None else len(E)))
    E, m = E[de:hasta], len(T)
    if len(E) <= m + 2:
        return None, 0
    T = T - T.mean(0)
    c = fftconvolve(E, T[::-1], "valid", axes=0).sum(1)
    a, b = (np.cumsum(np.r_[np.zeros((1, E.shape[1])), E.astype(np.float64) ** q], 0) for q in (1, 2))
    va = ((b[m:] - b[:-m]) - (a[m:] - a[:-m]) ** 2 / m).sum(1)
    r = c / np.sqrt(np.maximum(va, 1e-6) * (T ** 2).sum() + 1e-9)
    i = int(np.argmax(r))
    d = 0.0
    if 0 < i < len(r) - 1:
        u, w, z = r[i - 1:i + 2]
        d = .5 * (u - z) / (u - 2 * w + z) if u - 2 * w + z < 0 else 0
    return de + i + d, float(r[i])


def estira(E, a, b, vel):
    """El trozo de `a` a `b` (pasos) del original, a esa velocidad."""
    n = int((b - a) / vel)
    x = a + np.arange(n) * vel
    i = np.minimum(x.astype(int), len(E) - 2)
    return E[i] * (1 - (x - i))[:, None] + E[i + 1] * (x - i)[:, None]


def trozos(a, b, largo=160):
    """De una frase (en pasos), los trozos de 0,8 s que se buscan; si es más corta, entera."""
    if b - a <= largo * 1.4:
        return [(a, b)] if b - a >= 50 else []
    n = int(np.ceil((b - a - largo) / 80)) + 1
    return [(x, x + largo) for x in np.linspace(a, b - largo, n)]


def escucha(x, H, B, frases):
    """Lo que le han hecho a la voz. `H`: el espectro de los cinco arranques. `B`: el del cuerpo. `frases`: sus trozos hablados, en segundos del cuerpo."""
    E, vel = espectro(x), 1.06
    T = [(i, t) for i, (a, b) in enumerate(frases) for t in trozos(a * 200, b * 200)]
    p = []
    for i, (a, b) in T[::3] if len(T) > 24 else T:  # a ciegas, en todo el fichero
        k, r = busca(estira(B, a, b, vel), E)
        p += [(a, k, r)] if r > .5 else []
    if len(p) < 6:
        return None
    p = np.array(p)
    q = np.array([(z[0] - w[0]) / (z[1] - w[1]) for w, z in itertools.combinations(p, 2) if z[0] - w[0] > 600 and z[1] > w[1] + 1])
    vel = float(np.median(q))
    c = float(np.median(p[:, 0] - vel * p[:, 1]))
    s = {}
    for ancho in (240, 40, 30):  # y ahora cada trozo cerca de su sitio: una sola velocidad y, en cada frase, lo que se ha perdido hasta ahí
        o = []
        for i, (a, b) in T:
            z = (a - (s[min(s, key=lambda j: abs(j - i))] if s else c)) / vel
            k, r = busca(estira(B, a, b, vel), E, z - ancho, z + (b - a) / vel + ancho)
            if k is not None and r > .5:
                o.append((i, a, k, r))
        g = {i: [w for w in o if w[0] == i] for i in {w[0] for w in o}}
        u = np.array([(w[1] - np.mean([y[1] for y in q]), w[2] - np.mean([y[2] for y in q])) for q in g.values() if len(q) > 1 for w in q])
        for _ in range(2):  # sin los que se van
            v2 = float((u[:, 0] ** 2).sum() / (u[:, 0] * u[:, 1]).sum())
            e = abs(u[:, 1] - u[:, 0] / v2)
            u = u[e <= max(1.0, 3 * np.median(e))]
        vel = v2
        s = {i: float(np.median([w[1] - vel * w[2] for w in q])) for i, q in g.items()}
    fin = {i: s.get(i) for i in range(len(frases))}
    # el arranque: cuál de los cinco es
    n0 = int((frases[0][0] * 200 - s[min(s)]) / vel) + 200
    m = []
    for h, X in H.items():
        z = [(a, *busca(estira(X, a, b, vel), E, 0, n0)) for a, b in trozos(0, len(X))]
        z = [w for w in z if w[1] is not None]
        m.append((float(np.mean([w[2] for w in z])) if z else 0, h, float(np.median([w[0] - vel * w[1] for w in z if w[2] > .5] or [np.nan]))))
    m.sort(reverse=True)
    return dict(E=E, vel=vel, pierde=fin, hook=m[0][1], seguro=m[0][0] - (m[1][0] if len(m) > 1 else 0), salta=m[0][2] * .005 * FPS, casa=float(np.median([w[3] for w in o])))


def tono(x, y, R, frases):
    """En cuántas centésimas de semitono se ha ido la voz: los mismos instantes, en los dos, por el dibujo de sus armónicos."""
    f = np.geomspace(110, 2500, 541)  # unas 10 centésimas de semitono cada paso
    fr = np.fft.rfftfreq(8192, 1 / SR)

    def arm(x, t):
        i = int(t * SR) - 1024
        if i < 0 or i + 2048 > len(x):
            return None
        a = np.log(np.interp(f, fr, np.abs(np.fft.rfft(x[i:i + 2048] * np.hanning(2048), 8192))) + 1e-5)
        return a - np.convolve(np.pad(a, 60, "edge"), np.ones(121) / 121, "valid")
    s, pas = np.zeros(61), 1200 * np.log2(f[1] / f[0])
    for i, (a, b) in enumerate(frases):
        if R["pierde"][i] is None:
            continue
        for t in np.arange(a + .08, b - .08, .09):
            u, w = arm(y, t), arm(x, (t - R["pierde"][i] * .005) / R["vel"])
            if u is not None and w is not None:
                s += [float((u[30:-30] * w[30 + d:len(w) - 30 + d]).sum()) for d in range(-30, 31)]
    i = int(np.argmax(s))
    d = .5 * (s[i - 1] - s[i + 1]) / (s[i - 1] - 2 * s[i] + s[i + 1]) if 0 < i < 60 else 0
    return (i + d - 30) * pas


# ── la canción ────────────────────────────────────────────────────────────────

@functools.lru_cache(None)
def biblioteca():
    """{fichero sin .mp3: (nombre, familia, mp3)} de todas las canciones que hay en este Mac, y las cuentas del equipo."""
    import ajustes
    M = ajustes.receta()
    o = {}
    for c in ajustes.canciones()[0]:
        o[c["id"]] = (c["nombre"], c["familia"], Path(c["mp3"]))
    return o, M


titulo = lambda nombre: biblioteca()[1].titulo_base(nombre)


def previstas(v):
    """{letra: fichero} de lo que dice `canciones.json` (o, si no está, el guion)."""
    m = audio.reparto(v.nombre) or getattr(v, "musica", {})
    return {LETRAS[h - 1]: (q[0] if isinstance(q, (tuple, list)) else q) for h, q in m.items() if q}


def suena(X, ids):
    """Qué canción lleva cada fichero, por la onda: se busca cada una dentro del sonido, a su velocidad. {letra: [(fuerza, fichero, segundo en que entra)]}, de más a menos. Fuerza: cuántas veces sobresale del ruido. Lo que no está se queda en 6 o 7; de 12 para arriba, está."""
    sr, o, F = 8000, {L: [] for L in X}, {}

    def calla(q):  # donde habla pesa poco y en los silencios mucho: la canción está siempre igual de alta
        q = np.diff(q[: len(q) // 2 * 2].reshape(-1, 2).mean(1))
        e = uniform_filter1d(q ** 2, 240)
        return (q / (e + np.percentile(e, 5))).astype(np.float32)

    def plano(q, n):  # todas las frecuencias, igual de fuertes
        S = fft.rfft(q, n)
        return S / np.sqrt(uniform_filter1d(S.real ** 2 + S.imag ** 2, 2001) + 1e-20)
    x = {L: calla(q) for L, q in X.items()}
    for i in ids:
        s = np.diff(onda(biblioteca()[0][i][2], sr))
        n = fft.next_fast_len(len(s) + max(map(len, x.values())), True)
        S = plano(s, n)
        for L, q in x.items():
            if (L, n) not in F:
                F[L, n] = np.conj(plano(q, n))
            c = abs(fft.irfft(S * F[L, n], n))
            c = np.append(np.maximum(c[: len(s)], 0), c[-400:])  # el AAC puede adelantarla unas milésimas: el desfase negativo está al final
            k = int(np.argmax(c))
            o[L].append((float(c[k] / np.sqrt((c ** 2).mean())), i, (k if k < len(s) else 0) / sr))
        F = {}
    return {L: sorted(q, reverse=True) for L, q in o.items()}


def flojas(v, S, H):
    """Una canción muy suave o muy grave sobresale poco: si es la prevista y entra justo en el segundo previsto, también está."""
    m = audio.reparto(v.nombre) or getattr(v, "musica", {})
    for L, q in S.items():
        w = m.get(LETRAS.index(L) + 1)
        if not w or q[0][0] >= 12:
            continue
        w = w if isinstance(w, (tuple, list)) else (w, None)
        for j, (z, i, de) in enumerate(q):
            if i == w[0] and z > 7 and abs(de - audio.elige(w[0], round(H[L]["n"] / FPS, 2), w[1])[1]) < .15:
                q.insert(0, (max(12.0, q.pop(j)[0]), i, de))
                break
    return S


def huecos(x, y, R, frases):
    """Cuánto suena de más en los silencios del cuerpo respecto al ruido que ya traía el corte, en dB. Sin canción, casi nada."""
    db = lambda z: 10 * np.log10((z.astype(float) ** 2).mean() + 1e-12)
    aqui = lambda t, i: (t - R["pierde"][i] * .005) / R["vel"]
    g, o = [], []
    for i, (a, b) in enumerate(frases):
        if R["pierde"][i] is None:
            continue
        g.append(db(x[int(aqui(a, i) * SR):int(aqui(b, i) * SR)]) - db(y[int(a * SR):int(b * SR)]))
        if i + 1 < len(frases) and R["pierde"][i + 1] is not None:
            u, w = aqui(b, i) + .035, aqui(frases[i + 1][0], i + 1) - .035
            if w - u > .03:
                o.append((db(x[int(u * SR):int(w * SR)]), db(y[int((b + .035) * SR):int((frases[i + 1][0] - .035) * SR)])))
    return float(np.median([u - w for u, w in o]) - np.median(g)) if o else float("nan")


# ── la imagen ─────────────────────────────────────────────────────────────────

def puntos(im):
    k, d = cv2.SIFT_create(700, contrastThreshold=.02).detectAndCompute(im, None)
    return np.float32([q.pt for q in k]).reshape(-1, 2), d


def espejo(P):
    """Los mismos puntos, con la imagen volteada: sin volver a buscarlos."""
    p, d = P
    q = d.reshape(-1, 4, 4, 8)[:, ::-1][..., -np.arange(8) % 8]
    return np.c_[AN - 1 - p[:, 0], p[:, 1]].astype(np.float32), q.reshape(-1, 128).copy()


def encaja(A, B):
    """De la imagen A a la B: (cuántos puntos casan, la matriz)."""
    if A[1] is None or B[1] is None or len(A[0]) < 8 or len(B[0]) < 8:
        return 0, None
    m = [a for a, b in (q for q in cv2.BFMatcher().knnMatch(A[1], B[1], k=2) if len(q) == 2) if a.distance < .78 * b.distance]
    if len(m) < 6:
        return 0, None
    M, ok = cv2.estimateAffinePartial2D(A[0][[q.queryIdx for q in m]], B[0][[q.trainIdx for q in m]], ransacReprojThreshold=2.0, maxIters=1500)
    return (int(ok.sum()), M) if M is not None and .7 < np.hypot(M[0, 0], M[1, 0]) < 2 and abs(M[1, 0]) < .06 else (0, None)


class Modelo:
    """Lo que manda el guion, sin multiplicar: de qué plano es cada instante, su imagen de partida y su letra."""

    def __init__(self, n):
        import monta
        self.M = monta.Mesa(n)
        self.v = self.M.v
        self.quieto = {}

    def planos(self, tramo, voz=()):
        """Un instante de cada plano, hacia la mitad y, si se puede, mientras habla: [(plano, fotograma)]."""
        o = []
        for p in self.v.tramos[tramo].planos:
            a, b = round(p.ini * FPS), round(p.fin * FPS)
            q = [f for f in range(a + max(1, (b - a) // 7), b - max(0, (b - a) // 7))] or [(a + b) // 2]
            if p.k.get("abre"):  # la portada va a media velocidad: después
                q = [f for f in range(a, b) if f - a > 2 * p.k["abre"] + 2] or q
            bien = [f for f in q if any(x * FPS + 4 < f < y * FPS - 4 for x, y in voz)] or q
            o.append((p, min(bien, key=lambda f: abs(f - (.55 * b + .45 * a)))))
        return o

    def partida(self, tramo, p, f):
        """Lo que hay debajo en gris y en pequeño: [de tres fotogramas antes a tres después] si es la persona, [uno] si es una escena."""
        t = self.v.tramos[tramo]
        if p.clase == "escena":
            im = cv2.cvtColor(np.clip(self.M.escena(p, f), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
            return [cv2.resize(im, (AN, AL), interpolation=cv2.INTER_AREA)]
        guarda, persona.pinta = persona.pinta, lambda to, n, m, *a, **k: ((to, n, m), None)
        try:
            to, n, m = self.M.persona(t, p, f)
        finally:
            persona.pinta = guarda
        a, b = max(0, n - 3), min(to.n - 1, n + 3)
        r = subprocess.run(["ffmpeg", *equipo.ffmpeg(["-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{max(0, a - .5) / FPS:.5f}", "-i", str(to.d / f"planos/{to.i:02d}.mp4"), "-frames:v", str(b - a + 1), "-vf", "scale=540:960:flags=area,format=gray", "-f", "rawvideo", "-"])], capture_output=True).stdout
        r = np.frombuffer(r, np.uint8).reshape(-1, 960, 540)
        m = np.float32([[m[0, 0] * persona.PW / 540, 0, m[0, 2]], [0, m[1, 1] * persona.PH / 960, m[1, 2]]]) * (AN / persona.W)
        o = {k: cv2.warpAffine(x, m, (AN, AL), flags=cv2.INTER_LINEAR) for k, x in zip(range(a - n, b - n + 1), r)}
        return [o.get(k) for k in range(-3, 4)]

    def escrito(self, tramo):
        """Los dos momentos de ese tramo con más letra ya puesta: [(fotograma, su imagen, en gris a 540 y con el fondo quitado)]."""
        T, L, o = self.v.tramos[tramo], self.M.L[tramo], []
        for p in T.planos:
            for a, z, b in L.B.get(id(p), ()):
                ws = [w for l in b for w in l]
                t = min(z, p.fin) - .07
                if ws and t > max(w.t for w in ws) + .1 and t > L.hasta:
                    o.append((sum(len(w.texto) for w in ws), t, p))
        if L.hasta > .3 and L.T:
            o.append((99, L.hasta - .15, next(p for p in reversed(T.planos) if p.ini <= L.hasta - .15)))
        r = []
        for _, t, p in sorted(o, key=lambda q: -q[0])[:3 if tramo == "cuerpo" else 1]:
            f = int(t * FPS)
            im = L.pinta(np.full((1920, 1080, 3), 90, np.float32), f / FPS, p)[..., 1]
            y, x = np.where(im > 190)
            if len(y) > 400:
                c = np.clip(im, 0, 255).astype(np.uint8)[max(0, y.min() - 8):y.max() + 9, max(0, x.min() - 8):x.max() + 9]
                r.append((f, trazo(cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))))
        return r


def trazo(im):
    """Solo lo blanco y fino: la letra, sin lo que tenga detrás."""
    return cv2.morphologyEx(im, cv2.MORPH_TOPHAT, np.ones((25, 25), np.uint8))


def separa(B, F, M):
    """Con la persona: cuántos fotogramas se ha adelantado (+) o atrasado (−) la imagen respecto a la voz."""
    c = []
    q = cv2.GaussianBlur(F, (0, 0), .8).astype(np.float32)[112:345, 45:225]
    q = q - cv2.GaussianBlur(q, (0, 0), 9)
    for x in B:
        if x is None:
            c.append(-1)
            continue
        z = cv2.GaussianBlur(cv2.warpAffine(x, M, (AN, AL)), (0, 0), .8).astype(np.float32)[112:345, 45:225]
        c.append(float(np.corrcoef((z - cv2.GaussianBlur(z, (0, 0), 9)).ravel(), q.ravel())[0, 1]))
    i = int(np.argmax(c))
    if not 0 < i < len(c) - 1 or min(c[i - 1], c[i + 1]) < 0 or c[i] - min(q for q in c if q >= 0) < .01:  # quieto: no dice nada
        return None
    return i - 3 + .5 * (c[i - 1] - c[i + 1]) / (c[i - 1] - 2 * c[i] + c[i + 1])


def color(a, b, T, giro_a, giro_b):
    """Cuánto más color lleva `a` que `b` (los dos en YCbCr y del mismo instante). `T`: de b a a, sin voltear."""
    e = 270 / AN
    T = np.float32([[T[0, 0], T[0, 1], T[0, 2] * e], [T[1, 0], T[1, 1], T[1, 2] * e]])
    peq = lambda z, g: [np.ascontiguousarray(q[:, ::-1]) if g else q for q in (cv2.resize(z[0], (270, 480), interpolation=cv2.INTER_AREA), z[1], z[2])]
    A, B = ([cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.5) for q in peq(z, g)] for z, g in ((a, giro_a), (b, giro_b)))
    B = [cv2.warpAffine(q, T, (270, 480), borderValue=0) for q in B]
    la, lb = A[0] - 16, B[0] - 16
    ca, cb = np.stack([A[1] - 128, A[2] - 128]), np.stack([B[1] - 128, B[2] - 128])
    ok = (la > 28) & (lb > 28) & (la < 185) & (lb < 185) & (np.hypot(*cb) > 7) & (abs(la - lb) < .18 * lb)
    if ok.sum() < 1500:
        return None
    ca, cb = (ca / la)[:, ok], (cb / lb)[:, ok]
    s = 1.0
    for _ in range(4):  # sin la letra ni lo que no casa
        r = np.hypot(*(ca - s * cb)) / np.hypot(*cb)
        w = r < max(.12, 1.5 * np.median(r))
        s = float((ca[:, w] * cb[:, w]).sum() / (cb[:, w] ** 2).sum())
    return s


# ── el juicio ─────────────────────────────────────────────────────────────────

class Acta:
    def __init__(self):
        self.q = []

    def regla(self, nombre, mal, bien=""):
        """`mal`: lo que falla (vacío, si nada). `bien`: lo medido, para que se vea."""
        self.q.append(("MAL" if mal else "BIEN", nombre, "; ".join(mal) if mal else bien, bien if mal else ""))

    def aviso(self, nombre, texto):
        self.q.append(("AVISO", nombre, texto, ""))

    def __str__(self):
        return "\n".join(f"  {a:5}  {b:24} {c}" + (f"\n{'':34}(medido: {d})" if d else "") for a, b, c, d in self.q)


def otras(n):
    """Las canciones de los demás vídeos de la tanda: [(dónde, nombre)]. La C va siempre sin canción, aunque tenga una apuntada."""
    o = []
    for f in sorted((CASA / "salida").glob("*/entrega/entrega.json")):
        if f.parent.parent.name != n:
            o += [(q.get("numero") or k, q["cancion"]) for k, q in json.loads(f.read_text()).items() if q.get("cancion") and not k.endswith("-C") and q["cancion"] != "sin canción"]
    if REPARTO.exists():
        B = biblioteca()[0]
        o += [(k.replace("|", ""), B[Path(f).stem][0] if Path(f).stem in B else Path(f).stem) for k, f in json.loads(REPARTO.read_text()).items() if not k.endswith("|C")]
    return o


def juzga(n, D):
    A, mo = Acta(), Modelo(n)
    v, num = mo.v, Q.numero(mo.v)
    M = biblioteca()[1]
    F = {L: f for L in LETRAS for f in (D / f"{n}-{L}.mp4", D / f"{num}-{L}.mp4") if f.exists()}
    if not F:
        raise SystemExit(f"en {D} no hay ninguna versión de {n} ({num})")
    toca = {L: dict(M.RECETAS[M.receta_de(num, i)], num=M.receta_de(num, i)) for i, L in enumerate(LETRAS)}
    print(f"{n}, número {num}, {D}" + (f"\n  OJO: faltan {', '.join(q)}. Se juzga lo que hay" if (q := [LETRAS[h - 1] for h in v.hooks if LETRAS[h - 1] not in F]) else ""), flush=True)
    H = {L: ficha(f) for L, f in F.items()}

    # la voz
    y = onda(v.corte / "audio/corte.wav")[: int(v.total * SR)][int(v.empalme * SR):]
    s = Q.silencios(v)
    x = [0] + [q - v.empalme for a, b in s for q in (a, b)] + [len(y) / SR]
    frases = list(zip(x[::2], x[1::2]))
    B = espectro(y)
    G = {h: espectro(onda(v.carpeta(h) / "audio/corte.wav")[: int(v.dura_hook(h) * SR)]) for h in range(1, 6) if f"hook{h}" in v.tramos}

    def una(L):
        x, lu, pk = oye(F[L])
        r = escucha(x, G, B, frases)
        if not r:
            raise SystemExit(f"{F[L].name}: su voz no es la de este vídeo")
        r["pierde"] = {i: c for i, c in r["pierde"].items()}
        return dict(r, x=x, lufs=lu, pico=pk, tono=tono(x, y, r, frases), hueco=huecos(x, y, r, frases))
    with ThreadPoolExecutor(2) as e:
        V = dict(zip(F, e.map(una, F)))
    for r in V.values():
        r["c"] = [next(r["pierde"][j] for j in sorted(range(len(frases)), key=lambda j: abs(j - i)) if r["pierde"][j] is not None) for i in range(len(frases))]
        r["quita"] = [None if r["pierde"][i] is None or r["pierde"][i + 1] is None else (r["pierde"][i + 1] - r["pierde"][i]) * .005 * FPS for i in range(len(frases) - 1)]

    # el reloj: del fotograma del guion al del fichero, y qué parte de fotograma se va al redondear
    base = v.empalme * FPS

    def sale(L, tramo, f):
        r = V[L]
        if tramo == "cuerpo":
            a = f - base
            c = r["c"][max(i for i, (u, _) in enumerate(frases) if u * FPS <= a + 1e-6 or not i)] * .005 * FPS
        else:
            a, c = f, r["salta"]
        k = min(H[L]["n"] - 1, max(0, round((a - c) / r["vel"])))
        return k, k * r["vel"] + c - a

    # qué fotogramas hacen falta, y a por ellos
    P = {"cuerpo": mo.planos("cuerpo", [(a + v.empalme, b + v.empalme) for a, b in frases])}
    P |= {f"hook{r['hook']}": mo.planos(f"hook{r['hook']}") for r in V.values()}
    E = {t: mo.escrito(t) for t in P}
    N = round(v.total * FPS) - round(base)
    U = [round(base) + i for i in range(20, N - 20, 40)]
    de = lambda L: ("cuerpo", f"hook{V[L]['hook']}")
    pide = {L: [sale(L, t, f)[0] for t in de(L) for f in [f for _, f in P[t]] + [f for f, _ in E[t]]] + [sale(L, "cuerpo", f)[0] for f in U] for L in F}
    with ThreadPoolExecutor(2) as e:
        W = dict(zip(F, e.map(lambda L: ve(F[L], pide[L]), F)))

    # cada plano de cada versión contra lo que hay debajo
    J = [(t, i, p, f) for t, q in P.items() for i, (p, f) in enumerate(q)]
    with ThreadPoolExecutor(3) as e:
        orig = dict(zip([(t, i) for t, i, _, _ in J], [mo.partida(t, p, f) for t, _, p, f in J]))
        pts = dict(zip(orig, e.map(lambda q: puntos(q[len(q) // 2]), orig.values())))

        cerca = functools.lru_cache(None)(lambda t, i, d: puntos(orig[t, i][d]))

        def casa(a):
            L, t, i, p, f = a
            k, resto = sale(L, t, f)
            im = cv2.resize(W[L][0][k][0], (AN, AL), interpolation=cv2.INTER_AREA)
            q = puntos(im)
            (a1, M1), (a2, M2) = encaja(pts[t, i], q), encaja(pts[t, i], espejo(q) if q[1] is not None else q)
            r = dict(L=L, t=t, i=i, p=p, f=f, k=k, giro=None, M=None, z=None, sep=None, n=(a1, a2))
            if max(a1, a2) >= 9 and max(a1, a2) >= 1.8 * min(a1, a2):
                r["giro"], r["M"] = a2 > a1, M2 if a2 > a1 else M1
                r["z"] = float(np.hypot(r["M"][0, 0], r["M"][1, 0]))
                if p.clase == "persona":
                    if max(a1, a2) < 80:  # se estaba moviendo: se mira si casa mejor con el fotograma de al lado
                        q = espejo(q) if r["giro"] else q
                        a3, r["M"] = max([(max(a1, a2), r["M"])] + [encaja(cerca(t, i, d), q) for d in (2, 4, 1, 5) if orig[t, i][d] is not None], key=lambda w: w[0])
                        r["z"] = float(np.hypot(r["M"][0, 0], r["M"][1, 0]))
                    s = separa(orig[t, i], np.ascontiguousarray(im[:, ::-1]) if r["giro"] else im, r["M"])
                    r["sep"] = None if s is None else s - resto
            return r
        C = list(e.map(casa, [(L, *j) for L in F for j in J if j[0] in de(L)]))
    lee = lambda p: p.clase == "escena" and bool({p.nombre, p.k.get("usa")} & set(getattr(v, "se_lee", ())))
    nom = lambda p: f"{'su plano' if p.clase == 'persona' else p.nombre} ({p.ini:.1f} s)"

    # el color, contra la que mide velocidad 1,00
    ref = min(F, key=lambda L: abs(V[L]["vel"] - 1))
    hay = abs(V[ref]["vel"] - 1) < .01
    K = {(r["L"], r["i"]): r for r in C if r["t"] == "cuerpo" and r["giro"] is not None}
    sat = {}
    for L in F:
        o = []
        for i in range(0, len(P["cuerpo"]), 1 + (len(P["cuerpo"]) > 16)):
            a, b = K.get((L, i)), K.get((ref, i))
            if a and b and L != ref:
                T = (np.vstack([a["M"], [0, 0, 1]]) @ np.linalg.inv(np.vstack([b["M"], [0, 0, 1]])))[:2]
                q = color(W[L][0][a["k"]], W[ref][0][b["k"]], T, a["giro"], b["giro"])
                o += [q] if q else []
        sat[L] = (1.0, 0.0, 0) if L == ref else (float(np.median(o)), float(np.percentile(o, 75) - np.percentile(o, 25)), len(o)) if len(o) > 2 else (float("nan"), 0, len(o))

    # 1. la receta
    vuelto = {L: np.mean([r["giro"] for r in C if r["L"] == L and r["giro"] is not None and not lee(r["p"])] or [0]) > .5 for L in F}
    fila = lambda d, p="{}": " · ".join(f"{L} {p.format(q)}" for L, q in d.items())

    def cual(L):
        r = V[L]
        e = {k: 3 * (q["espejo"] != vuelto[L]) + abs(q["vel"] - r["vel"]) / .01 + (abs(q["sat"] - sat[L][0]) / .04 if hay and sat[L][0] == sat[L][0] else 0) + abs(q["salta"] - r["salta"]) for k, q in M.RECETAS.items()}
        return min(e, key=e.get)
    lleva = {L: cual(L) for L in F}
    A.regla("receta", [f"{num}{L} lleva la {lleva[L]} y le toca la {toca[L]['num']}" for L in F if lleva[L] != toca[L]["num"]], fila(lleva))
    A.regla("arranque", [f"{num}{L} lleva el hook {V[L]['hook']} y le toca el {LETRAS.index(L) + 1}" for L in F if V[L]["hook"] != LETRAS.index(L) + 1], fila({L: f"hook {V[L]['hook']}" for L in F}))
    A.regla("principio", [f"{num}{L} quita {V[L]['salta']:.1f} fotogramas y le tocan {toca[L]['salta']}" for L in F if not abs(V[L]["salta"] - toca[L]["salta"]) < .5], fila({L: max(0, round(V[L]["salta"])) if V[L]["salta"] == V[L]["salta"] else "?" for L in F}) + " fotogramas")

    # 2. el espejo
    for nombre, cuerpo in (("espejo, arranque", False), ("espejo, cuerpo", True)):
        q = [r for r in C if (r["t"] == "cuerpo") == cuerpo and not lee(r["p"])]
        ok = [r for r in q if r["giro"] is not None]
        A.regla(nombre, [f"{num}{L} {'no va volteada' if toca[L]['espejo'] else 'va volteada y no le toca'} en {len(m)} de {sum(r['L'] == L for r in ok)} planos: " + ", ".join(nom(r["p"]) for r in m[:4]) for L in F if (m := [r for r in ok if r["L"] == L and r["giro"] != toca[L]["espejo"]])],
                fila({L: f"{sum(r['giro'] for r in ok if r['L'] == L)}/{sum(r['L'] == L for r in ok)}" for L in F}) + " planos volteados" + (f", {len(q) - len(ok)} sin poder medir" if len(q) > len(ok) else ""))
    q = [r for r in C if lee(r["p"])]
    if q:
        A.regla("se lee, las escenas", [f"{num}{r['L']} del revés en {nom(r['p'])}" for r in q if r["giro"] and not Q.carteles(v, r["p"])], f"{sum(r['giro'] is False or bool(Q.carteles(v, r['p'])) for r in q)} de {len(q)} al derecho, contando las volteadas con su placa enderezada ({', '.join(sorted({r['p'].k.get('usa') or r['p'].nombre for r in q}))})" + (f", {sum(r['giro'] is None for r in q)} sin poder medir" if any(r["giro"] is None for r in q) else ""))
    o, mal = {L: [] for L in F}, []
    for L in F:
        for t in de(L):
            for f, T in E[t]:
                im = trazo(W[L][0][sale(L, t, f)[0]][0])
                a, b = (float(cv2.matchTemplate(z, T, cv2.TM_CCOEFF_NORMED).max()) for z in (im, im[:, ::-1].copy()))
                o[L].append((a, b))
                if b > a and b > .35:
                    mal.append(f"{num}{L} del revés en el segundo {sale(L, t, f)[0] / FPS:.1f}")
    poco = [f"{num}{L}" for L in F if o[L] and np.median([a for a, _ in o[L]]) < .35]
    A.regla("se lee, la letra", mal, fila({L: f"{sum(a > b and a > .35 for a, b in o[L])}/{len(o[L])}" for L in F}) + " al derecho")
    if poco:
        A.aviso("se lee, la letra", f"en {', '.join(poco)} la letra no es la del guion de ahora, o no está donde se busca")

    # 3. el color, la velocidad y el tono
    if hay:
        A.regla("saturación", [f"{num}{L} mide {sat[L][0]:.2f} y le toca {toca[L]['sat']:.2f}" for L in F if not abs(sat[L][0] - toca[L]["sat"]) < .035], fila({L: f"{q[0]:.2f}" for L, q in sat.items()}) + f" respecto a la {ref}")
    else:
        A.aviso("saturación", f"sin medir: no está la versión sin cambio, la {next(L for L in LETRAS if toca[L]['num'] == 1)}")
    A.regla("velocidad", [f"{num}{L} va a {V[L]['vel']:.3f} y le toca {toca[L]['vel']:.2f}" for L in F if abs(V[L]["vel"] - toca[L]["vel"]) > .006], fila({L: f"{V[L]['vel']:.3f}" for L in F}))
    A.regla("tono", [f"{num}{L} cambia {V[L]['tono']:+.0f} centésimas de semitono" for L in F if abs(V[L]["tono"]) > 12], f"como mucho {max((abs(V[L]['tono']) for L in F)):.1f} centésimas de semitono")

    # 4. los silencios
    q = {L: [None if z is None else round(z) for z in V[L]["quita"]] for L in F}
    mal = [f"{num}{L}, el silencio de {s[i][0]:.1f} s pierde {z}" for L in F for i, z in enumerate(q[L]) if z is not None and not -2 <= z <= 4]
    mal += [f"{num}{L}, el silencio de {s[i][0]:.1f} s se queda en {1000 * (s[i][1] - s[i][0] - z / FPS):.0f} ms" for L in F for i, z in enumerate(q[L]) if z and s[i][1] - s[i][0] - z / FPS < .055]
    par = {a + b: [u != w for u, w in zip(q[a], q[b]) if u is not None and w is not None] for a, b in itertools.combinations(F, 2)}
    mal += [f"{k[0]} y {k[1]} quitan lo mismo en {len(z) - sum(z)} de {len(z)} silencios" for k, z in par.items() if sum(z) < .5 * len(z)]
    A.regla("silencios", mal, " · ".join(f"{L} {''.join('?' if z is None else str(z) if z >= 0 else f'({z})' for z in w)}" for L, w in q.items()) + " fotogramas menos en cada uno")

    # 5. lo que dura el cuerpo: lo que hay desde que empieza hasta el final, contra el del corte sin esos silencios y a la velocidad de su receta
    d = {L: (H[L]["n"] / FPS + V[L]["c"][0] * .005 / V[L]["vel"], (N / FPS - sum(z or 0 for z in q[L]) / FPS) / toca[L]["vel"]) for L in F}
    A.regla("duración del cuerpo", [f"{num}{L} dura {a:.2f} s y salen {b:.2f}" for L, (a, b) in d.items() if abs(a - b) > .1 + sum(z is None for z in q[L]) * 4 / FPS], fila({L: f"{a:.2f}" for L, (a, _) in d.items()}) + " s")

    # 6. el zoom de su plano
    caras = [i for i, (p, _) in enumerate(P["cuerpo"]) if p.clase == "persona"]
    Z = {i: {L: K[L, i]["z"] for L in F if (L, i) in K} for i in caras}
    igual = [(i, a, b) for i in caras for a, b in itertools.combinations(Z[i], 2) if abs(np.log(Z[i][a] / Z[i][b])) < .012]
    mide = "; ".join(f"{P['cuerpo'][i][0].ini:.1f} s " + "/".join(f"{Z[i][L]:.2f}" if L in Z[i] else "?" for L in F) for i in caras)
    junta = lambda q: ", ".join(f"{P['cuerpo'][i][0].ini:.1f} s " + " ".join(f"{a}={b}" for j, a, b in q if j == i) for i in sorted({i for i, _, _ in q}))
    m1 = [w for w in igual if vuelto[w[1]] == vuelto[w[2]]]
    A.regla("zoom de su plano", [f"en {len({i for i, _, _ in m1})} de {len(caras)} planos hay dos con el mismo zoom y el mismo espejo: {junta(m1)}"] if m1 else [], mide)
    if m2 := [w for w in igual if w not in m1]:
        A.aviso("zoom de su plano", f"mismo zoom, aunque una va volteada y la otra no: {junta(m2)}")

    # 7. la canción
    pre, muda = previstas(v), LETRAS[v.callada - 1]
    ids = sorted(set(pre.values()))
    X = {L: V[L]["x"] for L in F}
    S = flojas(v, suena(X, ids), H)
    S = {L: S.get(L) or [(0, None, 0.0)] for L in F}  # sin canciones en canciones/ no hay nada que buscar
    if any(S[L][0][0] < 12 for L in F if L != muda):  # no es ninguna de las suyas: se prueba con las de toda la tanda
        S2 = suena({L: X[L] for L in F if L != muda and S[L][0][0] < 12}, sorted({q for w in [json.loads((CASA / "canciones.json").read_text())] for m in w.values() for z in m.values() for q in [z[0] if isinstance(z, list) else z]} - set(ids)))
        S |= {L: sorted(S[L] + q, reverse=True) for L, q in S2.items()}
    BB = biblioteca()[0]
    pone = {L: S[L][0][1] if S[L][0][0] >= 12 else None for L in F}
    nn = lambda i: BB[i][0].split(" - ")[0]
    dice = fila({L: f"{nn(i)} (desde {S[L][0][2]:.1f} s, {S[L][0][0]:.0f} veces el ruido)" if (i := pone[L]) else "ninguna" for L in F})
    mal = [f"{num}{L} no lleva ninguna de las previstas, y en los silencios suenan {V[L]['hueco']:+.0f} dB" for L in F if L != muda and L in pre and not pone[L]]
    mal += [f"{a} y {b} llevan la misma, {nn(pone[a])}" for a, b in itertools.combinations(F, 2) if pone[a] and pone[b] and titulo(BB[pone[a]][0]) == titulo(BB[pone[b]][0])]
    mal += [f"{num}{L} lleva {nn(pone[L])} y canciones.json le da {nn(pre[L])}" for L in F if pone[L] and L in pre and pre[L] != pone[L]]
    A.regla("canción por versión", mal, dice)
    if muda in F:
        A.regla("una sin canción", [f"{num}{muda} lleva {nn(pone[muda])}"] if pone[muda] else [f"{num}{muda}: en los silencios suenan {V[muda]['hueco']:+.1f} dB sobre el ruido del corte"] if V[muda]["hueco"] > 3 else [], "en los silencios, sobre el ruido del corte: " + fila({L: f"{V[L]['hueco']:+.1f}" for L in F}) + " dB")
    ot = otras(n)
    gusta = lambda i: biblioteca()[1].favorita({"id": i})  # las de canciones/canciones.json salen en una versión de cada vídeo, así que se repiten en la tanda a propósito
    rep = {L: [d for d, c in ot if titulo(c) == titulo(BB[i][0])] for L, i in pone.items() if i and not gusta(i)}
    if any(rep.values()):
        A.aviso("canción repetida", "; ".join(f"{num}{L}, {nn(pone[L])}, también en {', '.join(q)}" for L, q in rep.items() if q))
    if BOLI.exists():
        ot = [(k, q["cancion"]) for k, q in json.loads(BOLI.read_text()).items() if q.get("cancion") and not k.endswith("-C") and q["cancion"] != "sin canción"]
        if bol := {L: q for L, i in pone.items() if i and (q := [d for d, c in ot if titulo(c) == titulo(BB[i][0])])}:
            A.aviso("canción, en otro motor", "la llevan también en su entrega.json: " + fila({L: ", ".join(q) for L, q in bol.items()}))
    fam = {L: BB[i][1] for L, i in pone.items() if i}
    if len(set(fam.values())) < len(fam):
        A.aviso("canción, estilo", f"dos del mismo estilo en el vídeo: {fila(fam)}")
    luego = {L: [f"{json.loads((CASA / 'numeros.json').read_text()).get(k, k)}{LETRAS[int(h) - 1]}" for k, m in json.loads((CASA / "canciones.json").read_text()).items() if k != n for h, z in m.items() if titulo(BB[z[0] if isinstance(z, list) else z][0]) == titulo(BB[i][0])] for L, i in pone.items() if i and not gusta(i)} if (CASA / "canciones.json").exists() else {}
    if luego := {L: [x for x in q if x not in rep.get(L, [])] for L, q in luego.items() if [x for x in q if x not in rep.get(L, [])]}:
        A.aviso("canción, lo previsto", "canciones.json la repite también en " + fila({L: ", ".join(q) for L, q in luego.items()}))

    # 8. volumen, pico, fecha y fichero
    A.regla("volumen", [f"{num}{L} a {V[L]['lufs']} LUFS" for L in F if abs(V[L]["lufs"] + 14) > .5], fila({L: V[L]["lufs"] for L in F}) + " LUFS")
    A.regla("pico", [f"{num}{L} a {V[L]['pico']} dBTP" for L in F if V[L]["pico"] > -1], fila({L: V[L]["pico"] for L in F}) + " dBTP")
    fe = {L: H[L]["fecha"] for L in F}
    A.regla("fecha de creación", [f"{num}{L} no lleva" for L in F if not fe[L]] + [f"{a} y {b} llevan la misma, {fe[a]}" for a, b in itertools.combinations(F, 2) if fe[a] and fe[a] == fe[b]], fila({L: (q or "?")[:19] for L, q in fe.items()}))
    mal = []
    for L in F:
        w, a, f = H[L]["v"], H[L]["a"], H[L]["f"]
        mal += [f"{num}{L} {q}" for ok, q in (((w["width"], w["height"]) == (1080, 1920), f"{w['width']}x{w['height']}"), (w["r_frame_rate"] == "30/1", f"{w['r_frame_rate']} fps"), (w["codec_name"] == "h264" and w["profile"] == "High", f"es {w['codec_name']} {w['profile']}, no h264 High"), (w.get("color_space") == "bt709", f"color {w.get('color_space')}"), (int(f["size"]) < 300e6, f"pesa {int(f['size']) / 1e6:.0f} MB"), (abs(float(a["duration"]) - float(w["duration"])) < .05, f"el sonido acaba {1000 * (float(a['duration']) - float(w['duration'])):+.0f} ms respecto a la imagen"), (not W[L][1], f"en negro en {', '.join(f'{float(x):.1f}' for x, _ in W[L][1][:3])} s")) if not ok]
    A.regla("fichero", mal, "1080x1920, 30 fps, h264 High, bt709, sin negros; " + fila({L: f"{int(H[L]['f']['size']) / 1e6:.0f}" for L in F}) + " MB")
    sin = [f"{num}{L}" for L in F if {H[L]["v"].get("color_primaries"), H[L]["v"].get("color_transfer")} != {"bt709"}]
    if sin:
        A.aviso("fichero", f"{', '.join(sin)}: solo pone bt709 en la matriz; los primarios y la curva van sin decir")
    se = {L: [r["sep"] for r in C if r["L"] == L and r["sep"] is not None] for L in F}
    tarde = {L: float(H[L]["v"].get("start_time") or 0) - float(H[L]["a"].get("start_time") or 0) for L in F}  # si una de las dos pistas no empieza en el cero
    ms = {L: 1000 * (float(np.median(q)) / FPS / V[L]["vel"] - tarde[L]) for L, q in se.items() if len(q) > 2}
    A.regla("imagen con la voz", [f"{num}{L} va {abs(q):.0f} ms {'por delante' if q > 0 else 'por detrás'}" for L, q in ms.items() if abs(q) > 50], fila(ms, "{:+.0f}") + " ms (más, la imagen por delante)")

    # 9. el parecido, solo de aviso
    if len(F) > 1:
        def foto(L, f):
            y, cb, cr = W[L][0][sale(L, "cuerpo", f)[0]]
            z = np.dstack([cv2.resize(y, (270, 480), interpolation=cv2.INTER_AREA), cb, cr]).astype(np.float32)
            y, cb, cr = 1.1644 * (z[..., 0] - 16), z[..., 1] - 128, z[..., 2] - 128
            return np.clip(np.dstack([y + 2.1124 * cb, y - .2132 * cb - .5329 * cr, y + 1.7927 * cr]), 0, 255)
        r = {a + b: [] for a, b in itertools.combinations(F, 2)}
        for f in U:
            z = {L: foto(L, f) for L in F}
            for k in r:
                a, b = z[k[0]], z[k[1]]
                q = float(np.abs(a - b).mean())
                r[k].append((q, min(q, float(np.abs(a - b[:, ::-1]).mean()))))
        r = {k: np.mean(q, 0) for k, q in r.items()}
        o = sorted(r, key=lambda k: r[k][0])
        me = np.mean(list(r.values()), 0)
        A.aviso("parecido", f"la pareja que más se parece, {o[0]}, {r[o[0]][0]:.1f} (lo normal, de 17 a 20); media {me[0]:.1f} (de 26 a 31)" + ("" if r[o[0]][0] >= 16 and me[0] >= 26 else ": POR DEBAJO") + f". Con el espejo deshecho, {min(q[1] for q in r.values()):.1f} y {me[1]:.1f}. " + " ".join(f"{k} {r[k][0]:.0f}" for k in o))
    return A


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    n = sys.argv[1]
    t = time.time()
    A = juzga(n, Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else CASA / "salida" / n / "entrega")
    print(A)
    mal = [b for a, b, _, _ in A.q if a == "MAL"]
    h = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(f"{'MAL: ' + ', '.join(mal) if mal else 'BIEN'}. {time.process_time() + h.ru_utime + h.ru_stime:.0f} s de procesador, {time.time() - t:.0f} de reloj")
    sys.exit(bool(mal))
