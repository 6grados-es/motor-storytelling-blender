# El corte, sin fallos

Es lo primero y lo que más se nota si sale mal. Este corte ha pasado por decenas de vídeos de personas distintas y cada fallo que tuvo se convirtió en un caso de `corte/pruebas_corte.py`, para que no vuelva.

## La idea

Quien edita bien corta **mirando la onda, no la transcripción**. Si la voz va seguida, no se ha equivocado. Si se equivoca, para y vuelve, y se ve un silencio. La transcripción miente en los segundos (hasta casi uno) y «arregla» las frases: escribe una vez lo que se dijo dos.

1. **La onda parte la grabación de silencio a silencio** (`onda.py`). El umbral sale de cada grabación, así que da igual el micro. Un borde nunca cae dentro de una palabra: se dejan 0,03 s antes de la voz y 0,05 después.
2. **Cada trozo se oye suelto, y también con sus vecinos** (`escucha.py`, Whisper large-v3 en el propio ordenador). Suelto se oyen los trabones que la frase entera esconde. Junto se entienden las palabras cortas.
3. **Claude elige números de trozo, nunca segundos** (`tramos.py`). Por eso no puede partir una palabra ni meter un silencio. Gana siempre la última vez que se dijo algo entero.
4. **El código revisa lo elegido** y vuelve a preguntar lo que ve raro, hasta tres veces: algo dicho dos veces, una toma mejor más adelante, media frase fuera, una muletilla suelta, un gancho en el sitio de otro.
5. **Se quitan arranques en falso y muletillas** solo donde hay un sitio limpio, comprobándolo de oído. Si no lo hay, no se toca y se dice.
6. **Se vuelve a oír el corte entero, ya hecho,** y se compara palabra a palabra con lo elegido (`revisa.py`).

## Cómo se usa

```bash
./maqueta corta mi-video --bruto "/ruta/IMG_1234.MOV" --guion guion.txt --pista "Claude, WhatsApp, Marta"
```

- `--guion`: un texto con una frase por línea. La primera es el gancho. Si hay varios arranques, `Hook 1: …`, `Hook 2: …`, y luego el cuerpo. Sin guion, lo saca de lo que se dice y lo deja en `cortes/mi-video/guion.txt`. **Léelo**: si ahí hay un error, el corte lo hereda.
- `--pista`: los nombres propios y marcas que se dicen, para que los oiga bien.
- `--bruto A.MOV B.MOV`: varias grabaciones, en orden.
- `--seco`: solo el plan. Tarda la mitad y sirve para ver si ha elegido bien.
- `--ya-cortado`: el vídeo ya viene editado y solo hay que montarle las escenas.

Lo que deja en `cortes/mi-video`:

| | |
|---|---|
| `corte-revision.mp4` | El corte solo. **Lo primero que se le enseña a la persona** |
| `corte.txt` | Qué trozos entran, qué se ha quitado, los MAL y las dudas |
| `tramos-oidos.txt` | Todos los trozos con su número. Los que entran llevan `*` |
| `eleccion.json` | La elección. Se corrige aquí |
| `revision-corte.txt` | Lo que ha salido al volver a oírlo |

## Si te deja una pregunta

Cuando no puede hablar sola con Claude, la orden para con el código 3 y dice qué fichero leer y dónde contestar. Lo lees entero, contestas **solo el JSON que pide** y lanzas la misma orden. Puede preguntar dos o tres veces: la segunda ya va con lo que el código ha visto mal en la primera. Al contestar:

- La última vuelta completa gana, aunque una anterior se parezca más al guion.
- Ante la duda, entra. Quitar de más es peor que quitar de menos.
- Un trozo corto en medio de una frase que entra es parte de ella.

## Corregirlo a mano

Se abre `eleccion.json`, se cambian los números mirando `tramos-oidos.txt` y se lanza:

```bash
./maqueta corta mi-video --eleccion
```

