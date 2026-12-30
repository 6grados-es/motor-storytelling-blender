"""Cuatro modelos, cuatro personas. Mundo: papel recortado sobre cemento gris, casi a oscuras; un chaval, una estudiante, uno que ya trabaja y un sabio. El naranja es lo que gastan (los tokens), y cuanto más sabe el modelo, más naranja lleva."""
from guion import E, P, Video

BIEN = {"Antropic.": "Anthropic.", "echar": "ChatGPT", "GPT": ""}  # «pasado de echar GPT» es «pasado de ChatGPT»
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"])) for w in ws if BIEN.get(w["p"], w["p"])]

V = Video(__file__, arregla)
V.material = "papel"
V.se_lee = ("slides",)  # las gráficas que suben: al multiplicar no se voltean
V.mesa = (.742, .80)  # la tapa del portátil a la izquierda y la mesa detrás de los muñecos rojos: por encima, la pared se desenfoca
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .20), (.5, .63)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("puerta", 0, "", titulo=(.5, .19), suena=[("giro", 0.0)]),
    p("hasta", "hasta+que / _*entiendas*_ / esto", empuje=.03)], titulo=dict(letra="no vuelvas / a+abrir _*Claude*_", hasta=1.10))

V.cuerpo([
    e("cuatro", 0, "Claude tiene | _*cuatro*_ / _modelos_", suena=[("papel-posa", .10, -17)]),
    p("imagínatelo", "imagínatelo | como / _*personas*_", pos=(.5, .65)),
    e("haiku", "Haiku", "_*Haiku*_ | es un / _chaval_ | de _15 años_ | que ejecuta / _cosas_"),
    p("pero", "pero | no tiene | mucho / _conocimiento_", zoom=1.12),
    e("sonnet", "Sonnet", "_*Sonnet*_ | es un / _estudiante_ | que se / _graduó_ | de", pos=(.5, .15)),
    p("universidad", "una / _universidad_ | _*Opus*_ | es el modelo | que ya / _trabajó_", pos=(.5, .62)),
    e("opus", "y tiene", "y tiene / _experiencia_ | entonces resuelve | prácticamente / _*todo*_", pos=(.5, .145)),
    p("Pero", "pero si+es+que | hace _falta_ | un", zoom=1.1, pos=(.5, .74)),
    e("fable", "mega", "mega / _experto_ | llamas a | _*Fable*_ que+es | el+modelo | más", pos=(.8, .215), suena=[("caida", "Fable")]),
    p("avanzado", "_avanzado_ | que tiene / _Anthropic_ | cuanto"),
    e("alto", "más alto", "más / _*alto*_ | es el / _modelo_", pos=(.5, .165)),
    e("torres", "muchos", "muchos / más | _*tokens*_ | gasta | por", pos=(.5, .165)),
    p("tarea", "_tarea_ | así+que / _piénsalo_ | como / lo harías | en+la / _vida real_", zoom=1.08, pos=(.5, .65)),
    e("slides", "Unas", "unas / _slides_ | bien hechas | _*Opus*_", pos=(.5, .15)),
    p("requiere", "requiere / _experiencia_", pos=(.5, .65)),
    e("calendario", "Que mire", "que mire | tu / _calendario_ | ~y te diga~ / _recordatorios_", pos=(.5, .165)),
    p("con Sonnet", "con _*Sonnet*_ | vas de / _sobra_", zoom=1.12, pos=(.5, .65)),
    e("app", "Tienes", "~tienes que hacer una~ _aplicación_", pos=(.5, .165)),
    p("Opus", "_*Opus*_ | pero le / colocas | el modo / _*Advisor*_ | que+es", pos=(.5, .65)),
    e("perdido", "si es", "que si+es+que | se / _pierde_ | o quiere / _mejorar_", pos=(.5, .165)),
    e("gigante", "llame", "llame a / _*Fable*_ | ~que es el~ / _experto_", pos=(.5, .165)),
    p("que le", "que+le diga | _mejoras_ | _*Opus*_ ejecuta | _*Fable*_ corrige", pos=(.5, .65)),
    e("fable-otra", "¿Y por", "¿y+por+qué | no usar | _*Fable*_ / _directamente?_", usa="fable", desde=.70, pos=(.5, .165)),
    p("Porque", "~porque tendrías~", zoom=1.12),
    e("iguales", "la misma", "la _*misma*_ / _aplicación_ | que con _Opus_", pos=(.5, .165)),
    p("y Fable", "y _Fable_ | como _Advisor_ | pero"),
    e("dinero", "gastarías", "te gastarías / _*muchísimo*_ | más / _dinero_", pos=(.5, .19), suena=[("papel", .10, -17)]),
    p("Es que", "~es que si tú~ | sabes / _cuándo_ | usar cada / _modelo_", zoom=1.08),
    e("quema-otra", "no", "no _quemas_ | _*tokens*_ / tío", usa="quema", pos=(.5, .165)),
    p("Eso es", "eso es / _importantísimo_ | y+si quieres | aprender"),
    e("final", "más IA", "más / _*IA*_ | _humana_ / _sencilla_ | y _segura_", usa="cuatro"),
    p("sígueme", "_*sígueme*_", zoom=1.1, pos=(.5, .65))])

V.hook(2, [
    e("quema", 0, "por+eso | de IA", titulo=(.5, .15), suena=[("prende", 0.0)]),
    p("no aguanta", "", zoom=1.08, empuje=.03)], titulo=dict(letra="tu suscripción / _*no aguanta*_", queda=.4, pos=(.45, .62)))
V.hook(3, [
    e("tunel", 0, "a+que+no | sabes que", titulo=(.5, .165), suena=[("soplo", .1, -16)]),
    p("dentro", "dentro de / _*Claude*_", empuje=.03)], titulo=dict(letra="existen / _*cuatro Claude*_", hasta=1.76))
V.hook(4, [
    e("brinco", 0, "si+te has _pasado_", titulo=(.5, .157, 86), suena=[("soplo", 0.0, -16)]),
    p("hay algo", "hay _algo_ | que tienes | que _*saber*_", empuje=.03)], titulo=dict(letra="de ChatGPT / a _*Claude*_", hasta=1.62))
V.hook(5, [
    e("truco", 0, "", titulo=(.5, .165), suena=[("fichas", .05, -20)]),
    p("para", "para+ahorrarle / _*tokens*_ | a+todos | los _clientes_", empuje=.03)], titulo=dict(letra="el mejor / _*truco*_", hasta=1.22))
