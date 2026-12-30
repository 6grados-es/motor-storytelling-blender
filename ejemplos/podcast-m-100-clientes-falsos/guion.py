"""Mil clientes de papel. Mundo: una mesa de cemento gris, gente recortada en cartulina, bocadillos de cómic y un espejo negro."""
from guion import E, P, Video

BIEN = {1: {"80": "80.000", ".000": "", "IAC.": "IA."}, 2: {}, 3: {}, 4: {}, 5: {}}
arregla = lambda ws, h: [dict(w, p=BIEN[h].get(w["p"], w["p"])) for w in ws if BIEN[h].get(w["p"], w["p"])]

V = Video(__file__, arregla)
V.material = "papel"
V.cara_primero = True  # NO LO COPIES: es de antes de la norma del segundo 0. Hoy todo arranque abre con una escena
V.mesa = (.818, .938)  # el borde de la mesa en el bruto: por encima, la pared se desenfoca
V.se_lee = ("caro", "estrellas")  # los tres euros y el logo de GitHub: al multiplicar no se voltean
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .25), (.5, .585)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    p(0, "", empuje=.03),
    e("espejo", "predijo", "en _*2017*_ | ya", titulo=(.5, .27, 58))], titulo="_*Black Mirror*_ / predijo esto")

V.cuerpo([
    e("estrellas", 0, "tiene más de / *80.000* | _estrellas_ / en GitHub", suena=[("fichas", .15, -19)]),
    p("lo que hace", "lo+que hace | es+crear"),
    e("red", "una red", "una _red social_ | _*falsa*_", pos=(.5, .19)),
    e("multitud", "con miles", funcion="multitud_", l="con _*miles*_ | de personas"),
    e("tipos", "de todo", "de todo tipo | de _*edad*_ | de todo tipo | de _*lugares*_ y", pos=(.5, .20)),
    p(9.27, "todo el / _mundo_", zoom=1.12),
    e("comentan", "comenta", "~comenta sobre~ tu _*producto*_", pos=(.5, .19)),
    p("imagínate", "imagínate / que vas a", zoom=1.08),
    e("tienda", "abrir", "abrir | una _tienda_ | de disfraces | para _*perros*_", pos=(.5, .132)),
    p("pues", "pues te crean"),
    e("perfiles", "miles", "_*miles*_ | de perfiles | distintos | de+posibles / _clientes_", pos=(.5, .20), queda=.45),
    p("y empiezan", "y empiezan | a _comentar_", zoom=1.1),
    e("dino", "¡Ey!", "¡ey! | ese me _gusta_ | que+mi perro | sea+un / _*dinosaurio*_", pos=(.5, .152)),
    e("caro", "demasiado", "demasiado / _*caro*_ | ~ese disfraz~", pos=(.66, .20)),
    e("favorito", "mi disfraz", "mi disfraz / _*favorito*_ | es+este", pos=(.5, .175)),
    e("avalancha", "y miles", "y _miles_ | y _miles_ | y _*miles*_ | ~de comentarios~", suena=[("papel", .15, -17)]),
    p(25.97, "luego tú / _analizas_ | toda esa / información"),
    p(27.54, "y+si | es+que / algún", zoom=1.28),
    e("compra", "comprador", "comprador | te _*compra*_ | luego el producto | _ficticio_", pos=(.5, .152), suena=[("campana", .25, -22)]),
    e("entrevista", "le puedes", "le puedes / _*entrevistar*_", pos=(.5, .20)),
    p("para entender", "para entender / _bien_", zoom=1.08),
    e("ideal", "cuál", "cuál sería | el _cliente_ / _*ideal*_ | ~de tu producto~", pos=(.5, .165), suena=[("silencio", "ideal", .6), ("papel", "ideal", -18)]),
    e("estudiante", "Esto", "esto lo hizo | un _estudiante_ / chino | utilizando / la _*IA*_", pos=(.5, .20)),
    p("Y si quieres", "y+si quieres | aprender / más | ~sobre~ inteligencia / _artificial_", empuje=.02),
    e("cadena", "de forma", "de forma / _*humana*_", pos=(.5, .20)),
    p("y sencilla", "y sencilla | _*sígueme*_", zoom=1.08)])

V.hook(2, [
    p(0, "mis+clientes", empuje=.03),
    e("destrozo", "destrozaron", "", suena=[("papel-posa", .24, -14), ("papel", .5, -17)])], titulo="me / _*destrozaron*_ / la idea")
V.hook(3, [
    p(0, "", empuje=.03),
    e("oleada", "probar", ""),
    p("gracias", "gracias / a+la _*IA*_", zoom=1.1),
    e("nuca", "Esto", "esto lo hizo | un _estudiante_ / chino", pos=(.5, .20))], titulo=dict(letra="clientes / _*falsos*_", queda=0))
V.hook(4, [
    p(0, "", empuje=.03, abre=9),
    e("espejo-h4", "creó", "", usa="espejo", titulo=(.5, .27, 58)),
    p("hoy", "hoy+un / _estudiante_ chino | la _*hizo*_", zoom=1.12)], titulo="_*Black Mirror*_ / en 2017")
V.hook(5, [
    p(0, "un+estudiante | chino creó", empuje=.03, abre=10),
    e("oleada-h5", "miles", "_*miles*_ | de clientes / _*falsos*_ | con+la _IA_ | y", usa="oleada"),
    p(3.03, "le+dieron"),
    e("millones", "4", "_*4+millones*_ / de euros", pos=(.5, .20), suena=[("montaña", .35, -17)]),
    p("en 24", "~en~ _*24+horas*_", zoom=1.12)], titulo=dict(letra="le dieron / _*4+millones*_", hasta=1.10))
