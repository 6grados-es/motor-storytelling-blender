"""El bot de WhatsApp de un taller, montado en seis piezas. Mundo: un palacio de piedra enorme y, dentro, un coloso de piedra sentado en su trono: el bot. Un solo color vivo, el NARANJA (como el cubo que él lleva en la mano): todo lo que es IA, las seis piezas del pecho, los ojos y el cerebro. Los coches y la gente, apagados."""
from guion import E, P, Video

BIEN = {"golf?": "Golf?"}
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"]), **({"t": 22.70} if w["p"] == "Pero" and 22 < w["t"] < 22.1 else {})) for w in ws]
V = Video(__file__, arregla)
V.material = "palacio"
V.tono = (1.02, .95, -.01, .90)  # suave: con el fuerte de los otros vídeos de sitios el naranja se queda pálido
V.mesa = (1.4, 1.4)  # aquí no hay mesa: está de pie ante la pared de ladrillo. Con el borde fuera del bruto se desenfoca entera
V.se_lee = ("tres",)  # los números 1, 2 y 3 sobre las puertas: al multiplicar no se voltea
V.quita = [(22.067, 22.70)]  # el autor, 27-12: «en el segundo 19 me trabo, hay que cortarlo». Es un «que te…» suelto antes de «pero habrá clientes»
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .19), (.5, .63)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})
TIT = (.47, .19, 92)

V.sobran = ('agenda',)  # rodada y fuera de la lista: el hook que la abría lleva otra más fuerte
V.hook(1, [
    e("roto", 0, "~al usar~ | _la+IA_", titulo=TIT),
    p("con", "~con~ _*WhatsApp*_ | es _este_ / ~te~", empuje=.03, pos=(.5, .66))], titulo=dict(letra="el _*error*_ / más _común_", hasta=1.10))
V.hook(2, [
    e("montaje", 0, "de+la _IA_", titulo=TIT),
    p("al", "~al usar~ _*WhatsApp*_", empuje=.03)], titulo=dict(letra="los _*6*_ / _problemas_", hasta=1.42))
V.hook(3, [
    e("equipo-h3", 0, "", usa="equipo", titulo=(.47, .15)),
    p("no", "no / _*sabe*_ | ~que la~ _IA_", zoom=1.06),
    e("agenda-h3", "llenar", "~llenar~ su / _*agenda*_", usa="agenda", desde=1.04)], titulo=dict(letra="la _mayoría_ / de _*talleres*_", queda=0))
V.hook(4, [
    e("coche", 0, "_*un+taller*_", titulo=TIT),
    p("usando", "~usando~ _IA_ | ~y~ _*WhatsApp*_", empuje=.03)], titulo=dict(letra="así es como / _automatizamos_", hasta=1.04))
V.hook(5, [
    e("tornado", 0, "tuviera una _*IA*_", titulo=(.47, .45, 92)),
    p("que", "~que~ _conteste_ | ~a~ todas", zoom=1.06),
    e("tornado-h5", "citas", "_citas_ | ~y~ _*mensajes?*_", usa="tornado", desde=1.14, pos=(.5, .45))], titulo=dict(letra="¿y si tu / _*taller*_", hasta=1.14))

