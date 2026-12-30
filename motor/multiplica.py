"""Multiplicar: que las cinco versiones de un vídeo no se parezcan entre sí, ni en el cuerpo. Las normas son las del equipo (`voz/receta_multiplicar.py`, que se importa y no se copia) y las del motor de dibujo, llevadas a este.

  receta       la del número del vídeo y su letra: espejo, saturación, velocidad, fotogramas que se quitan al principio, zoom y descentrado. El número sale de `numeros.json`
  espejo       se voltea todo, la persona y las escenas, en el arranque y en el cuerpo. La letra se pinta después, al derecho, y cambia de lado con su hueco. Una escena en la que se LEE algo (`V.se_lee`) no se voltea
  pausas       cada silencio del cuerpo pierde de 0 a 4 fotogramas, distintos en cada versión. Ninguna palabra se toca y ninguna pausa baja de 60 ms
  zoom         las versiones con el mismo espejo se reparten, plano a plano, un encuadre abierto, uno medio y uno cerrado, cada uno hacia su lado: en la persona y en las escenas, con la figura siempre entera y por debajo de la letra
  velocidad    imagen, voz, letra y sonidos a la vez, sin cambiar el tono. La canción va después, a la suya

    python motor/multiplica.py VIDEO      la tabla de lo que lleva cada versión
"""
import functools
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

import rutas

sys.dont_write_bytecode = True
CASA = Path(__file__).resolve().parent.parent
TANDA = rutas.TANDA
FPS, SR, LETRAS = 30, 48000, "ABCDE"
MENOS, MINIMA, MARGEN, HUECO = 4, .060, .030, .150  # fotogramas y segundos
PERSONA = (1.0, 1.10, 1.04, 1.16, 1.07)  # lo que se acerca cada plano de la persona en la A
TOPE = 1.32  # y nunca más que esto, contando el zoom del guion: la cara bajaría hasta la letra
TOPE_ESCENA = 1.24  # lo rodado mide 720 de ancho: más cerca se ve blando
MUEVE = .035  # lo que entra o sale la cámara a lo largo de una escena


def numero(v):
    n = getattr(v, "numero", None) or (json.loads((CASA / "numeros.json").read_text()) if (CASA / "numeros.json").exists() else {}).get(v.nombre)
    return n or 1  # sin número, la A sale limpia: sin espejo y a su velocidad


def oficial():
    """La receta del equipo. Se pide así siempre: quien pinta es otro proceso, y ahí nadie ha llamado antes a `receta`."""
    if str(TANDA) not in sys.path:
        sys.path.append(str(TANDA))
    import receta_multiplicar as M
    return M


def receta(v, h):
    M = oficial()
    if getattr(v, "receta", None):  # `V.receta = 4`: una reedición de una sola versión, con los cambios que llevaba la que se publicó (espejo, velocidad, color)
        return dict(M.RECETAS[v.receta], num=v.receta, i=0, junto=[0])
    n = numero(v)
    q = [M.receta_de(n, j) for j in range(5)]
    e = M.RECETAS[q[h - 1]]["espejo"]
    return dict(M.RECETAS[q[h - 1]], num=q[h - 1], i=h - 1, junto=[j for j in range(5) if M.RECETAS[q[j]]["espejo"] == e])


def turno(R, plano, junto=None):
    """Qué puesto le toca a esta versión en este plano entre las que se le parecen (`junto`: las que van igual de volteadas). La A se queda siempre con el encuadre del guion; las demás se reparten los otros, y rotan de un plano a otro."""
    j = junto or R["junto"]
    q = [x for x in j if x]  # las que no son la A
    return 0 in j, (q.index(R["i"]) + plano) % len(q) if R["i"] else None, len(q)


CERCA = (1.0, 1.32, 1.16)  # abierta, cerrada y media, contando el zoom del guion
SALTA = {1.27: (1.27, 1.14, 1.0), .8: (1.27, 1.0, 1.14), 1.14: (1.14, 1.0, 1.32)}  # y a cuánto pasan donde el guion salta de cerca a lejos dentro del plano


