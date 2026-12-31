# Motor storytelling Blender

Le das a Claude un vídeo tuyo en bruto, hablando a cámara, y te devuelve un vídeo vertical acabado. Él lo corta, quita los trabones, construye en 3D una escena para cada idea, pone la letra palabra a palabra, los sonidos y la canción, y lo compara con los vídeos de `referencia/` hasta que está a la altura.

Mira primero uno de [`referencia/`](referencia/): `papel-1.mp4`, `madera-1.mp4` o `palacio-1.mp4`. Así es como queda, y encima le pones tú la canción.

![Un vídeo hecho en madera, una foto cada medio segundo](referencia/hojas/madera-1/hoja-1.jpg)

## Qué necesitas

| | En Mac | En Windows |
|---|---|---|
| **El ordenador** | Con chip de Apple (M1 o más nuevo), macOS 14 o más y 16 GB de memoria. Los Mac con Intel no valen: Blender ya no funciona en ellos | Windows 10 u 11 de 64 bits, 16 GB de memoria y una **tarjeta gráfica NVIDIA RTX**. Sin ella funciona, pero tarda muchísimo más |
| **Claude Code** | La aplicación de Claude, con un plan que incluya Claude Code. Es quien edita | Lo mismo, y además [Git para Windows](https://git-scm.com/downloads/win), gratis |
| **Blender** | Gratis. Lo instala Claude contigo | Gratis. Lo baja Claude a esta carpeta |
| **Sitio** | 15 GB para instalar y de 5 a 10 más por cada vídeo. Vale un disco externo | 20 GB, y lo mismo por vídeo |

La versión de Windows es nueva (diciembre de 2026). Está probada en un Windows limpio, y corta igual que en un Mac, pero todavía no con una tarjeta NVIDIA delante. Sin tarjeta, solo el corte lleva unos 50 minutos por cada minuto que grabes. Si algo falla, díselo a tu Claude, que tiene aquí todo lo necesario para arreglarlo.

**No hace falta Edits, CapCut, Premiere ni ninguna otra aplicación.** Tampoco cuentas ni pagos aparte de tu plan de Claude.

## Instalar, una sola vez

1. Descarga esta carpeta: arriba a la derecha, botón verde **Code**, **Download ZIP**. Ábrelo y mueve la carpeta a tu **carpeta personal**: en Mac, la que tiene el icono de una casita; en Windows, `C:\Users\tu-nombre`. Mejor ahí que en Documentos o en el Escritorio, que muchas veces se copian solos a iCloud o a OneDrive, y tus grabaciones ocupan mucho.
2. Abre la aplicación de **Claude**, entra en **Code** y elige esa carpeta.
3. Escribe: **«prepara este ordenador»**.

Claude te explica qué va a instalar y lo hace. En algún momento puede pedirte que pegues una línea en la aplicación Terminal o que escribas la contraseña de tu ordenador. La contraseña la escribes tú, nunca se la des a nadie, tampoco a Claude. Tarda de 10 a 40 minutos y termina diciendo **LISTO**.

## Editar un vídeo

Escribe **«edita este vídeo»** y arrastra el fichero. Si tienes el texto que leíste, pégalo también: ayuda, pero no hace falta.

1. En unos minutos te enseña **el corte**, sin nada encima. Míralo bien: es el mejor momento para cambiar algo.
2. Con tu OK, construye las escenas, las graba y monta el vídeo. Son unas horas, casi todas de tu ordenador trabajando solo. Déjalo enchufado y con la tapa abierta.
3. Te enseña **el vídeo acabado**. Le dices qué cambiarías, con tus palabras y el segundo, y cambia solo eso.

Lo que le corrijas se lo apunta para los siguientes.

El manual completo, con consejos para grabar y qué hacer si algo falla, está en [`MANUAL.md`](MANUAL.md).

## De quién es cada cosa

Puedes usar el motor para tus vídeos y pasarle este enlace a quien quieras. No lo revendas. Los vídeos de `referencia/` son de la persona que sale en ellos y solo sirven para comparar: no se vuelven a publicar ni se usa su cara o su voz. Las letras de `tipos/` son libres, con su licencia al lado. Los objetos y texturas 3D son de Poly Haven, libres. En Windows, la silueta la recortan MODNet (licencia Apache 2.0) y YuNet (MIT), que se bajan al instalar. Los logos son de sus marcas. Las canciones las pones tú.
