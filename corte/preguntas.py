"""Las preguntas que el corte le hace a Claude: qué tramos entran. Dos maneras, y elige sola:

  1. Si en este ordenador está la orden `claude` y con sesión, se lo pregunta ella y sigue.
  2. Si no, deja la pregunta escrita en `preguntas/` y para. El Claude que está editando la lee, escribe su respuesta (solo el JSON) al lado y vuelve a lanzar la misma orden, que sigue por donde iba.

Cada respuesta se guarda con su pregunta: relanzar no vuelve a preguntar lo ya contestado. PREGUNTA_A_MANO=1 fuerza la segunda.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CARPETA = [None]  # la del vídeo: la pone corta.py
SISTEMA = "Eres el editor de un vídeo corto. Haz exactamente lo que pide el mensaje y contesta solo con lo que pide."
_SIN = [False]


def _orden():
    return shutil.which("claude") or next((str(p) for p in (Path.home() / ".local/bin/claude", Path.home() / ".local/bin/claude.exe", Path("/opt/homebrew/bin/claude"), Path.home() / ".claude/local/claude") if p.exists()), None)


def _json(t):
    m = re.search(r"\{[\s\S]*\}", t or "")
    return json.loads(m.group(0), strict=False)


def _claude(prompt):
    c = _orden()
    if not c or os.environ.get("PREGUNTA_A_MANO") or _SIN[0]:
        return None
    base = [c, "-p", "--output-format", "json", "--model", os.environ.get("MODELO_CORTE") or "opus"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    for o in (base + ["--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands", "--system-prompt", SISTEMA, "--tools", ""], base):
        try:
            r = subprocess.run(o, input=prompt, capture_output=True, text=True, timeout=600, cwd=tempfile.gettempdir(), env=env)
            s = json.loads(r.stdout)
            if isinstance(s, dict) and s.get("result") and not s.get("is_error"):
                return str(s["result"])
        except (ValueError, OSError, subprocess.TimeoutExpired):
            pass
    _SIN[0] = True
    return None


def pregunta(prompt, nombre="corte"):
    """El JSON de la respuesta. Si no hay quien conteste, deja la pregunta escrita y para con el código 3."""
    d = CARPETA[0] / "preguntas"
    d.mkdir(parents=True, exist_ok=True)
    k = hashlib.sha1(prompt.encode()).hexdigest()[:10]
    q, r = d / f"{nombre}-{k}.pregunta.txt", d / f"{nombre}-{k}.respuesta.json"
    q.write_text(prompt)
    if r.exists():
        try:
            return _json(r.read_text())
        except (ValueError, AttributeError) as e:
            raise SystemExit(f"{r} no es un JSON ({e}): corrígelo y vuelve a lanzar la misma orden")
    p = prompt
    for _ in range(2):
        t = _claude(p)
        if t is None:
            break
        try:
            x = _json(t)
            r.write_text(json.dumps(x, ensure_ascii=False, indent=1))
            return x
        except (ValueError, AttributeError) as e:
            p = prompt + f"\n\nTu respuesta anterior no se pudo leer como JSON ({e}). Devuelve solo el JSON, y dentro de los textos cita con «», nunca con comillas dobles."
    print(f"\nPREGUNTA PARA TI, el Claude que edita. Lee entero {q}\ny escribe tu respuesta, solo el JSON que pide, en {r}\nDespués lanza otra vez la misma orden: sigue por donde iba.", flush=True)
    time.sleep(.1)
    sys.exit(3)
