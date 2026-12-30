"""Las canciones de quien edita: los .mp3 (o .m4a, .wav) que deje en `canciones/`. Ninguna viene con el motor, porque son de sus autores. Sin ellas el vídeo sale entero, solo con la voz y los efectos.

`canciones/canciones.json` (opcional) dice algo más de cada una, por su nombre de fichero:   {"mi-cancion": {"entra": [12.5], "favorita": true, "estilo": "clásica", "no": false}}
"""
import functools
import json
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "motor"))
import rutas  # noqa: E402

CASA = rutas.CASA


def ficha():
    f = rutas.CANCIONES / "canciones.json"
    return json.loads(f.read_text()) if f.exists() else {}


@functools.lru_cache(None)
def _dura(f, mt):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip() or 0)


def canciones():
    """([las que hay], [las que faltan])."""
    X, o = ficha(), []
    for f in sorted(q for q in rutas.CANCIONES.glob("*") if q.suffix.lower() in (".mp3", ".m4a", ".wav", ".aac")):
        q = X.get(f.stem, {})
        d = _dura(str(f), f.stat().st_mtime_ns)
        if d >= 20 and not q.get("no"):
            o.append(dict(id=f.stem, nombre=q.get("nombre", f.stem), artista=q.get("artista", ""), genero=q.get("estilo"), familia=q.get("estilo", f.stem), dur=d, mp3=str(f)))
    return o, []


def receta():
    import receta_multiplicar as M
    return M


def musica():
    return rutas.CANCIONES
