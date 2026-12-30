"""Las cinco recetas para que las versiones de un vídeo no se parezcan entre sí, y las cuentas de las canciones. Con un solo gancho sale una sola versión, la A, sin espejo ni cambios."""
import json
import re
import subprocess
import unicodedata

import ajustes

RECETAS = {
    1: {"espejo": False, "sat": 1.00, "vel": 1.00, "salta": 0, "zoom": 0.00, "descentrado": False},
    2: {"espejo": True,  "sat": 1.08, "vel": 1.10, "salta": 1, "zoom": 0.00, "descentrado": False},
    3: {"espejo": False, "sat": 1.16, "vel": 1.05, "salta": 2, "zoom": 0.06, "descentrado": False},
    4: {"espejo": True,  "sat": 0.92, "vel": 1.12, "salta": 0, "zoom": 0.06, "descentrado": False},
    5: {"espejo": True,  "sat": 1.24, "vel": 1.08, "salta": 2, "zoom": 0.03, "descentrado": True},
}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


titulo_base = lambda s: norm(re.sub(r"\(.*?\)|\[.*?\]", "", s.split(" - ")[0]))
receta_de = lambda n, i: (n - 1 + i) % 5 + 1
familia = lambda genero: genero or "otros"
biblioteca = lambda: ajustes.canciones()[0]


def favorita(c):
    """La ficha de esa canción si es de las favoritas: sale en una versión de cada vídeo."""
    q = ajustes.ficha().get(str(c.get("id") or ""), {})
    return {"entradas": q.get("entra") or [0.0]} if q.get("favorita") else None


def desde_fuerte(c):
    """El primer segundo en que la canción ya suena fuerte: momentánea a 3 LU de su sonoridad integrada y sostenida 2 s."""
    f = ajustes.CASA / ".desde-musica.json"
    try:
        cache = json.loads(f.read_text())
    except (OSError, ValueError):
        cache = {}
    if c["id"] in cache:
        return cache[c["id"]]
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", c["mp3"], "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    pts = [(float(a), float(b)) for a, b in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", t)]
    I, desde = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]), 0.0
    for k, (ts, m) in enumerate(pts):
        sig = [mm for _, mm in pts[k:k + 20]]
        if m >= I - 3 and sum(sig) / len(sig) >= I - 4:
            desde = max(0.0, round(ts - 0.4, 1))
            break
    cache[c["id"]] = desde
    f.write_text(json.dumps(cache, indent=1))
    return desde
