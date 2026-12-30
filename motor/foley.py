"""Los roces y golpes que no salen de una fórmula sencilla: papel, obturador, tictac y agua por dentro. Todo fabricado aquí, sin ningún sonido grabado ni de nadie.

Se parte de un chisporroteo de granos sueltos (una hoja que cruje son cientos de chasquidos muy cortos) y se esculpe: cuánta energía hay en cada octava y cómo sube y baja cada 20 ms.
`hecho(cual, semilla)` devuelve (x estéreo a 48 kHz con pico 1, el segundo de su golpe más fuerte)."""
import functools

import numpy as np

SR = 48000
OCTAVAS = np.sqrt(np.array([60, 125, 250, 500, 1000, 2000, 4000, 8000]) * np.array([125, 250, 500, 1000, 2000, 4000, 8000, 16000]))
# granos por segundo (0 = ruido continuo), dB por octava, dB cada 20 ms
QUE = {
    "papel": (420, (-25, -24, -20, -11, -3, 0, -1, -8), (-48, -38, -43, -42, -38, -33, -36, -37, -42, -27, -37, -38, -37, -35, -35, -35, -35, -39, -40, -37, -22, -40, -40, -39, -38, -37, -37, -38, -38, -39, -42, -45)),
    "papel-corto": (520, (-18, -16, -12, -6, -1, 0, -2, -9), (-43, -31, -28, -28, -28, -29, -29, -20, -32, -23, -24, -26, -34, -31, -34, -34, -33, -35, -37)),
    "papel-golpe": (480, (-22, -15, -7, -2, 0, -2, -5, -14), (-33, -31, -33, -15, -25, -29, -29, -28, -20, -26, -31, -34)),
    "obturador": (2600, (-37, -32, -30, -19, -7, -2, -1, 0), (-26, -23, -14, -44, -58)),
    "tic": (0, (-46, -37, -34, -3, 0, -5, -12, -8), (-27, -18, -13, -25, -37)),
    "agua": (0, (0, -7, -14, -28, -48, -57, -62, -69), (-28, -31, -21, -26, -26, -19, -21, -20, -23, -21, -17, -16, -20, -18, -16, -12, -13, -14, -14, -13, -13, -11, -9, -13, -7, -8, -14, -12, -9, -9, -7, -11, -11, -9, -8, -4, -6, -6, -8, -8,
                -8, -5, -10, -7, -5, -6, -10, -7, -5, -8, -8, -10, -6, -8, -7, -10, -14, -10, -12, -7, -11, -7, -17, -11, -14, -11, -11, -18, -14, -13, -18, -16, -11, -23, -21, -21, -12, -17, -18, -17, -15, -21, -17, -18, -18, -19, -18, -20, -20, -24, -18, -30, -22, -28, -21, -36, -23)),
}


def _por_octavas(x, db):
    """Deja cada octava con la energía que toca."""
    X, F = np.fft.rfft(x, axis=0), np.fft.rfftfreq(len(x), 1 / SR)
    lado = OCTAVAS[:, None] * np.array([2 ** -.5, 2 ** .5])
    hay = np.array([10 * np.log10((np.abs(X[(F >= a) & (F < b)]) ** 2).sum() + 1e-12) for a, b in lado])
    g = np.interp(np.log2(np.maximum(F, 20)), np.log2(OCTAVAS), np.asarray(db, float) - hay, left=-80, right=float(db[-1] - hay[-1]) - 12)
    g[F < 45] = -120
    return np.fft.irfft(X * 10 ** (g / 20)[:, None], len(x), axis=0)


def _por_momentos(x, db):
    k = int(.02 * SR)
    m = x.mean(1)
    hay = np.array([np.sqrt((m[i * k:(i + 1) * k] ** 2).mean() + 1e-16) for i in range(len(db))])
    g = np.interp(np.arange(len(x)), (np.arange(len(db)) + .5) * k, np.asarray(db, float) - 20 * np.log10(hay))
    return x * 10 ** (g / 20)[:, None]


@functools.lru_cache(64)
def hecho(cual, semilla=0):
    granos, oct_, env = QUE[cual]
    r, n = np.random.default_rng(1000 + semilla), int(len(env) * .02 * SR)
    if granos:
        x = .02 * r.standard_normal((n, 2))
        for _ in range(int(granos * n / SR)):
            m = int(r.uniform(.0004, .005) * SR)
            i, w = int(r.integers(0, max(1, n - m))), r.uniform(.3, .7)
            x[i:i + m] += (r.standard_normal(m) * np.exp(-np.arange(m) / (m / 4)) * r.pareto(2.2))[:, None] * np.array([2 * w, 2 - 2 * w])
    elif cual == "tic":
        t = np.arange(n) / SR
        x = .015 * r.standard_normal((n, 2))
        for a in (.026, .043):  # el escape del reloj son dos golpes casi juntos sobre la caja de madera
            u = np.maximum(0, t - a - r.uniform(0, .002))
            x += (sum(np.sin(2 * np.pi * f * r.uniform(.97, 1.03) * u) * np.exp(-u / q) * v for f, q, v in ((760, .006, 1), (1240, .005, .9), (2650, .003, .5), (5200, .0015, .4), (9100, .001, .5))) * (u > 0))[:, None]
    else:
        x = r.standard_normal((n, 2)) * .5 + r.standard_normal((n, 1))
    for _ in range(3):
        x = _por_momentos(_por_octavas(x, oct_), env)
    b = int(.003 * SR), int((.4 if cual == "agua" else .03) * SR)
    x[:b[0]] *= np.linspace(0, 1, b[0])[:, None]
    x[-b[1]:] *= np.linspace(1, 0, b[1])[:, None]
    x /= np.abs(x).max() + 1e-12
    e = np.convolve((x ** 2).sum(1), np.ones(240) / 240, "same")
    x.setflags(write=False)
    return x, float(e.argmax()) / SR
