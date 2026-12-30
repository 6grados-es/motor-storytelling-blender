"""El guion de un vídeo: qué se ve en cada momento, clavado a la palabra.

    V = Video(__file__, arregla)                 los planos, la voz y las palabras del corte (cortes/VIDEO, solo se lee)
    en = V.en                                    en("piscina"), en("Haiku", 3): el segundo en que se dice
    V.hook(1, [P(0, …), E("sobre", "para", …)])      el arranque de cada hook (1 a 5)
    V.cuerpo([E("cuatro", 0), P("Sonnet"), …])      lo demás. Cada plano dura hasta que empieza el siguiente

Un plano empieza donde se dice su palabra: "Sonnet" es la PRÓXIMA vez que se dice después de que empiece el plano de antes; "lo consigue", la próxima vez que se dicen seguidas. 0 es el principio del tramo; otro número, ese segundo.

P es la persona y E una escena de maqueta: su nombre es el de la función que la construye en `escenas.py`.
"""
import ast
import importlib.util
import json
import sys
from pathlib import Path

import rutas

CASA = Path(__file__).resolve().parent.parent
CORTES = rutas.CORTES
FPS = 30
RESTO = .27  # segundos: un trozo de toma más corto que esto es un resto
limpia = lambda p: p.strip().strip(".,¿?¡!:;…\"«»").lower()


class Plano:
    clase = "?"

    def __init__(self, ini, **k):
        self.ini, self.k, self.fin = ini, k, None

    dura = property(lambda s: s.fin - s.ini)
    n = property(lambda s: round(s.fin * FPS) - round(s.ini * FPS))


class P(Plano):
    """La persona. `zoom`: 1 es el encuadre de la casa, 1.12 más cerca. `empuje`: cuánto se acerca a lo largo del plano. `oscuro`: 0 el fondo como es, 1 negro. `abre`: si el primer fotograma del vídeo sale feo (una mano delante, los ojos cerrados), cuántos fotogramas más allá empieza."""
    clase = "persona"

    def __init__(self, ini, **k):
        super().__init__(ini, **k)


class E(Plano):
    """Una escena de maqueta. `usa`: el nombre de otra escena ya rodada, para volver a ella. `funcion`: si no se llama como la escena."""
    clase = "escena"

    def __init__(self, nombre, ini, **k):
        super().__init__(ini, **k)
        self.nombre, self.funcion = nombre, k.get("funcion", nombre)


class Tramo:
    """Un trozo de vídeo seguido (un hook o el cuerpo): sus planos, sus palabras y de qué carpeta del corte sale."""

    def __init__(self, nombre, d, ini, fin, planos, palabras):
        self.nombre, self.d, self.ini, self.fin, self.planos, self.palabras = nombre, d, ini, fin, planos, palabras
        self.busca()
        q = [x.ini for x in planos]
        if q != sorted(q) or abs(q[0] - ini) > .5 / FPS:
            raise SystemExit(f"{nombre}: los planos no van en orden o el primero no empieza en {ini:.2f} s: {[round(x, 2) for x in q]}")
        for a, b in zip(planos, planos[1:] + [None]):
            a.fin = b.ini if b else fin
            a.donde = nombre
            if a.clase == "escena":
                a.palabras = [(w["p"], round(w["t"] - a.ini, 3)) for w in palabras if a.ini - .35 <= w["t"] < a.fin]
        self.limpia_cortes()

    def limpia_cortes(self):
        """Los cortes del bruto y los del guion, en paz. Si la persona entra y su toma cambia unos fotogramas después (o cambia justo antes de irse), ese resto se ve como un parpadeo: la escena de al lado se queda hasta el cambio.
        Y un cambio de toma en medio de un plano de la persona se tapa cerrando o abriendo el encuadre (`p.saltos`, lo pinta `monta`)."""
        T = [q["t"] / FPS for q in json.loads((self.d / "tramos.json").read_text()) if q["n"]]
        L = self.planos
        for k, p in enumerate(L):
            p.rodado = p.ini, p.fin  # lo que dura para el rodaje no cambia: esos fotogramas de más los estira `monta`
        for k, p in enumerate(L):
            if p.clase != "persona":
                continue
            a = [c for c in T if p.ini + .5 / FPS < c < p.ini + RESTO]
            if a and k and p.fin - a[-1] > .3:
                p.ini = L[k - 1].fin = a[-1]
            z = [c for c in T if p.fin - RESTO < c < p.fin - .5 / FPS]
            if z and k + 1 < len(L) and L[k + 1].clase == "escena" and z[0] - p.ini > .3:
                p.fin = L[k + 1].ini = z[0]
            p.saltos = [c for c in T if p.ini + .5 / FPS < c < p.fin - .5 / FPS]

    def busca(self):
        """De la palabra al segundo, siempre hacia delante."""
        ya, W = self.ini, [limpia(w["p"]) for w in self.palabras]
        for k, p in enumerate(self.planos):
            if isinstance(p.ini, str):
                b = [limpia(q) for q in p.ini.split()]
                s = [self.palabras[i]["t"] for i in range(len(W)) if W[i:i + len(b)] == b and (self.palabras[i]["t"] > ya + .02 or not k)]
                if not s:
                    raise SystemExit(f"{self.nombre}: «{p.ini}» no se dice después de {ya:.2f} s. Lo que viene: {' '.join(w['p'] for w in self.palabras if w['t'] > ya)[:90]}")
                p.ini = s[0]
            elif not p.ini:
                p.ini = self.ini
            if not k and p.ini - self.ini < .2:
                p.ini = self.ini
            ya = p.ini

    dura = property(lambda s: s.fin - s.ini)


