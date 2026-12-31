"""En Windows, Python lee los textos con la letra de cada país y las tildes salen mal. Aquí se vuelve a abrir en UTF-8, y encuentra el ffmpeg de esta carpeta. El instalador lo copia al Python del motor."""
import os
import sys

if sys.platform == "win32":
    _p = os.path.join(os.path.dirname(sys.prefix), "programas", "ffmpeg", "bin")
    if os.path.isdir(_p) and _p not in os.environ["PATH"]:
        os.environ["PATH"] = _p + os.pathsep + os.environ["PATH"]
    if not sys.flags.utf8_mode and not os.environ.get("PYTHONUTF8") and not sys.flags.ignore_environment:
        import subprocess
        os._exit(subprocess.call([sys.executable, *sys.orig_argv[1:]], env={**os.environ, "PYTHONUTF8": "1"}))
