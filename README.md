<p align="center"><img src="glide.svg" width="76" alt=""></p>

<h1 align="center">Glide</h1>

<p align="center"><strong>Give the same swipe a different job in every app.</strong><br>
A Linux touchpad gesture editor powered by InputActions.</p>

<p align="center"><a href="https://github.com/Shubhh-h/Glide/releases/latest/download/Glide-Linux.run">Download Linux installer</a> · <a href="#install">Install</a> · <a href="#first-swipe">First swipe</a> · <a href="#app-profiles">App profiles</a> · <a href="#troubleshooting">Troubleshooting</a></p>

![Glide showing four-finger brightness and volume controls with separate sensitivity sliders](docs/images/controls.png)

Swipe left with three fingers to switch apps. In Firefox, use that same swipe to move to the next tab. With four fingers, slide up and down for volume or left and right for brightness. Both controls follow your movement and stop when you pause.

Glide writes the rules. The [InputActions KWin plugin](https://wiki.inputactions.org/main/getting-started/installation/kwin.html) runs them, so you can close the editor after setup.

## Install

### 1. Download Glide

[**Download Glide-Linux.run**](https://github.com/Shubhh-h/Glide/releases/latest/download/Glide-Linux.run) · [Release notes and checksums](https://github.com/Shubhh-h/Glide/releases/latest) · [Source ZIP](https://github.com/Shubhh-h/Glide/archive/refs/heads/main.zip)

Open a terminal in the download folder and run this as your desktop user, without sudo.

```bash
bash Glide-Linux.run
```

Open **Glide** from the application menu. The installer uses Bash, GNU core utilities, tar, gzip and Python 3.10+. It uses your existing PyQt6 and PyYAML when available. Otherwise it asks before downloading binary wheels into a private Python environment. This needs Python venv support, internet access and compatible wheels. A Qt graphical environment and session D-Bus are required. The installer contains source code and an integrity check, with no bundled compositor or privileged daemon.

<details>
<summary>Install from source or use distribution packages</summary>

Extract the source ZIP, open a terminal inside the project and run `bash install.sh`. Use `bash install.sh --venv` to accept the fallback download if dependencies are missing. To use a particular interpreter, set `GLIDE_PYTHON` to its absolute path. You can also run `python3 glide.py` directly after installing the dependencies.

| Distribution | Editor packages |
| --- | --- |
| Arch / EndeavourOS | `sudo pacman -S --needed python python-pyqt6 python-yaml` |
| Fedora | `sudo dnf install python3 python3-pyqt6 python3-pyyaml` |
| Debian / Ubuntu / Mint | `sudo apt install python3 python3-pyqt6 python3-yaml` |

If PyPI has no wheels for your CPU or C library, use distribution packages. On Debian-based systems, install `python3-venv` if the virtual environment step fails. Linux distributions vary in their Qt Wayland and X11 support packages.
</details>

### 2. Set up gestures for your desktop

Glide detects the current session and links **Setup guide** to the matching engine instructions. The editor can save settings offline. **Gestures require an active InputActions engine.** The installer leaves this system-level step to you. Do not run multiple engines at once.

| Desktop | Engine | What to expect |
| --- | --- | --- |
| KDE Plasma 6 Wayland | [KWin plugin](https://wiki.inputactions.org/main/getting-started/installation/kwin.html) | Native Plasma actions, window picker, app profiles and small-step brightness and volume |
| Hyprland | [Hyprland plugin](https://wiki.inputactions.org/main/getting-started/installation/hyprland.html) | App IDs, keyboard shortcuts and media keys. Configure matching compositor bindings. |
| GNOME | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental. Requires the client, daemon and GNOME helper extension for window integration. |
| Sway and other Wayland compositors | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental. App rules need active-window information from the compositor. |
| Other X11 sessions, including Xfce and Cinnamon | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental global mappings only. Existing app profiles are preserved. |

The standalone engine is under development and cannot reliably suppress native touchpad gestures. Desktop shortcuts can conflict or have no binding. Outside Plasma, Glide uses simulated shortcuts and media keys. Brightness and volume steps depend on the desktop and display. Replace any unsuitable defaults with **Record shortcut…**. When switching desktops, reopen Glide and apply the mappings for the new session.

**Test coverage:** Plasma Wayland was tested with KWin 6.8.4 and InputActions 0.9.2.1 on EndeavourOS. Other session modes have editor and rule-generation tests. Real touchpad behavior on those desktops is unverified.

**Arch + Plasma:** For optional in-app setup, install `yay`, `konsole`, `qt6-tools` and `kwriteconfig6`. Click **Set up engine** and review the community [AUR package](https://aur.archlinux.org/packages/inputactions-kwin) and build prompts. The helper enables InputActions in KWin. On other systems follow the linked engine instructions.

**Existing InputActions users:** Back up your configuration first. Glide manages the entire user configuration. It refuses to replace an unrecognized nonempty file and does not merge handwritten rules. If you already have an active engine, click **Refresh**.

## First swipe

Open **All apps → 4 fingers**, review the starter mappings, then click **Apply mappings** if shown. Try a short downward swipe to lower the volume. Move farther to change it more.

| Fingers | Gesture | Starter action |
| --- | --- | --- |
| 2 | Swipe or pinch | Leave scrolling and zoom to the system or app |
| 3 | Left / right | Switch apps / reverse switch |
| 3 | Up / down | Overview / show desktop |
| 4 | Left / right | Lower / raise screen brightness |
| 4 | Up / down | Raise / lower volume |

**Sensitivity saves as you drag.** Volume and brightness each have a 25–250% slider shared by all profiles. At 200%, the same movement produces about twice as many steps. **Undo** restores earlier speeds from this session. **Reset to 100%** restores both defaults. Neither action applies unfinished mapping edits.

## App profiles

| Firefox · browse tabs | Code · edit a shortcut |
| --- | --- |
| [![Firefox profile with three-finger tab gestures](docs/images/firefox.png)](docs/images/firefox.png) | [![Code profile with a pending Find assignment and a faster volume slider](docs/images/editor.png)](docs/images/editor.png) |

1. On Plasma use **Pick a window**. On desktops with active-window support, use **Add by class** and enter the exact class or app ID.
2. Choose two, three or four fingers, then a swipe direction or pinch.
3. Select an action or **Record shortcut…** for a single key combination.
4. Click **Apply mappings** to save all pending profiles, or **Discard** to keep the previous assignments.

**Inherit** follows the global mapping. **System default** bypasses Glide for that gesture in the selected app. The starter profiles use `google-chrome`, `firefox` and `code`. Your installation may use different names.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Editor opens but gestures have no effect | Confirm the appropriate engine is running and that your touchpad reports the requested finger count. Click **Refresh**. |
| Gestures stopped after a Plasma update | Rebuild or reinstall InputActions for your exact KWin version, then sign out and back in. |
| App override is ignored | Check the exact class or app ID, including capitalization, and verify active-window support. |
| Two-finger scrolling changed | Restore the affected swipes to **System default**. |
| Brightness or volume is unresponsive | Check media key bindings or Plasma small-step shortcuts. Display brightness also needs hardware support. |
| Existing rules detected | Move your own configuration to a safe backup before letting Glide create a new one. A system-wide file at `/etc/inputactions/config.yaml` takes priority. |

If the InputActions CLI is installed, run `inputactions config issues` for diagnostics. Recorded shortcuts use Linux key names and may differ on non-US keyboard layouts.

## Files, updates and removal

Glide stores profiles and speeds in `~/.config/glide/` and writes `~/.config/inputactions/config.yaml`. It saves the pre-change configuration as `config.previous` on the first change to an existing configuration in a session. Keep a separate backup for long-term recovery. Glide respects `XDG_CONFIG_HOME` and the installer respects `XDG_DATA_HOME`.

- **Update** by closing Glide and running `bash install.sh` from the new source folder.
- **Uninstall the editor** with `bash Glide-Linux.run --uninstall` or `bash uninstall.sh` from source. It preserves settings, the engine and any optional private environment in the Glide data folder.
- **Stop custom gestures** by disabling the corresponding InputActions plugin or standalone client. Restore your original configuration before re-enabling it if you used InputActions previously.

## Development

Run from the repository root with the editor dependencies installed.

```bash
python3 -m unittest discover -s tests -v
bash tests/install.sh
bash tests/installer.sh
python3 tools/build.py Glide-Linux.run
```

The editor tests use a temporary configuration and an isolated D-Bus address. The installer test requires `desktop-file-validate` from `desktop-file-utils`. It exercises installation, reinstall and removal in a temporary home. Physical gestures still need testing on a real touchpad.

Glide uses [PyQt6](https://www.riverbankcomputing.com/software/pyqt/), [PyYAML](https://pyyaml.org/) and [InputActions](https://github.com/InputActions/kwin). The engine is a separate project and isn't bundled in this repository.

## License

Glide is licensed under the [GNU General Public License version 3 only](LICENSE) (`GPL-3.0-only`). The editor uses [PyQt6 under its GPLv3 option](https://www.riverbankcomputing.com/software/pyqt/). Separately installed dependencies retain their own licenses.
