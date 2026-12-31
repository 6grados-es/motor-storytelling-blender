# El motor, de principio a fin. Para Claude

La persona y una escena hecha a medida se turnan, con una o dos palabras en pantalla y una sola canción debajo. Vertical, 1080x1920 a 30 fotogramas. Las escenas se construyen y se graban en 3D en el propio ordenador, con Blender.

## Paso a paso

**1. El corte.** `./maqueta corta VIDEO --bruto X.MOV`. Todo, en `CORTE.md`. Queda en `cortes/VIDEO` (y `VIDEO-h2`… si hay más arranques) y el resto del motor solo lo lee.

**2. Abrirlo.** `./maqueta nuevo VIDEO` enseña lo que se dice, con sus segundos, y deja empezados `videos/VIDEO/guion.py` y `escenas.py`.

**3. El mundo.** Un material (papel, madera o palacios), escrito en una frase, y su único color vivo.

**4. La escena del segundo 0.** Lo primero que se decide. La más sorprendente de todas, ya en marcha en el primer fotograma, con el título encima.

**5. El guion.** Se reparte el vídeo en planos, `P` la persona y `E` una escena, unos 30 por minuto, y se escribe en `videos/VIDEO/PLAN.md` qué se ve en cada escena y qué palabra la mueve. Se copia la forma de un ejemplo del mismo material, mejor uno de los seis de `referencia/LEEME.md`, que además se puede ver acabado. De los ejemplos no se copia `V.musica`, `V.cara_primero`, `V.a_igual`, `V.numero` ni `V.mesa`, que eran cosas de ese vídeo.

**6. Las escenas.** Cada una es una función de `escenas.py` hecha con lo que ya hay en `piezas/`. Se miran con `./maqueta mira VIDEO esc1,esc2,esc3 0 .5 1`. **No se graba nada que no se haya visto en foto**, la última foto incluida. La vara, en `ESTILO-ESCENAS.md` y `JUICIO.md`.

**7. Las palabras.** `.venv/bin/python -B herramientas/faltan.py -v VIDEO` tiene que dar cero: cada palabra que se dice sale escrita. `.venv/bin/python -B herramientas/lee.py VIDEO` la lee de seguido. `.venv/bin/python -B herramientas/nombres.py VIDEO` dice qué marcas se quedan sin logo.

**8. Grabar.** `./maqueta rueda VIDEO`, en segundo plano. Es lo más largo. Al acabar, `.venv/bin/python -B herramientas/negros.py VIDEO` busca fotos malas.

**9. Medir.** `./maqueta figura VIDEO`: dónde está lo importante de cada escena. **Sin este paso no se puede montar.** `.venv/bin/python -B herramientas/marcos.py VIDEO` enseña los encuadres (la hoja, donde dice al acabar). Si alguien queda a medias, un tope en `_corta` de `videos/VIDEO/figuras.json`; si hace falta clavarlo, `_fijo`: `{"hook1/hamaca": {"A": [1.2, -0.1, 0]}}` (escala, x, y).

**10. Montar.** `./maqueta saca VIDEO 1`. Deja `salida/VIDEO/entrega/VIDEO-A.mp4`, con sus comprobaciones, y la copia ligera para el móvil. Solo se repinta lo que ha cambiado.

**11. Juzgar en bucle.** `./maqueta juzga VIDEO` y `../jueces/JUECES.md`, hasta 0 graves y 0 medios.

**12. Más versiones**, si se han grabado varios arranques: `VERSIONES.md`.

## Órdenes

| Orden | Qué hace |
|---|---|
| `./maqueta corta VIDEO --bruto X.MOV` | Del bruto al corte. `-h` para todo lo que admite |
| `./maqueta revisa-corte VIDEO` | Vuelve a oír el corte entero y dice qué está mal |
| `./maqueta nuevo VIDEO` | Abre el vídeo y deja el guion empezado |
| `./maqueta escenas VIDEO` | Lista de escenas, con lo que dura y lo que se dice en cada una |
| `./maqueta mira VIDEO ESC[,ESC2] [0 .5 1]` | Fotos rápidas de una o varias escenas, en una hoja |
| `./maqueta foto VIDEO ESC 0.6` | Una foto a tamaño de rodaje |
| `./maqueta prueba F.py FUNCION` | Lo mismo que `mira` para una pieza suelta |
| `./maqueta rueda VIDEO [ESC …]` | Graba lo que falta. Lo grabado y sin cambios se queda |
| `./maqueta figura VIDEO` | Mide las escenas. Siempre después de grabar y antes de montar |
| `./maqueta saca VIDEO [1 2 …]` | Monta esas versiones, les pone el sonido y las comprueba |
| `./maqueta juzga VIDEO` | Lo mide al lado de los de referencia y prepara el material de los jueces |
| `./tanda VIDEO…` | Varios vídeos en cola. Sin nada detrás, enseña sus órdenes |

