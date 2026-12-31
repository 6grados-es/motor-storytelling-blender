"""Corre dentro de Blender. Monta UNA escena de un vídeo y la fotografía.  Lo llama `./maqueta`, no se lanza a mano.

  blender -b --factory-startup -P rodar.py -- {json}
"""
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
import equipo  # noqa: E402
import taller as T  # noqa: E402

q = json.loads(sys.argv[-1])


class Momento:
    """Lo que la escena sabe del vídeo: cuánto dura (`dura`, en segundos) y cuándo se dice cada palabra, contado desde que la escena empieza."""

    def __init__(self, dura, palabras):
        self.dura, self.palabras, self.n = dura, palabras, round(dura * T.FPS)

    def en(self, palabra, vez=1, si_no=None):
        k = [t for p, t in self.palabras if p.lower().strip(".,¿?¡!:;") == palabra.lower()]
        if len(k) < vez:
            if si_no is not None:
                return si_no
            raise SystemExit(f"en esta escena no se dice «{palabra}» {vez} vez/veces. Se dice: {[p for p, _ in self.palabras]}")
        return k[vez - 1]


sp = importlib.util.spec_from_file_location("escenas", q["fichero"])
m = importlib.util.module_from_spec(sp)
s = T.limpia()
sp.loader.exec_module(m)
T.calidad(q["ancho"], q["muestras"])
t = time.time()
getattr(m, q["escena"])(Momento(q["dura"], q["palabras"]))
print("MONTADA", round(time.time() - t, 1), "s", flush=True)
sal = Path(q["sal"])
sal.mkdir(parents=True, exist_ok=True)
if q.get("blend"):
    T.bpy.ops.wm.save_as_mainfile(filepath=str(sal / "escena.blend"))
T.MOTAS = q.get("motas", False)


def esperan():
    """¿Hay alguien en la cola con una prueba corta? Entonces este rodaje se aparta: lo que falte se rueda en el arranque siguiente."""
    for x in Path(q["cola"]).glob("[0-9]*") if q.get("cola") else ():
        try:
            equipo.pregunta(int(x.name))
            return True
        except OSError:
            pass


for k, f in enumerate(q["fotogramas"]):
    if k >= 8 and esperan():
        print("CEDO", f, flush=True)
        break
    o = sal / f"{f:04d}.png"
    if o.exists() and not q.get("otra"):
        continue
    t = time.time()
    T.suelta(o.with_name(f".{f:04d}.png"), f + 1)
    o.with_name(f".{f:04d}.png").replace(o)
    print("FOTO", f, round(time.time() - t, 2), flush=True)
