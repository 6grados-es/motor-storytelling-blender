"""negros.py VIDEO [VIDEO…]   Busca en las fotos rodadas algo que se queda negro una, dos o tres fotos y vuelve: el fallo de luz de Blender con lo que acaba de pararse. saltos.py enseña los cambios
bruscos; esto, solo lo que se apaga y se enciende, que es lo que en un vídeo se ve como un parpadeo. Deja revision-multiplicar/negros-NUM.jpg (antes, durante, después). No decide: se mira."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

CASA = Path(__file__).resolve().parent.parent


def mide(d):
    fs = sorted(d.glob("[0-9]*.png"))
    G = [cv2.blur(cv2.resize(cv2.imread(str(f), cv2.IMREAD_REDUCED_GRAYSCALE_8), (68, 120), interpolation=cv2.INTER_AREA).astype(np.float32), (3, 3)) for f in fs]
    q = []
    for k in (1, 2, 3):
        for i in range(1, len(G) - k):
            a, z = G[i - 1], G[i + k]
            hueco = np.minimum(a, z) - np.max(G[i:i + k], 0)  # lo que es más oscuro que antes y que después
            hueco[np.max(G[i:i + k], 0) > 45] = 0             # y además casi negro
            hueco[np.abs(a - z) > 30] = 0                     # y vuelve a como estaba
            q.append((float(np.sort(hueco.ravel())[-12:].mean()), d.name, str(fs[i - 1]), str(fs[i]), str(fs[i + k]), k))
    return sorted(q, reverse=True)[:2]


if __name__ == "__main__":
    N = json.loads((CASA / "numeros.json").read_text())
    for v in sys.argv[1:]:
        D = [d for d in sorted((CASA / "rodaje" / v).iterdir()) if d.is_dir() and d.name[0] != "_"]
        with Pool(4) as p:
            R = sorted((r for q in p.map(mide, D) for r in q), reverse=True)[:12]
        print(N.get(v, v), " · ".join(f"{r[1]} {Path(r[3]).stem} {r[0]:.0f}" for r in R[:6]), flush=True)
        T = []
        for r in R:
            t = np.hstack([cv2.resize(cv2.imread(x), (150, 266), interpolation=cv2.INTER_AREA) for x in r[2:5]])
            cv2.putText(t, f"{r[1]} {Path(r[3]).stem} {r[0]:.0f}", (5, 16), 0, .5, (0, 255, 255), 1)
            T.append(t)
        o = CASA / "revision-multiplicar" / f"negros-{N.get(v, v)}.jpg"
        o.parent.mkdir(exist_ok=True)
        print('  La hoja, en', o); cv2.imwrite(str(o), np.vstack([np.hstack(T[k:k + 4]) for k in range(0, 12, 4)]) if len(T) == 12 else np.vstack(T))
