"""mira_multi.py VIDEO SALIDA.jpg  mide en los cinco vídeos YA exportados que la multiplicación está puesta: mismo instante del cuerpo en las cinco"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor as T
sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "motor"))
import cv2, numpy as np, guion, multiplica as m
n, sal = sys.argv[1:3]; v = guion.carga(n); E = m.CASA / "salida" / n / (sys.argv[3] if len(sys.argv) > 3 else "entrega")
C = v.tramos["cuerpo"]; ini = round(C.ini * 30)
cara = [p for p in C.planos if type(p).__name__.lower().startswith("p") and not getattr(p, "escena", None)]
esc = [p for p in C.planos if p not in cara]
med = lambda p: round((p.ini + p.fin) * 15) - ini
q = lambda L, k: [L[int((i + .5) * len(L) / k)] for i in range(k)] if L else []
J = [(med(p), "cara") for p in q(cara, 4)] + [(med(p), "escena") for p in q(esc, 3)]
J.sort()
def una(h):
    S, voz = m.reparto(v, h); L = "ABCDE"[h - 1]; o = []; f = {t: i for i, t in reversed(list(enumerate(S)))}
    for j, _ in J:
        k = min((abs(b - j), i) for (t, b), i in f.items() if t == "cuerpo")[1]
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{k/30:.4f}", "-i", str(E / f"{n}-{L}.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        o.append(np.frombuffer(r, np.uint8).reshape(1920, 1080, 3))
    c = [i for i, (t, _) in enumerate(S) if t == "cuerpo"]
    return o, len(c) / 30, sum(k for _, k in voz)
HS = v.hooks
with T(5) as e: R = list(e.map(una, HS))
def sat(x):
    h = cv2.cvtColor(x[200:1500, 100:980], cv2.COLOR_BGR2HSV).astype(float); return h[..., 1].mean()
for i, h in enumerate(HS):
    r = m.receta(v, h); g = [k for k, (_, c) in enumerate(J) if c == "cara"]
    esp = []
    for k in range(len(J)):
        a, b = (cv2.cvtColor(cv2.resize(x, (108, 192)), cv2.COLOR_BGR2GRAY).astype(float) for x in (R[next((z for z, y in enumerate(HS) if not m.receta(v, y)["espejo"]), 0)][0][k], R[i][0][k]))
        cor = lambda u, w: np.corrcoef(u.ravel(), w.ravel())[0, 1]
        esp.append(cor(a, b[:, ::-1]) > cor(a, b))
    print(f"{'ABCDE'[h - 1]}: receta {r['num']} · volteado en {sum(esp)} de {len(J)} (toca {'sí' if r['espejo'] else 'no'}) · saturación medida {np.mean([sat(R[i][0][k]) for k in g]):.1f} (receta {r['sat']}) · cuerpo {R[i][1]:.2f} s, {R[i][2]} fotogramas de silencio quitados, velocidad {r['vel']}")
cv2.imwrite(sal, np.vstack([np.hstack([cv2.resize(x, (216, 384), interpolation=cv2.INTER_AREA) for x in r[0]]) for r in R]), [1, 88])
