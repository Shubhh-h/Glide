<p align="center"><img src="glide.svg" width="76" alt=""></p>

<h1 align="center">Glide</h1>

<p align="center"><strong>Give the same swipe a different job in every app.</strong><br>
A Linux touchpad gesture editor powered by InputActions.</p>

<p align="center"><a href="https://github.com/Shubhh-h/Glide/releases/latest/download/Glide-Linux.run">Download Linux installer</a> · <a href="#install">Install</a> · <a href="#first-swipe">First swipe</a> · <a href="#app-profiles">App profiles</a> · <a href="#troubleshooting">Troubleshooting</a></p>

![Glide showing four-finger brightness and volume controls with separate sensitivity sliders](docs/images/controls.png)

Swipe left with three fingers to switch apps. In Firefox, use that same swipe to move to the next tab. With four fingers, slide up and down for volume or left and right for brightness. Both controls follow your movement and stop when you pause.

Glide installs the editor and offers to set up the matching InputActions engine in the same terminal. You can close Glide after the engine starts.

## Install

### 1. Download Glide

[**Download Glide-Linux.run**](https://github.com/Shubhh-h/Glide/releases/latest/download/Glide-Linux.run) · [Release notes and checksums](https://github.com/Shubhh-h/Glide/releases/latest) · [Source ZIP](https://github.com/Shubhh-h/Glide/archive/refs/heads/main.zip)

Open a terminal in the download folder and run this as your desktop user, without sudo.

```bash
bash Glide-Linux.run
```

Accept the engine setup prompt and review any package manager, build and administrator prompts. Save your work before loading a compositor plugin. A fresh install activates the starter gestures. Existing settings are preserved. Open **Glide** from the application menu.

For the editor alone, run `bash Glide-Linux.run --editor-only`. If setup fails, the installer leaves the editor installed, exits with status 2 and prints the relevant setup guide. Rerun the installer to retry.

The installer uses Bash, GNU core utilities, tar, gzip and Python 3.10+. It uses your existing PyQt6 and PyYAML when available. Otherwise it asks before downloading binary wheels into a private Python environment. This needs Python venv support, internet access and compatible wheels. A Qt graphical environment and session D-Bus are required. The installer contains source code and an integrity check, with no bundled compositor or privileged daemon.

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

### 2. How automatic engine setup works

Glide checks the session bus first. A running engine is reused. If no engine is running, Glide detects your desktop and asks before starting setup. It checks that InputActions responds and reports no configuration issues. This does not test your touchpad hardware.

- **Plasma Wayland:** Glide tries an existing KWin plugin first. On Arch with `yay` or `paru` it offers the community [inputactions-kwin package](https://aur.archlinux.org/packages/inputactions-kwin). Other supported systems build the plugin and command-line utility using the upstream installer. Glide loads the effect and enables it for later sessions.
- **Hyprland:** Requires `hyprpm`. Glide installs build dependencies and the control utility if needed, adds and enables the plugin and sets up an XDG autostart entry for `hyprpm reload`. Sessions without XDG autostart support need to run that command at login.
- **Standalone (experimental):** Requires systemd. The upstream installer installs a privileged input daemon and client. They can process keyboard, mouse and touchpad events. Glide enables the service and starts the client. It sets up XDG autostart and attempts GNOME extension activation. GNOME may require a fresh login and extension approval. Never run the standalone client and a compositor plugin together.

Source builds use `pacman`, `apt-get`, `dnf` or `zypper` to install dependencies. Glide checks the SHA-256 of a [specific upstream installer revision](https://github.com/InputActions/installer/blob/c13785857ec3eacd3951ff664a9a600265bf2d83/install.sh). That helper downloads additional third-party sources and installs system files with sudo. It selects stable releases for Plasma and development sources for standalone and the Hyprland control utility. Available packages and desktop versions vary. Immutable systems, unsupported package managers and non-systemd standalone sessions may need manual installation. Use the links below or **Setup guide** in Glide.

| Desktop | Engine | What to expect |
| --- | --- | --- |
| KDE Plasma 6 Wayland | [KWin plugin](https://wiki.inputactions.org/main/getting-started/installation/kwin.html) | Native Plasma actions, window picker, app profiles and small-step brightness and volume |
| Hyprland | [Hyprland plugin](https://wiki.inputactions.org/main/getting-started/installation/hyprland.html) | App IDs, keyboard shortcuts and media keys. Configure matching compositor bindings. |
| GNOME | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental. Requires the client, daemon and GNOME helper extension for window integration. |
| Sway and other Wayland compositors | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental. App rules need active-window information from the compositor. |
| Other X11 sessions, including Xfce and Cinnamon | [Standalone](https://wiki.inputactions.org/main/getting-started/installation/standalone.html) | Experimental global mappings only. Existing app profiles are preserved. |

The standalone engine is under development and cannot reliably suppress native touchpad gestures. Desktop shortcuts can conflict or have no binding. Outside Plasma, Glide uses simulated shortcuts and media keys. Brightness and volume steps depend on the desktop and display. Replace any unsuitable defaults with **Record shortcut…**. When switching desktops, reopen Glide and apply the mappings for the new session.

**Test coverage:** Plasma Wayland was tested with KWin 6.8.4 and InputActions 0.9.2.1 on EndeavourOS. Other session modes have editor and rule-generation tests. Real touchpad behavior on those desktops is unverified.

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
- **Stop custom gestures** by disabling the corresponding InputActions plugin or standalone client. Remove any Glide-created `glide-client.desktop` or `glide-hyprland.desktop` entry in your XDG autostart folder if you no longer want it. If no other user needs the standalone daemon, disable it with `sudo systemctl disable --now inputactionsd`. The editor uninstaller leaves separately installed engines and system dependencies alone. Restore your original configuration before re-enabling it if you used InputActions previously.

## Development

Run from the repository root with the editor dependencies installed.

```bash
python3 -m unittest discover -s tests -v
bash tests/install.sh
bash tests/installer.sh
python3 tools/build.py Glide-Linux.run
```

The engine tests simulate package installations without sudo. The editor tests use a temporary configuration and an isolated D-Bus address. The installer test requires `desktop-file-validate` from `desktop-file-utils`. It exercises installation, reinstall and removal in a temporary home. Physical gestures still need testing on a real touchpad.

Glide uses [PyQt6](https://www.riverbankcomputing.com/software/pyqt/), [PyYAML](https://pyyaml.org/) and [InputActions](https://github.com/InputActions/kwin). The engine is a separate project and isn't bundled in this repository.

## License

Glide is licensed under the [GNU General Public License version 3 only](LICENSE) (`GPL-3.0-only`). The editor uses [PyQt6 under its GPLv3 option](https://www.riverbankcomputing.com/software/pyqt/). Separately installed dependencies retain their own licenses.
