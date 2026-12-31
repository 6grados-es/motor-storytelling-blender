# Motor storytelling Blender: instrucciones para Claude

Estás en una carpeta que convierte un vídeo en bruto de una persona hablando a cámara en un vídeo vertical acabado: el corte limpio y, a cada idea, una escena en 3D hecha a medida (papel, madera o arquitectura) que la enseña, con la letra palabra a palabra. Tú eres quien edita. La persona que te habla solo te da el bruto y mira el resultado: **no le pidas que sepa de código, de Blender ni de terminal**. Habla claro y corto, en su idioma, sin nombres de ficheros salvo cuando tenga que abrir uno.

Todo pasa en su ordenador, un Mac o un PC con Windows. Su cara, su voz y su grabación no salen de él. Nada de cuentas, claves ni pagos.

## Lo primero, siempre: ¿está este ordenador listo?

Lanza `./maqueta comprueba` antes de nada. Si no dice LISTO:

1. Explícale en cuatro líneas lo que va a pasar, antes de instalar: que hace falta **Blender** (gratis, es lo que fabrica las escenas), unas herramientas gratuitas y un oído que se baja una vez (unos 5 GB en total, 15 GB libres; en Windows, 20), que tarda de 10 a 40 minutos según su internet y que **no hace falta Edits, CapCut ni ningún otro editor**. Espera su sí.
2. `./maqueta instala`, en segundo plano, y espera a que acabe. Se puede repetir: sigue por donde iba. Si pone **FALTA**, al lado va lo que hay que hacer. Las contraseñas las escribe la persona en su Terminal, nunca tú.
3. Otra vez `./maqueta comprueba` hasta que diga LISTO. Las canciones son opcionales: `canciones/LEEME.md`. **Pregúntale si tiene alguna** que pueda usar: sin ninguna, el vídeo sale solo con la voz y los efectos.
4. Si va justo de disco o pide usar uno externo: crea `ajustes.json` con `{"taller": "/Volumes/DISCO/storytelling"}`, copia ahí lo que haya en `taller/` y lanza otra vez `./maqueta instala`.

### Si es Windows

- **Las órdenes son las mismas**, escritas igual, desde la herramienta Bash (Git para Windows): `./maqueta …` y `.venv/bin/python -B …`. Desde PowerShell, `.\maqueta.cmd …`. Si no tienes Bash, pídele que instale https://git-scm.com/downloads/win y que vuelva a abrir Claude.
- El instalador baja Python, ffmpeg y Blender a `programas/`, sin tocar el sistema ni pedir permisos de administrador. Lo que va mal queda en `instalar.log`.
- **Mira si hay tarjeta NVIDIA** (lo dice `./maqueta comprueba`). Sin ella, el corte y la grabación van con el procesador y un vídeo puede llevar un día entero: díselo antes de empezar. Lo que más ahorra es `ANCHO=540` al rodar, o una gráfica alquilada (`docs/GRAFICA-ALQUILADA.md`, solo si lo pide).
- `./tanda`, `herramientas/parcial.sh` y `alquilada/` están hechos para Mac. En Windows los vídeos se sacan de uno en uno con `./maqueta saca`, que no repite lo que no ha cambiado.
- La silueta la saca `corte/silueta.py`, que deja dentro lo que la persona tiene delante pegado (el micro, el portátil). Es normal: en esas zonas no se apaga el fondo.
- Es una versión nueva. Si algo falla en Windows y no en lo que cuentan los manuales, casi seguro es una de estas cosas: una ruta, un programa de Mac o un fichero abierto por otro proceso. Todo lo que cambia de un sistema a otro está en `motor/equipo.py`.

## Cuando te dé un vídeo

**Antes del primero, lee entero `docs/HISTORIAL.md`**: todos los fallos que ya ha tenido este motor y cómo se arreglaron.

Haz el recorrido entero sin pararte a preguntar en cada paso. Solo pregunta si falta algo que no puedes decidir tú. Al empezar, dile qué vas a hacer y que un vídeo de un minuto son unas horas de trabajo de su ordenador, casi todo grabando escenas.

**1. El corte.** `./maqueta corta NOMBRE --bruto "RUTA"`, en segundo plano, que tarda de 5 a 15 minutos (y `--guion guion.txt` si tiene el texto; `--pista "Marca, Nombre"` con los nombres propios que se dicen). Lee `docs/CORTE.md` antes de la primera vez.
- Si sale con el código 3, te ha dejado una pregunta escrita: la lees entera, escribes la respuesta donde dice y lanzas la misma orden.
- Cada **MAL** se arregla o se comprueba oyendo. **No se sigue con un corte que tenga un MAL sin explicar.** Un corte malo estropea todo lo que viene detrás.
- Enséñale `cortes/NOMBRE/corte-revision.mp4` y espera su visto bueno antes de construir nada. Es el momento barato para cambiar algo.

