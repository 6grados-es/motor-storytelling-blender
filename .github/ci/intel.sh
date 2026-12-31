# El corte entero en un Mac con Intel (sin Blender, que ahí ya no existe). ffmpeg va ya hecho: Homebrew no lo trae para Intel y lo compila (1 h 43 min)
set -x; uname -m; sysctl -n machdep.cpu.brand_string; mkdir -p sale bin
python3.12 -m venv .venv; .venv/bin/python -m pip install -q --disable-pip-version-check -r requisitos.txt static-ffmpeg
time .venv/bin/python -c "import static_ffmpeg.run as r, os; [os.symlink(p, 'bin/'+n) for p, n in zip(r.get_or_fetch_platform_executables_else_raise(), ('ffmpeg', 'ffprobe'))]"
export PATH=$PWD/bin:$PATH; ffmpeg -version | head -1; ffprobe -version | head -1; file -L bin/ffmpeg
python3.12 -m venv .venv-oido; .venv-oido/bin/python -m pip install -q --disable-pip-version-check faster-whisper
.venv-oido/bin/python -I -c "from huggingface_hub import snapshot_download as s; [s(m) for m in ('Systran/faster-whisper-large-v3', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo')]" 2>&1 | tail -2
for d in cortes videos rodaje salida activos .cola; do mkdir -p taller/$d; ln -sfn $PWD/taller/$d $d; done
(while sleep 300; do echo "$(date +%H:%M:%S) escuchas $(python3 -c "import json; print(len(json.load(open('taller/escuchas.json'))))" 2>/dev/null)"; done) &
bash .github/ci/corte.sh; kill %1
