import ast
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "gprename"


def test_five_primary_buttons_are_in_a_vertical_box():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)' in source
    for label in ('Preview', 'Rename', 'Undo', 'Redo', 'Refresh'):
        assert f'Gtk.Button(label=_("{label}"))' in source
    assert 'self.redo_button.connect("clicked", lambda *_: self.redo())' in source


def test_selection_models_notify_status_updates():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'self.file_selection.connect("selection-changed", self._on_item_selection_changed)' in source
    assert 'self.dir_selection.connect("selection-changed", self._on_item_selection_changed)' in source
    assert 'self._update_status()' in source
    assert 'def _on_item_selection_changed' in source


def test_successful_renames_are_added_to_history_and_redo_is_available():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'self.rename_history.push(list(operations))' in source
    assert 'self.rename_history.redo_candidate()' in source
    assert 'self.rename_history.commit_redo()' in source
    assert 'self.rename_history.commit_undo()' in source
    assert 'del self._entries[self.cursor :] ' not in source  # implementation is in history.py


def test_undo_redo_buttons_follow_history_cursor():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'self.undo_button.set_sensitive(self.rename_history.can_undo)' in source
    assert 'self.redo_button.set_sensitive(self.rename_history.can_redo)' in source


def test_quit_action_has_control_q_accelerator():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'app.set_accels_for_action("win.quit", ["<Control>q"])' in source


def test_contents_help_uses_requested_options_and_guidance():
    source = SOURCE.read_text(encoding="utf-8")
    for phrase in (
        "Automatically trim double spaces to only one",
        "For the Numerical section",
        "more than 10,000 files or directories listed",
        "VFAT (Windows) partition",
        "a negative number or a high number",
        "Backreferences with Regular expression are :1, :2, ...",
    ):
        assert phrase in source
    assert 'self._show_text_window(_("Contents")' in source


def test_about_identifies_python_repository_and_original_perl_version():
    source = SOURCE.read_text(encoding="utf-8")
    for phrase in (
        "https://github.com/cdobrich/gprename",
        "Original Perl version",
        "gprename-users@lists.sourceforge.net",
        "https://gprename.sourceforge.net",
    ):
        assert phrase in source
