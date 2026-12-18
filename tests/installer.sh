#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
export HOME="$temp" XDG_DATA_HOME="$temp/data with spaces" XDG_CONFIG_HOME="$temp/config"
export GLIDE_PYTHON="${GLIDE_PYTHON:-$(command -v python3)}"
"$GLIDE_PYTHON" tools/build.py "$temp/Glide-Linux.run"
cd "$temp"
bash Glide-Linux.run --editor-only
test -x "$XDG_DATA_HOME/glide/glide-launch"
export QT_QPA_PLATFORM=offscreen DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent-glide-test-bus
cd "$XDG_DATA_HOME/glide"
"$GLIDE_PYTHON" -c 'import glide; app=glide.create_app(); window=glide.Glide(); assert window.save(),window.status.text()'
cd "$temp"
bash Glide-Linux.run --uninstall
test ! -e "$XDG_DATA_HOME/glide/glide-launch"
test -s "$XDG_CONFIG_HOME/glide/profiles.json"
