"""El sonido: la voz delante, una sola canción debajo y casi nada más: solo lo que de verdad se toca en la escena y un grave blando en el giro.

En el guion, una escena puede llevar `suena=[(sonido, cuándo), …]`, y si hace falta otro nivel, `(sonido, cuándo, dB respecto a la voz)`. `cuándo`: una palabra que se dice en ese plano, o los segundos desde que empieza.
`("silencio", cuándo, .6)` corta la canción esos segundos antes de ese momento: antes del giro o tras el gancho, de 1 a 3 por vídeo.
Los niveles, la voz y el cierre a −14 LUFS son los del otro motor (el corte), que se importa y no se toca.
"""
import functools
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import rutas  # noqa: E402

KIT = rutas.BOLI_MOTOR
if str(KIT) not in sys.path:
    sys.path.append(str(KIT))  # al final: si un nombre coincide, manda el nuestro
import paleta as P  # noqa: E402
import sonido as X  # noqa: E402

TMP = Path(__file__).resolve().parent.parent / "salida"

SR = X.SR


# Lo que puede sonar. Medido en los vídeos de la referencia: cortar no suena, que salga una letra no suena. Suena lo que se TOCA en la escena, y un grave blando en el giro.
# De 2 a 4 sonidos por minuto, nunca más de 6. nombre: (cómo se hace, nivel de partida en dB respecto a la voz, ¿se mide por los graves?)
CAJA = {
    "madera": (lambda s: P.madera(s), -15, False), "peso": (lambda s: P.madera(s, peso=1.), -13, False), "clic": (lambda s: P.pulsador(s), -14, False),
    "papel": (lambda s: P.papel(s), -20, False), "papel-posa": (lambda s: P.papel_posa(s), -20, False),
    "ficha": (lambda s: P.moneda(s, botes=0), -18, False), "moneda": (lambda s: P.moneda(s, botes=4), -18, False), "fichas": (lambda s: puñado(60, .9, s), -18, False), "montaña": (lambda s: puñado(200, 1.6, s), -16, False),
    "cristal": (lambda s: P.cristal(s), -20, False), "gota": (lambda s: P.gota(s), -18, False), "agua": (lambda s: P.agua_honda(), -8, True), "vertido": (lambda s: P.vertido(1.2, s), -20, False),
    "campana": (lambda s: campana(), -17, False), "prende": (lambda s: P.soplo(.9, .12, 60, 1800, 4), -15, False), "soplo": (lambda s: P.soplo(1.1, .28), -12, False),
    "caida": (lambda s: P.bajo(.7, 58, 48, .15), -4, True), "giro": (lambda s: P.bajo(1.2, 62, 45, .25), -4, True), "cierre": (lambda s: P.bajo(1.6, 62, 42, .30), -3, True),
}


def puñado(n, dura, semilla=1):
    """Muchas fichas que caen: casi todas al principio y las últimas sueltas."""
    r, y = np.random.default_rng(semilla), np.zeros(int((dura + .5) * SR))
    for k in range(n):
        x, _ = P.moneda(int(r.integers(1, 40)), botes=0)
        i = int(min(r.exponential(dura * .33), dura) * SR)
        x = x[:len(y) - i] * r.uniform(.2, 1) ** 1.6
        y[i:i + len(x)] += x
    y = np.tanh(1.3 * y / np.abs(y).max())
    return y / np.abs(y).max(), .03


def campana(f=2090, dura=1.8):
    t = np.arange(int(dura * SR)) / SR
    y = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (.42 / k ** .7)) for k, g in ((1, 1), (1.004, .8), (2.41, .45), (3.9, .22)))
    return y / np.abs(y).max() * np.clip(t / .001, 0, 1), .002


@functools.lru_cache(200)
def onda(nombre, semilla):
    if nombre not in CAJA:
        raise SystemExit(f"no hay sonido «{nombre}». Hay: {', '.join(CAJA)}, silencio")
    return CAJA[nombre][0](semilla)


def sucesos(v, h):
    """Lo que suena en la versión del hook `h`: [(segundo dentro de ese fichero, nombre, nivel, semilla)] y los silencios de la canción [(desde, hasta)]."""
    o, calla, corre = [], [], v.dura_hook(h) - v.empalme
    for t in (f"hook{h}", "cuerpo"):
        T = v.tramos[t]
        for p in T.planos:
            for k, q in enumerate(p.k.get("suena", ())):
                nombre, cuando, nivel = (*q, None)[:3]
                s = cuando
                if isinstance(cuando, str):
                    b = [w["t"] for w in T.palabras if p.ini - .1 <= w["t"] < p.fin and limpia(w["p"]) == limpia(cuando)]
                    if not b:
                        raise SystemExit(f"{t}: «{cuando}» no se dice en el plano de {p.ini:.2f} s (para que suene «{nombre}»)")
                    s = b[0]
                else:
                    s += p.ini
                s += corre if t == "cuerpo" else 0
                if nombre == "silencio":  # la canción se corta en seco esos segundos ANTES de ese momento
                    calla.append((s - (nivel or .6), s))
                else:
                    o.append((s, nombre, CAJA[nombre][1] if nivel is None else nivel, k + int(p.ini * 7) % 50 + 1))
    return o, calla


limpia = lambda p: p.strip().strip(".,¿?¡!:;…\"«»").lower()


