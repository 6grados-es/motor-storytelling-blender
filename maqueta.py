"""maqueta: la edición con maquetas filmadas. Todo en local: ni cuentas, ni cuotas, ni pagos.   ./maqueta ORDEN …

  instala · comprueba                deja este ordenador listo · dice qué hay y qué falta
  ejemplo VIDEO                      copia a videos/ uno de los diecisiete de ejemplo
  corta VIDEO --bruto X.MOV [--guion g.txt]   del vídeo en bruto al corte, sin fallos: lo oye, elige las tomas buenas, quita trabones y lo revisa (corta -h)
  revisa-corte VIDEO                 vuelve a oír el corte entero y dice qué está mal
  nuevo VIDEO                        abre un vídeo: enseña lo que se dice, con sus segundos, y deja el guion y las escenas empezados
  escenas VIDEO                      las escenas del guion, con su segundo, lo que dura y lo que se dice en cada una
  mira VIDEO ESCENA[,OTRA…] [0 .5 1]  unas fotos rápidas de una o varias escenas (de 0 a 1 dentro de ellas) en una hoja     ANCHO=360 MUESTRAS=24
  foto VIDEO ESCENA 0.6              una foto a tamaño de rodaje
  prueba F.py FUNCION [0 .5 1]       lo mismo que `mira`, para una función suelta `def FUNCION(c)` de cualquier fichero     DURA=2
  rueda VIDEO [ESCENA …]             rueda las escenas enteras (las ya rodadas y sin cambios se quedan)
  figura VIDEO                       mide dónde está lo importante de cada escena rodada (siempre antes de saca)
  saca VIDEO [1 2 …]                 monta persona, escenas, letra y sonido: las versiones de esos hooks (todas) y la copia de revisión, en salida/VIDEO
  juzga VIDEO                        lo compara, medido, con los vídeos de referencia y deja el material para los jueces
"""
import atexit
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CASA = AQUI
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI / "motor"), str(AQUI)]
import equipo  # noqa: E402
import rutas  # noqa: E402

BLENDER = rutas.BLENDER
LIBRE = int(os.environ.get("LIBRE", 35))  # con menos memoria libre que esto (en %), espera
E = os.environ.get
os.environ.setdefault("CYCLES_CONCURRENT_STATES_MAX", "1048576")  # sin esto Blender aparta 7,5 GB para cualquier escena; así 2,5, igual de rápido y con la misma imagen (medido el 27-12)
AHOGO = int(os.environ.get("AHOGO", 20))  # y si rodando baja de esto medio minuto, se corta
ANCHO, MUESTRAS = int(E("ANCHO", 720)), int(E("MUESTRAS", 8))  # con pocas muestras (menos de 20) el rodaje va en modo rápido: `motor/calma.py` le quita después el parpadeo
PACIENCIA = float(E("PACIENCIA", 15))


def libre():
    return equipo.memoria()


