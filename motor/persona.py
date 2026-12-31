"""La persona: su plano del bruto, acercado como en el reel, con el fondo aparte (más oscuro y desenfocado) y un color de cine.

La silueta y la cara ya vienen del corte (mate/NN.gray, 540x960; mate/NN.txt, la caja de la cara en tanto por uno del plano de 1728x3072).
"""
import hashlib
import os
from functools import lru_cache
from pathlib import Path

import cv2
import equipo  # noqa: E402
import nativo
import numpy as np

W, H, FPS = 1080, 1920, 30
PW, PH = 1728, 3072
TABLAS = Path(__file__).resolve().parent.parent / "rodaje/_color"


_sitios = {}


def sitio(nombre, forma, tipo):
    """Memoria que se aprovecha de un fotograma al siguiente: pedirla nueva cada vez cuesta casi tanto como las cuentas."""
    if nombre not in _sitios or _sitios[nombre].shape != forma:
        _sitios[nombre] = np.empty(forma, tipo)
    return _sitios[nombre]


class Bruto:
    """El plano leído por el chip de vídeo (`nativo.m`): 1 ms por fotograma en vez de 50, y al buscar no hay que descodificar 16 de más. `ve(n)` lo deja en ese fotograma; None si ese vídeo no es de los nuestros. Solo hay dos abiertos a la vez, que cada uno guarda sus fotogramas."""
    abiertos, malos = {}, set()

    @classmethod
    def ve(cls, ruta, n):
        L, q = nativo.L, str(ruta)
        if L is None or q in cls.malos:
            return None
        l, va = cls.abiertos.pop(q, (None, -1))
        for _ in range(2):
            if l is None or n < va or n > va + 20:
                if l is not None:
                    L.cierra(l)
                l, va = L.abre(q.encode(), n), n
            if l is not None and L.cuadro(l, n):
                cls.abiertos[q] = l, n  # el último usado, al final
                while len(cls.abiertos) > 2:
                    L.cierra(cls.abiertos.pop(next(iter(cls.abiertos)))[0])
                return l
            if l is None:
                break
            L.cierra(l)
            l = None
        cls.malos.add(q)  # ese se queda para OpenCV
        return None