`rueda` va en modo rápido: pocas muestras (8 de serie, `MUESTRAS=12` para los sitios), un solo Blender por escena y `motor/calma.py` quita el parpadeo después. `PRISA=1` pide la vez: entre escena y escena solo pasa una prueba corta. Las pruebas, a `ANCHO=360` (de serie); para juzgar el acabado, `ANCHO=720 MUESTRAS=48`.

El motor cuida del ordenador solo:

- Una única grabación a la vez, a baja prioridad, dejando pasar antes las pruebas cortas.
- No empieza con menos del 35 % de memoria libre. Si pasa una hora esperando, lo deja y lo dice.
- Grabando, se corta si la memoria libre baja del 20 % durante medio minuto, si al disco le quedan menos de 8 GB o si lleva 15 minutos sin avanzar. Repetir la orden sigue por donde iba.
- Por eso todo se lanza con `./maqueta` y nunca con Blender a mano.

## El guion

Trozo a trozo, `videos/VIDEO/guion.py`:

```python
V.hook(1, [
    e("ciudad", 0, "", titulo=(.5, .27)),                    # la escena más sorprendente, desde el segundo 0 y con el título encima
    p("200€", ""),                                           # la persona, desde que se dice «200€»
    p("pero", "pero es que / es _*mentira*_", zoom=1.14),    # la persona, más cerca
], titulo="_*200 €*_ / es _caro_")                           # la primera frase, grande desde el fotograma 0

V.cuerpo([...])                                              # el mismo para todos los arranques
```

- Arriba del todo, `V.material = "papel"` (o `"madera"`, `"palacio"`): el mundo del vídeo. De ahí sale de qué están hechos los logos.
- El segundo parámetro es la palabra en la que empieza el plano. También vale un número de segundos.
- Letra: `/` línea nueva, `|` bloque nuevo, `_x_` serif cursiva, `*x*` grande, `~x~` sale pequeña y sin adorno. **Cada palabra que se dice sale escrita**: lo que el guion no marca lo añade solo el motor.
- `usa="otra"` repite una escena ya rodada, `desde=.5` la empieza medio segundo más allá y `funcion="otra"` dice cómo se llama en `escenas.py` si no es igual.
- `suena=[("fichas", "palabra")]` pone un sonido al decir esa palabra; con un tercer valor, su nivel en dB: `("peso", "cae", -20)`. Hay: madera, peso, clic, papel, papel-posa, ficha, moneda, fichas, montaña, cristal, gota, agua, vertido, campana, prende, soplo, caida, giro y cierre. `("silencio", "palabra", .6)` calla la canción los 0,6 s de antes.
- La persona: `zoom=1.14` más cerca, `x=.6` la corre de lado, `empuje=.05` se acerca a lo largo del plano, `golpe=12.4` da un salto de zoom en ese segundo del corte, `oscuro=.5` baja el fondo, `etiqueta=dict(letra="…", en=(x, y), punta=(x, y))` pone un rótulo pequeño con flecha.
- `titulo=(x, y)` en la escena es dónde va el título; con un tercer número, su tamaño: `(.5, .27, 90)`. `pos=(x, y)`, dónde va la letra de ese plano. Todo en tanto por uno del cuadro.
- El título también puede ser `dict(letra="…", hasta=1.10, pos=(.5, .3), queda=0)`: `hasta` es el segundo en que se va.
- `P(..., abre=9)`: si el primer fotograma del vídeo sale feo (una mano delante, los ojos cerrados), arranca 9 fotogramas más allá y a media velocidad hasta que la boca alcanza a la voz.
- `V.mesa = (.855, .972)`: a qué altura del bruto está el borde de la mesa, a la izquierda y a la derecha. Por encima se desenfoca la pared y por debajo no. Se mira una vez por decorado.
- El micro y el muñeco de la mesa se buscan solos, una vez por vídeo, y quedan en `rodaje/VIDEO/_delante.png`. Si la cámara cambia, se borra ese fichero.
- `V.tono = (luz, saturación, calor, gama)` iguala el color de todas las escenas. `V.musica` lleva la canción de cada hook.

