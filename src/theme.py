"""Theme selection and application palettes for GPRename (GTK-independent)."""
from __future__ import annotations

THEMES = ("slate-blue", "breeze-dark", "light", "system")


def normalize_theme(value: str) -> str:
    """Normalize persisted/user values, including the pre-slice legacy value."""
    value = (value or "system").strip().lower()
    # Before Breeze Dark was introduced, `dark` meant the slate palette.
    if value == "dark":
        return "slate-blue"
    return value if value in THEMES else "system"


def resolve_system_theme(prefer_dark: bool | None, theme_name: str | None) -> str:
    """Best-effort desktop detection; use Breeze Dark for dark system preference."""
    name = (theme_name or "").lower()
    dark_markers = ("dark", "night", "breeze-dark", "orchis-dark")
    light_markers = ("light", "day", "adwaita", "breeze")
    if any(marker in name for marker in dark_markers):
        return "breeze-dark"
    if prefer_dark is True:
        return "breeze-dark"
    if any(marker in name for marker in light_markers):
        return "light"
    if prefer_dark is False:
        return "light"
    return "light"


def effective_theme(requested: str, prefer_dark: bool | None, theme_name: str | None) -> str:
    requested = normalize_theme(requested)
    if requested == "system":
        return resolve_system_theme(prefer_dark, theme_name)
    return requested


def slate_blue_css() -> str:
    """The original custom slate palette, now explicitly named Slate Blue."""
    return r"""
    window.gprename-window { background: #1e293b; color: #e2e8f0; }
    window.gprename-window .gprename-tree-panel,
    window.gprename-window .gprename-tree-panel listview { background: #263449; color: #e2e8f0; }
    window.gprename-window .gprename-tree-panel { border-right: 2px solid #64748b; }
    window.gprename-window .gprename-tree-panel row { color: #e2e8f0; }
    window.gprename-window .gprename-tree-panel row:hover { background: #3b506b; }
    window.gprename-window .gprename-tree-panel row:selected,
    window.gprename-window .gprename-tree-panel row:selected label { background: #2563eb; color: #ffffff; }
    window.gprename-window .gprename-tree-panel treeexpander,
    window.gprename-window .gprename-tree-panel treeexpander > expander { color: #e2e8f0; }
    window.gprename-window .gprename-preview-panel,
    window.gprename-window .gprename-preview-panel columnview { background: #0f172a; color: #e2e8f0; }
    window.gprename-window .gprename-preview-panel columnview row { color: #e2e8f0; }
    window.gprename-window .gprename-preview-panel columnview row:hover { background: #263449; }
    window.gprename-window .gprename-preview-panel columnview row:selected,
    window.gprename-window .gprename-preview-panel columnview row:selected label { background: #334f78; color: #ffffff; }
    window.gprename-window .gprename-preview-panel header,
    window.gprename-window .gprename-preview-panel columnview header { background: #334155; color: #f8fafc; border-color: #64748b; }
    window.gprename-window .gprename-operations { background: #273449; color: #e2e8f0; border-color: #64748b; }
    window.gprename-window label,
    window.gprename-window .gprename-section-title { color: #e2e8f0; }
    window.gprename-window entry,
    window.gprename-window spinbutton,
    window.gprename-window textview,
    window.gprename-window textview text { background: #0f172a; color: #f1f5f9; caret-color: #f8fafc; }
    window.gprename-window button { background: #334155; color: #f1f5f9; border: 1px solid #64748b; }
    window.gprename-window button:hover { background: #475569; color: #ffffff; }
    window.gprename-window button.suggested-action { background: #2563eb; color: #ffffff; border-color: #60a5fa; }
    window.gprename-window separator { background: #64748b; }
    window.gprename-window popover,
    window.gprename-window popover contents { background: #1e293b; color: #e2e8f0; }
    """


def breeze_dark_css() -> str:
    """KDE Breeze Dark-inspired neutral charcoal and cyan-accent palette."""
    return r"""
    window.gprename-window { background-color: #232629; color: #eff0f1; }
    window.gprename-window .gprename-tree-panel,
    window.gprename-window .gprename-tree-panel listview { background-color: #2a2e32; color: #eff0f1; }
    window.gprename-window .gprename-tree-panel { border-right: 1px solid #4d5257; }
    window.gprename-window .gprename-tree-panel row { color: #eff0f1; }
    window.gprename-window .gprename-tree-panel row:hover { background-color: #3b4045; }
    window.gprename-window .gprename-tree-panel row:selected,
    window.gprename-window .gprename-tree-panel row:selected label { background-color: #3daee9; color: #1b1e20; }
    window.gprename-window .gprename-tree-panel treeexpander,
    window.gprename-window .gprename-tree-panel treeexpander > expander { color: #eff0f1; }
    window.gprename-window .gprename-preview-panel,
    window.gprename-window .gprename-preview-panel columnview { background-color: #1b1e20; color: #eff0f1; }
    window.gprename-window .gprename-preview-panel columnview row { color: #eff0f1; }
    window.gprename-window .gprename-preview-panel columnview row:hover { background-color: #31363b; }
    window.gprename-window .gprename-preview-panel columnview row:selected,
    window.gprename-window .gprename-preview-panel columnview row:selected label { background-color: #3daee9; color: #1b1e20; }
    window.gprename-window .gprename-preview-panel header,
    window.gprename-window .gprename-preview-panel columnview header { background-color: #2a2e32; color: #eff0f1; border-color: #4d5257; }
    window.gprename-window .gprename-operations { background-color: #2a2e32; color: #eff0f1; border-color: #4d5257; }
    window.gprename-window label,
    window.gprename-window .gprename-section-title { color: #eff0f1; }
    window.gprename-window entry,
    window.gprename-window spinbutton,
    window.gprename-window textview,
    window.gprename-window textview text { background-color: #1b1e20; color: #eff0f1; caret-color: #eff0f1; }
    window.gprename-window button { background-color: #31363b; color: #eff0f1; border: 1px solid #4d5257; }
    window.gprename-window button:hover { background-color: #3b4045; color: #ffffff; }
    window.gprename-window button.suggested-action { background-color: #3daee9; color: #1b1e20; border-color: #3daee9; }
    window.gprename-window separator { background-color: #4d5257; }
    window.gprename-window popover,
    window.gprename-window popover contents { background-color: #232629; color: #eff0f1; }
    """


# Compatibility for callers/tests from the previous Slate Blue-only slice.
def dark_css() -> str:
    return slate_blue_css()
