# SPDX-License-Identifier: GPL-3.0-only
"""Exercise installation branches without installing system packages."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import engine_setup as e


class EngineSetup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        changes = patch.multiple(
            e.g,
            home=root,
            store=root / "glide/profiles.json",
            config=root / "inputactions/config.yaml",
            speedfile=root / "glide/sensitivity.json",
            desktop="Plasma",
        )
        changes.start()
        self.addCleanup(changes.stop)

    def test_running_engine_preserves_foreign_settings(self):
        e.g.write(e.g.config, "touchpad: {}")
        with (
            patch.object(e, "service", return_value=True),
            patch.object(e, "run") as run,
            patch.object(e.g, "inspect_engine", return_value=""),
            patch("os.geteuid", return_value=1000),
        ):
            e.main()
        run.assert_not_called()
        self.assertEqual(e.g.config.read_text(), "touchpad: {}")
        self.assertFalse(e.g.store.exists())

    def test_rejected_setup_does_nothing(self):
        with (
            patch("os.geteuid", return_value=1000),
            patch.object(e, "service", return_value=False),
            patch.object(e, "QDBusConnection"),
            patch("builtins.input", return_value="n"),
            patch.object(e, "plasma") as backend,
        ):
            e.main()
        backend.assert_not_called()
        self.assertFalse(e.g.config.exists())

    def test_bad_checksum_stops_before_dependencies(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"invalid"
        with (
            patch("urllib.request.urlopen", return_value=response),
            patch.object(e, "dependencies") as deps,
        ):
            with self.assertRaisesRegex(RuntimeError, "checksum"):
                e.upstream("Plasma")
        deps.assert_not_called()

    def test_rejected_defaults_rolled_back(self):
        with patch.object(e.g, "inspect_engine", side_effect=["parse error", ""]):
            with self.assertRaisesRegex(RuntimeError, "parse error"):
                e.configure()
        self.assertEqual(e.g.config.read_text(), "")
        self.assertFalse(e.g.store.exists())

    def test_disabled_plugin_is_loaded_before_installing(self):
        with (
            patch.object(e, "kwin_call", side_effect=[False, True]) as call,
            patch.object(e, "run") as run,
            patch.object(e, "wait_active"),
            patch.object(e, "service", return_value=True),
            patch.object(Path, "glob", return_value=[]),
            patch.object(e, "upstream") as build,
        ):
            e.plasma()
        build.assert_not_called()
        self.assertEqual(call.call_args.args[0], "loadEffect")
        self.assertIn("kwin_gesturesEnabled", run.call_args.args)

    def test_arch_fresh_install(self):
        with (
            patch.object(e, "kwin_call", side_effect=[False, False, True]),
            patch.object(e, "run") as run,
            patch.object(e, "wait_active"),
            patch.object(e, "service", return_value=False),
            patch.object(Path, "glob", return_value=[]),
            patch("shutil.which", side_effect=lambda s: s),
        ):
            e.plasma()
        self.assertIn("inputactions-kwin", run.call_args_list[0].args)

    def test_hyprland_plugin(self):
        with (
            patch("shutil.which", return_value="/bin/tool"),
            patch.object(e, "run") as run,
            patch.object(e, "dependencies"),
            patch.object(e, "wait_active"),
            patch("subprocess.check_output", return_value=""),
        ):
            e.hyprland()
        self.assertIn(
            ("hyprpm", "enable", "InputActions"), [c.args for c in run.call_args_list]
        )
        self.assertIn(
            "hyprpm reload", (e.g.home / "autostart/glide-hyprland.desktop").read_text()
        )

    def test_standalone_activation(self):
        with (
            patch("shutil.which", return_value="/bin/tool"),
            patch.object(e, "run") as run,
            patch.object(e, "wait_active"),
            patch.object(e, "service", return_value=True),
            patch.object(Path, "is_dir", return_value=True),
        ):
            e.standalone()
        self.assertIn(
            ("sudo", "systemctl", "enable", "--now", "inputactionsd"),
            [c.args for c in run.call_args_list],
        )
        self.assertIn(
            "inputactions-client",
            (e.g.home / "autostart/glide-client.desktop").read_text(),
        )
