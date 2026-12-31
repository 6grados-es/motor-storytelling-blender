"""Qué tramos de voz entran en el vídeo y en qué orden (motor de cero, 17-12-2026).

La onda (onda.py) ya ha partido el bruto de silencio a silencio. Aquí cada tramo se oye SUELTO y un agente, con el guion escrito delante,
dice cuáles entran. El agente elige números de tramo: nunca da un segundo, así que no puede cortar una palabra ni meter un silencio.

Por qué un agente y no casar palabras: lo grabado se parece poco al guion. el editor rehace frases enteras al grabar («no tienen 25 para que
un cirujano le revise el resfriado») y mete cosas que no estaban; la toma que más se parece a lo escrito suele ser la abandonada.

    Lo llama corta.py (./maqueta corta).
"""
import hashlib, itertools, json, os, re, sys
from difflib import SequenceMatcher

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arranques, onda, plantilla as PL, preguntas

HOOKS = [1]   # cuántos arranques lleva el guion: lo pone elegir()

MOTOR = "local-v3"      # 17-12-2026: turbo se come los «¿vale?» sueltos de los bordes y oye peor («a estos» por «haz estos»); v3 los oye
PROMPT = """Eres el editor de un vídeo corto. Una persona ha grabado un vídeo hablando a cámara, con un guion delante. Cuando se
equivoca, se para y vuelve a decirlo. El bruto ya está partido en tramos, de silencio a silencio. Di qué tramos entran y en qué orden.

Reglas, por orden de importancia:
1. Gana SIEMPRE la última vez que dijo algo entero, aunque una anterior se parezca más al guion. Si empezó una frase, la dejó a medias y
   la volvió a empezar, entra solo la última vuelta completa. Una frase puede ocupar varios tramos seguidos: entran todos.
2. Una frase que repitió porque se equivocó entra una sola vez, aunque la segunda vuelta use otras palabras. Pero insistir en una idea con
   algo nuevo (un ejemplo, un nombre, un dato) no es repetir: entra. Ante la duda, entra. Quitar de más es peor que quitar de menos.
3. El guion marca las partes y el orden. No hace falta que las palabras sean las mismas: al grabar cambia frases enteras.
4. Si entre dos partes del guion dice algo que no estaba escrito pero cuenta algo del vídeo, entra.
5. Fuera: muletillas sueltas (eh, vale, a ver), también el «¿vale?» que cierra una frase aunque el guion lo lleve escrito, hablar con quien graba, pruebas, y lo que es de OTRO vídeo grabado en el mismo bruto.
6. Los hooks son frases aparte, normalmente al principio y grabadas varias veces. Cada uno, su última vuelta completa. Si el cuerpo
   continúa la frase del hook, no la repitas.{de_mas}
7. Si dentro de un tramo que entra hay algo dicho de corrido que sobra, y está al PRINCIPIO o al FINAL del tramo, apúntalo en «recortes»:
   solo una muletilla (¿vale?, eh, o sea, mira) o un arranque en falso que luego vuelve a decir («le preguntó… le volví a preguntar»).
   Nunca una explicación, un nombre, una cifra ni el remate, y nunca las palabras que unen con el tramo de al lado. En un hook, nada.
8. Si de una parte no hay ninguna toma entera, pon la mejor que haya y apúntala en «dudas». Nunca dejes un hook vacío si hay algo.

El texto de cada tramo lo ha sacado una máquina oyéndolo suelto: puede tener palabras mal oídas («Fabel» es Fable), y en un tramo muy
corto puede ser inventado («Gracias.»). Encima de cada grupo de tramos seguidos va lo que se oye al escucharlos juntos: ahí las palabras
sueltas se entienden mejor, pero si repite algo puede haberse comido una de las dos veces. Donde pone «(no se oye
ninguna palabra)» es un ruido o una respiración: fuera. Los demás llevan voz de verdad: si uno corto queda en medio de una frase que entra («Pero si», «los», «hará»), es parte de ella y entra también.

GUION ESCRITO:
{guion}

TRAMOS (número, segundo en que empieza, lo que dura, silencio hasta el siguiente, lo que se oye):
{tramos}
{quejas}
Devuelve SOLO un JSON:
{{"hooks": {{{claves}}}, "cuerpo": [números en el orden del vídeo],
 "recortes": [{{"tramo": número, "quita": "las palabras tal como se oyen en ese tramo", "lado": "principio o final", "por": "muletilla o arranque en falso"}}],
 "dudas": [{{"tramo": número, "por": "…"}}], "faltan": ["parte del guion que no está grabada"]{campo}}}
"""
# 24-12-2026: solo el agente sabe que un hook grabado no está en el guion; si lo dejaba fuera a la primera, nadie lo decía. Aparte, para
# que la huella de lo que ya se eligió sin esta frase siga valiendo (elegir). Con menos de tres escritos no se le dice: el grabado de más entra en el sitio que queda libre
DE_MAS = ("""
   Un hook que se grabó y no está en el guion no entra en ningún sitio, tampoco en el de uno que se le parezca: apunta su última vuelta en «de_mas».""",
          ', "de_mas": [tramos de la última vuelta de un hook que se grabó y no está en el guion]')


norma = arranques.norma




OIR_AIRE = 0.2   # s de audio de verdad que se oyen a cada lado de un tramo


def para_oir(T, i, dura):
    """Lo que se OYE de un tramo (PURA): el corte no cambia. Con los 0,03 s del corte la escucha pierde la primera palabra: «Cada vino en…»
    salía «win», «Era el Excel», «¡Gracias!», y «Casi acusamos…», sin «Casi» (22-12-2026). Con 0,2 s de su propio silencio no la pierde;
    nunca llega a la voz de al lado."""
    a, b = onda.bordes(T, i, dura)
    izq = T[i - 1][1] + 0.03 if i else 0.0; der = T[i + 1][0] - 0.03 if i + 1 < len(T) else dura
    return round(min(a, max(T[i][0] - OIR_AIRE, izq)), 3), round(max(b, min(T[i][1] + OIR_AIRE, der)), 3)


def solo(T, i, j=None):
    """¿Es un trozo corto y lejos del siguiente (el tramo `j`, o el de detrás)? Más corto que arranques.PAUSA y más silencio que ella: ahí se
    queda un arranque abandonado, y ahí el oído falla por falta de frase (PURA)."""
    j = i + 1 if j is None else j
    return T[i][1] - T[i][0] < arranques.PAUSA and (j >= len(T) or T[j][0] - T[i][1] > arranques.PAUSA)


def casa(t, F):
    """Cuánto de lo oído está seguido, letra a letra, en una frase del guion: «Che GPT es un…» casa con «Chat GPT es un…» (PURA)."""
    a = "".join(norma(t))
    return max((SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size for b in map("".join, F)), default=0) / max(1, len(a))


def lo_dice(t, F):
    """¿Lleva lo oído dos palabras seguidas de una frase del guion, y con peso? Letra a letra no prueba nada en lo corto: «No.» está en «que no pueda» y
    «Siguiente.» casi en «consiguiera» (PURA)."""
    w = norma(t); return any(arranques.con_peso(p) and any(arranques.en_guion(p, f) for f in F) for p in zip(w, w[1:]))


COLA, FINAL = 0.25, 1.15   # s de voz detrás de la última palabra oída que piden oír suelto el final, y cuánto final se oye


