"""figura.py VIDEO...  dónde está la figura de cada escena rodada (lo nítido y lo que tiene color), en tanto por uno del cuadro. Lo guarda en videos/VIDEO/figuras.json y una hoja con las cajas para mirarla"""
import json, sys
from concurrent.futures import ThreadPoolExecutor as T
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "motor"))
import cv2, numpy as np, guion
cv2.setNumThreads(1)
C = Path(__file__).resolve().parent.parent
def caja(a):
    n, p, q = a
    d = C / "rodaje" / n / q
    fs = sorted(d.glob("[0-9]*.png"))
    if not fs: return None
    i0 = max(0, round((p.ini - p.rodado[0] + p.k.get("desde", 0)) * 30)); i1 = min(len(fs) - 1, i0 + round(p.dura * 30))
    i0 = min(i0, i1); X = []; E = np.zeros((320, 180), np.float32); im = None
    for i in np.linspace(i0, i1, 6).astype(int):
        x = cv2.imread(str(fs[i])); y = cv2.resize(x, (360, 640), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(y, cv2.COLOR_BGR2GRAY).astype(np.float32)
        e = np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.5))
        s = cv2.cvtColor(y, cv2.COLOR_BGR2HSV); rojo = ((s[..., 1] > 150) & (s[..., 2] > 70) & ((s[..., 0] < 9) | (s[..., 0] > 172))).astype(np.float32) * 9
        e = cv2.resize(cv2.GaussianBlur(np.maximum(e, rojo), (0, 0), 3), (180, 320), interpolation=cv2.INTER_AREA)
        E = np.maximum(E, e)
        if i == i0 or im is None or abs(i - (i0 + i1) / 2) < abs(k - (i0 + i1) / 2): im, k = y, i
    m = E > max(1.6, .28 * np.percentile(E, 99.5))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
    if not m.any(): return im, [.1, .3, .9, .95]
    c, r = m.sum(0).cumsum(), m.sum(1).cumsum()
    f = lambda z, a, L: float(np.searchsorted(z, a * z[-1]) / L)
    return im, [round(z, 3) for z in (f(c, .01, 180), f(r, .01, 320), min(1, f(c, .99, 180) + .006), min(1, f(r, .99, 320) + .004))]
for n in sys.argv[1:]:
    v = guion.carga(n); L, O, F = [], {}, []
    for t, x in v.tramos.items():
        for p in x.planos:
            if p.clase == "escena": L.append((n, p, p.k.get("usa", p.nombre), t))
    with T(3) as e: R = list(e.map(caja, [q[:3] for q in L]))
    for (_, p, q, t), r in zip(L, R):
        if not r: continue
        im, b = r; O[f"{t}/{p.nombre}"] = b; im = im.copy()
        cv2.rectangle(im, (int(b[0] * 360), int(b[1] * 640)), (int(b[2] * 360), int(b[3] * 640)), (0, 255, 0), 3)
        l = p.k.get("pos") or p.k.get("titulo", (.5, .45))[:2]; cv2.circle(im, (int(l[0] * 360), int(l[1] * 640)), 9, (255, 200, 0), -1)
        cv2.putText(im, f"{t[:5]}{t[-1]} {p.nombre}", (8, 28), 0, .75, (0, 0, 0), 5); cv2.putText(im, f"{t[:5]}{t[-1]} {p.nombre}", (8, 28), 0, .75, (0, 255, 255), 2)
        F.append(cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA))
    f = C / "videos" / n / "figuras.json"  # lo puesto a mano (`_corta`, `_fijo`) se queda
    O.update({k: x for k, x in (json.loads(f.read_text()) if f.exists() else {}).items() if k[0] == "_"})
    f.write_text(json.dumps(O, indent=1, ensure_ascii=False))
    (C / "revision-multiplicar").mkdir(exist_ok=True)
    while len(F) % 11: F.append(np.zeros_like(F[0]))
    cv2.imwrite(str(C / "revision-multiplicar" / f"figuras-{n}.jpg"), np.vstack([np.hstack(F[i:i + 11]) for i in range(0, len(F), 11)]), [1, 82])
    print(n, len(O), "escenas medidas. La hoja, en", C / f"revision-multiplicar/figuras-{n}.jpg", flush=True)
