#!/bin/zsh
# parcial.sh VIDEO TRAMO/ESCENA TOPE HOOK...   esa escena no se acerca más de TOPE (1.0 = nada) y se repintan solo esas versiones (2 a 5), que se cambian en `entrega`
cd ${0:A:h}/..; mkdir -p .tanda; PY=$(python3 -B motor/rutas.py PY); v=$1 e=$2 k=$3; shift 3; t=.tanda/parcial-$v.txt; : > $t; S=.tanda/figuras-antes; mkdir -p $S; cp videos/$v/figuras.json $S/$v-$(date +%H%M%S).json
$PY -c "
import json, sys
f, e, k = sys.argv[1:]; d = json.load(open(f)); d.setdefault('_corta', {})[e] = float(k); json.dump(d, open(f, 'w'), ensure_ascii=False)" videos/$v/figuras.json $e $k
for h in $@; do nice -n 3 $PY -B motor/saca.py version $v $h >> $t 2>&1 || { echo "FALLO al pintar $h de $v"; tail -3 $t; exit 1; }; done
rm -rf salida/$v/entrega-parcial; nice -n 3 $PY -B motor/saca.py cierra $v a=entrega-parcial $@ >> $t 2>&1; grep -q "A MIRAR" $t && { echo "FALLO, a mirar $v"; tail -5 $t; exit 1; }
A=salida/$v/antes-$(date +%H%M%S); mkdir -p $A
for f in salida/$v/entrega-parcial/$v-[A-E].mp4; do mv salida/$v/entrega/${f:t} $A/ && cp -p $f salida/$v/entrega/; done
$PY -c "
import json, sys
v = sys.argv[1]; P = json.load(open(f'salida/{v}/entrega-parcial/entrega.json')); f = f'salida/{v}/entrega/entrega.json'; B = json.load(open(f)); B.update(P); json.dump(B, open(f, 'w'), ensure_ascii=False, indent=1)
print('cambiadas', ' '.join(f\"{x['numero']}:{'BIEN' if x['bien'] else 'MAL'}\" for x in P.values()))" $v
date +%H:%M:%S
