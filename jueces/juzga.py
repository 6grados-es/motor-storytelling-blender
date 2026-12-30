"""El vídeo acabado, medido al lado de los de referencia, y el material para los jueces.      ./maqueta juzga VIDEO

Lo que dice un número no es un juicio: avisa de dónde mirar. «FUERA» es más allá de lo que hace cualquiera de los de referencia."""
import json
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI.parent / "motor"), str(AQUI.parent / "corte")]
import guion  # noqa: E402

QUE = {"planos_por_minuto": "planos por minuto", "plano_medio": "lo que dura un plano (s)", "plano_mas_largo": "el plano más largo (s)", "quieto_mas_largo": "lo más que está quieto (s)", "luz_media": "luz media (0 a 1)",
       "persona": "parte del tiempo con la persona", "escenas": "escenas distintas", "palabras_a_la_vez": "palabras a la vez", "lufs": "volumen (LUFS)", "pico": "pico (dBTP)"}


def del_guion(n):
    """Lo que no se ve en los fotogramas: cuánto sale la persona, cuántas escenas hay y cuántas palabras a la vez."""
    import letra
    v = guion.carga(n)
    h = v.primera
    T = [v.tramos[f"hook{h}"], v.tramos["cuerpo"]]
    P = [p for t in T for p in t.planos]
    total = sum(p.dura for p in P)
    B = [sum(len(l) for l in b) for t in T for q in letra.Letra(v, t).B.values() for _, _, b in q]
    return dict(persona=round(sum(p.dura for p in P if p.clase == "persona") / total, 2), escenas=len({p.k.get("usa", p.nombre) for p in P if p.clase == "escena"}), palabras_a_la_vez=round(sorted(B)[int(len(B) * .95)] if B else 0, 1))


def main(n):
    v = guion.carga(n)
    L = "ABCDE"[v.primera - 1]
    f = AQUI.parent / "salida" / n / "entrega" / f"{n}-{L}.mp4"
    if not f.exists():
        raise SystemExit(f"aún no hay vídeo acabado ({f}): ./maqueta saca {n} {v.primera}")
    subprocess.run([sys.executable, "-B", str(AQUI / "prepara.py"), n, f"hojas/{n}"], check=True, stdout=subprocess.DEVNULL)
    m = {**json.loads((AQUI / "hojas" / n / L / "medidas.json").read_text()), **del_guion(n)}
    R = json.loads((AQUI.parent / "referencia/medidas.json").read_text())
    print(f"{n}-{L}, {m['dura']} s, al lado de los {len(R)} de referencia\n")
    fuera = []
    for k, que in QUE.items():
        q = [x[k] for x in R.values() if x.get(k) is not None]
        if not q or m.get(k) is None:
            continue
        a, z = min(q), max(q)
        o = max(.1 * (z - a), .08 * abs(z))
        bien = m[k] <= -1 if k == "pico" else abs(m[k] + 14) <= .5 if k == "lufs" else a - o <= m[k] <= z + o
        print(f"  {'bien ' if bien else 'FUERA'}  {que:36} {m[k]:>7}   (referencia: de {a} a {z})")
        fuera += [] if bien else [que]
    # ¿se sigue oyendo lo que se aprobó en el corte? con la música y los efectos puestos
    import escucha
    import tramos
    from difflib import SequenceMatcher
    debe = tramos.norma(" ".join(w["p"] for w in [w for w in v.palabras(v.primera) if v.primera > 1 or w["t"] < v.empalme - .1] + [w for w in v.palabras() if w["t"] >= v.empalme - .1]))
    W, t = [], 0.0
    while t < m["dura"] - .3:
        z = min(m["dura"], t + 24)
        q = escucha.oir(str(f), t, z)["palabras"]
        corte = z if z >= m["dura"] - .3 or len(q) < 3 else q[-2][1] - .02
        W += [w[0] for w in q if w[1] < corte]
        t = max(corte, t + 5)
    oido = tramos.norma(" ".join(W))
    raro = [f"«{' '.join(debe[max(0, a - 1):b + 1])}» suena «{' '.join(oido[max(0, c - 1):d + 1])}»" for op, a, b, c, d in SequenceMatcher(None, debe, oido, autojunk=False).get_opcodes()
            if op != "equal" and tramos.parecido(" ".join(debe[a:b]), " ".join(oido[c:d])) < .7]
    print(f"\n  La voz, con la música puesta: {len(debe)} palabras dichas" + (", todas se entienden" if not raro else f". Oye estos sitios ({len(raro)}), puede ser el oído o algo que las tapa:"))
    for x in raro[:12]:
        print("     ", x)
    print(f"\nEl material de los jueces: {AQUI / 'hojas' / n}. Ahora, jueces/JUECES.md, con la referencia del mismo material.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
