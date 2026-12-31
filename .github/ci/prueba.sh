# De un vídeo corto a un vídeo acabado, sin tarjeta gráfica: poca calidad, pero por todos los pasos
set -x; mkdir -p sale; H=.github/ci; FF=programas/ffmpeg/bin/ffmpeg; command -v $FF >/dev/null || FF=ffmpeg
time ./maqueta prueba piezas/atrezzo.py prueba_haiku 0 2>&1 | grep -v '^Fra' | tail -60; cp piezas/_pruebas/*.jpg sale/
$FF -v error -y -t 6.5 -i referencia/papel-2.mp4 -c:v libx264 -crf 12 -c:a aac -b:a 256k mini.mp4
(cd "$USERPROFILE/.cache" && powershell -NoProfile -Command "New-Item -ItemType Junction -Path 'oído de Ana' -Target huggingface | Out-Null"); export HF_HOME="$(cygpath -w "$USERPROFILE")\\.cache\\oído de Ana"; ls "$HF_HOME"  # como si el usuario de Windows llevara tilde
time ./maqueta corta mini --bruto mini.mp4 --ya-cortado 2>&1 | tail -15
ls -la taller/cortes/mini taller/cortes/mini/planos taller/cortes/mini/mate; cat taller/cortes/mini/palabras.json | tr -d '\n' | cut -c1-900
./maqueta ejemplo vertical-t1-003 | tail -1; ./maqueta nuevo mini | tail -2; cp $H/guion.py videos/mini/; cp ejemplos/vertical-t1-003/escenas.py ejemplos/vertical-t1-003/figuras.json videos/mini/
./maqueta escenas mini
.venv/bin/python -B herramientas/faltan.py -v mini
export ANCHO=270 MUESTRAS=4 LIBRE=10
time ./maqueta rueda mini 2>&1 | tail -40
.venv/bin/python -B herramientas/negros.py mini | tail -3
./maqueta figura mini | tail -3
time ./maqueta saca mini 1 2>&1 | tail -25
cp -r salida/mini/entrega sale/ ; cp salida/mini/*revision* sale/; cp revision-multiplicar/*.jpg sale/
cp taller/cortes/mini/mate/00.gray taller/cortes/mini/mate/00.txt sale/; cp taller/cortes/mini/palabras.json sale/
test -s salida/mini/entrega/mini-A.mp4
