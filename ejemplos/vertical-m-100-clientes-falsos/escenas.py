"""Las escenas de «mil clientes de madera». Cada función monta una y recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz.

Mundo: la mesa de nogal de piezas/mesa.py, clientes de haya sin pintar (piezas/v100_gente.py) y tu producto, la caja roja: es lo único vivo.
"""
import math

import numpy as np

from taller import *
from piezas import atrezzo as A
from piezas.cuatro import sacude
from piezas.fichas import brillos, torre
from piezas.mesa import ligera, mesa_nogal
from piezas.munecos import madera, padre, pega
from piezas.v100_gente import anda_, bocadillo, cliente, hacia, hilo_rojo, panal, portatil, prende, producto, puertas, salta_, prota, suave01, tiempo, turba

rad = math.radians


def espalda(c):
    """El producto entra a toda prisa por el pasillo que le abre la gente, frena en seco en el tercer «para» y todos, en oleada, le dan la espalda y se apartan."""
    ligera()
    mesa_nogal((0, .02, .03), gira=6, luz=1.45, relleno=1.6)
    brillos((0, 0, .02), .9)
    t = max(.42, c.en("para", 3, si_no=.44) + .06)
    T = tiempo(c)
    b = producto((0, 0, 0), 8, .030)
    y = lambda s: np.interp(np.clip(s / t, 0, 1), np.linspace(0, 1, 30), .235 * (1 - np.linspace(0, 1, 30)) ** 1.55)
    for s in T[:, 0]:
        f = 12 * math.exp(-(s - t) * 9) * math.cos((s - t) * 30) if s >= t else -4 * min(1, (t - s) * 5)
        clave(b, s, location=(0, float(y(s)) + .00004 * (round(s * 30) % 2), 0), rotation_euler=(rad(max(-3, f)), 0, rad(8 + 10 * float(y(s)) / .235)))
    ritmo(b, "LINEAR")
    S = panal(-.29, .29, -.20, .62, .0275, .0030, 3)
    d = np.hypot(S[:, 0], S[:, 1])
    S = S[(np.abs(S[:, 0]) > .030) & ((d > .046))]
    x, w, d = S[:, 0][None], S[:, 1][None], np.hypot(S[:, 0], S[:, 1])[None]
    B = y(T)
    g = np.random.default_rng(4)
    r = g.uniform(-1, 1, (1, S.shape[0]))
    v = suave01((T - (t + .10 + d * 1.5 + .06 * r)) / .30)  # la oleada: del producto hacia fuera
    mira_, fuera = hacia(-x, B - w), hacia(x, w)
    mira_ = fuera + math.pi + np.arctan2(np.sin(mira_ - fuera - math.pi), np.cos(mira_ - fuera - math.pi))
    a = mira_ + (fuera - mira_) * v + .10 * r
    se = np.clip((T - t - .55 - .1 * np.abs(r)) / .9, 0, 2)
    z, l = anda_(T, 3.4, 3 * r, np.clip(se * 6, 0, 1))
    k = .058 * se / np.maximum(d, .05)
    P = np.stack([x + x * k, w + w * k, z + .008 * np.sin(math.pi * v)], -1)
    turba(c, P, a, .10 * (1 - v) + .02, l)
    sacude(rodada(c, (.050, -.400, .185), (.002, .030, .066), 44, 6.3, (0, 0, .02), empuje=.08, lado=-.03), (t, .0012))


