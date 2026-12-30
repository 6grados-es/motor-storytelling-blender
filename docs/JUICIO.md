# Cómo se juzga un vídeo de este motor

El listón son los vídeos de `referencia/`. La pregunta de fondo: puesto en el móvil al lado de uno de ellos, ¿parece del mismo nivel o parece una prueba?

Se juzga MIRANDO el vídeo: fotogramas a tamaño real, los cortes uno a uno y la mezcla medida. Nunca el código ni el guion. Cada fallo lleva versión, segundo, qué se ve, gravedad y el arreglo exacto. Ante la duda, falla.

**Gravedad.** GRAVE: quien sale en el vídeo lo vería y no lo publicaría. MEDIO: se nota si te fijas. LEVE: mejora. El vídeo pasa con 0 graves y 0 medios.

## 1. Imagen (cada escena)
- ¿Parece una foto de algo real hecho a mano, o un dibujo 3D? Plástico, bordes afilados, ruido, manchas del limpiador de ruido, texturas estiradas, objetos que flotan, se cruzan o no apoyan: GRAVE.
- Se entiende en medio segundo y en el móvil qué es y qué tiene que ver con lo que se dice en ese instante. Si hace falta explicarlo: GRAVE.
- Un solo mundo en todo el vídeo: el mismo material, la misma luz, los mismos personajes con la misma ropa.
- Lo importante no cae bajo los botones de Instagram ni fuera del cuadro. No queda medio cuadro vacío sin motivo.
- El fondo oscuro no se come el objeto. Los colores se distinguen entre sí, no va todo del mismo naranja.

## 2. Movimiento y montaje
- Nada quieto más de unos 3 segundos. Dentro de cada escena pasa algo, con peso: cae, se posa, rueda, se enciende.
- El gesto importante cae en su palabra, no antes ni después (2 fotogramas de margen).
- Sin saltos, parpadeos, objetos que aparecen de golpe, cámara que tiembla ni fotogramas repetidos.
- La persona y la escena se reparten el vídeo más o menos a medias. Planos de 1 a 5 segundos. Ninguno de menos de medio segundo.
- El cambio de persona a escena es un corte limpio, en la palabra. Dos encuadres seguidos de la persona cambian de tamaño lo bastante para que no parezca un tirón.

## 3. Persona
- La silueta: sin halo, sin mordiscos en pelo, manos o gafas, sin bailar entre fotogramas. El micro y la mesa no se desenfocan a trozos.
- La piel, natural y la misma en todas las tomas. Nada le tapa la cara. La cabeza no se corta.
- No se altera su cara ni su cuerpo: solo encuadre, luz y color.

## 4. Letra
- Lo que promete la primera frase, en cuatro palabras como mucho, grande desde el fotograma 0, sin tapar la cara, legible de un vistazo.
- Cada palabra entra cuando se dice. Coincide con lo que se oye. Sin faltas: Claude, Haiku, Sonnet, Opus, Fable, IA, tildes, signos de apertura.
- No se escribe nada que no se diga. Dentro de la zona segura: y de 250 a 1670, x de 60 a 1020 hasta y 880, de 60 a 900 desde ahí.
- Se lee sobre cualquier fondo. No pisa el objeto importante de la escena. Dos bloques no se pisan nunca.
- Ninguna palabra suelta y sin fuerza ("de", "que", "y") se queda sola en pantalla.

## 5. Sonido
- La voz se entiende entera, sin cortes a media palabra ni saltos de volumen entre el hook y el cuerpo.
- Cada sonido corresponde a lo que se ve y cae con el golpe. Ninguno molesta ni tapa una palabra. Dos iguales seguidos, no.
- La canción acompaña, no se hunde a mitad ni acaba en seco. La versión C no lleva canción. −14 LUFS, pico por debajo de −1 dBTP.

## 6. Corte
- Ninguna palabra partida, ninguna frase dos veces, ningún trabón, ninguna muletilla suelta, ningún silencio de más de 0,6 s.
- Lo que se oye en el vídeo acabado es lo que se aprobó en el corte, palabra a palabra. Se comprueba transcribiendo el fichero final, con la música puesta.

## 7. Entrega
- 1080x1920, 30 fotogramas, H.264 High, y todas las comprobaciones de `saca` en BIEN.
- Si hay varias versiones, no se parecen entre sí (`VERSIONES.md`).

## Dos que se olvidan
- Más de cuatro palabras en el título o más de tres a la vez en pantalla: GRAVE.
- El vídeo entero, un solo material. Dos mezclados: GRAVE.
