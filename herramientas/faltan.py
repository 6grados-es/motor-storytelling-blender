"""Control de los subtítulos: cada palabra dicha tiene que leerse.   faltan.py [-v] [VIDEO …]"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
CASA = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(CASA / "motor"))
import guion, letra
V = "-v" in sys.argv; ns = [a for a in sys.argv[1:] if a != "-v"] or sorted(p.name for p in (CASA / "videos").iterdir() if p.is_dir())
mal = 0
for n in ns:
    v = guion.carga(n); d = 0; F, C, G, M, D = [], [], [], [], []
    for k, t in v.tramos.items():
        l = letra.Letra(v, t); W = t.palabras; vis = {}
        for p in t.planos:
            for a, z, L in l.B[id(p)]:
                ws = [w for x in L for w in x]
                for w in ws:
                    for j in w.js: vis[j] = (max(a, w.t), z)
                    if len(w.js) > 1: G.append(f"{w.texto}={'+'.join(W[j]['p'] for j in w.js)}")
                    elif w.js and letra.limpia(w.texto) != letra.limpia(W[w.js[0]]["p"]): M.append(f"{W[w.js[0]]['p']}>{w.texto}")
                if z - a < .22: C.append(f"{k} {a:.2f} {z - a:.2f}s {' '.join(w.texto for w in ws)}")
                if len(ws) > 4: G.append("LARGO " + " ".join(w.texto for w in ws))
        for j, w in enumerate(W):
            d += 1
            if j in l.tapa: continue
            if j not in vis:
                esc = next((p for p in reversed(t.planos) if p.rodado[0] - .13 <= w["t"]), t.planos[0])
                (D if getattr(v, "escrito", {}).get(esc.k.get("usa") or getattr(esc, "nombre", "")) else F).append(f"{k}:{w['t']:.2f}:{w['p']}")
            elif vis[j][0] - w["t"] > .45 or vis[j][1] <= vis[j][0]: F.append(f"TARDE {k}:{w['t']:.2f}:{w['p']} +{vis[j][0] - w['t']:.2f}")
    mal += len(F)
    print(f"{n:38} dice {d:4} · sin leer {len(F)} · dentro de la escena {len(D)} · cortos {len(C)}")
    if V:
        for q, x in (("SIN LEER", F), ("cortos", C), ("varias en una", G), ("corregidas", M), ("en la escena", D)):
            if x: print(f"     {q}: " + " | ".join(x))
sys.exit(bool(mal))
