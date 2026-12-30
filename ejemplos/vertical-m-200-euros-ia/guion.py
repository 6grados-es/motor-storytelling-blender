"""Tres sueldos o una suscripción. Mundo: la mesa de nogal junto a la ventana, muñecos de madera con su placa de latón, el dinero en fichas y cifras de latón, y Claude, el único naranja."""
from guion import E, P, Video

BIEN = {"ella": "IA", "rentar,": "rentar", "tuya": "tu+IA", "paga": "pagas"}
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"])) for w in ws]
V = Video(__file__, arregla)
V.material = "madera"
V.mesa = (.74, .74)  # por debajo de la tapa del portátil todo está delante (portátil, muñecos y mesa) y va nítido; por encima, la pared se desenfoca
V.musica = {}  # se reparten solas de canciones/
V.escrito = {"editor": "500€", "webs": "700€", "pagamos": "700€"}  # las cifras de latón, que se levantan en su palabra (los 800 € de la agencia sí se escriben: el «al mes» que va detrás no cabe solo antes del corte)
V.se_lee = ("empleados", "editor", "webs", "agencia", "quitar", "pagamos")  # llevan placas o cifras: al multiplicar no se voltean
ARR, ABA = (.5, .20), (.5, .62)  # dónde va la letra: arriba en las escenas, en la garganta sobre la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

# Las cifras de 500 y 700 € son de latón y se levantan dentro de la escena en su palabra: van en V.escrito y no salen dos veces.
V.hook(1, [
    e("desague", 0, "~sabes que~", titulo=(.5, .165), suena=[("fichas", .02, -20)]),
    p("por", "~por algo que podría~ | hacer la / _*IA*_ | ¿verdad?", zoom=1.06, empuje=.03)], titulo=dict(letra="pagas _*2.000+€*_ / al+mes", queda=0))

V.cuerpo([
    e("empleados", 0, "~Al final, tienes~ *3* / _*empleados*_"),
    p("Tienes un", "~Tienes~ un / _editor_"),
    e("editor", "vídeo", "~vídeo, al que normalmente~ | le / _pagarías_ | ~500€~ | al+mes"),
    p("Tienes", "alguien / ~que te~ haga", zoom=1.12, pos=(.5, .635)),
    e("webs", "webs", "_*webs*_ | ~que normalmente~ | te / _cobra_ | ~700€~ | por+web", pos=(.5, .175)),
    p("Y una", "~Y~ una / _agencia_"),
    e("agencia", "no te", "no+te | cobra _menos_ | ~de 800€ al mes~", pos=(.5, .165)),
    p("por", "por+llevarte / la _*red*_", zoom=1.10),
    e("desague-suma", "Súmalo", "_súmalo_ ~todo~ | ~tienes~ / _*2.000+€*_", usa="desague", desde=.80, pos=(.5, .165)),
    p("Todo eso", "todo _eso_ | ~te lo va a~", pos=(.72, .575)),
    e("quitar", "quitar", "~a quitar~ / _*Claude*_ | todo / todo / todo", suena=[("peso", "Todo", -15)]),
    e("caja-cuerpo", "Con una", "con+una _*sola*_ / _suscripción_", usa="caja", desde=1.0, pos=(.45, .832)),
    p("Nosotros", "_nosotros_ | ~por ejemplo, hacemos~ eso / ~y~ _*más*_"),
    e("videos", "Sacamos", "~Sacamos~ _*500*_ vídeos | ~por~ _semana_"),
    p("todos", "~todos~ editados | ~por~ / _*Claude*_", zoom=1.12, pos=(.5, .685)),
    e("pagamos", "Y pagamos", "~Y~ _pagamos_ | ~700€~ | al+mes | ~en~ _Claude_", pos=(.5, .17)),
    p("y nos", "~y nos parece~ _*regalado*_ | ~porque~ no se mire", pos=(.5, .69)),
    e("balanza", "en cuánto", "~en cuánto~ _pagas_ | ~sino en cuánto~ _*valor*_ | ~te generan~ | los / _agentes_", pos=(.5, .165)),
    p("y hasta", "~y hasta que~ la gente | ~no haga ese~ | cambio / ~de~ _*chip*_", zoom=1.10, pos=(.5, .64)),
    e("quejando", "se va", "se va a+seguir | _*quejando*_ | por+el / _precio_", pos=(.5, .165)),
    p("así", "así de / _*sencillo*_"),
    e("final", "si quieres", "~si quieres~ aprender / _*más*_", pos=(.55, .165)),
    p("IA", "_*IA*_ | _humana_ | sencilla | ~y~ segura | _*sígueme*_", empuje=.03, pos=(.5, .655))])

V.hook(2, [
    e("caja", 0, "~vale esto es~ | lo+que | ~te~ consiguen", funcion="caja_", titulo=(.45, .862, 78), suena=[("caida", .05)]),
    p("en IA", "~en IA pero~ antes / ~de pagarlos~ | _*mira*_ esto", zoom=1.08, pos=(.5, .64))], titulo=dict(letra="_*200 euros*_ en _IA_", queda=0, pos=(.47, .625)))
V.hook(3, [
    e("catapulta", 0, "", titulo=(.45, .795, 84), suena=[("fichas", .13, -18)]),
    p("200", "¿_*200*_ / euros | ~al~ mes", pos=(.5, .625)),
    e("empleados-h3", "o 3", "~o~ *3* / _*sueldos*_?", usa="empleados"),
    p("Haz", "haz la / _*cuenta*_", zoom=1.10, pos=(.5, .63))], titulo=dict(letra="¿qué+te sale / más _*caro*_?", queda=0))
V.hook(4, [
    e("calderilla", 0, "~si pagas~ | de+IA", titulo=(.5, .165), suena=[("fichas", .05, -20)]),
    p("que es", "", zoom=1.08, empuje=.04, pos=(.5, .675))], titulo=dict(letra="_*100+€*_ es / _calderilla_", queda=.6, pos=(.47, .68)))
V.hook(5, [
    e("sombra", 0, "~si usas tu+IA~ | en+el plan", titulo=(.5, .165), suena=[("giro", .05)]),
    p("200€", "~de~ _*200+€*_ | ~y te~ trabaja"),
    e("sombra-3", "como", "como+3 | _*personas*_", usa="sombra", desde=1.30),
    p("te va", "~te va a~ / _*rentar*_", pos=(.5, .67), zoom=1.10),
    e("final-h5", "lo vas", "lo+vas+a+pagar | _*encantado*_", usa="final", pos=(.5, .165))], titulo=dict(letra="trabaja como / _*3 personas*_", hasta=1.21))
