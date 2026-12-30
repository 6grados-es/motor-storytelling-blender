"""Corre en la máquina alquilada: quita el parpadeo del grano de UNA escena ya rodada entera, con el mismo `calma.una` del motor. No borra las crudas.   limpia_alli.py CRUDAS SALIDA N"""
import multiprocessing as mp
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calma  # noqa: E402

if __name__ == "__main__":
    crudas, sal, n = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    hay = lambda d: all((d / f"{i:04d}.png").exists() for i in range(n))
    if not hay(crudas):
        print("A MEDIAS")
        sys.exit(0)
    sal.mkdir(parents=True, exist_ok=True)
    t = time.time()
    if not hay(sal):
        with mp.get_context("spawn").Pool(10) as p:
            p.map(calma.una, [(crudas, sal, i, n) for i in range(n)], chunksize=1)
    print("LIMPIA" if hay(sal) else "FALTAN", round(time.time() - t, 1))
