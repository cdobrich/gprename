import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from theme import (
    breeze_dark_css,
    dark_css,
    effective_theme,
    normalize_theme,
    resolve_system_theme,
    slate_blue_css,
)


def test_theme_names_are_normalized_and_invalid_values_fall_back_to_system():
    assert normalize_theme("SLATE-BLUE") == "slate-blue"
    assert normalize_theme("BREEZE-DARK") == "breeze-dark"
    assert normalize_theme("Light") == "light"
    assert normalize_theme("system") == "system"
    assert normalize_theme("sepia") == "system"
    assert normalize_theme("") == "system"


def test_legacy_dark_setting_migrates_to_slate_blue():
    assert normalize_theme("dark") == "slate-blue"


def test_explicit_theme_selection_overrides_desktop_preference():
    assert effective_theme("slate-blue", False, "Breeze") == "slate-blue"
    assert effective_theme("breeze-dark", False, "Adwaita") == "breeze-dark"
    assert effective_theme("light", True, "Adwaita-dark") == "light"


def test_system_match_selects_breeze_dark_for_dark_desktop_theme():
    assert resolve_system_theme(False, "Breeze-Dark") == "breeze-dark"
    assert resolve_system_theme(None, "Adwaita-dark") == "breeze-dark"
    assert resolve_system_theme(True, "Custom") == "breeze-dark"


def test_system_match_uses_light_for_light_or_unknown_desktop_theme():
    assert resolve_system_theme(None, "Breeze") == "light"
    assert resolve_system_theme(False, "Custom") == "light"
    assert resolve_system_theme(None, "Custom") == "light"
    assert effective_theme("system", None, "Custom") == "light"


def test_slate_blue_palette_retains_existing_colors_and_readable_text():
    css = slate_blue_css()
    assert css == dark_css()
    assert "#1e293b" in css
    assert "#263449" in css
    assert "#e2e8f0" in css
    assert "#0f172a" in css
    assert "#ffffff" in css


def test_breeze_dark_palette_uses_kde_breeze_dark_inspired_colors():
    css = breeze_dark_css()
    assert "#232629" in css
    assert "#1b1e20" in css
    assert "#eff0f1" in css
    assert "#3daee9" in css
    assert "#4d5257" in css