@functools.lru_cache(None)
def lejos_de(a, antes, n):
    """`n` zooms bien separados entre ellos y del de la A (`a`), y distintos de los del trozo anterior (`antes`), para que el salto se note."""
    d = lambda x, y: abs(math.log(x / y))
    def nota(q):
        k = min([d(x, a) for x in q] + [d(x, y) for x, y in itertools.combinations(q, 2)])
        s = min(d(x, y) for x, y in zip(q, antes)) if antes else 1
        return min(k, .09) + min(s, .07), k
    return max(itertools.permutations((1.32, 1.0, 1.16, 1.08, 1.24), n), key=nota)


def zoom_persona(R, plano, guion, base=None, minimo=0):
    """Por cuánto se multiplica el zoom de ese plano. `guion`: el que pide el guion en ese fotograma; `base`: el del plano, sin los saltos ni golpes de dentro.
    La A, el del guion. Las demás versiones con el mismo espejo, bien separadas entre ellas y de la A (`minimo`: lo menos que admite esa toma sin enseñar el borde), y también en los trozos donde el guion salta de cerca a lejos (revisor, 27-12: ahí chocaban con el tope y salían iguales)."""
    con_a, t, n = turno(R, plano)
    a, base, tope = PERSONA[plano % 5], base or guion, TOPE / max(guion, .8)
    if t is None:
        return max(1 + R["zoom"] if R["descentrado"] else 1, min(a * (1 + R["zoom"]), tope))
    va = guion / base  # lo que cambia dentro del plano: 1,27 o 1/1,25 si salta, 1,14 si hay golpe, y el empuje, que es poco
    k = 1.27 if va >= 1.2 else .8 if va <= .87 else 1.14 if va >= 1.1 else 1
    if con_a:
        za = oficial().RECETAS[(R["num"] - R["i"] - 1) % 5 + 1]["zoom"]
        A = lambda x: round(min(TOPE, a * (1 + za) * base * x), 2)
        q = lejos_de(A(1), None, n)
        q = q if k == 1 else lejos_de(A(k), q, n)
    else:
        q = CERCA if k == 1 else SALTA[k]
        m = minimo * guion * k / va  # una toma que ya llena justo el cuadro no se puede abrir: las que caen por debajo salían todas iguales (113B y C, 27-12-2026)
        if m < TOPE and sum(x < m * 1.04 for x in q[:n]) > 1:
            o = sorted(range(n), key=lambda i: q[i])
            q = [m * (TOPE / m) ** (o.index(i) / (n - 1)) for i in range(n)]
    suelo = min(1, base) * (1.03 if R["descentrado"] else 1)
    return min(max(suelo, q[t] * va / k) / guion, tope)


def lado_persona(R, plano):
    """Desde dónde se acerca (en anchos de cuadro, respecto al centro): un poco a un lado o al otro, para que dos planos cerrados tampoco sean el mismo."""
    t = turno(R, plano)[1]
    return 0.0 if t is None else (.13, -.13)[(t + plano) % 2]


_F = {}


def figura(v, tramo, p):
    """La caja de la figura de esa escena (`herramientas/figura.py`): izquierda, arriba, derecha, abajo, en tanto por uno."""
    if v.nombre not in _F:
        f = CASA / "videos" / v.nombre / "figuras.json"
        _F[v.nombre] = json.loads(f.read_text()) if f.exists() else {}
    return _F[v.nombre].get(f"{tramo}/{p.nombre}", (.06, .28, .94, .95))


def ventana(caja, letra, k, lado):
    """Con la escena acercada `k` veces, por dónde se corta: la figura entera dentro y por debajo de la letra, y pegada a un lado o al otro. Devuelve (k, x, y): el punto q de la escena cae en k·q + (x, y)."""
    x0, y0, x1, y1 = caja
    s = 1 - 1 / k
    a, b = max(0, x1 + .03 - 1 / k), min(s, x0 - .03)
    if a > b:  # la escena llena el cuadro: se puede cortar por los lados, pero no de golpe
        a, b = s * .15, s * .85
    ox = b if lado > 0 else a if lado < 0 else min(b, max(a, s / 2))
    if letra[1] > .6:  # la letra va debajo: lo que no se puede cortar es la cabeza
        c, d = max(0, y1 - (letra[1] - .05) / k), min(s, max(0, y0 - .025 / k))
        return k, -ox * k, -min(c, d) * k
    c, d = max(0, y1 - .975 / k), min(s, y0 - (letra[1] + .05) / k)
    oy = letra[1] * s if c > d else min(d, max(c, letra[1] * s))
    return k, -ox * k, -oy * k


