"""Los casos del corte: cada uno es un fallo que pasó en un vídeo de verdad y no puede volver. Los lanza ./maqueta comprueba y quien toque onda.py, arranques.py o tramos.py."""
import numpy as np

HECHOS = [0]
import onda as O, tramos as R


def senal(*trozos):
    """[(segundos, dB)] -> energía cada 10 ms."""
    return np.concatenate([np.full(int(round(s / O.PASO)), float(d)) for s, d in trozos])


def ve(nombre, hay, espera):
    assert hay == espera, f"MAL {nombre}: {hay}, se esperaba {espera}"
    HECHOS[0] += 1


# la bocanada de aire de antes de hablar no es voz (el editor, 21-12-2026: 100 clientes, partida IA, 0,8 s de aire delante de «Antes de abrir»;
# la energía es la de ese bruto, de 3,99 a 5,39 cada 40 ms), y la «s» floja del principio y del final no se pierde
_ab = [-69, -64, -65, -68, -67, -67, -70, -60, -44, -43, -43, -47, -49, -44, -45, -45, -47, -46, -48, -47, -50, -48, -49, -50, -52, -54, -57, -46, -8, -9, -13, -14, -17, -18, -14]
_e = np.repeat(np.array([-72.0] * 60 + _ab + [-18.0] * 120 + [-42.0] * 4 + [-72.0] * 60), 4); _U = O.umbral(_e)[2]; _t = O.tramos(_e, _U); _voz = (60 + 28) * .04
ve("el aire de antes de hablar no entra en el corte", (len(_t), 0 <= _voz - _t[0][0] <= 0.12), (1, True))
ve("la «s» floja del final se queda", _t[0][1] >= (60 + len(_ab) + 120 + 4) * .04 - .02, True)
ve("un plano que entra con el aire es MAL", [m.split(" 0.00")[0] for m in O.con_aire([dict(a=_voz - .82, b=_t[0][1] + .05, t=0, bloque=0)], _e)], ["AIRE EN EL CORTE"])
ve("y el que corta ahora el motor, no", O.con_aire([dict(a=O.bordes(_t, 0, 12)[0], b=O.bordes(_t, 0, 12)[1], t=0, bloque=0)], _e), [])

# 22-12-2026 (el autor, llamada partida de ChatGPT): al partir una toma para la respuesta del cliente por un valle de una pausa
# con respiración, el plano se iba 0,31 s después de hablar; --cortar daba 0 MAL y el pintado (con_aire) lo paraba siempre. sin_aire lo
# corta con la MISMA medida: lo que deja el corte, con_aire lo da por bueno, y un plano que ya estaba bien no se toca
_ep = np.repeat(np.array([-72.0] * 50 + [-18.0] * 150 + [-44.0] * 40 + [-18.0] * 150 + [-72.0] * 50), 1); _pv = 2.0
_pt = [dict(a=0.45, b=_pv + .31, t=0, bloque=0), dict(a=2.36, b=4.1, t=3, bloque=0)]
ve("el plano partido en la respiración es MAL", [m.split(":")[0] for m in O.con_aire(_pt, _ep)], ["AIRE EN EL CORTE 1.86"])
_pc = O.sin_aire([dict(x, **{"in": x["a"], "out": x["b"]}) for x in _pt], _ep)
ve("y el que corta ahora el motor, no", O.con_aire([dict(x, a=x["in"], b=x["out"]) for x in _pc], _ep), [])
ve("sin_aire no toca el plano que ya estaba bien", (_pc[1]["in"], _pc[1]["out"]), (_pt[1]["a"], _pt[1]["b"]))
ve("sin_aire no toca negros ni al cliente", O.sin_aire([dict(negro=True, **{"in": 0, "out": 10}), dict(cliente=1, **{"in": 0.45, "out": 2.31})], _ep)[1]["out"], 2.31)
# 25-12-2026 (los límites de 6 de 9349 sitios, todos en el autor): cortando por un valle en el que se sigue hablando flojo, sin_aire se iba a mitad de la palabra, o
# dejaba el plano en 0,33 s, y la puerta del pintado lo paraba; volver a cortar daba lo mismo. Con la voz floja se queda en el valle; el plano corto, en lo que lo abre planos
def _puerta10(e, a, b):
    P = O.sin_aire([{"in": a, "out": b}], e); Q = [dict(a=x["in"], b=x["out"], t=0, bloque=0) for x in P]; va = lambda x, y: [t for t, _ in O.valles(e, x, y)]
    return [round(P[0][k], 2) for k in ("in", "out")], [m.split(" 0")[0] for m in O.comprobar(Q, O.tramos(e, O.umbral(e)[2]), va, lambda x: O.calla(e, x), lambda x, y: [t for t, _ in O.vueltas(e, x, y)]) + O.con_aire(Q, e)]
_ef10 = senal((.5, -72), (1.0, -18), (.2, -42), (.02, -36), (.2, -42), (.06, -56), (.1, -42), (.02, -36), (.3, -42), (1.0, -18), (.5, -72)); _ec10 = senal((.5, -72), (.12, -18), (.35, -50), (.12, -60), (1.5, -18), (.5, -72))
ve("cortar por un valle entre dos palabras flojas: el borde se queda, y el pintado no para", _puerta10(_ef10, .47, 1.95), ([.47, 1.95], []))
ve("y quitar el aire no deja un plano que sea un parpadeo", _puerta10(_ec10, .47, 1.03), ([.47, .93], []))
_es10 = senal((.5, -72), (.8, -45), (1.5, -18), (.8, -45), (.5, -72)); _to10 = O.tramos; O.tramos = lambda *x, **k: [(.5, 3.6)]
ve("y si los tramos volvieran a contar el aire como voz, se sigue viendo", len(O.con_aire([dict(a=.47, b=3.65, t=0, bloque=0)], _es10)), 2); O.tramos = _to10



# el falso arranque que el oído se salta (el editor, 21-12-2026: «Combínate, pero… lo que hace es montar una red social»)
_ef = np.repeat(np.array([-78.0] * 50 + [-18.0] * 25 + [-55.0] * 8 + [-18.0] * 160 + [-78.0] * 50), 2); _tf = (1.0, 4.86)
_buena = "Lo que hace es montar una red social falsa"
ve("falso arranque: fuera el primer golpe", R.falso_arranque(_ef, _tf, _buena, lambda a, b: _buena), 1.63)
ve("«Primero, conecta…» no es un falso arranque", R.falso_arranque(_ef, _tf, "Primero conecta a una de ellas que lea la pregunta y conteste como una persona", lambda a, b: "conecta a una de ellas que lea la pregunta y conteste como una persona"), None)
# 24-12-2026: lo que decide y lo que comprueba, la misma cuenta. Entre el arranque y la frase buena se respira por encima del
# umbral: el corte entraba ahí, daba 0 MAL y el pintado lo paraba siempre con VOZ CORTADA
_ev = np.repeat(np.array([-78.0] * 50 + [-18.0] * 25 + [-40.0] * 8 + [-18.0] * 160 + [-78.0] * 50), 2); _tv = O.tramos(_ev, O.umbral(_ev)[2])
_vv = R.falso_arranque(_ev, _tv[0], _buena, lambda a, b: _buena); _pv2 = O.sin_aire([{"in": a, "out": b} for a, b, _ in O.planos(_tv, [0], 5.86, {0: (_vv, _tv[0][1])})], _ev)
def _pinta(P): return [m.split(" ")[0] for m in O.comprobar([dict(a=x["in"], b=x["out"], t=0, bloque=0) for x in P], _tv, lambda a, b: [t for t, _ in O.valles(_ev, a, b)], lambda x: O.calla(_ev, x), lambda a, b: [t for t, _ in O.vueltas(_ev, a, b)])]
ve("donde se quita el arranque en falso, el pintado no para", (len(_tv), _vv, _pinta(_pv2)), (1, 1.63, []))
ve("en mitad de una palabra sí, al entrar y al salir", (_pinta([dict(_pv2[0], **{"in": 2.4})]), _pinta([dict(_pv2[0], out=2.4)])), (["VOZ"], ["VOZ"]))
ve("salir donde vuelve la voz corta la palabra", _pinta([{"in": .97, "out": 1.69}]), ["VOZ"])
# el arranque y la frase buena en DOS tramos (el editor, 22-12-2026, El Excel: «Cada vino en… | Cada vino vendido por la web»)
_Tv = [(19.15, 19.84), (27.78, 28.57), (28.79, 30.09), (30.27, 31.24)]; _Xv = ["Era el Excel.", "Cada vino en...", "Cada vino vendido por la web", "lo restaba dos veces."]
_Gv = "Hook 1: Le pasamos a Claude las ventas.\nEra el Excel.\nCada vino vendido por la web lo restaba dos veces."
_dv = {"hooks": {}, "cuerpo": [0, 1, 2, 3]}; R.sin_arranques(_dv, _Tv, _Xv, _Gv); ve("arranque repetido en el tramo de al lado: fuera", _dv["cuerpo"], [0, 2, 3])
_dv = {"hooks": {}, "cuerpo": [0, 1]}; R.sin_arranques(_dv, [(1, 3), (3.3, 5)], ["Era el Excel. Cada vino en", "Cada vino vendido por la web"], _Gv)
ve("si va al final de un tramo, se recorta solo eso", (_dv["cuerpo"], [(r["tramo"], r["quita"], r["lado"]) for r in _dv["recortes"]]), ([0, 1], [(0, "Cada vino en", "final")]))
for _a, _b, _g in (("con su nombre", "con su edad y su barrio", ""), ("Cada cliente nuevo", "Cada cliente antiguo que vuelve", ""), ("Cada vino", "Cada vino cuenta", "cada vino, cada vino cuenta"), ("muy", "muy bueno", "")):
    _dv = {"hooks": {}, "cuerpo": [0, 1]}; R.sin_arranques(_dv, [(1, 2), (2.3, 4)], [_a, _b], _g); ve(f"«{_a} | {_b}» se dice así: se queda", (_dv["cuerpo"], _dv.get("recortes")), ([0, 1], None))
ve("los subtítulos que lo enseñan son MAL", [x for _, x in __import__("arranques").en_subs([(7.4, "vino cada vino vendido por la web"), (9, "lo restaba dos veces")], _Gv)], ["vino cada vino"])
# tanda 3 del autor, escuchados por él el 22-12-2026: tres que se dicen así a propósito y uno de verdad
_su = lambda t, g: [x for _, x in __import__("arranques").en_subs([(1, t)], g)]
ve("«ChatGPT es un pelota, ChatGPT es un…» no es un arranque", _su("chatgpt es un pelota chatgpt es un adulador", "chatgpt te da la razon"), [])
ve("ni aunque el guion diga las dos", _su("chatgpt es un pelota chatgpt es un adulador", "chatgpt es un pelota. chatgpt es un adulador"), [])
ve("«presupuesto y te digo | presupuesto y te enseño» sí: el guion solo dice la segunda", _su("presupuesto y te digo presupuesto y te enseño como", "Comenta presupuesto y te enseño cómo."), ["presupuesto y te digo presupuesto y te"])
ve("«horas y horas y» tampoco", _su("se pasaban horas y horas y al final nada", "se pasaban el dia"), [])
ve("«…una gestoría. Esta gestoría…» tampoco", _su("automatizamos una gestoria esta gestoria consigue", "esta gestoria consigue mas de 100 horas. automatizamos una gestoria en un dia"), [])
ve("«en la IA los modelos» dos veces sí", _su("en la ia los modelos en la ia los modelos mas listos", "los modelos mas listos"), ["en la ia los modelos en la ia los modelos"])
ve("con la frase de antes, «el Excel | vino cada vino» sigue siendo MAL", _su("era el excel vino cada vino vendido por la web", _Gv), ["vino cada vino"])
_dv = {"hooks": {}, "cuerpo": [0, 1]}; R.sin_arranques(_dv, [(1, 2), (2.3, 4)], ["se pasaban horas y", "horas y al final nada"], ""); ve("al cortar, «horas y | horas y» se queda", (_dv["cuerpo"], _dv.get("recortes")), ([0, 1], None))
ve("el cierre dicho dos veces sale en la revisión", [_su(t, "") for t in ("guárdalo y compártelo. Y comparte este vídeo", "las piezas que tiene que tener un chatbot")], [["y compartelo y comparte"], []])
ve("«con su edad, con su nombre» no", __import__("arranques").en_subs([(1, "con su edad con su nombre")], ""), [])
ve("un tramo se oye con su silencio, sin llegar a la voz de al lado", (R.para_oir(_Tv, 1, 60), R.para_oir(_Tv, 2, 60)), ((27.58, 28.76), (28.6, 30.24)))


# coger aire a mitad de toma no tapa la pausa (el editor, 21-12-2026: «espacios de silencio»)
_ep = np.repeat(np.array([-72.0] * 50 + [-18.0] * 60 + [-45.0] * 30 + [-18.0] * 60 + [-72.0] * 50), 2)
ve("una pausa con respiración parte el plano", len(O.planos(O.tramos(_ep, O.umbral(_ep)[2]), [0, 1], 5)), 2)


# el mismo habla con otro micro (todo 12 dB más bajo) da los mismos tramos: el umbral es de cada bruto
F = [(1.0, -75), (1.2, -24), (0.08, -70), (0.6, -24), (0.5, -75), (0.2, -50), (0.6, -75), (1.0, -24), (0.25, -75), (0.9, -24), (2, -75)]
def T(d=0):
    e = senal(*[(s, x + d) for s, x in F]); return O.tramos(e, O.umbral(e)[2])
