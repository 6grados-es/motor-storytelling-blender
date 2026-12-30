"""canciones.py [--ver] VIDEO...: reparte las canciones de una tanda en `canciones.json`. Lo que ya está apuntado, ahí o en `V.musica`, no se toca.

1. Las favoritas (`canciones/canciones.json`), en una versión de cada vídeo, cada vez en otra letra y entrando en otro segundo. Es lo que pidió el autor el 28-12-2026 con la de los violines: «que esa
   canción se utilice más, y en los vídeos de storytelling vendría muy bien». Si el vídeo solo tiene una versión (las reediciones), en uno de cada dos.
2. Las demás, entre las que el editor ha dado por buenas y van sin letra: primero las que menos han salido y, a igualdad, las más limpias (`limpias.py`). Nunca dos veces en la misma
   idea (tampoco otra grabación de la misma), ni dos del mismo estilo en un vídeo.
3. La C (o la que diga `V.callada`) va sin canción.

`--ver` lo enseña y no apunta nada."""
import json
import re
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(CASA / "motor"), str(CASA / "herramientas")]
import audio  # noqa: E402
import guion  # noqa: E402
import limpias  # noqa: E402

LISTA, MEDIDAS = CASA / "canciones.json", (CASA / "canciones.json").resolve().parent / ".limpias.json"
VECES = 99  # sin tope: se coge siempre la que menos ha salido
SIN_LETRA = {"ambiental", "banda sonora", "clásica", "electrónica", "jazz"}  # la biblioteca no dice cuáles llevan letra: valen estos estilos, las que se llaman «instrumental» y las que ya se eligieron de oído
idea = lambda n: re.sub(r"^(podcast|vertical|horizontal|partida)-|--.*$", "", n)
de_quien = lambda q: q[0] if isinstance(q, (list, tuple)) else q


def limpieza(C):
    """{fichero: pico de lo que no es nota}, medido una vez por canción y guardado."""
    t = json.loads(MEDIDAS.read_text()) if MEDIDAS.exists() else {}
    if faltan := [c["id"] for c in C if c["id"] not in t]:
        with Pool(5) as p:
            r = p.map(limpias.mide, [(i, None) for i in faltan], chunksize=2)
        t |= {i: x[5] if x else None for i, x in zip(faltan, r)}
        MEDIDAS.write_text(json.dumps(t, indent=1))
    return t


def reparte(videos, ya, C, sucia, M, versiones, dura, vale):
    """{vídeo: {hook: [fichero, segundo]}} de los que faltan. Sin discos ni sonido, para poder probarla."""
    ya = {n: dict(q) for n, q in ya.items()}
    oidas = {de_quien(q) for v in ya.values() for q in v.values()}
    T = {c["id"]: M.titulo_base(c["nombre"]) for c in C}
    fav, resto = [c for c in C if M.favorita(c)], [c for c in C if not M.favorita(c) and sucia.get(c["id"]) is not None]
    tope = sorted(sucia[c["id"]] for c in resto)[int(len(resto) * .75)] if resto else 0  # el cuarto que más golpea, fuera
    resto = [c for c in resto if sucia[c["id"]] <= tope]
    usos = Counter(de_quien(q) for v in ya.values() for q in v.values())
    con = sum(any(M.favorita({"id": de_quien(q)}) for q in v.values()) for v in ya.values())
    solas = 0
    nuevas = {}
    for n in videos:
        if n in ya:
            continue
        H, mias = versiones(n), {}
        suyas = {T.get(de_quien(q)) for v, d in ya.items() if idea(v) == idea(n) for q in d.values()}
        solas += len(H) == 1
        if fav and H and (len(H) > 1 or solas % 2):
            c, h = fav[con % len(fav)], H[con % len(H)]
            E = [e for e in M.favorita(c)["entradas"] if vale(c, dura(n, h), e)]
            if E:
                mias[h] = [c["id"], E[con % len(E)]]
                con += 1
        fam = {c["familia"] for c in fav for q in mias.values() if q[0] == c["id"]}
        for h in H:
            if h in mias:
                continue
            for apura in (False, True):  # si no queda ninguna de otro estilo, se repite estilo, nunca canción
                c = next((c for c in sorted(resto, key=lambda c: (usos[c["id"]], sucia[c["id"]])) if usos[c["id"]] < VECES and T[c["id"]] not in suyas and (apura or c["familia"] not in fam) and vale(c, dura(n, h), None)), None)
                if c:
                    break
            if not c:
                print(f"{n}, versión {'ABCDE'[h - 1]}: ninguna canción de canciones/ le vale (¿dura menos que el vídeo?). Sale sin ella"); continue
            mias[h] = c["id"]
            usos[c["id"]] += 1
            suyas.add(T[c["id"]])
            fam.add(c["familia"])
        ya[n] = nuevas[n] = {str(h): mias[h] for h in sorted(mias)}
    return nuevas


def main(V, ver=False, lista=LISTA):
    import ajustes
    ya = json.loads(lista.read_text()) if lista.exists() else {}
    hay = {c["id"] for c in ajustes.canciones()[0]}
    if quita := [n for n, d in ya.items() if any(de_quien(q) not in hay for q in d.values())]:  # la canción ya no está en canciones/: se le busca otra
        ya = {n: d for n, d in ya.items() if n not in quita}
        ver or lista.resolve().write_text(json.dumps(ya, ensure_ascii=False, indent=1))
    G = {n: guion.carga(n) for n in V if n not in ya}
    G = {n: v for n, v in G.items() if not getattr(v, "musica", None)}
    if not G:
        return print("todos tienen ya sus canciones")
    M, C = ajustes.receta(), ajustes.canciones()[0]
    if not C:
        return print("canciones/ está vacía: los vídeos salen con la voz y los efectos, sin canción")

    def vale(c, d, de):
        try:
            return bool(audio.elige(c["id"], round(d, 1), de))
        except SystemExit:
            return False
    N = reparte(list(G), ya, C, limpieza(C), M, lambda n: [h for h in G[n].hooks if h != G[n].callada], lambda n, h: G[n].dura_hook(h) + G[n].total, vale)
    for n, d in N.items():
        print(n + ": " + " · ".join(f"{'ABCDE'[int(h) - 1]} {audio.elige(de_quien(q), 30, q[1] if isinstance(q, list) else None)[2]}" + (f" (desde {q[1]:.0f} s)" if isinstance(q, list) else "") for h, q in d.items()))
    N = {n: d for n, d in N.items() if d}  # el que se queda sin ninguna se vuelve a mirar la próxima vez
    if not ver:
        lista.resolve().write_text(json.dumps({**ya, **N}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main([q for q in sys.argv[1:] if not q.startswith("--")], "--ver" in sys.argv)
