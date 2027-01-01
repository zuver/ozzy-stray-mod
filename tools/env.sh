# sourced by every script: finds the folders and programs (local.env can change them), then moves to the work folder
REPO="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && cd -P .. && (pwd -W 2>/dev/null || pwd))"
[ -f "$REPO/local.env" ] && . "$REPO/local.env"
export OZZY_HOME="${OZZY_HOME:-$REPO}" OZZY_OODLE="${OZZY_OODLE:-}" PYTHONPATH="${OZZY_PYLIB:-${OZZY_HOME:-$REPO}/pylib}"
export OZZY_BLENDER="${OZZY_BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3}" OZZY_UE="${OZZY_UE:-C:/Program Files/Epic Games/UE_4.27}"
export OZZY_STRAY="${OZZY_STRAY:-C:/Program Files (x86)/Steam/steamapps/common/Stray}" OZZY_STRAY_FILES="${OZZY_STRAY_FILES:-$OZZY_HOME/stray_files}"
export OZZY_TARGET="${OZZY_TARGET:-WindowsNoEditor}"      # or MacNoEditor
B="$OZZY_BLENDER/blender.exe"; BP="$(ls -d "$OZZY_BLENDER"/*/python/bin/python.exe 2>/dev/null | head -1)"; UBIN="$OZZY_UE/Engine/Binaries/Win64"; UPAK="$UBIN/UnrealPak.exe"
cd "$OZZY_HOME" || exit 1; mkdir -p build/tex logs out