t = T()
ve("una «p» dentro de la palabra no parte el tramo", len(t), 3)
ve("el ruido de 0,2 s no es voz", any(abs(a - 3.38) < .05 for a, _ in t), False)
ve("otro micro, los mismos tramos", T(-12), t)
ve("la pausa de 0,25 s se queda dentro del plano", [p[2] for p in O.planos(t, [0, 1, 2], 9)], [[0], [1, 2]])
P = O.planos(t, [0, 1, 2], 9)
ve("ningún borde pisa la voz", any(a < x < b for p in P for x in p[:2] for a, b in t), False)
# la toma muda del autor (IMG_0406, 116,51-116,88): la cola de una frase y silencio. Entre los dos tramos no hay nada que elegir
S = [(115.28, 116.62), (117.04, 120.08)]
ve("no hay plano en el silencio", [O.planos(S, [i], 200)[0][0] > 117 or O.planos(S, [i], 200)[0][1] < 116.7 for i in (0, 1)], [True, True])
txt = ["la saco hace muy poquito", "la saco hace muy poquito y muy poca gente la conoce", "pero si", "usas un modelo más antiguo"]
d = {"hooks": {"1": [0], "2": [1], "3": [3]}, "cuerpo": [1]}
ve("avisa si lo vuelve a decir entero después", any("vuelve a decir entero" in q for q in R.quejas(d, txt)), True)
ve("avisa de un bloque vacío", any("vacío" in q for q in R.quejas({"hooks": {}, "cuerpo": [1]}, txt)), True)
ve("avisa del trozo de frase que se queda fuera", any("detrás" in q or "delante" in q for q in R.quejas({"hooks": {"1": [3], "2": [3], "3": [3]}, "cuerpo": [1]}, txt, [(0, 1), (5, 6), (6.3, 6.6), (6.9, 8)])), True)
ve("un tramo que no existe", any("no existen" in q for q in R.quejas({"hooks": {"1": [99]}, "cuerpo": [1]}, txt)), True)
ve("los seguidos se oyen también juntos", R.grupos([(0, 1), (1.3, 2), (4, 5), (5.5, 6)]), [(0, 1), (2, 3)])
# recortar dentro de un tramo: el sitio es un valle de la voz, y sin valle no se toca
e = senal((1, -75), (1.0, -24), (0.06, -45), (0.5, -24), (1, -75)); v = O.valles(e, 1.0, 2.56)
ve("el valle entre dos palabras", len(v) == 1 and abs(v[0][0] - 2.03) < .04, True)
oye = lambda a, b: " ".join(w for w, x, y in (("le hice tres cambios", 1.0, 2.0), ("vale", 2.06, 2.56)) if a <= x + .05 and b >= y - .05)
ve("quita la muletilla por el valle", abs(R.recortar("", e, (1.0, 2.56), "le hice tres cambios, ¿vale?", "¿vale?", "final", oye)[1] - 2.03) < .04, True)
ve("sin valle no se toca", R.recortar("", senal((1, -75), (1.5, -24), (1, -75)), (1.0, 2.5), "le hice tres cambios, ¿vale?", "vale", "final", lambda a, b: "le hice tres cambios vale"), None)
# 24-12-2026 (presupuesto vertical, 38,78-41,93): el agente pide quitar «ahora después te lo» y, al volver a oír el tramo entero, la escucha se come lo
# repetido: con esa cuenta se buscaba el sitio 0,75 s más allá y se quedaba dicho dos veces
_da = dict(entero="Ahora después te lo... Ahora después te lo mando.", ini="Ahora después te lo.", fin="Ahora después te lo mando.")
_ea = senal((1, -75), (1.4, -24), (0.08, -70), (1.7, -24), (1, -75)); _oa = lambda a, b: _da["ini"] if b < 2.6 else _da["fin"]   # entero, también «fin»
ve("lo que se dice dos veces se recorta donde se para, con la cuenta de lo que leyó el agente", abs(R.recortar("", _ea, (1.0, 4.18), _da["entero"], "Ahora después te lo", "principio", _oa)[0] - 2.44) < .04, True)
# 24-12-2026: una o dos palabras sueltas no las entiende la escucha («Mira,» sale «Bien.»): vale que lo de detrás suene igual sin ellas
_em = senal((1, -75), (0.4, -24), (0.08, -70), (1.6, -24), (1, -75)); _tm = "Mira, me meto en el ordenador y va solo."
ve("la muletilla del principio que la escucha no entiende", abs(R.recortar("", _em, (1.0, 3.08), _tm, "Mira", "principio", lambda a, b: "Bien." if b < 1.6 else "Me meto en el ordenador y va solo.")[0] - 1.44) < .04, True)
ve("si al quitarla se pierde un trozo de la frase, se queda", R.recortar("", _em, (1.0, 3.08), _tm, "Mira", "principio", lambda a, b: "Bien." if b < 1.6 else "Meto en el ordenador y va solo."), None)
# la palabra escondida en medio de una frase (vertical de la razón, 73,73-74,30): la escucha entera se la salta y sale sola
e = senal((1, -75), (1.0, -24), (0.08, -74), (0.5, -24), (0.08, -74), (1.0, -24), (1, -75)); oye = lambda a, b: "vale" if b - a < .9 else "la segunda es que te vas"
h = R.escondidos(e, [(1.0, 3.66)], ["la segunda es que te vas a instrucciones"], oye)
ve("la palabra escondida queda en su propio tramo", (len(h[0]), h[1][1]), (3, "vale"))
ve("si la frase ya la dice, no se parte", len(R.escondidos(e, [(1.0, 3.66)], ["la segunda vale es que te vas"], oye)[0]), 1)
ve("un tramo recortado al final no se pega al siguiente", len(O.planos([(0, 1), (1.2, 2)], [0, 1], 3, {0: (0, .8)})), 2)
# si el agente deja fuera algo seguido y al preguntárselo lo mantiene, no molesta en la nota; lo dicho dos veces sí sigue saliendo
txt3 = ["¿Vale?", "la segunda es que te vas a instrucciones", "otra cosa distinta del vídeo", "la segunda es que te vas a instrucciones"]
el = {"hooks": {}, "cuerpo": [1, 3]}
_, q = R.elegir("guion", [(0, .4), (.6, 2), (4, 5), (7, 9)], txt3, pedir=lambda p: el)
ve("lo que el agente confirma no va a la nota", (any(x.endswith(R.SEGUIDO) for x in R.quejas(el, txt3, [(0, .4), (.6, 2), (4, 5), (7, 9)])), any(x.endswith(R.SEGUIDO) for x in q), any("dicen lo mismo" in x for x in q)), (True, False, True))
# cinco ganchos grabados y tres escritos: el 4 no puede entrar como hook 1 ni el 5 al principio del cuerpo, y se dice
GM = "Hook 1: black mirror predijo esto en 2017\nHook 2: Mil clientes me destrozaron la idea.\nLo que hace es montar una red social falsa."
XM = ["Black Mirror predijo esto en 2017.", "mil clientes me destrozaron la idea", "¿Habéis visto lo que predijo Black Mirror?", "Un estudiante chino creó una IA que simulaba miles de clientes falsos", "Lo que hace es montar una red social falsa."]
_m58, _b58 = {"hooks": {"1": [2], "2": [1]}, "cuerpo": [3, 4]}, {"hooks": {"1": [0], "2": [1]}, "cuerpo": [4]}; _v58 = []
def _el58(*r): it = iter(r); _v58.clear(); d, q = R.elegir(GM, [(3 * k, 3 * k + 2) for k in range(5)], XM, pedir=lambda p: (_v58.append(p), next(it))[1]); return d["hooks"]["1"], d["cuerpo"], [x.split(":")[0] for x in q if "vacío" not in x], [x.count("«") for x in q if "APP" in x]
ve("si dice que es el mismo, se queda y no va a la nota", _el58(_m58, _m58, _m58)[::2], ([2], []))
ve("bien puesto a la primera, ni se pregunta", (_el58(_b58, _b58, _b58)[2], any(R.OTRO_HOOK in p for p in _v58)), ([], False))
# lo que digan los demás hooks o el cuerpo no es ese hook (24-12-2026: «¿Sabes en qué me gasto lo que pago de Claude?» en el sitio del 2, o al empezar el cuerpo, y nadie preguntaba)
_g58 = "Hook 1: Es un sueldo y solo me cuesta un poco.\nHook 2: Y solo me cuesta lo que pago de ella.\nEste es Jarvis, mi jefe de operaciones."; _x58 = ["Es un sueldo y solo me cuesta un poco.", "Y solo me cuesta lo que pago de ella.", "¿Sabes en qué me gasto lo que pago de Claude?", "Este es Jarvis, mi jefe de operaciones."]
ve("un hook sin escribir en el sitio de otro se ve, aunque lo que ese decía salga en más sitios", [R.otro_gancho({"hooks": {"1": [0], "2": h2}, "cuerpo": c}, _x58, _g58) for h2, c in (([2], [3]), ([1], [3]))], [[("H2", 1, [2])], []])
ve("y al empezar el cuerpo, aunque sus palabras estén en los hooks", [any(x.endswith(R.RESPUESTA) for x in R.quejas({"hooks": {"1": [0], "2": [1]}, "cuerpo": c}, _x58, guion=_g58.replace("Es un", "En qué me gasto un"))) for c in ([2, 3], [3])], [True, False])
XR2 = ["Es mentira. Nosotros pagamos casi 700 euros al mes y esto es todo lo que nos devuelve.", "Nosotros pagamos casi 700€ al mes y nos devuelven muchísimo más.", "Te cuento en qué se nos va."]
ve("el cuerpo no repite la frase del hook", (R.repite_hook({"hooks": {"1": [0]}, "cuerpo": [1, 2]}, XR2), R.repite_hook({"hooks": {"1": [0]}, "cuerpo": [2]}, XR2)), ([("H1", 0, 1)], []))
W_ = [{"text": t, "start": a, "end": b} for t, a, b in (("una", 106.865, 107.025), ("clienta", 107.025, 107.405), ("¿Tienes", 106.945, 107.825), ("este", 107.825, 108.025), ("y", 118.27, 118.29), ("la", 118.265, 118.425))]
# la palabra suelta que el guion no dice ahí se le pregunta al agente; la que el guion sí dice, no
G = "Vale, esos son tres cambios. Así que haz estos tres cambios. El primero es que vas a ajustes y pon esto. ¿Mejor o no?"
X = ["Así que haz estos tres cambios, ¿vale?", "El primero es que vas a ajustes", "¿Vale?", "y pon esto", "¿Mejor", "o no?"]
ve("la muletilla, entera o al final de la frase", R.sueltas(range(6), X, G), [(0, "¿vale?", "final"), (2, "¿Vale?", "entero")])
ve("el «¿vale?» que el guion lleva escrito también se pregunta", R.sueltas([0], X[:1], G.replace("tres cambios.", "tres cambios, ¿vale?")), [(0, "¿vale?", "final")])
# --- 24-12-2026, área del corte: se le pregunta al agente, con el guion delante, y no se corta a ciegas (0.3, 1#0, 1#1, 1#2) ---
def _q(cuerpo, X, guion, T=None, **h): return [x for x in R.quejas({"hooks": {k[1:]: v for k, v in h.items()}, "cuerpo": cuerpo}, X, T, guion) if "vacío" not in x]
def _hay(q, fin): return any(x.endswith(fin) for x in q)
# el arranque, una frase corta y la vuelta buena (el editor, t1-447): sin_arranques solo mira el de al lado
_g79 = "Hook 1: ¿En qué nivel está tu equipo?\nEl nivel 2, los que le preguntan de vez en cuando. Como casi todos.\nEl nivel 3 es el que le enseña su trabajo."
_79 = lambda *x, g=_g79, p=1: _hay(_q(list(range(len(x))), list(x), g, [((2 + p) * k, (2 + p) * k + 2) for k in range(len(x))]), R.ARRANQUE)
ve("el arranque con una frase corta en medio se pregunta", (_79("Y el nivel...", "Como casi todos.", "El nivel 3 es el que le enseña su trabajo."), _79("Cada vino en...", "Un momento.", "Cada vino vendido por la web lo restaba dos veces.")), (True, True))
ve("y tras una pausa larga, o si la de en medio no entra; pegado lo quita el código", [_79("Y el nivel...", "El nivel 3 es el que le enseña su trabajo.", p=p) for p in (3, .6)], [True, False])
ve("dos niveles seguidos, o lo que el guion lleva dos veces, no", (_79("El nivel 2, los que le preguntan de vez en cuando.", "Como casi todos.", "El nivel 3 es el que le enseña su trabajo."), _79("Y el nivel uno.", "Ese soy yo.", "Y el nivel uno es el de casi todos.", g="Hook 1: x\nY el nivel uno. Ese soy yo. Y el nivel uno es el de casi todos.")), (False, False))
# dos tomas seguidas de lo mismo que el oído escribe distinto ( y los arranques que quitó el autor a mano)
ve("dos tomas casi iguales seguidas se preguntan", [_79(*x, g="Hook 1: x") for x in (("Pero se te olvida lo más bonito.", "Pero si te olvidas lo más bonito."), ("Es un área que está cambiando como...", "Es una idea que está cambiando cómo usamos la tecnología."), ("Con miles de pers...", "Lo que hace es montar una red social falsa con miles de personas inventadas."))], [True] * 3)
_mil = ("Con miles de pers...", "Lo que hace es montar una red social falsa con miles de personas inventadas."); _gmil = "Hook 1: Prueba con miles de personas inventadas.\nEs barato.\nCon miles de personas inventadas."
ve("que el guion lo diga en dos sitios no lo tapa; si lo dice dos veces seguidas, es la frase", [_79(*_mil, g=g) for g in (_gmil, _gmil.replace("Es barato.\n", ""))], [True, False])
ve("ni que repita sus dos primeras palabras en otra frase (podcast de advisor del editor, 131,55; )", [_79("Antes de empezar algo difícil, cuando tengo una duda y se atasca.", "Antes de empezar algo difícil para plantearlo, cuando ve que dura.", g="Hook 1: x\nAntes de abrir nada. Antes de empezar algo difícil." + x) for x in ("", " Antes de empezar algo difícil, otra vez.")], [True, False])
_gmr = "Hook 1: x\nMira, si ChatGPT te da la razón en todo, no es que tengas razón."; _xmr = ("Mira, si echas que pete te da la razón en todo, no es que tengas razón.", "Mira, si ya Gpt da la razón en todo, no es que tenga razón.")
ve("dos seguidos que llevan la misma frase del guion se preguntan; si la lleva dos veces, no", [_79(*_xmr, g=g) for g in (_gmr, _gmr + " Mira, si ChatGPT te da la razón en todo, no es que tengas razón.")], [True, False])
ve("dos frases parecidas que no son la misma, no", [_79(*x, g="Hook 1: x") for x in (("Que le vuelva a escribir.", "Ojo, solo tienes 24 horas para volverla a escribir y que sea gratis."), ("¿Y qué es lo que más les gusta?", "Y esto es lo mejor de todo, le puedes preguntar a cada comprador de uno en uno."), ("Para citas, marca uno.", "Para presupuestos, marca dos."))], [False] * 3)
# lo que se dice dos veces de corrido dentro de un tramo (el autor) y el que vuelve a su principio mucho después (el editor, presupuesto)
ve("un tramo que vuelve a sus primeras palabras se pregunta", [_hay(_q([0], [x], "Hook 1: x"), R.OTRA_VEZ) for x in ("Y tú le dices, ahora después te lo... Y tú le dices, sí, sí, ahora después te lo mando.", "Una tienda con dos dependientas puede vender como una tienda de diez.")], [True, False])
_e87 = senal((1, -75), (2.0, -20), (.08, -40), (2.0, -20), (1, -75)); _h87 = senal((1, -75), (2.0, -20), (.1, -74), (2.0, -20), (1, -75)); _t87b = [(1.0, 5.1)]
_x87b = "Y si te ha servido guárdalo y compártelo. Y comparte este vídeo con quien siempre tiene razón."
_o87 = lambda izq, der, todo: lambda a, b: todo if b - a > 3.5 else izq if a < 2 else der
_p1 = R.partir_dobles(_e87, _t87b, [_x87b], "Hook 1: x", _o87("Y si te ha servido guárdalo y compártelo.", "Y comparte este vídeo con quien siempre tiene razón.", _x87b))
ve("lo dicho dos veces de corrido en un tramo se parte en dos y se pregunta", (_p1[1], abs(_p1[0][0][1] - 3.05) < .06, _hay(_q([0, 1], _p1[1], "Hook 1: x", _p1[0]), R.UNION)), (["Y si te ha servido guárdalo y compártelo.", "Y comparte este vídeo con quien siempre tiene razón."], True, True))
_p2 = R.partir_dobles(_h87, _t87b, ["En personalización, selecciona la personalidad más seca."], "Hook 1: x", _o87("En personalización, selecciona el número que quieras.", "Selecciona la personalidad más seca.", "En personalización, selecciona la personalidad más seca."))
ve("y aunque la escucha se coma la primera y se invente el final", (_p2[1], _hay(_q([0, 1], _p2[1], "Hook 1: x", _p2[0]), R.UNION)), (["En personalización, selecciona", "Selecciona la personalidad más seca."], True))
_t3 = [(0, 1), (3, 3.6), (3.6, 5)]; _x3 = ["Hola a todos.", "Compártelo.", "Compártelo con el que siempre cree que tiene razón."]; _r3 = dict(hooks={"1": [0]}, cuerpo=[1, 2], recortes=[dict(tramo=1, quita="Compártelo", lado="final", por="lo repite")])
ve("si lo repetido es el tramo entero, quitarlo es sacarlo, y no se pide que vuelva", (len(R.sin_arranques(_r3, _t3, _x3, "Hook 1: x")), _r3["cuerpo"], _r3["recortes"], _hay(R.quejas(_r3, _x3, _t3, "Hook 1: x"), R.SEGUIDO)), (1, [2], [], False))
_i87 = senal((1, -75), (.8, -20), (.1, -74), (3.2, -20), (1, -75)); _f87 = "Le pide a la IA una app súper completa."
ve("el arranque que el código quita solo no se parte ni se pregunta (app que filtra, el editor)", (R.partir_dobles(_i87, _t87b, [_f87], "Hook 1: x", lambda a, b: "Le pide una..." if b < 3 else _f87), R.falso_arranque(_i87, _t87b[0], _f87, lambda a, b: _f87) is not None), ((_t87b, [_f87]), True))
ve("la frase normal con un parón dentro no se parte", R.partir_dobles(_h87, _t87b, ["las seis piezas que tiene que tener un chatbot"], "Hook 1: x", _o87("las seis piezas que tiene", "que tener un chatbot", "las seis piezas que tiene que tener un chatbot"))[0], _t87b)
_g1 = "Hook 1: Copia estos ajustes y pégalos.\nTodas las empresas se dividen en cinco niveles.\nEl nivel 1, las que no la usan.\n1. Nada de halagos.\nMira, esto no va de herramientas."
ve("la carrerilla del principio", [R.sueltas([0], [x], _g1) for x in ("Vale, mira, todas las empresas se dividen en cinco niveles.", "Pues, el nivel 1, las que no la usan.")], [[(0, "Vale, mira", "principio")], [(0, "Pues", "principio")]])
ve("lo que el guion lleva ahí, o cuenta, no", [R.sueltas([0], [x], _g1) for x in ("Mira, esto no va de herramientas.", "1. Nada de halagos.", "Todas las empresas se dividen en cinco niveles.")], [[], [], []])
_x15 = ["Sí, de hecho lo estamos empezando a probar en nuestra empresa.", "Todas las empresas se dividen en cinco niveles."]; _t15 = [(1, 4), (4.3, 7)]
ve("la respuesta a quien graba, antes de empezar, se pregunta", _hay(_q([0, 1], _x15, _g1, _t15), R.RESPUESTA), True)
ve("y quitada, no se pide que vuelva", _q([1], _x15, _g1, _t15), [])
ve("si el vídeo empieza como el guion, nada", _hay(_q([1], _x15, _g1, _t15), R.RESPUESTA), False)
_g2 = "Todas las empresas son iguales.\nY luego Gemini es muy buena en tres cosas.\nY ya está, así de sencillo.\nComo casi todos."
_x2 = ["Gemini, pues Gemini es muy buena en tres cosas.", "Y ya está, así es en serio.", "Y ya está, así de sencillo.", "Como casi todos."]
ve("el arranque dicho de corrido y el que se repite en el tramo de al lado", R.otra_vez("C", [0, 1, 2], _x2, _g2), [(0, None, "gemini pues"), (1, 2, "y ya esta asi")])
ve("dos cosas distintas que empiezan igual, no", R.otra_vez("C", [0, 1], ["Y otro pues, qué mala idea, ¿a quién se le ocurre montar eso para perros?", "Y otro, ¿quién pagaría por eso?"], _g2), [])
ve("si el guion lo lleva así, no", R.otra_vez("C", [0, 1, 2], _x2, _g2 + "\nGemini, pues Gemini va bien. Y ya está, así es. Y ya está."), [])
_g11 = "Le pide a la IA una app y te la hace perfecta.\nPero la abres y te dice que no.\nEl cliente llama.\nEl cliente ya había cogido otro."
ve("que el guion lleve esas dos palabras en más sitios no lo tapa; si dice las dos frases, sí (app que filtra y presupuesto, el editor, 25-12-2026)", [R.otra_vez("C", [0, 1], x, _g11) for x in (["y te...", "y te la hace perfecta y además increíble."],
   ["el cliente...", "el cliente ya había cogido otro."], ["El cliente llama.", "El cliente ya había cogido otro."])], [[(0, 1, "y te")], [(0, 1, "el cliente")], []])
