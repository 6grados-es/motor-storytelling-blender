"""Lo que cuesta la IA y lo que devuelve. Mundo: un palacio imposible de piedra clara y luz de tarde, con monedas doradas (PLAN.md)."""
from guion import E, P, Video

arregla = lambda ws, h: [dict(w, p={"IVA": "IA"}.get(w["p"], w["p"])) for w in ws]
V = Video(__file__, arregla)
V.material = "palacio"
V.tono = (1.05, .60, -.02, .74)  # luz, saturación, calor y gama: los sitios salen de Blender muy naranjas y oscuros; así quedan como los de la referencia
V.cara_primero = True  # NO LO COPIES: es de antes de la norma del segundo 0. Hoy todo arranque abre con una escena
V.mesa = (.855, .972)  # el borde de la mesa en el bruto: por encima, la pared se desenfoca
V.se_lee = ("doscientos", "doscientos_cerca", "proyector", "diapos")  # se lee algo dentro (el 200, las gráficas que suben): al multiplicar no se voltean
V.escrito = {'doscientos_cerca': '200 euros'}  # lo que ya se lee escrito dentro de la escena: no se repite en la letra
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .25), (.5, .585)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    p(0, "es+que | te+han dicho que", empuje=.03),
    e("doscientos", "200€", ""),
    p("pero", "~pero es que~ es / _*mentira*_", zoom=1.14),
    e("setecientos", "Nosotros", "~Nosotros~ pagamos / _*700*_", suena=[("fichas", .15, -20)]),
    p("agradecidos", "_agradecidos_ ~con la vida~", zoom=1.08),
    e("trabajo", "porque", "~porque~ te / _ahorra_ | mucho / _*trabajo*_"),
    p("Pero", "~Pero tienes que~ aprender"),
    e("rentable", "cómo", "~cómo hacerla~ / _*rentable*_")], titulo=dict(letra="_*200 €*_ / es _caro_", queda=0))

V.cuerpo([
    p(0, "te / _cuento_ | ~en qué se nos va a nosotros~"),
    e("paginas", "1.", "*1* | páginas / _*web*_ | ~Todas las que hacemos para nosotros,~"),
    e("medida", "para nuestros", "~para nuestros~ | _clientes_ | ~y todas~ | a / _*medida*_", pos=(.30, .20)),
    e("bobinas", "2.", "*2* | _*vídeos*_ | ~Editamos más de~ _*500 vídeos*_ | al / _mes_"),
    p("Un editor", "~Un editor,~ el más / _barato_"),
    e("diez", "te cobra", "~te cobra~ _*10 €*_ | por / _vídeo_"),
    p("pues", "~pues~ saca / _números_", zoom=1.1),
    e("cincomil", "Serían", "~Serían~ _*5.000 €*_ | ~en vídeos~"),
    p("que nos", "~que nos incluye~ la / _suscripción_ | ~de IA en el precio~"),
    e("diapos", "3.", "*3* | _*presentaciones*_ | ~para los clientes~"),
    e("proyector", "Todos", "todos / los días | ~salen~ *2* | *3* | *4* | _slides_ | ~para nuestros clientes~"),
    e("lupa", "Y 4.", "~Y~ *4* | ~Lo que~ _no se ve_ | ~no se ve de~ _*investigar*_ | ~a fondo temas~"),
    e("cartas", "Contesta", "contesta / _mensajes_", pos=(.5, .152)),
    e("abaco", "automatiza", "_automatiza_ / procesos"),
    p("Es una", "es una / _*locura*_", zoom=1.12),
    e("partecita", "Y eso", "~Y eso es solo~ una / _*partecita*_ | ~de lo que hacemos con ella~", suena=[("silencio", 0.0, .5), ("giro", "partecita")]),
    p("Si es que", "~Si es que~ estás / _pagando_"),
    e("doscientos_cerca", "200", "~200 euros y te parece~ _*caro*_", pos=(.35, .25)),
    p("Es que", "~Es que~ no le estás | sacando / _*provecho*_", zoom=1.1),
    e("sueltos", "Esto", "~Esto es que tienes~ tus / _agentes_ | _*mal*_ / configurados", pos=(.5, .152)),
    e("equipo", "Y no", "~Y no están hechos~ como / un _*equipo*_ | ~de agentes~", suena=[("peso", "equipo", -15)]),
    p("Para", "~Para realmente~ quitarte / _trabajo_ | ~Y si quieres~ aprender / más | ~sobre~ _IA_ | _humana_ | segura | ~y~ efectiva | _*sígueme*_", empuje=.02)])

V.hook(2, [
    p(0, "", empuje=.03),
    e("setecientos-h2", "700", "", usa="setecientos"),
    p("y esto", "y+esto es | lo+que+nos / _*hace*_", zoom=1.1)], titulo=dict(letra="_*700 €*_ / en IA", queda=0))
V.hook(3, [
    p(0, "", empuje=.03),
    e("bobinas-h3", "500", "", usa="bobinas"),
    p("Nosotros", "nosotros / _pagamos_"),
    e("setecientos-h3", "700", "_*700 €*_ | ~a la IA~", usa="setecientos"),
    p("nos", "~nos lo edita~ todo | ~y estamos~ / _*contentísimos*_", zoom=1.08)], titulo=dict(letra="editar / _*500 vídeos*_", queda=0))
V.hook(4, [
    p(0, "", empuje=.03),
    e("dibujitos", "para", ""),
    p("nosotros", "~nosotros le~ pagamos | _*700 €*_"),
    e("bobinas-h4", "nos edita", "~nos edita~ _*500 vídeos*_", usa="bobinas"),
    p("y estamos", "~y estamos~ más / _*felices*_", zoom=1.1)], titulo=dict(letra="_*200 €*_ / _dibujitos_", hasta=2.72))
V.hook(5, [
    p(0, "la+gente | no es _consciente_ | de+lo que puede | _obtener_", empuje=.03),
    e("doscientos-h5", "200", "al mes en+IA", usa="doscientos")], titulo=dict(letra="pagando / _*200 €*_", hasta=4.23))
