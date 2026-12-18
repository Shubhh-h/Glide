# SPDX-License-Identifier: GPL-3.0-only
"""Interactive InputActions setup. Never invoke the editor or this script as root."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from PyQt6.QtCore import QCoreApplication
from PyQt6.QtDBus import QDBusConnection, QDBusMessage

import glide as g

INSTALLER = "https://raw.githubusercontent.com/InputActions/installer/c13785857ec3eacd3951ff664a9a600265bf2d83/install.sh"
DIGEST = "9adaf87d5897ecfd2a833d9c86bc464dad35baa3e342fd9c1794fdd35b7e9893"
PACKAGES = {
    "pacman": (
        "-S --needed",
        "base-devel git cmake extra-cmake-modules qt6-declarative qt6-tools yaml-cpp libevdev cli11",
        "kwin vulkan-headers",
        "libinput systemd wayland",
    ),
    "apt-get": (
        "install",
        "git cmake make g++ extra-cmake-modules qt6-declarative-dev qt6-tools-dev gettext libyaml-cpp-dev libxkbcommon-dev pkg-config libevdev-dev libcli11-dev",
        "kwin-dev libkf6configwidgets-dev libkf6kcmutils-dev libdrm-dev libvulkan-dev libepoxy-dev",
        "libudev-dev libinput-dev libwayland-dev systemd-dev",
    ),
    "dnf": (
        "install",
        "git cmake make extra-cmake-modules gcc-c++ qt6-qtbase-devel qt6-qtdeclarative-devel yaml-cpp-devel libevdev-devel wayland-devel cli11-devel",
        "kwin-devel kf6-ki18n-devel kf6-kguiaddons-devel kf6-kcmutils-devel kf6-kconfigwidgets-devel libepoxy-devel libdrm-devel vulkan-headers",
        "libinput-devel systemd-devel",
    ),
    "zypper": (
        "install",
        "git cmake-full make gcc-c++ kf6-extra-cmake-modules qt6-declarative-devel yaml-cpp-devel libevdev-devel cli11-devel libxkbcommon-devel",
        "kwin6-devel kf6-kguiaddons-devel kf6-kconfigwidgets-devel kf6-ki18n-devel kf6-kcmutils-devel libepoxy-devel",
        "libudev-devel libinput-devel wayland-devel pkgconfig(systemd)",
    ),
}


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def manager():
    if Path("/run/ostree-booted").exists() or Path("/etc/NIXOS").exists():
        raise RuntimeError("Immutable and NixOS hosts require native packaging.")
    for name in PACKAGES:
        if shutil.which(name):
            return name
    raise RuntimeError("No supported package manager found.")


def dependencies(target):
    name = manager()
    flags, base, kwin, standalone = PACKAGES[name]
    extra = {"Plasma": kwin, "Hyprland": ""}.get(target, standalone)
    run("sudo", name, *flags.split(), *base.split(), *extra.split())


def service():
    bus = QDBusConnection.sessionBus()
    return (
        bus.isConnected()
        and bus.interface().isServiceRegistered("org.inputactions").value()
    )


def wait_active():
    for _ in range(30):
        if service():
            return
        time.sleep(0.4)
    raise RuntimeError(
        "InputActions has not appeared on the session bus. A fresh login may be needed."
    )


def upstream(target):
    # Use the official installation procedure in a fresh directory. Never reuse
    # or reset a user's existing git worktree. Verify the helper before execution.
    with urllib.request.urlopen(INSTALLER, timeout=30) as response:
        source = response.read()
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise RuntimeError("Upstream installer checksum mismatch. Nothing executed.")
    dependencies(target)
    with tempfile.TemporaryDirectory(prefix="glide-build-", dir="/tmp") as tmp:
        script = Path(tmp) / "installer.sh"
        script.write_bytes(source)
        args = {"Plasma": ["--kwin", "--latest-stable"], "Hyprland": ["--latest"]}.get(
            target, ["--standalone", "--latest"]
        )
        run(
            "bash",
            str(script),
            "--ctl",
            *args,
            cwd=tmp,
            env=dict(os.environ, XDG_DATA_HOME=tmp),
        )


def kwin_call(method):
    msg = QDBusMessage.createMethodCall(
        "org.kde.KWin", "/Effects", "org.kde.kwin.Effects", method
    )
    msg.setArguments(["kwin_gestures"])
    reply = QDBusConnection.sessionBus().call(msg, timeout=6000)
    if reply.errorMessage():
        raise RuntimeError(reply.errorMessage())
    return bool(reply.arguments() and reply.arguments()[0])


def plasma():
    if not kwin_call("isEffectLoaded"):
        existing = any(
            Path("/usr/lib").glob("**/kwin/effects/plugins/kwin_gestures.so")
        ) or any(Path("/usr/lib64").glob("**/kwin/effects/plugins/kwin_gestures.so"))
        if not existing and not kwin_call("loadEffect"):
            helper = shutil.which("yay") or shutil.which("paru")
            if helper and shutil.which("pacman"):
                run(helper, "-S", "--needed", "inputactions-kwin", cwd=Path.home())
            else:
                upstream("Plasma")
        if not service():
            kwin_call("loadEffect")
    wait_active()
    run(
        "kwriteconfig6",
        "--file",
        "kwinrc",
        "--group",
        "Plugins",
        "--key",
        "kwin_gesturesEnabled",
        "--type",
        "bool",
        "true",
    )


def autostart(name, command, extra=""):
    path = g.home / "autostart" / ("glide-" + name + ".desktop")
    header = "[Desktop Entry]\n# Managed by Glide\n"
    if path.exists() and not path.read_text().startswith(header):
        raise RuntimeError(f"Existing autostart entry preserved: {path}")
    g.write(
        path,
        header
        + "Type=Application\nName=Glide InputActions\nExec="
        + command
        + "\nTerminal=false\n"
        + extra,
    )


def hyprland():
    if not shutil.which("hyprpm"):
        raise RuntimeError("Hyprland's hyprpm utility is missing.")
    installed = subprocess.check_output(["hyprpm", "list"], text=True)
    if "inputactions" not in installed.lower():
        if not shutil.which("inputactions"):
            upstream("Hyprland")
        else:
            dependencies("Hyprland")
        run("hyprpm", "add", "https://github.com/InputActions/hyprland")
    run("hyprpm", "enable", "InputActions")
    run("hyprpm", "reload")
    wait_active()
    autostart("hyprland", "hyprpm reload", "OnlyShowIn=Hyprland;\n")


def standalone():
    if not Path("/run/systemd/system").is_dir():
        raise RuntimeError("Automatic standalone setup requires systemd.")
    if not shutil.which("inputactions-client"):
        if shutil.which("inputactionsd"):
            raise RuntimeError(
                "Partial installation found. Check the existing daemon first."
            )
        upstream("standalone")
    run("sudo", "systemctl", "daemon-reload")
    run("sudo", "systemctl", "enable", "--now", "inputactionsd")
    run("systemctl", "is-active", "--quiet", "inputactionsd")
    if not service():
        logs = g.home / "glide"
        logs.mkdir(parents=True, exist_ok=True)
        with (logs / "client.log").open("w") as stream:
            subprocess.Popen(
                ["inputactions-client"],
                stdin=subprocess.DEVNULL,
                stdout=stream,
                stderr=stream,
                start_new_session=True,
            )
    wait_active()
    autostart(
        "client",
        "inputactions-client",
        "NotShowIn=KDE;Hyprland;\n" if g.desktop != "X11" else "NotShowIn=Hyprland;\n",
    )
    if g.desktop == "GNOME":
        tool = shutil.which("gnome-extensions")
        if (
            not tool
            or subprocess.run(
                [tool, "enable", "inputactions@inputactions.org"]
            ).returncode
        ):
            print(
                "GNOME window profiles may need a fresh login and extension approval."
            )


def configure():
    # Only seed a genuinely new profile. An existing engine may belong to another app.
    if (
        Path("/etc/inputactions/config.yaml").exists()
        or g.store.exists()
        or (g.config.exists() and g.config.read_text().strip())
    ):
        print("Existing settings preserved.")
        issues = g.inspect_engine()
        if issues:
            raise RuntimeError(issues)
        return
    old = g.config.read_text() if g.config.exists() else ""
    try:
        g.write(g.config, g.compile_rules(g.defaults))
        issues = g.inspect_engine("reloadConfig")
        if issues:
            raise RuntimeError(issues)
        g.write(g.store, json.dumps(g.defaults, indent=2))
    except Exception:
        g.write(g.config, old)
        g.inspect_engine("reloadConfig")
        raise
    print("Starter gestures activated.")


def main():
    if os.geteuid() == 0:
        raise RuntimeError("Run Glide as a desktop user without sudo.")
    if service():
        print("Reusing the running InputActions engine.")
    else:
        if g.desktop == "Generic" or not QDBusConnection.sessionBus().isConnected():
            raise RuntimeError(
                "Run the installer inside a graphical Linux desktop with session D-Bus."
            )
        backend = {"Plasma": plasma, "Hyprland": hyprland}.get(g.desktop, standalone)
        print(f"Detected {g.desktop}. Glide can install and enable InputActions now.")
        if backend == standalone:
            print(
                "Experimental standalone mode installs a privileged system input service and an autostart client. It can process keyboard, mouse and touchpad input. Do not combine with compositor plugins."
            )
        else:
            print("The plugin runs inside your compositor. Save open work first.")
        print(
            "Setup may install build dependencies, download and build third-party InputActions code, use sudo and enable it at login."
        )
        if input("Continue with engine setup? [Y/n] ").strip().lower() not in (
            "",
            "y",
            "yes",
        ):
            print("Engine skipped. Glide editor installed.")
            return
        backend()
    configure()
    print("InputActions is responding. Open Glide from the application menu.")


if __name__ == "__main__":
    app = QCoreApplication(sys.argv)
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        print(
            f"Editor installed. Engine setup incomplete: {exc or 'interrupted'}",
            file=sys.stderr,
        )
        print(
            "Retry inside your desktop with bash Glide-Linux.run or see",
            g.guide(g.desktop),
            file=sys.stderr,
        )
        sys.exit(2)
