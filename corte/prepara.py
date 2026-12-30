"""Prepara un vídeo ya cortado para montarlo: planos, silueta y cara por fotograma, voz y palabras con su segundo.

  python prepara.py CARPETA --video corte.mp4                      # un vídeo ya cortado (por ejemplo, exportado de otro editor)
  python prepara.py CARPETA --bruto DJI_0047.MP4 --cortes c.json   # el bruto y los trozos que se quedan: [{"in": s, "out": s}, …]
  python prepara.py CARPETA --bruto DJI_0047.MP4 --asas 9z 10a      # después: 20 fotogramas más de una toma, antes (a) o después (z)

Lo normal es no llamarlo a mano: `./maqueta corta` decide los trozos y lo llama. Los demás ganchos los prepara `prepara_hook`.

Las asas hacen falta donde la cámara pasa de una toma a otra (`Paso`): durante el movimiento se ven las dos y ninguna puede estar parada.

Los planos salen siempre a 1728x3072, 30 fotogramas y color normal (bt709): es lo que espera el motor. Un bruto de otro tamaño o en HDR se pasa a eso aquí.

Deja en CARPETA: tramos.json, planos/NN.mp4, mate/NN.gray y NN.txt, audio/corte.wav y palabras.json.
Las palabras hay que leerlas antes de montar: si alguna está mal oída, se corrige en `arregla(ws)` del guion visual.
"""
import argparse
import json
import os
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "motor")]
import rutas

FPS, ASA = 30, 20
PW, PH = 1728, 3072
OIR = """
import json, sys, mlx_whisper
r = mlx_whisper.transcribe(sys.argv[1], path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language=sys.argv[4], word_timestamps=True, condition_on_previous_text=False, initial_prompt=sys.argv[3] or None)
json.dump([dict(t=round(float(x["start"]), 2), f=round(float(x["end"]), 2), p=x["word"].strip()) for s in r["segments"] for x in s["words"]], open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
"""


def silueta():
    """El programa que saca la silueta y la cara (Vision, de macOS), compilado una vez en este Mac."""
    f, b = Path(__file__).with_name("silueta.swift"), rutas.CASA / "bin/silueta"
    if not b.exists() or b.stat().st_mtime < f.stat().st_mtime:
        if not shutil.which("swiftc"):
            raise SystemExit("Falta swiftc: xcode-select --install")
        b.parent.mkdir(parents=True, exist_ok=True)
        t = b.with_name(f"silueta-{os.getpid()}-{threading.get_ident()}")
        subprocess.run(["swiftc", "-O", str(f), "-o", str(t)], check=True, capture_output=True)
        t.replace(b)
    return b


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)


@lru_cache
def entrada(F):
    """Lo que hay que hacerle a este bruto antes de cortarlo: (órdenes de ffmpeg delante, filtro). Uno de 1728x3072 en color normal pasa tal cual."""
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", str(F)], capture_output=True, text=True, check=True).stdout)["streams"][0]
    w, h = q["width"], q["height"]
    if any(abs(int(d.get("rotation", 0))) % 180 == 90 for d in q.get("side_data_list", [])):
        w, h = h, w
    if w > h:
        print(f"OJO: {Path(F).name} está en horizontal ({w}x{h}): se queda con el centro, y la persona puede salirse")
    if min(w, h) < PW:
        print(f"OJO: {Path(F).name} mide {min(w, h)} de ancho y los planos son de {PW}: se estira, y el fichero que se publica saldrá igual de blando que él")
    pre, f = [], []
    if q.get("color_transfer") in ("arib-std-b67", "smpte2084"):  # HDR (el iPhone lo graba así de serie): lo pasa a color normal el propio macOS
        pre = ["-init_hw_device", "videotoolbox=vt", "-filter_hw_device", "vt"]
        f = ["format=p010le", "hwupload", "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709", "hwdownload", "format=p010le", "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709"]
    if (w, h) != (PW, PH):
        f.append(f"scale={PW}:{PH}:force_original_aspect_ratio=increase:flags=lanczos,crop={PW}:{PH},setsar=1")
    return pre, ",".join(f + [f"fps={FPS}"])


