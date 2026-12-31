# Rodar en una gráfica alquilada (Vast.ai)

(Está hecho para lanzarlo desde un Mac. Desde Windows no se ha probado.)

Rodar las escenas es lo único que ahoga un Mac. Una tarjeta RTX 4090 alquilada por horas lo hace unas diez veces más rápido: de 0,2 a 0,4 segundos por foto, a unos 0,41 dólares la hora (diciembre de 2026). Sale a unos céntimos por vídeo.

**Es opcional y cuesta dinero.** El motor entero funciona sin esto. Solo tiene sentido con varios vídeos a la vez o con prisa, y siempre que la persona lo pida. La cuenta, la tarjeta y cada pago los pone y los confirma ella: Claude no crea cuentas, no mete datos de pago y no alquila nada.

## Una sola vez

1. La persona crea su cuenta en [cloud.vast.ai](https://cloud.vast.ai/) y mete saldo. Con 5 dólares hay para unas doce horas de máquina. En **Billing**, el autocobro (**Autobilling**) apagado: así el tope de gasto es el saldo que haya.
2. Claude hace una llave para este Mac:

   ```bash
   ssh-keygen -t ed25519 -N "" -C mac-rodaje -f ~/.ssh/llave_rodaje
   ```

   Salen dos ficheros. `llave_rodaje` es la privada: no sale del Mac ni se pega en ningún chat. `llave_rodaje.pub` es una línea de texto y no es secreta.
3. En Vast.ai: **Keys**, **SSH Keys**, **+New**, y la persona pega la línea de `llave_rodaje.pub`.

## Alquilar

Se alquila cuando las escenas ya están miradas y aprobadas. **Cobra desde que se enciende, también si no hace nada.**

1. En **Templates**, busca **Blender** y elige **Blender Headless** (el triángulo). Las de Ubuntu con «VM» no: tardan más y fallan más.
2. Filtros: **RTX 4090**, **1X**, **On-demand**, Europa, y orden por precio. Con los 32 GB de disco que trae vale.
3. Coge una de Francia, Suecia o Alemania, de entre 0,37 y 0,42 dólares la hora. Ojo con las que cobran caro mover archivos: se ve al poner el ratón encima del precio.
4. **Rent**. En **Instances**, cuando el botón ponga **Open** o **Connect**, pulsa el icono de la llave o del terminal y copia la línea que empieza por `ssh -p`. No es secreta.
5. Pégasela a tu Claude.

## Rodar

De la línea `ssh -p 16619 root@203.0.113.7 -L …` sale la máquina: `root@203.0.113.7:16619`.

```bash
.venv/bin/python -B alquilada/fuera prueba VIDEO ESCENA --maquina root@203.0.113.7:16619 --llave ~/.ssh/llave_rodaje --precio 0.41
```

La prueba son diez fotos: dice los segundos por foto, lo que costaría cada vídeo y si la imagen sale igual que en el Mac. Si va bien, todo lo demás de una vez:

```bash
.venv/bin/python -B alquilada/fuera rueda VIDEO1,VIDEO2,VIDEO3 --maquina root@203.0.113.7:16619 --llave ~/.ssh/llave_rodaje --precio 0.41 --por-tarjeta 10
```

- **Tantas escenas a la vez como núcleos menos dos** (`--por-tarjeta 10` con 12 núcleos). Cada escena la frena su propio núcleo, no la tarjeta: con siete iba a medias y con diez sale todo un 30 % antes. Tope, la memoria: cada una ocupa de 1,5 a 2,3 GB de los 24. Si sale «out of memory», se baja y la misma orden repite solo lo que falló.
- **Todos los vídeos en una sola orden.** La máquina no admite dos órdenes de rodar a la vez, pero sí muchos vídeos separados por comas, y así nunca se queda esperando.
- **Las pruebas también pueden ir allí** mientras rueda, sin ocupar la gráfica del Mac. Se apunta la máquina en un fichero `.maquina` en la carpeta del motor, `{"maquina": "root@203.0.113.7:16619", "llave": "~/.ssh/llave_rodaje"}`, y `./maqueta mira` y `./maqueta prueba` van solas, dos a la vez. Con pruebas en marcha, seis escenas de rodaje y no diez. Al borrar la máquina se borra el fichero.
- Los vídeos con sitios y palacios van a 12 muestras: `VIDEO@12`.
- Si se corta, la misma orden sigue por donde iba. Las fotos vuelven solas a `rodaje/`, ya limpias.
- **Mientras rueda no se toca el código ni las escenas de esos vídeos.** Si cambian, lo traído ya no vale y hay que repetirlo.
- **Que no pare ni un minuto:** con la cola de todos los vídeos preparada antes de alquilar. Los guiones se siguen escribiendo mientras, para que la siguiente tanda entre detrás.
- Con dos máquinas, `--maquina` dos veces.

Solo suben las escenas, sus objetos y las palabras con su segundo. **Nunca la cara, la voz ni el bruto.** `.venv/bin/python -B alquilada/fuera lista VIDEO` enseña fichero a fichero lo que subiría, sin conectarse a nada.

## Al acabar: borrar la máquina

En **Instances**, la papelera (**Destroy**). **Pararla no basta**, parada sigue cobrando el disco. No hace falta acabar antes de la hora: se paga por segundos.

Antes de borrarla, `.venv/bin/python -B alquilada/fuera rueda …` otra vez con todos los vídeos: tiene que decir que no falta ninguna foto. Lo de dentro se pierde.

## Si algo falla

| Qué pasa | Qué es |
|---|---|
| «Permission denied (publickey)» | La llave no está en su cuenta, o se puso después de encender la máquina. Se añade también en la propia máquina, en el icono de la llave |
| Al pulsar **Rent** da error | Falta confirmar el correo, o no hay saldo |
| «sin OptiX en esta máquina» | Va más lento. Se alquila con `NVIDIA_DRIVER_CAPABILITIES=all` o se coge otra |
| «out of memory» | Demasiadas escenas a la vez. Se baja `--por-tarjeta` y se repite la orden |
| Las fotos bajan muy despacio | La red de esa máquina. Se alquila otra: la orden sigue por donde iba |