ve("la frase corta del guion que se queda fuera", (R.del_guion_fuera({0, 1, 2}, _x2, _g2), R.del_guion_fuera({0, 1, 2, 3}, _x2, _g2)), ([(3, "como casi todos")], []))
# la frase que el guion lleva en varios sitios a propósito no es una toma repetida; la que lleva una vez, sí
_g3 = "Hook 1: Así que metes la pieza tres.\nHook 2: Así que metes la pieza tres y luego otra.\nCada una se copia y se pega.\nTe cuento cómo.\nCada una se copia y se pega."
_x3 = ["así que metes la pieza tres", "así que metes la pieza tres", "Cada una se copia y se pega.", "te cuento cómo va", "Cada una se copia y se pega."]
ve("la frase que el guion lleva dos veces no es queja", _q([2, 3, 4], _x3, _g3, h1=[0], h2=[1]), [])
_g5 = "Hook 1: x.\nPasabas el día mirando el WhatsApp, los correos y las mil notificaciones de Hacienda.\nPrimero lee todo.\nLos de WhatsApp, los de Gmail y hasta las notificaciones de Hacienda."; _x5 = ["x", "viendo los WhatsApp, los Gmail y las mil notificaciones de Hacienda.", "Primero lee todo.", "los de WhatsApp, los de Gmail y hasta incluso las notificaciones de Hacienda."]
ve("aunque al grabar cambie palabras (partida de la automatización del editor, 109,47 y 144,92); con otra frase suya en el mismo tramo, si repite, sí", [any("dicen lo mismo" in x for x in _q(c, x, _g5, h1=[0])) for c, x in (([1, 2, 3], _x5), ([1, 2, 3], ["x", _x5[3], "Primero lee todo.", "Primero lee todo. " + _x5[3]]))], [False, True])
_g4 = _g3.replace("\nTe cuento cómo.\nCada una se copia y se pega.", "\nTe cuento cómo.").replace("Hook 2: Así que metes la pieza tres y luego otra.", "Hook 2: Otra cosa distinta.")
ve("la que lleva una vez, sí", (any("dicen lo mismo" in x for x in _q([2, 3, 4], _x3, _g4, h1=[0])), any("vuelve a decir entero" in x for x in _q([2, 3], _x3, _g4, h1=[0]))), (True, True))
#  (podcast de la razón, 13,26-18,00): «ChatGPT… (2,7 s) ChatGPT es un lameculos» entraba entero en el hook, oído «Chao, capite… | ya que pideis un lameculos»
_t87 = [(13.26, 13.97), (16.67, 17.92), (22.0, 23.5)]; _x87 = ["Chao, capite, que hay...", "Chat GPT es un lameculos.", "y una inteligencia que solo te da la razón"]; _g87 = "Hook 1: ChatGPT es un lameculos. Y una inteligencia que solo te da la razón no te sirve.\nEn dos pasos lo arreglas."
ve("el trozo corto y solo de un hook se pregunta siempre", _hay(_q([], _x87, _g87, _t87, h1=[0, 1]), R.ARRANQUE), True)
ve("seguido, o largo, no", [_hay(_q([], _x87, _g87, t, h1=[0, 1]), R.ARRANQUE) for t in ([(13.26, 13.97), (14.6, 15.9), _t87[2]], [(11.9, 13.97), *_t87[1:]])], [False, False])
# 25-12-2026: tramos.plan entero con una onda y una escucha de mentira. El agente mete todos los tramos (o los de `va`) y, desde que se le hace la `pregunta`, pide `quita` en un recorte (`veces`)
import json, re as _re25
# la escucha escribe una vez lo que suena dos y estira una palabra corta encima. «funciona, si… si el humano» (el autor, podcast de la razón, 594,28): ni se veía ni se preguntaba
_e12 = senal((1, -75), (1.3, -20), (.12, -72), (.5, -20), (.1, -45), (2.1, -20), (1, -75)); _w12 = [["funciona,", 1.8, 2.3], ["si", 2.42, 2.68], ["el", 2.68, 3.18], ["humano", 3.18, 3.5], ["contraria.", 4.6, 5.1]]
_o12 = lambda x, y: {"texto": "El que mejor funciona, si el humano te lleva la contraria.", "palabras": _w12} if x < 1.9 and y > 4 else "Si el humano te lleva la contraria." if y > 4 else "Sí." if x > 2 else "El que mejor funciona." if y < 2.6 else "El que mejor funciona, si..."
# «Lo normal en una gestoría es | tener una per… | Lo normal de una gestoría es tener a una persona…» (el editor, partida de av, 103,83 a 108,56; lo que aprobó entra en 105,71): se quitaba solo el primer golpe
_en12 = senal((1, -75), (1.0, -20), (.1, -45), (.7, -20), (.1, -45), (2.6, -20), (1, -75)); _on12 = lambda x, y: {"texto": "Lo normal de una gestoría es tener a una persona solo para los mensajes.", "palabras": [["tener", 2.1, 2.3], ["a", 2.3, 4.0], ["mensajes.", 5.0, 5.5]]} if y > 5 else "Lo normal en una gestoría..."
# un recorte que no se puede hacer no se calla (los límites de ): va a las quejas con sus palabras y su segundo, y a la nota de Revisión con ellas
_e9b = senal((1, -75), (3.0, -20), (1, -75)); _m9b = "Mira, piensa cuánto sería solo veinte."
# «…que tú hagas en tu ordenador, en tu ordenador, se la mandas» (la voz del editor, repetida): del final de la primera no hay por dónde; del principio de la segunda, sí
_eo9 = senal((1, -75), (1.6, -20), (.08, -74), (.9, -20), (.08, -74), (1.3, -20), (1, -75)); _to9 = "Cualquier tarea que tú hagas en tu ordenador, se la mandas y te la hace."
_oo9 = lambda x, y: _to9 if x < 1.5 and y > 4.5 else "Cualquier tarea que tú hagas en tu ordenador." if x < 1.5 else "en tu ordenador." if y < 3.8 else "En tu ordenador, se la mandas y te la hace." if x < 3 else "Se la mandas y te la hace."
# ahí solo va lo que se repite, y en los dos sitios a la vez: el «¿vale?» del final que no salía se quedaba, se iba el «Vale,» de la frase de detrás y la nota decía «fuera»; y el gancho 2, que empieza por esa
# frase, la perdía. Y pedido dos veces quitaba también la palabra de después, y buena; igual que una palabra pedida en el lado que no es (25-12-2026, lo que quedaba de los límites de )
_seq9 = lambda *a, **k: (lambda p, q, _: (p, [("se queda en el vídeo" in x, x.split(" de «")[0]) for x in q]))(*_plan25(*a, **k))
_em9 = senal((1, -75), (2.0, -20), (.5, -75), (.4, -20), (.1, -74), (2.0, -20), (1, -75)); _tm9b = "Vale, el primero es que te vas a ajustes."
_om9 = lambda x, y: "Haz estos tres cambios, ¿vale?" + (" " + _tm9b) * (y > 3.9) if x < 2.9 else "El primero es que te vas a ajustes." if x > 3.8 else _tm9b if y > 4.1 else "Vale."
_ed9 = senal((1, -75), (.4, -20), (.08, -74), (.42, -20), (.08, -74), (1.62, -20), (1, -75)); _od9 = lambda x, y: " ".join(w for w, a, b in (("Mira,", 1.0, 1.4), ("piensa", 1.48, 1.9), ("cuánto sería solo veinte.", 1.98, 3.6)) if a >= x - .06 and b <= y + .06) or "…"
_tm9 = [(1.0, 3.0), (3.4, 5.4), (8.0, 11.0), (14.0, 16.0)]; _e9 = np.full(1700, -75.0)
for _a, _b in ((1.0, 3.0), (3.4, 5.4), (8.0, 9.1), (9.25, 11.0), (14.0, 16.0)): _e9[int(_a * 100):int(_b * 100)] = -20.0
_p9 = [dict(bloque=n, **{"in": a, "out": b}, tramos=[i], frase=t) for n, a, b, i, t in (("H1", .97, 3.05, 0, "este es el hook"), ("C", 3.37, 5.45, 1, "te cuento en qué se nos va"), ("C", 7.97, 11.05, 2, "y cada uno, y cada uno es distinto"), ("H2", 13.97, 16.05, 3, "otro hook"))]
_m9 = [dict(cliente=1, bloque=1, **{"in": 20.0, "out": 21.0}), *[dict(x, bloque=k) for x, k in zip(_p9, (1, 1, 1, 2))]]; _h9 = [[.97, 2.95, 1], [9.3, 11.05, 1], [20.0, 20.1, 1], [15.0, 16.05, 2]]   # fuera una toma entera, un arranque, 0,1 s de cola, casi toda una escucha y el principio del hook 2
_wr = [dict(text=t, start=a, end=b) for t, a, b in (("esto", 76.0, 76.4), ("montaría", 77.4, 78.0), ("primero", 78.1, 78.6), ("lo", 84.3, 84.46), ("montaría", 77.46, 78.03), ("primero", 78.13, 78.63), ("lo", 84.33, 84.46), ("que", 84.6, 84.75), ("funciona.", 84.75, 85.04))]
class _Edits:
    def __init__(s, *hay): s.p = {f"p{k}": dict(name=n, els=[1, 2, 3]) for k, n in enumerate(hay)}; s.ab, s.n, s.borrados = None, 0, 0
    def __call__(s, que, **a):
        s.n += 1
        if que == "appState": return {"screen": "editor" if s.ab else "home"}
        if que == "projects": return {"projects": [dict(id=i, name=p["name"]) for i, p in s.p.items()]}
        if que.startswith("delete") and "id" in a: s.p.pop(a["id"]); s.borrados += 1
        if que == "closeProject": s.ab = None
        if que == "openProject": s.ab = a["id"]
        if que in ("state", "tracks", "getElement"): return {"state": {"title": s.p[s.ab]["name"]}, "tracks": {"tracks": [{"id": "v"}]}, "getElement": next((e for e in s.p[s.ab]["els"] if e["id"] == a.get("id")), {})}[que]
        if que == "newProject": s.ab = f"n{s.n}"; s.p[s.ab] = dict(name="", els=[])
        if que == "setTitle": s.p[s.ab]["name"] = a["name"]
        if que == "importToMediaPanel": return {"aliasIds": [a["path"]]}
        if que == "mediaStatus": return {"media": [dict(elementId=e["id"], resolvedURL=e.get("title") or "") for e in s.p[s.ab]["els"]]}
        if que == "delete": s.p[s.ab]["els"].clear()
        if que == "addMediaPanelItemsToTimeline":
            L = s.p[s.ab]["els"]; x, y, f = a.get("sourceIn", 0), a.get("sourceOut", 1), a["aliasIds"][0]; t = a.get("startTime", max([e["endTime"] for e in L if e["trackId"] == "v"] or [0.0]))
            L.append(dict(id=f"e{s.n}", startTime=t, endTime=t + y - x, sourceInPoint=x, sourceOutPoint=y, sourceDuration=0, title=os.path.basename(f), content="photo" if f.endswith(".png") else "video", trackId="a" if f.endswith(".wav") else "v")); return {"added": [L[-1]]}
        return {"elements": s.p[s.ab]["els"]} if que == "elements" else {"captions": s.p[s.ab].get("caps", [])} if que == "captions" else {}