def plano(F, ini, n, B, nombre):
    """Un trozo del bruto con su silueta y la caja de la cara, fotograma a fotograma."""
    v = B / f"planos/{nombre}.mp4"
    pre, filtro = entrada(F)
    ff(*pre, "-ss", f"{ini:.4f}", "-t", f"{n / FPS + .2:.3f}", "-i", F, "-map", "0:v:0", "-vf", filtro, "-frames:v", n, "-c:v", "hevc_videotoolbox", "-q:v", 72, "-tag:v", "hvc1", v)
    subprocess.run([str(silueta()), str(v), str(B / f"mate/{nombre}.gray"), str(B / f"mate/{nombre}.txt")], check=True)


def tramos(cortes):
    """Une los trozos seguidos del bruto (no son cortes de verdad) y los cuadra a fotogramas enteros. Los que llevan `toma` son tomas distintas aunque vayan pegadas (un vídeo ya cortado)."""
    u = []
    for x in cortes:
        if u and abs(u[-1][1] - x["in"]) < .02 and not x.get("toma"):
            u[-1][1] = x["out"]
        else:
            u.append([x["in"], x["out"]])
    t, o = 0, []
    for a, b in u:
        n = round((b - a) * FPS)
        o.append(dict(ini=a, fin=a + n / FPS, n=n, t=t))
        t += n
    return o


def oye(audio, sal, pista):
    if not rutas.OIDO.exists():
        raise SystemExit(f"Los planos están, pero falta quien escuche ({rutas.OIDO}): ./maqueta instala, y otra vez ./maqueta corta")
    for sin_red in ("1", "1", "0"):  # con el modelo ya bajado no hace falta red; el segundo intento es por si la gráfica estaba ocupada
        r = subprocess.run([str(rutas.OIDO), "-c", OIR, str(audio), str(sal), pista, rutas.CFG.get("idioma", "es")], stderr=subprocess.PIPE, text=True, env={**os.environ, "HF_HUB_OFFLINE": sin_red})
        if not r.returncode:
            return
    raise SystemExit("La escucha ha fallado tres veces; los planos están hechos. Lo último que ha dicho:\n" + r.stderr[-800:])


def toma(F, x, B, nombre):
    """La voz y el plano de una toma."""
    ff("-ss", f"{x['ini']:.4f}", "-t", f"{x['n'] / FPS:.4f}", "-i", F, "-map", "0:a:0", "-ac", 1, "-ar", 48000, B / f"audio/{nombre}.wav")
    plano(F, x["ini"], x["n"], B, nombre)


def dichas(B):
    return " ".join(f"{w['t']:.2f}:{w['p']}" for w in json.loads((B / "palabras.json").read_text()))


SUYO = {"planos", "mate", "audio", "pausas", "ligeros", "versiones", "vistas", "tramos.json", "palabras.json", "cortes.json", "origen.json", "hook.json", ".DS_Store"}  # lo que cada hook tiene propio


