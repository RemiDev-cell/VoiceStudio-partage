$ErrorActionPreference = 'Stop'
$repo = $env:VOICE_SHARED_REPO
Set-Location -LiteralPath $repo
$root = if ($env:VOICE_SHARED_HOME) { $env:VOICE_SHARED_HOME } else { Join-Path $env:LOCALAPPDATA 'VoiceStudio-partage' }
if ($env:VOICE_SHARED_ACTION -eq 'start') {
    if (-not (Test-Path -LiteralPath (Join-Path $root 'installation.json'))) { throw 'Lancer Installer-Windows.cmd en premier.' }
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $root 'python'
    $env:UV_PYTHON_BIN_DIR = Join-Path $root 'bin'
    $env:UV_CACHE_DIR = Join-Path $root 'cache/uv'
    $env:UV_NO_CONFIG = '1'
    & (Join-Path $root 'tools/uv.exe') run --offline --no-project --python 3.11.16 python -m partage.run --root $root
    exit $LASTEXITCODE
}
Write-Host 'VoiceStudio partage - diagnostic AVANT installation'
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 2)
$ancestor = [IO.Path]::GetFullPath($root)
while (-not (Test-Path -LiteralPath $ancestor)) { $ancestor = Split-Path -Parent $ancestor }
$disk = Get-CimInstance Win32_LogicalDisk -Filter ('DeviceID=''' + [IO.Path]::GetPathRoot($ancestor).TrimEnd('\') + '''')
$free = [math]::Round($disk.FreeSpace / 1GB, 2)
Write-Host ('Windows ' + $env:PROCESSOR_ARCHITECTURE + ' - RAM ' + $ram + ' Go - disque ' + $free + ' Go libres')
if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -or $ram -lt 15 -or $free -lt 35) { throw 'ARRET : Windows x64, 16 Go RAM et 35 Go libres requis. Aucun telechargement.' }
$device = 'cpu'
try { $gpus = & nvidia-smi --query-gpu=name,memory.total,compute_cap,driver_version --format=csv,noheader,nounits 2>$null; foreach ($gpu in $gpus) { $parts = $gpu.Split(','); if ([double]::Parse($parts[1].Trim(),[cultureinfo]::InvariantCulture) -ge 5632 -and [double]::Parse($parts[2].Trim(),[cultureinfo]::InvariantCulture) -ge 7 -and [double]::Parse($parts[2].Trim(),[cultureinfo]::InvariantCulture) -le 9 -and [version]($parts[3].Trim()) -ge [version]'551.61') { $device = 'cuda' } } } catch { }
if ($device -eq 'cpu') { Write-Host 'Configuration CUDA de reference non disponible : CPU sera nettement plus lent.' } else { Write-Host 'GPU CUDA compatible detecte. Reglages vocaux valides conserves.' }
if ($ram -lt 30) { Write-Host 'Moins de 32 Go : fermer les applications lourdes et commencer par un essai court.' }
Write-Host ('Dossier separe : ' + $root)
Write-Host 'Environ 6 a 12 Go de telechargements. Python global et installation personnelle conserves.'
if ($device -eq 'cuda') { $choice = Read-Host 'Mode [cuda/cpu] (cuda par defaut)'; if ($choice) { if ($choice -notin @('cuda','cpu')) { throw 'Mode inconnu' }; $device = $choice } }
if ((Read-Host 'Pour poursuivre, saisir INSTALLER') -cne 'INSTALLER') { exit 0 }
foreach ($dir in @('tools','tmp','python','cache/uv')) { New-Item -ItemType Directory -Force -Path (Join-Path $root $dir) | Out-Null }
$env:UV_PYTHON_INSTALL_DIR = Join-Path $root 'python'
$env:UV_PYTHON_BIN_DIR = Join-Path $root 'bin'
$env:UV_CACHE_DIR = Join-Path $root 'cache/uv'
$env:UV_SYSTEM_CERTS = '1'
$env:UV_NO_CONFIG = '1'
$env:PYTHONIOENCODING = 'utf-8'
$uv = Join-Path $root 'tools/uv.exe'
if (-not (Test-Path -LiteralPath $uv)) {
    $archive = Join-Path $root 'tmp/uv.zip'
    Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/astral-sh/uv/releases/download/0.13.13/uv-x86_64-pc-windows-msvc.zip' -OutFile $archive
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'b656d0fee47bfac6d2656743c74131b248aaadcfa7359fa0b0c05b07d8ed576a') { throw 'Archive uv corrompue' }
    Expand-Archive -LiteralPath $archive -DestinationPath (Join-Path $root 'tmp/uv') -Force
    $binary = Get-ChildItem -LiteralPath (Join-Path $root 'tmp/uv') -Filter uv.exe -Recurse | Select-Object -First 1
    Copy-Item -LiteralPath $binary.FullName -Destination $uv
}
& $uv python install 3.11.16 --no-bin --no-registry
if ($LASTEXITCODE -ne 0) { throw 'Installation de Python interrompue' }
& $uv run --no-project --python 3.11.16 python -m partage.install --root $root --uv $uv --device $device --approved
if ($LASTEXITCODE -ne 0) { throw 'Installation interrompue : consulter les erreurs ci-dessus' }
Write-Host 'Installation terminee. Ouvrir Demarrer-Windows.cmd.'
