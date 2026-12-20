import os
import subprocess
import sys
import unittest
from build_release import packaging_environment
from journey_release import verify_assets
from journey_theme import button_palette, sector_ui_accent, CONTROL, PRIMARY, TEXT, RECORD, DANGER
from journey_engine import SECTORS


class ReleaseTests(unittest.TestCase):
    def test_packaging_does_not_open_kivy_window(self):
        original_window = os.environ.get("KIVY_WINDOW")
        env = packaging_environment()
        self.assertEqual(os.environ.get("KIVY_WINDOW"), original_window)
        # Importing this module normally creates a graphical window.
        # PyInstaller's Windows DLL discovery imports collected packages.
        result = subprocess.run(
            [sys.executable, "-c",
             "from kivy.core.window import Window; assert Window is None"],
            env=env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_asset_manifest(self):
        verify_assets()

    def test_theme_roles(self):
        self.assertEqual(button_palette("secondary")[0],CONTROL)
        self.assertEqual(button_palette("primary")[0],PRIMARY)
        self.assertEqual(button_palette("secondary")[2],TEXT)
        self.assertEqual(button_palette("danger")[2],DANGER)
        for sector in SECTORS:
            accent=sector_ui_accent(sector.accent)
            self.assertTrue(all(0<=v<=1 for v in accent))
        self.assertNotEqual(RECORD,DANGER)
