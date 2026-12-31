"""Del vídeo en bruto a la carpeta de un vídeo listo para montar.      ./maqueta corta VIDEO --bruto X.MOV [--guion guion.txt] [--pista "Claude, WhatsApp"]

  1. La onda parte el bruto de silencio a silencio (onda.py). Nadie mueve un borde a mano, así que no se corta una palabra.
  2. Cada trozo se oye suelto y con su frase (tramos.py).
  3. Claude elige qué trozos entran, leyendo el guion. Si no hay guion, primero lo saca de lo que se dijo.
  4. Se quitan arranques en falso, muletillas y aire. Lo que el código ve mal se le vuelve a preguntar.
  5. Se sacan los planos, la silueta, la voz y las palabras (prepara.py).
  6. Se vuelve a oír el corte ENTERO y se compara con lo elegido (revisa.py): palabras perdidas, frases dichas dos veces, silencios.

  --bruto A.MOV B.MOV   varias grabaciones, en orden         --ganchos    escribe aparte los arranques: cada «Hook N:» del guion es una versión (hasta cinco)
  --seco                solo el plan: no saca los planos     --ya-cortado  el vídeo ya viene cortado: no se toca, solo se prepara
  --eleccion            usa cortes/VIDEO/eleccion.json tal como esté (para corregir a mano qué trozos entran) y no pregunta

Deja en cortes/VIDEO: corte.txt (el plan, para leerlo), tramos-oidos.txt (todos los trozos con su número), eleccion.json, revision-corte.txt y corte-revision.mp4 (para verlo en un momento).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(AQUI.parent / "motor")]
import equipo  # noqa: E402
import escucha  # noqa: E402
import prepara  # noqa: E402
import preguntas  # noqa: E402
import rutas  # noqa: E402
import tramos  # noqa: E402

DICHO = """Una persona ha grabado un vídeo corto hablando a cámara, sin guion escrito. Abajo va TODO lo que se oye, en orden, con repeticiones, trabones y pruebas.
Escribe el guion limpio de lo que quiso decir, con SUS palabras: no añadas nada, no resumas ni mejores nada.
- Si dijo algo varias veces, vale la última vuelta entera.
- Fuera muletillas sueltas, pruebas («uno, dos»), hablar con quien graba y lo que sea de otro vídeo.
- «hooks»: la frase con la que arranca el vídeo. Casi siempre es una sola. Solo pon más de una si de verdad grabó varios arranques distintos para el mismo vídeo.
- «cuerpo»: todo lo demás, una frase por elemento, en el orden del vídeo. Nunca repitas en el cuerpo la frase del hook.

LO QUE SE OYE:
%s

