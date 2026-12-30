"""El rótulo de los ganchos del banco de ganchos (27-12-2026): mayúsculas en Montserrat, blancas, con la palabra que manda en amarillo y el logo encima. Va entero desde el fotograma 0 hasta que acaba el
gancho, en lugar del título de la casa y de lo que se subtitula. En el guion: `V.rotulo = {5: dict(escena=([("2 DEPENDIENTAS", 99, 500), ("VENDEN COMO *10*", 99, 607)], ("whatsapp", 466, 256, 148)),
persona=(…), crece=2.6)}`: cada línea, (texto, tamaño, dónde se apoya); el logo, (marca, x, y, lado), todo sobre 1080x1920; `crece`, el segundo en que lo amarillo da un salto."""
import functools
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CASA = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
BLANCO, AMARILLO = (255, 255, 255), (229, 255, 0)


@functools.lru_cache(None)
def capas(lineas, logo):
    """Lo blanco con el logo, y lo amarillo aparte para que pueda crecer: (color por su transparencia, transparencia) de cada una, y el centro de lo amarillo."""
    q, C, centro = 2, [Image.new("RGBA", (W * 2, H * 2)) for _ in range(2)], None
    letra = lambda n: ImageFont.truetype(str(CASA / "tipos/Montserrat-ExtraBold.ttf"), n)

    def pon(im, x, y, t, n, color):
        f, s = letra(n * q), Image.new("L", im.size)
        ImageDraw.Draw(s).text((x * q, y * q + 4 * q), t, font=f, fill=255, anchor="ls", stroke_width=7 * q)
        z = Image.new("RGBA", im.size)
        z.putalpha(s.filter(ImageFilter.GaussianBlur(9 * q)).point(lambda v: int(v * .85)))
        im.alpha_composite(z)
        ImageDraw.Draw(im).text((x * q, y * q), t, font=f, fill=color, anchor="ls", stroke_width=3 * q, stroke_fill=(12, 11, 11))
    for t, n, y in lineas:
        mide = lambda s: letra(1000).getlength(s) * n / 1000
        x = 540 - mide(t.replace("*", "")) / 2
        for k, trozo in enumerate(t.split("*")):
            if trozo:
                pon(C[k % 2], x, y, trozo, n, AMARILLO if k % 2 else BLANCO)
                if k % 2:
                    centro = (x + mide(trozo) / 2, y - .35 * n)
                x += mide(trozo)
    if logo:
        m, x, y, l = logo
        C[0].alpha_composite(Image.open(CASA / f"logos/{m}.png").convert("RGBA").resize((l * q,) * 2, Image.LANCZOS), (x * q, y * q))
    o = []
    for im in C:
        a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)
        o.append((a[..., 2::-1] * a[..., 3:] / 255, a[..., 3:] / 255))
    return o, centro


def pinta(im, r, clase, t):
    """`im` con el rótulo `r` encima, a los `t` segundos del gancho."""
    lineas, logo = r[clase]
    (b, d), c = capas(tuple(lineas), logo)
    im = np.asarray(im, np.float32) * (1 - b[1]) + b[0]
    p, (k, a) = (t - r.get("crece", 99)) * FPS / 9, d
    if 0 < p < 1:
        z = 1 + .2 * math.sin(math.pi * p)
        m = np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]])
        k, a = cv2.warpAffine(k, m, (W, H)), cv2.warpAffine(a, m, (W, H))[..., None]
    return im * (1 - a) + k