def prepara_hook(A, B, F, cortes, n1, pista):
    """Un hook que no es el 1 de un vídeo hecho (A), en B: sus planos nuevos, el cuerpo enlazado y la voz junta. Cada toma del cuerpo conserva su número. `n1`: cuántas tomas del
    principio de A son su hook 1; si este hook tiene más, las que sobran van al final de la lista; si tiene menos, quedan vacías (n = 0).
    Deja `hook.json` con el fotograma en que empieza el cuerpo aquí y en el del hook 1."""
    LA, H = json.loads((A / "tramos.json").read_text()), tramos(cortes)
    for k in ("planos", "mate", "audio", "ligeros"):  # se rehace entero: escribir encima de un enlace cambiaría el plano del vídeo del hook 1
        shutil.rmtree(B / k, ignore_errors=True)
        (B / k).mkdir(parents=True)

    def enlaza(de, a):
        a.unlink(missing_ok=True)
        a.symlink_to(de.resolve())

    for q in A.iterdir():  # las pantallas, los clips y lo demás que pinta el guion son los mismos
        if q.name not in SUYO and q.suffix != ".log":
            enlaza(q, B / q.name)
    cuerpo, empieza = LA[n1]["t"], sum(q["n"] for q in H)
    L = [dict(ini=0, fin=0, n=0, t=-10**6) for _ in range(n1)] + [dict(q, t=q["t"] - cuerpo + empieza) for q in LA[n1:]]
    sitio = [*range(n1), *range(len(LA), len(LA) + len(H))][:len(H)]
    for i, q in zip(sitio, H):
        L[i:i + 1] = [q]
    for d in ("planos", "mate", "ligeros"):
        for q in (A / d).iterdir():
            if q.name[:2].isdigit() and int(q.name[:2]) >= n1:
                enlaza(q, B / d / q.name)
    with ThreadPoolExecutor(2) as e:
        list(e.map(lambda k: toma(F, H[k], B, f"{sitio[k]:02d}"), range(len(H))))
    junta = lambda fs, sal: ff(*[x for f in fs for x in ("-i", f)], "-filter_complex", "".join(f"[{i}:a]" for i in range(len(fs))) + f"concat=n={len(fs)}:v=0:a=1", "-ac", 1, "-ar", 48000, "-c:a", "pcm_s16le", sal)
    junta([B / f"audio/{i:02d}.wav" for i in sitio], B / "audio/hook.wav")
    # el cuerpo sale del corte entero del hook 1, para que suene igual
    ff("-ss", f"{cuerpo / FPS:.6f}", "-i", A / "audio/corte.wav", "-ac", 1, "-ar", 48000, "-c:a", "pcm_s16le", B / "audio/cuerpo.wav")
    junta([B / "audio/hook.wav", B / "audio/cuerpo.wav"], B / "audio/corte.wav")
    oye(B / "audio/hook.wav", B / "palabras.json", pista)
    (B / "tramos.json").write_text(json.dumps(L, indent=1))
    (B / "hook.json").write_text(json.dumps(dict(cuerpo=cuerpo, empieza=empieza, tomas=sitio)))
    print(f"{B.name}: {len(H)} tomas de hook ({sitio}); el cuerpo empieza en {empieza / FPS:.2f} s (en el del hook 1, en {cuerpo / FPS:.2f})\n{dichas(B)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta", type=Path)
    ap.add_argument("--video")
    ap.add_argument("--bruto")
    ap.add_argument("--cortes")
    ap.add_argument("--asas", nargs="+", help="tomas a las que sacarles 20 fotogramas de más: 9z (después), 10a (antes)")
    ap.add_argument("--pista", default="", help="nombres y siglas que se dicen, para que los oiga bien")
    a = ap.parse_args()
    B, F = a.carpeta, a.video or a.bruto
    for k in ("planos", "mate", "audio"):
        (B / k).mkdir(parents=True, exist_ok=True)
    silueta(), entrada(F)
    if a.asas:
        L = json.loads((B / "tramos.json").read_text())

        def asa(q):
            x, n = L[int(q[:-1])], f"{int(q[:-1]):02d}{q[-1]}"
            plano(F, x["ini"] - ASA / FPS if q[-1] == "a" else x["fin"], ASA, B, n)
        with ThreadPoolExecutor(2) as e:
            list(e.map(asa, a.asas))
        raise SystemExit
    if a.video:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", F], capture_output=True, text=True, check=True).stdout)
        L = tramos([{"in": 0.0, "out": int(d * FPS) / FPS}])
    else:
        L = tramos(json.loads(Path(a.cortes).read_text()))
    (B / "tramos.json").write_text(json.dumps(L, indent=1))

    with ThreadPoolExecutor(3) as e:
        list(e.map(lambda i: toma(F, L[i], B, f"{i:02d}"), range(len(L))))
    lista = B / "audio/lista.txt"
    lista.write_text("".join(f"file '{(B / f'audio/{i:02d}.wav').resolve()}'\n" for i in range(len(L))))
    ff("-f", "concat", "-safe", 0, "-i", lista, "-c", "copy", B / "audio/corte.wav")
    oye(B / "audio/corte.wav", B / "palabras.json", a.pista)
    print(f"{len(L)} planos, {sum(x['n'] for x in L) / FPS:.2f} s\n{dichas(B)}")
