#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root="${VOICE_SHARED_HOME:-$HOME/Library/Application Support/VoiceStudio-partage}"
if [[ ! -f "$root/installation.json" ]]; then echo 'Lancer Installer-Mac.command en premier.'; read -r -p 'Entree pour fermer.'; exit 1; fi
export UV_PYTHON_INSTALL_DIR="$root/python" UV_PYTHON_BIN_DIR="$root/bin" UV_CACHE_DIR="$root/cache/uv" UV_NO_CONFIG=1
"$root/tools/uv" run --offline --no-project --python 3.11.16 python -m partage.run --root "$root"
