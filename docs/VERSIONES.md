# Varias versiones de un vídeo

Si la persona graba dos, tres o hasta cinco arranques distintos para el mismo vídeo, sale una versión con cada uno, de la A a la E. **No comparten ni el cuerpo**: si dos se parecen, Instagram las trata como repetidas.

Con un solo arranque no hay nada que hacer: sale la A, sin espejo y a su velocidad.

## Qué cambia en cada una

Lo decide una receta por número de vídeo y letra: `(número - 1 + letra) % 5 + 1`. El número se apunta en `numeros.json`: `{"mi-video": 1}`. Sin apuntar, es el 1 y la A sale limpia. `.venv/bin/python -B motor/multiplica.py VIDEO` enseña lo que lleva cada una.

| | Qué hace |
|---|---|
| **Arranque** | Otro gancho, con su título y, si se puede, otra escena en el segundo 0 |
| **Espejo** | Se voltean la persona y las escenas. La letra se pinta después, al derecho |
| **Saturación** | De 0,92 a 1,24 |
| **Velocidad** | De 1,00 a 1,12. Voz, letra y sonidos van con la imagen. La canción, a la suya |
| **Primer fotograma** | Se quitan de 0 a 2, para que ninguna empiece en el mismo |
| **Pausas** | Cada una pierde de 0 a 4 fotogramas, distintos en cada versión. Ninguna palabra se toca |
| **Encuadre** | De la persona y de las escenas, uno abierto, uno medio y uno cerrado que se van turnando |
| **Canción** | Distinta en cada una. La C va sin canción (o la que diga `V.callada`) |

`V.receta = 2` en el guion fuerza una receta. Sirve para una sola versión que no tenga que parecerse a otra ya publicada.

## Paso a paso

1. **Primero la A sola**, con `./maqueta saca VIDEO 1`, y que la vea. Lo aprobado no se vuelve a tocar.
2. **Lo que se lee dentro de las escenas.** En `V.se_lee` del guion van las que llevan placas, letreros, cifras o gráficas. Las que llevan placas se miden con `.venv/bin/python -B motor/carteles.py VIDEO`: así se voltean y el cartel se sigue leyendo. Las gráficas que suben y los relojes no se voltean, dirían lo contrario.
3. **Antes de pintar**, `.venv/bin/python -B herramientas/simula.py VIDEO SALIDA.jpg` dice cuánto se van a parecer.
4. **Se pinta**: `./maqueta saca VIDEO`, que saca todas y no repite las que no han cambiado. Con varios vídeos a la vez está la cola, `./tanda` (sus órdenes, sin nada detrás): va en segundo plano, deja la A en `salida/VIDEO/primera` y **se queda esperando** a `./tanda ok VIDEO "sus palabras"` para hacer las demás. Con un solo vídeo no se usa.
5. **Se mira la hoja**: `.venv/bin/python -B herramientas/mira_multi.py VIDEO SALIDA.jpg`, siete instantes en todas las versiones.
6. **Se mide**: `.venv/bin/python -B jueces/multiplica_bien.py VIDEO` compara lo exportado con lo que tocaba, y `.venv/bin/python -B jueces/parecido.py VIDEO` lo que se parecen: la media, por encima de 26, y la pareja más próxima, por encima de 17.
7. **Lo mira un agente que no ha hecho el vídeo**, con esta lista: rótulos tapados por los botones de Instagram o cortados por el borde, texto al revés, letra encima de la barbilla, encuadres casi iguales en la misma escena, la canción que toca, −14 LUFS y pico por debajo de −1 dBTP.

## Arreglar una sola escena

```bash
herramientas/parcial.sh VIDEO cuerpo/ESCENA 1.0 3 4 5
```

Esa escena deja de acercarse (1.0) y se repintan solo las versiones C, D y E.

## Lo que nos ha pasado

- **Escenas enteras sin voltear.** Un vídeo con placas en 20 de 21 escenas salía igual en las cinco. Para eso está `motor/carteles.py`.
- **Un «700 €» sin el símbolo.** La cámara se acercaba y el final se salía. Se ve solo en la última foto de la escena.
- **Versiones que se cruzan.** Con poco zoom, una que entra y otra que sale coinciden a mitad de escena. Por debajo de 1,12, cada una se queda quieta en su encuadre.
- **Una versión antigua colada en la entrega.** Si un pintado falla, `saca` se niega a usar lo de la vez anterior.
