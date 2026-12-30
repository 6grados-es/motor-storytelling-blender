"""De los planos al fichero.

  saca.py tramo VIDEO hook1     pinta un tramo (si no ha cambiado nada, se queda el que hay)
  saca.py version VIDEO 1        pinta la versión de ese hook entera, multiplicada (`multiplica.py`: espejo, saturación, velocidad, zoom y pausas suyas)
  saca.py cierra VIDEO [1 2 …]  mezcla el sonido y deja las versiones de esos hooks y la copia de revisión en salida/VIDEO/      Las dos las llama `./maqueta saca`
Versiones: A, B, C, D y E, una por hook; la C va sin canción. 1080x1920, 30 fotogramas, H.264 High crf 15 (tope 20 Mbps), AAC 320 kbps, una sola compresión.
Revisión: el vídeo entero con el hook 1 y, detrás, los demás hooks, con 2 segundos de negro entre uno y otro. A 720 de ancho, para el móvil.
"""
import fcntl
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio  # noqa: E402
import guion  # noqa: E402
import monta  # noqa: E402
import multiplica  # noqa: E402

CASA = monta.CASA
FPS = 30
BT = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-pix_fmt", "yuv420p"]


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)


def huella(v, t):
    """Cambia si cambia algo de lo que se ve en ese tramo: el motor, sus planos, su letra o sus escenas rodadas."""
    h, T = hashlib.md5(), v.tramos[t]
    for f in ("monta", "letra", "persona"):
        h.update((CASA / f"motor/{f}.py").read_bytes())
    h.update(repr([getattr(v, k, None) for k in ("look", "tono", "encuadre", "estilo_letra", "mesa")]).encode())
    h.update(repr([T.titulo if hasattr(T, "titulo") else None] + [(p.clase, getattr(p, "nombre", ""), round(p.ini, 3), round(p.fin, 3), sorted((k, str(q)) for k, q in p.k.items() if k != "suena")) for p in T.planos] + [(w["p"], w["t"]) for w in T.palabras]).encode())
    for p in T.planos:
        if p.clase == "escena":
            q = p.k.get("usa", p.nombre)
            fs = sorted((monta.RODAJE / v.nombre / q).glob("[0-9]*.png")) or sorted((monta.RODAJE / v.nombre / "_mira" / q).glob("[0-9]*.png"))
            h.update(repr([(f.name, f.stat().st_mtime_ns) for f in fs]).encode())
    return h.hexdigest()


def prepara(n):
    v, d = guion.carga(n), CASA / "salida" / n
    (d / "_piezas").mkdir(parents=True, exist_ok=True)
    return v, d, d / "_piezas"


def tramo(n, t):
    v, d, piezas = prepara(n)
    m, h = piezas / f"{t}.md5", huella(v, t)
    if m.exists() and m.read_text() == h and (piezas / f"{t}.txt").exists():
        print(f"{t}: sin cambios")
        return
    k = time.time()
    m.unlink(missing_ok=True)
    monta.pinta(n, t, piezas)
    m.write_text(h)
    print(f"{t}: pintado en {time.time() - k:.0f} s", flush=True)


def procesos():
    """Cuántos pintan a la vez: cinco si sobra memoria (cada uno pide 1,3 GB), cuatro si va justa y tres si no. el autor, 27-12: «paraleliza todo lo que te permita el portátil»."""
    import re
    if (CASA / ".a-medio-gas").exists():  # quien edita está usando el Mac: `touch .a-medio-gas`
        return 2
    m = re.search(r"percentage: (\d+)", subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout)
    k = int(m.group(1)) if m else 0
    return 5 if k >= 45 else 4 if k >= 36 else 3


