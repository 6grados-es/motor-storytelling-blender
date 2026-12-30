"""Mil clientes que no existen. Mundo: un palacio imposible lleno de gente de lejos y sin cara; el único color vivo es el rojo, que es siempre lo tuyo (la caja, la tienda, el jamón)."""
from guion import E, P, Video

arregla = lambda ws, h: [dict(w, p={"80": "80.000", ".000": ""}.get(w["p"], w["p"])) for w in ws if w["p"] != ".000"]
V = Video(__file__, arregla)
V.material = "palacio"
V.tono = (1.05, .80, -.02, .74)  # luz, saturación, calor y gama: como en los otros sitios, pero con más color, que aquí el vivo es el rojo
V.musica = {}  # se reparten solas de canciones/
V.se_lee = ("caro",)  # la cifra escrita en el suelo: al multiplicar no se voltea
V.escrito = {'caro': '500 euros'}  # lo que ya se lee escrito dentro de la escena: no se repite en la letra
# está de pie ante el ladrillo: no hay mesa, así que V.mesa no se pone
ARR, ABA = (.5, .20), (.5, .585)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(1, [
    e("tunel", 0, "tienes que _ver_", titulo=(.5, .40), suena=[("soplo", 0.0, -17)]),
    p("esto", "_esto_ | un _estudiante_ / _chino_"),
    e("estudiante", "sacó", "~sacó una~ | _herramienta_ / de _*IA*_"),
    p("que es", "que+es una / _*locura*_", zoom=1.12)], titulo=dict(letra="si tienes un _*negocio*_", tam=84, hasta=1.38))

V.cuerpo([
    e("estrellas", 0, "~ya tiene~ más de / _*80.000*_ | _estrellas_"),
    p("en", "~en~ _GitHub_"),
    e("red", "red", "_red social_ / entera", pos=(.5, .285)),
    e("baldosas", "la llena", "~la llena de~ _personas_ | _*inventadas*_"),
    p("que comentan", "~que~ comentan | sobre tu / _*producto*_ | ~por ejemplo~"),
    e("japon", "quieres", "~quieres abrir una tienda de~ _*jamón*_ | en _*Japón*_", pos=(.47, .76)),
    p("pues", "~pues~ genera"),
    e("mil", "mil", "_*mil*_ / japoneses", usa="tunel", pos=(.5, .40)),
    e("hornacinas", "distintas", "~distintas~ _*edades*_ | _gustos_", pos=(.5, .33)),
    p("costumbres", "~y~ _costumbres_ | ~y a todos les~", zoom=1.08),
    e("teatro", "enseña", "~enseña tu tienda,~"),
    e("caro", "uno", "~uno dice~ 500 euros | por+un / _jamón_", pos=(.23, .34)),
    p("es muy", "es+muy / _*caro*_ | y…"),
    p("otro", "~otro dice~ me / _*encanta*_ | ~el jamón,~", zoom=1.14, pos=(.5, .63)),
    e("cola", "estaba", "~estaba~ _esperando_ | ~que abran una tienda~"),
    e("todos", "así", "~así con~ | _*mil*_ / de ellos", funcion="espejo"),
    p("al", "~al final~ | te", zoom=1.06),
    e("informe", "un informe", "hace un / _*informe*_ | ~cuántos de ellos~", pos=(.5, .165)),
    e("reparto", "comprarían", "_comprarían_ | ~y~ los que / _*no*_", pos=(.5, .165)),
    p("por qué", "por _*qué*_ | ~no lo harían~"),
    p("Y lo", "~y~ lo _mejor_ | de+todo | ~es que~ | tú puedes", zoom=1.12, pos=(.5, .66)),
    e("entrar", "entrar", "_*entrar*_ | ~a los clientes que más~"),
    p("te llaman", "~te~ llaman / la _atención_ | y…", zoom=1.06, pos=(.5, .64)),
    e("entrevista", "entrevistarlos", "_*entrevistarlos*_ | ~personalmente~", suena=[("silencio", 0.0, .5), ("giro", .05)]),
    p("Comenta", "comenta / _*clientes*_ | ~y te paso~ cómo / _usarlo_", empuje=.02)])

V.hook(2, [
    e("reparto-h2", 0, "", usa="reparto", titulo=(.5, .165), suena=[("soplo", .1, -20)]),
    p("sabes", "~no sabes si~ | ~lo vas a~ | _*vender*_ o"),
    e("resuelve", "Eso", "_*no?*_ | ~eso lo~ _resuelve_ | la _*IA*_", usa="tunel", pos=(.5, .40)),
    p("con", "~con~ esta / _herramienta_", zoom=1.1, pos=(.5, .615))], titulo=dict(letra="¿vas+a+sacar / un _*producto*_ y…", tam=78, hasta=1.32))

V.hook(3, [
    e("japon-h3", 0, "~¿qué pasaría~ | ~si abres una~ | ~tienda de~", titulo=(.47, .78), usa="japon"),
    p("Un estudiante", "~un~ _estudiante_ | _chino_ hizo"),
    e("estudiante-h3", "una herramienta", "_una+herramienta_ / de _*IA*_ | que", usa="estudiante"),
    p("lo", "lo / _*predice*_", zoom=1.12)], titulo=dict(letra="_*jamón*_ en _*Japón?*_", tam=84, hasta=2.33))

V.hook(4, [
    e("teatro_caja", 0, "", titulo=(.5, .368), suena=[("soplo", 0.0, -18)]),
    p("tu", "~tu siguiente~ | _*producto*_ va"),
    e("reparto-h4", "funcionar", "a _*funcionar*_ / _o+no_", usa="reparto", pos=(.5, .165))], titulo=dict(letra="la IA puede / _*predecir*_", tam=84, hasta=1.36))

V.hook(5, [
    e("estrellas-h5", 0, "", titulo=(.5, .19), usa="estrellas", suena=[("soplo", .05, -18)]),
    p("un estudiante", "pero un _estudiante_ | _chino_"),
    e("estudiante-h5", "hizo", "~hizo un~ | _producto_ / con _*IA*_", usa="estudiante"),
    p("para", "~para que puedas~ _*preguntarle*_"),
    e("mil-h5", "mil", "a _*mil*_ / clientes | ~en~ _simultáneo_", usa="tunel", pos=(.5, .40))], titulo=dict(letra="nadie habla / de _*esto*_", tam=84, hasta=1.04))
