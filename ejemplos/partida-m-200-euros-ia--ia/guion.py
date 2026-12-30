"""Lo que se paga al mes por la IA son sueldos. Mundo: la mesa de cemento gris y gente recortada en cartulina. Naranja, solo la IA (el jefe y sus agentes, como el muñeco que él enseña); las personas, crema."""
from guion import E, P, Video

arregla = lambda ws, h: ws
V = Video(__file__, arregla)  # sin V.mesa: está de pie delante de una pared de ladrillo
V.material = "papel"
V.musica = {}  # se reparten solas de canciones/
V.se_lee = ("reloj", "marcha", "torre", "plataformas", "noticias", "atril", "mensajes")  # el €, las gráficas que suben y el reloj que va hacia atrás: al multiplicar no se voltean
ARR, ABA = (.5, .20), (.5, .585)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("reloj", 0, "", titulo=(.5, .19, 92)),
    p("depende", "~depende de cuántas~ _*horas*_ | ~te~ _ahorre_", empuje=.03)], titulo=dict(letra="no es una / _*suscripción*_", hasta=1.98))
V.hook(2, [
    e("oficina", 0, "", titulo=(.5, .17)),
    p("trabajando", "_trabajando_ | ~en~ mi _*Mac*_", empuje=.03)], titulo=dict(letra="un equipo / de _*agentes*_", hasta=1.52))
V.hook(3, [
    e("tijeras", 0, "", titulo=(.41, .18), suena=[("papel", "quitar", -15)]),
    p("pero", "~pero~ hay una / _*mentira*_", empuje=.03)], titulo=dict(letra="van a quitar / _*trabajos*_", hasta=2.18))
V.hook(4, [
    e("espiral", 0, "", titulo=(.5, .17)),
    p("600", "_*600+euros*_ | al / _mes_ | ~en~ _IA?_", empuje=.03, pos=(.5, .63))], titulo=dict(letra="¿cuántos / _*agentes*_", hasta=1.16))
V.hook(5, [
    e("marcha", 0, "", titulo=(.5, .19)),
    p("cuando", "~cuando sabes cómo~ _*mandarle*_ | tareas", empuje=.03)], titulo=dict(letra="se pagan / _*solos*_", hasta=1.2))

V.cuerpo([
    e("torre", 0, "~yo pago~ _*600*_ | ~de~ _Claude_ | ~y~ _*100*_ | ~de~ _ChatGPT_", suena=[("ficha", "100", -18)]),
    p("700", "_*700+euros*_ | al / _mes_"),
    p("y no", "~y no lo apunto~ como / _software_", zoom=1.12),
    e("plataformas", "y no es", "~y no es~ | ~un gasto~ | ~de~ _plataformas_", suena=[("papel-posa", .55, -17)]),
    e("marcha-c", "es un gasto de sueldos", "~es un gasto de~ _*sueldos*_", usa="marcha"),
    p("porque", "~porque tengo~ un equipo / _entero_"),
    e("oficina-c", "trabajando", "~trabajando para mí~ | desde mi / _*Mac*_", usa="oficina", pos=(.5, .165)),
    p("este es", "~este es~ / _*Jarvis*_ | el _jefe_ | ~de operaciones~", pos=(.655, .575)),
    e("reparto", "le tiro", "cualquier / _tarea_ | ~y la~ reparto | ~entre los~ _*agentes*_", pos=(.5, .152)),
    p("cada", "cada / _mañana_ | ~un agente prepara~", zoom=1.06, pos=(.5, .705)),
    e("noticias", "las noticias", "~las~ _*noticias*_ | de _IA_ | ~más importantes~"),
    e("videos", "otro ha", "~otro ha editado~ _decenas_ | ~de~ _*vídeos*_"),
    p("y otro hace", "~y otro hace las~"),
    e("atril", "presentaciones", "_*presentaciones*_ | ~para los clientes~", pos=(.5, .17)),
    p("otro hace", "~otro hace~ _*informes*_", zoom=1.08),
    e("mensajes", "otro responde", "~otro responde al~ _*WhatsApp*_ | ~otro al~ _*correo*_", pos=(.5, .152)),
    p("y así", "~y así todo~ | lo que / se hace"),
    e("oficina-d", "un ordenador", "~un ordenador~ ya lo / _hacen_ | mis / _*agentes*_", usa="oficina", pos=(.5, .165)),
    p("y ahora", "~y ahora~ _piensa_ | cuánto / te _costaría_", zoom=1.1),
    e("roles", "una persona", "una / _*persona*_ | ~en~ cada / _uno_ | ~de esos roles~"),
    e("balancin", "porque con", "~porque con~ _*700+euros*_ | ~no pagas~ una / _*nómina*_", suena=[("peso", "nómina", -16)], pos=(.5, .17)),
    p("pero eso", "~pero eso no significa~ | que no / _necesites_", pos=(.5, .63)),
    e("roles-c", "contratar", "_*contratar*_ | ~a gente~ | ~solo que~", usa="roles"),
    p("tu equipo", "tu equipo / _*humano*_ | ~pasa~", zoom=1.08),
    e("rueda", "de hacer tareas repetitivas", "~de hacer~ | tareas / _*repetitivas*_ ~a~", pos=(.5, .17)),
    p("hacer tareas humanas", "~hacer~ tareas / _*humanas*_", zoom=1.12),
    e("cadena", "conectar", "_*conectar*_ ~con gente~"),
    e("mostrador", "vender", "_*vender*_ | atención / ~al~ _cliente_", pos=(.5, .17)),
    p("y las cosas", "~y las cosas que~ | realmente / _importan_ | ~y necesitan~"),
    e("delante", "una persona delante", "~una persona~ delante / ~de~ _*otra*_"),
    p("y si", "~y si quieres~ | _aprender_ / más _IA_ | ~de~"),
    e("cadena-c", "forma", "forma / _*humana*_", usa="cadena"),
    p("sencilla", "_sencilla_ | ~y~ segura | _*sígueme*_", empuje=.02)])