def version(n, h):
    v, d, piezas = prepara(n)
    h, L = int(h), "ABCDE"[int(h) - 1]
    m, q = piezas / f"{L}.md5", hashlib.md5()
    q.update((CASA / "motor/multiplica.py").read_bytes())
    x = (CASA / "motor/reparto.py").read_text()  # de ahí, solo lo que decide el sitio de la letra
    q.update(x[x.index("def mueve("):x.index("def textos(")].encode())
    q.update((CASA / "videos" / n / "figuras.json").read_bytes())
    q.update(repr([multiplica.receta(v, h), multiplica.reparto(v, h)[1], getattr(v, "se_lee", ()), huella(v, f"hook{h}"), huella(v, "cuerpo")]).encode())
    if m.exists() and m.read_text() == q.hexdigest() and (piezas / f"{L}.txt").exists():
        print(f"{L}: sin cambios")
        return
    turno = open(CASA / ".turno-pinta", "w")  # una sola versión pintándose a la vez, la pida quien la pida: con dos y el rodaje, el Mac se quedó al 26 % de memoria (27-12-2026)
    fcntl.flock(turno, fcntl.LOCK_EX)
    k = time.time()
    m.unlink(missing_ok=True)
    N = monta.version(n, h, piezas, procesos=procesos())[1]
    m.write_text(q.hexdigest())
    print(f"{L}: {N} fotogramas pintados en {time.time() - k:.0f} s", flush=True)


