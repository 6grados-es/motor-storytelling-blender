"""Preguntarle cosas a ChatGPT no es usar la IA. Mundo: una oficina de papel de noche, con un portátil de cartulina del que salen brazos que trabajan, y tú, pequeño, delante. Color vivo: el amarillo, solo en lo que hace la IA."""
from guion import E, P, Video


def arregla(ws, h):
    """«La gente» es lo que hace mal esa parte (se oye «el agente»), y la gente le pide «el agente», no «al agente». El «de» de «ya de que te entrevistó» es un tropiezo: se lee «ya que te entrevistó»."""
    o = [dict(w) for w in ws]
    for i, w in enumerate(o):
        s = [x["p"] for x in o[i:i + 4]]
        if s[:4] == ["el", "agente", "hace", "mal"]:
            o[i]["p"], o[i + 1]["p"] = "la", "gente"
        if s[:2] == ["al", "agente"]:
            o[i]["p"] = "el"
    return [w for i, w in enumerate(o) if not (w["p"] == "de" and 0 < i < len(o) - 1 and o[i - 1]["p"] == "ya" and o[i + 1]["p"] == "que")]


V = Video(__file__, arregla)
V.material = "papel"
V.primera = 1  # el que se hizo viral
V.callada = 3  # el que va sin canción
V.mesa = (.760, .977)  # el borde de la mesa en el bruto, medido en dos tomas
V.se_lee = ("brazos", "codigo", "entrevista", "informe")  # los interrogantes, el signo del código y la gráfica que sube: al multiplicar no se voltean
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .20), (.5, .60)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("brazos", 0, "", titulo=(.5, .185), suena=[("madera", .09, -17)]),
    p("piensa", "piensa que está / _utilizando_ | la _*IA*_ | pero _realmente_"),
    e("trabajo", 4.54, "la _IA_ te | puede hacer / _*trabajo*_ | y esos son | los _*agentes*_", pos=(.5, .15)),
    p("Cuatro", "_*cuatro*_ pasos / sencillos", zoom=1.12)], titulo=dict(letra="usar+ChatGPT / es+perder / _*el+tiempo…*_", hasta=2.64, dicho=False, logos=("chatgpt", "claude"), figura=(0.27, 0.85)))

V.cuerpo([
    e("descarga", 0, "primero | _descárgate_ | _*ChatGPT*_ | o _*Claude*_ | de _escritorio_", pos=(.5, .165), suena=[("clic", "ChatGPT", -15)]),
    p("Sin eso", "sin eso | no se puede / hacer _*nada*_ | una vez / tienes eso"),
    e("codigo", "eliges", "_eliges_ | la versión / de _*código*_ | que es la | de _*agentes*_"),
    p("Y enciendes", "y _enciendes_", zoom=1.12),
    e("micro", "el micrófono", "el _*micrófono*_ | le cuentas | el _*problema*_ | que quieres / _resolver_", pos=(.5, .175)),
    p("Pero no", "pero _*no*_ | mandes a hacer / el agente _aún_"),
    p("Esta es", "esta es | la parte que / la _gente_ | hace _*mal*_", zoom=1.18),
    e("malo", "Le pide", "le pide / el agente | y el agente | es muy _*malo*_"),
    e("entrevista", "Pídele", "_pídele_ | que te / _*entreviste*_ | hazme las / _preguntas_ | que necesites", pos=(.5, .165), suena=[("papel-posa", "entreviste", -19)]),
    p("para construir", "para construir | un _*buen*_ agente | y pasas / de decirle"),
    e("quiero", "quiero", "_quiero_ un agente | que me ayude | a organizar / las _*facturas*_", suena=[("papel", "facturas", -17)]),
    p("a que", "a que él / _*entienda*_", zoom=1.10),
    e("cajones", "dónde", "_dónde_ tiene | las facturas / _*almacenadas*_"),
    e("informe", "cómo", "_cómo_ | quieres ver | el _*informe*_ | de facturas", pos=(.5, .175)),
    p("dónde", "_dónde_ | tiene que / subirlas | y _qué_ hacer | si es que tiene / _*preguntas*_"),
    p("y listo", "y listo | ya que te / _*entrevistó*_", zoom=1.14),
    e("nace", "ahí", "ahí _sí_ pides | que genere | tu _primer_ / _*agente*_", usa="clics", desde=.80, pos=(.5, .175)),
    p("esto", "esto / _*compártelo*_ | con quien / crees"),
    e("empresa", "que tenga", "que tenga / una _*empresa*_ | y le pueda | venir _bien_", usa="trabajo", desde=.60, pos=(.5, .15)),
    p("y si", "y si quieres / _aprender_ | más sobre / cómo", empuje=.02),
    e("mano", "adoptar", "_adoptar_ | la _*IA*_ | de forma / _*humana*_"),
    p("sígueme", "_*sígueme*_", zoom=1.10)])

V.hook(2, [
    e("hamaca", 0, "", titulo=(.5, .175), suena=[("papel", .10, -19)]),
    p(2.16, "son _*cuatro*_ | pasos sencillos")], titulo=dict(letra="tu+primer _agente+IA_ / en _*1+minuto*_", hasta=2.20, dicho=False, logos=("chatgpt", "claude"), figura=(0.27, 0.83)))
V.hook(3, [
    e("clics", 0, "", titulo=(.5, .175), suena=[("clic", .60, -15)]),
    p(2.66, "_*clics?*_ | porque no / les _*conviene*_ | esa es / la _realidad_", zoom=1.05)], titulo=dict(letra="¿cómo+empezar / con+la _*IA?*_", hasta=2.66, dicho=False, logos=("chatgpt", "claude"), figura=(0.24, 0.8)))
