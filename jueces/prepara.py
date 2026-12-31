"""El material de los jueces, ya masticado, a partir de lo entregado:  prepara.py VIDEO CARPETA
Deja en jueces/CARPETA: A/ y hooks/ (hojas, cortes y medidas), planos/ (una tira por plano: principio, medio y final, a buen tamaño) y linea.txt (lo que se ve, lo que se oye y lo que se lee, segundo a segundo)."""
import shutil, subprocess, sys
from pathlib import Path
import cv2, numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "motor"))
import equipo  # noqa: E402
import audio, guion, letra, multiplica
n, c = sys.argv[1], AQUI / sys.argv[2]
shutil.rmtree(c, ignore_errors=True); (c / "planos").mkdir(parents=True)
V, S = guion.carga(n), AQUI.parent / "salida" / n / "entrega"
L1 = "ABCDE"[V.primera - 1]
subprocess.run([sys.executable, "-B", AQUI / "mide.py", S / f"{n}-{L1}.mp4", c / L1], check=True)
o = ["LO QUE SE VE, LO QUE SE OYE Y LO QUE SE LEE. Segundos dentro de cada versión. «lee»: el bloque escrito, desde cuándo y hasta cuándo. «voz»: cada palabra dicha con el segundo en que empieza."]
for h in V.hooks:
    L = "ABCDE"[h - 1]
    ts = [(f"hook{h}", 0.0)] + ([("cuerpo", 0.0)] if h == V.primera else [])
    f = S / f"{n}-{L}.mp4"
    if not f.exists():
        continue
    cap = cv2.VideoCapture(str(f))
    if h != V.primera:  # sus propios cortes y su hoja
        corto = c / f"{L}.mp4"
        subprocess.run(["ffmpeg", *equipo.ffmpeg(["-y", "-v", "error", "-i", f, "-t", f"{V.dura_hook(h) + 2.5:.2f}", "-c:v", "h264_videotoolbox", "-b:v", "14M", "-c:a", "aac", corto])], check=True)
        subprocess.run([sys.executable, "-B", AQUI / "mide.py", corto, c / L], check=True, stdout=subprocess.DEVNULL)
        corto.unlink()
    o.append(f"\n===== VERSIÓN {L} (hook {h}){' ENTERA' if h == V.primera else ', solo el arranque: después sigue el mismo cuerpo'} · canción: {getattr(V, 'musica', {}).get(h) or 'ninguna'}")
    s, calla = audio.sucesos(V, h)
    S, _ = multiplica.reparto(V, h)   # qué fotograma del corte es cada uno del vídeo acabado
    donde = {}
    for i, q in enumerate(S): donde.setdefault(tuple(q), i)
    va = lambda t, j: donde.get((t, j)) if (t, j) in donde else min(((abs(q[1] - j), i) for q, i in donde.items() if q[0] == t), default=(0, 0))[1]
    for t, d in ts:
        T = V.tramos[t]; l = letra.Letra(V, T)
        if getattr(T, "titulo", None):
            o.append(f"título en pantalla de 0.00 a {l.hasta:.2f}: " + " ".join(w.texto for q in l.T[0] for w in q))
        for k, p in enumerate(T.planos):
            q = p.nombre if p.clase == "escena" else "persona"
            o.append(f"{p.ini:6.2f} a {p.fin:6.2f}  [{q}]  voz: " + " ".join(f"{w['p']}({w['t']:.2f})" for w in T.palabras if p.ini - .1 <= w["t"] < p.fin - .1))
            for a, z, b in l.B.get(id(p), ()):
                if z > l.hasta:
                    o.append(f"            lee {max(a, l.hasta):.2f} a {z:.2f}: " + " / ".join(" ".join(w.texto for w in x) for x in b))
            fs = []
            for u in (.04, .5, .96):
                cap.set(cv2.CAP_PROP_POS_FRAMES, va(T.nombre, min(round((p.ini + u * p.dura) * 30), round(p.fin * 30) - 1) - round(T.ini * 30))); ok, im = cap.read()
                fs.append(cv2.resize(im, (486, 864), interpolation=cv2.INTER_AREA) if ok else np.zeros((864, 486, 3), np.uint8))
            cv2.imwrite(str(c / "planos" / f"{L}-{p.ini:05.2f}-{q}.jpg"), np.hstack(fs), [1, 90])
    o.append("suena: " + ("; ".join(f"{x[1]} en {x[0]:.2f}" for x in s) or "nada") + (" · la canción calla: " + "; ".join(f"{a:.2f} a {b:.2f}" for a, b in calla) if calla else ""))
(c / "linea.txt").write_text("\n".join(o))
print("\n".join(o)[:6000])