def cierra(n, *cuales):
    """El sonido y las versiones, en `salida/VIDEO/entrega`, con las comprobaciones del equipo y su `entrega.json`. `cuales`: los hooks (1 a 5); sin decir, todos."""
    import exporta  # la del otro motor, que audio.py ya ha dejado a mano: sus comprobaciones, sin tocarlas
    v, d, piezas = prepara(n)
    ya = next((q[7:] for q in cuales if q.startswith("imagen=")), None)  # `imagen=CARPETA`: la imagen, de un vídeo ya cerrado y aprobado, tal cual; solo se rehace el sonido
    de_edits, a = "edits" in cuales, next((q[2:] for q in cuales if q.startswith("a=")), "entrega")  # `edits`: la imagen, de lo que ha exportado Edits; `a=CARPETA`: otra que no sea `entrega`
    hs = [int(q) for q in cuales if q.isdigit()] or sorted(int(t[4:]) for t in v.tramos if t.startswith("hook"))
    duran, num, E = {}, multiplica.numero(v), d / a
    E.mkdir(exist_ok=True)
    F, mal = E / "entrega.json", []
    for h in hs:
        L = "ABCDE"[h - 1]
        w, sal, lista = piezas / f"{L}.wav", E / f"{n}-{L}.mp4", piezas / f"{L}.txt"
        if not de_edits and not ya and not (piezas / f"{L}.md5").exists():  # sin esto, si el pintado falla se cerraría con los trozos de la última vez
            raise SystemExit(f"{num}{L}: no está pintada")
        R = multiplica.receta(v, h)
        S, voces = multiplica.reparto(v, h, R)
        audio.mezcla(v, h, w, R=R, voces=voces, fotogramas=len(S))
        duran[h] = len(S) / FPS
        fecha = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if de_edits:  # Edits da HEVC y nunca se publica así: a H.264 con el chip de vídeo (parecido de 0,99 con lo de Edits, y no ocupa el procesador), con el sonido del motor, que no ha pasado por otra compresión
            x = d / "edits" / f"{num}-{L}.mp4"
            m = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(x)], capture_output=True, text=True, check=True).stdout.strip().strip(","))
            if m != len(S):
                raise SystemExit(f"{num}{L}: lo de Edits tiene {m} fotogramas y le tocan {len(S)}: el sonido no casaría")
            imagen, video = ("-i", x), ("-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p", "-c:v", "h264_videotoolbox", "-profile:v", "high", "-b:v", "22M", "-maxrate", "26M", "-bufsize", "44M", "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709")
        elif ya:
            x = d / ya / f"{n}-{L}.mp4"
            m = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(x)], capture_output=True, text=True, check=True).stdout.strip().strip(","))
            if m != len(S):
                raise SystemExit(f"{num}{L}: lo de {ya} tiene {m} fotogramas y le tocan {len(S)}: el sonido no casaría")
            imagen, video = ("-i", x), ("-c:v", "copy")
        else:
            imagen, video = ("-f", "concat", "-safe", 0, "-i", lista), ("-c:v", "copy")
        ff(*imagen, "-i", w, "-map", "0:v", "-map", "1:a", *video, "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{len(S) / FPS:.6f}", "-map_metadata", -1, "-metadata", f"creation_time={fecha}", sal)
        print(f"{num}{L}, receta {R['num']}, {len(S) / FPS:.2f} s", flush=True)
        ok, _, k = exporta.comprueba(sal, len(S))
        for techo in (.73, .68, .62):  # algún golpe se pasa de pico: se recorta (el volumen apenas cambia, 0,2 LUFS) y se vuelve a juntar sin tocar la imagen
            if k["pico"] <= -1:
                break
            w2, sal2 = w.with_name(f"{L}-pico.wav"), sal.with_name("." + sal.name)
            ff("-i", w, "-af", f"alimiter=limit={techo}:level=false:attack=2:release=60", "-c:a", "pcm_s24le", w2)
            ff("-i", sal, "-i", w2, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{len(S) / FPS:.6f}", "-map_metadata", -1, "-metadata", f"creation_time={fecha}", sal2)
            sal2.rename(sal)
            print(f"{num}{L}: el pico se pasaba, recortado a {techo}", flush=True)
            ok, _, k = exporta.comprueba(sal, len(S))
        m = audio.reparto(n).get(h, getattr(v, "musica", {}).get(h))
        q = audio.elige(*(m if isinstance(m, (tuple, list)) else (m, None))[:1], round(len(S) / FPS, 2), *(m[1:] if isinstance(m, (tuple, list)) else ()))[2] if m else "sin canción"
        reg = json.loads(F.read_text()) if F.exists() else {}
        reg[sal.stem] = dict(numero=f"{num}{L}", hook=h, receta={x: y for x, y in R.items() if x not in ("i", "junto")}, pausas=[x[2][h - 1] for x in multiplica.pausas(v)], dura=round(len(S) / FPS, 2), fecha=fecha, fichero=sal.name, **k, bien=bool(ok), cancion=q)
        F.write_text(json.dumps(reg, ensure_ascii=False, indent=1))
        mal += [] if ok else [f"{num}{L}"]
    if v.primera in hs and not ya:
        revision(v, d, [v.primera] + [h for h in hs if h != v.primera], duran, num, E)
    print("A MIRAR: " + ", ".join(mal) if mal else "las comprobaciones, BIEN")


def revision(v, d, hs, duran, num, E):
    """El principal y, detrás, los demás hooks separados por 2 s de negro. Dice en qué segundo empieza cada uno."""
    ent, fil, t, tabla = [], [], 0.0, []
    for i, h in enumerate(hs):
        L = "ABCDE"[h - 1]
        R = multiplica.receta(v, h)
        dura = duran[h] if h == v.primera else round((v.dura_hook(h) - R["salta"] / FPS) / R["vel"] * FPS) / FPS
        cola = 2 if i < len(hs) - 1 else 0
        ent += ["-t", f"{dura:.4f}", "-i", E / f"{v.nombre}-{L}.mp4"]
        fil.append(f"[{i}:v]scale=720:1280:flags=lanczos,setsar=1,fps={FPS}" + (f",tpad=stop_mode=add:stop_duration={cola}:color=black" if cola else "") + f"[v{i}];[{i}:a]aresample=48000,afade=t=out:st={dura - .04:.4f}:d=0.04" + (f",apad=pad_dur={cola}" if cola else "") + f"[a{i}]")
        tabla.append((h, L, round(t, 1), round(dura, 1)))
        t += dura + cola
    k = min(6000, int(27 * 8 * 1024 / t) - 180)  # que nunca pase de 27 MB: con más de 30 no llega al móvil
    ff(*ent, "-filter_complex", ";".join(fil) + ";" + "".join(f"[v{i}][a{i}]" for i in range(len(hs))) + f"concat=n={len(hs)}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-r", FPS, "-c:v", "h264_videotoolbox", "-profile:v", "high", "-b:v", f"{min(k, 3600)}k", *BT, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", d / f"{num}-revision.mp4")
    for h, L, a, z in tabla:
        print(f"hook {h} ({L}): empieza en {int(a // 60)}:{a % 60:04.1f}, dura {z} s")


if __name__ == "__main__":
    {"tramo": tramo, "version": version, "cierra": cierra}[sys.argv[1]](*sys.argv[2:])
