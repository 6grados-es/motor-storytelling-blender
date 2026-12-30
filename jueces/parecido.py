"""Cuánto se parecen entre sí las cinco versiones ya sacadas: las diez parejas, en los mismos instantes del cuerpo.   python jueces/parecido.py VIDEO
Es la medida del chat de edición. Orientativa, sin umbral oficial: en los dibujados del 27-12 la pareja más parecida da de 16 a 20 (sobre 255) y la media de 26 a 31. Más es más distinto."""
import itertools
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "motor"))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import guion  # noqa: E402
import multiplica as Q  # noqa: E402

n = sys.argv[1]
v = guion.carga(n)
if len(v.hooks) < 2:
    raise SystemExit(f"{n} solo tiene una versión: no hay con qué compararla")
N = round(v.total * 30) - round(v.empalme * 30)
U = range(20, N - 20, 40)


def lee(h):
    S = Q.reparto(v, h)[0]
    k = np.array([i if t == "cuerpo" else -999 for t, i in S])
    c, o = cv2.VideoCapture(str(CASA / f"salida/{n}/entrega/{n}-{Q.LETRAS[h - 1]}.mp4")), []
    for u in U:
        c.set(1, int(np.argmin(abs(k - u))))
        o.append(cv2.resize(c.read()[1], (270, 480), interpolation=cv2.INTER_AREA).astype(int))
    return o


with ThreadPoolExecutor(3) as p:
    F = dict(zip((Q.LETRAS[h - 1] for h in v.hooks), p.map(lee, v.hooks)))
tot = []
for a, b in itertools.combinations(F, 2):
    d = np.mean([np.abs(x - y).mean() for x, y in zip(F[a], F[b])])
    m = np.mean([min(np.abs(x - y).mean(), np.abs(x - y[:, ::-1]).mean()) for x, y in zip(F[a], F[b])])
    tot.append((d, m))
    print(f"  {a}{b}  {d:5.1f}   con el espejo deshecho {m:5.1f}")
print("media %.1f y %.1f · la pareja más parecida %.1f y %.1f" % (*np.mean(tot, 0), *np.min(tot, 0)))