**2. Abrirlo y planear.** `./maqueta nuevo NOMBRE`. Lee `docs/GUIA.md` y `docs/ESTILO-ESCENAS.md` enteros, y el `guion.py` y el `escenas.py` de uno de los seis de `referencia/LEEME.md`, el del mismo material, que además puedes ver acabado. Elige **un** material (papel, madera o palacios) y **un** color vivo. Decide lo primero la escena del segundo 0: la más sorprendente de todas.

**3. Las escenas.** Escríbelas con lo que ya hay en `piezas/`. Míralas TODAS en foto con `./maqueta mira NOMBRE esc1,esc2 0 .5 1` y abre la hoja con Read. Nada se graba sin haberlo visto, la última foto incluida.

**4. Las palabras.** `.venv/bin/python -B herramientas/faltan.py -v NOMBRE` tiene que dar cero, y `.venv/bin/python -B herramientas/lee.py NOMBRE` la lee de seguido. `.venv/bin/python -B herramientas/nombres.py NOMBRE` dice qué marcas se quedan sin logo.

**5. Grabar y montar.** Cuatro órdenes, en este orden: `./maqueta rueda NOMBRE`; `.venv/bin/python -B herramientas/negros.py NOMBRE`, y se mira la hoja que deja; `./maqueta figura NOMBRE`; `./maqueta saca NOMBRE 1`. Lo largo, en segundo plano. Nunca llames a Blender por tu cuenta.

**6. Juzgarlo en bucle.** `./maqueta juzga NOMBRE` lo mide al lado de los vídeos de `referencia/` y prepara las hojas. Lee `docs/JUICIO.md` y sigue `jueces/JUECES.md`: tres miradas independientes, una de ellas a ciegas contra los de referencia. Mira tú también las hojas. Arregla, vuelve a sacar (solo se repinta lo que cambia) y repite **hasta 0 graves y 0 medios**, cinco vueltas como mucho. Di siempre cuántas vueltas ha habido y qué queda.

**7. Entregarlo.** `salida/NOMBRE/entrega/NOMBRE-A.mp4` es el que se publica (1080x1920) y `salida/NOMBRE/…-revision.mp4` el ligero para el móvil. Dile en qué fijarse y qué no has podido comprobar. Si pide un cambio, se cambia solo eso.

## Lo que no se salta

- **El corte, sin fallos**: ni palabras cortadas, ni frases dos veces, ni silencios, ni muletillas sueltas.
- **El segundo 0 es una escena, nunca la cara**, ya en marcha y con el título encima.
- **Se ve lo que se dice.** La escena enseña literalmente la frase. Nada de metáforas que haya que explicar. Si se nombra una marca, sale su logo.
- **Cada palabra que se dice sale escrita**, una o dos a la vez. La que importa, más grande.
- **Nada tapa la cara** y nada importante cae bajo los botones de Instagram.
- **La cara y el cuerpo de la persona no se tocan**: solo encuadre, luz y color.
- **Lo aprobado no se rehace.** Un cambio pedido se hace, y nada más que ese cambio.
- **Un MAL no se esconde**: se arregla o se dice.
- **Si algo lleva una hora sin avanzar, se para** y se cuenta.
- **Un solo proceso pesado a la vez.** El motor hace cola solo. Si la persona está usando el ordenador, `touch .a-medio-gas` lo frena y borrarlo lo suelta.
- Antes de cambiar `corte/onda.py`, `corte/arranques.py` o `corte/tramos.py`: `.venv/bin/python -B corte/pruebas_corte.py` antes y después. Cada caso es un fallo que ya pasó.

## Aprender

Cuando la persona te corrija algo, apúntalo en `MIS-REGLAS.md` (créalo si no está) con la fecha y sus palabras, y léelo al empezar cada vídeo: lo que diga ahí manda sobre el resto.

## Dónde está cada cosa

| | |
|---|---|
| `docs/CORTE.md` | Cómo corta, cómo se corrige y qué significa cada MAL |
| `docs/GUIA.md` | El motor entero: el guion, la letra, los planos, el sonido, todas las opciones |
| `docs/ESTILO-ESCENAS.md` | Cómo es una buena escena y con qué se construye |
| `docs/JUICIO.md`, `jueces/JUECES.md` | Con qué vara se juzga y cómo |
| `docs/HISTORIAL.md` | Los fallos que ya pasaron |
| `docs/VERSIONES.md` | Sacar varias versiones de un vídeo, con varios arranques |
| `docs/RAPIDO.md`, `docs/GRAFICA-ALQUILADA.md` | Para ir más deprisa. Lo segundo cuesta dinero: solo si la persona lo pide |
| `ejemplos/` | Diecisiete vídeos hechos, con su guion y sus escenas |
| `referencia/` | Seis de esos vídeos acabados, dos de cada material, con sus hojas y sus medidas. Van sin canción a propósito: la música es de sus autores |
