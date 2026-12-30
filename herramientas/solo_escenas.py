"""solo_escenas.py VIDEO HOOK ESCENA...: tras retocar la letra o el espejo de unas escenas, vuelve a pintar solo los trozos de dos segundos en los que salen y cierra la primera otra vez (sonido, comprobaciones y copia para el móvil). Lo demás no se toca."""
import fcntl
import multiprocessing as mp
import subprocess
import sys
import time
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "motor"))
import guion  # noqa: E402
import monta  # noqa: E402
import multiplica  # noqa: E402

if __name__ == "__main__":
    n, h, E = sys.argv[1], int(sys.argv[2]), set(sys.argv[3:])
    v, L = guion.carga(n), "ABCDE"[h - 1]
    if no := E - {e.nombre for e in v.lista}:
        raise SystemExit(f"no hay escena {', '.join(no)}")
    R = multiplica.receta(v, h)
    S, _ = multiplica.reparto(v, h, R)
    d = CASA / "salida" / n / "_piezas"

    def sale(t, i):
        T = v.tramos[t]
        f = round(T.ini * 30) + i
        p = next(q for q in reversed(T.planos) if round(q.ini * 30) <= f)
        return p.clase == "escena" and p.nombre in E
    X = [x for x in range(0, len(S), 60) if any(sale(*q) for q in S[x:x + 60])]
    if falta := [x for x in range(0, len(S), 60) if not (d / f"{L}-{x:05d}.mp4").exists()]:
        raise SystemExit(f"faltan {len(falta)} trozos: esa versión no está pintada")
    t = time.time()
    with open(CASA / ".turno-pinta", "w") as turno:
        fcntl.flock(turno, fcntl.LOCK_EX)
        with mp.get_context("spawn").Pool(2) as p:
            r = p.map(monta.trozo, [(n, None, 0, 0, d / f"{L}-{x:05d}.mp4", 14, (R, S[x:x + 60])) for x in X], chunksize=1)
    if f := sorted({q for _, z in r for q in z}):
        raise SystemExit(f"sin rodar: {', '.join(f)}")
    print(f"{len(X)} trozos de {len(range(0, len(S), 60))} en {time.time() - t:.0f} s", flush=True)
    subprocess.run([sys.executable, "-B", str(CASA / "motor/saca.py"), "cierra", n, "a=primera", str(h)], check=True)