def _riada(c, T, port, n=330, desde=-1.7, v=.165, semilla=2):
    """Los que salen de la pantalla: brotan a lo ancho, bajan del teclado y se abren en abanico hacia la cámara."""
    g = np.random.default_rng(semilla)
    carriles = 9
    j = np.arange(n) % carriles
    j = np.concatenate([g.permutation(carriles) for _ in range(n // carriles + 1)])[:n]
    fin = T[-1, 0]
    nace = np.sort(desde + (fin - desde) * (np.arange(n) // carriles + g.uniform(-.2, .2, n)) / (n // carriles))
    u = (j - (carriles - 1) / 2) / ((carriles - 1) / 2)
    r = g.uniform(-1, 1, n)
    s = np.maximum(T - nace[None], 0) * v * (1 + .05 * r)
    x0, y0 = u * .080, port["y"] + .010
    q = u * rad(33) + .05 * r
    abre = np.maximum(s - .10, 0)
    x = x0 + np.sin(q) * abre
    y = y0 - s + (1 - np.cos(q)) * abre
    borde = -port["fondo"] / 2
    base = port["suelo"] * (1 - suave01((borde + .006 - y) / .012))
    h, l = anda_(T, 4.2, 6 * r, 1.0, .0052, .11)
    P = np.stack([x, y, base + h * (s > .012)], -1)
    return P, q * suave01(abre / .05) + .12 * r, l


def riada(c):
    """Del portátil salen clientes de madera a cientos: atraviesan la pantalla, bajan del teclado y se vienen encima de la cámara."""
    ligera()
    mesa_nogal((0, -.05, .04), gira=4, luz=1.05, contra=.7)
    brillos((0, 0, .06), .6)
    p = portatil((0, .02, 0), 0, luz=1.3)
    p["fondo"] = .130
    P, a, l = _riada(c, tiempo(c), p)
    P[..., 1] += .02
    turba(c, P, a, .05, l)
    recorrido(c, (0, (-.030, -.420, .126), (0, 0, .070), (0, -.07, .03)), (c.dura, (.035, -.560, .170), (0, -.03, .062), (0, -.14, .03)), lente=40, f=6.3)


def corro(c):
    """Desde el suelo, pegados al producto: un corro de clientes se le echa encima, lo miran de arriba abajo y uno le da un empujón."""
    mesa_nogal((0, .02, .05), gira=-7, luz=1.4, contra=.9, relleno=1.8)
    brillos((0, 0, .02), 1)
    foco((.02, -.16, .03), (0, .02, .06), .16, .10, 4600, nombre="desde-abajo")
    b = producto((0, -.012, 0), 24, .0235)
    t = .62
    for s, x, g in ((0, 0, 24), (t, 0, 24), (t + .10, .0055, 15), (t + .22, .0050, 17), (c.dura, .0052, 17)):
        clave(b, s, location=(x, -.012, 0), rotation_euler=(0, 0, rad(g)))
    ritmo(b, "SINE")
    r = random.Random(5)
    L = [(ang, .0500 + .002 * (i % 2), i) for i, ang in enumerate((-14, 17, 47, 77, 104, 134, 164, 195))]
    L += [(ang, .082, i + 3) for i, ang in enumerate((8, 34, 62, 90, 118, 147, 173))]
    for n, (ang, d, tipo) in enumerate(L):
        x, y = d * math.cos(rad(ang)), d * math.sin(rad(ang))
        fuera = d > .06
        q = cliente(tipo, (x, y, 0), math.degrees(float(hacia(-x, -y))) + r.uniform(-6, 6), alto=(.092 if fuera else .066) + r.uniform(-.003, .003))
        t0 = .03 * n % .22
        w = 11 if fuera else 17
        e = q["entero"]
        for s, k in ((0, .35), (.30 + t0, 1.0), (.75 + t0, .82), (1.2 + t0, 1.05), (c.dura + .4, .95)):
            clave(e, s, rotation_euler=(rad(w * k), 0, 0))
        ritmo(e, "SINE")
        a = r.uniform(6, 14) * (1 if n % 2 else -1)
        anda(q["cabeza"], (0, -6, a), (.35 + t0, -24, -a * .4), (.80 + t0, -20, a), (c.dura + .3, -27, -a))
        if n == 6:
            for s, k in ((t - .16, 13), (t, 24), (t + .2, 14)):
                clave(e, s, rotation_euler=(rad(k), 0, 0))
    rodada(c, (.012, -.134, .0100), (.001, .010, .0500), 25, 9, (0, .02, .035), empuje=.13, lado=-.018)


def _trazo(puntos, paso, ancho, filas=3):
    """Sitios cada `paso` metros por una línea gruesa que pasa por `puntos`, en `filas` hileras: cada una con los que le caben."""
    q = np.array(puntos, float)
    L = []
    for f in range(filas):
        t = np.gradient(q, axis=0)
        t /= np.hypot(*t.T)[:, None] + 1e-9
        w = q + np.stack([-t[:, 1], t[:, 0]], 1) * ancho * (f - (filas - 1) / 2)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(w, axis=0).T))])
        m = max(2, int(d[-1] / paso) + 1)
        e = np.linspace(0, d[-1], m)
        L.append(np.stack([np.interp(e, d, w[:, i]) for i in (0, 1)], 1))
    L = np.concatenate(L)
    ok = [i for i in range(len(L)) if all(np.hypot(*(L[i] - L[j])) > paso * .82 for j in range(i))]  # en las esquinas, uno solo
    return L[ok]


def signo(c):
    """Desde arriba: los clientes corren por la mesa hasta formar una interrogación; se rompe y se vuelve un «sí»."""
    ligera()
    mesa_nogal((0, 0, .02), gira=5, altura=.24, luz=1.5, contra=.8)
    arco = [(.088 * math.cos(rad(a)), .078 + .082 * math.sin(rad(a))) for a in np.linspace(165, -48, 60)]
    baja = [(.0588 * (1 - u) ** 2 + .004 * 2 * u * (1 - u), .017 - .072 * u) for u in np.linspace(.06, 1, 24)]
    g = np.random.default_rng(6)
    Q = np.concatenate([_trazo(arco + baja, .0215, .0205), np.array([(0, -.125)] + [(.0205 * math.cos(q), -.125 + .0205 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 7)[:-1]])])
    u = np.linspace(0, 1, 30)[:, None]
    A_, B_, C_ = [np.array(q) for q in ((-.088, -.012), (-.028, -.098), (.092, .112))]
    V = np.concatenate([_trazo(A_ + (B_ - A_) * u, .0215, .0205), _trazo(B_ + (C_ - B_) * u, .0215, .0205)])
    V = V[[i for i in range(len(V)) if all(np.hypot(*(V[i] - V[j])) > .0175 for j in range(i))]]
    N = max(len(Q), len(V))
    lejos = lambda n: (lambda a: np.stack([.36 * np.cos(a), .42 * np.sin(a)], 1))(g.uniform(math.pi * 1.02, 1.98 * math.pi, n))  # los que sobran o faltan, fuera de cuadro
    Q, V = np.concatenate([Q, lejos(N - len(Q))]), np.concatenate([V, lejos(N - len(V))])
    # cada uno va al sitio que le pilla cerca
    libres, quien = list(range(len(V))), np.zeros(len(Q), int)
    for i in np.argsort(Q[:, 0]):
        k = min(libres, key=lambda j: (V[j][0] - Q[i][0]) ** 2 + .35 * (V[j][1] - Q[i][1]) ** 2)
        quien[i] = k
        libres.remove(k)
    V = V[quien]
    a0 = np.arctan2(Q[:, 1], Q[:, 0]) + g.uniform(-.5, .5, len(Q))
    I = Q + np.stack([np.cos(a0), np.sin(a0)], 1) * g.uniform(.05, .15, len(Q))[:, None]  # de donde vienen: de alrededor, no del cielo
    I[:, 1] = np.minimum(I[:, 1], .150 - .02 * g.uniform(0, 1, len(I)))  # arriba va el título: por ahí no entra nadie
    T = tiempo(c)
    r = g.uniform(0, 1, len(Q))[None]
    u, v = suave01((T + .22 - .10 * r) / .62), suave01((T - 1.10 - .16 * r) / .55)
    P = I[None] * (1 - u[..., None]) + Q[None] * u[..., None]
    P = P * (1 - v[..., None]) + V[None] * v[..., None]
    corre_ = np.clip(4 * u * (1 - u) + 4 * v * (1 - v), 0, 1)
    h, l = anda_(T, 5.0, 6 * r, corre_, .0060, .13)
    d1, d2 = hacia(*(Q - I).T)[None], hacia(*(V - Q).T)[None]
    frente = .5 * (r - .5)
    gira = lambda a, b, k: a + np.arctan2(np.sin(b - a), np.cos(b - a)) * k
    a = gira(gira(gira(np.broadcast_to(d1, u.shape), frente, suave01((T - .32) / .22)), d2, suave01((T - 1.0 - .16 * r) / .16)), frente, suave01((T - 1.55 - .1 * r) / .25))
    turba(c, np.concatenate([P, h[..., None]], -1), a, .10 * corre_, l, semilla=8)
    rodada(c, (.030, -.400, .740), (0, .056, .004), 50, 8, (0, 0, .03), empuje=.05, lado=-.026, giro=-3)


def sincara(c):
    """Mil clientes de espaldas. Se vuelven en oleada, y ninguno tiene cara."""
    ligera()
    mesa_nogal((0, .02, .04), gira=5, luz=1.7, relleno=2.2)
    S = panal(-.40, .40, -.075, .80, .0290, .0030, 9)
    S = S[(np.abs(S[:, 0]) < .10 + .42 * (S[:, 1] + .12))]
    T = tiempo(c)
    g = np.random.default_rng(3)
    r = g.uniform(-1, 1, (1, len(S)))
    d = (S[:, 1] + .075 + .25 * np.abs(S[:, 0]))[None]
    v = suave01((T + .14 - d * 1.55 - .05 * r) / .42)
    a = math.pi * (1 - v) * np.sign(r) + .13 * r * v
    h = .0075 * np.sin(math.pi * v) + .0006 * np.sin(T * 5 + 6 * r)
    P = np.stack(np.broadcast_arrays(S[:, 0][None], S[:, 1][None], np.maximum(h, 0)), -1)
    tipo = g.integers(0, 8, len(S))
    cerca = np.where(S[:, 1] < .03)[0]
    cerca = cerca[np.lexsort((S[cerca, 0], np.round(S[cerca, 1] / .02)))]
    tipo[cerca] = np.resize([0, 1, 4, 6, 5, 7, 2], len(cerca))  # delante, todos con pelo: así se ve que donde iba la cara no hay nada
    turba(c, P, a, .05 * np.sin(T * 3 + 5 * r) * v, .03 * np.sin(T * 2.6 + 4 * r), tipo=tipo, caras=False)
    recorrido(c, (0, (-.020, -.262, .070), (.000, 0, .046), (0, -.07, .038)), (c.dura, (.030, -.330, .112), (.000, .03, .056), (0, -.05, .038)), lente=44, f=5.6)


def coge(c):
    """El portátil se traga tu producto: la caja roja resbala por la mesa, sube al teclado y se mete por la pantalla, que da un fogonazo."""
    mesa_nogal((0, -.03, .04), gira=8, luz=1.1, contra=.8)
    brillos((0, 0, .05), .9)
    p = portatil((0, .035, 0), 0, luz=1.0)
    t = min(c.dura - .30, c.en("coge", si_no=.6) + .42)
    b = producto((0, 0, 0), 0, .034)
    Y = .035 + p["y"]
    for s in tiempo(c)[:, 0]:
        u = float(np.clip((s + .30) / (t + .30), 0, 1)) ** 1.9
        y = -.135 + (Y + .030 + .135) * u
        z = p["suelo"] * float(suave01((y + .052) / .020)) + .008 * math.sin(math.pi * float(np.clip((y + .055) / .05, 0, 1)))
        clave(b, s, location=(-.010 * (1 - u), y, z + .00003 * (round(s * 30) % 2)), rotation_euler=(rad(-7 * math.sin(math.pi * float(np.clip((y + .055) / .05, 0, 1)))), 0, rad(34 * (1 - u))))
    ritmo(b, "LINEAR")
    prende(p, (0, .75), (t - .14, .85), (t + .02, 2.3), (t + .16, 1.05), (t + .30, 1.35), (c.dura + .2, 1.2))
    rodada(c, (.140, -.450, .200), (.012, .004, .062), 42, 6.3, (0, .02, .04), empuje=.10, lado=-.05)


def red(c):
    """La red, desde arriba y en diagonal: unos cuantos clientes repartidos por la mesa y el hilo rojo que los va uniendo."""
    mesa_nogal((0, .02, .02), gira=-9, lado=1, altura=.26, luz=1.5, contra=.45)
    q = [(0, 0), (-.050, .024), (.046, .030), (-.020, .066), (.030, .080), (.082, .070), (-.074, .080), (-.062, -.034), (.052, -.034), (-.012, -.060), (-.086, .022), (.088, .006), (-.034, .120), (.062, .124), (-.054, -.084), (.034, -.088)]
    L = [(0, 1), (0, 2), (0, 3), (0, 9), (0, 8), (0, 7), (1, 3), (1, 10), (1, 7), (2, 4), (2, 5), (2, 8), (3, 4), (3, 6), (3, 12), (4, 13), (8, 11), (9, 14), (9, 15), (8, 15), (5, 13), (6, 12), (7, 14), (10, 6)]
    for i, (x, y) in enumerate(q):
        k = cliente(i, (x, y, 0), 0 if i == 0 else math.degrees(float(hacia(-x, -y))) * .5)
        anda(k["cabeza"], (0, 0, 10 * (-1) ** i), (.3 + .03 * i, 5, -14 * (-1) ** i), (c.dura + .2, 0, 12 * (-1) ** i))
    for n, (i, j) in enumerate(L):
        t = -.22 + .034 * n
        hilo_rojo((*q[i], .0235), (*q[j], .0235), t, t + .24)
    rodada(c, (.050, -.290, .345), (0, .046, .010), 48, 7, (0, 0, .03), empuje=.10, lado=-.045, giro=4)


def tipos(c):
    """Miles, y cada uno el suyo: la cámara pasa a ras delante de la multitud y se para en un crío y un abuelo, en uno con su oficio y en el que gasta y el que no."""
    ligera()
    mesa_nogal((.10, 0, .04), gira=4, luz=1.3)
    brillos((.20, -.02, .03), 1)
    S = panal(-.20, .44, .085, .46, .0285, .0030, 5)
    turba(c, np.concatenate([S, np.zeros((len(S), 1))], 1)[None], np.random.default_rng(2).uniform(-.35, .35, (1, len(S))), semilla=4)
    e, t, g = c.en("edad", si_no=1.1), c.en("trabajo", si_no=1.6), c.en("forma", si_no=2.2)
    a = A.personaje("haiku", (-.018, 0, 0), 12, al_lado=False)
    for q in a.children_recursive:  # el rojo es solo del producto
        if q.name.split(".")[0] == "haiku-cuerpo":
            q.data.materials[0] = madera("#57797D", "ropa-crio")
    b = A.personaje("fable", (.020, .012, 0), -10, al_lado=False)
    o = A.personaje("opus", (.108, .004, 0), 6, al_lado=True)
    d, f = cliente(4, (.203, .010, 0), 10, alto=.058), cliente(1, (.262, .012, 0), -12, alto=.056)
    torre(34, (.226, -.006, 0), semilla=3), torre(27, (.2365, .001, 0), semilla=5), torre(1, (.2810, -.008, 0), semilla=6)
    anda(a["cabeza"], (0, 0, -20), (e - .1, 0, -20), (e + .25, 6, 8)), anda(b["cabeza"], (0, -4, 24), (e, -4, 24), (e + .3, 0, -4))
    anda(o["cabeza"], (t - .2, -12, 26), (t + .15, 0, 0)), anda(d["cabeza"], (g, 0, -20), (g + .3, 14, 34)), anda(f["cabeza"], (g, 0, 0), (g + .35, -16, 20))
    m = lambda s, x, y=-.215, z=.040: (s, (x - .022, y, z), (x, 0, .038), (x, 0, .045))
    recorrido(c, m(0, -.012, -.270, .062), m(e - .05, -.004), m(e + .22, .002, -.208), m(t + .05, .108, -.200), m(t + .30, .113, -.195), m(g + .12, .229, -.250), m(c.dura, .233, -.238), lente=50, f=4.5)


def opinan(c):
    """Alrededor de tu producto, a cada uno le salta encima su bocadillo de madera."""
    mesa_nogal((0, 0, .06), gira=8, luz=1.2)
    brillos((0, -.03, .02), .9)
    producto((0, -.030, 0), 22, .024)
    for i, (x, y, tipo, cual, t) in enumerate(((-.034, -.006, 1, "corazon", -.10), (.032, -.002, 0, "aspa", .10), (-.004, .034, 3, "puntos", .24), (-.058, .046, 4, "estrella", .38), (.054, .046, 7, "corazon", .50), (.020, .078, 5, "estrella", .60))):
        k = cliente(tipo, (x, y, 0), math.degrees(float(hacia(-x, -.030 - y))) * .6)
        h = k["k"] * .07
        b = bocadillo(cual, (x + .002, y + .004, h + .011), 4 - 2 * i, .030)
        salta_(b, t, 1.0)
        z = k["entero"]
        for s, a in ((t - .12, 0), (t + .06, .0030), (t + .20, 0)):
            clave(z, max(0, s), location=(0, 0, a))
        ritmo(z, "SINE")
        anda(k["cabeza"], (0, -10, 8 * (-1) ** i), (max(.05, t), -4, 0), (max(.05, t) + .3, 5, -8 * (-1) ** i), (c.dura + .3, -6, 6 * (-1) ** i))
    rodada(c, (.036, -.330, .036), (-.002, 0, .058), 50, 7, (0, -.01, .045), empuje=.05, lado=-.04)


def caro(c):
    """Tu producto, en lo alto de una torre de monedas. Un cliente la mira de arriba abajo, dice que no, y en «necesitan» se da la vuelta y se va."""
    ligera()
    mesa_nogal((0, 0, .06), gira=-6, lado=1, luz=1.15)
    brillos((.02, 0, .06), 1.1, lado=1)
    n, H = 58, .0015
    for i, (x, y) in enumerate(((.0195, .010), (.0285, .010), (.024, .0178), (.024, .0022))):
        torre(n - (0, 1, 0, 1)[i], (x, y, 0), desvio=.00022, semilla=11 + i)
    b = producto((.024, .010, n * H * .985 + .0004), 18, .023)
    k, a, q = cliente(0, (-.030, -.012, 0), 42, alto=.056), c.en("caro", si_no=.7), c.en("no", si_no=1.2)
    anda(k["cabeza"], (0, -8, 12), (.28, -34, 16), (a, -34, 16), (a + .16, -12, -16), (a + .30, -12, 30), (a + .44, -10, -12), (q, -4, 8), (c.dura + .3, 0, 0))
    F = [(0, (-.030, -.012), 42), (q + .02, (-.030, -.012), 42), (q + .24, (-.031, -.013), 235), (c.dura + .5, (-.098, .012), 262)]
    for s, (x, y), g in F:
        clave(k, s, location=(x, y, 0), rotation_euler=(0, 0, rad(g)))
    ritmo(k, "SINE")
    for i, s in enumerate(np.arange(q + .16, c.dura + .4, .13)):
        clave(k["entero"], s, location=(0, 0, .0018 * (i % 2)), rotation_euler=(0, rad(6 * (-1) ** (i // 2)) * (i % 2), 0))
    ritmo(k["entero"], "SINE")
    rodada(c, (-.050, -.300, .020), (-.004, 0, .058), 46, 6.3, (-.004, 0, .05), empuje=.09, lado=.024)


def informe(c):
    """El informe: las hojas llegan de los lados, resbalando, y se amontonan delante de la gente, que lo mira crecer."""
    ligera()
    mesa_nogal((0, 0, .03), gira=5, luz=1.0)
    S = panal(-.17, .17, .060, .36, .0285, .0030, 7)
    r = np.random.default_rng(5).uniform(-1, 1, len(S))
    turba(c, np.concatenate([S, np.zeros((len(S), 1))], 1)[None], (hacia(-S[:, 0], -S[:, 1]) + .15 * r)[None], .06, semilla=9)
    n = 26
    p = A.papeles(n, (0, -.012, 0), -7, ancho=.068, alto=.090, con_clip=False)
    for j, i in enumerate(range(9, n)):
        o = p[f"papel{i}"]
        en, g = o.location.copy(), o.rotation_euler.z
        t, s = -.16 + .076 * j, (-1) ** j
        for q, x, z, k in ((t - .30, .20, .030, 40), (t - .12, .070, .012, 14), (t, .004, .0016, 2), (t + .06, 0, 0, 0)):
            clave(o, q, location=en + Vector((s * x, -.25 * x * (j % 3 - 1), z)), rotation_euler=(rad(k * .22), rad(-s * k * .30), g + rad(s * k)))
        ritmo(o, "SINE", "EASE_OUT")
    recorrido(c, (0, (.040, -.235, .215), (0, .002, .008), (0, -.02, .006)), (c.dura, (-.020, -.262, .168), (0, .016, .014), (0, -.02, .012)), lente=48, f=6.3)


def _canon(en, a, w, grados=9, k=3900, nombre="canon"):
    l = D.lights.new(nombre, "SPOT")
    l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = w, kelvin(k), rad(grados), .35, .006
    o = D.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = en
    mira(o, a)
    return o


def uno(c):
    """Uno por uno: la gente a oscuras, y un foco que va de cliente en cliente; al que le toca, da un paso al frente y mira a cámara."""
    ligera()
    mesa_nogal((0, .02, .04), gira=7, luz=.34, contra=.7, halo=.9)
    E_ = [(-.036, -.006), (.030, .022), (-.004, -.030)]
    S = panal(-.24, .24, -.060, .52, .0290, .0025, 12)
    S = S[np.min([np.hypot(S[:, 0] - x, S[:, 1] - y) for x, y in E_], 0) > .0265]
    turba(c, np.concatenate([S, np.zeros((len(S), 1))], 1)[None], np.random.default_rng(8).uniform(-.4, .4, (1, len(S))), semilla=6)
    u = [0.02, c.en("uno", 1, si_no=.95), c.en("uno", 2, si_no=1.4)]
    k = [cliente(q, (x, y, 0), 0, alto=.056) for q, (x, y) in zip((1, 4, 0), E_)]
    for q, t in zip(k, u):
        e = q["entero"]
        for s, y, z in ((t - .02, 0, 0), (t + .10, -.004, .007), (t + .22, -.008, 0)):
            clave(e, max(0, s), location=(0, y, z))
        ritmo(e, "SINE")
        anda(q["cabeza"], (0, -4, 26), (max(.02, t), -4, 26), (t + .24, 6, 2), (c.dura + .3, 4, -4))
    s0 = Vector((-.10, -.24, .42))
    l = _canon(s0, (*E_[0], .03), 52, 10)
    for i, t in enumerate(u):
        for s, j in (((0, 0),) if i == 0 else ((t - .16, i - 1), (t + .06, i))):
            mira(l, (*E_[j], .030))
            l.keyframe_insert("rotation_euler", frame=1 + s * FPS)
    ritmo(l, "SINE")
    recorrido(c, (0, (-.050, -.345, .108), (-.010, 0, .050), (*E_[0], .035)), (u[1] - .1, (-.030, -.330, .104), (-.002, 0, .049), (*E_[0], .035)), (u[1] + .15, (-.020, -.322, .102), (.002, 0, .049), (*E_[1], .035)), (u[2] + .15, (-.004, -.306, .096), (-.002, 0, .048), (*E_[2], .035)), (c.dura, (.004, -.292, .092), (-.002, 0, .048), (*E_[2], .035)), lente=48, f=5.0)


def porque(c):
    """El de la americana azul le pregunta a uno que se lleva el producto; el cliente lo mira y dice que sí."""
    mesa_nogal((0, 0, .04), gira=-7, lado=1, luz=1.15)
    brillos((0, -.03, .02), .9, lado=1)
    s, k = prota((-.030, .002, 0), 52, .068), cliente(1, (.026, .000, 0), -46, alto=.060)
    producto((.010, -.030, 0), 20, .021)
    t = c.en("compraron", si_no=.75)
    e = s["entero"]
    for q, a in ((0, 4), (.22, 11), (.45, 6), (t, 9), (c.dura + .3, 4)):
        clave(e, q, rotation_euler=(rad(a), 0, 0))
    ritmo(e, "SINE")
    anda(s["cabeza"], (0, 0, 8), (.3, 7, -4), (t, 2, 6), (c.dura + .3, 4, 0))
    anda(k["cabeza"], (0, 0, -8), (.35, -4, 6), (t - .12, 26, -22), (t + .10, 4, -4), (t + .22, 18, 0), (t + .34, 2, 0), (t + .46, 15, 2), (t + .60, 2, 0))
    rodada(c, (.030, -.268, .070), (.000, 0, .042), 53, 5.0, (0, -.010, .045), empuje=.06, lado=-.02)


def pegas(c):
    """Las objeciones: a tu producto le van clavando alfileres de latón desde todos lados, y la caja se estremece con cada uno."""
    mesa_nogal((0, 0, .02), gira=10, luz=1.1)
    brillos((0, 0, .02), 1.2)
    a = .040
    b = producto((0, 0, 0), 0, a)
    b.rotation_euler.z = rad(28)
    la, ac = A.metal("#D8B062", .26, .35, "laton-alfiler"), A.metal("#C9C7C0", .2, .1, "acero-alfiler")
    t0 = max(.05, c.en("objeciones", si_no=.18) - .12)
    P = ((-1, 0, .55, 0, 0), (0, -1, .35, .30, 0), (1, 0, .62, -.2, .1), (0, -1, .62, -.32, .2), (-1, 0, .30, -.30, 0), (0, 0, 1, .28, -.26), (1, 0, .30, .28, 0), (0, -1, .20, -.05, 0), (0, 0, 1, -.30, .22), (-1, 0, .66, .32, 0), (0, -1, .72, .10, 0))
    golpes = []
    for i, (nx, ny, z, u, w) in enumerate(P):
        t = t0 + i * (c.dura - t0 - .42) / (len(P) - 1)
        golpes.append((t, nx, ny))
        if z < 1:
            en, n = Vector((nx * a / 2 + (u * a if ny else 0), ny * a / 2 + (u * a if nx else 0), z * a * .72)), Vector((nx, ny, .22 + .2 * (i % 3)))
        else:
            en, n = Vector((u * a, w * a, a * .86)), Vector((u, w, 1.5))
        n = (n + Vector((.18 * math.sin(i * 2.1), .18 * math.cos(i * 1.7), 0))).normalized()
        q = padre("alfiler")
        pega(q, A.barra("punta", (0, 0, 0), (0, 0, .022), .00025, .00055, ac), brilla_(A.bola("cabeza", .0036, la, (0, 0, .0235))))
        q.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        pega(b, q)
        for s, d in ((0, .20), (t - .12, .16), (t, -.0060), (t + .05, -.0044), (t + .10, -.0052)):
            clave(q, max(0, s) if s <= 0 else s, location=en + n * d)
        ritmo(q, "LINEAR")
    for s in tiempo(c)[:, 0]:
        x = y = g = 0
        for t, nx, ny in golpes:
            if s >= t:
                k = math.exp(-(s - t) * 13) * math.cos((s - t) * 40)
                x, y, g = x - .0016 * nx * k, y - .0016 * ny * k, g + 2.4 * k * (1 if nx + ny > 0 else -1)
        clave(b, s, location=(x, y, .00002 * (round(s * 30) % 2)), rotation_euler=(0, 0, rad(28 + g)))
    ritmo(b, "LINEAR")
    rodada(c, (.060, -.235, .120), (0, 0, .019), 54, 7, (0, -.02, .022), empuje=.13, lado=-.07)


def brilla_(o):
    from piezas.fichas import brilla
    return brilla(o)


def lanza(c):
    """El mercado: se abre un portón y detrás está la gente, a contraluz. Tu producto avanza hacia ellos, duda en el umbral y, en «no», las hojas se cierran."""
    ligera()
    mesa_nogal((0, 0, .05), gira=4, luz=1.25, contra=.4, halo=.6)
    brillos((0, -.04, .03), .9)
    p = puertas((0, .030, 0))
    caja("muro-i", (.50, .012, .30), mueble_oscuro(), (-.308, .030, 0), r=.001), caja("muro-d", (.50, .012, .30), mueble_oscuro(), (.308, .030, 0), r=.001), caja("muro-a", (.1164, .012, .16), mueble_oscuro(), (0, .030, .1396), r=.001)
    l = foco((0, .52, .22), (0, -.06, 0), 9.0, .30, 4200, .22, "mercado")
    l.visible_camera = False
    S = panal(-.20, .20, .085, .42, .0290, .0030, 10)
    S = S[(np.abs(S[:, 0]) > .014) | (S[:, 1] > .13)]
    T = tiempo(c)
    r = np.random.default_rng(2).uniform(-1, 1, (1, len(S)))
    P = np.stack(np.broadcast_arrays(S[:, 0][None], S[:, 1][None], .0035 * np.abs(np.sin(T * 7 + 4 * r))), -1)
    turba(c, P, hacia(-S[:, 0], -.04 - S[:, 1])[None] + .15 * r, .05, .04 * np.sin(T * 6 + 5 * r), semilla=3)
    n = c.en("no", si_no=c.dura - .3)
    n = min(n, c.dura - .34)
    for i, s in enumerate((-1, 1)):
        q = p[f"hoja{i}"]
        for t, g in ((0, 26), (.08, 36), (.50, 104), (.68, 99), (n - .10, 100), (n + .16, 0), (n + .22, 4), (n + .29, 0), (c.dura + .3, .1)):
            clave(q, t, rotation_euler=(0, 0, rad(g if i == 0 else -g)))
        ritmo(q, "SINE")
    b = producto((0, -.085, 0), 14, .026)
    d = c.en("sentido", si_no=1.25)
    for t, y, g in ((0, -.092, 16), (.25, -.090, 16), (.95, -.034, 5), (d, -.030, 5), (d + .22, -.022, -5), (d + .5, -.034, 7), (n, -.034, 5), (n + .16, -.040, 6), (n + .30, -.052, 11), (c.dura + .3, -.0525, 11)):
        clave(b, t, location=(0, y, 0), rotation_euler=(0, 0, rad(g)))
    ritmo(b, "SINE")
    sacude(rodada(c, (.030, -.345, .074), (0, 0, .080), 46, 6.3, (0, -.02, .04), empuje=.13, lado=-.045), (n + .16, .0016))


def mueble_oscuro():
    return A.mueble("walnut_veneer", .22, .26, .8, .05, 0, (.4, .65))


def humana(c):
    """El de la americana azul, con tu producto delante y la gente alrededor: todos a la vez levantan la cara hacia la cámara."""
    ligera()
    mesa_nogal((0, .02, .04), gira=5, luz=1.5, relleno=1.6)
    brillos((0, -.03, .02), .9)
    s = prota((0, -.010, 0), 0, .070)
    producto((.030, -.026, 0), 18, .019)
    S = panal(-.26, .26, -.012, .50, .0290, .0030, 14)
    S = S[(np.hypot(S[:, 0], S[:, 1] + .010) > .036) & (np.hypot(S[:, 0] - .030, S[:, 1] + .026) > .028)]
    T = tiempo(c)
    r = np.random.default_rng(6).uniform(-1, 1, (1, len(S)))
    v = suave01((T - .05 - .9 * np.hypot(S[:, 0], S[:, 1])[None] - .05 * r) / .30)
    a0 = hacia(-S[:, 0], -.01 - S[:, 1])[None]
    P = np.stack(np.broadcast_arrays(S[:, 0][None], S[:, 1][None], .0080 * np.sin(math.pi * v)), -1)
    turba(c, P, a0 * (1 - v) + .12 * r, -.10 * v, .02 * np.sin(T * 4 + 5 * r), semilla=2)
    e = s["entero"]
    for t, a in ((0, 0), (.30, 5), (.60, -4), (.90, 4), (c.dura + .3, 0)):
        clave(e, t, rotation_euler=(0, rad(a), 0))
    ritmo(e, "SINE")
    anda(s["cabeza"], (0, -10, -26), (.28, 12, 0), (.7, 14, 6), (c.dura + .3, 13, -4))
    recorrido(c, (0, (.020, -.225, .088), (.006, 0, .048), (0, -.026, .050)), (c.dura, (-.014, -.330, .140), (.002, .018, .056), (0, -.026, .046)), lente=50, f=5.6)
