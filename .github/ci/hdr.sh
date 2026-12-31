# Un vídeo en HDR, como los graba el iPhone, tiene que salir con los colores normales
set -x; mkdir -p sale; FF=programas/ffmpeg/bin/ffmpeg
$FF -v error -y -ss 0.5 -t 1 -i referencia/papel-2.mp4 -an -vf "zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt2020:t=arib-std-b67:m=bt2020nc:r=tv:npl=203,format=yuv420p10le" -c:v libx265 -crf 8 -x265-params log-level=error -color_primaries bt2020 -color_trc arib-std-b67 -colorspace bt2020nc -tag:v hvc1 sale/hlg.mp4
.venv/bin/python -B -c "
import sys, subprocess; sys.path[:0]=['corte','motor']
import prepara; pre, f = prepara.entrada('sale/hlg.mp4'); print(pre, f)
subprocess.run(['$FF','-v','error','-y',*pre,'-i','sale/hlg.mp4','-vf',f,'-frames:v','1','sale/hdr-win.png'],check=True)"
$FF -v error -y -ss 0.5 -i referencia/papel-2.mp4 -vf "scale=in_color_matrix=bt709" -frames:v 1 sale/sdr.png