class Toma:
    """Una toma del corte: sus fotogramas, su silueta y dónde tiene la cara."""

    def __init__(self, d, i, tr, delante=None):
        self.d, self.i, self.n, self.t = Path(d), i, tr["n"], tr["t"]
        a = np.memmap(self.d / f"mate/{i:02d}.gray", np.uint8, "r").reshape(-1, 960, 540)
        c = [[float(x) for x in l.split()] for l in (self.d / f"mate/{i:02d}.txt").read_text().split("\n")]
        k = 1 if a[0].max() < 128 else 0  # el primer fotograma de la silueta puede venir vacío
        self.mates, c = a[k:], c[k:]
        b = np.array([x for x in c if len(x) == 4])
        self.barbas = np.array([x[3] if len(x) == 4 else np.nan for x in c])  # la barbilla, fotograma a fotograma
        self.cara = np.median(b, 0) if len(b) else np.array([.3, .35, .6, .55])  # x0, arriba, x1, barbilla
        self.lados = (np.percentile(b[:, 0], 5), np.percentile(b[:, 2], 95)) if len(b) else (self.cara[0], self.cara[2])  # hasta dónde llega la cara en toda la toma
        self.cap = None
        self.sig = -1
        self.delante = delante

    def barbilla(self, a, b):
        """Lo más baja que llega la barbilla entre esos dos fotogramas de la toma (al agachar la cabeza o abrir la boca baja, y la media de la toma no lo sabe)."""
        q = self.barbas[max(0, a):max(0, b) + 1]
        q = q[~np.isnan(q)]
        return float(min(self.cara[3] + .06, max(self.cara[3], np.percentile(q, 90)))) if len(q) else float(self.cara[3])

    def votos(self):
        """De esta toma: dónde hay siempre algo negro (el micro) o naranja vivo (el muñeco de la mesa), y dónde no llega la silueta."""
        v, na = np.zeros((960, 540), np.float32), np.zeros((960, 540), np.float32)
        ns = np.linspace(0, self.n - 1, min(5, self.n)).astype(int)
        for n in ns:
            q = cv2.resize(self.lee(int(n))[0], (540, 960), interpolation=cv2.INTER_AREA).astype(int)
            v += (q.max(2) < 92) & (q.max(2) - q.min(2) < 34)
            na += (q[..., 2] > 190) & (q[..., 0] < 80) & (q[..., 1] < 160)
        self.cap, self.sig = None, -1
        v[:int((self.cara[3] + .015) * 960)] = na[:int((self.cara[3] + .015) * 960)] = 0
        return v >= .75 * len(ns), na >= .75 * len(ns), np.median(self.mates[::max(1, len(self.mates) // 9)], 0) < 128

    def ruta(self):
        return self.d / f"planos/{getattr(self, 'nombre', None) or f'{self.i:02d}'}.mp4"  # `nombre`: las tomas con margen de `edits/media.py`

    def lee(self, n):
        n = min(max(n, 0), self.n - 1)
        if self.cap is None or n < self.sig or n > self.sig + 20:
            self.cap = cv2.VideoCapture(str(self.d / f"planos/{self.i:02d}.mp4"))
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, n)
            self.sig = n
        while self.sig <= n:
            ok, im = self.cap.read()
            if not ok:
                break
            self.im = im
            self.sig += 1
        return self.im, np.asarray(self.mates[min(n, len(self.mates) - 1)])


def delante(tomas):
    """Lo que está delante de la persona y no se mueve en toda la grabación: el micro con su pie y el muñeco naranja. Lo votan todas las tomas del vídeo (la cámara es la misma), así que da igual que en una lo tape una mano. Sin esto se desenfocan con la pared."""
    N, A, F = np.zeros((960, 540), np.float32), np.zeros((960, 540), np.float32), np.zeros((960, 540), np.float32)
    for t in tomas:
        ne, na, fu = t.votos()
        N, A, F = N + (ne & fu), A + na, F + fu
    m = ((N >= .6 * np.maximum(F, 1)) & (F >= max(2, .15 * len(tomas)))).astype(np.uint8) * 255
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    o = np.zeros_like(m)
    n, z, s, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        i = 1 + int(np.argmax(s[1:, 4]))
        if s[i, 4] > 900 and s[i, 3] > 1.2 * s[i, 2]:  # el micro es lo más grande y es alto; si no, es que no hay
            o[z == i] = 255
    a = cv2.morphologyEx(((A >= .5 * len(tomas)) * 255).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    n, z, s, _ = cv2.connectedComponentsWithStats(a)
    for i in range(1, n):
        if s[i, 4] > 700:
            o[z == i] = 255
    return cv2.GaussianBlur(cv2.dilate(o, np.ones((3, 3), np.uint8)), (0, 0), 1.2)


def curva(x, p):
    """Una curva de color de 256 pasos por puntos (entrada, salida), suave."""
    from scipy.interpolate import PchipInterpolator
    a, b = zip(*p)
    return PchipInterpolator(a, b)(x)


class Look:
    """El color de la persona. Se afina una vez por grabación en el guion del vídeo (`V.look`)."""

    def __init__(self, calor=.05, negro=.02, satura=.88, gama=1.1, vineta=.5, azul=.72, piel=9):
        x = np.linspace(0, 1, 256)
        y = curva(x, [(0, negro), (.12, .085 + negro * .4), (.35, .335), (.62, .655), (.85, .885), (1, .985)]) ** gama
        self.lut = np.dstack([np.clip(y * g * 255, 0, 255) for g in (1 - calor, 1, 1 + calor * .7)]).astype(np.uint8)  # B, G, R
        t = np.arange(0, 360, 2)
        self.ks = np.full(180, satura, np.float32)
        self.ks[100:128] = azul * satura  # la americana azul, un punto menos viva: que no mande sobre la escena
        r = np.where(t > 180, t - 360, t)  # la piel de estas grabaciones viene rosa: los rojos giran `piel` grados hacia el dorado y pierden un poco de color; el naranja y la madera se quedan
        self.gira = np.interp(r, [-62, -30, -12, 9, 24], [0, 2.4 * piel, 1.5 * piel, piel, 0]).astype(np.float32)  # las puntas de los dedos en movimiento salen fucsia: esas giran más
        self.ks *= np.interp(r, [-62, -30, -12, 9, 24], [1, .62, .76, .9, 1]).astype(np.float32)
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.hypot((xx / (W // 4) - .5) / .78, (yy / (H // 4) - .42) / .78)
        self.vin = 1 - vineta * np.clip((d - .38) / .8, 0, 1) ** 1.5
        self.t = None

    def tabla(self):
        """`exacto` para los 16,7 millones de colores que existen, hecho una vez (medio segundo) y guardado: 64 MB en el SSD, uno por cada `V.look` distinto, y todos los procesos comparten el mismo."""
        c = Look.exacto.__code__
        f = TABLAS / f"{hashlib.md5(self.lut.tobytes() + self.ks.tobytes() + self.gira.tobytes() + c.co_code + repr(c.co_consts).encode()).hexdigest()[:12]}.npy"
        if not f.exists():
            t = np.zeros((1 << 24, 4), np.uint8)
            for k in range(0, 1 << 24, 1 << 20):
                v = np.arange(k, k + (1 << 20), dtype="<u4").view(np.uint8).reshape(1024, 1024, 4)
                t[k:k + (1 << 20), :3] = self.exacto(v[..., :3].copy()).reshape(-1, 3)
            f.parent.mkdir(parents=True, exist_ok=True)
            q = f.with_name(f".{os.getpid()}-{f.name}")
            np.save(q, t.reshape(4096, 4096, 4))
            equipo.deja(q, f)
        return np.asarray(np.load(f, mmap_mode="r"))

    def color(self, im):
        """Lo mismo que `exacto`, punto por punto, buscado en la tabla: 4 ms por fotograma en vez de 41 (medido el 27-12-2026)."""
        if self.t is None:
            self.t = self.tabla()
        b, g, r = (x.astype(np.int16) for x in cv2.split(im))
        return cv2.cvtColor(cv2.remap(self.t, cv2.merge([b | (g & 15) << 8, g >> 4 | r << 4]), None, cv2.INTER_NEAREST), cv2.COLOR_BGRA2BGR)

    def exacto(self, im):
        h = cv2.cvtColor(cv2.LUT(im, self.lut).astype(np.float32) / 255, cv2.COLOR_BGR2HSV)
        i = np.minimum(h[..., 0] / 2, 179).astype(np.uint8)
        h[..., 0] = (h[..., 0] + self.gira[i] * np.clip((.9 - h[..., 1]) * 5, 0, 1)) % 360  # lo muy vivo (el muñeco naranja) no es piel: se queda
        h[..., 1] *= self.ks[i]
        return np.clip(cv2.cvtColor(h, cv2.COLOR_HSV2BGR) * 255 + .5, 0, 255).astype(np.uint8)


def encuadre(toma, cara=.235, ojos=.36, x=.5, zoom=1.0, tope=1.42):
    """Del plano al cuadro: la cara (de la frente a la barbilla) mide `cara` del alto y los ojos caen en `ojos`. `tope`: cuánto se puede estirar el bruto sin que se note."""
    x0, y0, x1, y1 = toma.cara * [PW, PH, PW, PH]
    e = min(cara * H / (y1 - y0), tope) * zoom
    e = max(e, W / PW)
    cx, oy = (x0 + x1) / 2, y0 + .36 * (y1 - y0)
    tx = min(0, max(W - PW * e, x * W - cx * e))
    ty = min(0, max(H - PH * e, ojos * H - oy * e))
    return np.array([[e, 0, tx], [0, e, ty]], np.float32)


def acerca(m, k, en=(W / 2, H * .4)):
    q = np.array([[k, 0, en[0] * (1 - k)], [0, k, en[1] * (1 - k)]])
    return (np.vstack([q, [0, 0, 1]]) @ np.vstack([m, [0, 0, 1]]))[:2].astype(np.float32)


def dentro(m, toma, margen=.05):
    """El mismo encuadre corrido de lado lo justo para que la cara no se salga en ningún momento de la toma. Si no cabe, centrada. (114C, 27-12-2026: al acercarse por un lado, media cara fuera.)"""
    a, b = (x * PW * m[0, 0] + m[0, 2] for x in toma.lados)
    lo, hi = margen * W - a, (1 - margen) * W - b  # cuánto hay que correrlo como poco y como mucho
    d = (lo + hi) / 2 if lo > hi else min(max(0, lo), hi)
    return m + np.float32([[0, 0, d], [0, 0, 0]])


def llena(m):
    """El mismo encuadre, abierto o corrido lo justo para que el bruto tape el cuadro entero: nunca un borde negro."""
    e = max(m[0, 0], W / PW, H / PH)
    if e > m[0, 0]:  # se ha abierto más de lo que da el bruto
        m = acerca(m, e / m[0, 0])
    return np.array([[e, 0, min(0, max(W - PW * e, m[0, 2]))], [0, e, min(0, max(H - PH * e, m[1, 2]))]], np.float32)


def luces(p, s, m, look, oscuro, desenfoque, cerca, mesa):
    """Todo lo suave, a un cuarto de tamaño: (el fondo desenfocado sin que la persona lo manche, lo que se apaga, cuánto es fondo de lejos, la luz de la persona)"""
    f = 1 - cv2.dilate(s, np.ones((5, 5)))
    r = max(.6, desenfoque / 4)
    hueco = cv2.GaussianBlur(f, (0, 0), r)
    b = cv2.GaussianBlur(p * f[..., None], (0, 0), r) / (hueco[..., None] + 1e-3)  # sin que la persona manche su alrededor
    b = np.where(hueco[..., None] > .04, b, cv2.GaussianBlur(p, (0, 0), 14))
    y = np.linspace(0, 1, H // 4, dtype=np.float32)[:, None]
    if mesa:
        x = np.linspace(0, 1, W // 4, dtype=np.float32)[None]
        borde = mesa[0] + (mesa[1] - mesa[0]) * (x * W - m[0, 2]) / m[0, 0] / PW
        lejos = np.clip(.5 - ((y * H - m[1, 2]) / m[1, 1] / PH - borde) / .012, 0, 1).astype(np.float32)
    else:
        lejos = np.repeat(1 - np.clip((y - cerca) / .12, 0, 1), W // 4, 1)
    # lo que se apaga el fondo; la luz de la persona cae un poco sobre su alrededor: sin esto parece recortada
    k = (1 - oscuro) * (1 + .35 * (1 - lejos)) * look.vin * (1 + .35 * cv2.GaussianBlur(s, (0, 0), 22))
    # el borde de la persona recoge algo del fondo oscuro
    v = (1 - (1 - look.vin) * .7) * (1 - .28 * np.clip(cv2.GaussianBlur(1 - s, (0, 0), 3.2) * 1.4, 0, 1) * oscuro)
    return b, k, lejos, v


def remata(im, sat=None, gira=False):
    """El espejo y la saturación de la versión."""
    if gira:
        im = np.ascontiguousarray(im[:, ::-1])
    if sat is not None:
        im = np.clip(cv2.transform(im.astype(np.float32, copy=False), sat), 0, 255)
    return im


def pinta(toma, n, m, look, oscuro=.5, desenfoque=11, luz=1.0, cerca=.80, mesa=None, sat=None, gira=False, sal=None):
    """Un fotograma de la persona. `oscuro`: 0 el fondo como está, 1 negro. `desenfoque`: del fondo, en píxeles.
    `cerca`: a qué altura empieza lo que está delante (la mesa, el micro): de ahí hacia abajo ni se desenfoca ni se apaga tanto, porque no es fondo. `mesa`: mejor que `cerca`, el borde de la mesa en el bruto, (altura a la izquierda, altura a la derecha) en tanto por uno. Devuelve (imagen, silueta).
    `sat` y `gira`: la matriz de saturación y el espejo de la versión, de una vez con lo demás. `sal`: dónde dejar la imagen, para no pedir memoria nueva."""
    r = rapida(toma, n, m, look, oscuro, desenfoque, luz, cerca, mesa, sat, gira, sal) if nativo.L else None
    return r or lenta(toma, n, m, look, oscuro, desenfoque, luz, cerca, mesa, sat, gira)


def rapida(toma, n, m, look, oscuro, desenfoque, luz, cerca, mesa, sat, gira, sal):
    """Las mismas cuentas que `lenta`, en C y en una pasada. None si algo no es lo de siempre."""
    L, de = nativo.L, nativo.de
    if m[0, 1] or m[1, 0]:
        return None
    if look.t is None:
        look.t = look.tabla()
    M = np.asarray(m, np.float64)
    im, p = sitio("cuadro", (H, W), np.uint32), sitio("cuarto", (H // 4, W // 4, 3), np.float32)
    k = min(max(n, 0), toma.n - 1)
    l = Bruto.ve(toma.ruta(), k) if type(toma).lee is Toma.lee or hasattr(toma, "nombre") else None
    a = np.asarray(toma.mates[min(k, len(toma.mates) - 1)])
    if l is None or not L.cara(l, None, 0, 0, 0, de(M), de(look.t), W, H, de(im), de(p)):
        q, a = toma.lee(n)
        if not (q.flags.c_contiguous and q.dtype == np.uint8) or not L.cara(None, de(q), q.shape[1], q.shape[0], q.strides[0], de(M), de(look.t), W, H, de(im), de(p)):
            return None
    a = np.maximum(a, toma.delante) if toma.delante is not None else a
    a, M = cv2.erode(np.ascontiguousarray(a), np.ones((3, 3), np.uint8)), np.asarray(m @ np.diag([3.2, 3.2, 1.0]), np.float64)
    si, borde, s = np.empty((H, W), np.uint8), sitio("borde", (H, W), np.uint8), sitio("silueta", (H // 4, W // 4), np.float32)
    if not L.silueta(de(a), a.shape[1], a.shape[0], a.strides[0], de(M), W, H, de(BORDE[0]), BORDE[1], de(si), de(s), de(borde)):
        return None
    # las alturas, en tanto por uno del bruto si hay borde de mesa y del cuadro si no
    y, x = np.linspace(0, 1, H // 4, dtype=np.float32), np.linspace(0, 1, W // 4, dtype=np.float32)[:2]
    if mesa:
        y, (x0, x1) = (y * H - m[1, 2]) / m[1, 1] / PH, (mesa[0] + (mesa[1] - mesa[0]) * (x * W - m[0, 2]) / m[0, 0] / PW)
        t = np.float32([oscuro, 1, x0, x1 - x0])
    else:
        t = np.float32([oscuro, 0, cerca, 0])
    n, r = campanas(max(.6, desenfoque / 4))
    y, vin = nativo.seguida(y, np.float32), nativo.seguida(look.vin, np.float32)
    v, f, b = (sitio(q, (H // 4, W // 4, *c), np.float32) for q, c in (("luz", ()), ("cerca", ()), ("fondo", (3,))))
    L.luces(de(p), de(s), de(borde), de(vin), W // 4, H // 4, de(n), de(r), de(t), de(y), de(v), de(f), de(b))
    o = sal if sal is not None else np.empty((H, W, 3), np.float32)
    sat = None if sat is None else nativo.seguida(sat, np.float32)
    if not L.compone(de(im), de(borde), de(v), de(f), de(b), W, H, luz, de(sat), sat is not None, bool(gira), de(o)):
        return None
    return o, si


BORDE = nativo.pesos(1.6)  # lo que se ablanda el borde de la silueta


@lru_cache(20)
def campanas(r):
    """Los pesos de los cuatro desenfoques de `luces` y cuántos llevan a cada lado."""
    q = [nativo.campana(r), nativo.campana(14, 2), nativo.campana(22, 3), nativo.campana(3.2)]
    return np.concatenate(q), np.int32([len(x) - 1 for x in q])


def lenta(toma, n, m, look, oscuro, desenfoque, luz, cerca, mesa, sat, gira):
    """Con OpenCV y numpy: la cuenta de referencia, para donde no haya compilador."""
    im, a = toma.lee(n)
    im = cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_CUBIC)
    a = np.maximum(a, toma.delante) if toma.delante is not None else a
    a = cv2.warpAffine(cv2.erode(np.ascontiguousarray(a), np.ones((3, 3), np.uint8)), m @ np.diag([3.2, 3.2, 1.0]), (W, H), flags=cv2.INTER_CUBIC)
    im = look.color(im)
    q = (W // 4, H // 4)
    p, s = cv2.resize(im, q, interpolation=cv2.INTER_AREA).astype(np.float32), cv2.resize(a, q, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    b, k, lejos, v = luces(p, s, m, look, oscuro, desenfoque, cerca, mesa)
    # Todo lo suave se ha calculado a un cuarto; a tamaño entero solo hay una cuenta: imagen * peso + fondo * peso
    grande = lambda z: cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
    al = cv2.GaussianBlur(a, (0, 0), 1.6).astype(np.float32)
    al = cv2.min(cv2.max((al - .12 * 255) * (1 / (.86 * 255)), 0), 1)
    no = 1 - al
    pi = cv2.add(cv2.multiply(grande(v.astype(np.float32)), al), cv2.multiply(grande((k * (1 - lejos)).astype(np.float32)), no))
    o = cv2.multiply(im, cv2.merge([pi] * 3), scale=luz, dtype=cv2.CV_32F)
    o = cv2.add(o, cv2.multiply(grande((b * (k * lejos)[..., None]).astype(np.float32)), cv2.merge([no] * 3), scale=luz))
    return remata(np.minimum(o, 255, out=o), sat, gira), a
