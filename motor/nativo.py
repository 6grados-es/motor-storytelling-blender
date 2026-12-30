"""Las cuentas pesadas de pintar, en C (`nativo.m`). La primera vez que hace falta, el compilador del Mac lo convierte en una librería (un segundo) y se guarda en `rodaje/_color`, una por cada versión del código; las demás veces se abre y ya.

Dan lo mismo que las de OpenCV a las que sustituyen, punto por punto. Si en un Mac no hay compilador, o algo falla, `L` es None y `persona.py` y `monta.py` hacen la cuenta de siempre: sale igual, más despacio. `MOTOR_LENTO=1` lo apaga a mano, para comparar.
"""
import ctypes as C
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

CODIGO = Path(__file__).resolve().with_name("nativo.m")
GUARDA = Path(__file__).resolve().parent.parent / "rodaje/_color"
OPCIONES = ["-O3", "-mcpu=apple-m1", "-ffp-contract=off", "-fobjc-arc", "-fvisibility=hidden", "-Wno-deprecated-declarations", "-dynamiclib", "-lcompression"] + [x for f in ("Foundation", "AVFoundation", "CoreMedia", "CoreVideo", "CoreGraphics") for x in ("-framework", f)]
p, i, f, d, l = C.c_void_p, C.c_int, C.c_float, C.c_double, C.c_long
FIRMAS = dict(lleva=(i, p, i, i, l, p, i, i, p, i, i), abre=(p, C.c_char_p, i), cuadro=(i, p, i), cierra=(None, p), entero=(i, p, p), cara=(i, p, p, i, i, l, p, p, i, i, p, p),
              silueta=(i, p, i, i, l, p, i, i, p, i, p, p, p), luces=(i, p, p, p, p, i, i, p, p, p, p, p, p, p), compone=(i, p, p, p, p, p, i, i, f, p, i, i, p), nitida=(i, p, i, i, l, p, p, i, f, f, p, i, i), vuelca=(i, p, i, i, p, p, i, i, p),
              grano=(i, p, p, l, i, i, p), png_mide=(i, p, l, p, p), png=(i, p, l, p))


def abre():
    if os.environ.get("MOTOR_LENTO") or sys.platform != "darwin" or not CODIGO.exists():
        return None
    try:
        o = GUARDA / f"nativo-{hashlib.md5(CODIGO.read_bytes() + repr(OPCIONES).encode()).hexdigest()[:12]}.dylib"
        if not o.exists():
            o.parent.mkdir(parents=True, exist_ok=True)
            t = o.with_name(f".{os.getpid()}-{o.name}")  # si dos procesos lo hacen a la vez, cada uno el suyo y gana el último: son iguales
            subprocess.run(["clang", *OPCIONES, "-o", str(t), str(CODIGO)], check=True, capture_output=True, timeout=120)
            t.rename(o)
        L = C.CDLL(str(o))
        for n, (r, *a) in FIRMAS.items():
            getattr(L, n).restype, getattr(L, n).argtypes = r, a
        return L
    except Exception as e:  # sin esto se pinta igual, pero más despacio: que se sepa
        q = getattr(e, "stderr", b"") or b""
        print(f"OJO, sin las cuentas rápidas ({e} {q.decode(errors='replace')[:300]}): se pinta como antes", file=sys.stderr, flush=True)
        return None


def de(a):
    """Dónde empieza una matriz, para dársela a C."""
    return None if a is None else a.ctypes.data


def pesos(sigma):
    """Los pesos enteros con los que OpenCV desenfoca imágenes de 8 bits: (pesos que suman 256, cuántos a cada lado)."""
    n = round(sigma * 6 + 1) | 1
    x = np.arange(n) - (n - 1) / 2
    k, o, e = np.exp(-x * x / (2 * sigma * sigma)), np.zeros(n, np.uint16), 0.0
    k /= k.sum()
    for j in range(n // 2):
        v = k[j] * 256 + e
        o[j] = o[n - 1 - j] = int(np.rint(v))
        e = v - float(o[j])
    o[n // 2] = 256 - 2 * int(o[:n // 2].sum())
    return o, n // 2


def campana(sigma, cada=1):
    """Los pesos con los que OpenCV desenfoca con decimales, de la punta al centro. `cada`: para hacerlo encogido tantas veces, descontando lo que ya ensanchan el encoger y el estirar."""
    import cv2
    if cada == 1:
        n = round(sigma * 8 + 1) | 1
        return cv2.getGaussianKernel(n, sigma, cv2.CV_32F).ravel()[:n // 2 + 1]
    f = ((np.arange(cada) + .5) / cada - .5) % 1
    s = (sigma ** 2 - (cada ** 2 - 1) / 12 - (f * (1 - f)).mean() * cada ** 2) ** .5 / cada
    r = round(4 * sigma / cada)
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s))
    return (k / k.sum())[:r + 1].astype(np.float32)


def seguida(a, tipo):
    """La matriz tal cual si ya es de ese tipo y va seguida en memoria; si no, una copia que lo es."""
    return np.ascontiguousarray(a, tipo)


def png(fich):
    """Una foto del rodaje, igual que cv2.imread y en la tercera parte. None si no es de las nuestras."""
    if L is None:
        return None
    b = np.fromfile(fich, np.uint8)
    w, h = C.c_int(), C.c_int()
    if not L.png_mide(de(b), len(b), C.addressof(w), C.addressof(h)):
        return None
    o = np.empty((h.value, w.value, 3), np.uint8)
    return o if L.png(de(b), len(b), de(o)) else None


L = abre()
