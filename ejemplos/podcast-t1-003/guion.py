"""Cuatro modelos, cuatro personas. Mundo: una mesa de nogal de noche, cuatro muñecos de madera y una piscina llena de fichas (los tokens)."""
from guion import E, P, Video

BIEN = {1: {"ganas": "gastas", "excavador": "excavadora", "un@39.84": "una", "ella,": "IA,"},
        2: {}, 3: {"un@2.64": "una", "excavador.": "excavadora."},
        4: {"Claudia": "Claude", "ella,": "IA,"}, 5: {"token": "tokens", "Cloud": "Claude"}}


def arregla(ws, h):
    """Lo que la transcripción oyó mal. `palabra@segundo` si se repite."""
    q = BIEN.get(h, {})
    return [dict(w, p=q.get(f"{w['p']}@{w['t']:.2f}", q.get(w["p"], w["p"]))) for w in ws]


V = Video(__file__, arregla)
V.material = "madera"
V.cara_primero = True  # NO LO COPIES: es de antes de la norma del segundo 0. Hoy todo arranque abre con una escena
V.mesa = (.855, .972)  # el borde de la mesa en el bruto: por encima, la pared se desenfoca
V.se_lee = ("advisor", "atasco", "calendario", "caras", "chupito", "crecen", "cuatro", "cubo", "escalera", "excavadora", "experto", "fable", "final", "haiku", "mensaje", "montones", "obreros", "opus", "slides", "sonnet", "vaso")  # llevan placas o letra: al multiplicar no se voltean
V.a_igual = True  # no hace falta copiarlo: es de una versión que ya estaba aprobada
V.escrito = {'cuatro': 'una persona / distinta', 'sonnet': 'de la / universidad', 'opus': 'años de / experiencia', 'mensaje': 'una / foto', 'montones': 'multiplica / los tokens', 'chupito': 'un / chupito', 'vaso': 'un / vaso', 'excavadora': 'una / excavadora', 'escalera': 'abajo', 'advisor': 'advisor', 'obreros': 'menos / caros', 'final': 'sobre IA / humana'}  # lo que ya se lee escrito dentro de la escena: no se repite en la letra
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .25), (.5, .585)  # la base de la primera línea: arriba en las escenas, en la garganta cuando sale la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

# Lo que se escribe dentro de la escena, en la mesa (piezas/letrero.py), no se repite aquí; y el nombre que ya se lee en una placa, tampoco.
V.hook(1, [
    p(0, "si usas _Claude_", empuje=.03),
    e("sobre", "Fable", "~contestar~", titulo=(.45, .672, 92), suena=[("caida", .80)]),
    p("estás", "estás / _*cagándola*_", zoom=1.12)], titulo=dict(letra="_Fable_ para / un *mensaje*", hasta=2.18))

V.cuerpo([
    e("cuatro", 0, ""),
    e("haiku", "Haiku", "un _chico_ | de _*15 años*_"),
    p("Sonnet", "_Sonnet_"),
    e("sonnet", "que ya", "", pos=(.80, .45)),
    e("opus", "Opus", "un _trabajador_ con", pos=(.56, .145)),
    p("Y Fable", "_y+Fable_"),
    e("fable", "es un doctor", "es+un / _doctor_ | mega / _*experto*_", pos=(.5, .165)),
    p("Según", "según lo / _*difícil*_ | que sea / la _tarea_ | ~tú le mandas~ | uno / _u otro_", zoom=1.06),
    e("calendario", "Mirar", "tu / _calendario_ | esta / _mañana_ | ~Haiku va~ | _*de+sobra*_", pos=(.5, .19)),
    e("mensaje", "Contestar", "un / _mensaje_ | _*de+sobra*_", pos=(.66, .19)),
    e("slides", "Una investigación", "una / _investigación_ | o unas slides | _bien diseñadas_ | _*Opus*_", pos=(.5, .165), queda=.2),
    p("Y solo sacamos", "solo / _Fable_"),
    e("atasco", "cuando Opus", "no lo / _*consigue*_", pos=(.5, .145)),
    p("Cuando te da", "te da / _*errores*_", zoom=1.14),
    e("experto", "y ahí", "llamas al / _*experto*_"),
    p("Porque", "~Porque mientras~"),
    e("crecen", "más alto", "_*más alto*_ | el _modelo_", pos=(.33, .175)),
    e("montones", "Multiplica", "que+gastas", suena=[("silencio", 0.0, .5)]),
    e("chupito", "Haiku", "", pos=(.73, .24), suena=[("ficha", "chupito")]),
    e("vaso", "Sonnet", "", pos=(.79, .24)),
    e("cubo", "Opus", "un / _*cubo*_", pos=(.25, .24)),
    e("excavadora", "Y Fable", "", pos=(.27, .13), suena=[("silencio", 0.0, .6), ("giro", "excavadora"), ("montaña", "excavadora")]),
    p("Pero", "¿cómo sabes | _cuál / elegir?_", zoom=1.1),
    e("escalera", "Empieza", "empieza desde | si la tarea | no lo+consigue / Haiku | pasas a / _Sonnet_ | si+no lo | consigue / Sonnet | pasas a / _Opus_ | y solo | pasas a / _*Fable*_", pos=(.40, .19), queda=.25),
    p("Si es que", "si+es+que / _Opus_ | no _consigue_ / la+tarea"),
    p("Y un último", "un último / _truco_ | ~utiliza~", zoom=1.12),
    e("advisor", "modo", "modo", pos=(.5, .235), suena=[("clic", "Advisor")]),
    e("obreros", "Que ejecuten", "que / _ejecuten_"),
    e("hilo", "Y llaman", "_llaman_ | más / _*inteligentes*_ | ~un problema~", pos=(.40, .165)),
    p("Y si quieres", "y+si+quieres", empuje=.02),
    e("final", "aprender", "aprender / más | segura y / _efectiva_", pos=(.83, .13)),
    p("Sígueme", "_*sígueme*_")])

V.hook(2, [
    p(0, "te voy a _ahorrar_", empuje=.03),
    e("mitad", "la mitad", "en un / _minuto_", pos=(.70, .175)),
    e("caras-h2", "Claude", "_cuatro_ / modelos", usa="caras")], titulo="la _*mitad*_ / de tokens")
V.hook(3, [
    p(0, "la _diferencia_ entre | un+modelo", empuje=.03, abre=8),
    e("foco", "de IA", "de+IA | y+otro | es+como / un _*chupito*_ | y+una / _*excavadora*_", pos=(.45, .735), funcion="foco_", titulo=(.44, .755, 84)),
    e("caras", "Claude", "_cuatro_ / modelos")], titulo=dict(letra="un _*chupito*_ / y+una _*excavadora*_", hasta=1.80))
V.hook(4, [
    p(0, "_*Claude*_ / no es una IA,", empuje=.03),
    e("caras-h4", "tiene", "tiene _cuatro_ / modelos | _*distintos*_", usa="caras")], titulo="Claude+no es / una _*IA*_")  # cinco palabras a propósito: «Claude+no» cuenta como una para el tope del título
V.hook(5, [
    p(0, "¿te pasa que | llegas", empuje=.03, abre=9),
    e("mediodia", "mediodía", "al+mediodía | y ya | _de+Claude_ | o de _ChatGPT_", titulo=(.5, .125)),
    p("y eso", "y+eso es / _*culpa*_ | por no / _elegir_ | bien el / _*modelo*_", zoom=1.1)], titulo=dict(letra="¿no tienes / _*tokens*_?", hasta=3.42))
