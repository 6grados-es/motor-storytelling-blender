"""¿Ha salido bien el corte? Lo oye entero otra vez, ya cortado, y lo compara con lo que se eligió.      ./maqueta revisa-corte VIDEO

Mira: palabras partidas, silencios, aire antes o después de hablar, planos de un parpadeo (todo sobre la onda), y sobre lo oído: frases dichas dos veces, arranques en falso, palabras del guion que
se han perdido y muletillas sueltas. Un MAL no se esconde: se arregla o se dice. Deja cortes/VIDEO/revision-corte.txt y sale con 1 si hay alguno.
"""
import json
import sys
from difflib import SequenceMatcher
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(AQUI.parent / "motor")]
import arranques  # noqa: E402
import escucha  # noqa: E402
import onda  # noqa: E402
import rutas  # noqa: E402
import tramos  # noqa: E402

SUELTAS = {"eh", "em", "vale", "bueno", "pues", "o sea", "a ver", "mira"}


def por_frases(f, dura):
    """Lo que se oye en el corte acabado, de 20 en 20 segundos y partiendo solo en silencios: así no se come nada."""
    T, t, W = onda.medir(str(f))["tramos"], 0.0, []
    while t < dura - .05:
        z = max([y + .06 for (_, y), (x, _) in zip(T, T[1:]) if t + 4 < y < t + 20 and x - y > .12] or [min(dura, t + 20)]) if dura - t > 22 else dura
        W += [w for w in escucha.oir(str(f), t, z)["palabras"] if t - .05 <= w[1] < z + .05]
        t = z
    return W


def de_quien(P, g, k):
    """(plano, si es su primera palabra) de la palabra número k de lo elegido para el gancho g."""
    for x in [x for x in P if x["bloque"] in ((g, "C") if g == "H1" else (g,))]:
        w = len(tramos.norma(x["frase"]))
        if k < w:
            return x, k == 0
        k -= w
    return None, False


def revisa(n):
    B = rutas.CORTES / n
    sueltas = []  # las muletillas que nadie eligió y se oyen: `corta` las quita solo
    p, mal, nota = json.loads((B / "plan.json").read_text()), [], []
    P, F = p["planos"], p["bruto"]
    e = onda.energia(onda.audio(F))
    T = [(a, b) for a, b, *_ in p["tramos"]]
    bl = sorted({x["bloque"] for x in P}, key=lambda b: (b == "C", b))
    for g in [b for b in bl if b != "C"]:
        t, Q = 0.0, []
        for x in [x for x in P if x["bloque"] in ((g, "C") if g == "H1" else (g,))]:
            Q.append(dict(a=x["in"], b=x["out"], t=t, bloque=g, alarga=x.get("alarga")))
            t += x["out"] - x["in"]
        m = onda.comprobar(Q, T, lambda a, b: [v for v, _ in onda.valles(e, a, b)], lambda x: onda.calla(e, x), lambda a, b: [v for v, _ in onda.vueltas(e, a, b)]) + onda.con_aire([q for q in Q if not q["alarga"]], e)
        mal += [f"{'' if g == 'H1' else f'gancho {g[1]}: '}{x}" for x in m]
        f = (B if g == "H1" else B.with_name(f"{n}-h{g[1]}")) / ("audio/corte.wav" if g == "H1" else "audio/hook.wav")
        if not f.exists():
            continue
        W = por_frases(f, t)
        oido, debe = tramos.norma(" ".join(w[0] for w in W)), tramos.norma(" ".join(x["frase"] for x in P if x["bloque"] in ((g, "C") if g == "H1" else (g,))))
        fines, k = {}, 0  # en qué palabra acaba cada trozo
        for x in [x for x in P if x["bloque"] in ((g, "C") if g == "H1" else (g,))]:
            k += len(tramos.norma(x["frase"]))
            fines[k] = x
        for op, a, z, c, d in SequenceMatcher(None, debe, oido, autojunk=False).get_opcodes():
            q, r = debe[a:z], oido[c:d]
            if op == "equal" or tramos.parecido(" ".join(q), " ".join(r)) > .7 and q and r:
                continue
            if op == "insert" and " ".join(r) in SUELTAS:
                w, primera = de_quien(P, g, a)
                if w and primera:
                    sueltas.append(dict(tramo=w["tramos"][0], quita=" ".join(r), lado="principio", por="muletilla", oido=True))
                mal.append(f"MULETILLA: se oye «{' '.join(r)}» antes de «{' '.join(debe[a:a + 3])}»")
                continue
            if op == "delete" and z in fines and z - a < 3:
                w = fines[z]
                mal.append(f"FINAL PERDIDO {w['out']:.2f} del bruto: no se oye «{' '.join(q)}», lo último del trozo {w['tramos'][-1]}. Si de verdad falta, en eleccion.json: \"alarga\": [{{\"tramo\": {w['tramos'][-1]}, \"lado\": \"final\", \"segundos\": 0.3}}]")
                continue
            x = f"debía sonar «{' '.join(debe[max(0, a - 2):z + 2])}» y suena «{' '.join(oido[max(0, c - 2):d + 2])}»"
            (mal if max(len(q), len(r)) >= 3 else nota).append(("SE OYE DISTINTO: " if max(len(q), len(r)) >= 3 else "oído distinto (una o dos palabras, puede ser el oído): ") + x)
        G = tramos.norma(p["guion"])
        for k in range(len(oido) - 5):  # una frase de cuatro palabras o más dicha dos veces seguidas o casi, que el guion no lleva así
            s = oido[k:k + 4]
            j = next((j for j in range(k + 4, min(len(oido) - 3, k + 14)) if oido[j:j + 4] == s), None)
            if j and arranques.con_peso(s) and sum(G[i:i + 4] == s for i in range(len(G))) < 2:
                mal.append(f"FRASE REPETIDA: «{' '.join(oido[k:j + 4])}»")
                break
        mal += [f"ARRANQUE EN FALSO {s:.2f}: «{x}»" for s, x in arranques.en_subs([(w[1], w[0]) for w in W], p["guion"])]
        for a, z in zip(W, W[1:]):
            if z[1] - a[2] > .9:
                mal.append(f"SILENCIO {a[2]:.2f}: {z[1] - a[2]:.2f} s entre «{a[0]}» y «{z[0]}»")
    mal += [f"SIN RESOLVER AL ELEGIR: {x}" for x in p["quejas"]] + [f"NO ESTÁ GRABADO: {x}" for x in p["faltan"]]
    o = [f"MAL  {x}" for x in dict.fromkeys(mal)] + [f"nota {x}" for x in dict.fromkeys(nota)]
    t = f"\nREVISIÓN DEL CORTE: {len(set(mal))} MAL, {len(set(nota))} notas\n" + "\n".join(o)
    (B / "revision-corte.txt").write_text(t.strip() + "\n")
    (B / "muletillas.json").write_text(json.dumps(sueltas, ensure_ascii=False))
    print(t, flush=True)
    print(f"\nMíralo y óyelo: {B / 'corte-revision.mp4'}" if (B / "corte-revision.mp4").exists() else "")
    if mal:
        print(f"Cómo se arregla: en {B / 'eleccion.json'} se cambia qué trozos entran (los números, en tramos-oidos.txt) y se lanza  ./maqueta corta {n} --eleccion\nSi un MAL no es de verdad, se comprueba oyéndolo y se dice por qué.")
    return bool(mal)


if __name__ == "__main__":
    sys.exit(revisa(sys.argv[1]))
