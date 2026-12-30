"""El bot de las seis piezas. Mundo: mesa de cemento casi a oscuras, gente y cosas de cartulina, y un muñeco articulado de cartón al que se le van poniendo las piezas. El azul es solo del vestido que pide la clienta y de cada pieza del bot."""
from guion import E, P, Video

BIEN = {"conceccionario": "concesionario"}
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"])) for w in ws]
V = Video(__file__, arregla)
V.material = "papel"
V.se_lee = ("lengua", "menu", "seva", "inventa", "balanza")  # la tira con los números, las etiquetas con precio y la moneda: al multiplicar no se voltean
V.mesa = (.868, .973)  # el borde de la mesa en el bruto, medido en cuatro tomas
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .19), (.5, .615)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("lengua", 0, "con+un menú | como este", titulo=(.5, .19)),
    p("estás", "estás / _*perdiendo*_ | _clientes+_", zoom=1.12)], titulo=dict(letra="si tu _*WhatsApp*_ / contesta", hasta=1.46))

V.cuerpo([
    e("clienta", 0, "~te escribe~ una / _clienta_ | ~¿tienes~ este / _vestido_ | en _*azul*_ | ~en~ talla / _M_?"),
    p("El bot", "el bot / _responde_ | ~para~ ventas"),
    e("menu", 7.02, "escribe _*1*_ | para facturas | escribe _*2*_"),
    e("seva", "Y la clienta", "y+la clienta | _*se+va*_ / a+otra | _tienda_"),
    p("Entonces", "entonces / le _conectas_ | al+bot", zoom=1.10),
    e("boca", "una IA", "una _*IA*_ | ~Que~ entienda | ~el~ lenguaje / _*humano*_", pos=(.5, .172), suena=[("clic", .34, -17)]),
    p("y le responda", "y+le responda | ~como un~ _humano_"),
    p("Pero", "~Pero~ te preguntan | ~el~ _*precio*_", zoom=1.16, pos=(.5, .66)),
    e("inventa", "y se inventa", "y+se _*inventa*_ | ~los~ _datos_"),
    p("Entonces le", "entonces / le cargas | a+la _IA_ / tu", pos=(.4, .62)),
    e("catalogo", "catálogo", "_catálogo_ | tus _precios_ | tu _stock_"),
    p("Y reglas", "y _*reglas*_ | de+las cuales | no+se puede / _salir_", zoom=1.10),
    e("contesta", "al momento", "al momento de | _contestar_ | ese", usa="boca", desde=.30),
    e("cerebro", 25.00, "~es su~ segundo / _*cerebro*_"),
    p("Pero la", "~Pero la~ clienta | ~no sabe~ el _nombre_ | ~del~ vestido"),
    e("foto", "Y solo", "y+solo | te+manda una / _*foto*_", funcion="foto_"),
    p("Entonces", "entonces | tienes que / darle"),
    e("ojos", "ojos", "_*ojos*_ | ~a la~ _IA_"),
    p("para", "para que / _*compare*_", zoom=1.12),
    e("compara", "la imagen", "~la~ _imagen_ | ~de la clienta con lo que~ tú _tienes_ | ~en tienda~", pos=(.5, .185)),
    p("Entonces", "entonces / le contesta | ~a la clienta le dice que~"),
    e("pago", "hay", "hay en / _stock_ | y+le manda | el+link / de _*pago*_"),
    p("Y se acabó", "~Y~ se _acabó_"),
    p("Pero no", "pero _*no*_ | le enseñas | a+la _IA_", zoom=1.18, pos=(.4, .62)),
    e("sigue", "que le haga", "que+le haga un | _seguimiento_ | al día / _*siguiente*_"),
    p("Pero", "pero luego / alguien | te+va+a / _escribir_ | pidiendo"),
    e("mil", "mil", "_*mil*_ piezas | a+precio de | _mayorista_", pos=(.5, .165), suena=[("papel", .05, -18)]),
    p("y tu bot", "~y~ tu bot | _*no*_ debe | responder", zoom=1.10),
    e("humano", "Tiene", "tiene que / llamar | a+un / _*humano*_", suena=[("campana", .12, -24)]),
    p("para que", "para+que | le+haga un / _presupuesto_ | _personalizado_"),
    e("equipo", "Eso", "~Eso es tener~ un _*equipo*_ | ~de~ _agentes_", usa="diez", desde=1.10),
    p("Que", "que el agente | te+quite"),
    e("repetitivo", "lo repetitivo", "lo _*repetitivo*_", usa="sigue", desde=.05),
    p("y que", "y+que el _humano_ | esté cuando | hace", zoom=1.12),
    e("decide", "falta", "~falta tomar~ _*decisiones*_ / _claves_", suena=[("madera", "claves", -18)]),
    p("Y si", "y+si quieres | aprender / más _IA_ | de", empuje=.02),
    e("montaje", 58.60, "forma | _*humana*_ | _sencilla_", pos=(.46, .765)),
    p("y efectiva", "~y~ _efectiva_ | _*sígueme*_", zoom=1.08)])

V.hook(2, [
    e("piezas", 0, "", usa="montaje", titulo=(.46, .765)),
    p("la IA", "~la~ _IA_ | te+ayude a / _*vender*_ | te lo+explico"),
    e("tienda-h2", 3.34, "con+una / _tienda_ | de+ropa", usa="sola", pos=(.5, .19))], titulo=dict(letra="las _*6 piezas*_ básicas", hasta=1.69))
V.hook(3, [
    e("sola", 0, "por", titulo=(.5, .165)),
    p("WhatsApp", "_WhatsApp_ | ~no es tener~ un _*bot*_", zoom=1.08)], titulo=dict(letra="que+tu tienda / se+conteste _*sola*_", hasta=1.33))
V.hook(4, [
    e("balanza", 0, "un concesionario | metió | un chatbot | para vender | y", titulo=(.5, .155)),
    p("le vendió", "le _vendió_ | un coche | a _*un+euro*_"),
    e("equivoca", "El chatbot", "~El chatbot~ se _*equivocó*_", usa="inventa"),
    p("y por", "y+por / _un+euro_ | le vendió | un coche | a un cliente", zoom=1.14),
    e("faltaban", 6.76, "le faltaban / estas | _*seis+piezas*_", usa="montaje", pos=(.46, .765))], titulo=dict(letra="_coche_ / a _*1+euro*_", hasta=2.05))
V.hook(5, [
    e("diez", 0, "y+una tienda | con+dos | dependientas | vende", desde=.37, titulo=(.5, .19)),
    p("gracias", "gracias a tener | un buen / _*chatbot*_ | ~de~ _WhatsApp_", zoom=1.08)], titulo=dict(letra="como si / tuviera _*10*_", hasta=2.89))
