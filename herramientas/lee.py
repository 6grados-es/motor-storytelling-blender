"""Qué se lee y cuándo, sin pintar nada: lee.py VIDEO"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'motor'))
import guion, letra
V=guion.carga(sys.argv[1])
for t,T in V.tramos.items():
    l=letra.Letra(V,T); q=[]
    for p in T.planos:
        q.append(f"  [{p.clase} {getattr(p,'nombre','')} {p.ini:.2f}-{p.fin:.2f}]")
        for a,z,b in l.B[id(p)]:
            q.append(f"{a:.2f}-{z:.2f} {'(bajo el título) ' if a<l.hasta-.01 else ''}{'  /  '.join(' '.join(('*' if w.grande else '')+('_' if w.serif else '')+w.texto for w in x) for x in b)}" + ("  <<< corto" if z-a<.25 else ""))
    print(f"== {t}, título: {' '.join(w.texto for x in l.T[0] for w in x) if l.T else '-'} (hasta {l.hasta:.2f})"); print("\n".join(q))
