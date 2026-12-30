"""solo_gancho.py VIDEO HOOK CARPETA: vuelve a pintar SOLO los trozos de esa versión que tocan el gancho y los pega a los demás, que son los del vídeo aprobado, con su mismo sonido (se copia, no se rehace).
Para cambiar un gancho sin que se mueva nada más. Pide que el gancho dure lo mismo que antes. Lo deja en `salida/VIDEO/CARPETA/`, y comprueba que lo que no es gancho es igual fotograma a fotograma."""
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

corre = lambda *a: subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout


def huellas(f, desde):
    """La huella de cada fotograma de `f` a partir del `desde`."""
    o = corre("ffmpeg", "-v", "error", "-i", f, "-map", "0:v", "-vf", f"select=gte(n\\,{desde})", "-fps_mode", "passthrough", "-f", "framemd5", "-")
    return [x.split(",")[-1].strip() for x in o.splitlines() if not x.startswith("#")]


if __name__ == "__main__":
    n, h, c = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    L, v = "ABCDE"[h - 1], guion.carga(n)
    R = multiplica.receta(v, h)
    S, _ = multiplica.reparto(v, h, R)
    d, G = CASA / "salida" / n, sum(t == f"hook{h}" for t, _ in S)
    viejo, piezas, sal = d / "entrega" / f"{n}-{L}.mp4", d / "_piezas", d / c
    m = int(corre("ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", viejo).strip().strip(","))
    if m != len(S):
        raise SystemExit(f"el aprobado tiene {m} fotogramas y ahora salen {len(S)}: el sonido no casaría")
    (sal / "_trozos").mkdir(parents=True, exist_ok=True)
    X = range(0, G, 60)
    turno = open(CASA / ".turno-pinta", "w")
    fcntl.flock(turno, fcntl.LOCK_EX)
    t = time.time()
    with mp.get_context("spawn").Pool(2) as p:
        r = p.map(monta.trozo, [(n, None, 0, 0, sal / "_trozos" / f"{L}-{x:05d}.mp4", 14, (R, S[x:x + 60])) for x in X], chunksize=1)
    if f := sorted({q for _, z in r for q in z}):
        raise SystemExit(f"sin rodar: {', '.join(f)}")
    lista = sal / "_trozos" / f"{L}.txt"
    lista.write_text("".join(f"file '{(sal / '_trozos' if x in X else piezas) / f'{L}-{x:05d}.mp4'}'\n" for x in range(0, len(S), 60)))
    corre("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", lista, "-i", viejo, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", "-map_metadata", -1, sal / viejo.name)
    print(f"{len(X)} trozos pintados en {time.time() - t:.0f} s: {sal / viejo.name}")
    a, b = huellas(viejo, len(X) * 60), huellas(sal / viejo.name, len(X) * 60)
    print(f"desde el segundo {len(X) * 2}: {len(a)} fotogramas del aprobado y {len(b)} del nuevo,", "IDÉNTICOS" if a == b else "DISTINTOS")
    s = lambda f: corre("ffmpeg", "-v", "error", "-i", f, "-map", "0:a", "-c", "copy", "-f", "md5", "-").strip()
    print("sonido", "IDÉNTICO" if s(viejo) == s(sal / viejo.name) else "DISTINTO")