_K = {}


def carteles(v, p):
    """Dónde cae cada cartel de esa escena en cada fotograma (`motor/carteles.py`), o nada si no se ha calculado. Con eso, una escena en la que se lee algo también se voltea, y el cartel se queda al derecho."""
    f = CASA / "rodaje" / v.nombre / p.k.get("usa", p.nombre) / "carteles.json"
    if f not in _K:
        _K[f] = json.loads(f.read_text()) if f.exists() else None
    return _K[f]


_E = {}


def escrito(v, p):
    """La caja (izquierda, arriba, derecha, abajo, en tanto por uno) de lo que hay escrito en la mesa de esa escena, contando solo cuando está entero en cuadro."""
    K = carteles(v, p)
    if id(K) not in _E:
        q = np.array([z for c in (K or {"carteles": ()})["carteles"] if c["borde"] for z in c["q"][len(c["q"]) // 2:] if z], float).reshape(-1, 4, 2)
        if len(q):  # el recuadro lleva aire alrededor de la letra (0,22 de su alto por cada lado): se descuenta
            ab, de = (q[:, 1] + q[:, 2] - q[:, 0] - q[:, 3]) / 2, (q[:, 3] + q[:, 2] - q[:, 0] - q[:, 1]) / 2
            g = .153 * np.linalg.norm(de, axis=1) / np.linalg.norm(ab, axis=1)
            q = q + ab[:, None] * g[:, None, None] * np.array([1, -1, -1, 1])[None, :, None] + de[:, None] * .153 * np.array([1, 1, -1, -1])[None, :, None]
            q = q / [K["ancho"], K["alto"]]
            q = q[(q.min((1, 2)) > -.02) & (q.max((1, 2)) < 1.02)]
        if len(q):
            a, b = q.min((0, 1)), q.max((0, 1))
            _E[id(K)] = float(a[0]), float(a[1]), float(b[0]), float(b[1])
        else:
            _E[id(K)] = None
    return _E[id(K)]


def voltea(v, R, p):
    """¿Va volteado este plano en esta versión? `V.a_igual`: la A ya se aprobó con sus carteles sin voltear, y así se queda."""
    if not R or not R["espejo"]:
        return False
    if p.clase != "escena" or not {p.nombre, p.k.get("usa")} & set(getattr(v, "se_lee", ())):
        return True
    return bool(carteles(v, p)) and not (R["i"] == 0 and getattr(v, "a_igual", False))


def hermanas(v, R):
    """Las versiones que llevan igual de volteada que esta una escena con carteles."""
    g = lambda j: (R["espejo"] if j in R["junto"] else not R["espejo"]) and not (j == 0 and getattr(v, "a_igual", False))
    return [j for j in range(5) if g(j) == g(R["i"])]


def marco(v, tramo, plano, p, R, u):
    """El encuadre de una escena en esta versión, en el tanto por uno `u` de lo que dura: (escala, x, y), en tanto por uno del cuadro. La A, el del guion. Las demás, una abierta, una media y una cerrada, cada una hacia su lado, y con su movimiento de cámara. Una escena que no se voltea porque se lee se compara con las cinco."""
    l = tuple(p.k.get("pos") or p.k.get("titulo", (.5, .45))[:2])
    lee = bool({p.nombre, p.k.get("usa")} & set(getattr(v, "se_lee", ())))
    con_a, t, n = turno(R, plano, (hermanas(v, R) if carteles(v, p) else range(5)) if lee else None)
    if t is None:
        k = 1 + R["zoom"]
        dx, dy = (.0075, .0045) if R["descentrado"] else (0, 0)
        return k, l[0] * (1 - k) + dx, l[1] * (1 - k) + dy
    x0, y0, x1, y1 = c = figura(v, tramo, p)
    z = _F[v.nombre].get("_fijo", {}).get(f"{tramo}/{p.nombre}", {}).get(LETRAS[R["i"]])  # `_fijo`, en figuras.json: el encuadre puesto a mano para una versión, {"hook2/hamaca": {"B": [escala, x, y]}}
    if z:
        return tuple(z)
    corta = 1.10 if lee else TOPE_ESCENA
    kx = .94 / (x1 - x0) if x1 - x0 < .86 else corta
    ky = (.975 - l[1] - .05) / (y1 - y0) if y0 > l[1] and y1 - y0 < .8 and y1 < .975 else corta  # si lo rodado ya la corta por abajo, no hay nada que respetar ahí
    m = min(TOPE_ESCENA, max(1.08, min(kx, ky)), _F[v.nombre].get("_corta", {}).get(f"{tramo}/{p.nombre}", 9))  # `_corta`, en figuras.json: las que más cerca dejan a alguien a medias
    s = 1 if plano % 2 else -1
    if n == 4:
        q, s = ((1, 1), (.5, -1), (1, -1), (0, 0))[t]
    elif con_a:
        q, s = ((1, s), (.5, -s))[t] if n > 1 else (1, s)
    else:
        q, s = ((0, 0), (1, s), (.5, -s))[t] if n > 2 else ((0, 0), (1, s))[t]
    k = 1 + (m - 1) * q
    j = 0 if m < 1.12 else MUEVE if q < 1 else -MUEVE  # la abierta y la media entran; la cerrada sale. Con poco zoom se cruzaban a mitad de escena y salían iguales (revisor, 27-12): ahí cada una se queda en su sitio
    i, f = (ventana(c, l, z, s) for z in (k, max(1, k * (1 + j))))
    u = min(1, max(0, u))
    k, x, y = (a + (b - a) * u for a, b in zip(i, f))
    e = escrito(v, p) if lee else None
    if e:  # lo escrito en la mesa, entero dentro del cuadro
        x = min(0, max(1 - k, min(max(x, .025 - k * e[0]), .975 - k * e[2])))
        y = min(0, max(1 - k, min(y, .975 - k * e[3])))
    return k, x, y


def silencios(v):
    """Los del cuerpo, medidos en la voz: [(principio, final)] en segundos del vídeo del hook 1."""
    import audio
    x = audio.X.lee(v.corte / "audio/corte.wav")
    x = x[:len(x) // 240 * 240]
    d = 20 * np.log10(np.sqrt((x.reshape(-1, 240) ** 2).mean(1)) + 1e-7)
    a0 = round(v.empalme * 200)
    s = d > np.percentile(d[a0:], 90) - 26
    s &= np.r_[False, s[:-1]] | np.r_[s[1:], False]  # un chasquido suelto no es voz
    o, k = [], a0
    while k < len(s):
        if s[k]:
            k += 1
            continue
        m = k
        while m < len(s) and not s[m]:
            m += 1
        if k > a0 and m < len(s) and (m - k) * .005 >= HUECO:
            o.append((k * .005, m * .005))
        k = m
    return o


def pausas(v):
    """[(principio, final, cuántos fotogramas pierde en cada versión)]"""
    r, o = np.random.default_rng(sum(ord(c) * (k + 1) for k, c in enumerate(v.nombre))), []
    for a, b in silencios(v):
        if any(a < y and b > x for x, y in getattr(v, "quita", ())):  # ese hueco ya se va con lo que se quita
            r.permutation(5)
            continue
        ds = range(0, min(MENOS, int((b - a - MINIMA) * FPS + 1e-6), max(0, math.floor((b - MARGEN) * FPS) - math.ceil((a + MARGEN) * FPS))) + 1)
        o.append((a, b, [int(ds[k % len(ds)]) for k in r.permutation(5)]))
    return o


def reparto(v, h, R=None):
    """Lo que se ve y lo que se quita en la versión `h`: ([(tramo, fotograma dentro de él)] de lo que se publica, [(segundo, fotogramas)] que pierde la voz, contados en el sonido de esa versión sin acelerar)."""
    R = R or receta(v, h)
    n = lambda t: round(t.fin * FPS) - round(t.ini * FPS)
    C, base = v.tramos["cuerpo"], round(v.tramos["cuerpo"].ini * FPS)
    cortes, fuera, voz = [round(p.ini * FPS) for p in C.planos[1:]], set(), []
    for a, b, q in pausas(v):
        k = q[R["i"]]
        if not k:
            continue
        x, y = math.ceil((a + MARGEN) * FPS), math.floor((b - MARGEN) * FPS)
        c = next((c for c in cortes if x <= c <= y), None)
        if c is not None:  # hay un cambio de plano en ese silencio: se quitan ahí, que no se nota
            z = min(k, c - x)
            f = [*range(c - z, c), *range(c, c + k - z)]
        else:  # dentro de un plano, uno de cada pocos a lo largo del hueco
            f = sorted({x + int((s + .5) * (y - x) / k) for s in range(k)})
        fuera |= {j - base for j in f}
        voz.append(((a + b) / 2 - v.empalme + v.dura_hook(h), len(f)))
    for a, b in getattr(v, "quita", ()):  # `V.quita = [(22.067, 22.70)]`: un trabón del cuerpo, fuera de las cinco versiones, imagen y voz a la vez
        x, y = round(a * FPS), round(b * FPS)
        fuera |= {j - base for j in range(x, y)}
        voz.append(((x + y) / 2 / FPS - v.empalme + v.dura_hook(h), y - x))
    S = [(f"hook{h}", i) for i in range(R["salta"], n(v.tramos[f"hook{h}"]))] + [("cuerpo", i) for i in range(n(C)) if i not in fuera]
    return [S[min(len(S) - 1, round(k * R["vel"]))] for k in range(int(len(S) / R["vel"] + 1e-9))], voz


def reloj(R, voz):
    """Del segundo del sonido entero al de la versión."""
    return lambda t: max(0.0, t - R["salta"] / FPS - sum(k / FPS for s, k in voz if s < t)) / R["vel"]


def acelera(x, R, voz, n):
    """El sonido (muestras × canales) con el arranque, las pausas y la velocidad de la versión, y del largo exacto de `n` muestras."""
    import subprocess
    x, f = np.asarray(x, np.float32), 240
    for s, k in sorted(voz, reverse=True):  # de atrás adelante; el fundido, de 10 ms, cae en el silencio
        m, q = round(s * SR), k * SR // FPS
        a, b = m - q // 2 - f, m + q - q // 2 - f
        u = np.linspace(0, 1, 2 * f, dtype=np.float32)[:, None]
        x = np.concatenate([x[:a], x[a:a + 2 * f] * (1 - u) + x[b:b + 2 * f] * u, x[b + 2 * f:]])
    x = x[R["salta"] * SR // FPS:]
    if R["vel"] != 1:
        c = x.shape[1]
        p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(c), "-i", "-", "-af", f"atempo={R['vel']}", "-f", "f32le", "-ar", str(SR), "-ac", str(c), "-"], input=x.tobytes(), capture_output=True, check=True)
        x = np.frombuffer(p.stdout, np.float32).reshape(-1, c)
    return np.r_[x[:n], np.zeros((max(0, n - len(x)), x.shape[1]), np.float32)].astype(float)


if __name__ == "__main__":
    sys.path.insert(0, str(CASA / "motor"))
    import guion
    v = guion.carga(sys.argv[1])
    print(f"{v.nombre}, número {numero(v)}")
    for h in v.hooks:
        R = receta(v, h)
        S, voz = reparto(v, h, R)
        print(f"  {numero(v)}{LETRAS[h - 1]}: receta {R['num']} · {'espejo' if R['espejo'] else 'sin espejo'} · saturación {R['sat']:.2f} · velocidad {R['vel']:.2f} · quita {R['salta']} · zoom {R['zoom']:.0%}{' descentrado' if R['descentrado'] else ''} · {sum(k for _, k in voz)} fotogramas menos en {len(voz)} pausas · {len(S) / FPS:.2f} s")
