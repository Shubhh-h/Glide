#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
if (( EUID == 0 )); then echo 'Run without sudo.' >&2; exit 1; fi
base="${XDG_DATA_HOME:-$HOME/.local/share}"
[[ "$base" == /* && ! -L "$base/glide" ]] || exit 1
for file in "$base/applications/local.glide.desktop" "$base/glide/"{glide.py,glide.svg,setup.sh}; do
  if [[ -f "$file" ]]; then unlink -- "$file"; fi
done
echo 'Glide editor removed. Profiles and InputActions remain. Disable InputActions in Desktop Effects to stop gestures.'
