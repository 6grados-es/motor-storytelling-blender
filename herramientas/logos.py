"""logos.py MATERIAL MARCAS [--prueba] [--suelto]   los logos del gancho, hechos en el material del vídeo y colgados de hilos. MATERIAL: papel, madera, palacio (mármol y latón). MARCAS: chatgpt+claude, claude, grok+chatgpt+claude…
Como la referencia: el de ChatGPT, en crema sobre una ficha verde; el de Claude, recortado en naranja. Salen sueltos y transparentes en `rodaje/_logos/MATERIAL-MARCAS/`, 90 fotos que se repiten sin salto, y la letra
los pone encima de la promesa (`logos=(…)` en el título de un gancho). Se ruedan una vez y valen para todos los vídeos. Las formas, en `piezas/datos/logos.json`, sacadas del logo oficial de cada marca."""
import json, math, os, subprocess, sys
from pathlib import Path
C = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(C / "motor"), str(C)]
N, ANCHO, ALTO, U = 90, 1080, 500, .0225 / 270  # fotos, píxeles y cuánto mide uno en metros
CENTRO = 322  # a qué altura del vídeo quedan: con 270 px de alto, justo encima de la promesa


def rueda(material, marcas, prueba):
    import bpy, taller as T
    from piezas.munecos import madera
    from piezas.insignias import ESTILO
    F, s = json.loads((C / "piezas/datos/logos.json").read_text()), T.limpia()
    T.calidad(ANCHO, 24 if prueba else 40)
    s.render.resolution_x, s.render.resolution_y, s.render.film_transparent = ANCHO, ALTO, True
    s.render.image_settings.color_mode, s.render.use_persistent_data = "RGBA", False
    papel, gordo, r = material == "papel", *((.0011, .00022) if material == "papel" else (.0042, .00045))
    pinta = lambda c, n: T.papel(c, n) if papel else madera(c, n)
    if material == "palacio":
        import piezas.imposible as I
        from piezas.laton import laton
        pinta = lambda c, n: I.piedra("logo-" + n, "marble_01", .055, c, 0, 2.1, .00003, .2, 1.6, .22, azar=False)
    M = dict(verde=pinta("#3E8F84", "verde"), crema=T.papel("#F4ECDC", "crema") if papel else laton() if material == "palacio" else madera("#F0DDB8", "crema"), naranja=pinta("#D9633E", "naranja"), negro=pinta("#1B1B1D", "negro"))
    if material == "madera":
        for m in M.values():  # la veta, a lo largo de la cara y no del canto
            for q in m.node_tree.nodes:
                if q.type == "MAPPING":
                    e = list(q.inputs["Scale"].default_value); q.inputs["Scale"].default_value = (e[0] * 3.2, e[2] * 3.2, e[1] * 3.2)
    hilo = laton() if material == "palacio" else T.papel("#EDE6D6", "hilo")
    n = len(marcas); S = (.0225 if n < 3 else .0200)
    hueco = .0030 if n < 3 else .0036

    def corta(nombre, forma, mide, grueso, mat, y, padre, r=r):
        o = T.recorte(nombre, [[(a * mide, b * mide) for a, b in q] for q in forma], grueso, mat, r=r)
        o.data.offset, o.data.bevel_resolution = -r, 3
        o.rotation_euler, o.location, o.parent = (math.pi / 2, 0, 0), (0, y, 0), padre
        return o
    for i, m in enumerate(marcas):
        x, z = (i - (n - 1) / 2) * (S + hueco), (ALTO / 2 - CENTRO) * U
        cuelga = bpy.data.objects.new("cuelga", None); s.collection.objects.link(cuelga); cuelga.location = (x, 0, z + .055)
        p = bpy.data.objects.new(m, None); s.collection.objects.link(p); p.parent, p.location = cuelga, (0, 0, -.055)
        p.rotation_euler.y = math.radians((-6, 5, -4)[i % 3] * (1 if n > 1 else .6))
        if m == "claude":
            corta("sol", F["claude"], S * 1.02, gordo, M["naranja"], 0, p)
        else:
            ficha = [(a, b) for a, b in T.redondo(1, 1, .24)]
            corta("ficha", [ficha], S * .97, gordo, M["negro"] if m == "grok" else M["verde"] if m == "chatgpt" else pinta(ESTILO[m][0] or "#F3E3C2", "ficha-" + m), 0, p)
            corta("dibujo", F[m], S * (.66 if m == "chatgpt" else .72), gordo * .7, M["crema"] if m in ("grok", "chatgpt") else pinta(ESTILO[m][1] or "#3E6FE0", "dibujo-" + m), -gordo * .8, p, r=min(r, .00016))
        for q in ((0,) if m == "claude" else (0,)):
            c = bpy.data.meshes.new("hilo"); o = T.torno("hilo", [(.00011, 0), (.00011, .08)], hilo, vueltas=8); o.parent, o.location = cuelga, (q, gordo * .6, -.055 + S * (.05 if m == "claude" else .40))
        for f in range(0, N + 1, 3):  # se mecen y vuelven justo a donde empezaron
            a = 2 * math.pi * f / N
            cuelga.rotation_euler = (0, math.radians(1.5) * math.sin(a + i * 1.9), math.radians(11) * math.sin(a + 1.1 + i * 2.3))
            cuelga.keyframe_insert("rotation_euler", frame=f + 1)
    c = T.camara((0, -.6, 0), (0, 0, 0), 100, 22)
    k = c.data if hasattr(c, "data") else c
    k.type, k.sensor_fit, k.ortho_scale, k.dof.use_dof = "ORTHO", "HORIZONTAL", ANCHO * U, False
    T.foco((-.16, -.24, .17), (0, 0, -.004), 1.45, .05, 4900, nombre="principal")
    T.foco((.17, .10, .13), (0, 0, 0), 1.5, .08, 6900, nombre="contra")
    T.foco((.08, -.4, .02), (0, 0, 0), .30, .3, 5400, nombre="relleno")
    T.ambiente(fuerza=.03)
    sal = C / "rodaje/_logos" / f"{material}-{'+'.join(marcas)}"; sal.mkdir(parents=True, exist_ok=True)
    for f in ((1,) if prueba else range(1, N + 1)):
        q = sal / (f"prueba.png" if prueba else f"{f - 1:03d}.png")
        if prueba or not q.exists():
            T.MOTAS = False; T.suelta(q, f)
    print("LOGOS", sal, flush=True)


