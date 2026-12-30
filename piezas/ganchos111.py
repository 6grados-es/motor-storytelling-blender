"""El arranque nuevo del 111 («PON AGENTES A TRABAJAR»): un portátil enorme con una montaña de tareas de colores encima; los clauditos salen de la pantalla, cada uno se lleva una, y la mesa pasa de montaña a orden, con todos trabajando. Reglas: docs/GUIA.md."""
import math
import random

import numpy as np
from taller import *
from piezas import agentes as G_
from piezas.agentes import *
from piezas.laton import funde
from piezas.munecos import padre, pega
from piezas.vbot_automata import _blando, arco, mueve

sen, cos = math.sin, math.cos
VIVOS = ("#F5B82E", "#2D6FD6", "#EC6FA0", "#2FA66A", "#E4472F")
CREMA_, TINTA_ = "#FBF1DC", "#241B17"


def tarea(k, i=0):
    """Una tarea tumbada, de color y gorda: 0 sobre, 1 factura, 2 gráfica, 3 carpeta. Centrada, su base en z = 0."""
    col = VIVOS[i % 5]
    n = f"tarea-{k}-{col}"
    if not D.meshes.get(n):
        P_ = V.pintada
        if k == 0:
            o = [caja("s", (.040, .028, .0030), P_(col), r=.0006), recorte("solapa", [[(-.0190, .0132), (.0, -.0030), (.0190, .0132)]], .0010, P_(CREMA_), (0, 0, .0030))]
        elif k == 1:
            o = [caja("f", (.029, .038, .0024), P_(CREMA_), r=.0005), caja("cab", (.029, .0080, .0008), P_(col), (0, .015, .0024), r=.0001)]
            o += [caja("l", (.019 - .004 * j, .0022, .0006), P_(TINTA_), (-.002 * j, .005 - .0060 * j, .0024), r=0) for j in range(3)] + [caja("tot", (.0100, .0050, .0008), P_(col), (.0065, -.0145, .0024), r=0)]
        elif k == 2:
            o = [caja("g", (.040, .030, .0024), P_(CREMA_), r=.0005)] + [caja("b", (.0060, .008 + .0045 * j, .0010), P_(VIVOS[(i + j) % 5]), (-.0125 + .0083 * j, -.0115 + (.008 + .0045 * j) / 2, .0024), r=0) for j in range(4)]
        else:
            o = [caja("c", (.041, .029, .0046), P_(col), r=.0008), caja("pes", (.0150, .0060, .0030), P_(col), (-.011, .0170, .0004), r=.0005), caja("hoja", (.037, .0010, .0024), P_(CREMA_), (0, -.0146, .0011), r=0)]
        funde(n, o, 40)
    return obj("tarea", D.meshes[n])


