"""simula.py VIDEO SALIDA.jpg [CUANTOS]  las cinco versiones con el motor de ahora, sin montarlas: parecido por parejas y una hoja (una fila por versión)"""
import itertools, multiprocessing as mp, sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "motor"))
import cv2, numpy as np
def una(a):
    import monta, multiplica
    cv2.setNumThreads(1); n, h, i = a; M = monta.mesa(n)
    return h, i, cv2.resize(M.fotograma("cuerpo", i, multiplica.receta(M.v, h)), (270, 480), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    import monta
    n, sal, c = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20
    M = monta.Mesa(n); HS = M.v.hooks; C = M.v.tramos["cuerpo"]; b = round(C.ini * 30); N = M.n("cuerpo"); ps = C.planos
    if len(HS) < 2: raise SystemExit(f"{n} solo tiene una versión: no hay con qué compararla")
    e = [p for p in ps if p.clase == "escena"]; q = [p for p in ps if p.clase == "persona"]
    t = lambda L, k: [L[int((i + .5) * len(L) / k)] for i in range(min(k, len(L)))]
    J = sorted({round((p.ini + p.fin) * 15) - b for p in t(e, round(c * .55)) + t(q, c - round(c * .55))})
    J = [min(N - 1, j) for j in J]
    with mp.get_context("spawn").Pool(5) as P: R = {(h, i): x for h, i, x in P.imap_unordered(una, [(n, h, i) for i in J for h in HS], chunksize=5)}
    T = []
    for x, y in itertools.combinations(HS, 2):
        d = np.mean([np.abs(R[x, i].astype(int) - R[y, i]).mean() for i in J]); m = np.mean([min(np.abs(R[x, i].astype(int) - R[y, i]).mean(), np.abs(R[x, i].astype(int) - R[y, i][:, ::-1]).mean()) for i in J]); T.append((d, m)); print("ABCDE"[x - 1] + "ABCDE"[y - 1], f"{d:.1f} {m:.1f}", end=" · ")
    print(f"\n{n}: media %.1f y %.1f, la más parecida %.1f y %.1f" % (*np.mean(T, 0), *np.min(T, 0)))
    cv2.imwrite(sal, np.vstack([np.hstack([cv2.resize(R[h, i], (150, 267), interpolation=cv2.INTER_AREA) for i in J]) for h in HS]), [1, 86])
