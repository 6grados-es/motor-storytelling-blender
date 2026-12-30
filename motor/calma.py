"""Quita el parpadeo del grano entre fotos rodadas con pocas muestras. No usa la tarjeta gráfica ni Blender.

    calma.py CRUDAS SALIDA N        espera a que vayan saliendo las N fotos de CRUDAS y deja las buenas en SALIDA

Cada foto se ha rodado de verdad: aquí no se inventa ninguna. A cada una se le suma lo que ya se veía en sus vecinas (dos antes y dos después), llevado a su sitio con el flujo óptico y solo donde casa. Así 8 muestras se ven tan quietas como 32, y donde algo cambia (una sombra que cruza, algo que cae) manda la foto tal como se rodó.
"""
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import intermedias as I  # noqa: E402

ALCANCE, TOPE = 2, .035  # cuántas vecinas por lado; a partir de qué diferencia una vecina deja de contar (escala visual, de 0 a 1)


def mitad(im):
    """La foto a la mitad, en escala visual, y sus grises para el flujo."""
    q = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    return q, I.vista[q], I.gris(q)


def calma(fs, i, alcance=ALCANCE, tope=TOPE):
    """La foto `i` de `fs` (lista o diccionario de imágenes), sin parpadeo.
    Solo se corrigen las manchas que laten, de unos píxeles para arriba, y por eso la cuenta se hace a la mitad de tamaño: el detalle fino es siempre el de la foto rodada, sin tocar."""
    _, vo, go = mitad(fs[i])
    so = I.suave(vo, .8)
    suma, peso = vo.copy(), np.ones(go.shape, np.float32)
    for k in range(i - alcance, i + alcance + 1):
        if k == i or (k not in fs if isinstance(fs, dict) else not 0 <= k < len(fs)):
            continue
        _, v, g = mitad(fs[k])
        f = I.flujo(go, g, 0)
        w = I.lleva(v, f, 1, cv2.INTER_LINEAR)
        d = np.abs(I.suave(w, .8) - so).max(2)  # se compara algo borroso: el grano no cuenta, un borde que no casa sí
        p = (np.exp(-(I.suave(d, 1) / tope) ** 2 * 4) * I._dentro(f, 1)).astype(np.float32)
        suma += w * p[..., None]
        peso += p
    c = I.suave(suma / peso[..., None] - vo, 1.2)
    r = I.vista[fs[i]] + cv2.resize(c, fs[i].shape[1::-1], interpolation=cv2.INTER_LINEAR)
    return np.clip(cv2.multiply(r, r, scale=255) + .5, 0, 255).astype(np.uint8)


def una(a):
    crudas, sal, i, n = a
    o = sal / f"{i:04d}.png"
    if o.exists():
        return 0
    cv2.setNumThreads(1)
    nec = [k for k in range(i - ALCANCE, i + ALCANCE + 1) if 0 <= k < n]

    def cual(k):  # la cruda, o la buena si esa parte de la escena ya estaba rodada con el motor de antes
        return next((f for f in (crudas / f"{k:04d}.png", sal / f"{k:04d}.png") if f.exists()), None)
    t = time.time()
    while not all(cual(k) for k in nec):
        if (crudas / "para").exists() or time.time() - t > 7200:  # el rodaje se ha cortado: lo que falte se hará cuando siga
            return 0
        time.sleep(.3)
    t = time.time()
    im = calma({k: cv2.imread(str(cual(k))) for k in nec}, i)
    q = sal / f".{i:04d}.png"
    cv2.imwrite(str(q), im, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    q.replace(o)
    return time.time() - t


def tira(crudas, sal, n, procesos=2):
    crudas, sal = Path(crudas), Path(sal)
    sal.mkdir(parents=True, exist_ok=True)
    with mp.get_context("spawn").Pool(procesos) as p:
        r = p.map(una, [(crudas, sal, i, n) for i in range(n)], chunksize=1)
    ya = sum((sal / f"{i:04d}.png").exists() for i in range(n))
    if ya == n:
        for i in range(n):  # las crudas ya no hacen falta
            (crudas / f"{i:04d}.png").unlink(missing_ok=True)
    print(f"   calma: {ya} de {n} fotos, {sum(r) / max(1, n):.2f} s de procesador cada una", flush=True)
    return ya < n


if __name__ == "__main__":
    sys.exit(tira(sys.argv[1], sys.argv[2], int(sys.argv[3])))