def _sin_red(*a, **k): raise OSError("sin red")
def _429(q, **k): _pet.append(1); h = email.message.Message(); h["retry-after"] = "12"; raise urllib.error.HTTPError("https://groq.invalid", 429, "", h, None)
def _espera(fn):
    _dor.clear(); _pet.clear()
    try:
        with contextlib.redirect_stdout(io.StringIO()): r = fn(); r = "este Mac" if "aquí" in str(r) else r
    except SystemExit: r = "para"
    return r, sum(_dor) <= 32, len(_pet) <= 6
def _oye(claves):
    _dor.clear()
    try: d, m = _AT.trozo_oido(pathlib.Path(__file__), claves, "x", "es"); return d["text"], sum(_dor) <= R.PL.GROQ_ESPERA_MAX_MIN * 60
    except SystemExit as x: return str(x), sum(_dor)
TP = [(1.0, 2.0), (2.3, 4.0), (4.2, 6.0)]
ve("la toma se parte por el silencio, aunque la transcripción se vaya 0,6 s", O.partir(0.97, 6.05, 2.9, TP, 9), (2.05, 2.27))
ve("sin silencio cerca, donde baja la voz", O.partir(0.97, 6.05, 5.4, [(1.0, 6.0)], 9, lambda a, b: [5.52]), (5.52, 5.52))
ve("sin sitio no se parte", O.partir(0.97, 6.05, 5.4, [(1.0, 6.0)], 9), None)
# comprobar: lo montado, medido solo con la onda
TT = [(1.0, 2.0), (2.2, 3.0), (5.0, 6.0)]
def mide(*pl, valles=()):
    P, t = [], 0.0
    for a, b in pl: P.append({"a": a, "b": b, "t": t, "bloque": 0}); t += b - a
    return [x.split(" 0")[0].rsplit(" ", 1)[0] if x[-1] == " " else " ".join(w for w in x.split(":")[0].split()[:-1]) for x in O.comprobar(P, TT, lambda a, b: list(valles))]
ve("un corte bueno no da nada", mide((0.95, 3.05), (4.95, 6.05)), [])
ve("un borde en medio de la voz", mide((0.95, 2.6)), ["VOZ CORTADA"])
ve("en un valle de la voz sí se puede cortar", mide((0.95, 2.6), valles=(2.6,)), [])
ve("el mismo trozo partido por un zoom no es un corte", mide((0.95, 2.6), (2.6, 3.05)), [])
ve("un plano sin voz", mide((3.2, 4.8)), ["TOMA SIN HABLAR"])
ve("un silencio largo dentro del plano", mide((0.95, 6.05)), ["SILENCIO"])
ve("el mismo trozo dos veces en el bloque", mide((0.95, 2.1), (4.95, 6.05), (0.95, 2.1)), ["FRASE REPETIDA"])
# el agente da un JSON roto (una comilla doble dentro de un texto): se le vuelve a pedir diciéndole por qué
class _R:
    def __init__(s, o): s.stdout, s.stderr = o, ""
# una toma en la que no se oye ninguna palabra no entra nunca, aunque el agente la elija (el autor, 17-12-2026: «¿cómo va a haber un hook sin voz?»; ). Lo
# que la escucha se inventa en un ruido («Gracias.») se pregunta también en los hooks
_Tm, _Xm, _Gm, _vm = [(0, 1), (2, 2.5), (3, 5), (6, 6.4), (7, 9)], ["Hola a todos.", "", "esto es lo que hago", "...", "y acaba."], "Hook 1: Hola a todos.\nEsto es lo que hago y acaba.", []
_dm, _ = R.elegir(_Gm, _Tm, _Xm, pedir=lambda p: (_vm.append(p), {"hooks": {"1": [0], "2": [1], "3": [3, 0]}, "cuerpo": [2, 3, 4]})[1])
ve("lo que no tiene palabras no se le ofrece al agente", [x.split("\t")[0] for x in R.lista(_Tm, _Xm).splitlines()], ["0", "2", "4"])
ve("la «y» que suelta no se oye y con su frase sí, es voz", R.con_su_frase(["se lo pasas", "", "lo analiza", ""], {(0, 3): "Se lo pasas y lo analiza."}), ["se lo pasas", "y", "lo analiza", ""])
_qg = lambda x, j: _hay(R.quejas({"hooks": {"1": [0], "2": [1]}, "cuerpo": [2]}, ["Hola a todos.", x, "Esto es lo que hago."], [(0, 1), (3, 3.5), (6, 8)], _Gm, juntos=j), R.SUELTO)
ve("el «Gracias.» de un ruido en un hook se pregunta; lo que dice el guion, no", [_qg(x, {}) for x in ("Gracias.", "Amén.", "Hola")], [True, True, False])
_xs = ["y te lo mando", "¡Quédese!", "ahora después."]; _js = {(0, 2): "Y te lo mando ahora después."}; _qs = lambda j: [x for x in R.quejas({"hooks": {"1": [0]}, "cuerpo": [0, 2]}, _xs, [(0, 1), (1.2, 1.6), (1.9, 3)], "Hook 1: Y te lo mando\nY te lo mando ahora después.", juntos=j) if x.endswith(R.SEGUIDO)]
ve("lo inventado que no suena con su frase no se pide que entre", (len(_qs(None)) > 0, _qs(_js)), (True, []))
_ep6 = senal((1, -75), (2, -20), (1, -75), (.5, -20), (1, -75), (2, -20), (1, -75)); _tp6 = O.tramos(_ep6, O.umbral(_ep6)[2]); _pl6 = [(1, 3), (4, 4.5), (5.5, 7.5)]
# --- lo que protegían los casos retirados del corte viejo y el motor nuevo sigue necesitando (18-12-2026) ---
# plano-corto-apretar-001 (el editor: «plano de 0,4 s, únelo»): un plano corto se abre al silencio; si no cabe, PLANO CORTO
TC = [(1.0, 3.0), (4.0, 4.3), (5.5, 7.0)]
pc = O.planos(TC, [0, 1, 2], 9)[1]
ve("un plano corto se abre hacia el silencio", (round(pc[1] - pc[0], 2) >= O.PLANO_MIN, pc[0] > 3.5, pc[1] < 4.9), (True, True, True))
ve("abierto, sigue sin pisar la voz de al lado", any(a < x < b for x in pc[:2] for a, b in TC), False)
ve("un plano de 0,38 s entre dos saltos", [x.split(":")[0].rsplit(" ", 1)[0] for x in O.comprobar([{"a": 3.97, "b": 4.35, "t": 0, "bloque": 0}], TC)], ["PLANO CORTO"])
ve("el mismo trozo corto, seguido de su continuación, no", O.comprobar([{"a": 3.97, "b": 4.35, "t": 0, "bloque": 0}, {"a": 4.35, "b": 4.8, "t": .38, "bloque": 0}], [(4.0, 4.7)]), [])
# corte-guion-020 («y lo | lo analizará») y plan-falso-guion-001 («y no, no tienes»: el guion la lleva dos veces)
ve("la palabra repetida en la unión de dos tramos", R.en_union([0, 1], ["Se lo pasas y lo", "lo analizará por ti"], "Se lo pasas y lo analizará por ti"), [(0, 1, "lo")])
ve("si el guion la dice dos veces, no", R.en_union([0, 1], ["Y no.", "No tienes que pagar más"], "Y no, no tienes que pagar más"), [])
ve("la unión repetida se le pregunta al agente", any(x.endswith(R.UNION) for x in R.quejas({"hooks": {"1": [2], "2": [2], "3": [2]}, "cuerpo": [0, 1]}, ["Se lo pasas y lo", "lo analizará por ti", "Mira esto que te enseño"], guion="Se lo pasas y lo analizará por ti")), True)
# corte-guion-013 y 016 (la razón, vertical): la línea del guion grabada que se queda fuera con otra toma dicha de otra forma
GR = "Te da la razón porque está hecho para caerte bien\nLo entrenan personas que puntúan su respuesta\nY el sí puntúa más\nDe hecho creo que fue en abril"
XR = ["Te da la razón porque está hecho para caerte bien.", "Lo entrenan personas que puntúan su respuesta", "Y...", "y el sí puntuó a más.", "Pero entre eran personas que puntuaban su respuesta y el sí puntuó a más."]
ve("la línea del guion que ningún tramo elegido dice", R.del_guion_fuera({0, 3}, XR, GR), [(1, "lo entrenan personas que puntuan su respuesta")])
ve("si otro tramo elegido la dice, aunque mal oída, no", R.del_guion_fuera({0, 4}, XR, GR), [])
ve("lo que no es del guion puede quedarse fuera", R.del_guion_fuera({0, 1, 3}, XR + ["Espera que lo repito otra vez desde el principio"], GR), [])
ve("la línea perdida se le pregunta al agente", any(x.endswith(R.FALTA) for x in R.quejas({"hooks": {"1": [0], "2": [0], "3": [0]}, "cuerpo": [0, 3]}, XR, guion=GR)), True)
# corte-guion-017 (el editor, 12-12: «en ninguna opción puede parar»): con quejas que no se arreglan, la elección sale igual, con sus quejas
dq = {"hooks": {"1": [0], "2": [0], "3": [0]}, "cuerpo": [0, 4, 4]}
ve("con quejas sin arreglar el corte sigue", (lambda d, q: (d == dq, bool(q)))(*R.elegir(GR, [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)], XR, pedir=lambda p: dq)), (True, True))
# sobra-auth-001 (Mac del autor, sesión de claude caducada): sin sesión, claude sale con error y sin texto; no se cae, devuelve None
class _F:
    stdout, stderr, returncode = "", "Invalid API key · Please run /login", 1

