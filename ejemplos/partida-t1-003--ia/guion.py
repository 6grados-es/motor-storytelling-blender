"""Claude tiene cuatro cerebros. Mundo: el palacio imposible de piedra clara, con una piscina llena de monedas (los tokens) dentro; un solo color vivo, el DORADO. Cada modelo es alguien con algo dorado en la cabeza: el chaval, la gorra; la graduada, la borla; el trabajador, el casco."""
from guion import E, P, Video

BIEN = {"FABEL": "Fable", "FABEL,": "Fable,", "opus.": "Opus.", "excavador": "excavadora", "entero": "entera", "un@35.50": "una",
        "toques.": "tokens.", "ida": "IA", "mandarla": "mandarle", "cual.": "cuál.", "mandar": "mandarle"}


def arregla(ws, h):
    """Lo que la transcripción oyó mal. `palabra@segundo` si se repite."""
    return [dict(w, p=BIEN.get(f"{w['p']}@{w['t']:.2f}", BIEN.get(w["p"], w["p"]))) for w in ws]


V = Video(__file__, arregla)
V.material = "palacio"
V.tono = (1.06, .80, .02, .74)  # luz, saturación, calor y gama: abre las sombras y deja el oro dorado (con el .60 de podcast-m-200-euros-ia salía mostaza)
V.mesa = (1.4, 1.4)  # aquí no hay mesa: está de pie y todo lo de detrás es pared. Con el borde fuera del bruto se desenfoca entera, hasta abajo
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .22), (.5, .635)  # la base de la primera línea: arriba en las escenas, en el pecho cuando sale la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})
TIT = (.45, .165, 88)
CUATRO = "~Claude tiene~ _cuatro_ / _*cerebros*_"
ELIGE = "~y tienes que~ _elegir_ / _*bien*_"


def acaba(h):
    """El final común de los hooks 2 a 5: los cuatro cerebros, su cara y las cuatro puertas."""
    return [e(f"cerebros-h{h}", "cuatro", "_cuatro_ / _*cerebros*_ | ~y~", usa="cerebros"),
            p("tienes", ELIGE, zoom=1.1),
            e(f"puertas-h{h}", "qué", "~qué+mandarle a~ / _*cuál*_", usa="puertas", pos=(.30, .22))]


V.hook(1, [
    e("cerebros", 0, "", titulo=TIT),
    p("tienes", ELIGE, zoom=1.06),
    e("puertas-h1", "qué", "~qué+mandarle a~ / _*cuál*_", usa="puertas", pos=(.30, .22))], titulo=dict(letra="Claude tiene / cuatro / _*cerebros*_", queda=0))