def con_cola(t, final):
    """Lo oído en un tramo y, detrás, lo que dejó a medias (PURA). Al oír la frase entera la escucha se calla el final cortado: «Compártelo con quien creas» y sonaba
    «…creas que le», y ni el agente ni nadie lo veía (el autor, llamada t1-009, las tres pantallas; 24-12-2026). Vale si suelto se oyen su
    última palabra y dos o más detrás."""
    w, z = norma(t), norma(final); k = max((k for k in range(len(z)) if w and z[k] == w[-1]), default=len(z))
    return t if len(z) - k < 3 else f"{t.rstrip(' .…')} {' '.join(z[k + 1:])}…"


CORTA = 0.4   # s: una palabra de tres letras o menos no dura tanto (2 de cada 100 en los brutos de los tres)


def oidos(bruto, T, dura, F, log=print, e=None, tapa=None):
    """Lo que se oye en cada tramo. Un trozo corto y solo que no casa con el guion (sus frases, `F`) se oye también justo, con el aire del corte, y
    vale lo que más casa: con 0,2 s «ChatGPT es un lameculos» salía «ya que pideis un lameculos» y el agente lo daba por media frase. Tiene
    que decir algo del guion (lo_dice): en un ruido la máquina se inventa «Gracias.» o «No.», y con un «No.» detrás el agente quitaba la frase buena
    de delante (el autor, 24-12-2026: «le conecto mi cuenta de ads», «…» y un golpe). En `tapa` apunta los parones de la voz que caen dentro de una palabra corta
    que dura demasiado (CORTA): ahí la escucha escribe una vez lo que suena dos. 25-12-2026: «funciona, si… si el humano» (el autor, un «el» de 0,5 s) y «Lo normal en
    una gestoría es tener una per… Lo normal de una gestoría es tener a…» (el editor, partida de av, una «a» de 1,88 s)."""
    import escucha
    out = []
    for i in range(len(T)):
        r = escucha.oir(bruto, *para_oir(T, i, dura), MOTOR); t, ws, (a, b) = r["texto"], r.get("palabras"), T[i]
        if ws and b - ws[-1][2] >= COLA: t = con_cola(t, escucha.oir(bruto, round(max(a, b - FINAL), 3), round(b, 3), MOTOR)["texto"])
        if F and solo(T, i) and casa(t, F) < 0.9 and lo_dice(j := escucha.oir(bruto, *onda.bordes(T, i, dura), MOTOR)["texto"], F) and casa(j, F) > max(0.6, casa(t, F)): t = j
        if tapa is not None: tapa += [h for x, u, v in ws or [] if v - u >= CORTA and (p := "".join(norma(x))).isalpha() and len(p) <= 3 for h, _ in onda.vueltas(e, max(a, u), min(b, v))]
        out.append(t)
        if log and i % 20 == 19: log(f"oídos {i + 1} de {len(T)}", flush=True)
    return out


def partir_colas(e, T, txt, dura, oir):
    """(T, txt) con lo que se dejó a medias detrás de una frase (con_cola) en su propio tramo: «Compártelo con quien creas.» y «que le…». En uno solo, el agente
    veía que se cortaba y aun así lo dejaba, por ser la toma más entera (el autor con su agente de verdad, 24-12-2026). Si no hay un sitio limpio, va junto."""
    T2, X2 = [], []
    for i, ((a, b), x) in enumerate(zip(T, txt)):
        t = oir(*para_oir(T, i, dura)) if x.endswith("…") else x; w, z = norma(x), norma(t)
        c = recortar("", e, (a, b), x, " ".join(w[len(z):]), "final", oir) if len(w) > len(z) and w[:len(z)] == z else None
        T2 += [c, (c[1], b)] if c else [(a, b)]; X2 += [t, " ".join(w[len(z):]) + "…"] if c else [x]
    return T2, X2


def escondidos(e, T, txt, oir):
    """(T, txt) con los tramos partidos donde suena una palabra suelta que la escucha se salta al oírlos enteros (el «¿vale?» de en medio de
    una frase, que el editor quitó a mano en la vertical de la razón). Así el agente la ve como un tramo más y decide. Lo demás no se toca."""
    T2, X2 = [], []
    for (a, b), t in zip(T, txt):
        cortes = sorted({z for x, y in onda.islas(e, a, b) if (h := norma(oir(x, y))) and parecido(h, norma(t)) < 0.5 for z in (x, y)} | {a, b})
        if len(cortes) == 2: T2.append((a, b)); X2.append(t); continue
        for x, y in zip(cortes, cortes[1:]): T2.append((x, y)); X2.append(oir(x, y))
    return T2, X2


def partir_dobles(e, T, txt, guion, oir, tapa=()):
    """(T, txt) con los tramos partidos donde repiten de corrido lo que acaban de decir (el autor, 24-12-2026: «…guárdalo y compártelo. Y comparte este vídeo…» en un
    solo tramo). Un recorte solo quita del principio o del final: así el agente lo ve en dos y se le pregunta (en_union). Se busca en lo oído y, como la
    escucha se come lo repetido, también oyendo a los dos lados de cada parón (arranques.tapado) y de los de `tapa` (oidos). Lo que quita solo el código
    (falso_arranque) no se parte, y si no hay un sitio limpio, se queda entero."""
    G, T2, X2, cola = norma(guion), [], [], list(zip(T, txt))
    while cola:
        (a, b), x = cola.pop(0); w = norma(x); t = None; p = next((p for p in range(1, len(w)) if arranques.doble(w[:p], w[p:], G)), 0); H = sorted({*onda.hondos(e, a, b), *(h for h in tapa if a < h < b)}) if w else []
        desde = (falso_arranque(e, (a, b), x, oir, tapa) if p or H else None) or a
        if p and (c := recortar("", e, (a, b), x, " ".join(w[p:]), "final", oir)) and c[1] - desde >= onda.VOZ_MIN: t, izq = c[1], oir(*c)
        for h in H if t is None else ():
            if h - desde >= onda.VOZ_MIN and (n := arranques.tapado(w, norma(oir(desde, h)), norma(oir(h, b)), G)): t, izq = h, " ".join(oir(desde, h).split()[:n]); break
        if t is None: T2.append((a, b)); X2.append(x)
        else: T2.append((a, t)); X2.append(izq); cola.insert(0, ((t, b), oir(t, b)))
    return T2, X2


def grupos(T, hueco=0.6, largo=25.0):
    """[(primero, último)]: tramos dichos de seguido, para oírlos también juntos. Una o dos palabras sueltas se oyen mal («Pero si» →
    «Pidu») y con su frase se entienden (PURA)."""
    out = []
    for i, (a, b) in enumerate(T):
        if out and a - T[i - 1][1] <= hueco and b - T[out[-1][0]][0] <= largo: out[-1][1] = i
        else: out.append([i, i])
    return [tuple(g) for g in out if g[1] > g[0]]


def oidos_juntos(bruto, T, dura):
    import escucha
    return {(i, j): escucha.oir(bruto, onda.bordes(T, i, dura)[0], onda.bordes(T, j, dura)[1], MOTOR)["texto"] for i, j in grupos(T)}