# el agente se lanza ligero (el editor, 18-12-2026): sin conectores, skills, ajustes ni CLAUDE.md; y solo con la herramienta de leer cuando hay carpeta
_ord = []
# en un ordenador cuyo claude no entiende la llamada ligera: se repite con la de siempre, avisando, y el trabajo sale igual
class _E: stdout = ""; stderr = "error: unknown option '--tools'"; returncode = 1
_ord2 = []
class _L: stdout = '{"type":"result","is_error":true,"result":"You\'ve hit your session limit · resets 5pm"}'; stderr = ""; returncode = 1
_ord3 = []
_ob = [(0.0, .3, "red"), (.3, .6, "social"), (.6, 1.0, "falsa"), (1.1, 1.4, "llena"), (1.4, 1.5, "de"), (1.5, 2.0, "clientes")]
_eb = [("red", "s1"), ("social", "s1"), ("llena", "s2"), ("de", "s2"), ("clientes", "s2")]
_gb = "una red social falsa llena de clientes"
# la primera vez que corre la pasada nadie ha bajado los planos: los de la media pantalla son los que llevan algo montado arriba, y ahí se corta la cola (24-12-2026)
_vb = lambda y1, i="b": dict(id=i, trackId="t0", content="video", startTime=2, endTime=4, transform=dict(x=.5, y=y1, scale=1))
_ep = lambda y1, y2: dict(formato="podcast", caps=[], pistas=[dict(id="t0")], els=[dict(_vb(.5, "a"), startTime=0, endTime=2), _vb(y1), dict(id="m", trackId="t1", content="video", startTime=2, endTime=4, transform=dict(x=.5, y=y2, scale=1))])
_wq = [(41.97, 42.1, "sola"), (42.2, 42.4, "por"), (43.7, 44.0, "chatbot")]
_oq = [(0, .2, "Tienes"), (.2, .4, "este"), (.4, .8, "vestido"), (.8, .9, "en"), (.9, 1, "la"), (1, 1.2, "M."), (1.3, 1.4, "Y"), (1.4, 1.5, "tu")]
_C = lambda y2, de=26.87: dict(formato="podcast", planos=[dict(start=0, end=27.0, pantalla="completa"), dict(start=27.0, end=30, pantalla="mitad", cara=[273, 1118, 807, 1835])], cosas=[dict(que="sub", de=de, a=27.07, y=0.5896, caja=[389, 1085, 691, 1179]), dict(que="sub", de=27.07, a=27.5, y=0, caja=[192, y2, 888, y2 + 94])])
# 25-12-2026 (200 euros sin la animación «videos»): dos planos enteros con la cara a distinta altura; el que viene va igual de alto, así que baja lo justo para librar las dos, si cabe en la zona
_D = lambda b: dict(formato="podcast", planos=[dict(start=23.07, end=23.37, pantalla="completa", cara=[291, 351, 789, b]), dict(start=23.37, end=24.8, pantalla="completa", cara=[303, 387, 777, 1034])], cosas=[dict(que="sub", de=23.17, a=24.7, y=0.5896, caja=[166, 1048, 914, 1216]), dict(que="sub", de=24.9, a=27, y=0.5896, caja=[300, 1085, 780, 1179])])
_bs = [dict(que="sub", de=81.0, a=82.0, y=0.8885, caja=[295, 1659, 785, 1753]), dict(que="sub", de=81.0, a=82.0, y=0.7, caja=[295, 1300, 785, 1394])]
_mt = [dict(hook=1, frase="Antes de abrir tu primer negocio", **{"in": 4, "out": 7}), dict(hook=1, frase="Un estudiante chino ha sacado una nueva herramienta.", **{"in": 12, "out": 14}),
       dict(hook=None, frase="y ya tiene", **{"in": 15, "out": 17}), dict(hook=2, frase="Vas a abrir tu tienda", **{"in": 35, "out": 37}), dict(hook=2, frase="Un estudiante chino ha sacado una herramienta.", **{"in": 41, "out": 43}),
       dict(hook=3, frase="La mayoría nunca ha usado esto.", **{"in": 50, "out": 52}), dict(hook=3, frase="Un bot de verdad. Mira la diferencia.", **{"in": 53, "out": 55})]
_pl = [dict(content="video", startTime=t, endTime=t + d, sourceInPoint=i) for t, d, i in ((0, 2.4, 4.6), (2.4, 2, 12), (4.4, 2, 15), (16, 2, 35), (18, 2, 41), (30, 2, 50), (32, 2, 53))]
def _toma_dji(nombre):   # el entrevistador a pantalla completa por encima de un subtítulo, con el bruto en la carpeta de los pilotos
    E = [dict(id="p", trackId="T0", content="video", startTime=0, endTime=9), dict(id="c", trackId="T1", content="text", startTime=2, endTime=3), dict(id="v", trackId="T2", content="video", startTime=1, endTime=4)]
    return _RNp.bajo_entrevistador(lambda q, **k: {"tracks": {"tracks": [{"id": x} for x in ("T0", "T1", "T2")]}, "elements": {"elements": E}, "captions": {"captions": [{"id": "c"}]}, "getTransform": dict(x=.5, y=.5, scale=1),
                                                   "mediaStatus": {"media": [dict(elementId="v", sourcePath=f"/x/media/podcast-x/{nombre}")]}}[q])
_mu_dji = lambda *t: [x[:12] for x in _RNp.musica({"elementos": [dict(content="localAudio" if x.startswith("IMG_") else "music", title=x) for x in t]}, "VIDEO · x · Podcast")]
_golpe = [dict(id="a", a=0, b=58, t="la del motor"), dict(id="g", a=34.8, b=35.8, t="golpe"), dict(id="m", a=82, b=85, t="la suya del 3")]
_golpe2 = [dict(id="a", a=0, b=58, t="la del motor"), dict(id="b", a=68, b=72, t="la del 2"), dict(id="g", a=69, b=69.6, t="golpe")]
_lg = [dict(id="c", t="Midnight", a=0.0, b=43.23), dict(id="h", t="Find", a=53.23, b=56.7), dict(id="s", t="golpe.wav", a=52.23, b=52.63), dict(id="g", t="golpe.wav", a=10.0, b=10.4)]   # cortado 1 s del cuerpo: la del hook 2 se queda atrás
_tm = lambda *T: [dict(n=n, **{"in": a, "out": b, "bruto_in": i, "bruto_out": i + b - a}) for n, (a, b, i) in enumerate(T)]
_rl = lambda *B: round(_MDr.reloj(_tm((0, 15.37, 100), (15.37, 30, 115.77)), _tm(*B))[1](15.27), 2)   # una animación que entra en 15,27 y un corte de 0,4 s tres fotogramas después
_m = ["VOZ CORTADA 4.63: x", "AIRE EN EL CORTE 9.00: y"]
_mt = [dict(L="H1", hook=1, **{"in": 9.3, "out": 11.5}, oido="uno", frase="uno", start=0, end=2.2, id="a"), dict(L="C", hook=None, **{"in": 20.0, "out": 26.0}, oido="mal bien dos", frase="x", start=2.2, end=8.2, id="b"),
       dict(L="C", hook=None, **{"in": 40.0, "out": 42.0}, oido="fuera", frase="fuera", start=8.2, end=10.2, id="c"), dict(negro=True, **{"in": 0, "out": 10}, start=10.2, end=20.2, id="n"), dict(L="H2", hook=2, **{"in": 60.0, "out": 62.0}, oido="h2", frase="h2", start=20.2, end=22.2, id="d")]
_ed = [dict(content="video", id="a", startTime=0, endTime=2.2, sourceInPoint=9.3, sourceOutPoint=11.5), dict(content="video", id="b", startTime=2.2, endTime=6.2, sourceInPoint=22.0, sourceOutPoint=26.0),
       dict(content="photo", id="n", startTime=6.2, endTime=16.2, sourceInPoint=0, sourceOutPoint=10), dict(content="video", id="d", startTime=16.2, endTime=18.2, sourceInPoint=60.0, sourceOutPoint=62.0)]
_pt = [*_ed[:1], dict(_ed[1], endTime=4.2, sourceOutPoint=24.0), dict(_ed[1], id="b2", startTime=4.2, sourceInPoint=24.0), dict(_ed[2], endTime=9.2), dict(_ed[2], id="n2", startTime=9.2), _ed[3]]
#  (25-12-2026): dos fotogramas quitados justo al final de una voz sacada no cambian la firma, que va a décimas; y al revisar el corte se cuadra también con la voz dentro
_v37 = [[300.0, 4.0, 9.98, 12.0], [300.0, 10.0, 14.0, 40.0]]; _q37 = lambda k, d: [[*u[:2], u[2] - d * (j == k), u[3]] for j, u in enumerate(_v37)]
_pl = lambda a, b, i, m="M": dict(trackId="p", content="video", startTime=a, endTime=b, sourceInPoint=i, aliasId=m)
_ps = "motion hook3 sonido hook2 canciones subtitulos pasada entrada colocar escribir".split(); _h = lambda **mal: {p: dict(estado=mal.get(p, "hecho"), hora=9) for p in _ps}
_pw = [(1.5, 2.0, "uno"), (2.0, 2.5, "dos"), (2.5, 3.0, "tres")]; _pc = lambda a, b, t: [dict(desde=a, hasta=b, texto=t)]; _ph = lambda a, b, t, cap=False: [dict(id="b", a=a, b=b, txt=t, cap=cap)]; _pq = lambda h, q: _MAD.pisados([(2.0, 2.5)], h, q, _pw)
_vc = lambda n, a, b: dict(id=f"c{n}", content="localAudio", title=f"cliente-t1-c{n}", startTime=a, endTime=b)
_guard = {"subtitulos": None}; _orden = []
def _cs(nombre, **k):
    _orden.append(nombre)
    return {"captions": {"captions": [dict(id="c1", startTime=1, endTime=2, text="hola")]}, "elements": {"elements": [_pl(0, 4, 10)]}, "tracks": {"tracks": [dict(id="p")]}}.get(nombre, {})
_ogk = [(i * .2, i * .2 + .2, w) for i, w in enumerate("¿Qué es Grok y por qué todo el mundo habla de él".split())]
# la palabra de después se oyó mal (el editor, 22-12-2026, El Excel: faltaban «queríamos» y «todas» y no avisaba nadie)
_gx = "esta persona que todos queriamos era el excel en el almacen estaban todas casi acusamos a alguien"
_ex = [(w, n) for n, t in enumerate(("esta persona que todos", "era el excel", "en el almacen estaban", "casi acusamos a alguien")) for w in t.split()]
_ox = [(i * .3, i * .3 + .2, w) for i, w in enumerate("esta persona que todos creíamos. Excel en el almacén estaban todas. Y acusamos a alguien".split())]
_r = {"subs": [{"a": 0, "texto": "una red social"}, {"a": 1, "texto": "llena de clientes"}]}
_hay = [{"startTime": 0, "text": "una red social"}, {"startTime": .6, "text": "falsa"}, {"startTime": 1, "text": "llena de clientes"}]
# 24-12-2026 (200 euros vertical, 47,63): lo repuesto al final de un gancho y al principio del siguiente; luego se corta el principio del segundo, o un segundo de antes de los dos
_b4 = {"subs": [{"a": 36.8, "texto": "mira lo que pagas"}, {"a": 47.73, "texto": "te sale más caro,"}, {"a": 48.37, "texto": "una suscripción"}]}; _pl4 = [[33.67, 37.63, 7.69], [47.63, 50.83, 14.63]]
_h4 = lambda *x: [{"startTime": a, "endTime": b, "text": t} for a, b, t in x]
_e = lambda i, f, c, k="text": {"id": i, "content": k, "fontFamily": f, "textColor": c}
_blq = lambda t, a, b: dict(id=t, content="text", fontFamily="Montserrat-Bold", textColor="#FFFFFFFF", startTime=a, endTime=b, text=t, trackId="v", transform={"x": .5, "y": .6, "scale": 1})
def _con_revisado(que, r=dict(subs=[], guion="")):
    _RN4.revisados = lambda n: r
    try: return que()
    finally: _RN4.revisados = _rv4
#  (100 clientes podcast 8,00): lo que textos.py ya comparó con el guion y con dos escuchas no lo cambia una escucha sola
_cx4 = lambda: dict(N=_N4, caps=[], els=[_blq("cada una con", 8.0, 8.6)]); _oi4 = [(8.0, 8.2, "una"), (8.2, 8.4, "pues"), (8.4, 8.6, "con")]
#  y  (200 euros vertical, 37,31 y, tras el negro, 47,63): dos palabras que faltan no van juntas si entre ellas calla la voz. 2.7, 3.0 y
# 2.2 (modelos vertical, 56,07 «FABEL» y 13,87 «tarea Así»): se escriben como en el guion, y la que acaba una frase no va con la que empieza la siguiente
_e24 = [(w, n) for n, x in enumerate(("mira lo que pagas", "te sale mas")) for w in x.split()]
_o24 = [(36.0, 36.2, "mira"), (36.2, 36.4, "lo"), (36.4, 36.6, "que"), (36.6, 37.3, "pagas"), (37.31, 37.7, "ahora."), (47.63, 47.73, "Qué"), (47.73, 47.8, "te"), (47.8, 47.95, "sale"), (47.95, 48.1, "más")]
_pal4 = lambda r: [(k, " ".join(w for _, _, w in x)) for k, x in r]
_e25 = [(w, n) for n, x in enumerate(("con opus o con", "que dale")) for w in x.split()]
_o25 = [(i * .3, i * .3 + .2, w) for i, w in enumerate("con Opus o con FABEL. Así que dale".split())]
def _ya4(subs, oye, guion):
    o = [(i * .3, i * .3 + .2, w) for i, w in enumerate(oye.split())]
    return _pal4(RPB.palabras_de_borde([(w, n) for n, x in enumerate(subs) for w in RPB.dichas(x)], o, guion))
def _dos4(subs, oye, guion, corte):
    o = [(i * .3, i * .3 + .2, w) for i, w in enumerate(oye.split())]
    return _pal4(RPB.palabras_de_borde([(w, n) for n, x in enumerate(subs) for w in RPB.dichas(x)], o, guion, corte=corte))
_mal, _cli = "El 90 % de la información lo está haciendo mal. Es lo primero que instalamos a todos nuestros clientes.", [(19.31, 20.31)]   # la voz del cliente, en otra pista: ahí la escucha no oye nada
def _con_cliente(estira, uno, dos):
    o = [(round(16 + .33 * n, 2), round(16.3 + .33 * n, 2), w) for n, w in enumerate(_mal.split(" Es ")[0].split())]; o[-1] = (o[-1][0], 19.31 + estira, "mal."); o += [(round(20.31 + .27 * n, 2), round(20.56 + .27 * n, 2), w) for n, w in enumerate(("Es " + _mal.split(" Es ")[1]).split())]
    return [[w for *_, w in q] for _, q in _RPo.palabras_de_borde([(p, i) for i, x in enumerate((uno, dos)) for w in x.split() for p in _RPo.dichas(w)], o, _mal, _cli)]
