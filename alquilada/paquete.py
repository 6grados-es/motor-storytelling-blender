"""Qué ficheros hacen falta para rodar unas escenas fuera de este Mac, y nada más.

Se sigue el código desde cada escena: lo que llama, lo que llama eso, en qué pieza está, y los nombres de texturas, modelos, luces y tipos que aparecen por el camino.
La cara, la voz y el bruto no pueden salir: solo pasa lo que está en `PERMITIDO`, y las imágenes de `piezas/datos` tienen que ser de las que ya se han mirado (`MIRADAS`).
"""
import ast
import hashlib
import re
from functools import lru_cache
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent  # el motor bueno: de aquí solo se lee
LETRAS = Path("/System/Library/Fonts/Supplemental")
PERMITIDO = re.compile(r"motor/(taller|sitios)\.py|piezas/\w+\.py|piezas/datos/[\w-]+\.(npz|npy|json|jpg|png)|tipos/[\w-]+\.(ttf|otf|ttc)|activos/(texturas|modelos)/[\w-]+/[\w./-]+\.(jpg|png|gltf|bin|exr)|activos/(luces|sitios)/\w+\.(hdr|jpg)|videos/[\w-]+/(escenas\.py|siluetas\.json)|sistema/System/Library/Fonts/Supplemental/[\w ]+\.tt[fc]")
MIRADAS = {"laton-carta.jpg", "laton-cera.png", "laton-diapos.jpg", "laton-metro.png", "laton-pelicula.png"}  # miradas una a una el 27-12: dibujos, ninguna cara


class Modulo:
    def __init__(self, f):
        self.f, self.N, self.de, self.todo, self.fijo = f, {}, {}, [], []
        for n in ast.parse(f.read_text()).body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                self.N.setdefault(n.name, []).append(n)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                for q in ast.walk(n):
                    if isinstance(q, ast.Name) and isinstance(q.ctx, ast.Store):
                        self.N.setdefault(q.id, []).append(n)
            elif not isinstance(n, (ast.Import, ast.ImportFrom)):
                self.fijo.append(n)
            self.trae(n) if isinstance(n, (ast.Import, ast.ImportFrom)) else None

    def trae(self, n):
        """Lo que importa, en `de`: nombre de aquí → (módulo, nombre allí o None si es el módulo entero)."""
        if isinstance(n, ast.Import):
            for a in n.names:
                if (m := donde(a.name)):
                    self.de[a.asname or a.name.split(".")[0]] = (m, None)
        else:
            m = donde(n.module or "")
            for a in n.names:
                if n.module == "piezas" and (p := donde(f"piezas.{a.name}")):
                    self.de[a.asname or a.name] = (p, None)
                elif m and a.name == "*":
                    self.todo.append(m)
                elif m:
                    self.de[a.asname or a.name] = (m, a.name)


def donde(nombre):
    """El fichero de un módulo nuestro: `taller`, `sitios` o `piezas.x`."""
    p = CASA / (nombre.replace(".", "/") + ".py") if nombre.startswith("piezas.") else CASA / f"motor/{nombre}.py"
    return p if nombre and p.is_file() else None


@lru_cache(None)
def modulo(f):
    return Modulo(f)


def busca(m, nombre, ya=()):
    """De qué módulo viene un nombre: [(módulo, nombre)]."""
    if m.f in ya:
        return []
    if nombre in m.de:
        f, q = m.de[nombre]
        return [(modulo(f), q)] if q is None else busca(modulo(f), q, (*ya, m.f)) or [(modulo(f), None)]
    if nombre in m.N:
        return [(m, nombre)]
    return next((r for f in reversed(m.todo) if (r := busca(modulo(f), nombre, (*ya, m.f)))), [])


