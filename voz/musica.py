"""Qué canción es la que se pide y en qué segundo entra. Las canciones son las de `canciones/` (ajustes.py)."""
import functools
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

import ajustes
from exporta import orden, para

M = ajustes.receta()
HUNDE = -7  # dB: lo que puede caer 1,5 s de canción respecto a su media dentro del vídeo
FLOJA = -5  # dB: su primer medio segundo
dB = lambda p: 10 * np.log10(p + 1e-12)


def busca(q, L):
    """La canción que se pide, por su fichero o por parte de su nombre."""
    n = M.norm(Path(q).stem if q.lower().endswith((".mp3", ".m4a", ".wav")) else q)
    s = [c for c in L if M.norm(c["id"]) == n] or [c for c in L if n and n in M.norm(f"{c['id']} {c['nombre']}")]
    para(s, f"«{q}» no está en canciones/. Hay: {', '.join(c['id'] for c in L) or 'ninguna'}")
    para(len(s) == 1, f"«{q}» puede ser varias: {', '.join(c['id'] for c in s)}")
    return s[0]


def onda(f, sr):
    r = orden("ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", sr, "-f", "f32le", "-", capture_output=True).stdout
    return np.frombuffer(r, np.float32)


@functools.lru_cache(None)
def fuerza(mp3):
    """La potencia de la canción cada 0,1 s, de 300 Hz para arriba."""
    y = sosfilt(butter(4, 300, "high", fs=16000, output="sos"), onda(mp3, 16000).astype(float))
    return (y[:len(y) // 1600 * 1600].reshape(-1, 1600) ** 2).mean(1)


def aguanta(p, de, dura, hondo):
    """Respecto a su media dentro del vídeo: su peor segundo y medio (sin contar los tramos `hondo` ni los dos últimos segundos, que se bajan a propósito) y dónde, su primer
    medio segundo y sus tres primeros segundos."""
    q = p[round(de * 10):][:round(dura * 10)]
    v = np.convolve(q[:-20], np.ones(15) / 15, "valid")
    v[[any(i / 10 < b and i / 10 + 1.5 > a for a, b in hondo) for i in range(len(v))]] = np.inf
    m = dB(q.mean())
    return dB(v.min()) - m, v.argmin() / 10, dB(q[:5].mean()) - m, dB(q[:30].mean()) - m


def entrada(c, dura, hondo):
    """El segundo de la canción en que empieza el vídeo, o None si dura menos que él. Por orden: el que se eligió de oído (`entra`, en canciones/canciones.json), donde empieza a sonar fuerte y,
    si no aguanta, el golpe más grande de los que sí o, sin ninguno, el trozo que menos se hunde."""
    ultimo = c["dur"] - dura - .3
    if ultimo < 0:
        return None, "dura menos que el vídeo"
    if x := M.favorita(c):  # elegido de oído y probado publicando: sus bajones son respiraciones de la música
        return next((e for e in x["entradas"] if e <= ultimo), max(0.0, ultimo)), ""
    p = fuerza(c["mp3"])
    oido = (ajustes.ficha().get(c["id"], {}).get("entra") or [None])[0]
    if oido is not None:  # lo ha elegido la persona: manda
        return max(0.0, min(float(oido), ultimo)), ""
    for de in [max(0.0, min(M.desde_fuerte(c), ultimo))]:
        hunde, donde, floja, _ = aguanta(p, de, dura, hondo)
        if hunde >= HUNDE and floja >= FLOJA:
            return de, ""
    golpes = []
    for i in range(5, int(ultimo * 10)):
        salto = dB(p[i:i + 5].mean()) - dB(p[i - 5:i].mean())
        if salto > 2.5:
            h, _, f, tres = aguanta(p, i / 10, dura, hondo)
            if h >= HUNDE and f >= FLOJA and tres > -2:
                golpes.append((salto, i / 10 - .05))  # un pelo antes, o se come el ataque
    if golpes:
        return max(golpes)[1], ""
    mejor = max(range(0, int(ultimo * 10) + 1, 5), key=lambda i: (lambda h, _, f, t: h + .5 * min(f, 0) + .3 * min(t, 0))(*aguanta(p, i / 10, dura, hondo)))   # con bajones por todas partes: el trozo que menos se hunde
    return mejor / 10, ""