def monton(c):
    """La montaña de tareas sobre el portátil se queda en nada: de la pantalla salen clauditos, cada uno se lleva una, el resto acaba en pilas rectas, y la mesa se llena de ellos trabajando. Al final la cámara entra por la pantalla."""
    R = random.Random(7)
    escenario((0, 0, .06), semilla=3, gira=4, estante=.62, luz=1.12)
    p = portatil((0, .046, 0), 0, .196, .100, .128, 9, 1.25)
    app(p, "codigo")
    g = p["g"] + .002
    en_ = lambda x, z: en_pantalla(p, x, z, -.002)
    # quién va a dónde: (x, y, z, giro, oficio)
    S = [(-.004, -.098, 0, 0, "pinta"), (.055, .032, g, 0, "teclea"), (-.054, .034, g, 0, "teclea"), (.001, .022, g, 0, "teclea"),
         (-.071, -.036, 0, 14, "sella"), (.072, -.036, 0, -14, "pinta"), (-.024, -.036, 0, 4, "lanza"), (.026, -.038, 0, -4, "sella"),
         (-.056, -.096, 0, 12, "carga"), (.050, -.096, 0, -12, "carga")]
    N = len(S)
    T0 = [-.17, .12, .22, .32, .42, .52, .62, .72, .82, .93]
    # la montaña
    M, n = [], 58
    for i in range(n):
        h = (i / n) ** .85  # 0 abajo, 1 arriba
        rr, a = .082 * (1 - h) ** .8 * R.uniform(.25, 1) ** .5, R.uniform(0, 2 * math.pi)
        M.append((np.array([1.05 * rr * cos(a), -.018 + .62 * rr * sen(a), .006 + .098 * h]), (R.uniform(-26, 26), R.uniform(-26, 26), R.uniform(0, 360)), h))
    M.sort(key=lambda m: -m[2])  # se va de arriba abajo
    pilas = [(-.106, .010), (.107, .010), (-.108, -.030), (.110, -.026)]
    for i, (a, ga, h) in enumerate(M):
        o = tarea(i % 4, i)
        t0 = .10 + 1.05 * (i / n) ** .9 + R.uniform(-.02, .02)
        q = i % 4
        k = i // 4
        b, gb = np.array([*pilas[q], .0002 + .0047 * k]), (0, 0, R.uniform(-5, 5) + (90 if q == 1 else 0))
        f = arco(a, b, t0, t0 + .36, .050 + .03 * R.random())
        tiembla = R.uniform(0, 6)
        mueve(o, c, lambda t, f=f, a=a, t0=t0, e=tiembla: f(t) + (np.array([.0009 * sen(31 * t + e), 0, .0012 * abs(sen(23 * t + e))]) if t < t0 else 0), lambda t, ga=ga, gb=gb, t0=t0: tuple(np.array(ga) + (np.array(gb) + (360, 0, 0) - np.array(ga)) * _blando((t - t0) / .36)))
    # lo que van terminando, que sigue llegando a las pilas hasta el final
    for i in range(20):
        o, q = tarea(i % 4, i + 3), i % 4
        x, y = S[3 + i % 7][:2]
        t0 = 1.18 + .058 * i
        b = np.array([*pilas[q], .0002 + .0047 * (n // 4 + i // 4)])
        f = arco((x, y - .006, .040), b, t0, t0 + .32, .055)
        mueve(o, c, f, lambda t, t0=t0, i=i, q=q: (360 * _blando((t - t0) / .32), 0, (90 if q == 1 else 0) + 4 * sen(i)))
        surge(o, c, (0, 0), (t0 - .02, 0), (t0 + .06, 1), (c.dura, 1))
    # los clauditos
    for i, (x, y, z, gi, que) in enumerate(S):
        t0, d = T0[i], .34
        o = claudito((x, y, z), gi, .034, "feliz" if i % 3 == 0 else "normal")
        ta = t0 + d
        ya = lambda t, ta=ta: _blando((t - ta) / .14)
        baja = lambda t, i=i: (.5 + .5 * cos(2 * math.pi * (t + .13 * i) / .36)) ** 1.6
        mas = {"teclea": lambda t, i=i, ya=ya: ((0, 0, .012 * abs(sen(8.4 * t + i)) * ya(t)), (0, 6 * sen(8.4 * t + i) * ya(t), 0)),
               "sella": lambda t, b=baja, ya=ya: ((0, 0, 0), ((3 + 10 * b(t)) * ya(t), 0, 0)),
               "pinta": lambda t, i=i, ya=ya: ((0, 0, 0), (0, 7 * sen(9 * t + i) * ya(t), 0)),
               "carga": lambda t, i=i, ya=ya: ((0, 0, .0040 * abs(sen(5.5 * t + i)) * ya(t)), (0, 6 * sen(5.5 * t + i) * ya(t), 0))}.get(que)
        sale(o, c, en_(-.004 if i == 0 else -.045 + .030 * (i % 4), .020 if i == 0 else -.012 + .010 * (i % 3)), (x, y, z), t0, d, .085 if i == 0 else .050, gi, mas=mas)
        if que == "teclea":
            for l, e in (("i", 0), ("d", 1.5)):
                brazo(o, c, l, lambda t, e=e, i=i, ya=ya: (150 - (86 - 50 * sen(15 * t + e + i)) * ya(t), 14))
        elif que == "sella":
            ad = np.array([sen(rad(gi)), -cos(rad(gi))]) * .026
            ms = caja("mesita", (.034, .024, .0110), V.nogal(), (x + ad[0], y + ad[1], 0), (0, 0, gi), r=.0008)
            surge(ms, c, (0, 0), (ta - .08, 0), (ta + .06, 1), (c.dura, 1))
            for l in "id":
                brazo(o, c, l, lambda t, b=baja, ya=ya: (150 - (48 + 32 * b(t)) * ya(t), -18 * ya(t)))
            s1, h1 = V.sello(.95), tarea(1, i)
            h1.location, h1.rotation_euler.z, h1.scale = (x + ad[0], y + ad[1], .0112), rad(gi + 90), (.62,) * 3
            mueve(s1, c, lambda t, b=baja, ad=ad, x=x, y=y: (x + ad[0], y + ad[1], .0136 + .0120 * (1 - b(t))), lambda t: (0, 0, 0))
            surge(s1, c, (0, 0), (ta, 0), (ta + .10, 1), (c.dura, 1))
            surge(h1, c, (0, 0), (ta, 0), (ta + .10, .62), (c.dura, .62))
        elif que == "pinta":  # levanta una gráfica barra a barra
            ad = np.array([sen(rad(gi)), -cos(rad(gi))]) * .024
            for j in range(4):
                u = np.array([cos(rad(gi)), sen(rad(gi))]) * (-.0135 + .0090 * j)
                b_ = caja("barra", (.0070, .0070, 1), V.pintada(VIVOS[(j + i) % 5]), (x + ad[0] + u[0], y + ad[1] + u[1], 0), (0, 0, gi), r=0)
                from piezas.laton import _graba
                _graba(b_, -1 / FPS, scale=[(max(.001, _blando((q_ / FPS - ta - .10 * j + .02) / .04)),) * 2 + (max(.0004, (.008 + .0062 * j) * _blando((q_ / FPS - ta - .10 * j) / .16) * (1 + .16 * sen(9 * q_ / FPS + 1.3 * j))),) for q_ in range(-1, round(c.dura * FPS) + 3)])
            for l, e in (("i", 0), ("d", 2.2)):
                brazo(o, c, l, lambda t, e=e, i=i, ya=ya: (150 - (50 - 34 * sen(9 * t + e + i)) * ya(t), 10))
        elif que == "carga":  # una caja o un taco de papeles por encima de la cabeza, arriba y abajo
            for l in "id":
                brazo(o, c, l, lambda t, i=i: (164 + 7 * sen(11 * t + i), 5))
            q = tarea(3 if i % 2 else 0, i + 2)
            q.scale = (1.05,) * 3
            f = arco((0, -.020, .100), (x, y, z + .037), ta - .18, ta + .06, .020)
            mueve(q, c, lambda t, f=f, i=i, ta=ta: f(t) + (0, 0, .0070 * abs(sen(5.5 * t + i)) * _blando((t - ta - .06) / .1)), lambda t, gi=gi, i=i: (0, 5 * sen(11 * t + i), gi))
        else:  # lanza: sobres al aire, de mano en mano
            for j in range(3):
                q = tarea(0, i + j)
                T_ = .54

                def va(t, j=j, x=x, y=y, i=i):
                    u = ((t + T_ * j / 3) % T_) / T_
                    lado = 1 if int((t + T_ * j / 3) / T_) % 2 else -1
                    return (x + lado * (.0185 * (1 - 2 * u)), y - .012, .036 + .034 * 4 * u * (1 - u))
                mueve(q, c, va, lambda t, j=j: (60, 420 * t + 120 * j, 0))
                surge(q, c, (0, 0), (ta, 0), (ta + .10, .55), (c.dura, .55))
            for l, e in (("i", 0), ("d", math.pi)):
                brazo(o, c, l, lambda t, e=e, ya=ya: (150 - (58 - 22 * sen(2 * math.pi * t / .54 + e)) * ya(t), 16))
        parpadea(o, c, .37 * i)
    ce = en_(0, 0)
    k = recorrido(c, (0, (.034, -.455, .272), (0, 0, .094), (0, -.02, .06)), (1.20, (.010, -.440, .272), (0, 0, .084), (0, -.03, .05)), (max(1.3, c.dura - .42), (-.014, -.424, .262), (0, 0, .080), (0, -.03, .05)), (c.dura, (0, -.250, .135), tuple(ce), tuple(ce)), lente=44, f=13)
    return k