# 25-12-2026: el autor (podcast del modo advisor 5,27; vertical del editor 7,83): el nombre que Edits se come y las escuchas oyen mal, como en el guion aunque él lo lleve en
# minúscula y diga ahí algo más que no se ha dicho («modo», «Asesor.»). Lo que no es un nombre, o no es de ese sitio, como se oye
_ga5 = "Anthropic ha sacado un modo que casi nadie conoce. Te lo explico.\nSe llama modo advisor. Asesor.\nLo ha sacado Anthropic hace muy poco.\nSonnet decide solo. Comenta «advisor»."
_ad5 = lambda antes, oye, luego: _dos4([antes, luego], f"{antes} {oye} {luego}", _ga5, f"{antes} {oye} {luego}")
# el nombre con que el guion abre frase no pierde su mayúscula aunque la escucha no ponga el punto, ni la pierde la marca que oye en minúscula o que él lleva así; lo que no es un nombre, si la voz sigue, sí
_md5 = "Y cada uno es como una persona distinta.\nHaiku es un chaval de quince años.\nOpus, alguien que lleva años.\nClaude tiene varios modelos.\n¿Tienes este vestido en la M? Y tu bot contesta.\nen la M Y tu bot y ya\nLe pides a claude que hackee una app."
# 25-12-2026, : la palabra del hook 1, que no lleva subtítulos, no se queda con la del cuerpo (modelos podcast 3,94 sin «Y cada», bot podcast 3,46 sin «Te escribe» y 200 euros podcast 5,90 sin «las páginas web»)
_hk5r = lambda hook, come, queda, guion, antes=0.0, corte="": (lambda H, O: RPB.palabras_de_borde([(p, n) for n, x in enumerate(queda) for p in RPB.dichas(x)], O, guion, [(0.0, len(H) * .3)], corte))(hook.split(), [(max(i * .3 - antes, 0), i * .3 + .3 - antes, w) for i, w in enumerate(" ".join([hook, come, *queda]).split())])
_hk5 = lambda *x, **y: _pal4(_hk5r(*x, **y))
_bt5 = ("si tu bot contesta con un menú pierdes ventas.", "Te escribe", ["una clienta", "tienes este vestido"], "Te escribe una clienta: ¿tienes este vestido?")
def _te4():
    E = dict(N="VIDEO · x · Llamada vertical", formato="vertical", guion=None, energia=[], pistas=[dict(id="v")], oidas=[(69.0, 69.3, "bien."), (69.37, 69.45, "Te"), (69.45, 69.6, "lo"), (69.6, 70.0, "explico"), (70.0, 70.5, "fácil.")],
             caps=[dict(id=i, startTime=a, endTime=b, text=x, tokens=[dict(text=w, originalText=w) for w in x.split()]) for i, a, b, x in (("a", 68.6, 69.3, "muy bien"), ("b", 69.45, 70.5, "Lo explico fácil"))], els=[])
    P = _SPc.piezas_iniciales(E); _SPc.rellenar_bordes(E, P); return " ".join(w["t"] for p in P for w in p["ws"])
def _hk5p(antes):   #  por la pasada: el hook 1 acaba en 3,47, Edits se ha comido «Te» y la escucha la adelanta `antes` (25-12-2026, bot podcast)
    E = dict(N="VIDEO · x · Podcast", formato="podcast", guion=None, energia=[], pistas=[dict(id="v")], els=[], _sin_subs=[(0.0, 3.47)],
             oidas=[(3.04, 3.36, "ventas."), (3.46 - antes, 3.56 - antes, "Te"), (3.56 - antes, 3.74 - antes, "escribe"), (3.74 - antes, 3.86, "una"), (3.86, 4.3, "clienta.")],
             caps=[dict(id="a", startTime=3.57, endTime=4.4, text="escribe una clienta", tokens=[dict(text=w, originalText=w) for w in ("escribe", "una", "clienta.")])])
    P = _SPc.piezas_iniciales(E); _SPc.rellenar_bordes(E, P); P.sort(key=lambda p: p["a"]); return " ".join(w["t"] for p in P for w in p["ws"]), min(p["a"] for p in P) >= 3.47 and all(p["b"] - p["a"] > 0.05 for p in P)
#  (100 clientes vertical 28,43, vídeo 78-A): al reponer «diga», el subtítulo acababa en «…antes de que» y Edits enseñaba esa «que» un instante
def _que4():
    o = [(28.94, 29.66, "contestarlas"), (29.67, 29.9, "antes"), (29.9, 30.0, "de"), (30.0, 30.27, "que"), (30.27, 30.37, "te"), (30.37, 30.46, "lo"), (30.46, 30.63, "digan.")]
    E = dict(N="VIDEO · x · Llamada vertical", formato="vertical", guion=None, energia=[], pistas=[dict(id="v")], oidas=o, els=[],
             caps=[dict(id="a", startTime=28.93, endTime=30.47, text="contestarlas antes de que te lo", tokens=[dict(text=w, originalText=w) for _, _, w in o[:-1]])])
    P = _SPc.piezas_iniciales(E); _SPc.rellenar_bordes(E, P); return [(p["tipo"], " ".join(w["t"] for w in p["ws"])) for p in P]
# bot vertical 8,04: Edits deja puesto el de delante mientras suena la que se comió, y a ella le quedaban dos fotogramas (RELÁMPAGO en cada vuelta)
def _sigue4():
    E = dict(N="VIDEO · x · Llamada vertical", formato="vertical", guion=None, energia=[], pistas=[dict(id="v")], els=[],
             oidas=[(7.38, 7.78, "y"), (7.78, 7.94, "tu"), (7.94, 8.04, "WhatsApp"), (8.04, 8.5, "contesta."), (8.67, 8.94, "Pulsa"), (8.94, 9.14, "uno")],
             caps=[dict(id=i, startTime=a, endTime=b, text=x, tokens=[dict(text=w, originalText=w) for w in x.split()]) for i, a, b, x in (("a", 7.53, 8.43, "Y tu WhatsApp"), ("b", 8.67, 9.2, "Pulsa uno"))])
    P = _SPc.piezas_iniciales(E); _SPc.rellenar_bordes(E, P); return [(" ".join(w["t"] for w in p["ws"]), round(p["a"], 2)) for p in P]
# 2.6 (100 clientes podcast 28,43): tres preguntas seguidas; el «text» de Edits esconde cada «?» y la segunda parecía la primera, abierta otra vez
_c26 = lambda a, *ws: dict(id=str(a), startTime=a, endTime=a + 1, text=" ".join(ws).rstrip("?"), tokens=[dict(text=w, originalText=w) for w in ws])
_tres = [_c26(28.4, "¿Quién", "es", "tu", "cliente", "ideal?"), _c26(29.5, "¿Qué", "objeción", "le", "ponen?"), _c26(31.1, "¿Y", "qué", "les", "gusta?")]
#  (100 clientes partida 11,87): el «?» que oyó Edits cierra la pregunta aunque la escucha oiga «Japón.» y el guion no pregunte
_c107 = [dict(id="c", startTime=11.87, endTime=14.5, text="¿quieres abrir una tienda en Japón", tokens=[dict(text=w, originalText=o) for w, o in zip("¿quieres abrir una tienda en Japón".split(), "¿Quieres abrir una tienda en Japón?".split())])]
_o107 = [(12.4 + i * .3, 12.6 + i * .3, w) for i, w in enumerate("quieres abrir una tienda en Japón.".split())]
_c2p = [dict(id="a", startTime=9.72, endTime=11.0, text="dice? ¿Por qué crees"), dict(id="b", startTime=11.0, endTime=12.0, text="que pasa?")]; _o2p = [(9.7, 9.95, "dice?"), (10.2, 10.3, "¿Por"), (10.3, 10.5, "qué"), (10.5, 11.0, "crees"), (11.0, 11.2, "que"), (11.2, 11.7, "pasa?")]
_o3p = [(66.73, 66.85, "¿A"), (66.85, 67.31, "cuándo"), (67.31, 67.45, "usar"), (67.45, 67.65, "cada"), (67.65, 67.85, "uno?"), (68.01, 68.35, "Haiku,"), (69.49, 69.91, "Fable...")]
_c3p = lambda fin: [dict(id="a", startTime=66.77, endTime=67.77, text="¿A cuándo usar cada"), dict(id="b", startTime=67.77, endTime=68.47, text="uno, Haiku,"), dict(id="c", startTime=68.47, endTime=70.0, text=fin)]
def _cierra4(): return [(w, bool(d)) for _, _, w, d in RPB.preguntas_sin_cerrar(dict(N="VIDEO · x · Llamada pantalla partida", caps=_c107, els=[], _guion="", _guion_raw="Por ejemplo, quieres abrir una tienda en Japón."), _o107)]
#  (200 euros vertical 0,00-3,47 sin subtítulos): con textos.json la pasada iba sin guion y el tramo que Edits dejaba en blanco se quedaba así
_E3 = dict(N="VIDEO · x · Llamada vertical", guion=None, oidas=[(.1 + i * .3, .3 + i * .3, w) for i, w in enumerate("sabes que ya pagas dos mil euros".split())])
# y el relleno no junta el final de una frase con el principio de la siguiente (modelos partida, «la universidad | Lo puedes usar») ni repite la del subtítulo de detrás
def _rell3():
    E = dict(_E3, formato="vertical", energia=[], pistas=[dict(id="v")], oidas=[(i * .3, i * .3 + .3, w) for i, w in enumerate("salido de la universidad. Lo puedes usar hoy siempre".split())],
             caps=[dict(id="c", startTime=2.4, endTime=3.0, text="hoy siempre", tokens=[dict(text=w, originalText=w) for w in ("hoy", "siempre")])],
             els=[dict(id="V", content="video", trackId="v", startTime=0, endTime=3, volume=1, transform=dict(x=.5, y=.5, scale=1)), dict(id="c", content="text", trackId="t", startTime=2.4, endTime=3.0, text="hoy siempre", fontFamily="Montserrat-Bold", textColor="#FFFFFFFF")])
    P = _SPc.piezas_iniciales(E); _SPc.rellenar(E, P); _SPc.soltar_dobles(E, P); return [" ".join(w["t"] for w in p["ws"]) for p in P]
#  (bot podcast 19,60): un «tal» de más tras la última palabra que suena; la voz que se apaga es la de «inventa», no la suya
_en40 = [dict(t0=0.0, db=[-20] * 20 + [-32, -40, -48, -60, -64, -62, -61, -63, -60] + [-20] * 10)]; _o40 = [(0.0, .5, "se"), (.5, .7, "lo"), (.7, 1.0, "inventa")]
_c40 = lambda t: [dict(id="c", startTime=0.0, endTime=1.4, text=t)]
# 2.3 (200 euros podcast): partir un plano para encuadrarlo no cambia lo que se oye
_pl23 = lambda *x: [dict(ruta="/m/IMG_1.MOV", si=a, so=b, t0=c, t1=d, vel=1) for a, b, c, d in x]

# La pasada nunca se queda a medias (4#0): un Edits de mentira donde cada palabra tiene SU hora,
# la que la API no da. Se parte por ella, lo que un recorte deja fuera se pierde y al juntar la palabra repetida se queda una vez
import types as _ty4, contextlib as _cl4, io as _io4, unittest.mock as _mk4
class _Ed4:
    def __init__(s, *caps): s.n, s.t, s.sel, s.c = 0, {}, [], {i: dict(a=a, b=b, an=a, tk=[(w, h) for w, h in tk]) for i, a, b, tk in caps}
    def ve(s, i, c): return dict(id=i, startTime=c["a"], endTime=c["b"], text=" ".join(w for w, _ in c["tk"]), tokens=[dict(text=w, originalText=w) for w, _ in c["tk"]])
    def caps(s): return sorted((s.ve(i, c) for i, c in s.c.items()), key=lambda c: c["startTime"])
    def nuevo(s, **c): s.n += 1; s.c[f"n{s.n}"] = c; return f"n{s.n}"
    def __call__(s, op, **k):
        i = k.get("id"); c = s.c.get(i)
        if op == "captions": return dict(captions=s.caps())
        if op == "elements": return dict(elements=[dict(e, id=j, content="text") for j, e in s.t.items()])
        if op == "getElement": return dict(s.ve(i, c), sourceStart=round(c["a"] - c["an"], 4), fontFamily="Montserrat-Bold", fontSize=79, animation="none") if c else dict(s.t[i], id=i)
        if op == "splitCaption":
            iz, de = [x for x in c["tk"] if x[1] < k["time"]], [x for x in c["tk"] if x[1] >= k["time"]]
            if not c["a"] < k["time"] < c["b"] or not iz or not de: raise RuntimeError("caption split declined: no tokens on one side")
            s.nuevo(a=c["a"], b=k["time"], an=c["an"], tk=iz); s.nuevo(a=max(k["time"], de[0][1]), b=c["b"], an=max(k["time"], de[0][1]), tk=de); del s.c[i]
        if op == "mergeCaptions":
            o = [x["id"] for x in s.caps()]; j = o[o.index(i) + 1]; d = s.c.pop(j); del s.c[i]
            s.nuevo(a=c["a"], b=d["b"], an=c["an"], tk=c["tk"] + (d["tk"][1:] if c["tk"][-1][0].strip(".") == d["tk"][0][0] else d["tk"]))
        if op == "editCaption": c["tk"] = [(w, h) for w, (_, h) in zip(k["text"].split(), c["tk"])]
        if op == "deleteCaptions": del s.c[i]
        if op == "selectById": s.sel = [i]
        if op == "delete": [s.t.pop(j, None) for j in s.sel]
        if op == "trimClip":
            x, (a, b) = c or s.t[i], ("a", "b") if c else ("startTime", "endTime")
            x[a if k["side"] == "left" else b] = round(x[a] + k["delta"] if k["side"] == "left" else x[b] - k["delta"], 4)
            if c: c["tk"] = [y for y in c["tk"] if c["a"] - .004 <= y[1] < c["b"] - .001]
        if op == "valueFields": return dict(fields=["", "", "", *_PLT.SUB_CONTORNO])
        return {"tracks": dict(tracks=[]), "projects": dict(projects=[])}.get(op, {})
    def texto(s, t, a, b, tr): s.n += 1; s.t[f"t{s.n}"] = dict(text=t, startTime=a, endTime=b, fontFamily="Montserrat-Bold", textColor="#FFFFFFFF"); return f"t{s.n}"
