"""Copiado de videos/partida-t1-003--ia/escenas.py: el muro de puertas de arco y el sol que lo dibuja."""
import numpy as np

from taller import *
from piezas import pasillos as Ps


def hoja_arco(ancho, imposta, s):
    """Media puerta de arco, de pie, con la bisagra en x = 0: s = −1 la izquierda, 1 la derecha. Cuarterones y clavos dorados."""
    r, w, q = ancho / 2, ancho / 2, Ps.Obra()
    k = min(1, ancho / 2.4)
    cont = [(-s * w, .01)] + [(0, .01)] + [(s * r * math.cos(a) - s * w, imposta + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 18)]
    cont = [(x + s * .006 * (abs(x) > w - .01), z) for x, z in cont]
    q.corta([cont if s > 0 else cont[::-1]], .10 * k + .02, Ps.nogal(), Ps.FRENTE(), .008)
    n = max(2, round(imposta / 1.25))
    alto = (imposta - .1) / n
    for j in range(n):
        for i in range(1 if ancho < 1.4 else 2):
            c = 1 if ancho < 1.4 else 2
            a = (w - .10 * k) / c
            x0 = .06 * k + i * a
            xs = sorted((-s * (x0 + .05 * k), -s * (x0 + a - .05 * k)))
            z0, z1 = .1 + j * alto + .08 * k, .1 + (j + 1) * alto - .08 * k
            q.caja(*xs, -.10 * k - .02, 0, z0, z1, Ps.nogal(), .02 * k)
            q.caja(xs[0] + .07 * k, xs[1] - .07 * k, -.13 * k - .02, 0, z0 + .07 * k, z1 - .07 * k, Ps.nogal(), .02 * k)
    q.caja(*sorted((-s * (w - .16 * k), -s * (w - .08 * k))), -.24 * k - .02, 0, imposta * .42, imposta * .42 + .55 * k, Ps.dorado(), .015 * k)
    return q.fin("hoja-arco")


def muro_arcos(ps, alto=14, medio=9, grueso=.6):
    """Un muro de yeso con puertas de arco [(x, ancho, imposta)…], sus molduras, sus dos hojas y el cuarto dorado de detrás. Devuelve los ejes de cada puerta."""
    s = Ps.Obra()
    fuera = [(-medio, 0)]
    for x, a, i in ps:
        h = Ps.medio_punto(x, a, 0, i)
        fuera += [h[0]] + h[:1:-1] + [h[1]]
    s.corta([fuera + [(medio, 0), (medio, alto), (-medio, alto)]], grueso, Ps.yeso(), Ps.FRENTE(grueso / 2), .012)
    for x, a, i in ps:
        h, k = Ps.medio_punto(x, a, 0, i), min(1.3, .45 + a / 3)
        for m, g in ((.24 * k, .10 * k), (.15 * k, .18 * k), (.06 * k, .13 * k)):
            o = Ps.medio_punto(x, a, 0, i, m)
            s.corta([[o[0]] + o[:1:-1] + [o[1], h[1]] + h[2:] + [h[0]]], g, Ps.piedra(), Ps.FRENTE(0), .014)
    G = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    s.tira([(d, 8.6 + h) for d, h in ((-.05, 0), (.03, .01), (.04, .06), (.10, .11), (.16, .14), (.22, .16), (.22, .23), (.18, .26), (-.05, .27))], -medio, medio, Ps.piedra(), G)
    Ps.coloca("muro", s.fin("muro"))
    Ps.coloca("suelo", Ps.techo_suelo_llano(2 * medio, 26), (-medio, -15.6, 0))
    ejes = []
    for x, a, i in ps:
        par = []
        for l in (-1, 1):
            e = D.objects.new("eje", None)
            bpy.context.scene.collection.objects.link(e)
            e.location = (x + l * a / 2, .22, 0)
            Ps.coloca("hoja", hoja_arco(a, i, l)).parent = e
            e["abre"] = -l
            par.append(e)
        w, h = Ps.Obra(), i + a / 2
        w.caja(x - a, x + a, 3.2, 3.25, 0, h + 1, Ps.fondo_dorado(), 0)
        w.caja(x - a, x + a, .3, 3.2, -.1, -.001, Ps.losa_clara(), 0)
        for l in (-1, 1):
            w.caja(*sorted((x + l * (a / 2 + .12), x + l * (a / 2 + .16))), .6, 3.2, 0, h + 1, Ps.yeso(), 0)
        Ps.coloca("cuarto", w.fin("cuarto"))
        ejes.append(par)
    return ejes


def tarde_muro(ancho=2.0, a=(1.75, 0, 2.75), w=8.5):
    """El sol de la tarde entra por un ventanal que no se ve y deja su dibujo en el muro."""
    s = Ps.Obra()
    s.corta([Ps.rect(-16, 16, -12, 16), Ps.medio_punto(0, ancho, 0, 3.0)], .1, Ps.negro(), None, 0)
    for x in (-.35, .35):
        s.caja(x - .035, x + .035, 0, 4.2, -.03, .03, Ps.negro(), 0)
    for z in (.75, 1.5, 2.25, 3.0):
        s.caja(-1, 1, z - .035, z + .035, -.03, .03, Ps.negro(), 0)
    d = Vector((1, .85, -.42)).normalized()
    q = Ps.coloca("ventanal", s.fin("ventanal"), Vector(a) - d * 9)
    q.rotation_euler = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()
    q.visible_camera = q.visible_glossy = q.visible_diffuse = False
    Ps.sol(d, w, 4500, .5)