def en_su_sitio(J, A, B):
    """Las palabras de lo oído de seguido (`J`) que suenan entre lo de antes (`A`) y lo de después (`B`), y no son de ninguno mal oído (PURA)."""
    p = [(m.a + k, m.b + k) for m in SequenceMatcher(None, J, A + B, autojunk=False).get_matching_blocks() for k in range(m.size)]
    a = max((x for x in p if x[1] < len(A)), default=(-1, -1)); b = min((x for x in p if x[1] >= len(A)), default=(len(J), len(A) + len(B)))
    return J[a[0] + len(A) - a[1]:max(0, b[0] + len(A) - b[1])]


def con_su_frase(txt, juntos):
    """`txt`, con lo que suena de seguido en el sitio de cada tramo del que suelto no se oye ninguna palabra (PURA): una «y» entre dos trozos de la frase
    es voz. Los que sigan sin ninguna son un ruido o una respiración y no entran nunca en el corte: ni se le ofrecen al agente (lista) ni valen si los
    elige (sin_mudos). el autor, 17-12-2026: «una toma sin voz no puede entrar nunca en el corte»."""
    out = list(txt)
    for (p, q), j in (juntos or {}).items():
        for i in range(p, q + 1):
            if not norma(out[i]): out[i] = " ".join(en_su_sitio(norma(j), norma(" ".join(out[p:i])), norma(" ".join(out[i + 1:q + 1]))))
    return out


def no_suena(txt, juntos, guion):
    """Los tramos de una o dos palabras que el guion no dice y que no suenan al oírlos con su frase (PURA): el «Gracias.» que la máquina se inventa en
    un ruido, o un arranque a medias («Sé por…»). 24-12-2026: de 47 así en 45 cortes, ninguno era de la frase."""
    G = norma(guion); dice = lambda x: norma(" ".join(x))
    return {i for (p, q), j in (juntos or {}).items() for i in range(p, q + 1) if 0 < len(w := norma(txt[i])) <= 2 and not arranques.en_guion(w, G) and not en_su_sitio(norma(j), dice(txt[p:i]), dice(txt[i + 1:q + 1]))}


NADA = "(no se oye ninguna palabra)"


def corto(t, n=40):
    """Sin los bucles de la máquina («IA, IA, IA, …») (PURA)."""
    p = t.split()
    if not norma(t): return NADA
    return t if len(p) <= n or len(set(p)) > len(p) / 4 else " ".join(p[:4]) + " … (no se entiende)"


def lista(T, txt, juntos=None):
    V = [i for i in range(len(T)) if norma(txt[i])]; g = [([i for i in V if p <= i <= q], t) for (p, q), t in (juntos or {}).items()]
    out, j0 = [], {v[0]: (v[-1], t) for v, t in g if len(v) > 1}
    for i, sig in zip(V, [*V[1:], None]):
        a, b = T[i]
        if i in j0: out.append(f"-- del {i} al {j0[i][0]}, oídos de seguido: «{corto(j0[i][1], 120)}»")
        out.append(f"{i}\t{a:.1f}\t{b - a:.1f}s\t{(T[sig][0] - b if sig is not None else 9):.1f}s\t{corto(txt[i])}")
    return "\n".join(out)














def bloques(d):
    return [(f"H{n}", [int(x) for x in (d.get("hooks") or {}).get(str(n)) or []]) for n in sorted(set(range(1, HOOKS[0] + 1)) | {int(k) for k, v in (d.get("hooks") or {}).items() if str(k).isdigit() and v})] + [("C", [int(x) for x in d.get("cuerpo") or []])]


def sin_mudos(d, txt):
    """Fuera de lo elegido los tramos en los que no se oye ninguna palabra (con_su_frase). Cambia `d` y los apunta en «mudos»."""
    m = {i for _, ids in bloques(d) for i in ids if 0 <= i < len(txt) and not norma(txt[i])}
    if m: d.update(hooks={k: [i for i in v or [] if int(i) not in m] for k, v in d["hooks"].items()} if d.get("hooks") else {}, cuerpo=[i for i in d.get("cuerpo") or [] if int(i) not in m], mudos=sorted(m))
    return d