Devuelve SOLO un JSON: {"hooks": ["…"], "cuerpo": ["…", "…"], "nombres": ["nombres propios, marcas y siglas que se dicen, bien escritos"]}
"""


def ff(*a):
    subprocess.run([rutas.FFMPEG, "-nostdin", "-y", "-v", "error", *equipo.ffmpeg(a)], check=True)


def dura(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)


def junta(fs, B):
    """Un solo bruto. Varias grabaciones se pegan sin volver a comprimir; si no son iguales (tamaño, fotogramas), se dice."""
    fs = [Path(f).expanduser().resolve() for f in fs]
    for f in fs:
        if not f.exists():
            raise SystemExit(f"no está {f}")
    if len(fs) == 1:
        return fs[0]
    como = {subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height,r_frame_rate,color_transfer", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip() for f in fs}
    if len(como) > 1:
        raise SystemExit(f"las grabaciones no son iguales ({' / '.join(como)}): pásalas todas al mismo formato, o corta cada una por su lado")
    sal = B / "bruto.mov"
    if not sal.exists():
        (B / "lista.txt").write_text("".join(f"file '{f}'\n" for f in fs))
        ff("-f", "concat", "-safe", 0, "-i", B / "lista.txt", "-map", "0:v:0", "-map", "0:a:0", "-c", "copy", sal)
    return sal


def guion_de(B, F, dado):
    """guion.txt de la carpeta: el que han dado o, sin él, lo que se dijo. Líneas «Hook 1: …» y, después, el cuerpo."""
    g = B / "guion.txt"
    if dado:
        t = Path(dado).expanduser().read_text().strip()
        if "Hook 1:" not in t:  # la primera frase es el gancho
            l = [x.strip() for x in t.splitlines() if x.strip()]
            t = "Hook 1: " + l[0] + "\n" + "\n".join(l[1:])
        g.write_text(t + "\n")
        (B / "sin-guion.txt").unlink(missing_ok=True)
    if g.exists():
        return g.read_text()
    T, txt = tramos.todo_lo_dicho(str(F))
    x = preguntas.pregunta(DICHO % "\n".join(t for t in txt if t.strip()), "guion")
    hs = [h.strip() for h in x.get("hooks") or [] if h.strip()][:5] or [x["cuerpo"].pop(0)]
    g.write_text("\n".join([f"Hook {i}: {h}" for i, h in enumerate(hs, 1)] + [c.strip() for c in x["cuerpo"] if c.strip()]) + "\n")
    (B / "sin-guion.txt").write_text("El guion ha salido de lo que se dijo en la grabación.\n")
    if x.get("nombres"):
        (B / "nombres.txt").write_text(", ".join(x["nombres"]))  # para escribir bien las palabras; el corte ya se ha oído sin ellos y no se vuelve a oír
    print(f"No había guion: lo he sacado de lo que se dice y está en {g}. Léelo: si algo no es, corrígelo ahí y vuelve a lanzar la orden.")
    return g.read_text()


def ligeros(B):
    """Copias ligeras de los planos, solo para mirar hojas: el vídeo final sale siempre de planos/."""
    (B / "ligeros").mkdir(exist_ok=True)
    for f in sorted((B / "planos").glob("*.mp4")):
        o = B / "ligeros" / f.name
        if not o.exists() or o.stat().st_mtime < f.stat().st_mtime:
            ff("-hwaccel", "videotoolbox", "-i", f, "-vf", "scale=864:1536", "-c:v", "h264_videotoolbox", "-g", 1, "-q:v", 62, "-pix_fmt", "yuv420p", o)


def saca(B, F, H, C, pista, guion):
    """Las carpetas del vídeo: la del gancho 1 con el cuerpo y una más por cada gancho."""
    trozos = lambda P, marca=False: [{"in": x["in"], "out": x["out"], "toma": True} for x in P]
    c1 = trozos(H[1]) + trozos(C)
    n1 = len(H[1])
    if (B / "tramos.json").exists():
        for d in ("planos", "mate", "ligeros", "audio"):  # todo se rehace desde el bruto
            shutil.rmtree(B / d, ignore_errors=True)
    (B / "cortes.json").write_text(json.dumps(c1, indent=1))
    o = dict(hook=1, tomas_hook=n1, bruto=str(F), pista=pista, guion=guion)
    (B / "origen.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
    subprocess.run([sys.executable, "-B", str(AQUI / "prepara.py"), str(B), "--bruto", str(F), "--cortes", str(B / "cortes.json"), "--pista", pista], check=True)
    ligeros(B)
    for h in sorted(H)[1:]:
        A = B.with_name(f"{B.name}-h{h}")
        A.mkdir(parents=True, exist_ok=True)
        (A / "cortes.json").write_text(json.dumps(trozos(H[h]), indent=1))
        (A / "origen.json").write_text(json.dumps(dict(o, hook=h), ensure_ascii=False, indent=1))
        prepara.prepara_hook(B, A, F, trozos(H[h]), n1, pista)
        ligeros(A)


def vista(B, F, P):
    """El corte solo, en pequeño, para verlo en un momento y sin esperar a nada más."""
    fil = "".join(f"[0:v]trim={x['in']:.3f}:{x['out']:.3f},setpts=PTS-STARTPTS,fps=30[v{i}];[0:a]atrim={x['in']:.3f}:{x['out']:.3f},asetpts=PTS-STARTPTS[a{i}];" for i, x in enumerate(P))
    fil += "".join(f"[v{i}][a{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1:a=1[v][a]"
    p = B / "vista.mov"
    if not p.exists() or p.stat().st_mtime < F.stat().st_mtime:
        pre, _ = prepara.entrada(F)
        ff(*(["-hwaccel", "videotoolbox"] if not pre else []), "-i", F, "-map", "0:v:0", "-map", "0:a:0", "-vf", "scale=540:-2,fps=30,format=yuv420p", "-c:v", "h264_videotoolbox", "-b:v", "3M", "-c:a", "aac", p)
    ff("-i", p, "-filter_complex", fil, "-map", "[v]", "-map", "[a]", "-c:v", "h264_videotoolbox", "-b:v", "3M", "-c:a", "aac", B / "corte-revision.mp4")


def como_el_guion(W, guion, pista=""):
    """El oído escribe «idea» donde se dijo «IA». Los nombres propios y las siglas van como en el guion si lo oído se les parece. Lo demás se queda como se ha oído, porque quien habla puede salirse
    del guion y los subtítulos son lo que dice: solo se avisa. Cambia `W` y devuelve los avisos."""
    from difflib import SequenceMatcher
    n = lambda x: "".join(tramos.norma(x))
    G, N = [], {n(x) for x in re.split(r"[,;\s]+", pista) if x[:1].isupper() and n(x)}
    for l in re.sub(r"(?m)^Hook \d+:", "", guion).split("\n"):
        antes = "."
        for x in l.split():
            y = x.strip("¿¡\"'«»“”().,;:!?…")
            if not n(x):
                continue
            if any(c.isupper() for c in y[1:]) or y[:1].isupper() and antes[-1] not in ".!?…:" and x[0] not in "¿¡«\"":
                N.add(n(x))
            G.append(x)
            antes = x
    a, b, avisos = [n(w["p"]) for w in W], [n(x) for x in G], []
    for op, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "replace" and j - i == l - k <= 3:
            for w, x, y, z in zip(W[i:j], G[k:l], a[i:j], b[k:l]):
                r = SequenceMatcher(None, y, z).ratio()
                if z in N and r >= .4:
                    w["p"] = x
                elif r >= .6 and not any(c.isdigit() for c in y + z):
                    avisos.append(f"{w['t']:.2f} s: se oye «{w['p']}» y el guion dice «{x}»")
    for w in W:
        w["p"] = re.sub(r"[.,;:]+(?=[!?])|(?<=[!?])[.,]+", "", w["p"])
    return avisos


def escribe_bien(B, guion, pista):
    """Las palabras de cada gancho y del cuerpo, con los nombres como en el guion."""
    for A in (B, *(B.with_name(f"{B.name}-h{h}") for h in range(2, 6))):
        f = A / "palabras.json"
        if f.exists():
            W = json.loads(f.read_text())
            for x in como_el_guion(W, guion, pista or ""):
                print(f"OJO, {A.name}, {x}. Se queda lo oído: si no es lo que dice, cámbialo en palabras.json")
            f.write_text(json.dumps(W, ensure_ascii=False, indent=0))


def del_tiron(P, quejas, guion):
    """Un solo gancho dicho del tirón con el cuerpo: todo se queda en el gancho y el cuerpo, vacío. El cuerpo empieza entonces en el segundo plano, que se ve y se oye igual. Si lo que
    falta es que el cuerpo no se grabó, no toca nada y la queja sigue. Cambia `P` y devuelve las quejas."""
    c = [w for f in tramos.frases(guion, "C") for w in f]
    if len(P) < 2 or {x["bloque"] for x in P} != {"H1"} or c and tramos.parecido(c, tramos.norma(" ".join(x["frase"] for x in P))) < .6:
        return quejas
    for x in P[1:]:
        x["bloque"] = "C"
    return [q for q in quejas if q != "C: está vacío"]


def monta(n, B, F, guion, pista, a_mano, seco):
    """El plan, lo que se enseña de él y, si no es en seco, los planos, la vista y la revisión de oído."""
    p = tramos.plan(str(F), guion, B, a_mano=a_mano)
    P = p["planos"]
    p["quejas"] = del_tiron(P, p["quejas"], guion)
    H = {int(b[1:]): [x for x in P if x["bloque"] == b] for b in sorted({x["bloque"] for x in P if x["bloque"] != "C"})}
    C = [x for x in P if x["bloque"] == "C"]
    (B / "plan.json").write_text(json.dumps(p, ensure_ascii=False, indent=1))
    (B / "tramos-oidos.txt").write_text(f"Todos los trozos de {F.name}: número, desde, hasta, lo que se oye. Los que entran llevan *.\n" + "\n".join(
        f"{'*' if any(i in x['tramos'] for x in P) else ' '} {i:3} {x:8.2f} {y:8.2f}  {t}" for i, (x, y, t) in enumerate(p["tramos"])) + "\n")
    o = []
    for nom, L in [(f"GANCHO {h}", x) for h, x in H.items()] + [("CUERPO", C)]:
        o.append(f"== {nom}: {len(L)} planos, {sum(x['out'] - x['in'] for x in L):.1f} s")
        o += [f"   {x['in']:8.2f} {x['out']:8.2f}  «{x['frase']}»   trozos {','.join(map(str, x['tramos']))}" for x in L]
    for t, L in (("QUITADO", p["recortes"]), ("MAL", p["quejas"]), ("DUDA", [f"trozo {x.get('tramo')}: {x.get('por')}" for x in p["dudas"]]), ("NO ESTÁ GRABADO", p["faltan"])):
        o += [f"{t}: {x}" for x in L]
    (B / "corte.txt").write_text("\n".join(o) + "\n")
    print("\n".join(o), flush=True)
    if 1 not in H or not C:
        raise SystemExit("El corte no tiene gancho o no tiene cuerpo: mira tramos-oidos.txt y corrige guion.txt o eleccion.json")
    if seco:
        print(f"\nSolo el plan. Está en {B / 'corte.txt'}")
        return bool(p["quejas"])
    vista(B, F, H[1] + C)
    saca(B, F, H, C, pista, guion)
    escribe_bien(B, guion, pista)
    import revisa
    return revisa.revisa(n)


def main():
    ap = argparse.ArgumentParser(prog="maqueta corta", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--bruto", nargs="+")
    ap.add_argument("--guion")
    ap.add_argument("--pista", default="")
    ap.add_argument("--seco", action="store_true")
    ap.add_argument("--eleccion", action="store_true")
    ap.add_argument("--ya-cortado", action="store_true")
    ap.add_argument("--ganchos", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    B = rutas.CORTES / a.video
    B.mkdir(parents=True, exist_ok=True)
    fo = B / "fuente.json"
    if a.bruto:
        F = junta(a.bruto, B)
        fo.write_text(json.dumps(str(F)))
    elif fo.exists():
        F = Path(json.loads(fo.read_text()))
    else:
        ap.error("falta --bruto X.MOV")
    if a.pista:
        (B / "pista.txt").write_text(a.pista)
    preguntas.CARPETA[0] = B
    print(f"{a.video}: {F.name}, {dura(F):.0f} s de grabación", flush=True)
    if a.ya_cortado:
        d = dura(F)
        import onda
        m = onda.medir(str(F))
        g = next((x for i, (x, _) in enumerate(m["tramos"]) if i and x > 1.5), None)
        k = round((g - .05) * 30) / 30 if g and g < d / 2 else round(min(3, d / 4) * 30) / 30
        print(f"Ya viene cortado: no toco nada. El gancho, hasta {k:.2f} s (si no es ahí, cámbialo en {B / 'cortes.json'} y en tomas_hook de origen.json)")
        saca(B, F, {1: [{"in": 0.0, "out": k}]}, [{"in": k, "out": int(d * 30) / 30}], (B / "pista.txt").read_text() if (B / "pista.txt").exists() else "", "")
        return 0
    guion = guion_de(B, F, a.guion)
    pista = next(((B / q).read_text().strip() for q in ("pista.txt", "nombres.txt") if (B / q).exists()), "")
    mal = monta(a.video, B, F, guion, pista, a.eleccion, a.seco)
    ya = json.loads((B / "eleccion.json").read_text())
    pide = [] if a.seco else [x for x in json.loads((B / "muletillas.json").read_text()) if x not in (ya.get("recortes") or [])]
    if pide:  # una vuelta más, sola, quitando las muletillas que se han oído
        print("\nSe han colado muletillas: " + ", ".join(f"«{x['quita']}»" for x in pide) + ". Las quito y lo repito", flush=True)
        ya["recortes"] = [*(ya.get("recortes") or []), *pide]
        (B / "eleccion.json").write_text(json.dumps(ya, ensure_ascii=False, indent=1))
        mal = monta(a.video, B, F, guion, pista, True, False)
    return mal


if __name__ == "__main__":
    sys.exit(main())