## Las reglas

**El segundo 0 es el gancho.** Todo arranque abre con una ESCENA, no con la persona: la más sorprendente de todo el vídeo, ya en marcha en el primer fotograma, con el título encima y la voz por debajo. Su cara sale después, y a partir de ahí se turnan. Al planear el vídeo, lo primero que se decide es esa escena: se construye para el arranque y no se guarda lo mejor para el final. Si hay varios arranques, cada uno con una escena distinta. El motor no deja montar un arranque que empiece con la cara.

**Cómo tiene que ser esa escena.** Las reglas del gancho visual, aprendidas de los que se eligieron y los que no:

1. **Se para el vídeo en el segundo 0,00 y ya se sabe de qué va.** Lo del título, grande y a la vista, y ya moviéndose.
2. **Una sola imagen que es el título.** Se tapa el texto y se sigue entendiendo. Si dice «se rompe mi idea», la idea se rompe delante de ti.
3. **Un objeto enorme en el centro**, que todos conocen, de la mitad al ancho entero. Tres elementos como mucho.
4. **Pasa algo y se ve el antes y el después**: entero y roto, cerrado y abierto, vacío y lleno. El cambio, antes del segundo 1,3.
5. **Se ve el proceso, no solo el estallido.** Entra una cosa y sale otra. Gustó el medidor que va de NO a SÍ y la batería que se vacía, y se descartó el cañón.
6. **Si algo se multiplica, en orden**, en fila o hacia un punto. Avalanchas y montones, nunca.
7. **Nada cruza el título.** Lo que cae entra por los lados o por debajo del 0,38 del alto.
8. **Equilibrio.** Nada de rayos de fondo, colores saturados a pantalla completa ni confeti. El gancho lleva el mismo material que el resto del vídeo.

**Un solo material por vídeo.** Papel recortado, miniaturas de madera o palacios y sitios imposibles. Si la misma persona publica varios vídeos seguidos, se van turnando para que no parezcan el mismo. Dos versiones de la misma idea, siempre en materiales distintos.

**Letra.** Una o dos palabras a la vez, tres como mucho, cuatro solo en el título. El motor parte solo lo que se pasa. Las palabras sin fuerza («de», «la», «que») esperan a la siguiente y salen juntas. **Se escribe la frase entera, palabra a palabra, y la que importa manda**: sale más grande, en cursiva y creciendo al entrar (`_*x*_`, una o dos por frase). El resto sale pequeño, solo, sin ponerlo en el guion. Lo que se dice mientras está el título sale debajo de él. Se comprueba con `.venv/bin/python -B herramientas/faltan.py -v VIDEO`, que tiene que dar cero sin leer, y se lee de seguido con `.venv/bin/python -B herramientas/lee.py VIDEO`. Todo en minúscula salvo nombres y siglas, y siempre donde haya hueco: sobre negro o sobre un color liso, nunca encima de un dibujo.

**Letra dentro de la escena.** El truco más suyo: la palabra importante, escrita sobre la mesa o el suelo, en perspectiva y con los objetos por delante. `from piezas.letrero import escrito` y `escrito(c, "_*200*_ euros", (x, y), alto)`. Lo que se escribe ahí se apunta en el guion con `V.escrito = {"escena": "sus palabras"}`, para que no salga dos veces.

**Escenas.** Una idea por plano, que se entienda en medio segundo y en el móvil. Materiales de verdad, tamaño real y un solo mundo por vídeo, con un solo color vivo. Dentro siempre pasa algo, con peso, y el gesto cae en su palabra. Todo el detalle, en `ESTILO-ESCENAS.md`.

**Variedad de plano.** No más de dos escenas seguidas con el mismo encuadre: desde arriba, a ras de mesa, de lado, muy cerca. Es lo primero que delata un vídeo flojo.

**El primer fotograma cuenta.** Ninguna escena empieza vacía: lo que importa ya está asomando cuando entra el plano.

**Ritmo.** Unos 30 planos por minuto. La persona, entre un 35 y un 50 % del tiempo. Nada quieto más de 3 segundos.

