#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
repo="$PWD"
diagnostic_only=false; require_cuda=false
for argument in "$@"; do
  case "$argument" in
    --diagnostic-only) diagnostic_only=true ;;
    --require-cuda) require_cuda=true ;;
    *) echo 'Usage : bash Installer-Linux.sh [--diagnostic-only] [--require-cuda]'; exit 1 ;;
  esac
done
for tool in uname getconf realpath df awk sort head grep find cat; do
  command -v "$tool" >/dev/null || { echo "ARRET : outil requis absent : $tool"; exit 1; }
done
[[ "$(uname -s)" == Linux ]] || { echo 'ARRET : ce lanceur exige Linux.'; exit 1; }
arch="$(uname -m)"
[[ "$arch" == x86_64 || "$arch" == amd64 ]] || { echo 'ARRET : Linux x86_64 requis ; ARM et 32 bits non pris en charge.'; exit 1; }
libc="$(getconf GNU_LIBC_VERSION 2>/dev/null || true)"
[[ "$libc" == 'glibc '* ]] || { echo 'ARRET : glibc requise ; Alpine/musl non pris en charge.'; exit 1; }
version_at_least() { [[ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -n 1)" == "$2" ]]; }
version_at_least "${libc#glibc }" 2.28 || { echo 'ARRET : glibc 2.28 ou ulterieur requis.'; exit 1; }
root="$(realpath -m -- "${VOICE_SHARED_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/VoiceStudio-partage}")"
ram_bytes="$(( $(getconf _PHYS_PAGES) * $(getconf PAGE_SIZE) ))"
for path in /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory/memory.limit_in_bytes; do
  if [[ -r "$path" ]]; then
    limit="$(cat "$path")"
    if [[ "$limit" =~ ^[0-9]+$ ]] && (( limit > 0 && limit < ram_bytes )); then ram_bytes="$limit"; fi
  fi
done
ram="$(( ram_bytes / 1073741824 ))"
probe="$root"; while [[ ! -e "$probe" ]]; do probe="$(dirname -- "$probe")"; done
free="$(( $(df -Pk "$probe" | awk 'END {print $4}') / 1048576 ))"
echo "Linux $arch / $libc — RAM $ram Go — disque $free Go libres"
echo "Dossier separe : $root"
if (( ram_bytes < 15 * 1073741824 || free < 35 )); then
  echo 'ARRET : 16 Go RAM et 35 Go libres requis. Aucun telechargement.'; exit 1
fi
recommended=cpu; choices='cpu'; gpu_index=''
if command -v nvidia-smi >/dev/null; then
  while IFS=, read -r index name vram cap driver; do
    index="${index//[[:space:]]/}"; vram="${vram//[[:space:]]/}"; cap="${cap//[[:space:]]/}"; driver="${driver//[[:space:]]/}"
    if [[ "$vram" =~ ^[0-9]+$ && "$cap" =~ ^[0-9]+(\.[0-9]+)?$ && "$driver" =~ ^[0-9]+(\.[0-9]+)+$ ]] &&
       awk -v v="$vram" -v c="$cap" 'BEGIN {exit !(v >= 5632 && c >= 7 && c <= 9)}' && version_at_least "$driver" 550.54.14; then
      recommended=cuda; choices='cuda/cpu'; gpu_index="$index"; break
    fi
  done < <(nvidia-smi --query-gpu=index,name,memory.total,compute_cap,driver_version --format=csv,noheader,nounits 2>/dev/null || true)
fi
echo "Modes possibles : $choices ; recommande : $recommended"
if [[ "$recommended" == cpu ]]; then echo 'CUDA 12.4 compatible non detecte : CPU nettement plus lent. Aucun changement de pilote.'; fi
if (( ram < 30 )); then echo 'Moins de 32 Go : fermer les applications lourdes et commencer par un essai court.'; fi
echo 'Six voix verifiees sur Ubuntu/CPU et Ubuntu/CUDA sous WSL2. Linux/NVIDIA en demarrage natif reste a qualifier ; les prises et delais varient selon le materiel.'
if $require_cuda && [[ "$recommended" != cuda ]]; then echo 'ARRET : un GPU NVIDIA compatible est requis pour cet essai ; aucun repli sur CPU.'; exit 1; fi
$diagnostic_only && exit 0
[[ "$root" != "$repo" && "$root" != "$repo/"* ]] || { echo 'ARRET : choisir un dossier de donnees hors du depot.'; exit 1; }
if [[ -d "$root" ]] && [[ -n "$(find "$root" -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
  if [[ ! -f "$root/instance.json" ]] || ! grep -Eq '"distribution"[[:space:]]*:[[:space:]]*"VoiceStudio-partage"' "$root/instance.json"; then
    echo 'ARRET : dossier existant non identifie comme instance partagee. Choisir un autre VOICE_SHARED_HOME.'; exit 1
  fi
fi
for tool in curl tar sha256sum; do
  command -v "$tool" >/dev/null || { echo "ARRET : installer manuellement l’outil requis : $tool"; exit 1; }
done
echo 'Environ 6 a 12 Go de telechargements. Installation utilisateur sans sudo, sans modification du Python global.'
if $require_cuda; then device=cuda; else read -r -p "Mode [$choices] ($recommended par defaut) : " device; fi
device="${device:-$recommended}"
[[ "$device" == cpu || ( "$device" == cuda && "$recommended" == cuda ) ]] || { echo 'ARRET : mode incompatible avec le diagnostic.'; exit 1; }
read -r -p 'Pour poursuivre, saisir INSTALLER : ' answer
[[ "$answer" == INSTALLER ]] || exit 0
if [[ ! -f "$root/instance.json" ]]; then
  identity="$(cat /proc/sys/kernel/random/uuid)"
  [[ "$identity" =~ ^[a-f0-9-]+$ ]] || { echo 'ARRET : identifiant local indisponible.'; exit 1; }
  mkdir -p "$root"
  printf '{"distribution":"VoiceStudio-partage","instance_id":"%s"}\n' "$identity" > "$root/instance.json"
fi
mkdir -p "$root/tools" "$root/cache/uv" "$root/python" "$root/tmp"
export UV_PYTHON_INSTALL_DIR="$root/python" UV_PYTHON_BIN_DIR="$root/bin" UV_CACHE_DIR="$root/cache/uv" UV_NO_CONFIG=1 UV_SYSTEM_CERTS=1
unset UV_PYTHON_PREFERENCE
if [[ ! -x "$root/tools/uv" ]]; then
  curl --fail --location --retry 3 'https://github.com/astral-sh/uv/releases/download/0.13.13/uv-x86_64-unknown-linux-gnu.tar.gz' -o "$root/tmp/uv.tar.gz"
  printf '%s  %s\n' 'f5721ccf97321af0b405ca7d615a830a332848e3dfb293bcd93e95c829ab37a9' "$root/tmp/uv.tar.gz" | sha256sum -c -
  tar -xzf "$root/tmp/uv.tar.gz" -C "$root/tmp" uv-x86_64-unknown-linux-gnu/uv
  cp "$root/tmp/uv-x86_64-unknown-linux-gnu/uv" "$root/tools/uv"; chmod 700 "$root/tools/uv"
fi
"$root/tools/uv" python install 3.11.16 --no-bin --no-registry
"$root/tools/uv" run --no-project --managed-python --python 3.11.16 python -m partage.install --root "$root" --uv "$root/tools/uv" --device "$device" --approved
echo 'Installation terminee. Lancer bash Demarrer-Linux.sh.'
