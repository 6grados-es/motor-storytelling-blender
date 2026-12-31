"""El principio de un vídeo de ejemplo, para probar el motor en otros ordenadores."""
from guion import E, P, Video

BIEN = {"4": "cuatro", "Claudias": "Claudes", "Claudia?": "Claude?", "Claudio": "Claude", "Cloud?": "Claude?", "Cloud": "Claude", "Claude?": "Claude?"}
arregla = lambda ws, h: [dict(w, p=BIEN.get(w["p"], w["p"])) for w in ws if BIEN.get(w["p"], w["p"])]
V = Video(__file__, arregla)
V.material = "papel"
V.musica = {}
ARR, ABA = (.5, .20), (.5, .63)
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})
V.hook(1, [
    e("puerta", 0, "", titulo=(.5, .19), suena=[("giro", 0.0)]),
    p("existen", "existen | _*cuatro*_ / _Claudes_ | dentro de / _*Claude*_", empuje=.03)], titulo=dict(letra="a que+no / _*sabes*_ que", hasta=1.10))
V.cuerpo([
    e("cuatro", 0, "Claude tiene | _*cuatro*_ / _modelos_", suena=[("papel-posa", .10, -17)]),
    p("imagínatelo", "imagínatelo | como / _*personas*_", pos=(.5, .65)),
    p("Haiku", "_*Haiku*_ | es un / _chaval_ | de _15+años_", zoom=1.1)])
