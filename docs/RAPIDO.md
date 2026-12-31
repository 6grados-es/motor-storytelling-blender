# Que vaya rápido

Medido en un MacBook con M5 y 16 GB; de Windows, lo que se sabe está al final. Lo que hacía lento el día no era el ordenador, era el orden.

## Lo que tarda cada cosa

| Paso | Cuánto |
|---|---|
| Escribir el guion y construir las escenas de un vídeo | Lo más largo. Se hace con un agente por vídeo, varios a la vez |
| Rodar una escena en el Mac | De 1,7 a 3,6 s por foto. Un vídeo entero son de 700 a 1.000 fotos |
| Rodarla en una RTX 4090 alquilada | Unos 0,4 s por foto con diez escenas a la vez. Un vídeo, de 5 a 7 minutos y unos 5 céntimos. Antes eran 0,2, pero algún muñeco salía negro (`GUIA.md`, fallos) |
| Pintar una versión | De 65 a 150 s |
| Cerrarla (sonido y comprobaciones) | 20 s, a la vez que se pinta la siguiente |

## El orden, siempre este

1. **Todos los guiones y escenas a la vez**, un agente por vídeo, hasta tener la hoja de fotos de cada uno aprobada por ti. Las hojas salen en la gráfica del Mac y hacen cola: mejor una con muchas escenas que muchas con una.
2. **Se rueda todo junto y de una vez.** Si son más de dos o tres vídeos, en la gráfica alquilada (`GRAFICA-ALQUILADA.md`). Se alquila cuando ya está todo aprobado, no antes: cobra desde que se enciende.
3. **Primero la A de todos.** `./tanda VIDEO…` las saca una detrás de otra en `salida/VIDEO/primera`, y se enseña cada una en cuanto sale. Va en segundo plano y se queda esperando a cada `./tanda ok VIDEO "sus palabras"` para hacer las demás versiones. Con un solo vídeo, `./maqueta saca` y ya está. Con este orden salieron ocho en quince minutos. Haciendo antes las cinco versiones de cada vídeo no salía ninguna.
4. **De la B a la E, solo de lo aprobado.** Las saca sola la misma orden en cuanto se apunta el OK.
5. **Se revisan las versiones mientras se pinta el siguiente.**

## Lo que no se toca sin medir

- **Las cuentas pesadas van en C** (`motor/nativo.m`). De 5 a 18 fotogramas por segundo, con la misma imagen.
- **Una versión a la vez, con cinco procesos.** El procesador ya va al 80 %. Dos versiones a la vez compiten por la memoria.
- **Un solo Blender a la vez en el Mac.** Rodar usa la gráfica y pintar el procesador: esas dos cosas sí van juntas.
- **La A aprobada no se vuelve a pintar nunca.** Se guarda tal cual y de ahí va a la entrega.
- **Cambiar solo la música no repinta:** se vuelve a lanzar `./maqueta saca VIDEO 1`, que se queda con la imagen y rehace el sonido, menos de un minuto.
- **Un fallo en una escena no obliga a rehacer el vídeo.** `herramientas/parcial.sh VIDEO cuerpo/ESCENA 1.0 3 4` repinta solo esas versiones.
- **Nada de experimentos con una tanda en marcha.** El motor se congela y las mejoras van después, en una copia.

## El ordenador

- **Enchufado y con el modo de energía en automático o alto.** En batería entra en ahorro y va más lento.
- **Un solo chat pintando.** Otro motor a la vez le quita un 30 %.
- **Memoria libre por encima del 35 %** para rodar. Lo que más ocupa son Chrome y las apps que nadie usa. El motor espera si no hay y corta antes de ahogar el Mac.
- **8 GB libres en el disco**, como mínimo. Lo que pesa, a un SSD.
- **Si algo lleva una hora sin avanzar, se para.** No se le echan más horas.

## Retocar en otro editor

El fichero de `salida/VIDEO/entrega` ya está acabado y se puede publicar tal cual. Si la persona quiere tocarlo a mano en Edits, CapCut o el editor que use, lo importa como un vídeo normal. No hace falta para nada de lo que hace el motor.

## En Windows

- **Con tarjeta NVIDIA** el corte y el rodaje van en ella. No está medido todavía en un PC de verdad: apunta aquí lo que tarde el primero.
- **Sin tarjeta NVIDIA**, medido en un ordenador de cuatro núcleos (31-12-2026): elegir las tomas de un minuto de grabación, 49 minutos (180 escuchas de unos 16 segundos), con los mismos planos que en un Mac. Recortar la silueta, de 1,5 a 2 fotogramas por segundo. Díselo a la persona antes de empezar, y propón un bruto corto, sin tomas de sobra.
- Todo lo oído queda guardado: si se corta la luz o se cierra Claude, repetir la orden sigue por donde iba.
- Pintar va sin las cuentas en C (`motor/nativo.m` es de Mac): la misma imagen, unas tres veces más despacio.
