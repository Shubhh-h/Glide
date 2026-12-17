#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Optional Arch helper. Run from a Plasma Wayland desktop terminal.
set -euo pipefail
cd "$HOME"
if (( EUID == 0 )); then echo 'Run without sudo.' >&2; exit 1; fi
if [[ ${XDG_SESSION_TYPE:-} != wayland ]] || ! command -v pacman >/dev/null; then
  echo 'Use this helper on Arch-based Plasma Wayland desktops only.'; exit 1
fi
if ! pacman -Q inputactions-kwin >/dev/null 2>&1; then
  if ! command -v yay >/dev/null; then echo 'Install inputactions-kwin from the AUR, then rerun this helper.'; exit 1; fi
  yay -S --needed inputactions-kwin
fi
for tool in qdbus6 kwriteconfig6; do command -v "$tool" >/dev/null || { echo "Missing $tool. Enable InputActions manually in Desktop Effects."; exit 1; }; done
loaded() { qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadedEffects | grep -x kwin_gestures >/dev/null; }
if ! loaded; then qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect kwin_gestures; fi
loaded || { echo 'Plugin failed to load. Check the KWin version and rebuild the plugin.'; exit 1; }
kwriteconfig6 --file kwinrc --group Plugins --key kwin_gesturesEnabled --type bool true
issues=$(qdbus6 org.inputactions / org.inputactions.reloadConfig)
if [[ -n "$issues" ]]; then printf '%s\n' "$issues"; exit 1; fi
echo 'InputActions loaded. Return to Glide and click Refresh.'