class Video:
    def __init__(self, fichero, arregla=None, corte=None, cola=.35):
        self.dir = Path(fichero).resolve().parent
        self.nombre = self.dir.name
        self.corte = CORTES / (corte or self.nombre)
        self.arregla = arregla or (lambda ws, h: ws)
        self.tramos, self.letra, self._w = {}, {}, {}
        self.escenas_py = self.dir / "escenas.py"
        T = json.loads((self.corte / "tramos.json").read_text())
        self.total = (T[-1]["t"] + T[-1]["n"]) / FPS + cola  # `cola`: lo que aguanta el último plano cuando ya ha callado, para que la última palabra se lea
        o = json.loads((self.corte / "origen.json").read_text())
        self.empalme = T[o.get("tomas_hook", 1)]["t"] / FPS  # donde acaba el hook 1

    def carpeta(self, h=1):
        return self.corte if h == 1 else self.corte.with_name(f"{self.corte.name}-h{h}")

    def palabras(self, h=1):
        if h not in self._w:
            self._w[h] = self.arregla(json.loads((self.carpeta(h) / "palabras.json").read_text()), h)
        return self._w[h]

    def hk(self, h):
        def en(palabra, vez=1, fin=False):
            q = [w for w in self.palabras(h) if limpia(w["p"]) == limpia(palabra)]
            if len(q) < vez:
                raise SystemExit(f"{self.nombre}, hook {h}: «{palabra}» no se dice {vez} vez/veces")
            return q[vez - 1]["f" if fin else "t"]
        return en

    en = property(lambda s: s.hk(1))
    hooks = property(lambda s: sorted(int(t[4:]) for t in s.tramos if t.startswith("hook")))  # los que lleva: de uno a cinco
    primera = 1  # la versión que se enseña antes que las demás. `V.primera = 3` si la que ya funcionó publicada es la C
    callada = 3  # la que va sin canción

    def dura_hook(self, h):
        return self.empalme if h == 1 else json.loads((self.carpeta(h) / "hook.json").read_text())["empieza"] / FPS

    def hook(self, h, planos, titulo=None):
        """`titulo`: la primera frase, entera y grande desde el primer fotograma: un texto marcado como el de `letra`, o un dict con `letra` y sus ajustes (tam, pos…). Mientras está, los planos no escriben."""
        if planos[0].clase != "escena" and not getattr(self, "cara_primero", False):  # regla del autor del 27-12-2026
            raise SystemExit(f"hook {h}: empieza con la persona. Todo arranque abre en el segundo 0 con la escena más sorprendente del vídeo, con el título encima, y la cara sale después")
        f = self.dura_hook(h)
        self.tramos[f"hook{h}"] = Tramo(f"hook{h}", self.carpeta(h), 0, f, planos, [w for w in self.palabras(h) if h == 1 and w["t"] < f - .1 or h > 1])
        self.tramos[f"hook{h}"].titulo = dict(letra=titulo) if isinstance(titulo, str) else titulo

    def cuerpo(self, planos):
        self.tramos["cuerpo"] = Tramo("cuerpo", self.corte, self.empalme, self.total, planos, [w for w in self.palabras() if w["t"] >= self.empalme - .15])

    @property
    def lista(self):
        """Las escenas que hay que rodar, sin las que repiten otra. `largo`: lo que hay que rodar de cada una, que es su uso más largo."""
        ps = [p for t in self.tramos.values() for p in t.planos if p.clase == "escena"]
        for p in ps:
            p.largo = max(q.rodado[1] - q.rodado[0] + q.k.get("desde", 0) for q in ps if q is p or q.k.get("usa") == p.nombre)
        return [p for t in sorted(self.tramos.values(), key=lambda t: t.nombre != "hook1" and (t.nombre != "cuerpo") + 1) for p in t.planos if p.clase == "escena" and "usa" not in p.k]

    def escena(self, n):
        q = [e for e in self.lista if e.nombre == n]
        if not q:
            raise SystemExit(f"no hay escena «{n}». Hay: {', '.join(e.nombre for e in self.lista)}")
        return q[0]

    def fuente(self, funcion):
        """El código de una escena y de todo lo suelto de `escenas.py` que no es una escena: si cambia, se vuelve a rodar."""
        fs = {e.funcion for e in self.lista} | set(getattr(self, "sobran", ()))  # `V.sobran`: escenas de `escenas.py` ya rodadas que no están en la lista (se usan con `usa=`, o se quedaron fuera). Sin apuntarlas, cambiaría la huella de todas
        x = self.escenas_py.read_text()
        if f"def {funcion}(" not in x:  # la escena viene importada de `piezas`: se mira allí
            x = next((t for t in (p.read_text() for p in sorted((CASA / "piezas").glob("*.py"))) if f"\ndef {funcion}(c)" in t), x)
        return "\n".join(ast.get_source_segment(x, n) or "" for n in ast.parse(x).body if not isinstance(n, ast.FunctionDef) or n.name == funcion or n.name not in fs)


def carga(n):
    f = CASA / "videos" / n / "guion.py"
    if not f.exists():
        raise SystemExit(f"no hay guion: {f}")
    if str(Path(__file__).parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).parent))
    s = importlib.util.spec_from_file_location("guion_" + n.replace("-", "_"), f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.V
