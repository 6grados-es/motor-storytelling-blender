"""Las comprobaciones de cada fichero acabado: lo que pide Instagram y que imagen y sonido midan lo mismo."""
import json
import re
import subprocess

import numpy as np

TOPE_MB = 300  # lo que admite Instagram en un Reel


def orden(*q, **k):
    return subprocess.run([str(x) for x in q], check=True, **k)


def para(bien, que):
    if not bien:
        raise SystemExit(que)


def ficha(f):
    d = json.loads(orden("ffprobe", "-v", "error", "-count_packets", "-show_entries",
                         "stream=codec_type,codec_name,profile,width,height,pix_fmt,color_space,r_frame_rate,nb_read_packets,duration:format=duration,size,bit_rate:format_tags=creation_time",
                         "-of", "json", f, capture_output=True, text=True).stdout)
    v, a = (next(q for q in d["streams"] if q["codec_type"] == t) for t in ("video", "audio"))
    return v, a, d["format"]


def suena(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-map", "0:a", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", e)[1])


def pequeno(f):
    r = orden("ffmpeg", "-v", "error", "-i", f, "-vf", "scale=108:192:flags=area,format=gray", "-f", "rawvideo", "-", capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 192, 108).astype(np.int16)


def distintos(a, b, tope=14):
    """Los tramos en que no se ve lo mismo, mirando todos los fotogramas en pequeño. `tope`: 14 entre dos ficheros de aquí; 60 contra una copia para mirar: pintada en 4K y
    bajada, la línea queda un píxel más fina y no llega a 60 niveles en ningún punto; una palabra cambiada o la línea en otro sitio los pasan en decenas."""
    n, o = min(len(a), len(b)), []
    for k in np.flatnonzero((np.abs(a[:n] - b[:n]) > tope).reshape(n, -1).sum(1) > 4):
        if o and k - o[-1][1] <= 3:
            o[-1][1] = k
        else:
            o.append([k, k])
    return len(a) - len(b), [f"{x / 30:.2f}-{y / 30:.2f} s" for x, y in o]


def comprueba(f, n, iguales=()):
    """`iguales`: [(nombre, sus fotogramas en pequeño, desde cuál de los de `f` se compara, tope)]."""
    v, a, m = ficha(f)
    lu, pk = suena(f)
    mb, mbps, dif = int(m["size"]) / 1e6, int(m["bit_rate"]) / 1e6, float(a["duration"]) - float(v["duration"])
    fe = m.get("tags", {}).get("creation_time")
    o = [((v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}"), (v["codec_name"] == "h264" and v["profile"] == "High", f"{v['codec_name']} {v['profile']}"),
         (v["pix_fmt"] == "yuv420p" and v.get("color_space") == "bt709", f"{v['pix_fmt']} {v.get('color_space')}"), (v["r_frame_rate"] == "30/1", f"{v['r_frame_rate']} fps"),
         (int(v["nb_read_packets"]) == n, f"{v['nb_read_packets']} fotogramas de {n}"), (abs(dif) < .05, f"el sonido acaba {1000 * dif:+.0f} ms respecto a la imagen"),
         (mb < TOPE_MB, f"{mb:.0f} MB a {mbps:.1f} Mbps"), (abs(lu + 14) <= .5, f"{lu} LUFS"), (pk <= -1, f"pico {pk} dBTP"), (bool(fe), f"fecha {fe}")]
    p = pequeno(f)
    for nombre, q, desde, tope in iguales:
        s, d = distintos(p[desde:], q, tope)
        o.append((s == 0 and not d, f"igual que {nombre}" if s == 0 and not d else f"DISTINTA de {nombre}: {s:+d} fotogramas y cambia en {', '.join(d[:20]) or 'nada más'}"))
    for bien, q in o:
        print("  " if bien else "✗ ", q)
    return all(q[0] for q in o), p, {"mb": round(mb), "mbps": round(mbps, 1), "lufs": lu, "pico": pk}