def _pasada4(ed, P, oidas):
    """Lo escrito, y con qué código acaba, al llevar los captions de `ed` a las piezas P (tipo, a, b, [(palabra, su caption, qué palabra suya)])."""
    E = dict(N=_N4.replace("Podcast", "Llamada vertical"), formato="vertical", caps=ed.caps(), els=[dict(c, content="text", transform={}) for c in ed.caps()], pistas=[], oidas=oidas, energia=[])
    P = [dict(id=f"p{n}", tipo=q, a=a, b=b, tr=dict(scale=.85), color="#FFFFFF", capa="v", src=["c"], ws=[dict(t=w, o=w, cap=str(c), ta=a, tb=b, **(dict(k=(c, j)) if c else {})) for w, c, j in ws]) for n, (q, a, b, ws) in enumerate(P)]
    for p in P:
        for j, w in enumerate(p["ws"]): w["ta"] = w["ta0"] = p["a"] + j * (p["b"] - p["a"]) / len(p["ws"]); w["tb"] = w["ta"] + .05
    en = lambda a, b: [c for c in ed.caps() if a - .05 <= c["startTime"] < b - .02]
    with _cl4.redirect_stdout(_io4.StringIO()), _mk4.patch("time.sleep"), _mk4.patch.object(_SPc, "_apuntar", lambda *x: None), _mk4.patch.object(_SPc, "animar", lambda *x, **k: 0), \
            _mk4.patch.object(_RN4, "bajo_entrevistador", lambda *x, **k: []), _mk4.patch.object(_SPc, "quedan_tras_escribir", lambda *x: []):
        if hasattr(_SPc, "imposibles_a_bloque"): _SPc.imposibles_a_bloque(E, P)
        ops = _SPc.planear(E, P)
        if any(o["op"] == "imposible" for o in ops): return 1, "no escribe nada"
        r = _SPc._escribir(E["N"], E, P, ops, ed, lambda *x: None, lambda m: 1, en, ed.texto, [], {}, None, "-", _ty4.SimpleNamespace(leer=lambda c: dict(subtitulos=ed.caps(), elementos=c("elements")["elements"])))
    X = sorted([(c["startTime"], c["endTime"], c["text"]) for c in ed.caps()] + [(e["startTime"], e["endTime"], e["text"]) for e in ed.t.values()])
    return r, " | ".join(x for _, _, x in X) + (" · dos a la vez" if any(x[1] > y[0] + .02 for x, y in zip(X, X[1:])) else "")
def _oy4(t, *h): return [(a, b, w) for w, a, b in zip(t.split(), h, h[1:])]
# 200 euros vertical, 48,03 (22-12, 01:51): el recorte se llevaba «caro,» y la pasada paraba
_c4 = ("c", 47.7, 49.1, [("te", 47.7), ("sale", 47.9), ("más", 48.03), ("caro,", 48.305), ("una", 48.42), ("suscripción", 48.6)])
_o4 = _oy4("te sale más caro, una suscripción", 47.7, 47.9, 48.03, 48.2, 48.42, 48.6, 49.1); _w4 = lambda a, b: [(w, "c", j) for j, (w, _) in enumerate(_c4[3])][a:b]
# 200 euros podcast, 28,10 («no encuentro el segundo que deja 1 palabras a la izquierda»): dos palabras a la misma hora no se pueden separar
_c5 = ("c", 28.1, 29.2, [("Y", 28.1), ("estoy", 28.1), ("tirando", 28.6), ("por", 28.9)]); _o5 = _oy4("Y estoy tirando por", 28.1, 28.25, 28.6, 28.9, 29.2); _w5 = [("Y", "c", 0), ("estoy", "c", 1), ("tirando", "c", 2), ("por", "c", 3)]
# presupuesto vertical, 11-12, 20:06 («partir … dejó 10 trozos»): un subtítulo desbocado encima de los demás metía sus trozos en el grupo
_c6 = [("a", 2.33, 4.9, [("a", 2.33), ("otro.", 2.45)]), ("b", 2.57, 3.6, [("estás", 2.57), ("trabajando", 2.9), ("ahí", 3.3)])]
_ed4 = _Ed4(*_c6); _ed4.t["r"] = dict(text="de 200", startTime=9.0, endTime=9.5, fontFamily="InstagramSans", textColor="#FFFFFFFF")
# 100 clientes podcast, 27,78: la palabra que Meta repite en la costura y la voz dice una vez no llega al plan
_P7 = [dict(id="a", tipo="sub", a=26.9, b=28.0, capa="v", src=["a"], tr={}, ws=[dict(t=w, o=w, cap="a", k=("a", j), ta=27 + j * .3, tb=27.2 + j * .3) for j, w in enumerate(("cada", "uno"))]),
       dict(id="b", tipo="sub", a=28.0, b=29.0, capa="v", src=["b"], tr={}, ws=[dict(t=w, o=w, cap="b", k=("b", j), ta=28 + j * .3, tb=28.2 + j * .3) for j, w in enumerate(("uno", "con", "su", "edad"))])]
#  (200 euros vertical, 5,30): «euros al mes» se quedó a letra 108 y la pasada decía «Edits deja lo calculado»
_E65 = dict(N="VIDEO · x · Llamada vertical", formato="vertical", caps=[], els=[]); _b65 = lambda s: dict(id="b", content="text", fontFamily="Montserrat-Bold", textColor="#FFFFFFFF", startTime=5.3, endTime=6.0, text="euros al mes", fontSize=s, transform={"x": .5, "y": .72, "scale": .85})
_P65 = [dict(id="b", tipo="bloque", a=5.3, b=6.0, tr={"x": .5, "y": .72, "scale": .85}, ws=[dict(t=w) for w in "euros al mes".split()])]
_t95 = {}
def _c95(op, **k):
    if op == "addText": _t95["t"] = k["text"]; return dict(id="t")
    if op == "setTextFont": raise RuntimeError("setTextFont: sin respuesta")
    if op == "delete": _t95.clear()
    return dict(startTime=43.67, endTime=44.4) if op == "getElement" else {}
ve("un texto a medio poner no se queda en el vídeo", _t95, {})
#  (podcast del bot, 32,90): con dos cortas seguidas delante del cambio de plano, lo de antes sale en un bloque y no cuelga ninguna
_h02 = [("Esa", 32.2), ("es", 32.47), ("la", 32.72), ("visión.", 32.88), ("Le", 33.63)]
_P02 = [dict(id="p", tipo="sub", a=32.2, b=33.63, capa="v", src=["c"], tr={"y": .5894}, ws=[dict(t=w, o=w, cap="c", k=("c", j), ta=h, ta0=h, tb=_h02[j + 1][1]) for j, (w, h) in enumerate(_h02[:-1])])]   # plantilla: no
_wt = lambda t, a, b, s=None, **k: dict(dict(t=t, o=t, cap="c", ta=a, tb=b, ta0=a if s is None else s, sale=s), **k)
_pt5 = lambda i, tipo, a, b, *ws: dict(id=i, tipo=tipo, a=a, b=b, ws=list(ws), capa="v", src=["c"], tr={"y": .59}, color="#FFFFFFFF", anim="none")
_et = lambda f="podcast", **k: dict(dict(formato=f, N="x · " + ("Podcast" if f == "podcast" else "Llamada vertical"), caps=[], els=[], pistas=[dict(id="v")], oidas=[], energia=[], _muros=[], salen=dict(a=[0])), **k)
_ver5 = lambda P: [(p["tipo"][0], " ".join(w["t"] for w in p["ws"]), round(p["a"], 2), round(p["b"], 2)) for p in sorted(P, key=lambda p: p["a"])]
_en5 = [dict(t0=30.15, db=[2, 0, -7, -17, -2, -5, -11, -21, -31, -39, -40, -41, -47, -31, 0, 5])]   # modelos podcast: «gasta», la pausa y «y antes»
_P = [_pt5("a", "bloque", 10.0, 10.5, _wt("más", 10.0, 10.2), _wt("gasta", 10.2, 10.5)), _pt5("b", "sub", 10.5, 11.3, _wt("y", 10.5, 10.6, 10.77), _wt("antes", 10.9, 11.3, 10.92))]
def _muro5(x, *P, **k): P = list(P); _SPc.partir_en_los_muros(_et(_muros=[x], **k), P); return _ver5(P)
def _rap5(f, *P): E = _et(f); P = list(P); [_SPc._bloques_de_racha(E, P, r) for r in reversed(_SPc.rapidas(E, P))]; return _ver5(P)
_h5 = [("tokens", 12.0, 12.3), ("ya", 12.3, 12.37), ("se", 12.37, 12.4), ("ha", 12.4, 12.47), ("ido", 12.47, 12.53), ("a", 12.53, 12.57), ("casa", 12.57, 13.0)]
_h5 = [("Tienes", 6.17, 6.4), ("a", 6.4, 6.44), ("alguien", 6.44, 6.7), ("que", 6.7, 6.8), ("te", 6.8, 6.86), ("hace", 6.86, 7.02), ("la", 7.02, 7.16), ("web", 7.16, 7.42), ("y", 7.42, 7.56), ("te", 7.56, 7.66), ("cobra", 7.66, 7.95)]
_P = [_pt5("a", "bloque", 49.83, 50.3, _wt("al", 49.83, 49.95), _wt("modelo", 49.95, 50.17)), _pt5("b", "sub", 50.3, 51.4, _wt("listo,", 50.33, 50.57, 50.28), _wt("Fable.", 50.95, 51.23, 50.92))]
_E5 = _et("vertical", oidas=[(10.0, 10.2, "¿Qué"), (10.6, 11.1, "objeciones"), (11.1, 11.5, "tienen?")], guion=None, oir=None); _P = [_pt5("a", "bloque", 10.0, 11.1, _wt("¿Qué", 10.0, 10.55), _wt("objeciones", 10.55, 11.1)), _pt5("b", "sub", 11.1, 11.6, _wt("tienen?\u2060", 11.1, 11.5, 11.1))]
_dos5 = lambda *o: len(_RPt.bloque_de_dos_frases(dict(N="x", caps=[], els=[dict(id="b", content="text", fontFamily="Montserrat-Bold", textColor="#FFFFFFFF", startTime=32.3, endTime=33.3, text="Y cuatro, todo")], _oido=list(o), _guion_txt="", _guion_raw="")))
_P = [_pt5("a", "bloque", 51.15, 51.5, _wt("por", 51.15, 51.29), _wt("ejemplo", 51.29, 51.5)), _pt5("b", "sub", 51.5, 52.2, _wt("Sonnet,", 51.51, 52.1, 51.01))]
_tk5 = lambda *p: dict(tokens=[dict(text=t, originalText=o) for t, o in p])
_vh5 = lambda a, b, i, c="video": dict(id=f"v{a}", trackId="v", content=c, startTime=a, endTime=b, sourceInPoint=i)
_mh5 = [dict(hook=1, frase="uno", **{"in": 4, "out": 7}), dict(hook=None, frase="cuerpo", **{"in": 15, "out": 25}), dict(negro=True, **{"in": 0, "out": 10}), dict(hook=2, frase="dos", **{"in": 35, "out": 37})]
_ca5 = [dict(desde=5.0, hasta=6.0, texto="uno"), dict(desde=8.0, hasta=9.0, texto="dos")]
_P = [_pt5("a", "sub", 88.2, 92.7, _wt("usa", 88.2, 90.0), _wt("IA,", 90.0, 90.55), _wt("¿por", 90.8, 91.0), _wt("qué", 91.0, 92.7))]
_P = [_pt5("a", "sub", 60.03, 61.0, _wt("nada,", 60.03, 60.2, 60.03), _wt("puedes", 60.45, 60.7, 60.23), _wt("saber", 60.7, 61.0, 60.7))]
_P = [_pt5("a", "sub", 5.0, 5.63, _wt("cliente,", 5.12, 5.57)), _pt5("b", "sub", 5.63, 7.0, _wt("¿Cuánto", 5.82, 6.12, 5.63), _wt("me", 6.12, 6.22, 6.1), _wt("cobras?", 6.22, 7.0, 6.2))]
_en6 = [dict(t0=11.0, db=[-10] * 16 + [-60] * 7 + [-10] * 9 + [-60] * 4 + [-10] * 20)]
_es5 = lambda *q: [dict(id=str(k), startTime=a, endTime=b, text=t) for k, (a, b, t) in enumerate(q)]
_en9 = [dict(t0=18.0, db=[-10] * 3 + [-60] * 2 + [-10] * 16)]; _ad9 = lambda m: [round(x[2], 2) for x in _RPt.adelantados(_es5((17.4, 18.13, "mi mercado,"), (18.13, 18.67, "Segundo,")), [(17.4, 17.6, "mi"), (17.6, 18.14, "mercado,"), (18.25, 18.7, "Segundo,")], _en9, m)]
_en8 = [dict(t0=63.0, db=[-10] * 21 + [-60] * 8 + [-10] * 12)]; _ad8 = lambda b: len(_RPt.adelantados(_es5((63.6, 63.87, "equipo"), (63.87, 64.83, "de empleados")), [(63.68, 63.92, "equipo"), (63.92, b, "de"), (64.46, 64.9, "empleados")], _en8))
_en7 = [dict(t0=23.0, db=[-10] * 29 + [-60] * 2 + [-10] * 20)]
_tr5 = lambda t, d=0.2: [x[1] for x in _ver5((lambda P: (_SPc._trocear(P, P[0]), P)[1])([_pt5("a", "bloque", 0.0, round(len(t.split()) * d, 2), *[_wt(w, round(k * d, 2), round((k + 1) * d, 2)) for k, w in enumerate(t.split())])]))]
_h5 = [("pagamos", 69.9, 70.2), ("casi", 70.2, 70.73), ("700", 70.73, 71.13), ("euros", 71.13, 71.23), ("al", 71.23, 71.3), ("mes", 71.3, 71.43), ("largo", 71.43, 71.83)]
_E5 = _et(oidas=[(56.33, 56.51, "y"), (56.51, 56.63, "la"), (56.63, 56.89, "fecha.")], guion=None, oir=None); _P = [dict(_pt5("a", "sub", 56.33, 56.5, _wt("y", 56.33, 56.51, 56.33)), tr={"y": .75}), dict(_pt5("b", "bloque", 56.5, 57.1, _wt("la", 56.51, 56.63), _wt("fecha", 56.63, 56.89)), tr={"y": .5})]
_oq5 = [(40.33, 40.47, "¿Y"), (40.47, 40.55, "cuál"), (40.55, 41.17, "necesita?")]; _E5 = _et(oidas=_oq5, guion=None, oir=None); _P = [_pt5("a", "sub", 40.33, 41.37, _wt("¿Y", 40.33, 40.47, 40.33), _wt("cuál", 40.47, 40.55, 40.49), _wt("necesita", 40.55, 41.17, 40.61))]
_vi5 = [(36.4, 36.533, "Code"), (36.533, 36.633, "y")]
_bl5 = lambda n: [dict(id="b", content="text", fontFamily="Montserrat-Bold", textColor="#FFFFFFFF", startTime=6.683333, endTime=round(6.683333 + n / 30, 6) - 0.000001)]
_bo5 = lambda esc, oye, gui: [(k, [x[2] for x in r]) for k, r in _RPt.palabras_de_borde([(w, "a") for w in esc.split()], [(k * .3, k * .3 + .3, w) for k, w in enumerate(oye.split())], gui)]
_eu5 = lambda esc, oye, gui, corte="": [(k, [x[2] for x in r]) for k, r in _RPt.palabras_de_borde([(p, n) for n, x in enumerate(esc) for p in _RPt.dichas(x)], [(k * .3, k * .3 + .3, w) for k, w in enumerate(oye.split())], gui, corte=corte)]
_cu5 = (["y te cobra 700,", "y una agencia te cobra 800", "al mes por eso"], "y te cobra 700€, y una agencia te cobra 800€ al mes por eso")
_pl9 = lambda *P: [dict(aliasId="B", startTime=a, endTime=b, sourceInPoint=i) for a, b, i in P]
def _resto9(si, *encima):   # el plano de la animación, el resto de 3 fotogramas que deja el corte (del segundo si del bruto) y el plano del que es parte
    L = [dict(trackId="T0", content="video", startTime=a, endTime=b, sourceInPoint=i, transform=dict(y=y)) for a, b, i, y in ((6.233, 13.167, 143.813, .75), (13.167, 13.267, si, .75), (13.267, 13.633, 151.647, .5))]
    W = dict(pistas=[dict(id="T0")], elementos=L + [dict(trackId="T1", content="video", startTime=a, endTime=b, transform=dict(y=.25)) for a, b in encima]); return [_RN9.del_de_al_lado(v, W) for v in _RN9.trocitos(W)]