**Sonido.** Cortar no suena y que salga una letra tampoco. Suena lo que se toca en la escena y un grave blando en el giro: de 2 a 4 por minuto. Una canción instrumental a −34,4 LUFS (`audio.CANCION`) dentro de un vídeo a −14. Las canciones, en `canciones/` (`canciones/LEEME.md`). Si hay varias versiones, la C va sin canción.

## Fallos que ya nos han pasado

- **Parpadeo de la persona.** El corte original tiene restos de toma de uno a cinco fotogramas. El motor los tapa solo, alargando el plano de antes, y donde la toma cambia con la persona en pantalla cambia un poco el encuadre.
- **Todo cae del cielo.** Si en cada escena caen cosas desde arriba, cansa. Que rueden, se abran, se enciendan, crezcan o las empuje alguien.
- **Dos personajes que se confunden.** Quien importa lleva el color vivo del vídeo y es siempre el mismo en todas las escenas.
- **Un objeto o un muñeco negro a manchas en fotos sueltas.** Le pasa a lo que se mueve y se para, porque Blender guarda la escena de una foto a otra y se queda sin su luz. En la gráfica alquilada ya no pasa: se rueda sin guardar nada (`alquilada/rodar.py`), y no hay que volver a ponerlo aunque vaya más rápido. Probado y no vale: más muestras, quitar el árbol de luces ni duplicar los objetos. Rodando en el Mac sí puede salir. **Después de rodar, siempre `.venv/bin/python -B herramientas/negros.py VIDEO`** y mirar la hoja que deja (antes, durante y después de lo que se apaga y se enciende); `saltos.py` enseña los cambios de luz bruscos en general. Casi todos son cosas que pasan a propósito. Una foto mala se arregla sola: se borra, `./maqueta rueda VIDEO ESCENA` rueda solo esa en cinco segundos y se repinta. Una vez se coló una ficha negra una foto entera y no se vio mirando el vídeo.
- **La cara cortada por un lado.** Pasa con lo grabado en horizontal: el corte se queda con el centro. Lo dice `./maqueta corta` al empezar. Lo mejor es grabar en vertical; si no se puede, se recorta antes el bruto con `ffmpeg` dejando a la persona en el centro.
- **Un interrogante o un euro del revés.** Las versiones se voltean, y la A también si su número en `numeros.json` lo pide. Toda escena con algo que se lea va en `V.se_lee`: letras, cifras, `?`, `€`. Las esferas sin números, los sobres y los `{}` no hacen falta.
- **Cristal negro.** Para vasos, `cristal_fino`, no `cristal`.
- **Escenas apagadas.** Las buenas tienen entre 0,20 y 0,51 de luz media. Si la hoja sale por debajo, más luz, no más brillo al final.
- **Un gesto que no se ve porque su palabra cae al principio del plano.** Mirar los segundos con `./maqueta escenas` antes de rodar.
- **Micro borroso o un trozo de pared nítido.** Era el motor decidiendo toma a toma qué está delante. Ahora lo votan todas las tomas del vídeo.
- **Media figura fuera de cuadro.** La cámara se acerca y se corre a la vez, y al final se sale el hocico o la cabeza. Mirar siempre la última foto de cada escena, no solo la del medio.
- **Un objeto delante hecho un borrón.** Si tiene que reconocerse (un micro, un cliente de espaldas), diafragma 8 o más, o que entre en el plano nítido.
- **Un foco que lo lava todo.** En papel, con 1 a 1,5 vatios a 25 cm sobra.
- **Varias pruebas a la vez.** No van más rápido, solo hacen cola. Mejor una hoja con muchas escenas.

## Lo que se puede poner en el guion para corregir

