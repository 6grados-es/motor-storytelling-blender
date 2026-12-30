"""ARRANQUE REPETIDO: empezar una frase, parar y volver a empezarla («Cada vino en… | Cada vino vendido por la web», el editor, 22-12-2026).

tramos.falso_arranque ya mira los golpes de voz DENTRO de un tramo. Si la pausa es más larga, el arranque y la frase buena son dos tramos y no
se comparaban. Aquí se comparan: entre() lo quita al cortar (tramos.plan) y en_subs() da MAL al revisar (revisar_estilo.py). Todo PURO.
Lo que el guion lleva dos veces («y no, no era») no es un arranque.
"""
import re, unicodedata
from difflib import SequenceMatcher

PAUSA = 1.5        # s entre un tramo y el siguiente para que uno pueda ser el arranque del otro
ENLACE = ("y", "e", "o", "u", "ni")
LARGO = 6          # palabras de un arranque, como mucho


def norma(t):
    """Las palabras de un texto, sin tildes ni signos. La usa también tramos.py."""
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).split()


def igual(x, y): return x == y or (min(len(x), len(y)) >= 4 and SequenceMatcher(None, x, y).ratio() >= 0.8)


def en_guion(palabras, guion): return " " + " ".join(palabras) + " " in " " + " ".join(guion) + " "


def con_peso(ps): return any(len(w) >= 4 for w in ps)   # «con su», «y lo» se repiten hablando bien


def enfasis(A, rota=None):
    """«horas y horas y», «cada mes y cada mes»: repetir con «y» es una manera de hablar, no un arranque (av del autor, 22-12-2026)."""
    return (len(A) == 2 and A[1] in ENLACE) or rota in ENLACE


def es_rota(w, buena):
    """¿Puede ser una palabra a medias? Corta («en», de «vendido») o el principio de la que viene. «pelota» no: «ChatGPT es un pelota, ChatGPT
    es un…» sigue la frase a propósito (el autor, 22-12-2026)."""
    return len(w) <= 3 or bool(buena) and buena.startswith(w)


def cola(A, B, G):
    """Cuántas palabras del final de A son el arranque de B (0 = ninguna). La última puede ir rota («en», de «vendido»)."""
    for m in range(min(LARGO, len(A)), 1, -1):
        S = A[-m:]; k = 0
        while k < min(m, len(B)) and igual(S[k], B[k]): k += 1
        if k < 2 or k < m - 1 or len(B) <= k or not con_peso(S[:k]): continue
        if enfasis(S[:k], S[k] if k < m else None): continue
        if k == m - 1 and not es_rota(S[k], B[k]): continue   # «con su nombre | con su edad» son dos cosas, no un arranque
        if en_guion(S[:k] + B[:k], G) or en_guion(S + B[:2], G): continue
        return m
    return 0


def misma(x, y): return x == y or min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x))   # «compártelo» y «comparte»; «tiene» y «tener» son dos (24-12-2026)


def doble(A, B, G):
    """Cuántas palabras del final de A vuelve a decir B de corrido, sin parar (0 = ninguna): «guárdalo y compártelo | y comparte este vídeo», «selecciona |
    selecciona la…». Con las mismas letras: «que tiene que tener» es la frase (el autor, 24-12-2026). También una palabra corta («si… si el humano», el autor): se
    pregunta, porque lo que calla en medio no dice si es un arranque o dar fuerza («sí, sí, ahora te lo mando» calla 0,13 s; ese, 0,10; 25-12-2026) (PURA)."""
    for m in range(min(LARGO, len(A), len(B) - 1), 0, -1):
        if all(map(misma, A[-m:], B)) and not enfasis(A[-m:]) and not en_guion(A[-m:] + B[:m], G): return m
    return 0


def tapado(w, A, B, G):
    """Lo que la escucha se come: de seguido suena una vez (`w`) y por partes, a los dos lados de un parón (`A`, `B`), las dos. Cuántas palabras de A van hasta
    el final de la primera (0 = no se repite). Lo que A lleve detrás se lo inventa la máquina para acabar la frase: «…selecciona el número que quieras» (24-12-2026) (PURA)."""
    p = max(0, len(w) - len(B))   # donde B empieza dentro de w: hasta ahí, A es lo de antes
    return next((q + m for q in (p, p - 1, p + 1) if 0 <= q < len(A) for m in range(min(LARGO, len(A) - q), 0, -1) if doble(A[:q + m], B, G) == m), 0)


def entre(T, W, ids, G):
    """[(tramo, palabras que sobran al final, ¿entero?)] de los tramos elegidos cuyo final vuelve a decirse al empezar el siguiente.
    T: [(desde, hasta)]; W: las palabras de cada tramo; ids: los de un bloque, en orden; G: las palabras del guion."""
    out = []
    for i, j in zip(ids, ids[1:]):
        if not (j > i and 0 < T[j][0] - T[i][1] <= PAUSA): continue   # sin pausa (tramos.partir_dobles) puede ser la frase: se pregunta (24-12-2026)
        m = cola(W[i], W[j], G)
        if m: out.append((i, m, m == len(W[i])))
    return out


def en_subs(subs, guion):
    """[(segundo, texto)] de los arranques que se leen en los subtítulos. subs: [(segundo, texto)] en orden. «vino cada vino» también: Edits
    se come a veces la primera palabra, y entonces es un arranque si, al quitarla, queda lo del guion («el Excel | cada vino»). «…una gestoría. Esta gestoría…» no:
    sin la primera quedaría «una esta gestoría» (el autor, 22-12-2026)."""
    W = [(t, w) for t, x in subs for w in norma(x)]; P = [w for _, w in W]; G = norma(guion); out = []; n = 0
    while n < len(P):
        mal = 0
        for k in range(LARGO, 1, -1):
            for g in (0, 1):      # g: la palabra rota de en medio («cada vino EN cada vino»)
                A, B = P[n:n + k], P[n + k + g:n + 2 * k + g]
                if g:
                    rota, sigue = (P[x] if x < len(P) else "" for x in (n + k, n + 2 * k + 1))
                    # entera también, si el guion dice solo la segunda: «presupuesto y te digo | presupuesto y te enseño cómo»
                    if en_guion(A + [rota], G) or not (es_rota(rota, sigue) or sigue and en_guion(A + [sigue], G)): continue
                if not mal and len(B) == k and all(map(misma, A, B)) and con_peso(A) and not enfasis(A, P[n + k] if g else None) and not en_guion(P[n:n + 2 * k + g], G): mal = 2 * k + g
        x = P[n:n + 3]
        if not mal and len(x) == 3 and x[0] == x[2] and len(x[0]) >= 4 and en_guion(P[max(0, n - 1):n] + x[1:], G) and not en_guion(x, G): mal = 3
        if mal: out.append((W[n][0], " ".join(P[n:n + mal]))); n += mal - 1
        n += 1
    return out
