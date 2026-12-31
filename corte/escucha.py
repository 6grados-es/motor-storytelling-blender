"""El oído: Whisper large-v3 en este ordenador, sin cuentas y sin red una vez instalado. En un Mac con chip de Apple va en su gráfica (mlx-whisper); en Windows y en los demás, con faster-whisper, en la tarjeta NVIDIA si la hay y si no en el procesador. Todo lo oído queda en caché, así que repetir un corte no vuelve a oír nada.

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

MODELOS = {"local-v3": ("mlx-community/whisper-large-v3-mlx", "Systran/faster-whisper-large-v3"),  # v3 oye los «¿vale?» sueltos de los bordes que turbo se come
           "local-turbo": ("mlx-community/whisper-large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo")}
CACHE = Path(os.environ.get("ESCUCHA_CACHE") or rutas.CASA / "escuchas.json")
IDIOMA = rutas.CFG.get("idioma", "es")
PISTA = [None]  # los nombres propios que se dicen, para que los escriba bien: lo pone corta.py
TRABAJADOR = r"""
import json, os, sys
try:
    if os.environ.get("OIDO") == "ct2":
        raise ImportError
    import mlx.core as mx, mlx_whisper as MW
    mx.set_cache_limit(256 * 2 ** 20)  # sin esto se queda con 5 GB aunque no los use

    def oye(q):
        d = MW.transcribe(q["audio"], path_or_hf_repo=q["modelo"][0], language=q["idioma"], initial_prompt=q["pista"], condition_on_previous_text=False, word_timestamps=True, verbose=None)
        mx.clear_cache()
        ps = d.get("segments") or []
        return [p["text"] for p in ps], [(w["word"], w["start"], w["end"]) for p in ps for w in (p.get("words") or [])]
except ImportError:
    if sys.platform == "win32":  # las librerías de NVIDIA que se instalan con pip no están donde Windows las busca
        import glob, site
        for d in glob.glob(os.path.join(site.getsitepackages()[-1], "nvidia", "*", "bin")):
            os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    import faster_whisper.transcribe as FT
    from faster_whisper import WhisperModel
    M, RELLENA = {}, FT.pad_or_trim

    def abre(m, donde):
        if (m, donde) not in M:
            M.clear()  # uno a la vez: cada uno ocupa de 1,5 a 3 GB
            M[m, donde] = WhisperModel(m, device=donde, compute_type="float16" if donde == "cuda" else "int8", cpu_threads=int(os.environ.get("OIDO_HILOS") or 0))
        return M[m, donde]

    def onda(f):  # con el ffmpeg del motor: el lector de faster-whisper se rompe cada vez que cambia PyAV
        import numpy as np, subprocess
        o = subprocess.run([os.environ["ORDEN_FFMPEG"], "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], check=True, capture_output=True).stdout
        return np.frombuffer(o, np.int16).astype(np.float32) / 32768

    def con(q, donde):
        x = onda(q["audio"])
        # Whisper escucha siempre 30 s, aunque el trozo dure uno. Con el procesador eso es casi todo el tiempo: a los trozos cortos se les dan 10 s, y tarda la tercera parte
        largo = 1000 if donde == "cpu" and len(x) <= 8 * 16000 and not os.environ.get("OIDO_ENTERO") else 3000
        FT.pad_or_trim = lambda a, length=largo, **k: RELLENA(a, length, **k)
        ps, _ = abre(q["modelo"][1], donde).transcribe(x, language=q["idioma"], initial_prompt=q["pista"], condition_on_previous_text=False, word_timestamps=True, beam_size=1, best_of=5)
        ps = list(ps)
        return [p.text for p in ps], [(w.word, w.start, w.end) for p in ps for w in (p.words or [])]

    import ctranslate2
    DONDE = ["cuda"] if ctranslate2.get_cuda_device_count() else []

    def oye(q):
        if DONDE:
            try:
                return con(q, "cuda")
            except Exception as e:  # sin sitio en la tarjeta, o sin sus librerías: se oye igual, más despacio
                DONDE.clear(); M.clear(); print(f"la tarjeta no puede con el oído ({e}): sigo con el procesador", file=sys.stderr, flush=True)
        return con(q, "cpu")
for linea in sys.stdin:
    q = json.loads(linea)
    try:
        t, w = oye(q)
        r = {"texto": " ".join(x.strip() for x in t), "palabras": [[p.strip(), float(a), float(b)] for p, a, b in w if p.strip()]}
    except Exception as e:
        r = {"error": f"{type(e).__name__}: {e}"}
    print(json.dumps(r), flush=True)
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
            _P[0] = subprocess.Popen([str(rutas.OIDO), "-I", "-c", TRABAJADOR], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env={**os.environ, "ORDEN_FFMPEG": str(rutas.FFMPEG), "HF_HUB_OFFLINE": "0" if vez == 2 else "1"})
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


def calla():
    """Cierra el oído y suelta su memoria."""
    if _P[0] and _P[0].poll() is None:
        _P[0].kill()
    _P[0] = None


def palabras(audio, pista, motor="local-turbo"):
    """Un fichero de voz entero, palabra a palabra: [(palabra, desde, hasta)]. No se guarda en caché."""
    try:
        return _pide({"audio": str(audio), "modelo": MODELOS[motor], "idioma": IDIOMA, "pista": pista or None})["palabras"]
    finally:
        calla()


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