def suelto(material, marca, prueba):
    """Un logo solo, sin hilos, que se mece: el que sale al lado de la letra cuando lo nombra mirando a cámara. 60 fotos que se repiten, en `rodaje/_logos/MATERIAL-suelto-MARCA/`."""
    import bpy, taller as T
    from piezas.insignias import tallado
    an, al, n = 480, 330, 60
    s = T.limpia()
    T.calidad(an, 24 if prueba else 40)
    s.render.resolution_x, s.render.resolution_y, s.render.film_transparent = an, al, True
    s.render.image_settings.color_mode, s.render.use_persistent_data = "RGBA", False
    p = tallado(marca, 270 * U, dos_caras=False)
    for f in range(0, n + 1, 3):
        a = 2 * math.pi * f / n
        p.rotation_euler = (math.radians(4) * math.sin(a), math.radians(3) * math.sin(a + .8), math.radians(15) * math.sin(a + 1.3))
        p.keyframe_insert("rotation_euler", frame=f + 1)
    c = T.camara((0, -.6, 0), (0, 0, 0), 100, 22)
    k = c.data if hasattr(c, "data") else c
    k.type, k.sensor_fit, k.ortho_scale, k.dof.use_dof = "ORTHO", "HORIZONTAL", an * U, False
    T.foco((-.16, -.24, .17), (0, 0, -.004), 1.7, .05, 4900, nombre="principal")
    T.foco((.17, .10, .13), (0, 0, 0), 1.5, .08, 6900, nombre="contra")
    T.foco((.08, -.4, .02), (0, 0, 0), .42, .3, 5400, nombre="relleno")
    T.ambiente(fuerza=.05)
    sal = C / "rodaje/_logos" / f"{material}-suelto-{marca}"; sal.mkdir(parents=True, exist_ok=True)
    solo = json.loads(os.environ.get("FOTOS", "{}")).get(marca)  # FOTOS='{"meta": [3, 4]}': solo las que se van a ver, si hay prisa
    for f in ((1,) if prueba else [x + 1 for x in solo] if solo else range(1, n + 1)):
        q = sal / ("prueba.png" if prueba else f"{f - 1:03d}.png")
        if prueba or not q.exists():
            T.MOTAS = False; T.suelta(q, f)
    print("LOGOS", sal, flush=True)


if __name__ == "__main__":
    if "bpy" in sys.modules or "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]; [suelto(a[0], m, "--prueba" in a) for m in a[1].split("+")] if "--suelto" in a else rueda(a[0], a[1].split("+"), "--prueba" in a)
    else:
        import equipo  # noqa: E402
        import rutas
        os.environ.setdefault("CYCLES_CONCURRENT_STATES_MAX", "1048576")
        sys.exit(subprocess.run([*equipo.suave(10), rutas.BLENDER, "-b", "--factory-startup", "-P", __file__, "--", *sys.argv[1:]]).returncode)