@functools.lru_cache(20)
def elige(quien, dura, de=None):
    """Una canción de las que el editor ha dado por buenas, por su nombre o su fichero, y el segundo en que entra: `de`, el que él eligió de oído o donde pega."""
    import ajustes
    import musica
    c, por = musica.busca(quien, ajustes.canciones()[0]), ""
    if de is None:
        de, por = musica.entrada(c, dura, ())
    if de is None or c["dur"] < de + dura:
        raise SystemExit(f"«{quien}» no vale para {dura:.0f} s: {por or 'se acaba antes'}")
    return c["mp3"], de, c["nombre"]


CANCION = -34.4  # LUFS, ella sola, dentro del vídeo ya cerrado. Norma del autor del 26-12-2026 (-35,8) y un 10 % más al oído (+1,4 dB) desde el 27-12: «está muy bajo en todos»


def cancion(f, de, n, calla=()):
    """La canción en estéreo desde su segundo `de`. No se agacha con la voz: se corta en seco en los silencios marcados y se apaga en los dos últimos segundos."""
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{de}", "-i", str(f), "-vn", "-ac", "2", "-ar", str(SR), "-t", f"{n / SR}", "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, np.float32).astype(float).reshape(-1, 2)[:n]
    x = np.r_[x, np.zeros((n - len(x), 2))]
    if n > 99:  # sin los graves: tan baja y debajo de la voz, un bombo o la madera de un piano se oyen como un micrófono que roza una tela (el autor, 27-12-2026, 112 y 116)
        from scipy.signal import butter, sosfiltfilt
        x = sosfiltfilt(butter(2, 110, "high", fs=SR, output="sos"), x, axis=0)
    t = np.arange(n) / SR
    g = np.clip(t / .03, 0, 1) * np.clip((n / SR - t) / 2, 0, 1)
    for a, b in calla:
        g *= 1 - np.clip((t - a) / .04, 0, 1) * np.clip((b - t) / .02 + 1, 0, 1)
    return x * g[:, None]


def lufs_de(x):
    f = Path(tempfile.mkstemp(suffix=".wav", dir=TMP)[1])
    X.guarda(x, f)
    try:
        return X.nivel_lufs(f)
    finally:
        f.unlink()


def reparto(nombre):
    """`canciones.json`: las de cada vídeo de la tanda, para que ninguna suene más de dos veces ni se repita dentro de una idea. Manda sobre lo que diga el guion."""
    import json
    f = TMP.parent / "canciones.json"
    return {int(h): m for h, m in (json.loads(f.read_text()).get(nombre, {}) if f.exists() else {}).items()}


def sin_roces(voz, corta=80):
    """La voz sin lo que hay por debajo de 80 Hz: ahí no hay voz, solo los golpes sordos del micrófono de solapa al rozar la camisa (el autor los oyó en el 112 y el 116: «como cuando un micrófono toca contra una tela»)."""
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(4, corta, "high", fs=SR, output="sos"), voz, axis=0)


def mezcla(v, h, sal, lufs=-14.0, R=None, voces=(), fotogramas=None):
    """El sonido de una versión entera (su hook y el cuerpo) en `sal`. Al multiplicar, `R` es su receta, `voces` las pausas que pierde y `fotogramas` lo que dura: la voz y los sonidos se aceleran con la imagen y la canción entra después, a su velocidad."""
    dura = v.dura_hook(h) + v.total - v.empalme
    n = int(round(dura * SR))
    voz = X.lee(v.carpeta(h) / "audio/corte.wav")[:n]
    voz = sin_roces(voz)
    voz = np.r_[voz, np.zeros(n - len(voz))]
    voz = voz / np.percentile([X.rms(voz[i:i + 2400]) for i in range(0, n - 2400, 2400)], 70) * X.db(X.VOZ)
    c, fuerza = int(v.dura_hook(h) * SR), lambda x: np.percentile([X.rms(x[i:i + 2400]) for i in range(0, len(x) - 2400, 2400)], 70)
    if h > 1:  # el arranque es otra toma: si su voz se queda corta, se sube (5 dB como mucho)
        falta = 20 * np.log10(fuerza(voz[c:]) / fuerza(voz[:c]))
        if falta > 1.5:
            voz[:c] *= X.db(min(falta, 5))
    y = np.zeros((n, 2))
    o, calla = sucesos(v, h)
    for s, nombre, nivel, semilla in o:
        P.pon(y, onda(nombre, semilla), s, nivel, X.VOZ, CAJA[nombre][2])
    print(f"   {len(o)} sonidos, {len(o) / dura * 60:.1f} por minuto" + ("   <-- MUCHOS" if len(o) / dura * 60 > 7 else ""))
    if R:
        import multiplica
        n = fotogramas * SR // multiplica.FPS
        z, reloj = multiplica.acelera(np.c_[voz, y], R, voces, n), multiplica.reloj(R, voces)
        voz, y, dura, calla = z[:, 0], z[:, 1:].copy(), n / SR, [(reloj(a), reloj(b)) for a, b in calla]
    m = reparto(v.nombre).get(h, getattr(v, "musica", {}).get(h))  # {hook: "canción"} o {hook: ("canción", segundo en que entra)}; sin ella, esa versión va sin canción
    if m:
        quien, de = m if isinstance(m, (tuple, list)) else (m, None)
        f, de, nombre = elige(quien, round(dura, 2), de)
        c = cancion(f, de, n, calla)
        c *= X.db(CANCION - lufs_de(c) - (lufs - lufs_de(voz[:, None] + y)))
        print(f"   {nombre}, desde {de:.1f} s")
        y += c
    X.cierra(voz[:, None] + y, Path(sal), lufs)
    return X.nivel_lufs(sal)
