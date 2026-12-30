"""oye.py VIDEO HOOK DESDE HASTA: qué se dice y qué se ve entre esos segundos de una versión, con el reloj de esa versión y el del tramo"""
import sys; sys.path.insert(0, "motor")
import guion, multiplica as m
n, h, a, b = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
v = guion.carga(n); R = m.receta(v, h); S, voces = m.reparto(v, h, R)
print("receta", R["num"], "vel", R["vel"], "| fotogramas", len(S))
x0, x1 = S[int(a * 30)], S[int(b * 30)]; print("de", x0, "a", x1)
t = v.tramos[x0[0]]; f = {}
for i, (tr, j) in enumerate(S): f.setdefault((tr, j), i)
for w in t.palabras:
    j = round(w["t"] * 30)
    if x0[1] - 45 <= j <= x1[1] + 45:
        c = min((abs(k[1] - j), i) for k, i in f.items() if k[0] == x0[0])[1]
        print(f"{c/30:6.2f} s de la versión | {w['t']:7.2f} a {w.get('f', w.get('fin', 0)):7.2f} del tramo | {w['p']}")
for p in t.planos:
    if p.ini * 30 <= x1[1] + 45 and p.fin * 30 >= x0[1] - 45: print(p.clase, getattr(p, "escena", None) or getattr(p, "nombre", ""), f"{p.ini:.2f}-{p.fin:.2f}")
