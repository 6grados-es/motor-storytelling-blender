"""logo_nuevo.py IMAGEN MARCA [--ficha "#F3E3C2"] [--dibujo "#1B1916"] [--claro]
Aprende el logo de una marca que no viene hecha, para tallarlo en las escenas y colgarlo en el gancho. IMAGEN: el logo oficial en PNG, con el fondo transparente o liso, de 500 px o más, sin texto alrededor.
Se queda con la forma (un solo color). `--ficha` es el color de la pieza de detrás y `--dibujo` el del logo. `--claro` si el logo es claro sobre fondo oscuro.
No se dibuja a ojo ni de memoria: si no hay un PNG oficial, se le pide a la persona o se deja la marca sin logo y se dice."""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).resolve().parent.parent / "piezas/datos"


def forma(im, claro=False):
    """[[(x, y)…]…] entre −0,5 y 0,5, con la y hacia arriba. Los huecos van como un contorno más."""
    if im.ndim == 3 and im.shape[2] == 4 and im[..., 3].min() < 200:
        m = im[..., 3]
    else:
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY) if im.ndim == 3 else im
        borde = np.median(np.r_[g[0], g[-1], g[:, 0], g[:, -1]])
        m = np.clip(np.abs(g.astype(float) - borde) * 2, 0, 255).astype(np.uint8)
        if claro:
            m = np.clip((g.astype(float) - borde) * 2, 0, 255).astype(np.uint8)
    k = 1600 / max(m.shape)
    m = cv2.GaussianBlur(cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)
    C, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    C = [c for c in C if cv2.contourArea(c) > 120]
    if not C:
        raise SystemExit("no veo ningún dibujo en esa imagen: ¿el logo es claro sobre oscuro? Prueba con --claro, o con un PNG de fondo transparente")
    P = np.concatenate(C)[:, 0]
    a, b = P.min(0), P.max(0)
    lado = float((b - a).max())
    return [[(round(float(x - (a[0] + b[0]) / 2) / lado, 4), round(float((a[1] + b[1]) / 2 - y) / lado, 4)) for x, y in cv2.approxPolyDP(c, 1.1, True)[:, 0]] for c in C]


def main(f, marca, ficha="#F3E3C2", dibujo="#1B1916", claro=False):
    marca = re.sub(r"[^a-z0-9]", "", marca.lower())
    im = cv2.imread(str(Path(f).expanduser()), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise SystemExit(f"no puedo abrir {f}. Tiene que ser un PNG o un JPG (un SVG se pasa antes a PNG)")
    F = forma(im, claro)
    L, E = D / "logos.json", D / "estilos.json"
    q = json.loads(L.read_text())
    q[marca] = F
    L.write_text(json.dumps(q))
    e = json.loads(E.read_text()) if E.exists() else {}
    e[marca] = [ficha, dibujo, .74, 1, 1]
    E.write_text(json.dumps(e, indent=1))
    v = np.full((640, 640, 3), 255, np.uint8)
    cv2.fillPoly(v, [np.array([(320 + x * 560, 320 - y * 560) for x, y in c], np.int32) for c in F], (30, 30, 30))
    o = D.parent / "_pruebas" / f"logo-{marca}.png"
    o.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(o), v)
    print(f"{marca}: {len(F)} trazos, {sum(map(len, F))} puntos. Ábrelo y compáralo con el oficial: {o}\nYa vale en clava(gorro, \"{marca}\"), tallado(\"{marca}\"), logos=(\"{marca}\",) y logo=(\"{marca}\", \"palabra\")")


if __name__ == "__main__":
    A = sys.argv[1:]
    o = {k: A[A.index("--" + k) + 1] for k in ("ficha", "dibujo") if "--" + k in A}
    s = [x for i, x in enumerate(A) if not x.startswith("--") and (i == 0 or A[i - 1] not in ("--ficha", "--dibujo"))]
    if len(s) != 2:
        raise SystemExit(__doc__)
    main(*s, **o, claro="--claro" in A)
