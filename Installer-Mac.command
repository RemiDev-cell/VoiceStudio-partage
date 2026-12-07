#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
repo="$PWD"
root="${VOICE_SHARED_HOME:-$HOME/Library/Application Support/VoiceStudio-partage}"
echo 'VoiceStudio partage — diagnostic AVANT installation'
arch="$(uname -m)"; ram="$(( $(sysctl -n hw.memsize) / 1073741824 ))"
version="$(sw_vers -productVersion)"
probe="$root"
while [[ ! -e "$probe" ]]; do probe="$(dirname "$probe")"; done
free="$(( $(df -Pk "$probe" | awk 'END {print $4}') / 1048576 ))"
echo "macOS $version / $arch — RAM $ram Go — disque $free Go libres"
if [[ "$arch" != arm64 ]]; then echo 'ARRET : Mac Intel non compatible avec cette distribution. Aucun telechargement.'; read -r -p 'Entree pour fermer.'; exit 1; fi
major="${version%%.*}"; rest="${version#*.}"; minor="${rest%%.*}"
if (( major < 13 || (major == 13 && minor < 3) || ram < 15 || free < 35 )); then echo 'ARRET : macOS 13.3+, 16 Go RAM et 35 Go libres requis. Aucun telechargement.'; read -r -p 'Entree pour fermer.'; exit 1; fi
echo 'Le parcours Mac reste a qualifier sur une machine reelle. Les performances et les prises peuvent differer de Windows/CUDA.'
if (( ram < 30 )); then echo 'Moins de 32 Go : fermer les applications lourdes et commencer par un essai court.'; fi
echo "Dossier separe : $root"
echo 'Environ 6 a 12 Go de telechargements. Aucune modification du Python global.'
read -r -p 'Mode [mps/cpu] (mps par defaut) : ' device
device="${device:-mps}"; [[ "$device" == mps || "$device" == cpu ]] || exit 1
read -r -p 'Pour poursuivre, saisir INSTALLER : ' answer
[[ "$answer" == INSTALLER ]] || exit 0
mkdir -p "$root/tools" "$root/cache/uv" "$root/python" "$root/tmp"
export UV_PYTHON_INSTALL_DIR="$root/python" UV_PYTHON_BIN_DIR="$root/bin" UV_CACHE_DIR="$root/cache/uv" UV_NO_CONFIG=1 UV_SYSTEM_CERTS=1
if [[ ! -x "$root/tools/uv" ]]; then
  curl --fail --location --retry 3 'https://github.com/astral-sh/uv/releases/download/0.13.13/uv-aarch64-apple-darwin.tar.gz' -o "$root/tmp/uv.tar.gz"
  echo '9e859ab62a9ad9a37ad8f33bb6982fd1529f1d6cd166355b77eb30fec703a5e5'"  $root/tmp/uv.tar.gz" | shasum -a 256 -c -
  tar -xzf "$root/tmp/uv.tar.gz" -C "$root/tmp"
  cp "$root/tmp/uv-aarch64-apple-darwin/uv" "$root/tools/uv"
  chmod 700 "$root/tools/uv"
fi
"$root/tools/uv" python install 3.11.16 --no-bin --no-registry
"$root/tools/uv" run --no-project --python 3.11.16 python -m partage.install --root "$root" --uv "$root/tools/uv" --device "$device" --approved
echo 'Installation terminee. Ouvrir Demarrer-Mac.command.'
read -r -p 'Entree pour fermer.'
