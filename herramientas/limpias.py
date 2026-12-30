"""limpias.py [CUANTAS]: de las canciones que el editor ha dado por buenas, las que no llevan golpes sordos, chasquidos ni roces, que bajitas y debajo de la voz suenan a «un micrófono que toca contra una tela» (el autor, 27-12-2026, 112 y 116).
`golpe`: cuánto sube de repente todo lo que NO es nota (dB, percentil 98 contra la mediana); `sin nota`: cuánto de la canción es eso. Cuanto más bajo todo, más limpia."""
import json
import subprocess
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import stft

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "motor"))
import audio  # noqa: E402

SR = 11025


def mide(a):
    q, de = a
    try:
        f, de, n = audio.elige(q, 58, de)
    except SystemExit:
        return None
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-t", "50", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
    x /= np.sqrt((x ** 2).mean()) + 1e-9
    F, T, Z = stft(x, SR, nperseg=1024, noverlap=640)
    S = abs(Z).astype(np.float32)
    H, P = median_filter(S, (1, 25)), median_filter(S, (25, 1))
    E = S ** 2 * P ** 2 / (H ** 2 + P ** 2 + 1e-12)
    b = (F > 60) & (F < 5000)
    p = E[b].sum(0)
    g = 10 * np.log10(p + 1e-9)
    return q, de, n, 10 * np.log10(p.sum() / (S[b] ** 2).sum()), float(np.percentile(g, 98) - np.median(g)), float(np.percentile(g, 98))


if __name__ == "__main__":
    import ajustes
    C, _ = ajustes.canciones()
    U = Counter(str(s if isinstance(s, str) else s[0]) for v in json.loads((CASA / "canciones.json").read_text()).values() for s in v.values())
    with Pool(6) as p:
        R = [r for r in p.imap_unordered(mide, [(Path(c["mp3"]).stem, None) for c in C], chunksize=2) if r]
    R.sort(key=lambda r: r[5])
    print(f"{len(R)} canciones. pico sin nota · golpe · sin nota · usos · desde")
    for q, de, n, s, g, m in R[:int(sys.argv[1]) if len(sys.argv) > 1 else 30]:
        print(f"{m:6.1f} {g:5.1f} {s:6.1f}  {U[q]}  {de:5.1f}  {q[:62]}")