- **`V.quita = [(desde, hasta)]`**, en segundos del corte: un trabón o una muletilla fuera de todas las versiones, imagen y voz a la vez, sin volver a rodar. `.venv/bin/python -B herramientas/oye.py VIDEO HOOK DESDE HASTA` traduce los segundos del vídeo acabado, que son los que dice la persona, a los del corte: a `V.quita` va la columna «del tramo». Después se vuelve a montar y se oye. Ejemplo, `partida-m-bot-whatsapp-6-piezas--ia`.
- **Tras el gancho, directo a la respuesta**: si el vídeo imita una conversación, la pregunta del otro que va justo después del gancho («¿y tú qué IA usas?», «vale, ¿y por dónde empiezo?») se quita. Con `V.quita` desde el principio del cuerpo hasta el silencio de antes de la respuesta, mirando que no asome la toma en la que él escucha, y sus palabras se saltan en `arregla`. Ejemplos: `vertical-t1-009` y `vertical-t1-751`. Lo ya aprobado no se toca.
- **`V.se_lee = ("escena", …)`**: las escenas que llevan algo escrito, una cifra o una gráfica que sube. Al multiplicar no se voltean, salvo que tengan sus carteles medidos.
- **`V.escrito = {"escena": "sus palabras"}`**: lo que ya se lee dentro de la escena no se repite en la letra.
- **`dicho=False`** en el título de un hook: el texto del título no es lo que está diciendo. Para cuando se quiere otro texto en el título, o el mismo de un vídeo que ya funcionó; lo que dice sale subtitulado entero debajo.
- **Reeditar un vídeo que ya se publicó**: la promesa escrita del segundo 0 es la del original, palabra por palabra y versión a versión, y si el original lleva los logos de ChatGPT, Claude o Grok, salen también («todo idéntico»). Antes de escribir el título se mira el primer fotograma del original, no se deduce del guion. Y **sin variaciones**: una sola versión, la del gancho que se publicó (`V.primera`).
- **`logos=("chatgpt", "claude")`** en el título: los logos cuelgan de hilos encima de la promesa, hechos en el material del vídeo (cartulina, madera pintada o mármol, según `V.material`), desde el fotograma 0 y mientras dure la escena. Se ruedan una vez y valen para todos: `.venv/bin/python -B herramientas/logos.py papel chatgpt+claude`. Con ellos van `figura=(desde, hasta)`, qué trozo del alto de la escena no se puede perder, para recolocarla debajo, y `limpio=True` si detrás del texto hay algo colgado (una luna) que estorba. Tres puntos: `…`. Unos dos puntos que haya que conservar, pegados con `+` a la palabra siguiente: `POV:+hackeas`.
- **La promesa acaba con la escena** (`hasta` = el final del primer plano, si detrás viene él). Si sigue sobre su cara, lo que dice cae encima de ella, porque por debajo ya están los botones de Instagram.
- **`V.rotulo = {5: dict(escena=…, persona=…, crece=2.6)}`** (`motor/rotulo.py`): un gancho con otro rótulo (mayúsculas en Montserrat, la palabra que manda en amarillo y el logo encima), entero del fotograma 0 al final del gancho, en lugar del título de la casa y de los subtítulos de ese tramo. `crece`: el segundo en que lo amarillo da un salto.
- **Cambiar solo el gancho de un vídeo ya aprobado**: `.venv/bin/python -B herramientas/solo_gancho.py VIDEO HOOK CARPETA`. Pinta los trozos del gancho (medio minuto), copia los demás y el sonido tal cual, y comprueba que son idénticos. El gancho tiene que durar lo mismo.
- **Un corte dentro de una misma escena** (la cámara salta de un sitio a otro): dos claves de cámara entre un fotograma y el siguiente (`v * FPS - .70` y `- .45`), y así el desenfoque de movimiento no deja estela.
- **`antes="encima"`** en el título de un hook: lo que se dice antes de sus palabras sale encima y no debajo. Para cuando la frase empieza ahí («¿qué pasa cuando», y luego «le pides a Claude que hackee»).
- **Un agente de IA es un claudito, y se ve lo que se dice**. `piezas/claudito.py` lo hace con su forma oficial, en madera o en papel; `piezas/agentes.py` trae dieciséis escenas ya hechas que valen para los dos (bajarse la app al portátil, pulsar la pestaña de código, salir de la pantalla, revisar correos, la entrevista, montar un agente, vigilarlo, la cadena en automático, llamarte, chocar la mano…). En `escenas.py` basta con `from piezas.agentes import *` y `mundo("madera")` o `mundo("papel")`. Nada de metáforas: si dice «bájate Claude al portátil», el logo entra en un portátil. Los agentes de otra marca llevan su logo en la cabeza (`clava()`, aquí debajo).
- **Cada nombre propio que se dice sale con su logo** («siempre que nombres un nombre propio, me colocas ya sea una persona con el iconito arriba o el iconito directamente»). En una escena, `clava(gorro, "perplexity", gira=…)` de `piezas/insignias.py` le pone el logo en la cabeza al personaje, vuelto hacia la cámara, y `tallado("meta")` lo da suelto. Cuando lo dice mirando a cámara, `logo=("meta", "Meta")` en el plano: el logo sale al lado de la letra al decir esa palabra (se rueda una vez con `.venv/bin/python -B herramientas/logos.py madera meta --suelto`). Una placa con el nombre no basta. `.venv/bin/python -B herramientas/nombres.py VIDEO` dice qué nombres se quedan sin logo. Marcas hechas: chatgpt, claude, grok, perplexity, gemini, meta y manus. **Una marca nueva**: `.venv/bin/python -B herramientas/logo_nuevo.py IMAGEN MARCA` la aprende de su logo oficial en PNG (se lo pides a la persona, nunca se dibuja de memoria). Si no lo hay, se deja sin logo y se dice.
- **`rotulo=[("¿CÓMO EMPEZAR", 95), ("CON LA *IA?*", 95)]`** en el título: la promesa en mayúsculas gruesas y centrada bajo los logos; entre asteriscos, en amarillo. Lo que se dice sigue saliendo debajo.
- **Él sale de dentro de la escena.** En la escena del gancho, `puerta=dict(de=(x, y, radio), dura=.40)` si el hueco es redondo (la esfera de un reloj, una moneda) o `de=(x0, y0, x1, y1)` si es una pantalla o una caja, en tanto por uno del cuadro ya montado. Se abre desde ahí y acaba justo en el corte a la persona, y el título se va solo para no cruzarle la cara. Ejemplos en `piezas/ganchos109.py` (reloj, balanza y caja fuerte, en cartulina) y `piezas/ganchos111.py` (la montaña de tareas, en madera).
- **Juzgar un gancho sin montar el vídeo:** `.venv/bin/python -B herramientas/clip.py VIDEO HOOK 6 SALIDA.mp4 [VIDEO_YA_MONTADO]` saca los 6 primeros segundos con su sonido y, al lado, una hoja con un fotograma cada 0,2 s. Para probar otro arranque de un vídeo aprobado se hace un `videos/prueba-…/` con `Video(__file__, arregla, corte="el-original")`, `V.numero` del original y su mismo cuerpo. El original no se toca.
- **Un ruido como de micrófono contra tela** es la canción, no la voz: tan baja, de un bombo o un piano de fieltro solo quedan los golpes sordos. El motor le quita los graves (por debajo de 110 Hz) y `.venv/bin/python -B herramientas/limpias.py` ordena las canciones aprobadas de la más limpia a la que más golpea.
- **La música**, en `audio.CANCION`: −34,4 LUFS dentro de un vídeo a −14. Empezó un 10 % más baja y no se oía en el móvil.

