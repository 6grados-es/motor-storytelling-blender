"""Grok Bot: la IA que tiene su propio ordenador en la nube y te busca ella a ti. Mundo: un móvil de cuna gigante colgado sobre una mesa de nogal, nubes de algodón con un trabajador de madera y su portátil diminuto en cada una.
Un solo color vivo, el azul cielo: los trabajadores, sus pantallas y los avisos que mandan. Tú eres siempre el mismo: camisa clara y pelo oscuro."""
from guion import E, P, Video

# palabra@segundo del corte: lo que la transcripción oyó mal, y lo que partió o se dejó
BIEN = {0: {"ordenado.@14.80": "ordenador.", "cloud@38.68": "Claude", "chat@39.14": "ChatGPT", "GPT@39.24": None, "informaciones@35.74": "información", "que@36.22": "si", "hace.@36.52": ("hace", "falta."), "puede@44.38": "pueda"},
        2: {"Instagram.@2.90": ("esta", "reunión.")}, 3: {"GrokBot?@0.36": ("Grok", "Bot?")}}


def arregla(ws, h):
    o = []
    for w in ws:
        q = BIEN.get(h if h > 1 else 0, {}).get(f"{w['p']}@{w['t']:.2f}", w["p"])
        if isinstance(q, tuple):  # una palabra oída que eran dos: se reparten su tiempo
            m = round(w["t"] + (w["f"] - w["t"]) * .5, 3)
            o += [dict(w, p=q[0], f=m), dict(w, p=q[1], t=m)]
        elif q:
            o.append(dict(w, p=q))
    return o


V = Video(__file__, arregla)
V.material = "madera"
V.primera, V.callada = 3, 2  # el 3 es el que se hizo viral; el 2 va sin canción
V.mesa = (1.055, .960)  # solo asoma la tapa del portátil, abajo a la derecha: por encima, la pared de ladrillo se desenfoca entera
V.musica = {}  # se reparten solas de canciones/
V.se_lee = ("multitud", "distinta", "teclas", "cuentas", "avisos", "web", "nube", "noche", "pregunta", "escalera", "reunion", "reunion-c", "horas", "final")  # llevan el logo de Grok: al derecho aunque la versión vaya en espejo
ARR, ABA = (.5, .20), (.46, .715)  # arriba en las escenas; sobre la persona, en el pecho, que su cara llena media pantalla
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, "empuje": .015, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("noria", 0, "estás | _*desperdiciando*_ | _*dinero*_", titulo=(.5, .172), pos=(.5, .185), suena=[("fichas", "desperdiciando", -18)]),
    p("en", "en _*IA*_ | ahora hay"),
    e("nube-h1", "una", "una / _herramienta_ | _*mucho mejor*_", usa="nube")], titulo=dict(letra="esta+IA hace / _*presupuestos*_ / sola", hasta=2.92, dicho=False, logos=("chatgpt", "claude"), figura=(0.32, 0.88)))
V.hook(2, [
    e("reunion", 0, "que trabajan | en la / _empresa_", titulo=(.5, .172), pos=(.5, .175)),
    p("mientras", "mientras | estamos en | esta / _*reunión*_")], titulo=dict(letra="¿qué es / _*Grok+Bot?*_", hasta=2.12, dicho=False, logos=("grok", "chatgpt", "claude"), figura=(0.3, 0.92)))
V.hook(3, [
    e("multitud", 0, "¿por qué | _todo_ el / _*mundo*_", titulo=(.5, .172), pos=(.5, .185)),
    p("habla", "_habla_ / de él?")], titulo=dict(letra="dejé+que+un+bot / hiciera+mis / _*presupuestos*_", hasta=1.77, dicho=False, logos=("chatgpt", "claude"), figura=(0.29, 0.9)))

V.quita = [(5.2, 6.6333)]  # fuera la pregunta del cliente («¿y tú qué IA usas?»): del gancho, directo a la respuesta (el autor, 27-12-2026). La voz calla del todo en los dos sitios
V.cuerpo([
    p(0, "_¿y tú_ | _qué IA_ / _usas?_", empuje=.03),
    e("distinta", "Es", "es una IA | _*distinta*_ | a las / _otras_"),
    p("Cambia", "cambia / la _forma_ | en la que te / _relacionas_ | con la _*IA*_ | la creó", zoom=1.10),
    e("cohete", "Elon", "_Elon Musk_ | dueño de / _*Tesla*_ | _*SpaceX*_ | etc", pos=(.36, .20), suena=[("soplo", "SpaceX", -21)]),
    p("Hace", "hace / _cualquier cosa_"),
    e("teclas", "se", "se pueda / hacer | en un / _*ordenador*_", pos=(.5, .82)),
    e("cuentas", "Yo", "yo tengo | una con los / _*presupuestos*_", suena=[("madera", "presupuestos", -18)]),
    e("avisos", "otra", "otra atenta | al _*WhatsApp*_"),
    e("web", 17.66, "y una está | haciendo / _*mejoras*_ | en la / _web_"),
    p("Lo", "lo realmente / _*interesante*_ | es que"),
    e("apagado", "no", "no lo hace | en tu / _*portátil*_", suena=[("clic", "portátil", -15)]),
    p("sino", "sino que | cada / _*Grok*_ | tiene"),
    e("nube", "su", "su / _*propio*_ | _portátil_ | en la / _*nube*_"),
    p("entonces", "entonces | no / _necesita_"),
    e("noche", "que", "que lo tengas / _*encendido*_ | ni nada"),
    p("y él", "y él / te _*busca*_ | a ti"),
    e("pregunta", "cuando", "cuando tiene | _*preguntas*_", pos=(.45, .80)),
    e("movil", "escribiéndote", "_escribiéndote_ | directamente | al / _*móvil*_", pos=(.45, .80), suena=[("campana", "móvil", -20)]),
    p("Es", "es mucho más / _*proactivo*_ | no tienes que"),
    e("escalera", "tú", "tú ir a / _buscarlo_ | sino él | te _*busca*_ / a ti", pos=(.72, .20)),
    p(35.28, "y te pide / _información_ | si es que | le hace _falta_ | además que es | mucho más / _*sencillo*_ | que usar un", zoom=1.10),
    e("enredo", "Claude", "_Claude_ o un | _ChatGPT_ | en su / _versión_"),
    p("de código", "de _código_ | aunque es verdad | que es un poco | menos / _potente_"),
    e("reunion-c", 42.33, "y es que | no hay / _*empresa*_", usa="reunion", pos=(.5, .175)),
    p(43.92, "que no se / le pueda | _ahorrar_"),
    e("horas", "200", "_*200 horas*_ | al _mes_ | solo", pos=(.45, .80)),
    p("automatizando", "_automatizando_"),
    e("final", "tareas", "tareas / _*chiquitas*_ | y / _repetitivas_", pos=(.45, .82))])
