# Historial: lo que se aprendió haciendo los vídeos

Este motor se hizo hablando, vídeo a vídeo, entre la persona que sale en `referencia/` y su Claude. Aquí está todo lo que salió mal o no gustó, con sus palabras cuando ayudan, y cómo quedó resuelto. **Léelo entero antes del primer vídeo**: casi todo lo que se te va a ocurrir hacer mal ya se hizo.

Lo del corte está aparte, en `CORTE.md`.

## Lo que pidió desde el principio

- «Ultra storytelling, ultra visual, minimalista, realista.» El b-roll parece hecho a medida para cada frase y visualmente impacta.
- Todo gratis y en el propio ordenador: ni generadores de imágenes, ni cuentas, ni cuotas. Por eso las escenas se construyen y se graban en Blender.
- «Que no haya nunca tanto texto en pantalla, que el texto sea minimalista.»
- Varios materiales, para que dos vídeos no parezcan el mismo.
- «Asegúrate que la calidad sea máxima, el sonido, el minimalismo, el tempo, la música.»

## El arranque

| Qué pasó | Cómo quedó |
|---|---|
| Los primeros vídeos abrían con la cara y la primera escena llegaba después. «La escena más sorprendente de todas siempre tiene que estar al inicio» | Todo arranque abre con una escena, ya en marcha en el primer fotograma. El motor no deja montar uno que empiece con la cara |
| La escena del gancho estaba bien, pero al ponerle el título encima el motor la encogía y se le deformaban los lados | La escena se graba ya pensada para debajo del título: lo importante, por debajo de la mitad del cuadro, y `figura=(desde, hasta)` |
| Un personaje salía de lado en el primer fotograma y no se le reconocía | El fotograma 0 se mira solo, parado. Quien importa, de cara |
| La promesa escrita seguía en pantalla cuando ya salía su cara y lo que decía caía encima | La promesa se va con la escena |
| Tras el gancho, el vídeo daba un rodeo antes de contestar | Tras el gancho, directo a la respuesta |
| Un gancho «ultra colorido», con muchas piezas: «no me gusta nada», «es un equilibrio» | Una idea, un objeto grande, una acción. Los mismos materiales que el resto del vídeo |

## Las escenas

| Qué pasó | Cómo quedó |
|---|---|
| «Bájate la aplicación de agentes» se contó con dos muñecos por un tobogán. «Eso no refleja lo que yo quiero decir.» Quería un portátil, los logos entrando en él y el botón que se pulsa | **Se ve lo que se dice, tal cual.** Nada de metáforas que haya que explicar. `piezas/agentes.py` nació de aquí |
| Los agentes de IA eran muñecos con forma de persona y no se entendía quiénes eran | Un agente de IA es un cangrejito (`piezas/claudito.py`) y, si es de otra marca, lleva su logo en la cabeza |
| Se nombraban cinco herramientas y no salía el logo de ninguna. «Siempre que nombres un nombre propio, me colocas ya sea una persona con el iconito arriba o el iconito directamente» | Cada marca que se dice sale con su logo. `herramientas/nombres.py` dice cuál falta |
| Todo caía del cielo en todas las escenas | Que rueden, se abran, se enciendan, crezcan o las empuje alguien |
| Dos personajes se confundían | Quien importa lleva el color vivo del vídeo y es siempre el mismo |
| Un muñeco salía negro en una foto suelta y no se vio mirando el vídeo | Después de grabar, siempre `herramientas/negros.py` |
| Un interrogante y un euro salían del revés en las versiones volteadas | Toda escena con algo que se lea va en `V.se_lee` |
| La cámara se acercaba y al final se salía media figura | Se mira siempre la última foto de cada escena |
| Escenas apagadas al lado de las de referencia | Entre 0,20 y 0,51 de luz media. Más luz en la escena, no más brillo al final |

## La letra

| Qué pasó | Cómo quedó |
|---|---|
| Demasiado texto a la vez | Una o dos palabras, tres como mucho, cuatro en el título |
| El motor quitaba palabras para ir ligero. «No salen en subtítulos todas las palabras que yo digo. Cada palabra que yo digo tiene que tener una palabra en pantalla» | Sale todo lo que se dice. `herramientas/faltan.py` tiene que dar cero |
| Todas las palabras iguales | Salen todas, y las importantes más grandes y con algún efecto |
| Letra encima de la cara, del cuello blanco de la camisa o de un objeto claro | Se mira cada bloque en la hoja. Se mueve con `pos=` a una zona lisa |
| Un guion bajo escrito en un subtítulo | En la letra, `a _quién_` con espacio. `a+_quién_` pinta el guion bajo |
| La letra importante caía bajo los botones de Instagram | Zona segura: de 250 a 1670 de alto; de 60 a 1020 de ancho hasta el 880, y de 60 a 900 desde ahí |

## El sonido

| Qué pasó | Cómo quedó |
|---|---|
| La música no se oía en el móvil | A −34,4 LUFS dentro de un vídeo a −14 |
| «Se escucha como un ruido, como cuando un micrófono toca contra una tela» | Eran dos cosas: los graves de la canción, tan baja que solo quedaban golpes sordos, y el roce del micro por debajo de 80 Hz. El motor quita las dos |
| Un golpe de efecto caía sobre una palabra dicha floja y no se entendía | Se transcribe la mezcla final. Se corta la música en ese punto y se baja el golpe. Además el momento gana fuerza |
| Demasiados efectos | De 2 a 4 por minuto. Suena lo que se toca en la escena. Cortar no suena y que salga una letra tampoco |

## La persona

| Qué pasó | Cómo quedó |
|---|---|
| Parpadeos de uno a cinco fotogramas al cambiar de toma | El motor los tapa alargando el plano de al lado, y si la toma cambia con la persona en pantalla, cambia un poco el encuadre |
| El micro se veía borroso o un trozo de pared, nítido | Lo que está delante lo votan todas las tomas del vídeo. Si la cámara cambia, se borra `rodaje/VIDEO/_delante.png` |
| Un trabón que se escapó, ya con el vídeo montado | `V.quita = [(desde, hasta)]`, sin volver a grabar nada |
| Un rótulo tapaba el pelo | Se abre un poco el plano y el rótulo va a la pared (`etiqueta=` en el plano) |

## La forma de trabajar

- **Lo aprobado no se rehace.** Una vez se volvió a grabar algo que ya estaba perfecto, por afinar, y retrasó todo lo demás.
- **Si algo se estanca más de una hora, se para.** Nada de quemar tiempo ni uso con algo trabado.
- **Primero uno, y que lo vea.** Cuando se hacían todas las versiones de todos los vídeos antes de enseñar ninguno, no salía nada en todo el día.
- **Un cambio pedido es un cambio, no una oportunidad de tocar más cosas.** Al arreglar solo el arranque se compara el resto del vídeo con el de antes.
- **El portátil va justo.** Dos grabaciones a la vez no van más rápido y lo bloquean. Un proceso pesado, a baja prioridad, y el resto en cola.
- **Si el Mac se duerme a mitad de una grabación**, un proceso puede quedarse colgado: no hay ningún Blender en marcha y la orden no avanza. Se corta y se repite, sigue por donde iba.
- **Los jueces se equivocan.** Lo que dice un juez es una opinión sobre una foto: se mira antes de arreglarlo, y si no es verdad se descarta diciendo por qué.
- **Las hojas no son el vídeo.** Hay fallos de un solo fotograma, y de sonido, que solo salen midiendo o escuchando. Se dice siempre qué no se ha podido comprobar.
