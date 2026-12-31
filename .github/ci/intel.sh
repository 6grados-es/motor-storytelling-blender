# El corte entero en un Mac con Intel (sin Blender, que ahí ya no existe): el oído, la silueta de macOS, los planos y las palabras
set -x; uname -m; sysctl -n machdep.cpu.brand_string; mkdir -p sale
command -v ffmpeg || brew install -q ffmpeg; command -v python3.12 || brew install -q python@3.12
python3.12 -m venv .venv; .venv/bin/python -m pip install -q --disable-pip-version-check -r requisitos.txt; .venv/bin/python -c "import cv2, numpy, scipy, PIL; print(cv2.__version__, numpy.__version__)"
python3.12 -m venv .venv-oido; time .venv-oido/bin/python -m pip install -q --disable-pip-version-check faster-whisper
time .venv-oido/bin/python -I -c "from huggingface_hub import snapshot_download as s; [s(m) for m in ('Systran/faster-whisper-large-v3', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo')]" 2>&1 | tail -2
for d in cortes videos rodaje salida activos .cola; do mkdir -p taller/$d; ln -sfn $PWD/taller/$d $d; done
.venv/bin/python -B -c "import sys; sys.path[:0]=['motor','corte']; import equipo, prepara; print('chip', equipo.CHIP, 'vision', equipo.VISION); print(prepara.silueta())"
.venv/bin/python -B corte/pruebas_corte.py | tail -1
ffmpeg -v error -y -t 6.5 -i referencia/papel-2.mp4 -c:v libx264 -crf 12 -c:a aac -b:a 256k mini.mp4
time .venv/bin/python -B maqueta.py corta mini --bruto mini.mp4 --ya-cortado 2>&1 | tail -8
ls -la taller/cortes/mini/planos taller/cortes/mini/mate; tr -d '\n' < taller/cortes/mini/palabras.json | cut -c1-600; cp taller/cortes/mini/mate/0*.* taller/cortes/mini/palabras.json sale/
bash .github/ci/corte.sh
