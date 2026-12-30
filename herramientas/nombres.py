"""nombres.py VIDEO [HOOK]   Los nombres propios que se dicen y si en ese momento sale su logo. Regla del autor (28-12-2026): cada nombre propio, con su logo, sobre un personaje o suelto.
Mirando a cámara lo da `logo=` en el plano. En una escena se da por bueno si la escena (o las funciones que llama) pone esa marca: lo de verdad se mira en la foto. Sale con error si falta alguno."""
import inspect, json, sys
from pathlib import Path
C = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(C / "motor"))
import guion  # noqa: E402

MARCAS = {k: k for k in json.loads((C / "piezas/datos/logos.json").read_text())} | {"grokbot": "grok", "grokbots": "grok", "metai": "meta", "tesla": "tesla", "spacex": "spacex", "whatsapp": "whatsapp", "gmail": "gmail", "google": "google", "copilot": "copilot", "deepseek": "deepseek", "elevenlabs": "elevenlabs"}
v, hs = guion.carga(sys.argv[1]), [int(x) for x in sys.argv[2:]]
hs, mal = hs or [v.primera], 0
src = (v.dir if hasattr(v, "dir") else C / "videos" / v.nombre) / "escenas.py"
texto = src.read_text()


def cuerpo(fn):
    i = texto.find(f"def {fn}(")
    j = texto.find("\ndef ", i + 5)
    return texto[i:j if j > 0 else None].lower() if i >= 0 else ""


for tr in [f"hook{h}" for h in hs] + ["cuerpo"]:
    t = v.tramos[tr]
    for w in t.palabras:
        m = MARCAS.get(guion.limpia(w["p"]))
        if not m:
            continue
        p = next((q for q in reversed(t.planos) if q.ini <= w["t"] + .05), t.planos[0])
        if p.clase == "persona":
            q = p.k.get("logo")
            bien, donde = bool(q and q[0] == m), "mirando a cámara"
        else:
            fn = getattr(v.escenas[p.k["usa"]], "funcion", p.k["usa"]) if p.k.get("usa") and p.k["usa"] in getattr(v, "escenas", {}) else p.funcion
            c = cuerpo(fn) + "".join(cuerpo(x) for x in ("_sala", "feria") if x + "(" in cuerpo(fn))
            bien, donde = m in c or "candidato(q" in c or m in p.k.get("marcas", ()), "escena " + p.nombre
        mal += not bien
        print(f"{'bien ' if bien else 'FALTA'}  {tr:7} {w['t']:6.2f}  {w['p']:14} {donde}")
HAY = json.loads((C / "piezas/datos/logos.json").read_text())
for m in sorted({MARCAS[q] for q in map(lambda w: guion.limpia(w["p"]), [w for t in v.tramos.values() for w in t.palabras]) if q in MARCAS} - set(HAY)):
    print(f"no hay logo de {m}: herramientas/logo_nuevo.py IMAGEN {m}, con su PNG oficial")
sys.exit(bool(mal))
