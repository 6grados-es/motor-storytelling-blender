"""¿Está este ordenador listo? Dice qué hay, qué falta y cómo se arregla. No instala ni cambia nada.      ./maqueta comprueba"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "motor"))
import equipo as Q  # noqa: E402
import rutas as R  # noqa: E402

falta = []


def di(bien, que, arreglo="", obliga=True):
    print(f"  {'bien  ' if bien else 'FALTA ' if obliga else 'aviso '} {que}" + ("" if bien else f"\n          → {arreglo}"))
    if not bien and obliga:
        falta.append(que)


r = lambda *a: subprocess.run([str(x) for x in a], capture_output=True, text=True)
print(f"Motor storytelling Blender en {Q.NOMBRE}")
if Q.WIN:
    v = r("nvidia-smi", "-L").stdout.strip().split("\n")[0] if shutil.which("nvidia-smi") else ""
    di(v, v.split("(UUID")[0].strip() or "tarjeta NVIDIA", "sin ella funciona, pero cortar y grabar las escenas tarda muchísimo más", obliga=False)
else:
    di(Q.MAC and Q.platform.machine() == "arm64", "Mac con chip de Apple", "Blender ya no funciona en los Mac con Intel")
di(shutil.which("ffmpeg"), "ffmpeg", "./maqueta instala")
if Q.MAC:
    di(shutil.which("swiftc"), "las herramientas de Apple", "xcode-select --install")
di(r(R.PY, "-c", "import cv2, numpy, scipy, PIL").returncode == 0, "las cuentas de imagen y sonido", "./maqueta instala")
b = r(R.BLENDER, "--version").stdout.split("\n")[0] if Path(R.BLENDER).exists() else ""
di(b, b or "Blender", "./maqueta instala")
di(not b or b.startswith("Blender 5.3"), "la versión de Blender (los vídeos de referencia van con la 5.3)", "con otra puede cambiar algo la imagen: mira una escena antes de rodar", obliga=False)
di(R.OIDO.exists() and r(R.OIDO, "-I", "-c", "import mlx_whisper" if Q.CHIP else "import faster_whisper").returncode == 0, "el oído, para cortar sin fallos", "./maqueta instala")
for d in ("cortes", "videos", "rodaje", "salida", "activos"):
    di((AQUI / d).is_dir(), f"la carpeta {d}", "./maqueta instala (¿está conectado el disco?)")
di(Q.WIN or (AQUI / "tipos/HelveticaBold-local.ttf").exists(), "la letra de los letreros", "./maqueta instala")
L = [(t, n) for l in (AQUI / "activos.txt").read_text().splitlines() if l and l[0] != "#" for t, *q in [l.split()] for n in q]
sin = [n for t, n in L if not (AQUI / "activos" / {"luz": f"luces/{n}.hdr", "modelo": f"modelos/{n}", "textura": f"texturas/{n}", "sitio": f"sitios/{n}.jpg"}[t]).exists()]
di(not sin, f"los objetos y las texturas libres ({len(L)})", f"faltan {len(sin)}: ./maqueta instala")
q = r(R.PY, "-B", "-c", f"import sys; sys.path[:0] = [{str(AQUI / 'motor')!r}, {str(AQUI / 'corte')!r}]; import nativo, monta, multiplica, audio, corta, revisa; print('va')")
di("va" in q.stdout, "el motor arranca", (q.stderr.strip().splitlines() or ["?"])[-1])
q = r(R.PY, "-B", AQUI / "corte/pruebas_corte.py")
di(q.returncode == 0, q.stdout.strip().splitlines()[-1] if q.returncode == 0 and q.stdout.strip() else "las pruebas del corte", (q.stdout + q.stderr).strip()[-300:])
n = len([f for f in R.CANCIONES.glob("*") if f.suffix.lower() in (".mp3", ".m4a", ".wav", ".aac")]) if R.CANCIONES.exists() else 0
di(n, f"tus canciones ({n})", "deja en canciones/ los .mp3 que tengas permiso de usar. Sin ellas el vídeo sale igual, solo con la voz y los efectos", obliga=False)
di(shutil.which("claude"), "la orden claude (el corte le pregunta sola)", "no hace falta: el corte deja la pregunta escrita y la contesta el Claude con el que estás hablando", obliga=False)
libre = shutil.disk_usage(R.CASA if R.CASA.exists() else Path.home()).free / 1e9
di(libre > 25, f"sitio: {libre:.0f} GB libres en {R.CASA}", 'un vídeo ocupa de 5 a 10 GB. Para usar un SSD, crea ajustes.json con {"taller": "/Volumes/MI-SSD/storytelling"} y repite ./maqueta instala', obliga=libre < 8)
lib = Q.memoria()
di(lib >= 35, f"memoria libre: {lib} %", "por debajo del 35 % el rodaje espera: cierra programas", obliga=False)
print("\nLISTO. Dile a Claude: «edita este vídeo», y arrástrale el fichero" if not falta else f"\nFALTA: {len(falta)}")
sys.exit(bool(falta))
