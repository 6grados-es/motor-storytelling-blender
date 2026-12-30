"""Un rótulo pequeño con su flecha, que dice quién es el que habla («EXPERTO EN IA PARA EMPRESAS»), como el de los reels publicados. Solo para reeditar un vídeo que ya lo llevaba (30-12-2026, el 4B).
En un plano a cámara del guion: `etiqueta=dict(letra="experto en IA / para empresas", en=(.07, .27), punta=(.37, .40), entra=0)`. `en`: donde empieza la letra; `punta`: adonde señala la flecha, al lado de
la cara y nunca encima; todo en tanto por uno del vídeo ya volteado. `entra`: segundos desde que empieza el plano. La letra es la de la casa, en mayúsculas."""
import functools

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from letra import SANS

W, H, FPS, Q = 1080, 1920, 30, 3


@functools.lru_cache(8)
def letra_(lineas, x, y, tam):
    """(transparencia de la letra, su sombra, dónde sale la flecha)."""
    a, f = Image.new("L", (W, H)), ImageFont.truetype(SANS[0], tam, index=SANS[1])
    d = ImageDraw.Draw(a)
    for i, l in enumerate(lineas):
        d.text((x, y + i * tam * 1.12), l, font=f, fill=255, anchor="lt")
    a = np.asarray(a, np.float32) / 255
    s = np.clip(cv2.GaussianBlur(a, (0, 0), 9) * 1.5, 0, 1) * .62
    ancho = max(f.getlength(l) for l in lineas)
    return a, s, (x + ancho * .42, y + len(lineas) * tam * 1.12 + tam * .28)


def flecha(de, a, u, grosor=6.5):
    """La transparencia de una flecha curva dibujada hasta `u` (0 a 1), con la punta al llegar."""
    m = np.zeros((H, W), np.uint8)
    c = np.array([de[0] + (a[0] - de[0]) * .10, a[1]])
    t = np.linspace(0, max(.02, u), 60)[:, None]
    P = (1 - t) ** 2 * np.array(de) + 2 * t * (1 - t) * c + t ** 2 * np.array(a)
    cv2.polylines(m, [np.round(P * 16).astype(np.int32)], False, 255, round(grosor), cv2.LINE_AA, 4)
    if u > .8:
        v = P[-1] - P[-6]
        v = v / (np.hypot(*v) + 1e-6)
        for g in (.62, -.62):
            r = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]]) @ -v
            q = P[-1] + r * 34 * min(1, (u - .8) / .2)
            cv2.line(m, tuple(int(k * 16) for k in P[-1]), tuple(int(k * 16) for k in q), 255, round(grosor), cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def pinta(im, k, u):
    """`im` con el rótulo `k` a los `u` segundos de empezar el plano."""
    u -= k.get("entra", 0)
    if u < 0:
        return im
    x, y = k["en"][0] * W, k["en"][1] * H
    a, s, de = letra_(tuple(l.strip().upper() for l in k["letra"].split("/")), x, y, k.get("tam", 43))
    v = min(1, (u + 1 / FPS) / .16)
    f = flecha(de, (k["punta"][0] * W, k["punta"][1] * H), min(1, max(0, (u - .08) / .26))) if u > .08 else 0
    fs = cv2.GaussianBlur(f, (0, 0), 7) * .75 if u > .08 else 0
    o = np.clip(np.maximum(s * v, fs), 0, 1)[..., None]
    b = np.clip(np.maximum(a * v, f), 0, 1)[..., None]
    return np.asarray(im, np.float32) * (1 - o) * (1 - b) + 250 * b