def sigue(f, funcion):
    """Todo el código que se usa para construir una escena. Devuelve (textos, módulos)."""
    cola, ya, textos, mods = [(modulo(f), ""), *((m, k or "") for m, k in busca(modulo(f), funcion))], set(), set(), set()
    if len(cola) == 1:
        raise SystemExit(f"no encuentro la escena «{funcion}» en {f}")
    while cola:
        m, k = cola.pop()
        if (m.f, k) in ya:
            continue
        ya.add((m.f, k))
        if m.f not in mods:  # al cargarse un módulo corre lo suelto y se cargan los que él importa
            mods.add(m.f)
            for g in {*m.todo, *(x for x, _ in m.de.values())}:
                cola.append((modulo(g), ""))
            ns = [*m.fijo, *m.N.get(k, ())]
        else:
            ns = m.N.get(k, ())
        for n in ns:
            for q in ast.walk(n):
                if isinstance(q, (ast.Import, ast.ImportFrom)):  # los que se importan dentro de una función
                    m.trae(q)
            for q in ast.walk(n):
                if isinstance(q, ast.Constant) and isinstance(q.value, str):
                    textos.add(q.value)
                elif isinstance(q, ast.Name):
                    cola += [(x, y or "") for x, y in busca(m, q.id)]
                    if q.id in ("globals", "getattr"):  # se elige por su nombre: por si acaso, el módulo entero
                        cola += [(m, y) for y in m.N]
                elif isinstance(q, ast.Attribute) and isinstance(q.value, ast.Name):
                    for x, y in busca(m, q.value.id):
                        if y is None:
                            cola += busca(x, q.attr)
    return textos, mods


def lista(n, escenas):
    """{ruta allí: fichero de aquí} para esas funciones de `videos/n/escenas.py`."""
    E = CASA / "videos" / n / "escenas.py"
    L, T = {f"videos/{n}/escenas.py": E}, set()
    for e in escenas:
        t, m = sigue(E, e)
        T |= t
        L.update({str(f.relative_to(CASA)): f for f in m if f != E})
    return _con_objetos(L, T)


def lista_de(F, alli, T, mods):
    """Lo mismo para un fichero suelto de piezas, que allí se llama `alli`."""
    return _con_objetos({alli: F, **{str(f.relative_to(CASA)): f for f in mods if f != F}}, T)


def _con_objetos(L, T):
    """Al código, las texturas, los modelos, las luces y las letras que nombra."""
    pon = lambda f: L.__setitem__(str(f.relative_to(CASA)), f)
    for t in T:
        for d in ("texturas", "modelos"):
            if re.fullmatch(r"[\w-]+", t) and (CASA / "activos" / d / t).is_dir():
                [pon(f) for f in (CASA / "activos" / d / t).rglob("*") if f.is_file() and not f.name.startswith(".")]
        if re.fullmatch(r"\w+", t):
            [pon(f) for f in (CASA / f"activos/luces/{t}.hdr", CASA / f"activos/sitios/{t}.hdr", CASA / f"activos/sitios/{t}.jpg") if f.is_file() and f.with_suffix(".hdr").is_file()]
        if re.fullmatch(r"tipos/[\w-]+\.\w+", t) and (CASA / t).is_file():
            pon(CASA / t)
        if re.search(r"\.tt[fc]$", t) and (LETRAS / Path(t).name).is_file() and not t.startswith("tipos/"):
            L["sistema" + str(LETRAS / Path(t).name)] = LETRAS / Path(t).name
    for f in (CASA / "piezas/datos").iterdir():  # se piden por su nombre entero, sin extensión o con un prefijo («laton-» + nombre)
        s = f.stem
        if f.name in T or s in T or any(s == a + b for a in {x for x in T if re.fullmatch(r"\w+-", x)} for b in T if len(b) > 2):
            pon(f)
    for f in (CASA / "videos").glob("*/siluetas.json"):  # las guarda una pieza: videos/OTRO/siluetas.json
        if str(f.relative_to(CASA)) in T:
            pon(f)
    return dict(sorted(L.items()))


def revisa(L):
    """Para todo si algo de la lista no es de una escena. Devuelve los problemas."""
    mal = [f"no está permitido: {k}" for k in L if not PERMITIDO.fullmatch(k) or ".." in k]
    mal += [f"imagen sin mirar: {k}" for k in L if k.startswith("piezas/datos/") and k.endswith(("jpg", "png")) and Path(k).name not in MIRADAS]
    real = {k: f.resolve() for k, f in L.items()}
    mal += [f"apunta fuera: {k} → {f}" for k, f in real.items() if not any(f.is_relative_to(d) for d in (CASA, LETRAS, (CASA / 'videos').resolve(), (CASA / 'activos').resolve()))]
    return mal


def no_van(L):
    """Lo que hay aquí y no se sube: si allí una pieza lo busca, tiene que quejarse y no seguir como si no existiera."""
    return sorted(str(f.relative_to(CASA)) for d in ("activos/texturas", "activos/modelos", "activos/luces", "activos/sitios", "piezas/datos", "tipos") for f in (CASA / d).rglob("*") if f.is_file() and str(f.relative_to(CASA)) not in L)


md5 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
