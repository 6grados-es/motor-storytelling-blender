"""Lo que un juez necesita de una versión, ya masticado:  mide.py VIDEO.mp4 CARPETA
hojas de 1 foto cada 0,5 s, los cortes con el fotograma de antes y el de después, y el sonido medido."""
import json, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np
cv2.setNumThreads(2)
f, d = Path(sys.argv[1]), Path(sys.argv[2])
d.mkdir(parents=True, exist_ok=True)
v = cv2.VideoCapture(str(f)); fps = v.get(5); N = int(v.get(7))
mini, prev, cortes, quieto, q0, luz = [], None, [], [], 0, []
tira = []
n = 0
while True:
    ok, im = v.read()
    if not ok: break
    p = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(cv2.resize(p, (54, 96), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    luz.append(g.mean() / 255)
    if prev is not None:
        dif = np.abs(g - prev[0]).mean()
        if dif > 17: cortes.append((n, prev[1], p))
        quieto.append(dif)
    prev = (g, p)
    if n % round(fps / 2) == 0:
        c = p.copy(); cv2.putText(c, f"{n / fps:.1f}", (4, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); mini.append(c)
    n += 1
for k in range(0, len(mini), 24):
    q = mini[k:k + 24]; q += [q[0] * 0] * (24 - len(q))
    cv2.imwrite(str(d / f"hoja-{k // 24 + 1}.jpg"), np.vstack([np.hstack(q[i:i + 8]) for i in range(0, 24, 8)]), [1, 88])
q = []
for n0, a, b in cortes:
    c = np.hstack([a, b]); cv2.putText(c, f"corte {n0 / fps:.2f}", (4, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); q.append(c)
for k in range(0, len(q), 12):
    z = q[k:k + 12]; z += [z[0] * 0] * (12 - len(z))
    cv2.imwrite(str(d / f"cortes-{k // 12 + 1}.jpg"), np.vstack([np.hstack(z[i:i + 4]) for i in range(0, 12, 4)]), [1, 88])
T = [0] + [c[0] / fps for c in cortes] + [N / fps]
pl = np.diff(T)
corre, peor = 0, (0, 0)
for i, x in enumerate(quieto):
    corre = corre + 1 if x < .25 else 0
    if corre > peor[0]: peor = (corre, i)
s = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr[-900:]
r = dict(dura=round(N / fps, 2), fps=fps, planos_por_minuto=round(len(pl) / (N / fps) * 60, 1), plano_medio=round(float(pl.mean()), 2), plano_mas_corto=round(float(pl.min()), 2), plano_mas_largo=round(float(pl.max()), 2), cortes=[round(x, 2) for x in T[1:-1]], luz_media=round(float(np.mean(luz)), 2), mas_tiempo_casi_quieto=f"{peor[0] / fps:.2f} s, acaba en {peor[1] / fps:.2f}", quieto_mas_largo=round(peor[0] / fps, 2), lufs=float(re.findall(r"I:\s+(-?[\d.]+)", s)[-1]), pico=float(re.findall(r"Peak:\s+(-?[\d.]+)", s)[-1]), mbps=round(f.stat().st_size * 8 / (N / fps) / 1e6, 1))
(d / "medidas.json").write_text(json.dumps(r, indent=1, ensure_ascii=False)); print(json.dumps(r, ensure_ascii=False))
