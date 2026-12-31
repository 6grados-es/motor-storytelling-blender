"""La silueta y la cara de cada fotograma en Windows, donde no está la visión de macOS: MODNet recorta a la persona y YuNet busca la cara. Los dos libres, pequeños y en este ordenador.

    .venv/bin/python -B corte/silueta.py VIDEO SALIDA.gray CARA.txt          lo mismo que silueta.swift y con el mismo formato (540x960, un byte por punto; la caja en tanto por uno)
"""
import hashlib
import os
import sys
import urllib.request
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")  # antes de abrir cv2: sus avisos parecen fallos
import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "motor"))
import rutas  # noqa: E402

W, H = 540, 960
MODELOS = {
    "modnet.onnx": ("https://huggingface.co/Xenova/modnet/resolve/fa2fa546052fba4c08921230a26cc69a333fca12/onnx/model.onnx", "07c308cf0fc7e6e8b2065a12ed7fc07e1de8febb7dc7839d7b7f15dd66584df9"),  # Apache 2.0
    "yunet.onnx": ("https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx", "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"),  # MIT
}


def modelo(n):
    """La ruta del modelo, bajado una vez y comprobado."""
    f = rutas.CASA / "modelos" / n
    url, huella = MODELOS[n]
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        t = f.with_suffix(".a-medias")
        urllib.request.urlretrieve(url, t)
        if hashlib.sha256(t.read_bytes()).hexdigest() != huella:
            t.unlink()
            raise SystemExit(f"{n} no ha bajado bien. ¿Hay internet? Repite la orden")
        t.replace(f)
    return str(f)


def principal(m):
    """Solo la persona que habla: el trozo más grande y lo que esté pegado a él. Fuera los reflejos y la gente del fondo."""
    n, L, S, _ = cv2.connectedComponentsWithStats((m > 40).astype(np.uint8), connectivity=8)
    if n <= 2:
        return m
    g = 1 + int(np.argmax(S[1:, cv2.CC_STAT_AREA]))
    quita = np.isin(L, [i for i in range(1, n) if i != g and S[i, cv2.CC_STAT_AREA] < .25 * S[g, cv2.CC_STAT_AREA]])
    m = m.copy()
    m[quita] = 0
    return m


def red():
    """MODNet, en la tarjeta gráfica si se puede (DirectML vale para NVIDIA, AMD e Intel) y si no en el procesador. Da lo mismo; cambia lo que tarda."""
    m = modelo("modnet.onnx")
    try:
        import onnxruntime as ort
        ort.set_default_logger_severity(4)
        n = None
        for p in ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider"):  # de una en una y sin plan B: si no, llena la pantalla de avisos que parecen un fallo
            if n is None and p in ort.get_available_providers():
                try:
                    n = ort.InferenceSession(m, providers=[p], enable_fallback=False)
                except Exception:
                    n = None
        e = n.get_inputs()[0].name
        return lambda x: n.run(None, {e: x})[0]
    except Exception:  # sin onnxruntime, o con una tarjeta que no puede
        n = cv2.dnn.readNetFromONNX(np.fromfile(m, np.uint8))  # leído con Python: en Windows, OpenCV no abre rutas con tildes

        def pasa(x):
            n.setInput(x)
            return n.forward()
        return pasa


def saca(video, gris, cara):
    pasa, V = red(), cv2.VideoCapture(str(video))
    busca = cv2.FaceDetectorYN.create("onnx", np.fromfile(modelo("yunet.onnx"), np.uint8), np.array([], np.uint8), (270, 480), .6)
    cajas, M, antes, mueve, veces, lum = [], [], None, np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), None
    while True:
        ok, im = V.read()
        if not ok:
            break
        a = pasa(cv2.dnn.blobFromImage(im, 1 / 127.5, (512, 896), (127.5, 127.5, 127.5), swapRB=True))
        m = cv2.resize(principal((np.clip(a[0, 0], 0, 1) * 255).astype(np.uint8)), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32)
        if antes is not None:  # donde la imagen no se mueve, el recorte tampoco: sin esto, el portátil y la silla parpadean
            mueve = np.maximum(mueve * .7, np.clip((cv2.dilate(np.abs(g - lum), np.ones((9, 9))) - 2) / 6, 0, 1))
            veces += mueve > .15
            m = antes + (m - antes) * np.clip(mueve, .04, 1)
        antes, lum = m, g
        M.append(m.round().astype(np.uint8))
        _, c = busca.detect(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA))
        if c is None:
            cajas.append("")
        else:  # la caja de YuNet, llevada a la que da macOS (medido en 246 fotogramas): un poco más ancha, más baja y más corta
            x, y, w, h = max(c, key=lambda q: q[2])[:4]
            cx, cy, w, h = x + w / 2 - .004 * 270, y + h / 2 + .072 * h, w * 1.07, h * .832
            cajas.append(f"{(cx - w / 2) / 270:.5f} {(cy - h / 2) / 480:.5f} {(cx + w / 2) / 270:.5f} {(cy + h / 2) / 480:.5f}")
    if not M:
        raise SystemExit(f"{video}: no se deja leer")
    M = np.stack(M)
    if len(M) > 8:  # lo que está quieto el plano entero lleva un solo valor de principio a fin
        k = cv2.GaussianBlur((veces < .08 * len(M)).astype(np.float32), (0, 0), 3)[None]
        fijo = np.median(M[:: max(1, len(M) // 25)], 0).astype(np.float32)[None]
        for i in range(0, len(M), 30):
            M[i:i + 30] = (M[i:i + 30] * (1 - k) + fijo * k).round().astype(np.uint8)
    M.tofile(gris)
    Path(cara).write_text("\n".join(cajas) + "\n")
    return len(M)


if __name__ == "__main__":
    saca(*sys.argv[1:4])