- Quitar algo de dentro de un trozo: `"recortes": [{"tramo": 14, "quita": "¿vale?", "lado": "final", "por": "muletilla"}]`. Solo del principio o del final.
- Alargar un borde: `"alarga": [{"tramo": 2, "lado": "final", "segundos": 0.3}]`. Vale `principio` o `final`, un segundo como mucho.
- **Un trabón que solo se ve al final, ya montado**: `V.quita = [(desde, hasta)]` en el guion del vídeo, en segundos del corte. Quita imagen y voz a la vez y no obliga a grabar nada. Los segundos los traduce `.venv/bin/python -B herramientas/oye.py VIDEO 1 DESDE HASTA`: se le dan los del vídeo acabado y a `V.quita` va la columna «del tramo».

## Qué significa cada MAL

| MAL | Qué pasa | Qué se hace |
|---|---|---|
| VOZ CORTADA | Un plano entra o sale en medio de la voz | No debería pasar. Se quita ese recorte de `eleccion.json` |
| SILENCIO | Más de 0,6 s callado dentro de un plano | Se parte en dos trozos, o se elige otra toma |
| AIRE EN EL CORTE | El plano empieza antes de hablar o acaba después | Otra toma, o se deja si es una respiración que va bien |
| PLANO CORTO | Menos de 0,41 s: se ve como un parpadeo | Se une con el de al lado o se quita |
| FRASE REPETIDA, ARRANQUE EN FALSO | Se oye dos veces | Se quita la primera |
| SE OYE DISTINTO | Lo que suena no es lo elegido, tres palabras o más | **Se oye ese segundo.** A veces es el oído y a veces un trozo que sobra o falta |
| FINAL PERDIDO | La última palabra de un trozo no se oye: casi siempre se dijo muy bajito y el borde se la come | Se alarga ese borde (arriba) y se vuelve a oír. Si estaba, se deja |
| NO ESTÁ GRABADO | El guion lo dice y la persona no | Se le dice a la persona. No se inventa |

Una **nota** de una o dos palabras suele ser el oído escribiendo distinto («son risas», «sonrisas»). Se mira por encima.

## Lo que ya nos pasó

- **La transcripción se come los trabones.** «Cada vino en… cada vino vendido por la web» salía escrito una sola vez. Por eso cada trozo se oye suelto y también a los dos lados de cada parón.
- **La bocanada de aire de antes de hablar** pasaba por voz y el plano empezaba hasta 0,8 s antes. Ahora se busca la voz plena y el punto más bajo antes de ella.
- **Los nombres mal escritos.** El oído ponía «idea» por «IA». Los nombres y las siglas van ahora como en el guion si se parecen. Lo demás se queda como suena, por si la persona se sale del guion, y sale un OJO con el segundo: míralo.
- **La última palabra, dicha muy bajito.** «Salga bien» se quedaba en «salga» y pasaba por una nota. Ahora es un MAL.
- **Las eses finales** se cortaban al quitar el aire. Se dejan 0,18 s para la «s», la «f» y la «p» flojas.
- **El «¿vale?» de en medio de una frase** no lo veía nadie, porque al oír la frase entera desaparece. Se buscan las palabras sueltas entre dos silencios cortos.
- **Lo que está a medias al final de un trozo** («compártelo con quien creas que le…»). Si queda voz detrás de la última palabra oída, se oye ese final suelto.
- **Un ruido tomado por palabra.** Whisper escribe «Gracias.» o «No.» cuando oye un golpe. Lo que no suena con ninguna frase y no está en el guion, fuera.
- **La primera palabra perdida** al oír demasiado justo («Casi acusamos» salía sin «Casi»). Se oye con 0,2 s más por cada lado, sin mover el corte.
- **Insistir no es repetir.** «Horas y horas», «nunca, nunca», «sí, sí, ahora te lo mando» se quedan.
- **La respuesta de antes de empezar** («Sí, vale, lo digo ya») se colaba como primera frase del cuerpo. El cuerpo empieza en lo primero que dice del guion.
- **Un golpe de efecto encima de una palabra floja la tapa.** Se comprueba transcribiendo la mezcla final, y se arregla cortando la música ahí con `("silencio", cuándo, 0.8)` y bajando el golpe.
