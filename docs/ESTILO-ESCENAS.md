# Cómo se ve una escena de este motor

B-roll hecho a medida que EXPLICA con una imagen lo que se está diciendo. Parece rodado con una cámara de cine sobre una mesa, de noche, con una sola lámpara.
**Mira antes las hojas de `referencia/hojas/`, las del material que vayas a usar.** Ese es el listón: parece una FOTO.

1. **Una idea por plano.** Un objeto o un grupo que se entiende en medio segundo, en el móvil. Lo demás, vacío y oscuro.
2. **Materiales de verdad.** Madera torneada, cartulina con canto y fibra, latón, cristal, cuero, hormigón, agua. Nada de plástico liso, ni bordes perfectos y afilados, ni colores de videojuego. Todo borde lleva bisel; todo objeto grande, alguna irregularidad pequeña (giros de 1 a 3 grados, tamaños que varían un 3 %).
3. **Tamaño real en metros.** Un muñeco mide 0,055 a 0,08. Las sombras y el desenfoque dependen de eso.
4. **Un solo mundo por vídeo**, el de su base (abajo, «Las herramientas»). Colores apagados y uno solo vivo.
5. **Cámara**: 60 a 100 mm, f 2.8 a 4.5, casi quieta, con un empuje lento (un 3 a 8 % en todo el plano) o un lateral de 1 a 2 cm. El movimiento lo pone el objeto. Nada queda quieto del todo más de tres segundos.
6. **Movimiento con peso**: los objetos caen, se posan y rebotan muy poco; se desplazan con arranque y frenada; nada aparece por arte de magia ni crece desde cero salvo que sea un desplegable de papel que se levanta.
7. **Encuadre vertical 9:16** (1080x1920). Lo importante, entre el 13 % y el 82 % de la altura y entre el 6 % y el 90 % del ancho. Hay que dejar una zona tranquila para la letra: por defecto alrededor del 60 a 66 % de la altura, o arriba entre el 15 y el 30 %.
8. **Letra dentro de la escena**: solo palabras que se dicen (nombres de los modelos, cifras). Impresa en cartulina, grabada o de madera, nunca flotando. Serif itálica para nombres (Georgia Italic).

# Las herramientas

**Cómo se escribe una escena.** Es una función de `escenas.py` que recibe `c`. Todo en metros: el fondo hacia +y, arriba +z y la cámara en −y. Lo que lleva siempre:

1. **La base**, la misma en todo el vídeo. En papel, `plato_papel()` de `piezas/gente_papel.py`. En madera, `mesa_nogal()` de `piezas/mesa.py`. En palacios, `sala()` de `piezas/palacio.py`. Para probar algo suelto, `plato("nogal")` de `taller`.
2. **Las cosas**, con funciones de `piezas/` que construyen el objeto y lo devuelven.
3. **El gesto, clavado a la voz.** `c.dura` son los segundos que dura la escena y `c.en("palabra", si_no=.8)`, el segundo en que se dice. `clave(objeto, segundo, location=…, rotation_euler=…)` pone una clave y `ritmo(objeto)` suaviza el movimiento.
4. **La cámara**, al final: `rodada(c, (.02, -.42, .14), (0, 0, .03), 72, 5, empuje=.05)`, dónde está, a dónde mira, lente, diafragma y cuánto se acerca.

Lo más corto para aprenderlo: abre `ejemplos/vertical-t1-003/escenas.py` (papel), `ejemplos/vertical-m-200-euros-ia/escenas.py` (madera) o `ejemplos/partida-t1-003--ia/escenas.py` (palacios) y mira a la vez su hoja en `referencia/hojas/`.

- `motor/taller.py`: todo lo que hace falta (materiales, torno, recorte de cartulina, cajas con bisel, `trae()` para los modelos libres, `foco`, `camara`, `plato`, `clave` para animar). LÉELO ENTERO antes de escribir. Blender 5.3: las acciones van por capas, usa `curvas()` y `ritmo()`.
- `piezas/munecos.py`: el muñeco de madera, su madera y el rótulo. Es el ejemplo de cómo se escribe una pieza: función que construye, pega todo a un padre vacío y lo devuelve.
- Objetos y texturas libres (Poly Haven, CC0), ya bajados en `activos/`; más con `.venv/bin/python -B motor/activos.py modelo|textura|luz NOMBRE…`. El catálogo está en [polyhaven.com](https://polyhaven.com). De ningún otro sitio. Si una pieza pide un modelo que no está, el error dice cuál: se baja igual, con `modelo`.
- Ver lo que haces: `./maqueta prueba piezas/X.py prueba_algo 0 .5 1` monta la función `prueba_algo(c)` (c.dura en segundos, c.n fotogramas) y deja una hoja en `piezas/_pruebas/`. ANCHO=360 MUESTRAS=24 para ir rápido (unos segundos); ANCHO=720 MUESTRAS=48 para juzgar el acabado. Solo corre UN Blender a la vez en todo el Mac: la orden hace cola sola, así que agrupa cambios y no lances pruebas por lanzar. Nunca llames a Blender por tu cuenta.
- Una foto de 720x1280 tiene que tardar menos de 5 segundos. Muchos objetos iguales: comparten malla (`D.objects.new(n, malla)`), nunca miles de mallas distintas.

9. **Se ve lo que se dice, tal cual.** «Bájate la aplicación al portátil»: un portátil y el logo entrando en él. Nada de metáforas que haya que explicar.
10. **Poca letra.** Una o dos palabras a la vez, tres como mucho. El título del arranque, cuatro.
11. **Nada cae del cielo por costumbre.** Que rueden, se abran, se enciendan, crezcan o las empuje alguien.

# Si el camino es de sitios (reales o imposibles)
- Escala de verdad: una puerta 2,1 m, una persona 1,75, una moneda gigante lo que haga falta. Módulo `motor/sitios.py`: `sitio()` mete la cámara dentro de un lugar real (antes hay que bajarlo: `.venv/bin/python -B motor/activos.py sitio ballroom`; los nombres, en `SITIOS`), `ventana()` la luz de lado, `camina()` la cámara que avanza.
- Cámara de 22 a 35 mm, f 2 a 5.6, recta y centrada, a la altura de los ojos o muy baja. Avanza de 0,3 a 1,2 metros en el plano, sin girar.
- Simetría y punto de fuga en el centro. Lo que asombra es la repetición y el tamaño.
- La luz entra por un sitio y deja la mitad en sombra. Aire con algo de bruma si no encarece la foto.
- Pared, techo y suelo llevan textura, juntas, zócalo o moldura. Una caja lisa no es un edificio.
