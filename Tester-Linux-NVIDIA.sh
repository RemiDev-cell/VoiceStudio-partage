#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
repo="$PWD"; diagnostic_only=false
if (( $# > 1 )) || [[ "${1:-}" != '' && "${1:-}" != --diagnostic-only ]]; then
  echo 'Usage : bash Tester-Linux-NVIDIA.sh [--diagnostic-only]'; exit 2
fi
[[ "${1:-}" == --diagnostic-only ]] && diagnostic_only=true
for tool in bash git uname grep date mkdir tar gzip sha256sum sed mv tee dirname; do
  command -v "$tool" >/dev/null || { echo "Outil requis absent : $tool"; exit 2; }
done
native=true
if [[ "$(uname -s)" != Linux ]] || uname -r | grep -qi microsoft || [[ -n "${WSL_INTEROP:-}${WSL_DISTRO_NAME:-}" ]]; then native=false; fi
if [[ -e /.dockerenv || -e /run/.containerenv ]]; then native=false; fi
if command -v systemd-detect-virt >/dev/null && systemd-detect-virt --container --quiet; then native=false; fi
if [[ -r /proc/1/cgroup ]] && grep -Eqi 'docker|kubepods|containerd|lxc' /proc/1/cgroup; then native=false; fi
id="$(date -u +%Y%m%dT%H%M%SZ)-$$-$RANDOM$RANDOM"
run="$HOME/VoiceStudio-tests-nvidia/$id"; root="$run/instance"
send="$run/a_transmettre"; raw="$run/resultats_bruts"; logs="$run/journaux"
archive="$HOME/VoiceStudio-validations/VoiceStudio-Linux-NVIDIA-$id.tar.gz"
stage=diagnostic; status=blocked; code=2; diagnostic='Linux natif requis. WSL et les conteneurs ne valident pas cet essai.'
if $native; then
  set +e
  diagnostic="$(VOICE_SHARED_HOME="$root" bash Installer-Linux.sh --diagnostic-only --require-cuda 2>&1)"; code=$?
  set -e
fi
printf '%s\n' "$diagnostic"
if $native && (( code == 0 )) && ! $diagnostic_only; then
  echo 'Ce test cree sa propre instance et conserve les installations existantes.'
  echo 'Prevoir environ 6 a 12 Go de telechargements au premier passage.'
  echo 'Les trois audios et un rapport seront regroupes dans une archive a transmettre.'
  read -r -p 'Pour lancer le test complet sur NVIDIA/CUDA, saisir TESTER : ' answer
  [[ "$answer" == TESTER ]] || { echo 'Test annule avant installation.'; exit 0; }
fi
[[ ! -e "$run" && ! -e "$archive" ]] || { echo 'Le dossier de cet essai existe deja. Relancer pour obtenir un nouvel identifiant.'; exit 2; }
mkdir -p "$send" "$raw" "$logs" "$(dirname -- "$archive")"
printf '%s\n' "$diagnostic" | sed '/^Dossier separe :/d' > "$send/diagnostic.txt"
if $native && command -v nvidia-smi >/dev/null; then
  nvidia-smi --query-gpu=name,memory.total,compute_cap,driver_version --format=csv > "$send/nvidia_gpu.csv" 2>/dev/null || true
fi
backend="$root/envs/backend/bin/python"
finish() {
  local exit_code=$?
  trap - EXIT INT TERM
  set +e
  if [[ -x "$backend" ]]; then
    "$backend" "$repo/installer/native_validation_report.py" --raw "$raw" --output "$send" --stage "$stage" --status "$status" --exit-code "$exit_code" > "$logs/rapport.log" 2>&1
    local report_exit=$?
    if (( report_exit != 0 && exit_code == 0 )); then exit_code=1; status=failed; fi
  fi
  if [[ ! -f "$send/rapport_validation.json" ]]; then
    [[ "$status" != success ]] || { status=failed; exit_code=1; }
    printf '{"schema":1,"status":"%s","stage":"%s","exit_code":%s,"audio_validation":false}\n' "$status" "$stage" "$exit_code" > "$send/rapport_validation.json"
    printf '# Test Linux/NVIDIA\n\nEtat : %s. Etape : %s. Code : %s.\n\nAucune validation audio complete. Consulter diagnostic.txt. Les journaux detailles restent sur le PC.\n' "$status" "$stage" "$exit_code" > "$send/rapport_validation.md"
  fi
  (cd "$send" && sha256sum -- * > SHA256SUMS.txt)
  if tar -czf "$archive.part" -C "$send" .; then
    mv -- "$archive.part" "$archive"
    printf '\nArchive a transmettre : %s\nJournaux locaux : %s\n' "$archive" "$logs"
  else
    echo "Creation de l’archive impossible ; les resultats sont conserves dans $send"; exit_code=1
  fi
  exit "$exit_code"
}
trap finish EXIT
trap 'status=interrupted; exit 130' INT
trap 'status=interrupted; exit 143' TERM
if ! $native || (( code != 0 )); then exit 2; fi
if $diagnostic_only; then status=diagnostic_only; exit 0; fi
stage=installation; status=failed
printf 'INSTALLER\n' | VOICE_SHARED_HOME="$root" bash Installer-Linux.sh --require-cuda 2>&1 | tee "$logs/installation.log"
[[ -x "$backend" && -f "$root/installation.json" ]] || { echo 'Installation incomplete.'; exit 1; }
stage=generation
VOICE_SHARED_HOME="$root" "$backend" "$repo/installer/qualify_linux_audio.py" --root "$root" --output "$raw" --device cuda --require-native 2>&1 | tee "$logs/generation.log"
stage=complete; status=success