## Los materiales que ya existen

| Material | Piezas | Ejemplos |
|---|---|---|
| Miniaturas de madera | `munecos`, `atrezzo`, `fichas`, `piscina`, `excavadora`, `laton`, `botp_robot`, `vbot_automata` | `vertical-m-200-euros-ia`, `vertical-m-100-clientes-falsos`, `vertical-m-bot-whatsapp-6-piezas`, `vertical-t1-009`, `vertical-t1-751`, `podcast-t1-003` |
| Papel recortado | `gente_papel` y `papel_mas` (18 personas, perros, bocadillos, tienda, multitud), `p200_papel`, `v003_modelos` | `vertical-t1-003`, `podcast-m-bot-whatsapp-6-piezas`, `podcast-t1-009`, `podcast-m-ia-deja-de-darte-la-razon`, `vertical-t1-009--palacio` y `partida-m-200-euros-ia--ia` (a pesar de sus nombres), `podcast-m-100-clientes-falsos` |
| Sitios y arquitectura imposible | `palacio`, `pasillos`, `archivo`, `imposible`, y `motor/sitios.py` | `partida-t1-003--ia`, `partida-m-100-clientes-falsos--ia`, `partida-m-bot-whatsapp-6-piezas--ia`, `podcast-m-200-euros-ia` |
| Agentes de IA y logos de marcas | `claudito`, `agentes`, `insignias`, `cuatro` | `vertical-t1-009` en madera, `vertical-t1-009--palacio` en papel |

`podcast-t1-003`, `podcast-m-100-clientes-falsos` y `podcast-m-200-euros-ia` son los más antiguos y abren con la cara: sirven por sus escenas, no por su arranque.

Cada pieza es una función que construye el objeto y lo devuelve, así que un vídeo nuevo empieza con todo esto hecho. Antes de construir algo, `grep -n "^def " piezas/*.py` y se mira si ya está. Lo nuevo que valga para otros vídeos se escribe en `piezas/`, no en `escenas.py`.
