"""Lo que cambia de un ordenador a otro, y solo aquí. En un Mac con chip de Apple todo es como siempre; en Windows y en los demás se resuelve lo mismo por otro camino.

    suave(n)      delante de una orden larga, para que no frene el ordenador      memoria()   tanto por ciento de memoria libre
    ffmpeg(a)     la orden de ffmpeg, con el codificador que haya aquí            vive(pid)   ¿sigue abierto ese programa?
    enlaza(de, a) el mismo fichero en dos sitios, sin copiarlo
"""
import ctypes
import os
import platform
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

WIN, MAC = sys.platform == "win32", sys.platform == "darwin"
CHIP = MAC and platform.machine() == "arm64" and os.environ.get("EQUIPO") != "otro"  # EQUIPO=otro: hace como que no lo es, para probarlo
VISION = MAC and os.environ.get("EQUIPO") != "otro"  # la visión de macOS, que saca la silueta: también en los Mac con Intel
NOMBRE = "este Mac" if MAC else "este PC"


def hdr(curva):
    """Un vídeo en HDR (el iPhone graba así de serie), a color normal. En macOS lo hace el propio sistema; fuera, con esa misma conversión medida color a color y guardada en una tabla."""
    t = Path(__file__).resolve().parent.parent / f"corte/hdr-{'pq' if curva == 'smpte2084' else 'hlg'}.cube"
    f = str(t).replace("\\", "/").replace("'", "'\\\\\\''").replace(":", "\\:")
    b = "flags=accurate_rnd+full_chroma_int+bicubic"
    return (f"scale=in_color_matrix=bt2020:in_range=tv:out_range=pc:{b},format=gbrp16le,lut3d=file='{f}':interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv:{b},format=yuv420p,"
            "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv")


def suave(n):
    return [] if WIN else ["nice", "-n", str(n)]


def memoria():
    if WIN:
        class M(ctypes.Structure):
            _fields_ = [("largo", ctypes.c_ulong), ("carga", ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in ("total", "libre", "pag", "pagl", "vir", "virl", "ext")]
        m = M()
        m.largo = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return round(100 * m.libre / m.total)
    m = re.search(r"percentage: (\d+)", subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout)
    return int(m[1]) if m else 0


def vive(pid):
    """En Windows `os.kill(pid, 0)` no pregunta: manda un Ctrl+C."""
    if not WIN:
        try:
            os.kill(int(pid), 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        return True
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False
    c = ctypes.c_ulong()
    k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(c))
    k.CloseHandle(ctypes.c_void_p(h))
    return c.value == 259


def pregunta(pid):
    """Como `os.kill(pid, 0)`: no hace nada, y da ProcessLookupError si ese programa ya no está."""
    if not vive(pid):
        raise ProcessLookupError(pid)


def deja(t, f):
    """Pone el fichero recién hecho `t` en el sitio de `f`. En Windows no se puede si otro proceso tiene `f` abierto: entonces ya está hecho, y sobra el nuevo."""
    try:
        t.replace(f)
    except PermissionError:
        if not (WIN and f.exists()):
            raise
        t.unlink(missing_ok=True)


def enlaza(de, a):
    de, a = Path(de).resolve(), Path(a)
    if a.is_symlink() or a.is_file():
        a.unlink()
    if not WIN:
        a.symlink_to(de)
    elif de.is_dir():
        import _winapi
        _winapi.CreateJunction(str(de), str(a))
    else:
        try:
            os.link(de, a)
        except OSError:  # en otro disco no se puede
            shutil.copy2(de, a)


@lru_cache
def tarjeta():
    """¿Hay una NVIDIA que guarde vídeo? Se prueba de verdad: que ffmpeg la conozca no quiere decir que esté."""
    if MAC:
        return False
    return not subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "color=black:s=640x640:r=30:d=0.2", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True).returncode


def _h264(calidad=None):
    if tarjeta():
        return ["h264_nvenc", "-preset", "p5"] + (["-rc", "vbr", "-cq", str(calidad), "-b:v", "0"] if calidad else [])
    return ["libx264", "-preset", "veryfast"] + (["-crf", str(calidad)] if calidad else [])


def ffmpeg(a):
    """La misma orden, sin lo que solo tienen los Mac con chip de Apple."""
    a = [str(x) for x in a]
    if CHIP:
        return a
    sal, i = [], 0
    while i < len(a):
        x, y = a[i], a[i + 1] if i + 1 < len(a) else ""
        if x == "-hwaccel" and y == "videotoolbox" or x == "-hwaccel_output_format" and y.startswith("videotoolbox") or x == "-tag:v" and y == "hvc1":
            i += 2
        elif x == "-c:v" and y in ("h264_videotoolbox", "hevc_videotoolbox"):  # los planos de trabajo también en H.264: aquí se abre mucho antes
            q = next((a[k + 1] for k in range(i, len(a) - 1) if a[k] == "-q:v"), None)
            sal += ["-c:v", *_h264(None if q is None else 14 if int(q) >= 70 else 18)]
            i += 2
        elif x == "-q:v" and any("videotoolbox" in z for z in a):
            i += 2
        else:
            sal.append(x)
            i += 1
    return sal
