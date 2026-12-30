"""Fotos intermedias por flujo óptico, con su nota de fiabilidad. No usa la tarjeta gráfica ni Blender.

    media(a, b)   →  (foto intermedia, nota, mapa)      a y b, dos fotos rodadas con una de hueco en medio

La intermedia se calcula dos veces, llevando `a` hacia delante y `b` hacia atrás. Donde las dos coinciden, vale. Donde no (algo que cae, un giro rápido, una sombra que cruza), sube la nota y esa foto se rueda de verdad.
"""
import cv2
import numpy as np

_dis = {}


def flujo(a, b, fino=1):
    """Cuánto se mueve cada punto de `a` hasta `b` (grises de 8 bits). `fino`: 0 mide a tamaño entero, 1 a la mitad."""
    if fino not in _dis:
        _dis[fino] = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        _dis[fino].setFinestScale(fino)
        _dis[fino].setUseSpatialPropagation(True)
    return _dis[fino].calc(a, b, None)


def gris(im):
    """Grises con las sombras abiertas: las escenas son oscuras y ahí también hay que seguir la textura."""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return (np.sqrt(g) * 255 + .5).astype(np.uint8)


_malla = {}


def malla(h, w):
    if (h, w) not in _malla:
        _malla[h, w] = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return _malla[h, w]


def lleva(im, fl, k, como=cv2.INTER_CUBIC):
    """La foto `im` vista desde un punto desplazado `k` veces el flujo."""
    h, w = im.shape[:2]
    x, y = malla(h, w)
    return cv2.remap(im, x + k * fl[..., 0], y + k * fl[..., 1], como, borderMode=cv2.BORDER_REPLICATE)


def al_medio(f):
    """El flujo de `a` a `b` está medido donde estaba cada punto en `a`; aquí se pasa a donde está a mitad de camino (dos vueltas bastan)."""
    m = f
    for _ in range(3):
        m = lleva(f, m, -.5)
    return m


def _dentro(fl, k):
    """1 donde el punto de origen cae dentro de la foto, 0 donde se sale."""
    h, w = fl.shape[:2]
    x, y = malla(h, w)
    x, y = x + k * fl[..., 0], y + k * fl[..., 1]
    return ((x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)).astype(np.float32)


suave = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)
vista = np.sqrt(np.arange(256, dtype=np.float32) / 255)  # de 0 a 255 a cómo lo ve el ojo


def media(a, b):
    """Devuelve (intermedia, duda): `duda` es cuánto no casan las dos cuentas en cada punto, de 0 a 1 en escala visual. Por encima de .05 se nota."""
    ga, gb = gris(a), gris(b)
    ab, ba = flujo(ga, gb), flujo(gb, ga)
    ma, mb = al_medio(ab), al_medio(ba)
    A, B = lleva(a, ma, -.5), lleva(b, mb, -.5)
    ia, ib = _dentro(ma, -.5), _dentro(mb, -.5)
    # cada lado vale lo que valga su ida y vuelta: lo que se tapa o se destapa solo está bien en uno de los dos
    va = np.linalg.norm(ma + lleva(ba, ma, .5), axis=2)
    vb = np.linalg.norm(mb + lleva(ab, mb, .5), axis=2)
    wa, wb = np.exp(-suave(va, 3)) * ia + 1e-4, np.exp(-suave(vb, 3)) * ib + 1e-4
    w = suave((wa / (wa + wb)).astype(np.float32), 1.5)[..., None]
    o = A.astype(np.float32) * w + B.astype(np.float32) * (1 - w)
    d = np.abs(vista[A] - vista[B]).max(2)
    # las dos cuentas tampoco se fían la una de la otra si dicen que el punto se mueve distinto
    m = np.minimum(np.linalg.norm(ma + mb, axis=2) * .02, .2)
    solo = np.abs(ia - ib)  # el borde: solo lo ve una de las dos, y no hay con quién comparar
    duda = suave(np.maximum(d, m) * (1 - solo), 2) + suave(np.minimum(np.minimum(va, vb) * .01, .1) * solo, 2)
    return np.clip(o + .5, 0, 255).astype(np.uint8), duda


def recuadros(duda, tope=.05, margen=14, junta=40):
    """Los trozos que hay que rodar de verdad, en píxeles (x0, y0, x1, y1). Los que están cerca se juntan."""
    m = (duda > tope).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if not m.any():
        return []
    h, w = m.shape
    g = cv2.dilate(m, np.ones((junta, junta), np.uint8))
    n, z, s, _ = cv2.connectedComponentsWithStats(g)
    q = []
    for i in range(1, n):
        y, x = np.nonzero(m * (z == i))
        if len(x) > 12:
            q.append([max(0, x.min() - margen), max(0, y.min() - margen), min(w, x.max() + 1 + margen), min(h, y.max() + 1 + margen)])
    # dos recuadros se hacen uno si juntos no cuestan bastante más que sueltos
    ar = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    k = True
    while k and len(q) > 1:
        k = False
        for i in range(len(q)):
            for j in range(i + 1, len(q)):
                u = [min(q[i][0], q[j][0]), min(q[i][1], q[j][1]), max(q[i][2], q[j][2]), max(q[i][3], q[j][3])]
                if ar(u) < ar(q[i]) + ar(q[j]) + .06 * h * w:
                    q[i] = u
                    q.pop(j)
                    k = True
                    break
            if k:
                break
    return [tuple(int(v) for v in r) for r in q]
