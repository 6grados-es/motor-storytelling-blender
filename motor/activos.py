"""Baja una vez, y guarda para siempre, objetos, texturas y luces de Poly Haven (CC0: libres para uso comercial, sin cuenta ni cuota).

  python activos.py modelo wooden_bucket_01 brass_pot_01 …
  python activos.py textura dark_wood plaster_grey_04 …
  python activos.py luz studio_small_09 …
  python activos.py sitio ballroom …

Una vez bajado, el motor no vuelve a necesitar internet.
"""
import concurrent.futures as cf
import json
import sys
import urllib.request
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent / "activos"
UA = {"User-Agent": "motor-maquetas/1.0"}


def pide(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()


def guarda(u, f):
    if f.exists() and f.stat().st_size:
        return
    f.parent.mkdir(parents=True, exist_ok=True)
    t = f.with_name(f".{f.name}.tmp")
    t.write_bytes(pide(u))
    t.replace(f)


def modelo(n, res="1k"):
    d = CASA / "modelos" / n
    q = json.loads(pide(f"https://api.polyhaven.com/files/{n}"))["gltf"][res]["gltf"]
    guarda(q["url"], d / f"{n}.gltf")
    for k, v in q["include"].items():
        guarda(v["url"], d / k)
    return d


def textura(n, res="2k"):
    d = CASA / "texturas" / n
    q = json.loads(pide(f"https://api.polyhaven.com/files/{n}"))
    for k, s in (("Diffuse", "color"), ("nor_gl", "normal"), ("Rough", "rugoso"), ("Displacement", "altura")):
        if k in q and res in q[k] and "jpg" in q[k][res]:
            guarda(q[k][res]["jpg"]["url"], d / f"{s}.jpg")
    return d


def luz(n, res="1k"):
    q = json.loads(pide(f"https://api.polyhaven.com/files/{n}"))["hdri"][res]["hdr"]
    guarda(q["url"], CASA / "luces" / f"{n}.hdr")
    return n


def sitio(n, res="1k"):
    """Un sitio real para meterse dentro (motor/sitios.py): la foto de 360 grados y su luz."""
    q = json.loads(pide(f"https://api.polyhaven.com/files/{n}"))
    guarda(q["hdri"][res]["hdr"]["url"], CASA / "sitios" / f"{n}.hdr")
    guarda(q["tonemapped"]["url"], CASA / "sitios" / f"{n}.jpg")
    return n


if __name__ == "__main__":
    if sys.argv[1] == "lista":  # python activos.py lista activos.txt: baja de esa lista solo lo que falte
        hay = lambda t, n: (CASA / {"luz": f"luces/{n}.hdr", "modelo": f"modelos/{n}/{n}.gltf", "textura": f"texturas/{n}/color.jpg", "sitio": f"sitios/{n}.jpg"}[t]).exists()
        import subprocess
        for t, *q in [l.split() for l in Path(sys.argv[2]).read_text().splitlines() if l and l[0] != "#"]:
            if q := [n for n in q if not hay(t, n)]:
                subprocess.run([sys.executable, "-B", __file__, t, *q], check=True)
        sys.exit()
    f = {"modelo": modelo, "textura": textura, "luz": luz, "sitio": sitio}[sys.argv[1]]
    with cf.ThreadPoolExecutor(6) as p:
        for n, r in zip(sys.argv[2:], [p.submit(f, n) for n in sys.argv[2:]]):
            try:
                r.result(); print("bien", n)
            except Exception as e:
                print("MAL ", n, type(e).__name__, e)
