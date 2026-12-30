"""saltos.py VIDEO [ESCENA…]   Busca en las fotos ya rodadas un trozo que cambia de luz de golpe (un muñeco que se queda negro, una pieza que desaparece): el cambio de una foto a la siguiente, por cuadros, contra lo que se mueve esa escena.
Deja revision-multiplicar/saltos-NUM.jpg con la foto de antes y la de después de los peores. No decide: se mira."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

CASA = Path(__file__).resolve().parent.parent


def mide(d):
    fs = sorted(d.glob("[0-9]*.png"))
    G = [cv2.resize(cv2.imread(str(f), cv2.IMREAD_REDUCED_COLOR_8), (45, 80), interpolation=cv2.INTER_AREA).astype(np.float32) for f in fs]
    q = []
    for i in range(1, len(G)):
        a, b = (cv2.blur(x, (5, 5)) for x in (G[i - 1], G[i]))
        q.append(np.abs(a - b).mean(2).max())
    q = np.array(q)
    med = np.median(q) + 1
    return [(float(q[i]), float(q[i] / med), d.name, str(fs[i]), str(fs[i + 1])) for i in np.argsort(-q)[:3]]


if __name__ == "__main__":
    v, *es = sys.argv[1:]
    D = [d for d in sorted((CASA / "rodaje" / v).iterdir()) if d.is_dir() and d.name[0] != "_" and (not es or d.name in es)]
    with Pool(4) as p:
        R = [r for q in p.map(mide, D) for r in q[:1 if not es else 3]]
    R.sort(key=lambda r: -r[1])
    f = []
    for m, r, n, a, b in R[:16]:
        print(f"{n:14} {Path(a).stem} a {Path(b).stem}  cambio {m:5.1f}  {r:4.1f} veces lo suyo")
        x = np.hstack([cv2.resize(cv2.imread(q, cv2.IMREAD_REDUCED_COLOR_4), (180, 320)) for q in (a, b)])
        cv2.putText(x, f"{n} {Path(b).stem}", (4, 14), 0, .45, (0, 255, 255), 1, cv2.LINE_AA)
        f.append(x)
    f += [np.zeros_like(f[0])] * (-len(f) % 4)
    n = json.loads((CASA / "numeros.json").read_text()).get(v, v)
    o = CASA / f"revision-multiplicar/saltos-{n}.jpg"
    o.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(o), np.vstack([np.hstack(f[i:i + 4]) for i in range(0, len(f), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(o)
