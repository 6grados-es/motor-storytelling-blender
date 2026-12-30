"""Tu primer agente IA en 1 minuto (la reedición del 22C, con la misma grabación que el 111). Mundo: cartulina recortada, de noche. Los agentes son clauditos de papel haciendo lo que se dice (el autor, 27-12-2026: «la versión de papel, que es la más guapa que hay»). Un solo color vivo: el naranja de Claude."""
from guion import E, P, Video

BIEN = {0: {"Cloud": "Claude", "ChagPT": "ChatGPT", "portátil": "portátil.", "2,": "dos,", "la@36.78": "el", "gente@36.92": "agente", "por@32.90": "para", "La@33.42": "", "Que@26.68": "que", "descargada": "descargada."},
        1: {}, 2: {}, 3: {"4": "cuatro"}}
# lo que oyó pegado o a destiempo: [(palabra del corte, [(palabra, principio, final)…])]
PARTE = {"Paso": [("paso", 14.62, 14.84)], "CloudWallChagPT": [("Claude", 49.26, 49.56), ("o", 49.60, 49.70), ("ChatGPT", 49.72, 50.22)], "aprendería": [("aprender", 55.52, 55.86), ("IA", 55.88, 56.06)]}


def arregla(ws, h):
    """Lo que la transcripción oyó mal. `palabra@segundo` si se repite."""
    q, L = {**BIEN[0], **BIEN.get(h, {})}, []
    for w in ws:
        if h == 1 and 5.2 < w["t"] < 8.8:  # la pregunta del cliente, que se quita (V.quita)
            continue
        elif w["p"] in PARTE:
            L += [dict(w, p=p, t=a, f=b) for p, a, b in PARTE[w["p"]]]
        else:
            p = q.get(f"{w['p']}@{w['t']:.2f}", q.get(w["p"], w["p"]))
            if p:
                L.append(dict(w, p=p))
    return L


V = Video(__file__, arregla, corte="vertical-t1-009")
V.mesa = (.985, .925)  # la tapa del portátil, abajo del todo: por encima, la pared de ladrillo se desenfoca
V.primera, V.callada, V.receta = 3, None, 4  # solo el gancho 3, el que se publicó, con los cambios que llevaba (receta 4: espejo, 1,12 de velocidad y 0,92 de saturación)
V.material = "papel"
V.quita = [(5.3667, 8.8333)]  # fuera la pregunta del cliente («vale, ¿y por dónde empiezo?»): del gancho, directo a la respuesta (el autor, 27-12-2026). La voz calla del todo en los dos sitios
V.se_lee = ("descarga", "pestana", "zona", "accion")  # llevan logos o la app: al derecho aunque la versión vaya en espejo
V.musica = {}  # se reparten solas de canciones/
ARR, ABA = (.5, .20), (.54, .645)  # la base de la primera línea: arriba en las escenas, en la garganta cuando sale la persona
p = lambda i, l, **k: P(i, letra=l, **{"pos": ABA, **k})
e = lambda n, i, l, **k: E(n, i, letra=l, **{"pos": ARR, **k})

V.hook(3, [
    e("botones", 0, "crees que | ~que los~ | _agentes_ | son / _*cuatro*_ | _*clics*_?", titulo=(.5, .175), suena=[("clic", .50, -12), ("clic", 1.18, -12), ("clic", 1.86, -10)]),
    p("Porque", "porque / _*no*_ les | _*conviene*_", zoom=1.08)], titulo=dict(letra="tu+primer _agente+IA_ / en _*1+minuto*_", hasta=2.60, dicho=False, logos=("chatgpt", "claude"), figura=(0.32, 0.83)))

V.cuerpo([
    p(0, "primero"),
    e("descarga", "bájate", "bájate _*Claude*_ | o _*ChatGPT*_ | al _*portátil*_", pos=(.5, .122)),
    p("Es", "~es~ importante | ~que sea~ | ~la~ versión / _*descargada*_", zoom=1.02),
    p("Eso", "_Eso_ _ya_ | _lo_ _*tengo.*_", zoom=1.0),
    e("pestana", "paso", "paso / _*dos*_ | ~pulsa la~ | pestaña / de _*código*_", pos=(.5, .168)),
    p("Y", "~y a partir~ | ~de ahí~", zoom=1.07),
    e("zona", "ya estás", "~ya estás en~ | zona de / _*agentes*_", pos=(.5, .175)),
    e("micro", "Ya", "~ya estando ahí~ | enciende / el _*micro*_", suena=[("prende", "enciende", -17)]),
    p("Y", "~y~ cuéntale | el / _*problema*_ | ~que tienes~", zoom=1.13),
    e("facturas", "No", "~no sé si~ | ~es tema de~ | _*facturas*_", pos=(.5, .185)),
    e("correos", "que", "~que quieres~ | ~que te revise~ | los / _*correos*_"),
    p("Y", "~y antes de~ | enviarle | ~a que te~ | cree el / _agente_", zoom=1.02),
    e("equivoca", "que es", "~que es aquí~ | ~donde la gente~ | se / _*equivoca*_ | ~la~"),
    p(28.36, "gente / _no+entiende_ | ~cómo pedirle~", zoom=1.0),
    p("lo que", "~lo que~ | realmente | hace / _*falta*_", zoom=1.10),
    e("entrevista", "Entonces", "entonces | pídele | ~que te haga~ | una / _*entrevista*_"),
    p("¿Y", "_¿Y_ _eso_ | _para_ _*qué?*_", zoom=1.06),
    e("preguntas", "pregunta", "_*pregunta*_ | _*responde*_ | ~y~", usa="entrevista", desde=1.70),
    p("ya de", "~ya de que~ | ~lo tiene~ / _*claro*_ | ~le~", zoom=1.07),
    e("monta", "pides", "pides que | ~te~ monte / el _*agente*_ | ~para que haga~ | ~esa~ _tarea_"),
    e("vigila", "La", "la _primera_ / vez | la _*vigilas*_ / tú"),
    p("y a", "~y a partir~ | ~de la~ _*segunda*_", zoom=1.0),
    e("automatico", "ya puede", "~ya puede~ hacerlo | en / _*automático*_", pos=(.5, .185)),
    p("Siempre", "siempre+y+cuando | ~le hayas puesto~ | ~que si~", zoom=1.02),
    e("llama", "tiene", "~tiene~ cualquier | _pregunta_ | te / _*llame*_", suena=[("campana", .06, -20)]),
    p("y que", "~y que~ _tú_ | revises", zoom=1.13),
    e("revisa", "que está", "~que está~ | haciendo las / _cosas_ | _*bien*_", usa="vigila", desde=.04),
    p("Y ya", "~y ya está~ | ~los~ _agentes_ | ~no son~ otra / _cosa_", zoom=1.07),
    p("que Claude", "~que~ _Claude_ | ~o~ _ChatGPT_", zoom=1.0),
    e("accion", "puesto", "~puesto~ en / _*acción*_ | ~para hacer~ | _tareas_", pos=(.5, .185)),
    p("Compártelo", "_*compártelo*_ | ~con quien~ creas | ~y tú~", zoom=1.02),
    p("considera", "considera / _*seguirme*_", zoom=1.0),
    p("si quieres", "~si quieres~ | aprender / _*IA*_", zoom=1.14),
    e("humano", "desde", "~desde el lado~ | _*humano*_", pos=(.5, .175)),
    p("seguro", "_seguro_ ~y~ / _*sencillo*_", zoom=1.06)])