V.cuerpo([
    p(0, "el / _primero_ | ~es~ _*Haiku*_"),
    e("haiku", "el equivalente", "~el equivalente~ | ~a~ un _chaval_ | de _15 años_", pos=(0.25, 0.24)),
    p("Tiene", "~Tiene~ muchas / _ganas_ | poca / _experiencia_ ~y~", zoom=1.08),
    e("sencillas", "para", "~para~ tareas / _sencillas_ | ~va~ _de sobra_"),
    p("Y lo mejor", "~Y lo mejor es que~ gasta / _*poquísimo*_", zoom=1.14, pos=(.5, .66)),
    e("piscina", "Si", "~Si~ tu / _crédito_ | ~es una~ / _piscina_ | ~de agua~", pos=(0.2, 0.24)),
    e("chupito", "sería", "~sería~ un / _*chupito*_", suena=[("ficha", "chupito")], pos=(0.24, 0.22)),
    p("Luego está", "~Luego está~ _*Sonnet*_"),
    e("sonnet", "un graduado", "~un~ _*graduado*_ ~de universidad~"),
    e("cartas", "Para", "~Para contestar~ _mensajes_ ~sencillos~", pos=(.5, .152)),
    p("y tareas", "~y tareas sencillas~ va / _de sobra_", zoom=1.08),
    e("vaso", "Te gasta", "~Te gasta~ un / _*vaso*_ ~de tu piscina~", pos=(0.76, 0.22)),
    p("Luego llega", "~Luego llega~ _*Opus*_", zoom=1.1, pos=(.5, .65)),
    e("opus", "un trabajador", "un _trabajador_ | con _años_ | de _experiencia_", pos=(0.5, 0.785)),
    p("Resuelve", "resuelve | ~prácticamente~ _*todo*_"),
    e("cubo", "Y gasta", "~Y gasta~ un / _*cubo*_ | de _tokens_ | cada que | se _utiliza_", suena=[("fichas", "cubo")], pos=(0.8, 0.3)),
    p("y solo", "~y solo en~ casos / _extremos_", zoom=1.12, pos=(.5, .645)),
    e("experto", "llamamos", "~llamamos~ al / _*experto*_ | _Fable_", pos=(0.5, 0.17)),
    p("que es", "~que es capaz de~ resolver / _*todo*_"),
    e("lupa", "como un experto", "~como un experto en~ _cualquier_ / _tema_"),
    p("Y Fable", "~Y~ _Fable_ ~gasta~", zoom=1.12, pos=(.38, .665)),
    e("excavadora", "como una", "~como~ una / _*excavadora*_ ~entera de agua en tu piscina~", suena=[("silencio", 0.0, .3), ("giro", "excavadora"), ("montaña", "excavadora")], pos=(.5, .155)),
    p("Cómo", "~¿cómo saber~ | _*cuál*_ usar?", zoom=1.1, pos=(.5, .65)),
    e("puertas", "Siempre", "~Siempre~ empieza / ~desde el~ más _*bajo*_", pos=(0.3, 0.22)),
    p("y solo", "~y solo~ llama al | modelo / _superior_"),
    e("problema", "cuando", "~cuando la~ _tarea_ / ~te da~ _*problema*_"),
    p("Y un secreto", "y+un / _*secreto*_ ~extra~", zoom=1.14),
    e("advisor", "utiliza", "~utiliza el~ modo / _*Advisor*_"),
    p("que hace", "~que hace que los modelos~ menos / _inteligentes_"),
    e("equipo", "llamen", "~llamen a los~ más / _*inteligentes*_ | ~cuando~ _necesitan_"),
    p("Así", "~Así tienes~ un / _trabajo_ | calidad / _*Fable*_", zoom=1.08, pos=(.5, .645)),
    e("opus-2", "pero", "~pero~ hecho | ~por~ _*Opus*_", usa="opus", pos=(0.5, 0.785)),
    p("Comenta", "comenta / _*Advisor*_ | ~y~ te _enseño_ | cómo / _activarlo_", empuje=.02)])

V.hook(2, [
    e("cascada", 0, "", titulo=(.45, .135, 88)),
    p("se", "~nunca+se acaben~ | ~Claude tiene~", zoom=1.06, pos=(.5, .72)),
    *acaba(2)], titulo=dict(letra="tokens que / _*nunca*_ se+acaban", hasta=1.78, queda=0))
V.hook(3, [
    e("advisor-h3", 0, "", usa="advisor", titulo=TIT),
    p("cuenta", "~no cuenta~ / _*nadie*_ | ~Claude tiene~", zoom=1.06, pos=(.5, .72)),
    *acaba(3)], titulo=dict(letra="tengo un / _*truco*_ / de+Claude", hasta=1.12, queda=0))
V.hook(4, [
    e("excavadora-h4", 0, "", usa="excavadora", titulo=TIT),
    p("acaben", "~te acaben~ | ~los~ _tokens_ | ~Claude tiene~", zoom=1.06, pos=(.5, .72)),
    *acaba(4)], titulo=dict(letra="el truco / más _*tonto*_", hasta=1.22, queda=0))
V.hook(5, [
    e("vaciado", 0, "", titulo=(.28, .135, 88)),
    p("Pues", "~Pues tienes que~ ver / _*esto*_ | ~Claude tiene~", zoom=1.06, pos=(.5, .72)),
    *acaba(5)], titulo=dict(letra="¿se te+acaba / tu _*IA*_", hasta=1.92, queda=0))
