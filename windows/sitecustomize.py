"""En Windows, Python lee los textos con la letra de cada país y las tildes salen mal. Aquí se vuelve a abrir en UTF-8, encuentra el ffmpeg de esta carpeta y deja que OpenCV abra ficheros en rutas con tildes o eñes, que solo no sabe. El instalador lo copia al Python del motor."""
import os
import sys

if sys.platform == "win32":
    _p = os.path.join(os.path.dirname(sys.prefix), "programas", "ffmpeg", "bin")
    if os.path.isdir(_p) and _p not in os.environ["PATH"]:
        os.environ["PATH"] = _p + os.pathsep + os.environ["PATH"]
    if not sys.flags.utf8_mode and not os.environ.get("PYTHONUTF8") and not sys.flags.ignore_environment:
        import subprocess
        os._exit(subprocess.call([sys.executable, *sys.orig_argv[1:]], env={**os.environ, "PYTHONUTF8": "1"}))

    class _Cv2:
        """Cuando alguien importe cv2, le cambia las funciones que abren ficheros por otras que leen y escriben con Python."""

        @classmethod
        def find_spec(cls, nombre, ruta=None, objetivo=None):
            if nombre != "cv2":
                return None
            import importlib.util
            sys.meta_path.remove(cls)
            sp = importlib.util.find_spec("cv2")
            carga = sp.loader.exec_module

            def ejecuta(m):
                carga(m)
                import numpy as np
                lee, escribe = m.imread, m.imwrite

                def imread(f, *a, **k):
                    if str(f).isascii():
                        return lee(str(f), *a, **k)
                    return m.imdecode(np.fromfile(str(f), np.uint8), *(a or (k.get("flags", m.IMREAD_COLOR),))) if os.path.isfile(str(f)) else None

                def imwrite(f, im, *a, **k):
                    if str(f).isascii():
                        return escribe(str(f), im, *a, **k)
                    va, b = m.imencode(os.path.splitext(str(f))[1], im, *a, **k)
                    if va:
                        b.tofile(str(f))
                    return va
                m.imread, m.imwrite = imread, imwrite
            sp.loader.exec_module = ejecuta
            return sp
    sys.meta_path.insert(0, _Cv2)
