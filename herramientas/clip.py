"""clip.py VIDEO HOOK SEGUNDOS SALIDA.mp4 [VIDEO_MONTADO]: el arranque de una versión, con su receta y su sonido, para juzgar un gancho sin montar el vídeo entero. Deja al lado `SALIDA.jpg`, un fotograma cada 0,2 s hasta el segundo 3,4.
Con VIDEO_MONTADO, solo pinta los trozos que tocan el gancho y lo demás lo coge de ese vídeo ya montado (`salida/…/_piezas`). Lo pintado se queda en `salida/_clips/`: con `PEGA=1` se vuelve a pegar sin pintar."""
import fcntl
import multiprocessing as mp
import os
import subprocess
import sys
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "motor"))
import audio  # noqa: E402
import guion  # noqa: E402
import monta  # noqa: E402
import multiplica  # noqa: E402

if __name__ == "__main__":
    n, h, seg, sal = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4]).resolve()
    v, L = guion.carga(n), "ABCDE"[int(sys.argv[2]) - 1]
    R = multiplica.receta(v, h)
    S, voces = multiplica.reparto(v, h, R)
    N = min(len(S), round(seg * 30))
    corre = lambda *a: subprocess.run([str(x) for x in a], check=True)
    d = CASA / "salida/_clips" / f"{n}-{L}"
    d.mkdir(parents=True, exist_ok=True)
    X = [(x, min(N, x + 60)) for x in range(0, N, 60)]
    ya = {}
    if len(sys.argv) > 5:
        ya = {x: CASA / "salida" / sys.argv[5] / "_piezas" / f"{L}-{x:05d}.mp4" for x, _ in X if S[x][0] == "cuerpo" or x >= 60 and all(t == "cuerpo" for t, _ in S[x:x + 60])}
        g = sum(t != "cuerpo" for t, _ in S)
        ya = {x: q for x, q in ya.items() if x >= g and q.exists()}
    with open(CASA / ".turno-pinta", "w") as turno:
        audio.mezcla(v, h, d / "s.wav", R=R, voces=voces, fotogramas=len(S))
        pinto = [(x, y) for x, y in X if x not in ya and not (os.environ.get("PEGA") and (d / f"{x:05d}.mp4").exists())]
        fcntl.flock(turno, fcntl.LOCK_EX)
        with mp.get_context("spawn").Pool(2) as p:
            r = p.map(monta.trozo, [(n, None, 0, 0, d / f"{x:05d}.mp4", 14, (R, S[x:y])) for x, y in pinto], chunksize=1)
    if f := sorted({q for _, z in r for q in z}):
        print("OJO, sin rodar:", ", ".join(f))
    (d / "l.txt").write_text("".join(f"file '{ya.get(x) or d / f'{x:05d}.mp4'}'\n" for x, _ in X))
    corre("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", d / "l.txt", "-i", d / "s.wav", "-t", f"{N / 30:.3f}", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", f"afade=t=out:st={N / 30 - .25:.3f}:d=0.25", "-movflags", "+faststart", sal)
    corre("ffmpeg", "-v", "error", "-y", "-t", 3.45, "-i", sal, "-vf", "fps=5,scale=270:-2,tile=9x2:padding=4", "-frames:v", 1, "-q:v", 3, sal.with_suffix(".jpg"))
    print(f"{len(pinto)} trozos pintados, {len(ya)} del ya montado: {sal}")
