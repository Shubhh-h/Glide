#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
if (( EUID == 0 )); then echo 'Run this installer as your desktop user without sudo.' >&2; exit 1; fi
python=/usr/bin/python3
if ! "$python" -c 'import sys, yaml; from PyQt6 import QtWidgets,QtDBus; assert sys.version_info >= (3,10) and QtWidgets.QKeySequenceEdit' 2>/dev/null; then
  echo 'Install Python 3.10+, PyQt6 with QtDBus and Qt 6, and PyYAML for /usr/bin/python3.' >&2
  if command -v pacman >/dev/null; then echo 'On Arch run sudo pacman -S --needed python python-pyqt6 python-yaml'; fi
  exit 1
fi
base="${XDG_DATA_HOME:-$HOME/.local/share}"
dest="$base/glide"
case "$base" in /*) ;; *) echo 'XDG_DATA_HOME must be an absolute path.' >&2; exit 1;; esac
mkdir -p "$dest" "$base/applications"
install -m644 glide.py glide.svg setup.sh "$dest/"
entry="$base/applications/local.glide.desktop"
"$python" - "$dest" "$entry" <<'PY'
import sys
from pathlib import Path
root, desktop = sys.argv[1:]
if any(char in root for char in '\n\r'):
    raise SystemExit("Unsupported data directory")
path = root.replace('\\', '\\\\')
quoted = ''.join('\\\\'+c if c in '"$`\\' else c for c in path).replace('%','%%')
Path(desktop).write_text(f"""[Desktop Entry]
Type=Application
Name=Glide
GenericName=Touchpad Gesture Editor
Comment=Customize swipes and pinches per application
Exec=/usr/bin/python3 "{quoted}/glide.py"
Icon={path}/glide.svg
Terminal=false
Categories=Settings;Qt;Accessibility;
Keywords=Touchpad;Swipe;Pinch;Gestures;
""")
PY
if command -v desktop-file-validate >/dev/null; then desktop-file-validate "$entry"; fi
echo 'Glide installed. Open Glide in the application menu.'
echo 'Gesture handling requires KDE Plasma Wayland and the InputActions KWin plugin.'
