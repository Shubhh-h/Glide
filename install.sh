#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
if (( EUID == 0 )); then echo 'Run this installer as your desktop user without sudo.' >&2; exit 1; fi
base="${XDG_DATA_HOME:-$HOME/.local/share}"
dest="$base/glide"
case "$base" in /*) ;; *) echo 'XDG_DATA_HOME must be an absolute path.' >&2; exit 1;; esac
editor_only=false
venv=false
for option in "$@"; do
    case "$option" in
        --editor-only) editor_only=true ;;
        --venv) venv=true ;;
        *) echo "Unknown option: $option" >&2; exit 1 ;;
    esac
done
python=${GLIDE_PYTHON:-$(command -v python3 || true)}
if [[ -z $python ]] || ! "$python" -c 'import sys;sys.exit(sys.version_info < (3,10))'; then
    echo 'Install Python 3.10 or newer, then run this installer again.' >&2; exit 1
fi
check() { "$1" -c 'import yaml;from PyQt6 import QtWidgets, QtDBus;from PyQt6.QtDBus import QDBusPendingReply' 2>/dev/null; }
if ! check "$python"; then
    if [[ -x "$dest/venv/bin/python" ]] && check "$dest/venv/bin/python"; then
        python="$dest/venv/bin/python"
    else
        echo 'Glide needs PyQt6 and PyYAML. You can use distribution packages or a private environment.'
        if ! "$venv"; then
            read -r -p 'Download Python wheels from PyPI into a private Glide environment? [y/N] ' answer || exit 1
            [[ $answer == [yY] || $answer == yes ]] || exit 1
        fi
        "$python" -m venv "$dest/venv" || { echo 'Install Python venv support (python3-venv on Debian/Ubuntu).'; exit 1; }
        python="$dest/venv/bin/python"
        "$python" -m pip install --only-binary=:all: 'PyQt6>=6.5,<7' 'PyYAML>=6,<7'
        check "$python" || { echo 'Missing Qt system libraries. See README troubleshooting.'; exit 1; }
    fi
fi
mkdir -p "$dest" "$base/applications"
install -m644 glide.py glide.svg engine_setup.py setup.sh "$dest/"
entry="$base/applications/local.glide.desktop"
"$python" - "$dest" "$entry" "$python" <<'PY'
import sys,shlex
from pathlib import Path
root, desktop, python = sys.argv[1:]
if any(char in root+python for char in '\n\r') or not Path(python).is_absolute():
    raise SystemExit("Expected absolute Python and data paths without newlines")
path = root.replace('\\', '\\\\')
launcher=Path(root)/"glide-launch"
launcher.write_text('#!/bin/sh\nexec '+shlex.join([python,root+'/glide.py'])+' "$@"\n')
launcher.chmod(0o755)
quoted = ''.join('\\\\'+c if c in '"$`\\' else c for c in path).replace('%','%%')
Path(desktop).write_text(f"""[Desktop Entry]
Type=Application
Name=Glide
GenericName=Touchpad Gesture Editor
Comment=Customize swipes and pinches per application
Exec="{quoted}/glide-launch"
Icon={path}/glide.svg
Terminal=false
Categories=Settings;
Keywords=Touchpad;Swipe;Pinch;Gestures;
""")
PY
if command -v desktop-file-validate >/dev/null; then desktop-file-validate "$entry"; fi
echo "Glide installed. Open Glide in the application menu or run $dest/glide-launch"
if ! "$editor_only"; then
    "$python" "$dest/engine_setup.py"
fi
