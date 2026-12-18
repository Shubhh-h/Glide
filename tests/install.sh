#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
export HOME="$temp" XDG_DATA_HOME="$temp/my data" XDG_CONFIG_HOME="$temp/config"
mkdir -p "$XDG_CONFIG_HOME/glide"
echo sample > "$XDG_CONFIG_HOME/glide/profiles.json"
bash install.sh --editor-only
bash install.sh --editor-only
cmp glide.py "$XDG_DATA_HOME/glide/glide.py"
desktop-file-validate "$XDG_DATA_HOME/applications/local.glide.desktop"
bash uninstall.sh
test ! -e "$XDG_DATA_HOME/applications/local.glide.desktop"
test ! -e "$XDG_DATA_HOME/glide/glide.py"
grep -qx sample "$XDG_CONFIG_HOME/glide/profiles.json"
