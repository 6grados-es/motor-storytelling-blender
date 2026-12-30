"""apagones.py VIDEO [ESCENA…] [--borra]: busca fotos rodadas en las que algo sale NEGRO un instante y en la de antes y la de después no (con poca memoria, a la gráfica se le cae una textura: la ficha del 109).
Con `--borra` quita esas fotos para que `./maqueta rueda` las repita, que es lo único que hace falta: a la segunda salen bien."""
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

CASA = Path(__file__).resolve().parent.parent
AN = 270


def lee(f):
    im = cv2.imread(str(f), cv2.IMREAD_REDUCED_COLOR_4)
    return cv2.resize(im, (AN, AN * 16 // 9), interpolation=cv2.INTER_AREA).max(2).astype(np.int16)


def mira(d):
    F = sorted(f for f in d.glob("[0-9]*.png"))
    if len(F) < 3:
        return d, []
    I, mal = [lee(f) for f in F], []
    for k in range(len(F)):
        a, b = (I[k - 1], I[k + 1]) if 0 < k < len(F) - 1 else (I[1], I[2]) if k == 0 else (I[k - 1], I[k - 2])
        q = ((I[k] < 22) & (np.minimum(a, b) - I[k] > 34) & (np.abs(a - b) < 26)).astype(np.uint8)  # y las dos de al lado, iguales entre sí: así un corte o algo que pasa deprisa no cuenta
        q = cv2.erode(q, np.ones((3, 3), np.uint8))  # los bordes de lo que se mueve no cuentan: solo manchas
        n = int(q.sum())
        if n > 110:
            mal.append((F[k], n))
    return d, mal


if __name__ == "__main__":
    v, *E = [a for a in sys.argv[1:] if not a.startswith("--")]
    D = [d for d in sorted((CASA / "rodaje" / v).iterdir()) if d.is_dir() and d.name[0] != "_" and (not E or d.name in E)]
    T = 0
    with Pool(4) as p:
        for d, mal in p.imap(mira, D):
            for f, n in mal:
                T += 1
                print(f"{d.name} {f.name}: mancha negra de {n} puntos" + (" · borrada, a repetir" if "--borra" in sys.argv else ""))
                if "--borra" in sys.argv:
                    f.unlink()
    print(f"{v}: {len(D)} escenas, {T} fotos con un apagón")
