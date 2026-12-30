"""marcos.py VIDEO...  cómo queda encuadrada cada escena en las cinco versiones, sin letra (el punto es donde va): una fila por versión. Rápido: solo lee una foto por escena"""
import sys
from concurrent.futures import ThreadPoolExecutor as T
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "motor"))
import cv2, numpy as np, guion, multiplica as m
C = Path(__file__).resolve().parent.parent; w, h = 126, 224
for n in sys.argv[1:]:
    v = guion.carga(n); R = {i: m.receta(v, i) for i in v.hooks}; se = set(getattr(v, "se_lee", ()))
    def una(a):
        t, k, p = a; q = p.k.get("usa", p.nombre); fs = sorted((C / "rodaje" / n / q).glob("[0-9]*.png"))
        if not fs: return t, [np.zeros((h, w, 3), np.uint8)] * len(R)
        i = min(len(fs) - 1, max(0, round((p.ini - p.rodado[0] + p.k.get("desde", 0) + p.dura * .6) * 30)))
        im = cv2.resize(cv2.imread(str(fs[i])), (w * 2, h * 2), interpolation=cv2.INTER_AREA); o = []
        for r in ([R[int(t[4:])]] if t.startswith("hook") else R.values()):
            z, x, y = m.marco(v, t, k, p, r, .6); g = r["espejo"] and not ({p.nombre, q} & se)
            f = cv2.warpAffine(im, np.float32([[z, 0, x * w * 2], [0, z, y * h * 2]]), (w * 2, h * 2)); l = p.k.get("pos") or p.k.get("titulo", (.5, .45))[:2]
            cv2.circle(f, (int(l[0] * w * 2), int(l[1] * h * 2)), 6, (255, 200, 0), -1)
            f = np.ascontiguousarray(f[:, ::-1]) if g else f
            cv2.putText(f, f"{p.nombre} {z:.2f}", (4, 16), 0, .5, (0, 0, 0), 3); cv2.putText(f, f"{p.nombre} {z:.2f}", (4, 16), 0, .5, (0, 255, 255), 1); o.append(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA))
        return t, o
    L = [(t, k, p) for t, x in v.tramos.items() for k, p in enumerate(x.planos) if p.clase == "escena"]
    with T(4) as e: Q = list(e.map(una, L))
    c = [o for t, o in Q if t == "cuerpo"]; g = [o[0] for t, o in Q if t != "cuerpo"]
    A = np.vstack([np.hstack([o[i] for o in c]) for i in range(len(R))]); g += [np.zeros((h, w, 3), np.uint8)] * (max(0, len(c) - len(g)))
    (C / "revision-multiplicar").mkdir(exist_ok=True); print(C / f"revision-multiplicar/marcos-{m.numero(v)}.jpg"); cv2.imwrite(str(C / "revision-multiplicar" / f"marcos-{m.numero(v)}.jpg"), np.vstack([A, np.hstack(g[:len(c)])]), [1, 84]); print(n, len(c), flush=True)
