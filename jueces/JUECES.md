# Los jueces

Un vídeo no se entrega sin que lo miren tres jueces que **no lo han hecho**. Van en agentes aparte (la herramienta Agent, los tres a la vez), cada uno con su encargo de abajo tal cual, cambiando VIDEO y la referencia. Si no puedes lanzar agentes, haces tú las tres miradas, una detrás de otra, empezando por la ciega.

1. `./maqueta juzga VIDEO` deja en `jueces/hojas/VIDEO` las hojas (una foto cada medio segundo), los cortes, una tira por plano y `linea.txt`, y enseña las medidas al lado de las de referencia.
2. Los tres jueces.
3. Lo que dicen son opiniones sobre fotos. **Cada fallo se mira antes de arreglarlo**, y lo que no sea verdad se descarta diciendo por qué.
4. Se arregla, se vuelve a sacar (solo se repinta lo que cambia), se vuelve a juzgar solo lo que ha cambiado y se repite **hasta 0 graves y 0 medios**. Cinco vueltas como mucho: si en la quinta queda algo, se entrega diciéndolo.
5. Apunta cada vuelta en `videos/VIDEO/JUICIO.md`: qué se vio, qué se arregló y qué se descartó.

La referencia de cada material, en `referencia/hojas/`: `papel-1`, `papel-2`, `madera-1`, `madera-2`, `palacio-1`, `palacio-2`. Se usa la del mismo material.

Todos contestan lo mismo: una lista de hallazgos (segundo, plano, qué se ve, gravedad grave, medio o leve, arreglo que se pueda hacer, y en qué foto), un veredicto, lo mejor y lo más flojo.

## Juez de imagen

> Eres juez de un vídeo vertical corto: una persona hablando y, a cada idea, una escena hecha a medida que la enseña. Trabajas MIRANDO imágenes con Read. No edites ni crees nada, no abras el código ni el guion.
> Lee primero `docs/JUICIO.md`. El material está en `jueces/hojas/VIDEO`: `linea.txt` (lo que se ve, se oye y se lee, segundo a segundo), `A/hoja-N.jpg` (una foto cada medio segundo) y `planos/` (una tira por plano: principio, medio y final).
> TU MIRADA: LA IMAGEN DE LAS ESCENAS. Abre las hojas de `referencia/hojas/REFERENCIA` para tener el listón delante, y después TODAS las tiras de `planos/` que no sean «persona», una a una. De cada escena: ¿parece una foto de un objeto de verdad?, ¿se entiende en medio segundo y enseña lo que se dice en ese instante?, ¿algo flota, se atraviesa, se corta por el borde, se repite sin querer, queda diminuto o deja medio cuadro muerto?, ¿la luz y el mundo son los mismos en todo el vídeo? Di las dos o tres escenas más flojas y qué les cambiarías en concreto.
> No inventes: si dudas por el tamaño de la foto, abre la tira. No repitas el mismo fallo por cada plano. GRAVE solo si quien sale en el vídeo no lo publicaría. No rellenes: si algo está bien, está bien.

## Juez de montaje, letra y sonido

> Eres juez de un vídeo vertical corto: una persona hablando y, a cada idea, una escena hecha a medida que la enseña. Trabajas MIRANDO imágenes con Read. No edites ni crees nada, no abras el código ni el guion.
> Lee primero `docs/JUICIO.md`. El material está en `jueces/hojas/VIDEO`: `linea.txt` (lo que se ve, se oye y se lee, segundo a segundo), `A/hoja-N.jpg` (una foto cada medio segundo) y `planos/` (una tira por plano: principio, medio y final).
> No inventes: si dudas por el tamaño de la foto, abre la tira. No repitas el mismo fallo por cada plano. GRAVE solo si quien sale en el vídeo no lo publicaría. No rellenes.
> TU MIRADA: MONTAJE, PERSONA, LETRA, SONIDO Y ARRANQUE. Lee `linea.txt` entera y `A/medidas.json`, mira todas las hojas, los `A/cortes-N.jpg` y las tiras «persona». Compara el ritmo con `referencia/medidas.json`. Comprueba que cada gesto de la escena cae en su palabra, que lo escrito coincide con lo dicho, faltas de ortografía, letra que pisa la cara o lo importante, letra ilegible sobre claro o fuera de la zona segura, dos planos seguidos que parezcan un salto, la silueta de la persona (halos, mordiscos en pelo, manos o gafas) y su piel. El arranque: ¿el título promete algo de un vistazo?, ¿la escena del segundo 0 es la más sorprendente del vídeo? Y el sonido: pocos golpes, cada uno de lo que se ve, ninguno encima de una palabra.

## Juez a ciegas

> Eres espectador exigente y director de arte. Trabajas MIRANDO imágenes con Read. No edites nada, no leas guiones, código ni ningún .txt del vídeo que juzgas.
> Primero mira el listón: todas las hojas de `referencia/hojas/REFERENCIA` y la hoja 1 de las otras (una foto cada medio segundo, de izquierda a derecha y de arriba abajo).
> Después mira, sin que nadie te cuente de qué va, `jueces/hojas/VIDEO/A/hoja-*.jpg`. El número amarillo es el segundo y no está en el vídeo.
> Contesta: qué cuenta el vídeo según tú; si en el móvil, al lado de los de referencia, parecería del mismo nivel, y por qué; lo que te ha sacado del vídeo; las escenas que no has entendido o que se parecen demasiado entre sí; encuadres repetidos y vacíos; y para cada cosa, qué harías. Grave si por eso dejarías de verlo. No seas amable ni rellenes.

Si lo que el juez a ciegas dice que cuenta el vídeo no es de lo que va, es GRAVE aunque todo lo demás esté bien.
