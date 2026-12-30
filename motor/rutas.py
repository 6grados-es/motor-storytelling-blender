"""El ÚNICO sitio con rutas. Todo lo demás las pide aquí, así que en un Mac nuevo no hay nada que tocar.

Todo va dentro de esta misma carpeta. Lo que pesa (vídeos, rodaje, salida, objetos bajados) va a `taller/`. Si el disco del Mac va justo, se manda a un SSD con `ajustes.json`:

    {"taller": "/Volumes/MI-SSD/storytelling"}

    .venv/bin/python motor/rutas.py            enseña lo que resuelve en este Mac         .venv/bin/python motor/rutas.py PY   solo esa
"""
import json
import os
import shutil
import sys
from pathlib import Path

CODIGO = Path(__file__).resolve().parent.parent
CONFIG = CODIGO / "ajustes.json"
try:
    CFG = json.loads(CONFIG.read_text())
except FileNotFoundError:
    CFG = {}
except ValueError as e:
    raise SystemExit(f"{CONFIG} no se puede leer ({e}): arréglalo o bórralo")
CASA = Path(os.environ.get("SV_CASA") or CFG.get("taller") or CODIGO / "taller").expanduser()  # lo que pesa
CORTES = CASA / "cortes"  # el vídeo cortado: lo deja `./maqueta corta` y el resto solo lo lee
PY = CODIGO / ".venv/bin/python"
OIDO = CODIGO / ".venv-oido/bin/python"  # el que escucha (mlx-whisper), aparte
CORTE = CODIGO / "corte"
BOLI_MOTOR = CODIGO / "voz"  # la voz, los niveles, las canciones y las comprobaciones finales
TANDA = CODIGO / "voz"  # la receta de las versiones
CANCIONES = Path(CFG.get("canciones") or CODIGO / "canciones").expanduser()
_blender = [os.environ.get("BLENDER"), CFG.get("blender"), "/Applications/Blender.app/Contents/MacOS/Blender", str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender")]
BLENDER = next((x for x in _blender if x and Path(x).exists()), _blender[2])
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(globals()[sys.argv[1]])
    else:
        for k in ("CODIGO", "CASA", "CORTES", "PY", "OIDO", "CANCIONES", "BLENDER", "FFMPEG"):
            v = globals()[k]
            print(f"{k:10} {v}{'' if Path(v).exists() else '   (no está)'}")
