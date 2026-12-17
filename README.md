<p align="center"><img src="glide.svg" width="76" alt=""></p>

<h1 align="center">Glide</h1>

<p align="center"><strong>Give the same swipe a different job in every app.</strong><br>
A touchpad gesture editor for KDE Plasma on Wayland, powered by InputActions.</p>

<p align="center"><a href="https://github.com/Shubhh-h/Glide/archive/refs/heads/main.zip">Download ZIP</a> · <a href="#install">Install</a> · <a href="#first-swipe">First swipe</a> · <a href="#app-profiles">App profiles</a> · <a href="#troubleshooting">Troubleshooting</a></p>

![Glide showing four-finger brightness and volume controls with separate sensitivity sliders](docs/images/controls.png)

Swipe left with three fingers to switch apps. In Firefox, use that same swipe to move to the next tab. With four fingers, slide up and down for volume or left and right for brightness. Both controls follow your movement and stop when you pause.

Glide writes the rules. The [InputActions KWin plugin](https://wiki.inputactions.org/main/getting-started/installation/kwin.html) runs them, so you can close the editor after setup.

## Install

**Check your desktop first.** Run `echo "$XDG_CURRENT_DESKTOP $XDG_SESSION_TYPE"`. This setup targets **KDE Plasma 6 on Wayland** and a multitouch touchpad. It doesn't provide a gesture engine for GNOME, X11, Windows or macOS.

Tested on EndeavourOS with KWin 6.8.4 and InputActions 0.9.2.1. Other distributions need a compatible InputActions build. The editor and the plugin are installed separately.

### 1. Get the editor

Choose **Code → Download ZIP** on GitHub. Extract the archive and open a terminal inside the folder containing `install.sh`. If you already have Python 3.10+, PyQt6 with QtDBus and PyYAML in your system Python, skip to step 2.

<details open>
<summary>Arch Linux and EndeavourOS</summary>

```bash
sudo pacman -S --needed python python-pyqt6 python-yaml
```

For the optional in-app AUR helper, you also need `yay`, `konsole`, `qt6-tools` and `kwriteconfig6`.

</details>

<details>
<summary>Fedora KDE</summary>

```bash
sudo dnf install python3 python3-pyqt6 python3-pyyaml
```

See the [Fedora PyQt6 package](https://packages.fedoraproject.org/pkgs/python-pyqt6/python3-pyqt6/).

</details>

<details>
<summary>Debian and Kubuntu with Plasma 6</summary>

```bash
sudo apt install python3 python3-pyqt6 python3-yaml
```

Check your Plasma version separately. Having [PyQt6](https://packages.ubuntu.com/noble/amd64/python/python3-pyqt6) installed does not guarantee compatibility with the KWin plugin.

</details>

### 2. Install for your account

```bash
bash install.sh
```

Run without sudo. This checks dependencies and adds **Glide** to the application menu. It doesn't install the plugin or change any gesture rules. To try the editor without installing a launcher, run `/usr/bin/python3 glide.py`.

### 3. Enable the engine

If you already use InputActions, **back up your configuration before continuing**. Glide manages the entire user configuration. It refuses to overwrite an unrecognized nonempty file and does not merge handwritten rules.

- **Already running InputActions?** Open Glide and click **Refresh**. Look for **Engine active**.
- **Arch with the optional helper?** Click **Set up engine**. Review the community [AUR package](https://aur.archlinux.org/packages/inputactions-kwin) and build prompts before approving. The helper installs the plugin, loads it and enables it for future sessions.
- **Other setups?** Follow the [InputActions KWin installation guide](https://wiki.inputactions.org/main/getting-started/installation/kwin.html) for your distribution. Enable **InputActions** in KDE's **Desktop Effects**, then refresh Glide.

Save open work before installing a compositor plugin. If you've just updated KWin or the plugin, you may need to sign out and back in.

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

1. Choose **Pick a window** and click the app. Glide uses the window class KWin reports. You can also enter it with **Add by class**.
2. Choose two, three or four fingers, then a swipe direction or pinch.
3. Select an action or **Record shortcut…** for a single key combination.
4. Click **Apply mappings** to save all pending profiles, or **Discard** to keep the previous assignments.

**Inherit** follows the global mapping. **System default** bypasses Glide for that gesture in the selected app. The starter profiles use `google-chrome`, `firefox` and `code`. Your installation may use different names.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Editor opens but gestures have no effect | Confirm KDE Wayland, the InputActions effect and a touchpad that reports the requested finger count. Click **Refresh**. |
| Gestures stopped after a Plasma update | Rebuild or reinstall InputActions for your exact KWin version, then sign out and back in. |
| App override is ignored | Use **Pick a window** to check the actual class, including capitalization. |
| Two-finger scrolling changed | Restore the affected swipes to **System default**. |
| Brightness or volume is unresponsive | Check KDE's small-step screen brightness and audio shortcuts. Display brightness also needs hardware support. |
| Existing rules detected | Move your own configuration to a safe backup before letting Glide create a new one. A system-wide file at `/etc/inputactions/config.yaml` takes priority. |

If the InputActions CLI is installed, run `inputactions config issues` for diagnostics. Recorded shortcuts use Linux key names and may differ on non-US keyboard layouts.

## Files, updates and removal

Glide stores profiles and speeds in `~/.config/glide/` and writes `~/.config/inputactions/config.yaml`. It saves the pre-change configuration as `config.previous` on the first change to an existing configuration in a session. Keep a separate backup for long-term recovery. Glide respects `XDG_CONFIG_HOME` and the installer respects `XDG_DATA_HOME`.

- **Update** by closing Glide and running `bash install.sh` from the new source folder.
- **Uninstall the editor** with `bash uninstall.sh`. It preserves settings and the engine.
- **Stop custom gestures** by disabling InputActions in Desktop Effects. Restore your original configuration before re-enabling it if you used InputActions previously.

## Development

Run from the repository root with the editor dependencies installed.

```bash
python3 -m unittest discover -s tests -v
bash tests/install.sh
```

The editor tests use a temporary configuration and an isolated D-Bus address. The installer test requires `desktop-file-validate` from `desktop-file-utils`. It exercises installation, reinstall and removal in a temporary home. Physical gestures still need testing on a real touchpad.

Glide uses [PyQt6](https://www.riverbankcomputing.com/software/pyqt/), [PyYAML](https://pyyaml.org/) and [InputActions](https://github.com/InputActions/kwin). The engine is a separate project and isn't bundled in this repository.

## License

Glide is licensed under the [GNU General Public License version 3 only](LICENSE) (`GPL-3.0-only`). The editor uses [PyQt6 under its GPLv3 option](https://www.riverbankcomputing.com/software/pyqt/). Separately installed dependencies retain their own licenses.
