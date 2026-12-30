"""un_foto.py VIDEO TRAMO HOOK SALIDA.jpg SEG...   pinta solo esos fotogramas de un tramo, con la receta de esa versión."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "motor"))
import cv2, numpy as np, guion, monta, multiplica
v, tr, h, sal, *S = sys.argv[1:]
M = monta.Mesa(v); V = M.v; R = multiplica.receta(V, int(h))
T = tr
F = [np.asarray(M.fotograma(T, round(float(x) * 30), R)) for x in S]
F = [f[0] if f.ndim == 4 else f for f in F]
cv2.imwrite(sal, cv2.hconcat([cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA) for f in F]))
