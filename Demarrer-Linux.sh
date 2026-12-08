#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="${VOICE_SHARED_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/VoiceStudio-partage}"
if [[ ! -f "$root/installation.json" || ! -x "$root/tools/uv" ]]; then
  echo 'Lancer bash Installer-Linux.sh en premier.'; exit 1
fi
export UV_PYTHON_INSTALL_DIR="$root/python" UV_PYTHON_BIN_DIR="$root/bin" UV_CACHE_DIR="$root/cache/uv" UV_NO_CONFIG=1 UV_PYTHON_PREFERENCE=only-managed
exec "$root/tools/uv" run --offline --no-project --managed-python --python 3.11.16 python -m partage.run --root "$root" "$@"
