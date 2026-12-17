# SPDX-License-Identifier: GPL-3.0-only
"""Run without a compositor or access to the user's InputActions service."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=/nonexistent-glide-test-bus"
import yaml
from PyQt6.QtTest import QTest

import glide as g


class Gestures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = g.create_app()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        paths = patch.multiple(
            g,
            store=root / "profiles.json",
            config=root / "config.yaml",
            speedfile=root / "sensitivity.json",
        )
        paths.start()
        self.addCleanup(paths.stop)
        self.w = g.Glide()
        self.addCleanup(self.w.deleteLater)

    def test_browser_overrides_global(self):
        rules = yaml.safe_load(g.compile_rules(g.defaults))["touchpad"]["gestures"]
        left = [r for r in rules if r["fingers"] == 3 and r["direction"] == "left"]
        firefox = next(r for r in left if "$window_class == firefox" in r["conditions"])
        self.assertEqual(
            firefox["actions"][0]["input"][0]["keyboard"], ["leftctrl+tab"]
        )
        self.assertIn("$window_class != firefox", left[-1]["conditions"])
        self.assertFalse(any(r["fingers"] == 2 for r in rules))

    def test_system_default_excludes_global(self):
        self.w.data["firefox"]["4:0"] = "System default"
        rules = yaml.safe_load(g.compile_rules(self.w.data))["touchpad"]["gestures"]
        matches = [r for r in rules if r["fingers"] == 4 and r["direction"] == "left"]
        self.assertEqual(len(matches), 1)
        self.assertIn("$window_class != firefox", matches[0]["conditions"])

    def test_live_update_keeps_pending_edits_separate(self):
        self.assertTrue(self.w.save())
        self.w.boxes[0].setCurrentText("Mute")
        self.w.change(0)
        volume = self.w.sliders["Volume"]
        volume.setSliderDown(True)
        volume.setValue(200)
        QTest.qWait(200)
        self.assertEqual(g.read_speeds()["Volume"], 200)
        self.assertTrue(volume.isSliderDown())
        rules = yaml.safe_load(g.config.read_text())["touchpad"]["gestures"]
        intervals = {
            r["direction"]: r["actions"][0]["interval"]
            for r in rules
            if r["fingers"] == 4
        }
        self.assertEqual(intervals, dict(left=12, right=12, up=6, down=6))
        volume.setSliderDown(False)
        self.w.undo_speed()
        self.assertEqual(g.read_speeds()["Volume"], 100)
        self.w.discard_edits()
        self.assertFalse(self.w.dirty())

    def test_failed_reload_rolls_back(self):
        self.assertTrue(self.w.save())
        old = g.config.read_bytes()
        with patch.object(self.w, "reload", side_effect=ValueError("Rejected")):
            self.w.sliders["Brightness"].setValue(70)
            self.assertFalse(self.w.flush())
        self.assertEqual(old, g.config.read_bytes())
        self.assertEqual(self.w.speeds()["Brightness"], 100)

    def test_foreign_config_is_preserved(self):
        g.config.write_text("touchpad: {}\n")
        w = g.Glide()
        self.assertFalse(w.save())
        self.assertEqual(g.config.read_text(), "touchpad: {}\n")
        w.deleteLater()

    def test_external_edit_is_preserved(self):
        self.assertTrue(self.w.save())
        g.config.write_text("changed externally")
        self.assertFalse(self.w.save())
        self.assertEqual(g.config.read_text(), "changed externally")

    def test_all_motion_actions(self):
        for fingers in (2, 3, 4):
            for i in range(6):
                for name, shortcut in g.continuous.items():
                    rules = g.compile_rules({g.globalName: {f"{fingers}:{i}": name}})
                    act = yaml.safe_load(rules)["touchpad"]["gestures"][0]["actions"][0]
                    self.assertEqual(
                        act,
                        {
                            "on": "update",
                            "interval": 12 if i < 4 else 0.02,
                            "plasma_shortcut": shortcut,
                        },
                    )
