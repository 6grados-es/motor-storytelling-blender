# El corte entero de un vídeo, para compararlo con el que da el Mac con chip de Apple
set -x; mkdir -p sale taller/cortes/ref; cp .github/ci/ref/* taller/cortes/ref/
nproc 2>/dev/null || sysctl -n hw.ncpu machdep.cpu.brand_string
time ./maqueta corta ref --bruto referencia/papel-2.mp4 --seco --eleccion 2>&1 | tail -30
cp taller/cortes/ref/corte.txt sale/; cp taller/escuchas.json sale/
diff <(grep -o "^ *[0-9.]* *[0-9.]* " .github/ci/ref-corte.txt) <(grep -o "^ *[0-9.]* *[0-9.]* " taller/cortes/ref/corte.txt) && echo "LOS MISMOS PLANOS QUE EN EL MAC"