V.cuerpo([
    e("escribe", 0, "~Te escribe~ un / _cliente_"),
    p("¿cuánto", "¿~cuánto~ me | _cobras_ | por+las"),
    e("freno", "pastillas", "_pastillas_ / ~de~ freno | ~de un~ _*Golf?*_", suena=[("giro", .05, -20)]),
    p("Tu", "~Tu~ bot / _responde_", zoom=1.08),
    e("tres", "1", "~1 para~ _presupuestos_ | ~2 para~ _facturas_", pos=(.5, .27), suena=[("peso", "1", -18)]),
    p("3", "~3 para~ _incidencias_", zoom=1.12, pos=(.5, .66)),
    e("seva", "Ese", "~Ese cliente~ | _*se+va*_ | ~a~ otro / _taller_"),
    p("Lo primero", "~Lo~ _primero_ | ~es~ _*conectar*_", pos=(.5, .675)),
    e("cerebro", "tu bot", "tu+bot | a+una _*IA*_ | ~para~ que _hable_ | ~y~ responda"),
    p("como", "~como~ un / _humano_ | ~Pero se va a~", zoom=1.10),
    e("inventa", "inventar", "a _*inventar*_ | ~los~ precios", pos=(.5, .16)),
    p("Así que", "~Así que~ lo / _segundo_ | ~es~ cargarle"),
    e("lista", "lista", "~lista de~ | todos tus / _arreglos_ | ~y~ cuánto / _cobras_ | por+las _piezas_"),
    p(22.04, "~Pero habrá~ clientes | que", zoom=1.08, pos=(.5, .63)),
    e("foto", "pasen", "le+pasen una | _*foto*_ | ~del~ _coche_", pos=(.5, .165)),
    p("Por eso", "por+eso | hay que / _instalarle_"),
    e("ojos", "ojos", "_*ojos*_ | ~para que la IA pueda~ reconocer", pos=(.5, .15), suena=[("silencio", 0.0, .25), ("giro", "ojos", -18)]),
    p("el coche", "~el~ _coche_ | y", zoom=1.12),
    e("agenda-c", "agendarle", "~agendarle~ la / _cita_", usa="agenda", desde=.90),
    p("pero", "~pero habrá~ clientes"),
    e("presupuesto", "el presupuesto", "~el~ _presupuesto_"),
    p("y no", "~y~ _*no*_ / agenden | ~la~ cita | ~Así que~ | hay", zoom=1.10, pos=(.5, .65)),
    e("entrena", "entrenar", "~que~ _entrenar_ | a+tu _*IA*_ | para+que", usa="cerebro", desde=.10),
    e("dia", "les escriba", "~les escriba~ | hacer _seguimiento_ | ~al~ día / _*siguiente*_"),
    p("Un truco", "un / _*truco*_ | ~que WhatsApp~ solo", zoom=1.06, pos=(.5, .64)),
    e("reloj", "24", "da _*24*_ horas | desde", pos=(.5, .15)),
    p("la última", "~la~ última / _respuesta_ | ~para escribir~"),
    e("libre", "libremente", "_*libremente*_ | ~a tus~ clientes", usa="tornado", desde=.30, pos=(.5, .45)),
    p("Pero", "~Pero te~ escribirán | para+hacer | un _arreglo_ ~de~", zoom=1.10, pos=(.5, .65)),
    e("furgonetas", "12", "_*12*_ / _furgonetas_ | y+ahí", pos=(.5, .165), suena=[("peso", .05, -18)]),
    p("la IA", "~la IA~ _*no*_ | ~tiene que~ responder", zoom=1.06, pos=(.5, .765)),
    e("llama", "tiene que llamar", "~tiene que~ _*llamar*_ | a+una _persona_ | para+que | le+haga", pos=(.5, .15)),
    e("personal", "presupuesto", "un presupuesto / _personalizado_", usa="presupuesto"),
    p("Pero", "~Pero eso~ _*no*_ / ~te~ sirve", pos=(.5, .64)),
    e("equipo", "conseguir", "conseguir / clientes _*nuevos*_", pos=(.46, .145)),
    p("Por eso", "por+eso tienes que | hacer que / _guarde_", zoom=1.08),
    e("chats", "todos", "~todos los~ _*chats*_ | ~bien~ _categorizados_", usa="tornado", pos=(.5, .45)),
    p("para saber", "~para~ saber | ~qué es lo que~"),
    e("podio", "más", "más / ~se~ _*vende*_ | ~y~ cuándo", pos=(.5, .165)),
    p("y hacer", "y+hacer | _promociones_ / con+él | y+si quieres | _aprender_ / más"),
    e("final", "de IA", "~de~ _*IA*_ ~aplicada~ | ~a~ _negocios_", usa="montaje"),
    p("de forma", "~de forma~ _humana_ | segura | ~y~ sencilla | _*sígueme*_", empuje=.02, pos=(.5, .665))])
