#!/bin/sh
# Corre EN la máquina alquilada (lo manda `fuera`). Deja Blender listo y dice cuántas tarjetas hay. Se puede repetir: lo que ya está no se vuelve a hacer.
set -e
R="$1"; URL="$2"; SHA="$3"; mkdir -p "$R/motor" "$R/trabajos" "$R/crudas"; cd "$R"
falla() { echo "MAL $*"; exit 3; }
[ "$(uname -s)-$(uname -m)" = "Linux-x86_64" ] || [ -n "$DE_MENTIRA" ] || falla "esto es $(uname -s) $(uname -m) y hace falta Linux x86_64"
command -v nvidia-smi >/dev/null || falla "no hay tarjeta NVIDIA (nvidia-smi no está)"
G=$(nvidia-smi --query-gpu=index,name,memory.total,driver_version --format=csv,noheader) && [ -n "$G" ] || falla "nvidia-smi no ve ninguna tarjeta"
echo "$G" | sed 's/^/TARJETA /'
echo "PROCESADORES $(getconf _NPROCESSORS_ONLN)"
[ "$(df -Pk . | awk 'NR==2{print $4}')" -gt 8000000 ] || falla "hacen falta 8 GB libres en el disco"
YO=""; [ "$(id -u)" = 0 ] || YO="sudo -n"
pon() { command -v apt-get >/dev/null || falla "faltan $* y no hay apt-get"; $YO apt-get update -qq >/dev/null 2>&1 || true; DEBIAN_FRONTEND=noninteractive $YO apt-get install -y -qq "$@" >/dev/null 2>&1 || falla "no se ha podido instalar: $*"; }
command -v curl >/dev/null && command -v xz >/dev/null || pon curl ca-certificates xz-utils
if [ ! -f blender/.listo ] || [ "$(cat blender/.listo)" != "$SHA" ]; then
  t=$(date +%s); f=blender.tar.xz
  echo "$SHA  $f" | sha256sum -c - >/dev/null 2>&1 || curl -fsSL --retry 5 -C - -o $f "$URL" || { rm -f $f; curl -fsSL --retry 5 -o $f "$URL"; } || falla "no se baja $URL"
  echo "$SHA  $f" | sha256sum -c - >/dev/null 2>&1 || { rm -f $f; falla "la huella de Blender no es la oficial: borrado y sin abrir"; }
  rm -rf blender blender.tmp; mkdir blender.tmp; tar -xJf $f -C blender.tmp --strip-components=1; echo "$SHA" > blender.tmp/.listo; mv blender.tmp blender; rm -f $f
  echo "BLENDER bajado, comprobado y abierto en $(( $(date +%s) - t )) s"
fi
if command -v ldd >/dev/null && ldd blender/blender 2>/dev/null | grep -q "not found"; then
  pon libx11-6 libxrender1 libxi6 libxkbcommon0 libsm6 libice6 libxxf86vm1 libxfixes3 libxext6 libgl1 libegl1 libgomp1
  ! ldd blender/blender | grep "not found" || falla "a Blender le siguen faltando esas bibliotecas"
fi
ldconfig -p 2>/dev/null | grep -q libnvoptix || echo "AVISO sin OptiX en esta máquina: irá con CUDA, más lento. Suele arreglarse alquilando con NVIDIA_DRIVER_CAPABILITIES=all"
echo "LISTA"