def parecido(a, b):
    """Cuánto de `a` (palabras) está, en orden, dentro de `b` (PURA)."""
    return sum(m.size for m in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / len(a) if a else 0.0


SEGUIDO = "seguido: ¿no es parte de la frase?"
SUELTO = ("lee la frase entera, con lo que va antes y después, sin eso. Si se entiende igual y acaba bien, sobra y sale. Si se queda sin acabar, sin "
          "verbo o pierde un dato, es parte de la frase y se queda")


UNION = "si es la misma palabra dicha dos veces, quítala del final del primero con un recorte; si la frase la lleva dos veces, déjalo"
FALTA = "¿no falta esa frase en el vídeo? Si la dice otro tramo elegido con otras palabras, déjalo"
CARRERILLA = "si solo coge carrerilla para hablar, quítalo con un recorte al principio; si dice algo (un orden, un dato, quién lo dice), se queda"
ARRANQUE = "si la empieza, se para y la vuelve a decir, sobra lo primero (el tramo, o un recorte al principio); si la frase lo lleva así, déjalo"
RESPUESTA = ("el cuerpo va igual detrás de cada hook, y quien lo ve no ha oído ninguna pregunta. O se queda entero o sale entero: quitarle solo el «sí» no vale, "
             "sigue contestando. Si contesta a alguien (un sí, un no, algo que le han preguntado) o solo enlaza con un hook, es de antes de empezar y sale, aunque "
             "opine o cuente algo suyo; si presenta el tema, se queda")
OTRA_VEZ = "léelo sin eso. Si dice lo mismo, es que la ha vuelto a empezar: quítalo con un recorte al principio. Solo si lo repite para dar fuerza («nunca, nunca»), déjalo"
OTRO_HOOK = ("¿Es el mismo hook dicho de otra manera, o son dos? Si es el mismo, déjalo. Si dicen cosas distintas, se grabó un hook que no está en el guion: en ese "
             "sitio va el escrito, y el otro no entra en ningún sitio. Mira también si el cuerpo empieza con otro así: el cuerpo empieza en lo primero que diga del guion")
PREGUNTAS = (SEGUIDO, SUELTO, UNION, FALTA, CARRERILLA, ARRANQUE, OTRA_VEZ, RESPUESTA, OTRO_HOOK)   # lo que el agente contesta: contestado, ni se repite ni va a la nota


def dice(p, G):
    """Cuántas veces dice el guion (palabras) `p` seguido, aunque el oído cambie una letra («sonet» por «sonnet») (PURA)."""
    return sum(all(map(arranques.igual, p, G[k:])) for k in range(len(G) - len(p) + 1))


def las_dos(w, z, c, G):
    """¿Dice el guion las dos frases, `w` y `z`, que abren con las mismas `c` palabras (PURA)? Abre así en otro sitio que no es el de `z` y sigue como `w`, o dos
    veces seguidas. Que lleve esas palabras en dos sitios cualesquiera no prueba nada: «y te… | y te la hace perfecta» entraba sin preguntar (25-12-2026)."""
    K = [k for k in range(len(G)) if dice(w[:c], G[k:k + c])]; suyo = max(K, key=lambda k: parecido(z, G[k:k + len(z) + 2]), default=0)
    return any(k != suyo and len(w) > c and dice(w[:c + 1], G[k:k + c + 1]) or any(0 < q - k <= len(w) for q in K) for k in K)


def frases(guion, nom=None):
    """Las frases del guion (palabras): todas o las de un bloque, «H1» o «C» (PURA)."""
    H = [(re.match(r"Hook (\d+):", x), x) for x in (guion or "").splitlines()]
    return [f for m, x in H if nom in (None, f"H{m.group(1)}" if m else "C") for y in re.split(r"[.?!…]", x[m.end() if m else 0:]) if (f := norma(y))]


def lleva(a, b, guion, nom=None):
    """Cuántas veces dice el guion (todo o un bloque), sin pisarse, lo que tienen en común dos tramos, aunque al grabar cambie alguna palabra (PURA): la frase que
    comparten tres hooks, «así que metes la pieza tres… la pieza cuatro». Lo que el guion lleva dos veces a propósito no es una toma repetida (24-12-2026: 16
    avisos falsos al editor). Por lo común y no por el tramo entero: «viendo los WhatsApp, los Gmail y las mil notificaciones…» va escrito «mirando el WhatsApp…»."""
    p = [w for m in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() for w in a[m.a:m.a + m.size]]; G = [w for f in frases(guion, nom) for w in f]; n = k = 0
    while p and k < len(G):
        if parecido(p, G[k:k + len(p) + 2]) >= 0.7: n += 1; k += len(p)
        else: k += 1
    return n


def otra_toma(w, z):
    """¿Vuelve a decir `z` lo de `w`, palabra arriba o abajo? Por letras: el oído escribe distinto lo mismo («Pero se te olvida lo más bonito», «Pero si te
    olvidas lo más bonito»). 24-12-2026: de 817 parejas seguidas en cortes buenos, ninguna llega (PURA)."""
    return len(w) > 3 and any(parecido(" ".join(w), " ".join(z[k:k + len(w) + 2])) >= 0.8 for k in range(max(1, len(z) - 2)))


def otra_vez(nom, ids, txt, guion):
    """[(tramo, siguiente o None, palabras)] de lo que se empieza y se vuelve a empezar (PURA): dos tramos seguidos que abren con las mismas dos palabras
    o más, o con la misma si es larga, y eso es buena parte del primero («Y ya está, así es… | Y ya está, así de sencillo»; «Y otro pues, qué mala
    idea, ¿a quién se le ocurre?» y «Y otro, ¿quién pagaría?» son dos cosas); dos que dicen casi lo mismo (otra_toma); en el cuerpo, un tramo que vuelve
    a su primera palabra antes de la quinta («Gemini, pues Gemini curiosamente…») y, en cualquier sitio, el que más allá vuelve a sus tres primeras («Y tú
    le dices, ahora después te lo... Y tú le dices, sí, sí…»). arranques.entre y falso_arranque solo quitan lo que no tiene duda; esto se pregunta, si el
    guion no lo lleva así."""
    G, W, F, out = norma(guion), {i: norma(txt[i]) for i in ids}, frases(guion), []; juntas = lambda w, z: next((k for k, (x, y) in enumerate(zip(w, z)) if not arranques.igual(x, y)), min(len(w), len(z)))
    misma = lambda w, z: sum(len(f) > 3 and min(parecido(f, w), parecido(f, z)) >= 0.7 for f in F) == 1   # los dos llevan la misma frase del guion, que la dice una vez (24-12-2026)
    seguido = lambda w: any(all(otra_toma(w, x) or len(x) > 2 and parecido(" ".join(x), " ".join(w)) >= 0.8 for x in par) for par in zip(F, F[1:]))   # el guion lo dice dos veces seguidas (24-12-2026)
    for i, j in zip(ids, [*ids[1:], None]):
        w, z = W[i], W.get(j) or []; c = juntas(w, z)
        if (c > 1 or c and len(w[0]) >= 6) and len(w) <= 4 * c and not las_dos(w, z, c, G) or (otra_toma(w, z) or misma(w, z)) and not seguido(w): out.append((i, j, " ".join(w[:c])))
        m = next((m for m in range(1, min(4, len(w))) if w[m] == w[0] and len(w[0]) >= 4 or m > 1 and len(w) > 2 and w[m:m + 2] == w[:2]), 0)
        if not m or nom != "C": m = next((m for m in range(4, len(w)) if (c := juntas(w, w[m:])) > 2 and arranques.con_peso(w[:c])), 0)
        if m and not dice(w[:m + 1], G): out.append((i, None, " ".join(w[:m])))
    return out


def a_medias(ids, txt, guion, T=None):
    """[(tramo, el de en medio o None, el que lo vuelve a decir)] del arranque que se deja, una frase corta y la vuelta buena: «Y el nivel… | Como casi todos. |
    El nivel 3 es…» (el editor, t1-447, 24-12-2026), o la vuelta buena tras una pausa larga (PURA). El segundo empieza con lo último del primero, que es eso y poco
    más, y el guion no lleva el primero así. sin_arranques solo quita lo pegado; aquí la frase de en medio puede ser la razón de repetirlo: se pregunta."""
    G, out = norma(guion), []; lejos = [(i, None, j) for i, j in zip(ids, ids[1:]) if T and T[j][0] - T[i][1] > arranques.PAUSA]
    for i, k, j in [*zip(ids, ids[1:], ids[2:]), *lejos]:
        A, B = norma(txt[i]), norma(txt[j]); m = len(A) if otra_toma(A, B) else arranques.cola(A, B, []) or int(bool(A and B) and arranques.con_peso(A[-1:]) and arranques.igual(A[-1], B[0]))
        if m and len(A) <= 4 * m and (k is None or len(norma(txt[k])) <= arranques.LARGO) and dice(A, G) < 1 + (m == len(A)): out.append((i, k, j))
    return out


def en_union(ids, txt, guion, T=None):
    """[(tramo, siguiente, palabras)] de la palabra con que acaba un tramo y empieza el siguiente («y lo | lo analizará»), o de varias si va de corrido
    («y compártelo | y comparte este vídeo», 24-12-2026; con una pausa en medio las quita sin_arranques), si el guion no lo lleva dos veces seguidas («y no, no
    tienes») (PURA)."""
    G = norma(guion); out = []
    for i, j in zip(ids, ids[1:]):
        A, B = norma(txt[i]), norma(txt[j]); m = T and T[i][1] == T[j][0] and (arranques.doble(A, B, G) or arranques.cola(A, B, G)) or int(bool(A) and A[-1:] == B[:1] and not arranques.en_guion(A[-1:] * 2, G))
        if m: out.append((i, j, " ".join(A[-m:])))
    return out


def del_guion_fuera(usados, txt, guion, n=4):
    """[(tramo, frase)] de lo que se queda fuera diciendo `n` o más palabras seguidas del guion que ningún tramo elegido dice (PURA). Es la
    línea grabada que el corte pierde: «Lo entrenan personas que puntúan su respuesta» fuera y dentro solo «y el sí puntúa más»."""
    G = norma(guion); W = [norma(t) for t in txt]; D = [w for i in sorted(usados) if 0 <= i < len(W) for w in W[i]]; out = []
    for j, w in enumerate(W):
        if j in usados or len(w) < n: continue
        m = SequenceMatcher(None, w, G, autojunk=False).find_longest_match(0, len(w), 0, len(G))
        if m.size < n: continue
        f = w[m.a:m.a + m.size]
        dicho = sum(b.size for b in SequenceMatcher(None, f, D, autojunk=False).get_matching_blocks() if b.size >= 2) / len(f)
        if dicho < 0.5: out.append((j, " ".join(f)))   # la mitad, en trozos de dos palabras o más: «entre eran personas que puntuaban su respuesta» la dice
    # una frase de menos de `n` palabras («Como casi todos.») no llega a esa cuenta: se busca entera, y su última toma
    for f in frases(guion):
        if (1 < len(f) < n or len(f) == 1 and len(f[0]) > 4) and not arranques.en_guion(f, D):
            out += [(j, " ".join(f)) for j, w in enumerate(W) if j not in usados and arranques.en_guion(f, w)][-1:]
    return out


def sueltas(ids, txt, guion):
    """[(tramo, palabras, lado)] de lo que suena en una o dos palabras sueltas y el guion no dice ahí, sea el tramo entero, su final tras
    una pausa («…estos tres cambios, ¿vale?») o su principio («Vale, mira, pásame…») (PURA). No hay lista de muletillas: lo que cuenta es que el
    guion no las lleva en ese sitio. Una pregunta de una o dos palabras se pregunta siempre: el editor quitó a mano dos «¿vale?» que el guion sí llevaba."""
    G = norma(guion); g = " " + " ".join(G) + " "; out = []
    def esta(p): return len(p) > 1 and " " + " ".join(p) + " " in g
    def pregunta(t): return bool(re.fullmatch(r"¿[^¿?]+\?", t.strip()))
    for k, i in enumerate(ids):
        w = norma(txt[i]); ant = norma(txt[ids[k - 1]])[-1:] if k else []; sig = norma(txt[ids[k + 1]])[:1] if k + 1 < len(ids) else []
        if 0 < len(w) <= 2:
            if pregunta(txt[i]) or not (esta(ant + w) or esta(w + sig)): out.append((i, txt[i], "entero"))
            continue
        m = re.search(r"[,.;:?!]\s+(\S+(?:\s+\S+)?)$", txt[i].strip()); c = norma(m.group(1)) if m else []
        if c and len(w) > len(c) and (pregunta(m.group(1)) or not (esta(w[-len(c) - 1:]) or esta(c + sig))): out.append((i, m.group(1), "final"))
        m = re.match(r"\W*(\S+(?:\s+\S+)?)[,.;:?!…]+\s", txt[i].strip()); c = norma(m.group(1)) if m else []   # «1. Nada de halagos» cuenta, no coge carrerilla
        if c and len(w) > len(c) and not c[0].isdigit() and w[0] not in w[1:4] and not (len(c) > 1 and dice(c, G) or dice(w[:len(c) + 1], G) or ant and dice(ant + c, G)): out.append((i, m.group(1), "principio"))
    return out


def otro_gancho(d, txt, guion):
    """[(bloque, el tramo que dice el hook escrito y se queda fuera, los que van en su sitio)] (PURA). Con más hooks grabados que escritos, uno acaba en el
    sitio de otro y otro al principio del cuerpo (el editor, 100 clientes, 21-12-2026). Nadie más sabe que ese hook no está en la app. Si en su
    sitio se dice otra cosa, da igual que sus palabras salgan en los demás (24-12-2026, 200 euros: «lo que pago de» estaba en otro hook y no se preguntaba)."""
    B = bloques(d); usados = {i for _, ids in B for i in ids}; F = del_guion_fuera(usados, txt, guion); out = []
    for nom, ids in B:
        if nom == "C" or not ids: continue
        h = sum(frases(guion, nom), []); otra = parecido(h, [w for i in ids if 0 <= i < len(txt) for w in norma(txt[i])]) < 0.6
        js = [(len(f), j) for j, f in (del_guion_fuera(set(ids), txt, guion) if otra else F) if j not in usados and arranques.en_guion(f.split(), h)]
        if js: out.append((nom, max(js)[1], ids))   # la que más dice de él; de dos iguales, la última
    return out


def repite_hook(d, txt):
    """El principio del cuerpo que vuelve a decir la frase de un hook que va justo delante: [(hook, tramo, tramo del cuerpo)] (PURA). El
    cuerpo va detrás de todos los hooks, así que se oye dos veces seguidas (21-12-2026: «Nosotros pagamos casi 700 euros al mes…»)."""
    B = bloques(d); N = len(txt); C = [i for i in dict(B)["C"] if 0 <= i < N][:2]; W = {i: norma(txt[i]) for i in range(N)}
    return [(nom, i, j) for j in C if len(W[j]) >= 5 for nom, ids in B if nom != "C" for i in ids if 0 <= i < N and parecido(W[j], W[i]) >= 0.7]


def quejas(d, txt, T=None, guion=None, juntos=None):
    """Lo que el código ve mal en la elección (PURA): números que no existen o repetidos, un bloque vacío, algo dicho dos veces, una
    vuelta posterior sin usar y palabras sueltas que el guion no dice ahí."""
    N = len(txt); W = [norma(t) for t in txt]; G = norma(guion or ""); sordos = no_suena(txt, juntos, guion or "")
    def ajeno(i): return bool(G) and len(W[i]) >= 3 and parecido(W[i], G) < 0.6   # el guion no lo dice
    out = [f"C: el {j} («{corto(txt[j])}») repite lo que acaba de decir el {nom} en el {i} («{corto(txt[i])}»): si no añade nada, fuera del cuerpo" for nom, i, j in repite_hook(d, txt)]
    usados = {i for _, ids in bloques(d) for i in ids}
    for nom, ids in bloques(d):
        malos = [i for i in ids if not 0 <= i < N]
        if malos: out.append(f"{nom}: los tramos {malos} no existen"); continue
        if not ids: out.append(f"{nom}: está vacío")
        if len(set(ids)) < len(ids): out.append(f"{nom}: hay un tramo puesto dos veces")
        for i, j in zip(ids, ids[1:]) if T and nom != "C" else ():   # : «ChatGPT… (2,7 s) ChatGPT es un lameculos». Mal oído, parecía una frase partida
            if solo(T, i, j):
                out.append(f"{nom}: el {i} («{corto(txt[i])}») suena solo, {T[j][0] - T[i][1]:.1f} s callado antes del {j} («{corto(txt[j])}»). ¿Es la misma frase? {ARRANQUE}")
        for i, j in zip(ids, [*ids[1:], None]) if nom != "C" and guion else ():   # el «Gracias.» de un ruido (24-12-2026); si va lejos del siguiente, ya está preguntado
            if 0 < len(W[i]) <= 2 and not arranques.en_guion(W[i], G) and (i in sordos or juntos is not None and not any(p <= i <= q for p, q in juntos)) and not (T and j is not None and solo(T, i, j)):
                out.append(f"{nom}: el {i} es «{txt[i]}» suelto y no suena con ninguna frase: {SUELTO}")
        for k, i in enumerate(ids):
            # lo dicho de seguido (antes o después) que se queda fuera: casi siempre es un trozo de la misma frase
            if T:
                for j, lado in ((next((x for x in range(i + 1, N) if W[x]), N), "detrás"), (next((x for x in range(i - 1, -1, -1) if W[x]), -1), "delante")):
                    if j in sordos or nom == "C" and k == 0 and j < i and ajeno(j): continue   # la respuesta de antes de empezar, quitada: bien quitada está
                    if 0 <= j < i and T[j][1] == T[i][0] and arranques.doble(W[j], W[i], G) == len(W[j]): continue   # lo que vuelve a decir de corrido (partir_dobles, 24-12-2026)
                    if 0 <= j < N and j not in usados and T[max(i, j)][0] - T[min(i, j)][1] <= 0.6 and not (len(W[j]) >= 3 and any(parecido(W[j], W[x]) >= 0.6 for x in usados)):
                        out.append(f"{nom}: entra el {i} («{corto(txt[i])}») y se queda fuera el {j} («{corto(txt[j])}»), que va justo {lado} y {SEGUIDO}")
            if len(W[i]) < 3: continue
            iguales = [j for j in ids if len(W[j]) >= 3 and max(parecido(W[i], W[j]), parecido(W[j], W[i])) >= 0.8]
            for j in iguales if len(iguales) > 1 else ():
                if ids.index(j) > k and len(iguales) > lleva(W[i], W[j], guion, nom): out.append(f"{nom}: los tramos {i} («{txt[i]}») y {j} («{txt[j]}») dicen lo mismo")
            sig = ids[k + 1] if k + 1 < len(ids) else N
            for j in range(i + 1, N):
                if j in ids or j > max(sig, i + 12): continue
                if parecido(W[i], W[j]) >= 0.8:
                    if lleva(W[i], W[j], guion) < 2: out.append(f"{nom}: entra el tramo {i} («{txt[i]}») y lo vuelve a decir entero después, en el {j} («{txt[j]}»)")
                    break
    if guion:
        quita = {int(r.get("tramo", -1)) for r in d.get("recortes") or []}; C = [i for i in dict(bloques(d))["C"] if 0 <= i < N]
        if C and (ajeno(C[0]) or len(W[C[0]]) >= 3 and (GC := [w for f in frases(guion, "C") for w in f]) and parecido(W[C[0]], GC) < 0.5): out.append(f"C: el vídeo empieza en el {C[0]} («{corto(txt[C[0]])}»), que el guion no dice: {RESPUESTA}")
        out += [f"C: el {i} empieza con «{t}», que el guion no dice ahí: {CARRERILLA}" if lado == "principio" else f"C: el {i} {'es' if lado == 'entero' else 'acaba en'} «{t}» suelto: {SUELTO}"
                for i, t, lado in sueltas(C, txt, guion) if i not in quita and not (lado == "principio" and i == C[0] and ajeno(i))]
        for nom, ids in bloques(d):
            ids = [i for i in ids if 0 <= i < N]
            ov = otra_vez(nom, ids, txt, guion); un = en_union(ids, txt, guion, T); ya = {(i, j) for i, j, _ in [*ov, *un]}
            out += [f"{nom}: el {i} acaba en «{w}» y el {j} empieza en «{' '.join(W[j][:len(w.split())])}»: {UNION}" for i, j, w in un if i not in quita and j not in quita]
            out += [f"{nom}: el {i} («{corto(txt[i])}») " + (f"vuelve a su principio después de «{x}»: {OTRA_VEZ}" if j is None else f"y el {j} («{corto(txt[j])}») {'empiezan igual' if x else 'dicen casi lo mismo'}. ¿Es la misma frase? {ARRANQUE}")
                    for i, j, x in ov if i not in quita]
            out += [f"{nom}: el {j} («{corto(txt[j])}») empieza con lo último del {i} («{corto(txt[i])}»), " + (f"{T[j][0] - T[i][1]:.1f} s después" if k is None else f"y en medio va el {k} («{corto(txt[k])}»)") + f". ¿Es la misma frase? {ARRANQUE}"
                    for i, k, j in a_medias(ids, txt, guion, T) if i not in quita and (i, j) not in ya]
        og = otro_gancho(d, txt, guion); out += [f"{nom}: el {j} («{corto(txt[j])}») dice ese hook como está escrito y se queda fuera; en su sitio va el {ids[0]} («{corto(' '.join(txt[i] for i in ids))}»). {OTRO_HOOK}" for nom, j, ids in og]
        out += [f"se queda fuera el {j} («{corto(txt[j])}»), que dice «{f}» como el guion, y ningún tramo elegido lo dice: {FALTA}" for j, f in del_guion_fuera(usados, txt, guion) if j not in {x for _, x, _ in og}]
    return out


def elegir(guion, T, txt, carpeta=None, pedir=preguntas.pregunta, juntos=None, quien=""):
    """(elección, quejas que quedan). Hasta tres vueltas: a la segunda va con lo que el código ve mal. Con los mismos tramos, la misma
    respuesta (caché en la carpeta), también en los otros formatos de la idea. Si una vuelta se queda sin respuesta, lo elegido vale igual para
    todos y se dice; la acaba el proyecto que la empezó (`quien`) al relanzarse (24-12-2026, : la segunda llamada de la idea la acababa ella
    y las dos sonaban distinto)."""
    n = HOOKS[0] = max([1] + [int(x) for x in re.findall(r"^Hook (\d+):", guion or "", re.M)])   # tantos hooks como tenga el guion
    claves = ", ".join(f'"{k}": [números]' for k in range(1, n + 1))
    def prompt(q, mas=DE_MAS if len(re.findall(r"^Hook \d+:", guion or "", re.M)) > 2 else ("", "")): return PROMPT.format(claves=claves, guion=guion, tramos=lista(T, txt, juntos), quejas=q, de_mas=mas[0], campo=mas[1])
    cf = os.path.join(carpeta, "tramos-cache.json") if carpeta else None
    cache = json.load(open(cf)) if cf and os.path.exists(cf) else {}
    k = hashlib.sha1(prompt("", ("", "")).encode()).hexdigest()[:16]; c = cache.get(k) or {}
    def guarda(d, q, **x):
        if cf: cache[k] = {"d": d, "q": q, **x}; json.dump(cache, open(cf, "w"), ensure_ascii=False, indent=1)
        return d, q + [f"CORTE DE ANTES en {y}: se cortó con la elección a medio revisar y al acabarla ha cambiado: vuelve a cortarlo" for y in x.get("rehacer", [])]
    if c and c.get("a_medias") != quien:   # la buena, o a medias de otro formato: el mismo corte
        return guarda(**{**c, **({"usan": sorted({*c["usan"], quien})} if "a_medias" in c else {"rehacer": [x for x in c["rehacer"] if x != quien]} if "rehacer" in c else {})})
    # 22-12-2026 (el editor: «cuando falla algo, que solo se haga la parte que falla»): cada vuelta contestada se guarda con su pregunta.
    # Si una vuelta se queda sin respuesta (límite de uso, red) y se relanza, las que ya contestaron no se vuelven a pagar.
    fv = os.path.join(carpeta, "tramos-vueltas.json") if carpeta else None
    vueltas = json.load(open(fv)) if fv and os.path.exists(fv) else {}
    _pedir = pedir
    def pedir(p):
        kv = hashlib.sha1(p.encode()).hexdigest()[:16]
        if kv in vueltas: return vueltas[kv]
        r = _pedir(p)
        if r is not None and fv: vueltas[kv] = r; json.dump(vueltas, open(fv, "w"), ensure_ascii=False)
        return r
    mejor, q, visto, entera, igual, otros = None, [], set(), True, False, set()
    for vuelta in range(3):
        extra = "" if not q else "\nTu respuesta anterior era " + json.dumps(mejor, ensure_ascii=False) + "\nRevísala, porque parece que:\n- " + "\n- ".join(q) + "\nSi algo de eso está bien así, déjalo.\n"
        d = pedir(prompt(extra))
        if d is None: entera = False; continue
        sin_mudos(d, txt)
        if (og := otro_gancho(d, txt, guion or "")): otros |= {i for *_, ids in og for i in ids} | set(itertools.takewhile(lambda i: i < len(txt) and parecido(norma(txt[i]), norma(guion)) < 0.6, dict(bloques(d))["C"]))
        n = quejas(d, txt, T, guion, juntos); igual = mejor is not None and bloques(d) == bloques(mejor) and d.get("recortes") == mejor.get("recortes")
        # lo que ya se le preguntó y deja como está, contestado queda: no se le vuelve a preguntar ni va a la nota de Revisión
        visto |= set(q); mejor, q = d, [x for x in n if not (x in visto and x.endswith(PREGUNTAS))]
        if not q or igual: entera = True; break
    if mejor is None: return mejor, q
    otros = sorted((otros | {i for i in mejor.get("de_mas") or [] if isinstance(i, int) and 0 <= i < len(txt)}) - {i for _, ids in bloques(mejor) for i in ids})   # el agente ha dicho que eran de un hook sin escribir: se dice, que nadie más lo sabe (24-12-2026)
    if otros: q = q + ["HOOK GRABADO QUE NO ESTÁ EN EL GUION: " + ", ".join(f"«{corto(txt[i])}» ({T[i][0]:.0f} s del bruto)" for i in otros) + ". No entra en el vídeo; si va, ponlo en guion.txt y vuelve a cortar"]
    if not entera: return guarda(mejor, q + ["ELECCIÓN A MEDIO REVISAR: el agente se quedó sin contestar una vuelta. Vale para todos los formatos de la idea; se acaba al volver "
                                             f"a cortar {quien or 'este vídeo'}"], a_medias=quien, usan=c.get("usan", []))
    cambia = c and (bloques(c["d"]), c["d"].get("recortes")) != (bloques(mejor), mejor.get("recortes"))
    return guarda(mejor, q, **({"rehacer": c["usan"]} if cambia and c["usan"] else {}))


def misma_frase(a, b, punta=0):
    """¿Dicen lo mismo desde la misma primera palabra (punta=-1: hasta la misma última)? Por letras: en una frase corta, una «o» que el oído
    pone o quita no es otra frase (PURA)."""
    L, M = " ".join(a), " ".join(b)
    return bool(a and b) and a[punta] == b[punta] and min(parecido(L, M), parecido(M, L)) >= 0.9


def recortar(bruto, e, tramo, texto, quita, lado, oir):
    """(desde, hasta) de lo que queda de un tramo sin `quita`, o None si no hay un sitio limpio. La onda da los sitios posibles (los valles
    de la voz) y el oído dice cuál es: lo quitado tiene que sonar entero a un lado y nada al otro. Si no está claro, no se toca. La cuenta sale
    del `texto` que leyó el agente: al volver a oír el tramo entero, la escucha se come lo repetido y se buscaba lejos (24-12-2026, «ahora
    después te lo… ahora después te lo mando»). Una o dos palabras sueltas no las entiende («Mira,» sale «Bien.»): ahí vale que lo de detrás
    suene igual sin ellas, desde su primera palabra (o hasta la última), si el texto las lleva en ese lado: si no, se iba otra, y buena (25-12-2026)."""
    a, b = tramo; q, final, entero = norma(quita), lado.startswith("f"), norma(texto); n, punta = len(q), -1 if final else 0
    if not q or n >= len(entero): return None
    cerca = b - (b - a) * n / len(entero) if final else a + (b - a) * n / len(entero); resto = entero[:-n] if final else entero[n:]
    mejor, suyas = None, (entero[-n:] if final else entero[:n]) == q
    for t, _ in [v for v in onda.valles(e, a, b) if abs(v[0] - cerca) <= 0.6][:6]:
        fuera, queda = norma(oir(t, b) if final else oir(a, t)), norma(oir(a, t) if final else oir(t, b))
        nota = parecido(q, fuera) + parecido(resto, queda) - max(0, len(queda) - len(resto)) / max(1, len(resto)) - max(0, len(fuera) - n) / n
        if (nota >= 1.5 or n <= 2 and suyas and misma_frase(resto, queda, punta)) and (mejor is None or nota > mejor[0]): mejor = (nota, t)
    return mejor and ((a, mejor[1]) if final else (mejor[1], b))


def falso_arranque(e, tramo, texto, oir, tapa=()):
    """El segundo donde empieza de verdad la frase de un tramo, o None. el editor, 21-12-2026 (dos notas: «esto es un falso arranque»): el oído
    limpia la frase y escribe «Lo que hace es montar…» donde suena «Combínate, pero… lo que hace es montar…», así que ni el agente ni nadie lo
    veía. Si al quitar el primer golpe de voz se sigue oyendo la MISMA frase, desde la misma primera palabra, ese golpe sobra. Y si el arranque es más largo que
    un golpe, lo de antes de un parón de `tapa` (oidos): se quitaba solo el primer trozo y quedaba «…tener una per…» (el editor, partida de av, 25-12-2026)."""
    entera, mejor = norma(texto), None
    if len(entera) < 3: return None
    for t in onda.golpes(e, *tramo, tapa):
        if misma_frase(entera, norma(oir(t, tramo[1] + onda.AIRE[1]))): mejor = t
    return mejor


SE_QUEDA = "se queda en el vídeo, no hay un sitio limpio donde cortarlo"


def recortes(bruto, e, T, d, txt, tapa=()):
    """({tramo: lo que queda de él}, notas): cada recorte, una vez y sobre lo que han dejado los demás. Un arranque en falso que no se puede quitar del final de un
    tramo se quita del principio del siguiente, si empieza con esas mismas palabras y ninguno de los dos va en otro sitio sin el otro. Una muletilla, no: en «…tres
    cambios, ¿vale? | Vale, el primero…» se iba la que nadie había pedido. Lo que no se puede hacer acaba en SE_QUEDA y va a las quejas (plan): lo repetido se
    quedaba en el vídeo y solo lo decía el log (los límites de 25-12-2026; 5 en los cortes guardados)."""
    import escucha
    R, notas, X, hechos = {}, [], list(txt), set()
    oir = lambda a, b: escucha.oir(bruto, round(a, 3), round(b, 3), MOTOR)["texto"]
    usados = {i for _, ids in bloques(d) for i in ids}; V = {p for _, ids in bloques(d) for p in zip([None, *ids], [*ids, None])}
    sigue = {i: j for i, j in V if sum(i == x or j == y for x, y in V) == 1}   # el de detrás, si los dos van siempre juntos
    for r in d.get("recortes") or []:
        i = int(r.get("tramo", -1)); q, final = norma(r.get("quita") or ""), (r.get("lado") or "").startswith("f"); j = sigue.get(i)
        if i not in usados or not q or (i, final, *q) in hechos: continue   # sin palabras, o pedido dos veces
        hechos.add((i, final, *q)); repite = final and j is not None and "arranque" in norma(r.get("por") or "") and norma(X[i])[-len(q):] == q == norma(X[j])[:len(q)]
        if r.get("oido") and q != (norma(X[i])[-len(q):] if final else norma(X[i])[:len(q)]): X[i] = f"{X[i]} {' '.join(q)}" if final else f"{' '.join(q)} {X[i]}"   # se oye en el corte acabado, pero el tramo suelto se lo comía («O sea, un cliente…»)
        for k, al_final in [(i, final), (j, False)][:1 + repite]:
            c = recortar(bruto, e, R.get(k, T[k]), X[k], " ".join(q), "final" if al_final else "principio", oir)
            if c: R[k] = c; w = norma(X[k]); X[k] = " ".join(w[:-len(q)] if al_final else w[len(q):]); hechos.add((k, al_final, *q)); break
        notas.append(f"tramo {k}: «{r.get('quita')}» al {'final' if al_final else 'principio'} ({r.get('por')}): fuera, queda {c[0]:.2f}-{c[1]:.2f}" if c else
                     f"«{r.get('quita')}» al {r.get('lado')} de «{corto(txt[i])}», {T[i][0]:.1f} s del bruto ({r.get('por')}): {SE_QUEDA}")
    for i in sorted(usados):
        a, b = R.get(i, T[i])
        if a > T[i][0]: continue
        t = falso_arranque(e, (a, b), X[i], oir, tapa)
        if t: R[i] = (t, b); notas.append(f"tramo {i}: arranque en falso fuera, queda desde {t:.2f}")
    return R, notas


def sin_arranques(d, T, txt, guion):
    """Fuera el arranque que se vuelve a decir en el tramo siguiente (arranques.entre): si es el tramo entero, sale; si es su final, se apunta
    como recorte y el oído busca dónde cortar. Cambia `d` y devuelve lo hecho. Sin esperar al agente, que dejó «Cada vino en… | Cada vino
    vendido» creyendo que era el sujeto de la frase (el editor, 22-12-2026)."""
    W, G, notas = [norma(t) for t in txt], norma(guion or ""), []
    for r in [r for r in d.get("recortes") or [] if 0 <= int(r.get("tramo", -1)) < len(T) and W[int(r["tramo"])] and norma(r.get("quita") or "") == W[int(r["tramo"])]]:
        i = int(r["tramo"]); L = [ids for ids in (d["cuerpo"], *(d.get("hooks") or {}).values()) if i in ids]
        if all(len(ids) > 1 for ids in L): [ids.remove(i) for ids in L]; d["recortes"].remove(r); notas.append(f"tramo {i}: se quita todo lo que se oye en él («{r['quita']}»): fuera")   # partir_dobles deja lo repetido en su propio tramo (24-12-2026)
    for nom, ids in bloques(d):
        for i, m, entero in arranques.entre(T, W, [x for x in ids if 0 <= x < len(T)], G):
            dice = " ".join(txt[i].split()[-m:])
            if entero:
                (d["cuerpo"] if nom == "C" else d["hooks"][nom[1:]]).remove(i); notas.append(f"tramo {i}: «{dice}» es un arranque en falso, lo vuelve a decir entero en el siguiente: fuera")
            elif not any(int(r.get("tramo", -1)) == i for r in d.get("recortes") or []):
                d.setdefault("recortes", []).append({"tramo": i, "quita": dice, "lado": "final", "por": "arranque en falso, lo repite el siguiente"})
    return notas


def todo_lo_dicho(bruto):
    """(tramos, lo que se oye en cada uno) del bruto entero, sin elegir nada."""
    e = onda.energia(onda.audio(bruto)); m = onda.medir(bruto)
    return m["tramos"], oidos(bruto, m["tramos"], m["dura"], [], e=e)


def plan(bruto, guion, carpeta, a_mano=False):
    """El corte entero: qué trozos, de dónde a dónde, y todo lo que hay que mirar. Con `a_mano`, la elección es la de eleccion.json."""
    import escucha
    carpeta = str(carpeta); e = onda.energia(onda.audio(bruto)); m = onda.medir(bruto); T, D = m["tramos"], m["dura"]; tapa = []
    if not T: raise SystemExit("en esta grabación no se oye a nadie")
    if os.path.exists(f := os.path.join(carpeta, "pista.txt")): escucha.PISTA[0] = open(f, encoding="utf-8").read().strip() or None
    HOOKS[0] = max([1] + [int(x) for x in re.findall(r"^Hook (\d+):", guion, re.M)])
    print(f"{len(T)} trozos de voz. Los oigo uno a uno", flush=True)
    txt = oidos(bruto, T, D, frases(guion), e=e, tapa=tapa)
    oir = lambda a, b: escucha.oir(bruto, round(a, 3), round(b, 3), MOTOR)["texto"]
    T, txt = partir_dobles(e, *escondidos(e, *partir_colas(e, T, txt, D, oir), oir), guion, oir, tapa)
    J = oidos_juntos(bruto, T, D); txt = con_su_frase(txt, J); fe = os.path.join(carpeta, "eleccion.json")
    if a_mano:
        d = json.load(open(fe, encoding="utf-8")); q = quejas(sin_mudos(d, txt), txt, T, guion, J); q = [x for x in q if not x.endswith(PREGUNTAS)]
    else:
        d, q = elegir(guion, T, txt, carpeta, juntos=J, quien=os.path.basename(carpeta))
        if d is None: raise SystemExit("no hay elección: vuelve a lanzar la misma orden")
        json.dump({k: d.get(k) for k in ("hooks", "cuerpo", "recortes", "dudas", "faltan")}, open(fe, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = json.loads(json.dumps(d))   # lo que sigue lo cambia: en eleccion.json queda como se eligió
    n0 = [f"trozo {i}: no se oye ninguna palabra, ni suelto ni con su frase: fuera" for i in d.get("mudos") or []] + sin_arranques(d, T, txt, guion)
    R, notas = recortes(bruto, e, T, d, txt, tapa); q = [*q, *(x for x in notas if x.endswith(SE_QUEDA))]
    P = [{"bloque": nom, "in": a, "out": b, "tramos": ids, "frase": " ".join(txt[i] for i in ids)} for nom, el in bloques(d) for a, b, ids in onda.planos(T, el, D, R)]
    P = onda.sin_aire(P, e)
    for x in d.get("alarga") or []:   # una palabra dicha muy bajito que el borde se comía: se abre a mano, en segundos
        for p in P:
            if int(x.get("tramo", -1)) in p["tramos"]:
                s = min(1.0, abs(float(x.get("segundos") or 0.2)))
                p.update(alarga=True, **({"in": round(max(0, p["in"] - s), 3)} if str(x.get("lado")).startswith("p") else {"out": round(min(D, p["out"] + s), 3)}))
    for r in d.get("recortes") or []:   # la frase de un plano recortado no lleva lo quitado: con ella se compara luego lo que suena
        for p in P:
            i = int(r.get("tramo", -1))
            if i in p["tramos"] and i in R and (x := norma(r.get("quita") or "")):
                w = txt[i].split(); n = [norma(z) for z in w]; k = len(x)
                if (r.get("lado") or "").startswith("f") and sum(n[-k:], []) == x: w = w[:-k]
                elif sum(n[:k], []) == x: w = w[k:]
                p["frase"] = " ".join(" ".join(w) if j == i else txt[j] for j in p["tramos"])
    return {"bruto": bruto, "onda": {k: v for k, v in m.items() if k != "tramos"}, "tramos": [[a, b, t] for (a, b), t in zip(T, txt)], "planos": P, "recortes": n0 + notas, "quejas": q, "dudas": d.get("dudas") or [], "faltan": d.get("faltan") or [], "guion": guion}
