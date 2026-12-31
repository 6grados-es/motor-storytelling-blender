set -x
mkdir -p sale
./maqueta prueba piezas/atrezzo.py prueba_haiku 0 2>&1 | tail -5
cp piezas/_pruebas/*.jpg sale/ || true
