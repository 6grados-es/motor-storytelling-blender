"""Un bot de WhatsApp que se monta en seis piezas. Mundo: una mesa de nogal con luz de ventana, clientes de haya y un autómata de madera y latón. Un solo color vivo: el azul de la camiseta, del cerebro y de los ojos."""
from guion import E, P, Video

BIEN = {0: {"hacer@48.04": "ser", "a@51.16": "IA"}, 2: {"C.": "seis."}}


def arregla(ws, h):
    """Lo que la transcripción oyó mal. `palabra@segundo` si se repite."""
    q = BIEN.get(h, BIEN[0])
    return [dict(w, p=q.get(f"{w['p']}@{w['t']:.2f}", BIEN[0].get(f"{w['p']}@{w['t']:.2f}", q.get(w["p"], w["p"])))) for w in ws]


V = Video(__file__, arregla)
V.material = "madera"
V.mesa = (.822, .885)  # el borde de la mesa en el bruto: por encima, la pared se desenfoca
V.musica = {}  # se reparten solas de canciones/
V.escrito = {"ojos": "a", "final": "IA"}  # el transcriptor partió «IA» en dos («instálale a la IA ojos», «más IA humana»): aquí se calla el trozo que sobra, para que «IA» se lea una sola vez
V.se_lee = ("teclas", "reloj", "vendedor")  # llevan números: al multiplicar no se voltean
ARR, ABA = (.5, .22), (.5, .585)  # la base de la primera línea: arriba en las escenas, en la garganta cuando sale la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.sobran = ('espaldas',)  # rodada y fuera de la lista: el hook que la abría lleva otra más fuerte
# Los cinco arranques: una escena distinta cada uno, ya en marcha en el primer fotograma, y después su cara.
V.hook(1, [
    e("revienta", 0, "~no uses la IA~ con / _WhatsApp_", titulo=(.5, .175), suena=[("peso", .02, -14)]),
    p("te haces", "más / _*daño*_", zoom=1.1)], titulo=dict(letra="no uses / la _*IA*_", hasta=.82))
V.hook(2, [
    e("monta", 0, "", titulo=(.5, .165), suena=[("clic", "WhatsApp")]),
    p("Sigue", "estos / _pasos_ | ~y~ tu _IA_ | ~cerrará~ | _*ventas*_ / ~por WhatsApp~", zoom=1.06, pos=(.57, .585))], titulo=dict(letra="montar tu / _*propio+bot*_", hasta=2.46))
V.hook(3, [
    e("humano-h3", 0, "¿sabes | tus clientes", usa="humano", titulo=(.5, .165), suena=[("madera", .30, -17)]),
    p("compran", "~compran~ | por / _WhatsApp_?", zoom=1.1, pos=(.5, .63))], titulo=dict(letra="¿por+qué / _*no+te*_ _*compran*_?", hasta=1.36))
V.hook(4, [
    e("escribe", 0, "~sí sí sí~ | es+que | al", titulo=(.5, .15)),
    p("cliente", "cliente | ~que te dejó~ | en / _*visto*_"),
    e("vendedor-h4", "hacerle", "hacerle / _seguimiento_", usa="vendedor", desde=.40),
    p("cerrar", "cerrar / la _*venta*_", zoom=1.12)], titulo=dict(letra="tu bot puede / _*escribirle*_", hasta=2.06))
V.hook(5, [
    e("cero", 0, "", titulo=(.5, .165), suena=[("caida", 1.02)]),
    p("Si no", "~Si no me puedes resolver el problema~ es / _*cero*_", zoom=1.06)], titulo=dict(letra="_*nota*_ a / tu _*bot*_", hasta=1.78))

V.cuerpo([
    e("pregunta", 0, "~Te escriben~ | ¿cuántas / _*tallas*_ | ~de camiseta te quedan?~"),
    p("Tu", "tu / _WhatsApp_"),
    e("teclas", "pulsa", "pulsa / _*1*_ | ~para servicio técnico~"),
    p("pulsa", "pulsa / _*2*_ | ~para envíos,~ pulsa / _*3*_ | ~para facturas~", zoom=1.05),
    p("Eso", "~Eso~ no / _*funciona*_", zoom=1.3, pos=(.57, .655)),
    e("espaldas-c", "el cliente", "~el cliente~ | _*se va*_ | ~con otro así~", usa="espaldas"),
    p("Te", "~Te faltan estas~ _*6*_ / _piezas_", empuje=.025),
    e("cerebro", "Primero", "_primero_ | ~conéctalo a~ | una / _*IA*_", pos=(.215, .16), suena=[("prende", "IA", -17)]),
    p("que", "~que~ lea la / _pregunta_ | ~que conteste~", zoom=1.08),
    e("habla", "como", "~como si fuera~ una / _persona_"),
    p("sin", "sin / _*menús*_ | _segundo_ | ~dale~"),
    e("catalogo", "el catálogo", "~el~ _catálogo_ | ~de tus~ _precios_ | y _stock_", pos=(.46, .83)),
    p("para que", "~para que sepa qué~ | qué / _ofrecer_", zoom=1.12),
    e("jaula", "Y dile", "~Y dile~ | que no / _se+salga_ | ~de ahí~"),
    e("ojos", "Tercero", "_tercero_ | ~instálale~ | a+la IA | _*ojos*_"),
    p("que pueda", "~que pueda~ ver las / _*fotos*_ | ~y si es que le envía~", zoom=1.05),
    e("inventario", "a un cliente", "~a un cliente una foto, puede encontrar el producto en~ | tu / _*inventario*_", queda=.2),
    p("Cuarto", "_cuarto_ | ~que haga~ / _*seguimiento*_", pos=(.5, .655), zoom=1.1),
    e("escribe-c", "que si", "~que si le interese el producto~ | le+vuelva / ~a~ _escribir_ | ~haciéndole~", usa="escribe"),
    p("seguimiento", "~seguimiento~ | _*ojo*_ | ~que WhatsApp solo te da~", pos=(.5, .635), empuje=.02),
    e("reloj", "24", "_*24 horas*_ | ~para volver a escribir~"),
    p("a una persona", "~a una persona~ | _quinto_ | ~que sepa~ cuándo / _*parar*_", zoom=1.14),
    e("revienta-c", "Cuando", "~Cuando detecta algo que~ se le va | ~de~ las / _manos_", usa="revienta", suena=[("peso", .02, -15)]),
    e("humano", "que llame", "~que llame~ | ~a~ un / _*humano*_ | ~automáticamente~", suena=[("campana", .13, -20)]),
    p("Y sexto", "~y~ _sexto_ | ~que guarde~"),
    e("archivo", "toda", "~toda~ la / _información_ | ~para seguir~"),
    p("entrenando", "~entrenando a los agentes~ | y que / _*mejore*_", zoom=1.08),
    e("monta-c", "Con", "~Con~ estas / _*seis*_", usa="monta", desde=1.50),
    p("WhatsApp", "~tu WhatsApp pasa~ | a+ser un / _menú_"),
    e("vendedor", "de opciones", "~de opciones~ | a un / _*vendedor*_"),
    p("Y si quieres", "~Y si quieres~ aprender / _más_ | _*IA*_", empuje=.02, pos=(.5, .635)),
    e("final", "IA humana", "_humana_ | _sencilla_ | y _segura_", pos=(.45, .785)),
    p("sígueme", "_*sígueme*_", pos=(.61, .585))])
