"""La IA que te da la razón. Mundo: la corte de un rey pequeño, de papel recortado, sobre losas de cartulina y con casi negro detrás. El rey es quien pregunta, los cortesanos son la IA que se dobla y el consejero de la gorguera, la que no cede. El granate es solo del rey y de los halagos que le dan."""
from guion import E, P, Video

BIEN = {"25": "25.000", ".000€": "€", "Sucha": "su", "GPT": "ChatGPT"}
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"])) for w in ws if BIEN.get(w["p"], w["p"])]
V = Video(__file__, arregla)
V.material = "papel"
V.primera = 2  # el que se hizo viral
V.callada = 3
V.mesa = (.875, .985)  # el borde de la mesa en el bruto, medido en tres tomas
V.se_lee = ("firma", "margen")  # las monedas llevan un euro: al multiplicar no se voltean
ARR, ABA = (.5, .19), (.5, .615)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.cuerpo([
    p(0, "las _*IAs*_ | están / _entrenadas_ | ~en base a~"),
    e("cola", "respuestas", "_respuestas_ | de _*personas*_"),
    e("juez", "Es", "~es decir~ | hay un / _*humano*_ | ~que lo~ _califica_ | detrás", suena=[("papel", .05, -18)]),
    p("Al humano", "al humano / le _*gusta*_", zoom=1.10),
    e("razon", "cuando la IA", "cuando la _IA_ | le+da la / _*razón*_"),
    e("puntua", "Y por ende", "~y por ende~ | lo+puntúa / _*mejor*_", suena=[("campana", .10, -23)]),
    p("Y la IA", "~y la~ _IA_ / entiende | que+tiene / que+dar"),
    e("halagos", "halagos", "_*halagos*_ | para que+lo | puntúe _mejor_"),
    p("Esto", "esto fue / un _problema_ | tan _*grande*_"),
    p(15.52, "que+en _*2025*_ | _OpenAI_", zoom=1.16),
    e("cayados", "tuvo que", "tuvo que / _*sacar*_ | un _modelo_"),
    p("porque", "porque era | demasiado / _*pelota*_"),
    e("receta", 20.34, "~y en una~ | _receta_ / de cocina | da _*igual*_"),
    p("Pero cuando", "pero cuando / estás | hablando / de+un", zoom=1.10),
    e("firma", "presupuesto", "_presupuesto_ / de | _*25.000 €*_", pos=(.5, .178), suena=[("peso", .12, -16)]),
    e("cuidado", "La IA", "~la~ _IA_ ~tiene~ | que+tener más | _*cuidado*_", usa="precipicio", desde=.60),
    p("Y esto", "y+esto / se _arregla_ | súper / _*sencillo*_"),
    e("pasos", "5", "_*5+pasos*_"),
    p("Primero", "_primero_ | en _ajustes_ | selecciona la | _personalidad_", zoom=1.10),
    e("seca", "más seca", "más _*seca*_ | que+te deje / elegir"),
    p("Segundo", "_segundo_ | hay una"),
    e("caja", "caja", "_caja_ | que pone | _instrucciones_", funcion="caja_", suena=[("madera", .05, -19)]),
    p("personalizadas", "_personalizadas_ | ahí coloca", zoom=1.12),
    e("silencio", "nada", "_*nada*_ | de _halagos_"),
    p("Tercero", "_tercero_ | siempre / pídele | que+te dé"),
    e("argumento", "un argumento", "~un~ _argumento_ | en _*contra*_"),
    p("Cuarto", "_cuarto_", zoom=1.10),
    e("nose", "si no sabes", "si+no sabes | un _dato_ | _*dímelo*_"),
    p("Y quinto", "~y~ _quinto_ | el+que mejor / _*funciona*_"),
    e("contraria", "si el humano", "~si el~ _humano_ | te+lleva la / _*contraria*_"),
    p("y no tiene", "y+no tiene / _razón_", zoom=1.14),
    e("nocedas", "no cedas", "_*no cedas*_"),
    p("Nuestros", "nuestros / _clientes_ | le preguntaban / sobre"),
    e("antes", "una idea", "una _idea_ / de negocio | antes | y+le decía | ¡qué _*bien*_!"),
    p("Y ahora", "~y~ _ahora_ | le preguntan", zoom=1.10),
    e("margen", "sobre el", "sobre el | _*margen*_ / operativo"),
    p("antes", "antes de siquiera | _considerarla_"),
    p("Y comparte", "~y~ _comparte_ / este vídeo | con+tu _amigo_ | que _sabes_", zoom=1.14),
    e("cadena-fin", "que su", "que su / _ChatGPT_ | es un", usa="cadena"),
    p("pelota", "_*pelota*_", zoom=1.10)])

V.hook(1, [
    e("cadena", 0, "deje de", titulo=(.5, .19, 90)),
    p("ser", "ser un / _*lameculos*_", zoom=1.08)], titulo=dict(letra="tu+ChatGPT es / un _*pelota*_", hasta=2.00, dicho=False, logos=("chatgpt", "claude"), figura=(0.33, 0.88)))
V.hook(2, [
    e("corte", 0, "", titulo=(.5, .19, 90))], titulo=dict(letra="¿por+qué siempre / te+da+la _*razón?*_", hasta=1.46, dicho=False, logos=("chatgpt", "claude"), figura=(0.3, 0.9)))
V.hook(3, [
    e("precipicio", 0, "_respuestas_ | _*malas*_", titulo=(.5, .20, 90)),
    p("tienes", "tienes+que / ver _*esto*_", zoom=1.08)], titulo=dict(letra="tu+ChatGPT es / un _*lameculos*_", hasta=2.32, dicho=False, logos=("chatgpt", "claude"), figura=(0.35, 0.92)))
