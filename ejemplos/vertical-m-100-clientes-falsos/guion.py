"""Mil clientes de madera. Mundo: una mesa de nogal de noche, cientos de clientes de madera sin pintar que salen de un portátil, y lo único rojo es tu producto: una caja con cinta de latón."""
from guion import E, P, Video

BIEN = {1: {"ella,": "IA,"}, 2: {}, 3: {}, 4: {}, 5: {}}
arregla = lambda ws, h: [dict(w, p=BIEN[h].get(w["p"], w["p"])) for w in ws]

V = Video(__file__, arregla)
V.material = "madera"
V.mesa = (.738, .871)  # el borde de la mesa en el bruto; a la izquierda, algo más arriba, para que el portátil quede nítido
V.se_lee = ("signo",)  # la interrogación y el visto: al multiplicar no se voltean
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .22), (.5, .62)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

# La espalda: el producto entra a toda prisa entre la gente, frena en el tercer «para» y todos se dan la vuelta y se van.
V.hook(1, [
    e("espalda", 0, "para para para | si+tienes", titulo=(.5, .19), suena=[("peso", .50)]),
    p("ni se", "ni+se+te / _*ocurra*_ | sacarlo / _todavía_ | primero / _prueba+esto_ / hay")], titulo=dict(letra="otro _*producto*_ / en mente", hasta=1.98))
# La riada: del portátil salen clientes sin parar, hacia la cámara.
V.hook(2, [
    e("riada", 0, "", titulo=(.5, .19)),
    p("antes", "antes de / _*lanzar*_ | el _producto_", empuje=.03)], titulo=dict(letra="quién te / va+a _*comprar*_", hasta=1.92))
# El corro: desde el suelo, pegados al producto, y todos asomados encima.
V.hook(3, [
    e("corro", 0, "mira antes | de lanzar | el producto | ya", titulo=(.5, .19)),
    p("puedes", "ya puedes / _saber_ | qué _*pegas*_ | ~te van a poner~", empuje=.03)], titulo=dict(letra="qué _*pegas*_ / te ponen", hasta=1.48))
# El signo: desde arriba, los clientes corren hasta formar una interrogación, y se deshace en un «sí».
V.hook(4, [
    e("signo", 0, "alguien acaba | de hacer | con IA | una forma | de", titulo=(.5, .17)),
    p("saber", "saber | si+tu / _producto_ | se+va a / _*vender*_", empuje=.03)], titulo=dict(letra="¿se va a _*vender?*_", hasta=2.10))
# Sin cara: mil clientes de espaldas que se vuelven, y no tienen cara.
V.hook(5, [
    e("sincara", 0, "", titulo=(.5, .19)),
    p("si tu", "si+tu / _producto_ | le _*gusta?*_ | ~solo que son~"),
    e("sincara-h5", "clientes", "clientes / _*ficticios*_", usa="sincara", desde=.95)], titulo=dict(letra="mil clientes / _*ficticios*_", hasta=2.32))

V.cuerpo([
    e("coge", 0, "hay un / _*skill*_ | ~que~ | coge tu / _producto_ | y", pos=(.5, .185)),
    e("red", "te monta", "~te monta~ una / _red social_ | _*falsa*_", pos=(.5, .165)),
    p("llena de", "llena de / _clientes_ | _*inventados*_"),
    e("tipos", "Miles", "_*miles*_ | ~cada uno tiene~ su _edad_ | su _trabajo_ | o su / _forma_ | de _gastar_"),
    p("Y a", "y+a _*todos*_ | los pone"),
    e("opinan", "opinar", "a _*opinar*_ | ~sobre tu producto~", pos=(.5, .19)),
    p("Unos", "unos te / _dirán_ | que lo / _*comprarán*_"),
    e("caro", "otros", "otros / _dirán_ | que es / _*caro*_ | no lo / _necesitan_", pos=(.36, .19)),
    p("Y al", "y+al / _final_ te", zoom=1.08),
    e("informe", "un informe", "hace un _*informe*_ | con _todo_ | lo+que han dicho", pos=(.45, .778)),
    p("estos", "estos _miles_ | de _clientes_ | y+aquí | viene lo / _*bueno*_ | tú", pos=(.5, .65)),
    e("uno", "puedes", "puedes / _preguntarle_ | _*uno*_ por _*uno*_ | ~a los~", pos=(.46, .19)),
    p("clientes", "a los / _clientes_ | que+más | te / _interesen_"),
    e("porque", "Por qué", "por qué | lo _compraron_ | o"),
    p("por qué", "por qué / _*no*_ | compraron / tu _producto_ | así+vas a / _saber_"),
    e("pegas", "las objeciones", "las / _*objeciones*_ | ~que+le~ | ~va a salir~ | ~a tu producto~"),
    p("antes", "antes de | _siquiera_", pos=(.5, .68)),
    e("lanza", "lanzarlo", "_*lanzarlo*_ | al _mercado_ | y+si tiene / _sentido_ | _sacarlo_ / o _*no*_", pos=(.5, .17), suena=[("giro", .12), ("peso", "no")]),
    p("Y si quieres", "y+si quieres | aprender / más | sobre / _*IA*_", empuje=.02),
    e("humana", "humana", "_humana_ | _sencilla_ | y _segura_", pos=(.5, .19)),
    p("sígueme", "_*sígueme*_", zoom=1.08)])
