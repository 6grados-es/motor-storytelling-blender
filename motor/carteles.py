"""Dónde cae en la imagen, fotograma a fotograma, todo lo que se LEE dentro de una escena: placas, letreros y hojas de calendario. Con eso el montaje voltea la escena entera y deja la letra al derecho, sin volver a rodar
(revisor, 27-12: en el 100 casi todas las escenas llevan placas y salían iguales en las cinco versiones).

  python motor/carteles.py VIDEO [ESCENA...]     monta cada escena en Blender, sin fotografiar nada (unos segundos), y escribe rodaje/VIDEO/ESCENA/carteles.json
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def dentro():  # en Blender
    import importlib.util
    sys.path[:0] = [str(AQUI), str(AQUI.parent)]
    import taller as T
    from bpy_extras.object_utils import world_to_camera_view as ve
    from mathutils import Matrix, Vector
    q = json.loads(sys.argv[-1])

    class Momento:
        def __init__(s, dura, palabras):
            s.dura, s.palabras, s.n = dura, palabras, round(dura * T.FPS)

        def en(s, palabra, vez=1, si_no=None):
            k = [t for p, t in s.palabras if p.lower().strip(".,¿?¡!:;") == palabra.lower()]
            return k[vez - 1] if len(k) >= vez else si_no
    sp = importlib.util.spec_from_file_location("escenas", q["fichero"])
    m = importlib.util.module_from_spec(sp)
    s = T.limpia()
    sp.loader.exec_module(m)
    T.calidad(q["ancho"], 1)
    getattr(m, q["escena"])(Momento(q["dura"], q["palabras"]))
    s, D = T.bpy.context.scene, T.bpy.data
    T.bpy.context.view_layer.update()
    W, H = s.render.resolution_x * s.render.resolution_percentage / 100, s.render.resolution_y * s.render.resolution_percentage / 100
    base, grupos, G = lambda o: o.name.split(".")[0], {}, []
    for o in D.objects:
        if o.type == "FONT" and base(o) == "letras":
            grupos.setdefault(o.parent.name if o.parent else o.name, []).append(o)
    for n, L in grupos.items():
        a, borde = L[0], .0
        M = a.matrix_world.normalized()  # el plano de la letra: x hacia la derecha de quien lee, y hacia arriba
        chapa = [o for o in (a.parent.children if a.parent else ()) if base(o) in ("placa", "marco-rotulo")]
        P = [M.inverted() @ (o.matrix_world @ Vector(c)) for o in chapa or L for c in o.bound_box]
        x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
        if chapa:  # la chapa entera, que es igual por los dos lados: el borde cae en su canto y no se ve
            g = -.015 * (y1 - y0)
        else:
            g, borde = .22 * (y1 - y0), .10
        z = max((M.inverted() @ (o.matrix_world @ Vector(c))).z for o in L for c in o.bound_box)
        R = a.matrix_world.inverted() @ M
        G.append((a, [R @ Vector(c) for c in ((x0 - g, y1 + g, z), (x1 + g, y1 + g, z), (x1 + g, y0 - g, z), (x0 - g, y0 - g, z))], borde, n))
    for o in D.objects:  # la hoja del calendario que está encima
        if base(o) == "hoja-14":
            c = o.parent
            a_, h_ = .046 / 2, .056
            G.append((c, [Vector(k) for k in ((-a_, 0, .0062), (a_, 0, .0062), (a_, -h_, .0062), (-a_, -h_, .0062))], .0, o.name))
    sal, cam = [dict(nombre=n, borde=b, q=[], ve=[]) for _, _, b, n in G], s.camera
    for f in range(q["n"]):
        s.frame_set(f + 1)
        if f % max(1, q["n"] // q.get("mira", 7)) == 0:  # ¿lo tapa algo? Una rejilla de puntos de la placa, mirados desde la cámara
            dg, ojo = T.bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation
            for (o, c, b, _), z in zip(G, sal):
                w, si, hay = [o.matrix_world @ k for k in c], 0, 0
                for i in range(9):
                    for j in (.25, .5, .75):
                        p = w[0].lerp(w[1], (i + .5) / 9).lerp(w[3].lerp(w[2], (i + .5) / 9), j)
                        u = ve(s, cam, p)
                        if not (0 < u.x < 1 and 0 < u.y < 1 and u.z > 0):
                            continue
                        hay += 1
                        r = s.ray_cast(dg, ojo, (p - ojo).normalized(), distance=max(.001, (p - ojo).length - .0016))
                        si += not r[0]
                if hay > 5:
                    z["ve"].append([f, round(si / hay, 2)])
        for (o, c, _, _), z in zip(G, sal):
            v = [ve(s, s.camera, o.matrix_world @ k) for k in c]
            z["q"].append([[round(p.x * W, 2), round((1 - p.y) * H, 2)] for p in v] if all(p.z > 0 for p in v) else None)
    Path(q["sal"]).write_text(json.dumps(dict(ancho=W, alto=H, carteles=sal)))
    print("CARTELES", q["escena"], "tapadas:", {z["nombre"]: min(v for _, v in z["ve"]) for z in sal if z["ve"] and min(v for _, v in z["ve"]) < .95} or "ninguna", flush=True)


def fuera(n, solo):
    import os
    import subprocess
    import time
    sys.path[:0] = [str(AQUI)]
    import equipo  # noqa: E402
    import guion
    v, hechas = guion.carga(n), set()
    import rutas
    B = rutas.BLENDER
    for e in v.lista:
        if e.nombre in hechas or (solo and e.nombre not in solo) or (not solo and e.nombre not in getattr(v, "se_lee", ())):
            continue
        hechas.add(e.nombre)
        d = AQUI.parent / "rodaje" / n / e.nombre
        N = max(int(x.stem) for x in d.glob("[0-9]*.png")) + 1
        t = time.time()
        q = dict(fichero=str(v.escenas_py), escena=e.funcion, dura=e.largo, palabras=e.palabras, ancho=720, n=N, sal=str(d / "carteles.json"))
        r = subprocess.run([*equipo.suave(8), B, "-b", "--factory-startup", "-P", str(Path(__file__).resolve()), "--", json.dumps(q)], capture_output=True, text=True, timeout=240)
        l = [x for x in r.stdout.splitlines() if x.startswith("CARTELES")]
        if l and not l[0].endswith("ninguna"):  # con algo delante: se vuelve a mirar, más seguido, para saber cuándo se destapa
            r = subprocess.run([*equipo.suave(8), B, "-b", "--factory-startup", "-P", str(Path(__file__).resolve()), "--", json.dumps({**q, "mira": 30})], capture_output=True, text=True, timeout=240)
            l = [x for x in r.stdout.splitlines() if x.startswith("CARTELES")]
        print(l[0] if l else f"FALLA {e.nombre}: " + (r.stdout + r.stderr)[-600:], f"· {N} fotogramas, {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        fuera(sys.argv[1], sys.argv[2:])
    else:
        dentro()
