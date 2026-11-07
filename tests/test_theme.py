import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app import config
from app.config import DEFAULTS
from app.ui.theme import (
    current_theme,
    float_panel_style,
    normalize_theme,
    set_theme,
    settings_style,
    theme_colors,
)
from app.ui.windows import SettingsWindow


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qapp = QApplication.instance() or QApplication([])

    def test_theme_defaults_and_normalization(self):
        self.assertEqual(DEFAULTS["ui_theme"], "dark")
        self.assertEqual(normalize_theme("light"), "light")
        self.assertEqual(normalize_theme("invalid"), "dark")
        self.assertEqual(normalize_theme(None), "dark")

    def test_theme_styles_have_contrasting_dark_and_light_tokens(self):
        dark = theme_colors("dark")
        light = theme_colors("light")
        self.assertNotEqual(dark.text, light.text)
        self.assertIn(dark.text, settings_style("dark"))
        self.assertIn(light.text, settings_style("light"))
        self.assertIn(light.text, float_panel_style("light"))

    def test_config_round_trip_and_invalid_theme_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_path = config.CONFIG_PATH
            try:
                config.CONFIG_PATH = Path(tmp) / "config.json"
                cfg = dict(DEFAULTS, ui_theme="light")
                config.save(cfg)
                self.assertEqual(config.load()["ui_theme"], "light")
                config.CONFIG_PATH.write_text(
                    json.dumps({"ui_theme": "sepia"}), encoding="utf-8"
                )
                self.assertEqual(config.load()["ui_theme"], DEFAULTS["ui_theme"])
            finally:
                config.CONFIG_PATH = old_path

    def test_settings_theme_selection_is_saved(self):
        cfg = dict(DEFAULTS)
        with (
            patch("app.ui.windows.available_translation_models", return_value=[]),
            patch("app.ui.windows.config.save") as save_cfg,
            patch("app.ui.windows.show_toast"),
            patch("app.hotkeys.find_hotkey_conflicts", return_value=[]),
        ):
            window = SettingsWindow(cfg)
            try:
                window._theme_mode.setCurrentIndex(
                    window._theme_mode.findData("light")
                )
                window._save()
            finally:
                window.close()
                window.deleteLater()
                self.qapp.processEvents()
        self.assertEqual(cfg["ui_theme"], "light")
        save_cfg.assert_called_once_with(cfg)

    def test_existing_settings_window_can_switch_theme_immediately(self):
        set_theme("dark")
        with patch("app.ui.windows.available_translation_models", return_value=[]):
            window = SettingsWindow(dict(DEFAULTS))
        try:
            window.apply_theme("light")
            self.assertEqual(window._theme, "light")
            self.assertIn(theme_colors("light").text, window.styleSheet())
            self.assertEqual(current_theme(), "dark")
        finally:
            window.close()
            window.deleteLater()
            self.qapp.processEvents()

    def test_light_theme_styles_combo_popup_as_light(self):
        with patch("app.ui.windows.available_translation_models", return_value=[]):
            window = SettingsWindow(dict(DEFAULTS, ui_theme="light"))
        try:
            popup_style = window._ui_lang.view().styleSheet()
            self.assertIn("background: #ffffff", popup_style)
            self.assertIn("color: #172033", popup_style)
            self.assertIn("selection-background-color: rgba(15, 23, 42, 14)", popup_style)
            self.assertIn("selection-color: #172033", popup_style)
        finally:
            window.close()
            window.deleteLater()
            self.qapp.processEvents()
