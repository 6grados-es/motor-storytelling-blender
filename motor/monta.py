"""El montaje: persona, escenas rodadas y letra, fotograma a fotograma.

    ./maqueta hoja VIDEO [tramo]          fotogramas de un tramo (hook1, cuerpo, hook2…) en hojas, sin montar nada
    ./maqueta saca VIDEO v1               el vídeo entero con su sonido
"""
import math
import multiprocessing as mp
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipo  # noqa: E402
import guion  # noqa: E402
import letra  # noqa: E402
import multiplica
import etiqueta  # noqa: E402
import rotulo  # noqa: E402
import nativo  # noqa: E402
import persona  # noqa: E402

W, H, FPS = 1080, 1920, 30
CASA = Path(__file__).resolve().parent.parent
RODAJE = CASA / "rodaje"
NITIDEZ = nativo.pesos(1.4)


_hueco = {}


def hueco(im, a, b, y, limpio=False):
    """`limpio`: el cielo de encima se queda liso, sin lo que haya colgado (una luna, unas estrellas) detrás de la promesa. La escena recolocada para que lo importante, que va de `a` a `b` del alto, empiece en `y`. Lo de encima, que es fondo oscuro, se estira. Si no cabe, se encoge un poco y se estiran los bordes."""
    if limpio:
        h = round(a * .93 * H)
        m = np.clip((h - np.arange(h)) / (.05 * H), 0, 1)[:, None, None]
        liso = cv2.GaussianBlur(np.median(im[:h], axis=1, keepdims=True).astype(np.float32), (1, 0), 0, sigmaY=14) if h > 60 else np.median(im[:h], axis=1, keepdims=True)
        im = np.concatenate([(im[:h] * (1 - m) + np.repeat(liso.reshape(h, 1, 3), W, 1) * m).astype(im.dtype), im[h:]])
    n = tuple(round(x, 4) for x in (a, b, y))
    if n not in _hueco:
        z = max(.78, min(1, (.985 - y) / (b - a)))
        fin = y + z * (b - a)
        ys = np.interp(np.arange(H) / H, [0, y, min(fin, .9999), 1], [0, a, b, min(1, b + (1 - fin) / z)])
        m = .5 - .455 * z
        xs = np.interp(np.arange(W) / W, [0, m, 1 - m, 1], [0, .045, .955, 1]) if z < .999 else np.arange(W) / W
        _hueco[n] = np.meshgrid((xs * W).astype(np.float32), (ys * H).astype(np.float32))
    return cv2.remap(im, *_hueco[n], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


class Mesa:
    """La mesa de montaje de un vídeo: sabe pintar cualquier fotograma de cualquier tramo."""

    def __init__(self, n):
        import json
        self.v = guion.carga(n)
        self.look = persona.Look(**getattr(self.v, "look", {}))
        self.tomas, self.tr = {}, {}
        for t in self.v.tramos.values():
            self.tr[t.d] = json.loads((t.d / "tramos.json").read_text())
        self.g = np.random.default_rng(4).normal(0, 1, (H + 256, W + 256)).astype(np.float32)
        self.g = cv2.GaussianBlur(self.g, (0, 0), .75)
        self.g /= self.g.std()
        self.falta = set()
        self.delante = self.fijo()
        self.L = {k: letra.Letra(self.v, t) for k, t in self.v.tramos.items()}

    def fijo(self):
        """El micro y lo demás que hay delante, buscado una vez por vídeo y guardado."""
        f = RODAJE / self.v.nombre / "_delante.png"
        if not f.exists():
            o = persona.delante([persona.Toma(d, i, q) for d, T in self.tr.items() for i, q in enumerate(T) if q["n"] and (d == self.v.corte or q["t"] < 6 * FPS)])
            f.parent.mkdir(parents=True, exist_ok=True)
            t = f.with_name(f"_delante-{os.getpid()}.png")
            cv2.imwrite(str(t), o)
            equipo.deja(t, f)
        return cv2.imread(str(f), 0)

    def n(self, tramo):
        t = self.v.tramos[tramo]
        return round(t.fin * FPS) - round(t.ini * FPS)

    def toma(self, d, f):
        T = self.tr[d]
        i = next((i for i, q in enumerate(T) if q["n"] and q["t"] <= f < q["t"] + q["n"]), len(T) - 1)
        if (d, i) not in self.tomas:
            if len(self.tomas) > 6:
                self.tomas.clear()
            self.tomas[d, i] = persona.Toma(d, i, T[i], self.delante)
        return self.tomas[d, i], f - T[i]["t"]

    def persona(self, t, p, f, R=None, **fin):
        k = {**getattr(self.v, "encuadre", {}), **p.k}
        to, n = self.toma(t.d, f)
        i0, i1 = round(p.ini * FPS), round(p.fin * FPS)
        m = persona.encuadre(to, k.get("cara", .235), k.get("ojos", .36), k.get("x", .5), k.get("zoom", 1), k.get("tope", 1.42))
        u = (f - i0) / max(1, i1 - i0)
        z = 1 + k.get("empuje", .012) * (f - i0) / FPS if k.get("empuje", .012) >= 0 else 1 - k["empuje"] * (1 - u) * p.dura
        if k.get("golpe") is not None and f / FPS >= k["golpe"]:  # un salto de cerca en una palabra
            z *= k.get("salto", 1.14)
        if sum(f >= round(c * FPS) for c in getattr(p, "saltos", ())) % 2:  # la toma cambia a mitad de plano: el encuadre cambia con ella, y así es un corte y no un tropiezo
            z *= 1.27 if k.get("zoom", 1) < 1.1 else 1 / 1.25
        if k.get("abre") and f - i0 < 2 * k["abre"]:  # el primer fotograma es la portada: empieza `abre` fotogramas más allá y a media velocidad, hasta que la boca alcanza a la voz
            n = round(k["abre"] + (f - i0) / 2)
        if R:
            z *= multiplica.zoom_persona(R, t.planos.index(p), z * k.get("zoom", 1), k.get("zoom", 1), max(W / persona.PW, H / persona.PH) / (m[0, 0] * z))
        m = persona.acerca(m, z, (W * (.5 + (multiplica.lado_persona(R, t.planos.index(p)) if R else 0)), H * .4))
        if R and R["descentrado"]:
            m = m + np.float32([[0, 0, .0075 * W], [0, 0, .0045 * H]])
        if R:
            m = persona.dentro(m, to)
        m = persona.llena(m)
        im, _ = persona.pinta(to, n, m, self.look, k.get("oscuro", .5), k.get("desenfoque", 11), k.get("luz", 1.0), mesa=getattr(self.v, "mesa", None), **fin)
        return im

    def encuadra(self, im, m=None):
        """Una foto del rodaje a tamaño de publicar, con su encuadre (`m`) y su punto de nitidez."""
        L, de, o = nativo.L, nativo.de, np.empty((H, W, 3), np.uint8)
        if L and im.flags.c_contiguous:
            if m is None:
                im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im
            q = None if m is None else np.asarray(m, np.float64)
            if L.nitida(de(im), im.shape[1], im.shape[0], im.strides[0], de(q), de(NITIDEZ[0]), NITIDEZ[1], 1.35, -.35, de(o), W, H):
                return o
        im = cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE) if m is not None else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        return cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.4), -.35, 0)

    def cuelga(self, im, marcas, i):
        """Los logos del gancho, rodados aparte en el material del vídeo (`herramientas/logos.py`), colgados arriba."""
        d = RODAJE / "_logos" / f"{getattr(self.v, 'material', 'papel')}-{'+'.join(marcas)}"
        q = cv2.imread(str(d / f"{i % 90:03d}.png"), cv2.IMREAD_UNCHANGED)
        if q is None:
            raise SystemExit(f"faltan los logos: .venv/bin/python -B herramientas/logos.py {d.name.replace('-', ' ', 1)}")
        q = q.astype(np.float32)
        q[..., :3] *= q[..., 3:] / 255
        im = np.array(im, np.float32)
        im[:len(q)] = im[:len(q)] * (1 - q[..., 3:] / 255) + q[..., :3]
        return im

    def icono(self, im, t, p, f):
        """El logo de lo que nombra mirando a cámara, al lado de la letra, desde que dice la palabra hasta que acaba el plano (el autor, 28-12-2026: cada nombre propio, con su logo). En el plano, `logo=(marca, palabra)` o `logo=(marca, palabra, x, y, tamaño)`, en tanto por uno."""
        marca, palabra, x, y, e = (*p.k["logo"], *(.80, .655, .62)[len(p.k["logo"]) - 2:])
        w = next((w for w in t.palabras if guion.limpia(w["p"]) == guion.limpia(palabra) and p.ini - .1 <= w["t"] < p.fin), None)
        if w is None:
            raise SystemExit(f"{self.v.nombre}: «{palabra}» no se dice en ese plano")
        u = f / FPS - w["t"] + .06
        if u < 0:
            return im
        d = RODAJE / "_logos" / f"{getattr(self.v, 'material', 'papel')}-suelto-{marca}"
        hay = [int(x.stem) for x in d.glob("[0-9]*.png")]  # si solo se rodaron las que se ven, la más cercana
        q = cv2.imread(str(d / f"{min(hay, key=lambda x: min(abs(x - f % 60), 60 - abs(x - f % 60))):03d}.png"), cv2.IMREAD_UNCHANGED) if hay else None
        if q is None:
            raise SystemExit(f"falta el logo suelto: .venv/bin/python -B herramientas/logos.py {d.name.split('-')[0]} {marca} --suelto")
        z = e * max(.02, 1 - math.exp(-13 * u) * math.cos(17 * u))  # sale de un brinco y se asienta
        q = q.astype(np.float32)
        q[..., :3] *= q[..., 3:] / 255
        q = cv2.warpAffine(q, np.float32([[z, 0, x * W - z * q.shape[1] / 2], [0, z, y * H - z * q.shape[0] / 2]]), (W, H), flags=cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR)
        a = q[..., 3:] / 255
        s = cv2.GaussianBlur(np.roll(a[..., 0], (10, 5), (0, 1)), (0, 0), 11)[..., None] * .42  # su sombra
        return np.array(im, np.float32) * (1 - s) * (1 - a) + q[..., :3]

    def puerta(self, im, t, p, f, R, sat):
        """La persona sale de dentro de la escena: por la esfera de un reloj, por una pantalla (el autor, 27-12-2026, en los ganchos que eligió). En la escena, `puerta=dict(de=(x, y, radio) o (x0, y0, x1, y1), dura=.40)`, en tanto por uno del cuadro YA montado: dónde está el hueco cuando empieza a abrirse. Acaba justo en el corte."""
        k = p.k["puerta"]
        u = (f / FPS - (p.fin - k.get("dura", .40))) / k.get("dura", .40)
        q = next((x for x in t.planos if x.ini >= p.fin - .01), None)
        if u < 0 or q is None or q.clase != "persona":
            return im
        u, d = min(1, u + 1 / (k.get("dura", .40) * FPS)), k["de"]
        b = np.array(self.persona(t, q, f, R, sat=sat, gira=multiplica.voltea(self.v, R, q)), np.float32)
        ca, e = (W * .5, H * .36), u * u * (3 - 2 * u)  # la cara, en el centro del hueco
        m = np.zeros((H, W), np.uint8)
        if len(d) == 3:
            c0, r0 = (d[0] * W, d[1] * H), d[2] * W
            a = min(1, u / .62)
            a = a * a * (3 - 2 * a)
            z0 = r0 / (.40 * W)
            z = z0 + (1 - z0) * a
            cx, cy = c0[0] + (ca[0] - c0[0]) * a, c0[1] + (ca[1] - c0[1]) * a
            r = .40 * W * z + 1500 * max(0, (u - .50) / .50) ** 2
            hace = lambda g: cv2.circle(m * 0, (round(cx * 16), round(cy * 16)), round((r + g) * 16), 255, -1, cv2.LINE_AA, 4)
        else:
            x0, y0, x1, y1 = (v + (w - v) * e for v, w in zip((d[0] * W, d[1] * H, d[2] * W, d[3] * H), (-40, -40, W + 40, H + 40)))
            z, cx, cy = max((x1 - x0) / (W + 80), (y1 - y0) / (H + 80)), (x0 + x1) / 2, (y0 + y1) / 2
            z = max(z, (x1 - x0) / W)
            cx, cy = (x0 + x1) / 2 + (ca[0] - W / 2) * z, (y0 + y1) / 2 * (1 - e) + ca[1] * e

            def hace(g, q=26):
                o = m * 0
                cv2.rectangle(o, (round(x0 - g + q), round(y0 - g)), (round(x1 + g - q), round(y1 + g)), 255, -1)
                cv2.rectangle(o, (round(x0 - g), round(y0 - g + q)), (round(x1 + g), round(y1 + g - q)), 255, -1)
                for x in (x0 - g + q, x1 + g - q):
                    for y in (y0 - g + q, y1 + g - q):
                        cv2.circle(o, (round(x), round(y)), q, 255, -1, cv2.LINE_AA)
                return o
        b = cv2.warpAffine(b, np.float32([[z, 0, cx - z * ca[0]], [0, z, cy - z * ca[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im = np.array(im, np.float32)
        g = k.get("canto", 16) * (1 - .5 * u)
        so = cv2.GaussianBlur(cv2.warpAffine(hace(g + 6), np.float32([[1, 0, 5], [0, 1, 12]]), (W, H)), (0, 0), 14)[..., None] / 255.  # la sombra del canto sobre la escena
        im *= 1 - .55 * so
        for capa, a in ((np.float32(k.get("color", (214, 232, 243))), hace(g)), (b, hace(0))):
            a = a[..., None] / 255.
            im = im * (1 - a) + capa * a
        return im.astype(np.float32)

    def escena(self, p, f, R=None, t=None, sat=None, gira=False, sal=None):
        """`sat`, `gira` y `sal`: como en `persona.pinta`."""
        q = p.k.get("usa", p.nombre)
        d = RODAJE / self.v.nombre / q
        i = f - round(p.rodado[0] * FPS)
        if "desde" in p.k:
            i += round(p.k["desde"] * FPS)
        fs, sobra = d / f"{i:04d}.png", 0
        if not fs.exists():
            h = sorted(d.glob("[0-9]*.png"))
            if h:  # unos fotogramas de más por delante o por detrás de lo rodado
                sobra = i if i < 0 else i - int(h[-1].stem)
            if not h:
                m = sorted((RODAJE / self.v.nombre / "_mira" / q).glob("[0-9]*.png"))
                self.falta.add(q)
                if not m:
                    z = np.full((H, W, 3), 22, np.uint8)
                    cv2.putText(z, q, (80, 900), 0, 2, (90, 90, 90), 4, cv2.LINE_AA)
                    return z.astype(np.float32)
                h = m
                j = min(h, key=lambda x: abs(int(x.stem) - i))
                fs = j
            else:
                fs = h[0] if i < 0 else h[-1]
        im = nativo.png(fs)
        im = cv2.imread(str(fs)) if im is None else im
        if sobra and abs(sobra) < 12 and len(h) > 12:
            im = self.sigue(im, h, sobra)
        if gira and {p.nombre, p.k.get("usa")} & set(getattr(self.v, "se_lee", ())):
            im = self.alreves(im, multiplica.carteles(self.v, p), i)
        c = self.L[t.nombre].sitio(p) if t else None
        if c:  # lleva los logos y la promesa del vídeo que se reedita: la escena entera, recolocada debajo
            im = hueco(self.encuadra(im) if im.shape[1] != W else im, *c)
        elif R:  # el encuadre de esta versión, desde el hueco de la letra, y de una sola vez con el paso a tamaño de publicar
            (k, x, y), e = multiplica.marco(self.v, t.nombre, t.planos.index(p), p, R, (f / FPS - p.ini) / max(.1, p.dura)), W / im.shape[1]
            im = self.encuadra(im, np.float32([[k * e, 0, x * W + (e - 1) / 2], [0, k * e, y * H + (e - 1) / 2]]))
        elif im.shape[1] != W:
            im = self.encuadra(im)
        u = i / max(1, p.n)
        z = p.k.get("empuje", 0)
        if z:
            cx, cy = p.k.get("a", (.5, .45))
            k = 1 + z * u
            m, o = np.float32([[k, 0, cx * W * (1 - k)], [0, k, cy * H * (1 - k)]]), np.empty((H, W, 3), np.uint8)
            q = np.asarray(m, np.float64)
            if nativo.L and im.flags.c_contiguous and nativo.L.lleva(nativo.de(im), im.shape[1], im.shape[0], im.strides[0], nativo.de(q), 4, 1, nativo.de(o), W, H):
                im = o
            else:
                im = cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = p.k.get("tono", getattr(self.v, "tono", None))
        curva = color = None
        if g:  # (luz, saturación, calor[, gama]): la gama, por debajo de 1, abre las sombras sin quemar las luces
            curva = (255 * (np.arange(256, dtype=np.float32) / 255) ** g[3]).astype(np.float32) if len(g) > 3 else None
            color = (np.eye(3) * g[1] + np.float32([.114, .587, .299])[None] * (1 - g[1])).astype(np.float32) * g[0] * np.float32([[1 - g[2]], [1], [1 + g[2]]])
        if nativo.L and im.shape == (H, W, 3) and im.flags.c_contiguous:  # la curva, el color, la saturación de la versión y el espejo, de una vez
            o = sal if sal is not None else np.empty((H, W, 3), np.float32)
            M = color if sat is None else sat if color is None else sat @ color
            M = None if M is None else nativo.seguida(M, np.float32)
            if nativo.L.vuelca(nativo.de(im), W, H, nativo.de(curva), nativo.de(M), sat is not None, bool(gira), nativo.de(o)):
                return o
        if g:
            im = cv2.transform(im.astype(np.float32) if curva is None else cv2.LUT(im, curva), color)
        return persona.remata(im.astype(np.float32, copy=False), sat, gira)

    def sigue(self, im, h, n):
        """La cámara de la escena, `n` fotogramas más allá de donde acaba lo rodado (o antes, si es negativo): se mide cuánto se mueve el cuadro al final y se continúa igual."""
        a, b = (h[-7], h[-1]) if n > 0 else (h[6], h[0])
        if (a, b) not in self.tr:
            x, y = (cv2.GaussianBlur(cv2.imread(str(q), 0), (0, 0), 1.2) for q in (a, b))
            pt = cv2.goodFeaturesToTrack(x, 500, .004, 8)
            M = None
            if pt is not None and len(pt) > 20:
                q, ok, _ = cv2.calcOpticalFlowPyrLK(x, y, pt, None, winSize=(31, 31), maxLevel=3)
                ok = ok.ravel() == 1
                M, _ = cv2.estimateAffinePartial2D(pt[ok], q[ok], ransacReprojThreshold=1.5) if ok.sum() > 20 else (None, 0)
            e, g = (np.hypot(M[0, 0], M[1, 0]), np.arctan2(M[1, 0], M[0, 0])) if M is not None else (1, 0)
            self.tr[a, b] = M if M is not None and abs(e - 1) < .05 and abs(g) < .05 else np.float64([[1, 0, 0], [0, 1, 0]])
        M = self.tr[a, b]
        u, H_, W_ = abs(n) / 6, *im.shape[:2]
        R = np.float64([[1, 0, 0], [0, 1, 0]]) * (1 - u) + M * u
        o = cv2.warpAffine(im, R, (W_, H_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return o

    def alreves(self, im, K, i):
        """Cada cartel de la escena, del revés en su sitio: al voltear luego la imagen entera se queda al derecho. Con su perspectiva, y el borde fundido."""
        im, e = im.copy(), im.shape[1] / K["ancho"]
        for c in K["carteles"]:
            q = c["q"][min(max(i, 0), len(c["q"]) - 1)]
            if not q:
                continue
            q = np.float32(q) * e
            d = np.roll(q, -1, 0) - q
            giro = d[:, 0] * np.roll(d, -1, 0)[:, 1] - d[:, 1] * np.roll(d, -1, 0)[:, 0]
            b = max(1.0, c["borde"] * float(np.linalg.norm(q[3] - q[0])))
            x0, y0 = np.maximum(0, np.floor(q.min(0) - 2 * b - 2)).astype(int)
            x1, y1 = np.minimum(im.shape[1::-1], np.ceil(q.max(0) + 2 * b + 2)).astype(int)
            if giro.min() <= 0 or x1 - x0 < 6 or y1 - y0 < 4:  # de espaldas o fuera del cuadro
                continue
            r = (q - np.float32([x0, y0])).astype(np.float32)
            t = im[y0:y1, x0:x1]
            if c["borde"]:  # letra escrita sobre la mesa: solo se mueve la tinta, y la madera de debajo se rellena
                im[y0:y1, x0:x1] = self.tinta(t, r)
                continue
            g = cv2.warpPerspective(t, cv2.getPerspectiveTransform(r, r[[1, 0, 3, 2]]), (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if c["ve"] and min(v for _, v in c["ve"]) < .95:  # algo la tapa en algún momento: mientras tanto, la placa va sin nombre
                w = float(np.clip((np.interp(i, *zip(*c["ve"])) - .82) / .14, 0, 1))
                if w < 1:
                    g = cv2.addWeighted(g, w, self.sin_nombre(t, r), 1 - w, 0)
            m = np.zeros(t.shape[:2], np.float32)
            cv2.fillConvexPoly(m, np.round(r * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            m = np.clip(cv2.GaussianBlur(m, (0, 0), max(.7, b * .7)), 0, 1)[..., None]
            im[y0:y1, x0:x1] = np.clip(t * (1 - m) + g * m, 0, 255).astype(im.dtype)
        return im

    @staticmethod
    def sin_nombre(t, r):
        """La placa con lo grabado (oscuro sobre latón) borrado."""
        gris, k = t.max(2), max(5, int(np.linalg.norm(r[3] - r[0]) * .34) | 1)
        z = np.zeros(gris.shape, np.uint8)
        cv2.fillConvexPoly(z, np.round(r.mean(0) + (r - r.mean(0)) * .93).astype(np.int32), 255)
        d = cv2.subtract(cv2.morphologyEx(gris, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), gris)
        m = cv2.dilate(((d > 7) & (z > 0)).astype(np.uint8), np.ones((3, 3), np.uint8))
        return cv2.inpaint(t, m, 4, cv2.INPAINT_TELEA) if m.any() else t

    @staticmethod
    def tinta(t, r):
        """La letra clara de ese trozo de mesa, del revés dentro de su recuadro `r`, sin tocar la madera."""
        alto = float(np.linalg.norm(r[3] - r[0]))
        k = max(9, int(alto * .22) | 1)
        gris = t.min(2)
        fondo = cv2.morphologyEx(cv2.medianBlur(gris, 3), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        z = np.zeros(gris.shape, np.uint8)
        cv2.fillConvexPoly(z, np.round(r).astype(np.int32), 255)
        d = cv2.GaussianBlur(cv2.subtract(gris, fondo), (0, 0), .8)
        fuerte = cv2.dilate((d > 46).astype(np.uint8), np.ones((9, 9), np.uint8))  # la veta brilla poco; la tinta, mucho, y se lleva su borde
        m = ((d > 9) & (z > 0) & (fuerte > 0)).astype(np.uint8)
        n, eti, cajas, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        viva = d > 30  # lo que tiene color no es tinta: una ficha, un reflejo
        color = (t.max(2).astype(int) - gris > .42 * t.max(2)) & viva
        for j in range(1, n):
            z = eti == j
            if color[z].sum() > .45 * max(1, (viva & z).sum()):
                m[eti == j] = 0
        if m.sum() < 12:
            return t
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        limpio = cv2.inpaint(t, m, 5, cv2.INPAINT_TELEA)
        capa = np.clip(t.astype(np.float32) - limpio, 0, 255) * cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]
        g = cv2.warpPerspective(capa, cv2.getPerspectiveTransform(r, r[[1, 0, 3, 2]]), (t.shape[1], t.shape[0]), flags=cv2.INTER_LINEAR)
        return np.clip(limpio + g, 0, 255).astype(t.dtype)

    def sitios(self, t, p, R, gira):
        """Dónde va la letra de ese plano en esa versión: lo mismo que se manda a Edits."""
        q = self.__dict__.setdefault("_sitios", {})
        c = t.nombre, id(p), R["num"]
        if c not in q:
            import sys
            import reparto
            q[c] = reparto.sitios(self.v, t, p, self.L[t.nombre], R, gira)
        return q[c]

    def fotograma(self, tramo, i, R=None):
        """`R`: la receta de multiplicar de esa versión (`multiplica.receta`). Sin ella, el vídeo tal como lo dice el guion."""
        t = self.v.tramos[tramo]
        f = round(t.ini * FPS) + i
        p = next(q for q in reversed(t.planos) if round(q.ini * FPS) <= f)
        gira = multiplica.voltea(self.v, R, p)
        sat = None
        if R and R["sat"] != 1:
            s, w = R["sat"], np.float32([.114, .587, .299])
            sat = np.eye(3, dtype=np.float32) * s + np.repeat(w[None], 3, 0) * (1 - s)
        fin = dict(sat=sat, gira=gira, sal=persona.sitio("fotograma", (H, W, 3), np.float32))  # esa memoria se vuelve a usar: de aquí no sale
        im = self.persona(t, p, f, R, **fin) if p.clase == "persona" else self.escena(p, f, R, t, **fin)
        if self.L[tramo].sitio(p):
            im = self.cuelga(im, self.L[tramo].T[1]["logos"], f + (R["i"] * 31 if R else 0))
        if "logo" in p.k and p.clase == "persona":
            im = self.icono(im, t, p, f)
        if "etiqueta" in p.k and p.clase == "persona":  # quién habla, con su flecha, como en el reel que se reedita
            im = etiqueta.pinta(im, p.k["etiqueta"], f / FPS - p.ini)
        se_ve = 1.0  # al abrirse la puerta, el título se va: nada le cruza la cara
        if "puerta" in p.k:
            k, ya = p.k["puerta"].get("dura", .40), p.k["puerta"].get("antes")  # `antes=.12`: el título termina de irse justo cuando empieza a abrirse
            se_ve = min(1, max(0, 1 - ((f / FPS - p.fin + k) / k - .04) / .18)) if ya is None else min(1, max(0, (p.fin - k - f / FPS) / ya))
            im = np.array(self.puerta(im, t, p, f, R, sat), np.float32)
        r = getattr(self.v, "rotulo", {}).get(int(tramo[4:])) if tramo.startswith("hook") else None
        if r:  # un gancho con el rótulo del banco de ganchos, en lugar del título y de los subtítulos
            im = rotulo.pinta(im, r, p.clase, f / FPS)
        else:
            antes = im.copy() if 0 < se_ve < 1 else None
            if se_ve > 0:
                im = self.L[tramo].pinta(im, f / FPS, p, gira, self.sitios(t, p, R, gira) if R else None)
            if antes is not None:
                im = im * se_ve + antes * (1 - se_ve)
        # grano de película, más en los medios tonos que en los negros y los blancos
        r = np.random.default_rng(f * 7 + len(tramo) + (R["i"] * 100003 if R else 0))
        x, y = r.integers(0, 256, 2)
        im, q = im.astype(np.float32, copy=False), self.g[y:y + H, x:x + W]
        if nativo.L and im.flags.c_contiguous:
            o = np.empty((H, W, 3), np.uint8)
            if nativo.L.grano(nativo.de(im), nativo.de(q), q.strides[0] // 4, W, H, nativo.de(o)):
                return o
        lm = cv2.transform(im, np.float32([[1 / 765] * 3]))
        g = cv2.multiply(q.astype(np.float32), 1.1 + 6.8 * lm * (1 - lm))
        return cv2.add(im, cv2.merge([g] * 3), dtype=cv2.CV_8U)


_M = {}


def mesa(n):
    if n not in _M:
        _M.clear()
        _M[n] = Mesa(n)
    return _M[n]


def trozo(a):
    n, tramo, x, y, sal, crf = a[:6]
    R, S = a[6] if len(a) > 6 else (None, [(tramo, i) for i in range(x, y)])
    cv2.setNumThreads(2)
    M = mesa(n)
    # cada trozo sale ya con la calidad de publicar y empieza en fotograma completo: las versiones se hacen pegándolos, sin volver a comprimir
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                          "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-profile:v", "high", "-level", "4.2", "-crf", str(crf), "-maxrate", "16M", "-bufsize", "16M", "-g", "60", "-bf", "2", "-x264-params", "open-gop=0",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-video_track_timescale", "15360", str(sal)], stdin=subprocess.PIPE)
    for t, i in S:
        p.stdin.write(M.fotograma(t, i, R))
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg ha fallado en {sal}")
    return str(sal), sorted(M.falta)


def pinta(n, tramo, d, procesos=2, crf=14):
    """Un tramo entero, en trozos de dos segundos. Devuelve la lista para `concat`."""
    N = mesa(n).n(tramo)
    d.mkdir(parents=True, exist_ok=True)
    k = [(n, tramo, x, min(N, x + 60), d / f"{tramo}-{x:05d}.mp4", crf) for x in range(0, N, 60)]
    with mp.get_context("spawn").Pool(procesos) as p:
        r = p.map(trozo, k, chunksize=1)
    f = sorted({q for _, z in r for q in z})
    if f:
        print(f"OJO, sin rodar: {', '.join(f)}")
    l = d / f"{tramo}.txt"
    l.write_text("".join(f"file '{x}'\n" for x, _ in r))
    return l


def version(n, h, d, procesos=3, crf=14):
    """La versión `h` entera, con su receta de multiplicar, en trozos de dos segundos. Devuelve la lista para `concat` y los fotogramas que dura."""
    v = mesa(n).v
    R = multiplica.receta(v, h)
    S, _ = multiplica.reparto(v, h, R)
    d.mkdir(parents=True, exist_ok=True)
    L = multiplica.LETRAS[h - 1]
    k = [(n, None, 0, 0, d / f"{L}-{x:05d}.mp4", crf, (R, S[x:x + 60])) for x in range(0, len(S), 60)]
    with mp.get_context("spawn").Pool(procesos) as p:
        r = p.map(trozo, k, chunksize=1)
    if f := sorted({q for _, z in r for q in z}):
        print(f"OJO, sin rodar: {', '.join(f)}")
    l = d / f"{L}.txt"
    l.write_text("".join(f"file '{x}'\n" for x, _ in r))
    return l, len(S)


def hojas(n, cada=1.0, ancho=150, cols=12, hs=None, procesos=3):
    """Las cinco versiones ya multiplicadas, en fotogramas, cada una en su hoja: para mirarlas antes de pintar."""
    v, d = guion.carga(n), RODAJE / n / "_hojas"
    d.mkdir(parents=True, exist_ok=True)
    with mp.get_context("spawn").Pool(procesos) as p:
        for h in hs or v.hooks:
            R = multiplica.receta(v, h)
            S = multiplica.reparto(v, h, R)[0]
            r = p.map(_foto, [(n, *S[i], ancho, R, i) for i in range(0, len(S), round(cada * FPS))], chunksize=6)
            o = [q for q, _ in r]
            while len(o) % cols:
                o.append(o[0] * 0)
            s = d / f"version-{multiplica.LETRAS[h - 1]}.jpg"
            cv2.imwrite(str(s), np.vstack([np.hstack(o[k:k + cols]) for k in range(0, len(o), cols)]), [1, 88])
            print(s, "sin rodar:", ", ".join(sorted({z for _, f in r for z in f})) or "nada", flush=True)


def _foto(a):
    n, tramo, i, ancho, R, k = (*a, None, None)[:6]
    cv2.setNumThreads(2)
    M = mesa(n)
    q = cv2.resize(M.fotograma(tramo, i, R), (ancho, ancho * 16 // 9), interpolation=cv2.INTER_AREA)
    cv2.putText(q, f"{M.v.tramos[tramo].ini + i / FPS if k is None else k / FPS:.2f}", (4, 13), 0, .4, (0, 255, 255), 1, cv2.LINE_AA)
    return q, sorted(M.falta)


def hoja(n, tramo="cuerpo", cada=.5, ancho=216, cols=10, desde=0, hasta=None, procesos=3):
    t = guion.carga(n).tramos[tramo]
    N = round(t.fin * FPS) - round(t.ini * FPS)
    fs = [i for i in range(0, N, max(1, round(cada * FPS))) if t.ini + i / FPS >= desde and (hasta is None or t.ini + i / FPS <= hasta)]
    with mp.get_context("spawn").Pool(procesos) as p:
        r = p.map(_foto, [(n, tramo, i, ancho) for i in fs], chunksize=max(1, -(-len(fs) // procesos)))
    o, falta = [q for q, _ in r], sorted({z for _, f in r for z in f})
    while len(o) % cols:
        o.append(o[0] * 0)
    d = RODAJE / n / "_hojas"
    d.mkdir(parents=True, exist_ok=True)
    s = d / f"{tramo}-{desde:g}.jpg"
    cv2.imwrite(str(s), np.vstack([np.hstack(o[k:k + cols]) for k in range(0, len(o), cols)]), [1, 90])
    print(s, "sin rodar:", ", ".join(falta) or "nada")
