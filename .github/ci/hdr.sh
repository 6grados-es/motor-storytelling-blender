# Un vídeo en HDR, como los graba el iPhone, tiene que salir con los mismos colores que en un Mac
set -x; mkdir -p sale
.venv/bin/python -B -c "
import sys, subprocess; sys.path[:0]=['corte','motor']
import prepara; pre, f = prepara.entrada('.github/ci/hlg.mp4'); print(pre, f)
subprocess.run(['ffmpeg','-v','error','-y',*pre,'-i','.github/ci/hlg.mp4','-vf',f+',scale=720:1280:in_color_matrix=bt709','-frames:v','1','sale/hdr-win.png'],check=True)"
