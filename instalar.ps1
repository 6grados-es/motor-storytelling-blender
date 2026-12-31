# Deja este PC listo. Una vez; se puede repetir, lo que ya está lo salta. No pide claves, ni cuentas, ni pagos, ni permisos de administrador.      ./maqueta instala
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
[Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONUTF8 = "1"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Set-Location $PSScriptRoot
function Bien($t) { Write-Host "  bien       $t" }
function Aviso($t) { Write-Host "  aviso      $t" }
function Mal($t) { Write-Host "`n  FALTA      $t`n"; exit 1 }
function Corre { $p = $args[0]; $r = $args[1..($args.Count)]; $ErrorActionPreference = "Continue"; & $p @r 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log; $script:va = $LASTEXITCODE -eq 0; $ErrorActionPreference = "Stop"; return $script:va }
function Baja($url, $a, $huella) {
  $t = "$a.a-medias"
  try { & curl.exe -sSL --fail --retry 3 -o $t $url } catch {}
  if ($LASTEXITCODE -ne 0 -or -not (Test-Path $t)) { Mal "no se ha podido bajar $url. ¿Hay internet? Repite ./maqueta instala: sigue por donde iba" }
  if ($huella -and (Get-FileHash $t -Algorithm SHA256).Hash -ne $huella) { Remove-Item $t; Mal "lo bajado de $url no es lo que tenía que ser. Repite ./maqueta instala" }
  Move-Item -Force $t $a
}
function Abre($zip, $nombre, $prueba) {  # el tar de Windows, con su ruta: el que viene con Git no sabe abrir un .zip
  $t = Join-Path $prog "abriendo-$nombre"; if (Test-Path $t) { Remove-Item -Recurse -Force $t }; New-Item -ItemType Directory $t | Out-Null
  & "$env:SystemRoot\System32\tar.exe" -xf $zip -C $t
  $d = Get-ChildItem $t -Directory | Select-Object -First 1
  if (-not $d -or -not (Test-Path (Join-Path $d.FullName $prueba))) { Mal "no se ha podido abrir $zip. Bórralo y repite ./maqueta instala" }
  if (Test-Path "$prog\$nombre") { Remove-Item -Recurse -Force "$prog\$nombre" }
  Move-Item $d.FullName "$prog\$nombre"; Remove-Item -Recurse -Force $t; Remove-Item $zip
}
$log = Join-Path $PSScriptRoot "instalar.log"; "" | Out-File -Encoding utf8 $log
Write-Host "Preparo este PC para el motor storytelling Blender"
if (-not [Environment]::Is64BitOperatingSystem -or $env:PROCESSOR_ARCHITECTURE -eq "ARM64") { Mal "hace falta un Windows de 64 bits con procesador Intel o AMD" }
if ([Environment]::OSVersion.Version.Build -lt 19041) { Mal "hace falta Windows 10 (versión 2004) o Windows 11. Se actualiza en Configuración, Windows Update" }
$disco = (Get-Item $PSScriptRoot).PSDrive
if ($disco.Free / 1GB -lt 20) { Mal "hacen falta unos 20 GB libres en $($disco.Name): para instalar, y de 5 a 10 más por vídeo" }
if ($PSScriptRoot -match "OneDrive") { Aviso "la carpeta está dentro de OneDrive: muévela a C:\Users\TU-NOMBRE, o se pondrá a subir tus grabaciones" }
if ($PSScriptRoot.Length -gt 90) { Mal "la ruta de esta carpeta es muy larga para Windows. Muévela a C:\Users\TU-NOMBRE" }
$prog = Join-Path $PSScriptRoot "programas"; New-Item -ItemType Directory -Force $prog | Out-Null
$nvidia = [bool](Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) -and $(& nvidia-smi.exe -L 2>$null; $LASTEXITCODE -eq 0)
if ($nvidia) { Bien "tarjeta NVIDIA" } else { Aviso "no veo una tarjeta NVIDIA: funciona, pero cortar y grabar las escenas tardará muchísimo más" }

# Python 3.12, solo para esta carpeta
$py = $null
foreach ($c in @("$prog\python\python.exe")) { if (Test-Path $c) { $py = $c } }
if (-not $py -and (Get-Command py.exe -ErrorAction SilentlyContinue)) { $x = & py.exe -3.12 -c "import sys; print(sys.executable)" 2>$null; if ($LASTEXITCODE -eq 0 -and $x) { $py = "$x".Trim() } }
if (-not $py) {
  Aviso "instalo Python 3.12"
  Baja "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe" "$prog\python-instala.exe" $null
  $f = Get-AuthenticodeSignature "$prog\python-instala.exe"
  if ($f.Status -ne "Valid" -or $f.SignerCertificate.Subject -notmatch "Python Software Foundation") { Mal "el instalador de Python no lleva su firma. No sigo" }
  Start-Process -Wait "$prog\python-instala.exe" -ArgumentList "/quiet", "InstallAllUsers=0", "PrependPath=0", "Include_launcher=0", "Include_test=0", "Include_doc=0", "Shortcuts=0", "AssociateFiles=0", "TargetDir=`"$prog\python`""
  $py = "$prog\python\python.exe"; if (-not (Test-Path $py)) { Mal "Python no se ha instalado. Bájalo de https://www.python.org/downloads/release/python-31210/ y repite ./maqueta instala" }
}
Bien "Python"
if (-not (Test-Path "$env:SystemRoot\System32\msvcp140.dll")) { Mal "el paquete de Visual C++ de Microsoft. Bájalo de https://aka.ms/vs/17/release/vc_redist.x64.exe, instálalo y repite ./maqueta instala" }

# ffmpeg y Blender, los oficiales, sin instalar nada en el sistema
if (-not (Test-Path "$prog\ffmpeg\bin\ffmpeg.exe")) {
  Aviso "bajo ffmpeg (unos 110 MB)"
  Baja "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" "$prog\ffmpeg.zip" $null
  $h = (& curl.exe -sSL https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip.sha256) -join ""
  if ($h -and (Get-FileHash "$prog\ffmpeg.zip" -Algorithm SHA256).Hash -ne $h.Trim()) { Remove-Item "$prog\ffmpeg.zip"; Mal "ffmpeg no ha bajado bien. Repite ./maqueta instala" }
  Abre "$prog\ffmpeg.zip" "ffmpeg" "bin\ffmpeg.exe"
}
$env:PATH = "$prog\ffmpeg\bin;$env:PATH"; Bien "ffmpeg"
if (-not (Test-Path "$prog\blender\blender.exe")) {
  Aviso "bajo Blender (gratis, unos 400 MB)"
  Baja "https://download.blender.org/release/Blender5.3/blender-5.3.0-windows-x64.zip" "$prog\blender.zip" "3ac567a63d59d9934f7b9213bfb27ba05760e1fb366f8f55c381573ec3eabfa8"
  Abre "$prog\blender.zip" "blender" "blender.exe"
}
Bien "Blender 5.3"

# Los dos Python del motor. `.venv\bin` es la misma carpeta que `.venv\Scripts`: así las órdenes de los manuales valen igual en Windows y en Mac
function Entorno($v) {
  if (-not (Test-Path "$v\Scripts\python.exe")) { if (-not (Corre $py -m venv $v)) { Mal "no se ha podido preparar Python. Mira instalar.log" } }
  if (-not (Test-Path "$v\bin")) { New-Item -ItemType Junction -Path "$v\bin" -Target (Resolve-Path "$v\Scripts").Path | Out-Null }
}
Entorno ".venv"; Copy-Item windows\*.py .venv\Lib\site-packages\ -Force
if (-not (Corre .venv\Scripts\python.exe -c "import cv2, numpy, scipy, PIL, onnxruntime")) {
  Aviso "monto su Python (unos 150 MB)"
  if (-not (Corre .venv\Scripts\python.exe -m pip install -q --disable-pip-version-check -r requisitos.txt onnxruntime-directml)) { Mal "no se han instalado los requisitos. ¿Hay internet? Mira instalar.log" }
}
Bien "las cuentas de imagen y sonido"
$casa = "$(& .venv\Scripts\python.exe -B motor\rutas.py CASA)".Trim(); New-Item -ItemType Directory -Force "$casa\cortes" | Out-Null
$oye = "from huggingface_hub import snapshot_download as s; import faster_whisper; [s(m, local_files_only=True) for m in ('Systran/faster-whisper-large-v3', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo')]"
Entorno ".venv-oido"
if (-not (Corre .venv-oido\Scripts\python.exe -I -c $oye)) {
  Aviso "bajo el oído, que es lo que permite cortar sin fallos (unos 4,7 GB, solo esta vez; puede tardar)"
  $extra = if ($nvidia) { @("nvidia-cublas-cu12", "nvidia-cudnn-cu12==9.*") } else { @() }
  if (-not (Corre .venv-oido\Scripts\python.exe -m pip install -q --disable-pip-version-check faster-whisper @extra)) { Mal "el oído no se ha instalado. ¿Hay internet? Mira instalar.log" }
  if (-not (Corre .venv-oido\Scripts\python.exe -I -c $oye.Replace(", local_files_only=True", ""))) { Mal "el oído no se ha bajado. Repite ./maqueta instala: sigue por donde iba" }
}
Bien "el oído"
if (-not (Corre .venv\Scripts\python.exe -B -c "import sys; sys.path.insert(0, 'corte'); import prepara; prepara.silueta()")) { Mal "no se ha bajado lo que recorta la silueta. Mira instalar.log" }
Bien "la silueta de la persona"
foreach ($d in "cortes", "videos", "rodaje", "salida", "activos", ".cola", ".tanda") {
  New-Item -ItemType Directory -Force "$casa\$d" | Out-Null
  if (-not (Test-Path $d)) { New-Item -ItemType Junction -Path $d -Target (Resolve-Path "$casa\$d").Path | Out-Null }
}
New-Item -ItemType Directory -Force "$casa\jueces-hojas", canciones | Out-Null
if (-not (Test-Path jueces\hojas)) { New-Item -ItemType Junction -Path jueces\hojas -Target (Resolve-Path "$casa\jueces-hojas").Path | Out-Null }
foreach ($f in "numeros.json", "canciones.json") { if (-not (Test-Path $f)) { [IO.File]::WriteAllText((Join-Path $PSScriptRoot $f), "{}`n") } }
Bien "la carpeta de trabajo, en $casa"
Aviso "miro los objetos y las texturas libres (la primera vez, unos 300 MB)"
& .venv\Scripts\python.exe -B motor\activos.py lista activos.txt | Where-Object { $_ -notmatch "^bien" }
Bien "los objetos y las texturas"
Write-Host ""; & .venv\Scripts\python.exe -B comprobar.py; exit $LASTEXITCODE