_ds5 = [dict(id=i, startTime=a, endTime=b, text=t, tokens=[dict(text=w, originalText=w) for w in t.split()]) for i, a, b, t in (("a", 44.6, 45.13, "aplicación en"), ("b", 45.13, 45.5, "aplicación."))]
_P = [_pt5("a", "sub", 48.6, 49.27, _wt("así", 48.6, 48.8), _wt("sencillo", 48.8, 49.2)), _pt5("b", "sub", 49.34, 50.2, _wt("Le", 49.34, 49.6), _wt("pides", 49.6, 50.2))]
_oi = [(88.0, 88.2, "Si"), (88.2, 88.4, "tu"), (88.4, 88.9, "equipo"), (88.9, 89.1, "ya"), (89.1, 89.5, "usa"), (89.6, 90.3, "IA,"), (90.8, 90.95, "¿por"), (90.95, 91.1, "qué"), (91.1, 91.9, "sigue")]
_h5 = [("Comenta", 53.03, 53.5), ("advisor", 53.5, 53.87), ("y", 53.87, 54.27), ("te", 54.27, 54.37), ("enseño", 54.37, 54.61), ("a", 54.61, 54.69), ("activarlo.", 54.69, 55.2)]; _se5 = [53.03, 53.5, 54.17, 54.31, 54.65, 54.83, 54.86]
_P = [_pt5("a", "sub", 53.03, 55.2, *[_wt(t, a, b, s) for (t, a, b), s in zip(_h5, _se5)])]; _ep5 = _et("podcast")
# n-14 (25-12-2026, 100 clientes podcast 32,8 con la escucha 0,2 s antes que Edits): el que ya ha sonado entero se adelanta, pero no por delante del que va antes en el texto («Y | esto es» salía «esto | Y | es»)
_o14 = [(31.89, 32.49, "gusta?"), (32.51, 32.61, "Y"), (32.61, 32.73, "esto"), (32.73, 32.81, "es"), (32.81, 32.87, "lo"), (32.87, 33.4, "mejor")]
_e14 = _et(oidas=_o14, guion=None, oir=None, energia=[dict(t0=30.0, db=[-10] * 49 + [-60] * 3 + [-10] * 28)]); _P = [_pt5("a", "sub", 31.8, 32.67, _wt("gusta?", 31.89, 32.49, 31.8)), _pt5("b", "sub", 32.67, 32.8, _wt("Y", 32.67, 32.67, 32.67)), _pt5("c", "sub", 32.8, 33.67, _wt("esto", 32.8, 32.8, 32.8), _wt("es", 32.8, 32.81, 32.9), _wt("lo", 32.81, 32.87, 33.0), _wt("mejor", 32.87, 33.4, 33.1))]
def _mp4s(sale, dicho, pinta=lambda f, s: None, formato="vertical", alto=lambda s: 100, letritas="eller toad"):
    """Lo que imprime con lo que sale y lo que se dice: [(ini, fin, palabra)]. En mayúsculas, el doble de grande. `pinta`: lo que hay detrás de la letra. `alto`: a qué altura va el subtítulo que sale en ese segundo.
    `letritas`: lo que se lee en lo que no es un subtítulo. Se pinta de la mitad del vídeo para abajo, y solo se ve la franja que pida la comprobación."""
    _an = {w: 4 + 5 * k % 13 for k, w in enumerate(dict.fromkeys(w for *_, w in sale + dicho))}   # palabra -> cuántas barras, nunca casi las mismas que las de al lado
    def leer(_, franja, *__):
        for i in range(int(round(max(x[1] for x in sale + dicho) * 30)) + 3):
            f = np.full((480, 540, 3), 40, np.uint8); pinta(f, i / 30)
            for a, b, w in sale:
                if not a <= i / 30 + 1e-6 < b: continue
                e = 1 + w.isupper(); x = 270 - _an[w] * 6 * e + 2 * e; y = alto(a)
                for k in range(_an[w]): f[y - 1:y + 24 * e + 1, x + 12 * e * k - 1:x + 12 * e * k + 8 * e + 1] = 0
                for k in range(_an[w]): f[y:y + 24 * e, x + 12 * e * k:x + 12 * e * k + 8 * e] = 255
            yield f[:int((franja[1] - franja[0]) * 960)]
    def lee(vs):
        for v in vs: l = v["linea"]; v["texto"] = {((6 * k - 2) * (1 + w.isupper()), 12 + 12 * w.isupper()): w for w, k in _an.items()}.get((l["x1"] - l["x0"], l["y1"] - l["y0"]), "?" if l["y0"] < 85 else letritas[l["x0"] % 7:])
    era = _SF4.leer, _SF4.leer_textos, _SF4.oir, _ES4.oir, _SF4.shutil.which, _sy4.argv; b_ = _io4.StringIO(); txt = " ".join(w for *_, w in dicho)
    _SF4.leer, _SF4.leer_textos, _SF4.oir, _ES4.oir, _SF4.shutil.which, _sy4.argv = leer, lee, lambda v: dicho, lambda *a: {"texto": txt}, lambda x: x, ["x", __file__, "--formato", formato, "--json"]
    try:
        with _cl4.redirect_stdout(b_): _SF4.main()
    except SystemExit: pass
    finally: _SF4.leer, _SF4.leer_textos, _SF4.oir, _ES4.oir, _SF4.shutil.which, _sy4.argv = era
    return b_.getvalue()
def _mp4(*a, **k):
    """(los MAL: las palabras que da por perdidas; los avisos de que no ha podido leer)."""
    r = _js4.JSONDecoder().raw_decode(_mp4s(*a, **k).lstrip())[0]; return [x["texto"] for x in r["mal"]], [x[1] for x in r.get("sin_leer") or []]
_t4 = lambda frase: [(round(k * .3, 3), round(k * .3 + .3, 3), w) for k, w in enumerate(frase.split())]
_fr4 = _t4("no sabe qué hacer si es que tiene problema"); _sin4 = lambda *f: [x for x in _fr4 if x[2] not in f]
def _cuello(f, s):   # el pico de un cuello blanco que acaba a media letra, detrás del «si»
    if 1.2 <= s < 1.5: f[30:116, 240:330] = 250
def _tarjeta(f, s):   # la tarjeta blanca de un motion, en otra parte, con sus letras, que se mueven
    n = int(s * 30) % 3 * 10; f[180:320, 100:440] = 250; f[200:260, 200:340] = 0
    for k in range(6): f[220:236, 220 + 14 * k + n:226 + 14 * k + n] = 250
def _letritas(f, s):   # las de un motion que salen justo entonces (vertical de los 200 euros, 3,72)
    if 1.2 <= s + 1e-6 < 1.5:
        for k in range(8): f[200:211, 220 + 9 * k:226 + 9 * k] = 255
def _borron(*ab, y=90, fijo=0):   # algo escrito que no hay quien lea
    def pinta(f, s):
        if any(a <= s + 1e-6 < b for a, b in ab):
            for k in range(7): f[y + 3 * (k + int(s / (fijo or .3))) % 14:y + 40, 225 + 13 * k:231 + 13 * k] = 255
    return pinta
def _titulo(f, s):   # la palabra gigante del hook 1 del podcast
    if s + 1e-6 < 1.5:
        for k in range(9): f[60:110, 160 + 25 * k:171 + 25 * k] = 255
def _camisa(f, s): f[20:300, 60:480] = 250   # todo blanco detrás
_sal4 = lambda frase, *fuera: [x for k, x in enumerate(_t4(frase)) if k not in fuera]
_lin4 = [(0, 2.57, "todo al claude", 28, 42), (40.93, 41.5, "el que te hace la", 0, 16), (40.93, 41.5, "tarea", 24, 36), (41.6, 42.07, "perfecta", 10, 28)]; _oi4 = [(40.9 + .1 * k, 41 + .1 * k, w) for k, w in enumerate("el que te hace la tarea perfecta".split())]
def _titulo_ancho(f, s, camisa=False):   # de lado a lado, como «PAGO MÁS DE IA QUE DE ALQUILER», y si se pide, sobre una camisa blanca, con su contorno
    if camisa: _camisa(f, s)
    if s + 1e-6 < 1.5:
        for k in range(21): f[58:112, 7 + 25 * k:24 + 25 * k] = 0; f[60:110, 10 + 25 * k:21 + 25 * k] = 255
def _titulo2(f, s):   # el de los hooks 2 y 3, arriba
    if s + 1e-6 < 1.5:
        for k in range(12): f[10:30, 200 + 12 * k:208 + 12 * k] = 255
_barbilla = lambda s: 420 if s < 1.5 else 100   # con el centro a 0,95, lo más abajo que deja revisar_estilo
_tarde4 = [*_fr4[:4], (1.45, 1.7, "si"), (1.7, 1.9, "es"), *_fr4[6:]]
_vu4 = _t4("dile que le vuelva a escribir hoy"); _letras4 = lambda f, s: _letritas(f, s + .6)
def _apuntada(nota):
    """Las palabras del subtítulo después de que la pasada escriba lo que faltaba en el mp4."""
    P = [_pt5("a", "sub", 0, 2.4, *[_wt(w, .4 * k, .4 * k + .4) for k, w in enumerate("luego metes tarifa con precios reales".split())])]
    de = dict(bruto_de=lambda g: ("b.mov", 9.0), oyente=lambda b: None, tomas=lambda *a: [(0, 9, 0, 1)], oidas_sin_escribir=lambda *a: [], juzgar=lambda *a: [], dichas_de=lambda n: [dict(antes="metes", texto=nota, despues="tarifa", s=.7)])
    with _mk4.patch.multiple(_SBr4, **de): _SPc.texto_dicho(dict(N="x", oir="bruto", guion=__file__, els=[], pistas=[], oidas=[]), P)
    return [w["t"] for p in sorted(P, key=lambda p: p["a"]) for w in p["ws"]]

# 31-12-2026 (un bruto sin guion escrito): el gancho y el principio del cuerpo dichos sin parar entraban todos en el gancho, el cuerpo se quedaba vacío y el corte se paraba
import corta as _CO
_pl = lambda *q: [dict(bloque=b, frase=t) for b, t in q]
_tiron = _pl(("H1", "te enseño a pedirle cosas a la IA"), ("H1", "primero le cuentas quién eres"), ("H1", "y después le dices qué quieres")); _vac = ["C: está vacío", "otra"]
_gui = "Hook 1: Te enseño a pedirle cosas a la IA.\nPrimero le cuentas quién eres.\nY después le dices qué quieres."
ve("gancho y cuerpo dichos del tirón: el corte sigue", (_CO.del_tiron(_tiron, _vac, _gui), [x["bloque"] for x in _tiron]), (["otra"], ["H1", "C", "C"]))
_solo = _pl(("H1", "te enseño a pedirle cosas a la IA"), ("H1", "te va a cambiar la vida"))
ve("pero si el cuerpo no está grabado, se sigue avisando", (_CO.del_tiron(_solo, _vac, _gui), [x["bloque"] for x in _solo]), (_vac, ["H1", "H1"]))
_bien = _pl(("H1", "te enseño a pedirle cosas a la IA"), ("C", "primero le cuentas quién eres"))
ve("un corte con su cuerpo no se toca", (_CO.del_tiron(_bien, [], _gui), [x["bloque"] for x in _bien]), ([], ["H1", "C"]))
_dos = _pl(("H1", "uno"), ("H2", "dos"))
ve("con varios ganchos tampoco", (_CO.del_tiron(_dos, _vac, _gui), [x["bloque"] for x in _dos]), (_vac, ["H1", "H2"]))
_w = lambda t: [dict(t=k * .3, f=k * .3 + .3, p=x) for k, x in enumerate(t.split())]; _lee = lambda W: " ".join(x["p"] for x in W)
_a = _w("Así puedes usar la idea en tu negocio."); _CO.como_el_guion(_a, "Hook 1: Así puedes usar la IA en tu negocio.")
ve("las siglas, como en el guion: «idea» era «IA»", _lee(_a), "Así puedes usar la IA en tu negocio.")
_b = _w("Claudio tiene veinte modelos para el cliente."); _q = _CO.como_el_guion(_b, "Claude tiene treinta modelos para los clientes.", "Claude, WhatsApp")
ve("el nombre de la pista sí, y lo que la persona dice distinto se queda como suena", _lee(_b), "Claude tiene veinte modelos para el cliente.")
_c = _w("Le pregunté al chico y se lo llevé"); ve("un cambio de una palabra corriente solo se avisa", (len(_CO.como_el_guion(_c, "Le pregunto al chico y se lo llevo")), _lee(_c)), (2, "Le pregunté al chico y se lo llevé"))

print(f"{HECHOS[0]} casos del corte, todos bien")