class Turno:
    """Un solo Blender a la vez en todo el Mac, y solo si hay memoria. Con `largo` (rodar, montar) deja pasar antes a las pruebas cortas que estén esperando."""

    def __init__(self, largo=False, monta=False, num=0):
        """`monta`: pintar el vídeo usa el procesador y no la gráfica, así que tiene su propio turno y va a la vez que un rodaje."""
        self.largo, self.monta, self.yo, self.num = largo, monta, CASA / f".cola/{os.getpid()}", num

    def antes(self):
        """Montajes con un número de vídeo más bajo que esperan: salen en orden de numeración (el autor, 27-12)."""
        for q in (CASA / ".cola").glob("monta-*"):
            _, n, p = q.name.split("-")
            try:
                equipo.pregunta(int(p))
                if int(n) < self.num:
                    return True
            except OSError:
                q.unlink(missing_ok=True)
        return False

    def delante(self):
        """Las pruebas cortas que esperan y siguen vivas."""
        n = 0
        for q in (CASA / ".cola").glob("[0-9]*"):
            try:
                equipo.pregunta(int(q.name))
                n += 1
            except OSError:
                q.unlink(missing_ok=True)
        return n

    def __enter__(self):
        (CASA / ".cola").mkdir(exist_ok=True)
        t = time.time()
        if self.monta:
            pass
        elif self.largo:
            while self.delante() and time.time() - t < (3 if E("PRISA") else 900):  # con PRISA=1 se turna escena a escena con las pruebas, en vez de dejarlas pasar a todas
                time.sleep(1)
        else:
            self.yo.touch()
        self.f = open(CASA / (".turno-monta" if self.monta else ".turno"), "w")
        prisa = CASA / ".prisa"  # un rodaje con PRISA=1 pide la vez: la siguiente es suya, y entre escena y escena pasa una prueba corta
        if self.largo and not self.monta and E("PRISA"):
            prisa.write_text(str(os.getpid()))
        while True:  # quien lleva una hora en la cola se va
            try:
                if not self.largo and prisa.exists():
                    try:
                        equipo.pregunta(int(prisa.read_text() or 0))
                        raise BlockingIOError
                    except (ProcessLookupError, ValueError):
                        prisa.unlink(missing_ok=True)
                if self.monta and self.antes():
                    raise BlockingIOError
                fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.yo.unlink(missing_ok=True)
                if self.largo and not self.monta and E("PRISA"):
                    prisa.unlink(missing_ok=True)
                break
            except BlockingIOError:
                if time.time() - t > (14400 if self.monta else 3600):
                    self.yo.unlink(missing_ok=True)
                    raise SystemExit("una hora en la cola: lo dejo")
                time.sleep(1)
        n = 0
        while libre() < LIBRE:  # norma del autor: por debajo se espera, sin excepción; y a la hora de espera se deja para otro momento
            if n % 60 == 0:
                print(f"{time.strftime('%H:%M')} espero memoria: {libre()} % libre, hace falta {LIBRE} %", flush=True)
            if n >= 720:
                raise SystemExit(f"una hora sin llegar al {LIBRE} % de memoria libre: lo dejo")
            time.sleep(5)
            n += 1
        if shutil.disk_usage("/").free < 8 * 2**30:  # norma del autor: con menos de 8 GB en el Mac se para
            raise SystemExit("quedan menos de 8 GB en el disco del sistema: lo dejo")
        Turno.ultimo = self

    def __exit__(self, *a):
        self.f.close()


