"""Corre dentro de Blender. Monta UNA escena de un vídeo y la fotografía.  Lo llama `./maqueta`, no se lanza a mano.

  blender -b --factory-startup -P rodar.py -- {json}        o, si el encargo está en un fichero, -- @trabajo.json

Es el `motor/rodar.py` del 27-12 más la función `fuera()`, que solo corre si esto no es un Mac: elige la tarjeta (OptiX, y CUDA si no hay). En el Mac hace lo mismo que el de siempre.
Muestras, color, quitarruido y todo lo demás lo sigue poniendo `taller.py`, el mismo fichero en los dos sitios.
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
import taller as T  # noqa: E402

q = json.loads(Path(sys.argv[-1][1:]).read_text() if sys.argv[-1].startswith("@") else sys.argv[-1])


def fuera():
    """En una máquina alquilada: la tarjeta NVIDIA en vez de Metal, y nada de seguir a medias. Sin tarjeta se para: rodar con el procesador sería pagar por nada."""
    import inspect
    p = T.bpy.context.preferences.addons["cycles"].preferences
    tipo = None
    for x in ("OPTIX", "CUDA"):
        try:
            if any(d.type == x for d in p.get_devices_for_type(x) or ()):
                tipo = x
                break
        except Exception as e:  # sin las bibliotecas de NVIDIA de ese tipo
            print("sin", x, e, flush=True)
    if tipo is None:
        raise RuntimeError("esta máquina no tiene ninguna tarjeta que Blender vea (ni OptiX ni CUDA)")
    x = inspect.getsource(T.limpia)
    if x.count('"METAL"') != 2:
        raise RuntimeError("`taller.limpia` ha cambiado: hay que volver a mirar cómo se elige la tarjeta")
    exec(compile(x.replace('"METAL"', repr(tipo)), "limpia", "exec"), T.__dict__)  # la misma función, con otra tarjeta
    print("TARJETA", tipo, ", ".join(d.name for d in p.get_devices_for_type(tipo) if d.type == tipo), flush=True)

    q["fichero"], q["sal"] = (str(Path(q[k]).resolve()) for k in ("fichero", "sal"))
    # Una pieza mira si un fichero existe y, si no, sigue sin él. Si es de los que se quedaron en el Mac, eso cambiaría la imagen sin avisar.
    raiz = AQUI.parent
    falta = {str(raiz / l) for l in (raiz / "no-subido.txt").read_text().splitlines()}
    for nombre in ("exists", "is_file"):
        def mira(self, *a, _de=getattr(Path, nombre), **k):
            hay = _de(self, *a, **k)
            if not hay and str(self) in falta:
                raise RuntimeError(f"Error: esta escena usa {self} y no se ha subido")
            return hay
        setattr(Path, nombre, mira)


if sys.platform != "darwin":
    fuera()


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
T.bpy.context.scene.render.use_persistent_data = False
# 27-12-2026: con la memoria entre fotos, Cycles deja sin luz a lo que acaba de pararse (un muñeco negro a manchas, vídeos 113 y 111). Sin ella cada foto tarda seis veces más, y es lo único que lo quita del todo.
# Probado y NO vale: más muestras, sin árbol de luces, BVH dinámico, y un doble de cada objeto por instancia (arregla unos y deja otros).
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
            os.kill(int(x.name), 0)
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
