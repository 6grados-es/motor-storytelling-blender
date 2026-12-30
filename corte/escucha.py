"""El oído: Whisper large-v3 en la gráfica de este Mac (mlx-whisper). Sin cuentas y sin red una vez instalado. Todo lo oído queda en caché, así que repetir un corte no vuelve a oír nada.

    escucha.oir(bruto, a, b)  ->  {"texto", "palabras": [[palabra, desde, hasta], …]}, en segundos del bruto
"""
import atexit
import fcntl
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "motor"))
import rutas  # noqa: E402

MODELOS = {"local-v3": "mlx-community/whisper-large-v3-mlx", "local-turbo": "mlx-community/whisper-large-v3-turbo"}  # v3 oye los «¿vale?» sueltos de los bordes que turbo se come
CACHE = Path(os.environ.get("ESCUCHA_CACHE") or rutas.CASA / "escuchas.json")
IDIOMA = rutas.CFG.get("idioma", "es")
PISTA = [None]  # los nombres propios que se dicen, para que los escriba bien: lo pone corta.py
TRABAJADOR = r"""
import json, os, sys
import mlx.core as mx, mlx_whisper as MW
mx.set_cache_limit(256 * 2 ** 20)  # sin esto se queda con 5 GB aunque no los use
for linea in sys.stdin:
    q = json.loads(linea)
    try:
        d = MW.transcribe(q["audio"], path_or_hf_repo=q["modelo"], language=q["idioma"], initial_prompt=q["pista"], condition_on_previous_text=False, word_timestamps=True, verbose=None)
        ps = d.get("segments") or []
        r = {"texto": " ".join(p["text"].strip() for p in ps), "palabras": [[w["word"].strip(), float(w["start"]), float(w["end"])] for p in ps for w in (p.get("words") or []) if w["word"].strip()]}
    except Exception as e:
        r = {"error": f"{type(e).__name__}: {e}"}
    mx.clear_cache()
    print(json.dumps(r, ensure_ascii=False), flush=True)
"""
_P, _C = [None], {"mt": None, "d": {}}


class NoOye(RuntimeError):
    pass


def _lee():
    try:
        mt = CACHE.stat().st_mtime_ns
    except OSError:
        return {}
    if _C["mt"] != mt:
        try:
            _C.update(mt=mt, d=json.loads(CACHE.read_text()))
        except ValueError:
            _C.update(mt=mt, d={})
    return _C["d"]


def _guarda(k, r):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{CACHE}.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        d = {**_lee(), k: r}
        t = CACHE.with_name(f".{CACHE.name}.{os.getpid()}")
        t.write_text(json.dumps(d, ensure_ascii=False, indent=0))
        t.replace(CACHE)


def _pide(q):
    for vez in range(3):  # la gráfica a veces está ocupada: se vuelve a intentar con el programa recién abierto
        if not _P[0] or _P[0].poll() is not None:
            if not rutas.OIDO.exists():
                raise NoOye("falta el oído: ./maqueta instala")
            _P[0] = subprocess.Popen([str(rutas.OIDO), "-I", "-c", TRABAJADOR], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env={**os.environ, "HF_HUB_OFFLINE": "0" if vez == 2 else "1"})
            atexit.register(lambda p=_P[0]: p.poll() is None and p.kill())
        try:
            _P[0].stdin.write(json.dumps(q) + "\n")
            _P[0].stdin.flush()
            r = json.loads(_P[0].stdout.readline() or '{"error": "se ha cerrado"}')
        except (OSError, ValueError) as e:
            r = {"error": str(e)}
        if "error" not in r:
            return r
        _P[0].kill()
        _P[0] = None
    raise NoOye(f"el oído ha fallado tres veces: {r['error'][:200]}")


def oir(bruto, a, b, motor="local-v3"):
    bruto = str(bruto)
    k = f"{os.path.basename(bruto)}|{os.path.getsize(bruto)}|{a:.3f}|{b:.3f}|{motor}|{IDIOMA}" + (f"|{PISTA[0]}" if PISTA[0] else "")
    if (r := _lee().get(k)) is not None:
        return r
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "a.wav")
        subprocess.run([rutas.FFMPEG, "-nostdin", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", bruto, "-vn", "-ac", "1", "-ar", "16000", f], check=True)
        r = _pide({"audio": f, "modelo": MODELOS[motor], "idioma": IDIOMA, "pista": PISTA[0]})
    r = {"texto": r["texto"].strip(), "palabras": [[w, round(x + a, 3), round(y + a, 3)] for w, x, y in r["palabras"]]}
    _guarda(k, r)
    return r