def blender(q, callado=True):
    p = subprocess.Popen([*equipo.suave(15), BLENDER, "-b", "--factory-startup", "-P", str(AQUI / "motor/rodar.py"), "--", json.dumps(q)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    fallo, tz, ult, mem = [], [], [time.time()], [100]

    def perro():  # nada se queda colgado: si Blender lleva PACIENCIA minutos sin decir nada, se corta (el autor, 27-12)
        mal = 0
        while p.poll() is None:
            time.sleep(5)
            m = libre()
            mem[0], mal = min(mem[0], m), mal + 1 if m < AHOGO else 0
            if mal >= 6:  # medio minuto ahogando el Mac: se corta y se dice, no se insiste
                fallo.append(f"cortado: medio minuto con menos del {AHOGO} % de memoria libre\n")
                p.kill()
            if time.time() - ult[0] > PACIENCIA * 60:
                fallo.append(f"cortado: {PACIENCIA} minutos sin avanzar\n")
                p.kill()
    threading.Thread(target=perro, daemon=True).start()
    for l in p.stdout:
        ult[0] = time.time()
        if l.startswith("FOTO"):
            tz.append(float(l.split()[2]))
            if not callado and len(tz) % 30 == 0:
                print(f"   {len(tz)} fotos, {sum(tz) / len(tz):.1f} s cada una", flush=True)
        elif l.startswith("MONTADA"):
            print(l.strip(), flush=True)
        elif fallo or "Traceback" in l or ("Error" in l and "WARNING" not in l) or "en esta escena" in l:
            fallo.append(l)
    p.wait()
    if fallo:
        print("".join(fallo[:40]))
        return 1
    print(f"   {len(tz)} fotos en {sum(tz):.0f} s, memoria libre mínima {mem[0]} %", flush=True)


def video(n):
    import guion
    return guion.carga(n)


def encargo(v, e, **k):
    return dict(fichero=str(v.escenas_py), escena=e.funcion, dura=e.largo, palabras=e.palabras, **k)


def huella(v, e, muestras=None):
    """Cambia si cambia el código de la escena, el taller, las piezas, lo que dura o cuándo se dice cada palabra."""
    h = hashlib.md5()
    for f in [AQUI / "motor/taller.py", *sorted((AQUI / "piezas").glob("*.py"))]:
        h.update(f.read_bytes()) if E("ESTRICTO") else None
    h.update(v.fuente(e.funcion).encode())
    h.update(json.dumps([round(e.largo, 3), e.palabras, ANCHO, muestras or MUESTRAS]).encode())
    return h.hexdigest()


def rodada_con(v, e, m):
    """Con cuántas muestras está rodada (o a medio rodar) la escena de la huella `m`. Lo ya rodado con más muestras de las que se piden vale: pasar al modo rápido no invalida nada. Con menos, se rueda otra vez."""
    ya = m.read_text().split()[0] if m.exists() and m.read_text().strip() else ""
    return next((q for q in sorted({MUESTRAS, 6, 8, 10, 12, 16, 24, 32, 40, 48, 64}) if q >= MUESTRAS and huella(v, e, q) == ya), 0)


def hoja(fs, sal, cols=4):
    from PIL import Image
    im = [Image.open(f) for f in fs]
    w, h = im[0].size
    c = min(cols, len(im))
    o = Image.new("RGB", (w * c, h * -(-len(im) // c)))
    for i, x in enumerate(im):
        o.paste(x, (w * (i % c), h * (i // c)))
    o.save(sal, quality=92)
    print(sal)


def fuera(que, *a, **k):
    """Con una máquina alquilada apuntada en `.maquina` ({"maquina": "root@HOST:PUERTO", "llave": "~/.ssh/llave_rodaje"}), las pruebas se hacen allí. None: no hay, o no contesta, y se hacen aquí."""
    f = CASA / ".maquina"
    if not f.exists():
        return None
    q = json.loads(f.read_text())
    print("La tarjeta alquilada está encendida y quien lleva la tanda la ha puesto para esto: las pruebas van allí, en segundos y sin cola. Está permitido: solo suben el código de las escenas y objetos libres, nunca la cara, la voz ni el bruto. No hay tope de hojas: mira cuanto haga falta, con ANCHO=360 MUESTRAS=16 y más momentos (0 .25 .5 .75 1).", flush=True)
    r = subprocess.run([sys.executable, "-B", str(AQUI / "alquilada/fuera"), "mira", *map(str, a), "--maquina", q["maquina"], "--llave", q["llave"]], env={**os.environ, "MIRA": que, **{x: str(y) for x, y in k.items()}}).returncode
    return None if r == 75 else r


def mira(n, esc, *u):
    if (r := fuera("mira", n, esc, *u)) is not None:
        return r
    v, fs, mal = video(n), [], 0
    u = [float(x) for x in u] or [0, .5, 1]
    with Turno():
        for q in esc.split(","):
            e = v.escena(q)
            f = sorted({min(round(e.largo * 30) - 1, round(x * (round(e.largo * 30) - 1))) for x in u})
            d = AQUI / "rodaje" / n / "_mira" / q
            print(q, end=": ", flush=True)
            if blender(encargo(v, e, ancho=int(E("ANCHO", 360)), muestras=int(E("MUESTRAS", 24)), fotogramas=f, sal=str(d), otra=True)):
                mal = 1
                continue
            fs += [d / f"{x:04d}.png" for x in f]
    if fs:
        hoja(fs, AQUI / "rodaje" / n / "_mira" / f"{esc.split(',')[0]}.jpg", cols=6 if "," in esc else 4)
    return mal


def prueba(fichero, fn, *u):
    """Una pieza o una escena suelta, sin vídeo. La hoja queda junto al fichero, en _pruebas/."""
    if (r := fuera("prueba", Path(fichero).resolve(), fn, *(u or ["0"]))) is not None:
        return r
    F, dura = Path(fichero).resolve(), float(E("DURA", 2))
    n = round(dura * 30)
    f = sorted({min(n - 1, round(float(x) * (n - 1))) for x in u or [0]})
    d = F.parent / "_pruebas" / f"{F.stem}-{fn}"
    with Turno():
        if blender(dict(fichero=str(F), escena=fn, dura=dura, palabras=[], ancho=int(E("ANCHO", 360)), muestras=int(E("MUESTRAS", 24)), fotogramas=f, sal=str(d), otra=True)):
            return 1
    hoja([d / f"{x:04d}.png" for x in f], d.with_suffix(".jpg"))


def foto(n, esc, u=".5"):
    if (r := fuera("foto", n, esc, u, ANCHO=ANCHO, MUESTRAS=E("MUESTRAS", 32))) is not None:
        return r
    v = video(n)
    e = v.escena(esc)
    f = min(e.n - 1, round(float(u) * (e.n - 1)))
    d = AQUI / "rodaje" / n / "_foto" / esc
    with Turno():
        blender(encargo(v, e, ancho=ANCHO, muestras=int(E("MUESTRAS", 32)), fotogramas=[f], sal=str(d), otra=True))
    print(d / f"{f:04d}.png")


def rueda(n, *es):
    """Con PRISA=4, cuatro escenas seguidas antes de dejar pasar una prueba corta. La limpieza de una escena acaba mientras la gráfica ya rueda la siguiente."""
    v, T, seguidas, limpiando = video(n), None, 0, []

    def acaba(deja=0):
        """Espera a que haya `deja` limpiezas en marcha como mucho. Devuelve si alguna ha fallado."""
        while len(limpiando) > deja:
            q, nom, t, k = limpiando.pop(0)
            if q.wait():
                print("ha fallado la limpieza de", nom, flush=True)
                return 1
            print(f"   {nom}: {time.time() - t:.0f} s en total, {(time.time() - t) / k:.2f} s por foto", flush=True)
        return 0
    for e in v.lista:
        if es and e.nombre not in es:
            continue
        n_fotos = round(e.largo * 30)
        d = AQUI / "rodaje" / n / e.nombre
        m, crudo = d / "huella.txt", d / "_crudo"
        mu = rodada_con(v, e, m)
        if mu and len(list(d.glob("[0-9]*.png"))) >= n_fotos:
            print("ya está", e.nombre)
            continue
        if not mu:
            for x in [*d.glob("*.png"), *crudo.glob("*.png")]:
                x.unlink()
            mu = MUESTRAS
        rapido = mu < 20
        sal = crudo if rapido else d
        sal.mkdir(parents=True, exist_ok=True)
        (crudo / "para").unlink(missing_ok=True)
        m.write_text(huella(v, e, mu))
        print(time.strftime("%H:%M:%S"), "ruedo", e.nombre, n_fotos, "fotos", f"a {mu} muestras", flush=True)
        t, cal, mal = time.time(), None, 0
        falta = lambda: [x for x in range(n_fotos) if not (sal / f"{x:04d}.png").exists() and not (d / f"{x:04d}.png").exists()]
        while falta() and not mal:  # un solo arranque de Blender por escena; si alguien espera una prueba corta, se aparta y vuelve
            if T is None:
                time.sleep(1.5)  # deja pasar a otro que esté esperando
                Turno(True).__enter__()
                T, seguidas = Turno.ultimo, 0
            if True:
                if rapido and cal is None:  # va limpiando en el procesador mientras la gráfica rueda
                    cal = subprocess.Popen([*equipo.suave(15), str(PY), "-B", str(AQUI / "motor/calma.py"), str(crudo), str(d), str(n_fotos)])
                mal = blender(encargo(v, e, ancho=ANCHO, muestras=mu, fotogramas=falta(), sal=str(sal), motas=not rapido, cola=None if E("PRISA") else str(CASA / ".cola")), callado=False)
                if mal and cal:
                    (crudo / "para").touch()
                if mal and cal:
                    cal.wait()
            if not E("PRISA") or mal:
                T = T.__exit__()
        if rapido and cal is None and not mal:  # estaba rodada y a falta de limpiar
            if True:  # no usa la gráfica: no pide turno
                mal = subprocess.run([*equipo.suave(15), str(PY), "-B", str(AQUI / "motor/calma.py"), str(crudo), str(d), str(n_fotos)]).returncode
        seguidas += 1
        if T is not None and seguidas >= int(E("PRISA") or 1):
            T = T.__exit__()
        if mal:
            return 1
        if cal:
            limpiando.append((cal, e.nombre, t, n_fotos))
            if acaba(1):
                return 1
        else:
            print(f"   {e.nombre}: {time.time() - t:.0f} s en total, {(time.time() - t) / n_fotos:.2f} s por foto", flush=True)
    if T is not None:
        T.__exit__()
    return acaba()


def escenas(n):
    v = video(n)
    for e in v.lista:
        print(f"{e.nombre:22} {e.donde:7} {e.ini:6.2f} a {e.fin:6.2f}  {e.dura:5.2f} s  {' '.join(p for p, _ in e.palabras)}")


PY = rutas.PY

GUION = '''"""TITULAR DEL VÍDEO. Mundo: LA MESA, LOS OBJETOS Y EL COLOR VIVO (uno solo para todo el vídeo)."""
from guion import E, P, Video

arregla = lambda ws, h: [dict(w, p={}.get(w["p"], w["p"])) for w in ws]  # lo que la transcripción oye mal: {"IAC.": "IA."}
V = Video(__file__, arregla)
V.material = "papel"  # papel, madera o palacio: de qué se hacen los logos, y el mundo entero del vídeo
V.musica = {}  # vacío: las reparte herramientas/canciones.py. A mano, {hook: "id" o ("id", segundo en que empieza)}; la 3 (C) va sin canción
ARR, ABA = (.5, .25), (.5, .585)  # dónde va la letra: arriba en las escenas, en la garganta sobre la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

%s
V.cuerpo([
    p(0, "")])
'''
ESCENAS = '''"""Las escenas del vídeo. Cada función recibe `c`: c.dura, y c.en("palabra") para clavar un gesto a la voz."""
from taller import *


def ejemplo(c):
    """Qué se ve y qué cuenta."""
    plato("nogal")
    caja("caja", (.04, .03, .02), papel())
    rodada(c, (.02, -.42, .14), (0, 0, .03), 72, 5, empuje=.10, lado=-.02)
'''


def nuevo(n):
    import guion
    d = AQUI / "videos" / n
    d.mkdir(parents=True, exist_ok=True)
    v = guion.Video(d / "guion.py")
    hs = [h for h in range(1, 6) if v.carpeta(h).exists()]
    for h in hs:
        w = [q for q in v.palabras(h) if h > 1 or q["t"] < v.empalme - .1]
        print(f"HOOK {h}  {v.dura_hook(h):.2f} s\n   " + " ".join(f"{q['p']}[{q['t']:.2f}]" for q in w))
    print(f"CUERPO  de {v.empalme:.2f} a {v.total:.2f} s\n   " + " ".join(f"{q['p']}[{q['t']:.2f}]" for q in v.palabras() if q["t"] >= v.empalme - .15))
    for f, x in (("guion.py", GUION % "\n".join(f'V.hook({h}, [\n    e("LA_MAS_SORPRENDENTE", 0, "", titulo=(.5, .27)),\n    p("PALABRA", "")], titulo="LA PRIMERA / FRASE, con lo _*fuerte*_")' for h in hs)), ("escenas.py", ESCENAS)):
        if not (d / f).exists():
            (d / f).write_text(x)
            print("abierto", d / f)


def saca(n, *hs):
    """Pinta las versiones ya multiplicadas (solo las que han cambiado), cediendo el turno entre una y otra, y las cierra."""
    hs = hs or sorted(t[4:] for t in video(n).tramos if t.startswith("hook"))
    num = (json.loads((CASA / "numeros.json").read_text()) if (CASA / "numeros.json").exists() else {}).get(n, 999)
    subprocess.run([str(PY), "-B", str(AQUI / "herramientas/canciones.py"), n])  # le reparte canción si no la tiene. Sin ninguna en canciones/, sale con la voz y los efectos
    (CASA / ".cola").mkdir(exist_ok=True)
    yo = CASA / f".cola/monta-{num}-{os.getpid()}"
    yo.touch()
    atexit.register(lambda: yo.unlink(missing_ok=True))
    for q in [["version", n, h] for h in hs] + [["cierra", n, *hs]]:
        with Turno(True, monta=True, num=int(num)):
            if subprocess.run([*equipo.suave(os.environ.get("CALMA", "15")), str(PY), "-B", str(AQUI / "motor/saca.py"), *q]).returncode:
                return 1


def instala():
    """Deja este ordenador listo. Se puede repetir."""
    return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(AQUI / "instalar.ps1")] if equipo.WIN else ["bash", str(AQUI / "instalar.sh")]).returncode


def comprueba():
    return subprocess.run([sys.executable, "-B", str(AQUI / "comprobar.py")]).returncode


def corta(*q):
    """Del bruto al corte. Con -h, todo lo que admite."""
    return subprocess.run([str(PY), "-B", str(AQUI / "corte/corta.py"), *q]).returncode


def revisa_corte(n):
    return subprocess.run([str(PY), "-B", str(AQUI / "corte/revisa.py"), n]).returncode


def figura(n):
    """Mide dónde está lo importante de cada escena rodada. Va siempre entre `rueda` y `saca`."""
    return subprocess.run([str(PY), "-B", str(AQUI / "herramientas/figura.py"), n]).returncode


def juzga(n, *q):
    """La nota medida del vídeo acabado al lado de los de referencia, y el material para los jueces."""
    return subprocess.run([str(PY), "-B", str(AQUI / "jueces/juzga.py"), n, *q]).returncode


def ejemplo(n):
    """Copia a videos/ uno de los vídeos aprobados, con su guion y sus escenas, para leerlo o para volver a rodarlo."""
    o, d = AQUI / "ejemplos" / n, AQUI / "videos" / n
    if not o.is_dir():
        raise SystemExit(f"no está. Hay: {', '.join(sorted(p.name for p in o.parent.iterdir() if p.is_dir()))}")
    if d.exists():
        raise SystemExit(f"ya existe {d}: no lo toco")
    shutil.copytree(o, d)
    print("copiado a", d)


if __name__ == "__main__":
    f = {"nuevo": nuevo, "saca": saca, "escenas": escenas, "mira": mira, "foto": foto, "prueba": prueba, "rueda": rueda, "instala": instala, "comprueba": comprueba, "ejemplo": ejemplo, "corta": corta, "revisa-corte": revisa_corte, "figura": figura, "juzga": juzga}
    if len(sys.argv) < 2 or sys.argv[1] not in f:
        raise SystemExit(__doc__)
    sys.exit(f[sys.argv[1]](*sys.argv[2:]) or 0)
