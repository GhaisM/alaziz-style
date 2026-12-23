#!/usr/bin/env bash
# Renders materials with Blender Cycles and prints one line per picture.
#   render.sh "marble --out hero.webp --size 1600x900" ["silk --out card.webp --size 800x500" ...]
# Every quoted job runs in one Blender process, so start-up is paid once. List recipes and options: render.sh help
cd_from="$PWD"; here="$(cd "$(dirname "$0")" && pwd)"
find_blender() {
  [ -n "$BLENDER" ] && { echo "$BLENDER"; return; }
  command -v blender && return
  ls -d "/c/Program Files/Blender Foundation/"*/blender.exe "/mnt/c/Program Files/Blender Foundation/"*/blender.exe /Applications/Blender*.app/Contents/MacOS/Blender "$HOME"/Applications/Blender*.app/Contents/MacOS/Blender /snap/bin/blender /opt/blender*/blender 2>/dev/null | sort -V | tail -1
}
blender="$(find_blender)"
if [ -z "$blender" ]; then echo "NO_BLENDER: not found. It is free (blender.org/download); set BLENDER=/path if it is installed elsewhere. Without it, use scripts/look.mjs paint."; exit 3; fi
script="$here/studio.py"; command -v cygpath >/dev/null && { script="$(cygpath -m "$script")"; cd_from="$(cygpath -m "$cd_from")"; }
ALAZIZ_CWD="$cd_from" PYTHONDONTWRITEBYTECODE=1 "$blender" -b ${THREADS:+-t $THREADS} --factory-startup -noaudio -P "$script" -- "$@" 2>&1 | grep --line-buffered -E '^(DONE|INFO|FAIL|VERIFY|HELP|\| )|Error|error:' | grep --line-buffered -vE 'WARN|EGL|Deprecat'
exit "${PIPESTATUS[0]}"
