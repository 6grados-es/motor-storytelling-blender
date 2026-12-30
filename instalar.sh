#!/usr/bin/env bash
# Deja este Mac listo. Una vez; se puede repetir, lo que ya está lo salta. No pide claves ni cuentas ni pagos.      ./maqueta instala
set -uo pipefail
cd "$(dirname "$0")" || exit 1
bien()  { printf '  bien       %s\n' "$*"; }
aviso() { printf '  aviso      %s\n' "$*"; }
mal()   { printf '\n  FALTA      %s\n\n' "$*"; exit 1; }
export PATH="/opt/homebrew/bin:$PATH"
echo "Preparo este Mac para el motor storytelling Blender"
[ "$(uname -sm)" = "Darwin arm64" ] || mal "solo funciona en un Mac con chip de Apple (M1 o más nuevo)"
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ] || mal "hace falta macOS 14 o más nuevo. Se actualiza en Ajustes, General, Actualización de software"
[ "$(df -g . | tail -1 | awk '{print $4}')" -ge 15 ] || mal "hacen falta unos 15 GB libres para instalar, y de 5 a 10 más por vídeo"
xcode-select -p >/dev/null 2>&1 || { xcode-select --install 2>/dev/null; mal "las herramientas de Apple. Se ha abierto una ventana: pulsa Instalar, espera a que acabe y repite ./maqueta instala"; }
bien "las herramientas de Apple"
conbrew() { command -v brew >/dev/null || mal "Homebrew, el instalador de programas gratuitos, que hace falta para poner $1. Abre la web https://brew.sh, copia la línea que sale arriba, pégala en la app Terminal y pulsa Intro. Te pedirá la contraseña de tu Mac: escríbela tú, no se la des a nadie. Cuando acabe, repite ./maqueta instala"; }
for p in ffmpeg python@3.12; do
  o=${p/@/}; command -v "$o" >/dev/null && continue
  conbrew "$p"; aviso "instalo $p"; brew install -q "$p" || mal "$p no se ha instalado: brew install $p"
done
bien "ffmpeg y Python"
VENV_OK='import cv2, numpy, scipy, PIL'
if .venv/bin/python -c "$VENV_OK" 2>/dev/null; then bien "las cuentas de imagen y sonido"
else
  aviso "monto su Python (unos 80 MB)"
  python3.12 -m venv .venv && .venv/bin/python -m pip install -q --disable-pip-version-check -r requisitos.txt || mal "no se han instalado los requisitos. ¿Hay internet?"
  bien "las cuentas de imagen y sonido"
fi
r() { .venv/bin/python -B motor/rutas.py "$1"; }
CASA="$(r CASA)"; mkdir -p "$CASA/cortes" || mal "no puedo escribir en $CASA. ¿El disco está conectado?"
if [ -x "$(r BLENDER)" ]; then bien "Blender $(defaults read "$(dirname "$(dirname "$(r BLENDER)")")/Info" CFBundleShortVersionString 2>/dev/null)"
else
  command -v brew >/dev/null || mal "Blender. Bájalo de https://www.blender.org/download/ (macOS, Apple Silicon), ábrelo, arrástralo a Aplicaciones y repite ./maqueta instala"
  aviso "instalo Blender (gratis, unos 400 MB)"; brew install -q --cask blender || mal "Blender. Bájalo de https://www.blender.org/download/ (macOS, Apple Silicon), ábrelo, arrástralo a Aplicaciones y repite ./maqueta instala"
  bien "Blender"
fi
OYE='from huggingface_hub import snapshot_download as s; import mlx_whisper; [s(m, local_files_only=True) for m in ("mlx-community/whisper-large-v3-mlx", "mlx-community/whisper-large-v3-turbo")]'
if HF_HUB_OFFLINE=1 .venv-oido/bin/python -I -c "$OYE" >/dev/null 2>&1; then bien "el oído"
else
  aviso "bajo el oído, que es lo que permite cortar sin fallos (unos 4,7 GB, solo esta vez; puede tardar)"
  [ -x .venv-oido/bin/python ] || python3.12 -m venv .venv-oido
  .venv-oido/bin/python -m pip install -q --disable-pip-version-check mlx-whisper && .venv-oido/bin/python -I -c "${OYE//, local_files_only=True/}" >/dev/null 2>&1 || mal "el oído no se ha bajado. ¿Hay internet? Repite ./maqueta instala, sigue por donde iba"
  bien "el oído"
fi
.venv/bin/python -B -c 'import sys; sys.path.insert(0, "corte"); import prepara; prepara.silueta()' && bien "la silueta de la persona" || mal "no compila corte/silueta.swift: xcode-select --install"
enlaza() { mkdir -p "$CASA/$1"; [ -L "$1" ] && [ "$(readlink "$1")" != "$CASA/$1" ] && rm "$1"; [ -e "$1" ] || ln -s "$CASA/$1" "$1" || mal "no puedo enlazar $1"; }
for d in cortes videos rodaje salida activos .cola .tanda; do enlaza "$d"; done
mkdir -p "$CASA/jueces-hojas" canciones; [ -e jueces/hojas ] || ln -s "$CASA/jueces-hojas" jueces/hojas
for f in numeros.json canciones.json; do [ -e "$CASA/$f" ] || echo '{}' > "$CASA/$f"; [ -L "$f" ] && rm "$f"; [ -e "$f" ] || ln -s "$CASA/$f" "$f"; done
bien "la carpeta de trabajo, en $CASA"
[ -f tipos/HelveticaBold-local.ttf ] || .venv/bin/python -B herramientas/helvetica.py >/dev/null || mal "no se ha podido sacar la letra Helvetica de este Mac"
bien "las letras"
aviso "miro los objetos y las texturas libres (la primera vez, unos 300 MB)"
.venv/bin/python -B motor/activos.py lista activos.txt | grep -v '^bien'
bien "los objetos y las texturas"
echo; exec .venv/bin/python -B comprobar.py
