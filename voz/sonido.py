"""La voz y los niveles: a cuánto suena, y el cierre a −14 LUFS con el pico por debajo de −1 dBTP."""
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
db = lambda d: 10 ** (d / 20)
rms = lambda x: np.sqrt((x**2).mean() + 1e-12)
pico = lambda x: x / (np.abs(x).max() + 1e-9)
VOZ = -16.4  # a cuánto se pone la voz antes de mezclar


def lee(f):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).astype(float)


def guarda(x, sal):
    x = np.atleast_2d(x.T).T
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-c:a", "pcm_s24le", str(sal)], stdin=subprocess.PIPE)
    p.communicate(x.astype(np.float32).tobytes())


def filtra(x, lo, hi, orden=2, fase=False):
    k = [lo, hi] if lo and hi else (lo or hi)
    s = butter(orden, k, "band" if lo and hi else ("high" if lo else "low"), fs=SR, output="sos")
    return (sosfiltfilt if fase else sosfilt)(s, x)


def nivel_lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.rsplit("I:", 1)[1].split("LUFS")[0])


def pico_publicado(f):
    """El pico real, en dBTP, de `f` ya comprimido como se publica: el AAC a veces se pasa del que tenía el sonido sin comprimir."""
    aac = f.with_name("." + f.stem + "-pico.m4a")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(aac)], check=True)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(aac), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    aac.unlink()
    return float(e.rsplit("Peak:", 1)[1].split("dBFS")[0])


def cierra(x, sal, lufs=-14.0, limite=.80):
    """Al volumen de publicar; el limitador se come algo, así que se vuelve a medir hasta clavarlo. Si al comprimirlo el pico pasa de −1 dBTP, se limita un poco antes."""
    crudo = sal.with_name("." + sal.stem + "-crudo.wav")
    guarda(x, crudo)
    g0 = lufs - nivel_lufs(crudo)
    for tope in (limite, limite * .95, limite * .9, limite * .82):
        g = g0
        for _ in range(3):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(crudo), "-af", f"volume={g:.2f}dB,alimiter=limit={tope:.3f}:level=false:attack=3:release=60", "-ac", "2", "-c:a", "pcm_s24le", str(sal)], check=True)
            g += lufs - nivel_lufs(sal)
        if pico_publicado(sal) <= -1:
            break
    crudo.unlink()
