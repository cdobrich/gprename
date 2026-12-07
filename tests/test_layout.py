import ast
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "src" / "gprename"


def _layout_namespace():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {
        "INITIAL_TREE_WIDTH_PERCENT",
        "INITIAL_OPERATION_HEIGHT_PERCENT",
        "initial_pane_positions",
        "normalize_operation_height_percent",
        "operation_pane_position",
        "operation_area_required_height",
        "operation_area_target_height",
        "operation_area_pane_position",
    }
    nodes = [
        node
        for node in tree.body
        if isinstance(node, (ast.Assign, ast.FunctionDef))
        and (
            any(
                isinstance(target, ast.Name) and target.id in names
                for target in getattr(node, "targets", [])
            )
            if isinstance(node, ast.Assign)
            else node.name in names
        )
    ]
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace


def _app_state_class(settings_file: Path):
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    node = next(item for item in tree.body if isinstance(item, ast.ClassDef) and item.name == "AppState")
    namespace = {
        "Optional": __import__("typing").Optional,
        "Path": Path,
        "INITIAL_OPERATION_HEIGHT_PERCENT": 15.5,
        "normalize_operation_height_percent": _layout_namespace()["normalize_operation_height_percent"],
        "SETTINGS_FILE": settings_file,
    }
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace["AppState"]


def test_initial_pane_percentages():
    ns = _layout_namespace()
    assert ns["INITIAL_TREE_WIDTH_PERCENT"] == 25
    assert ns["INITIAL_OPERATION_HEIGHT_PERCENT"] == 15.5


def test_initial_pane_positions_are_25_and_65_percent():
    ns = _layout_namespace()
    horizontal, vertical = ns["initial_pane_positions"](1200, 800)
    assert horizontal == 300
    assert vertical == 676


def test_initial_pane_positions_scale_with_window_size():
    ns = _layout_namespace()
    horizontal, vertical = ns["initial_pane_positions"](1600, 1000)
    assert horizontal == 400
    assert vertical == 845


def test_saved_user_preference_is_not_clamped_to_a_fixed_percentage():
    ns = _layout_namespace()
    assert ns["normalize_operation_height_percent"](5) == 5.0
    assert ns["operation_pane_position"](1000, 5) == 950


def test_operation_area_required_height_uses_gtk_natural_measurement():
    ns = _layout_namespace()
    required = ns["operation_area_required_height"]
    assert required(120, 246) == 246
    assert required(260, 246) == 260
    assert required(0, 0) == 1
    assert required("invalid", 246) == 246


def test_initial_operation_area_uses_natural_height_not_window_percentage():
    ns = _layout_namespace()
    target = ns["operation_area_target_height"]
    assert target(900, 246) == 246
    assert target(1400, 310) == 310
    assert ns["operation_area_pane_position"](900, 246) == 654


def test_user_preferred_operation_area_size_is_preserved_but_natural_height_wins():
    ns = _layout_namespace()
    target = ns["operation_area_target_height"]
    assert target(1000, 240, 30) == 300
    assert target(700, 300, 20) == 300
    assert target(1200, 240, 30) == 360


def test_user_selected_larger_operation_area_is_preserved():
    ns = _layout_namespace()
    assert ns["normalize_operation_height_percent"](28.0) == 28.0
    assert ns["operation_pane_position"](1000, 28.0) == 720
    assert ns["initial_pane_positions"](1000, 1000, 28.0) == (250, 720)


def test_invalid_operation_area_setting_falls_back_to_minimum():
    ns = _layout_namespace()
    assert ns["normalize_operation_height_percent"]("not-a-number") == 15.5
    assert ns["normalize_operation_height_percent"](float("nan")) == 15.5


def test_operation_area_minimum_tracks_window_height_and_user_ratio_persists():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"operation_height_percent": INITIAL_OPERATION_HEIGHT_PERCENT' in source
    assert 'self.main_paned.connect("notify::height", self._on_operation_pane_height_changed)' in source
    assert 'self.main_paned.connect("notify::width", self._on_operation_pane_width_changed)' in source
    assert 'self.operation_area.set_size_request(-1, required_height)' in source
    assert 'self._operation_height_percent,' in source
    assert 'self.state.settings["operation_height_percent"] = self._operation_height_percent' in source


def test_operation_area_is_assigned_after_lower_widget_is_created():
    source = SOURCE.read_text(encoding="utf-8")
    build_ui = source.split("    def _build_ui(self) -> None:", 1)[1].split(
        "    def _build_menu_bar", 1
    )[0]
    assert build_ui.index('lower = Gtk.Box(orientation=Gtk.Orientation.VERTICAL') < build_ui.index(
        "self.operation_area = lower"
    )
    assert build_ui.index("main_paned.set_end_child(lower)") < build_ui.index(
        "self.operation_area = lower"
    )


def test_tree_selection_callback_is_connected_after_load_dependencies_exist():
    source = SOURCE.read_text(encoding="utf-8")
    build_ui = source.split("    def _build_ui(self) -> None:", 1)[1].split(
        "    def _build_menu_bar", 1
    )[0]
    connected = build_ui.index(
        'tree_selection.connect("selection-changed", self._tree_selection_changed)'
    )
    for dependency in (
        "self.file_store = Gio.ListStore.new(PreviewItem)",
        "self.dir_store = Gio.ListStore.new(PreviewItem)",
        "self.file_dir_stack = Gtk.Stack()",
        "self.status_label = Gtk.Label(xalign=0)",
        "self.operations = self._build_operations()",
    ):
        assert build_ui.index(dependency) < connected


def test_startup_pane_notifications_cannot_overwrite_saved_user_ratio():
    source = SOURCE.read_text(encoding="utf-8")
    assert "self._initial_panes_applied = False" in source
    position_handler = source.split(
        "    def _on_operation_pane_position_changed", 1
    )[1].split("    def _on_operation_pane_height_changed", 1)[0]
    height_handler = source.split(
        "    def _on_operation_pane_height_changed", 1
    )[1].split("    def _build_ui", 1)[0]
    assert "not self._initial_panes_applied" in position_handler
    assert "not self._operation_user_interaction" in position_handler
    assert "if not self._initial_panes_applied" in height_handler
    finish = source.split(
        "    def _finish_initial_pane_positions", 1
    )[1].split("    def _on_operation_pane_pointer_pressed", 1)[0]
    assert finish.index("self._apply_operation_area_layout(apply_tree_position=True)") < finish.index(
        "self._initial_panes_applied = True"
    )


def test_initial_pane_sizing_waits_for_mapped_window_and_second_allocation():
    source = SOURCE.read_text(encoding="utf-8")
    init = source.split("    def __init__(self, app:", 1)[1].split(
        "    def _resolve_initial_path", 1
    )[0]
    assert 'self.connect("map", self._on_window_map)' in init
    assert "GLib.idle_add(self._apply_initial_pane_positions)" not in init
    apply = source.split(
        "    def _apply_initial_pane_positions", 1
    )[1].split("    def _finish_initial_pane_positions", 1)[0]
    assert "if not self.get_mapped()" in apply
    assert "GLib.idle_add(self._finish_initial_pane_positions)" in apply
    preferred = source.split(
        "    def _preferred_operation_area_height", 1
    )[1].split("    def _apply_operation_area_layout", 1)[0]
    assert "self.operation_area.measure(" in source
    measure = source.split(
        "    def _measure_operation_area_required_height", 1
    )[1].split("    def _preferred_operation_area_height", 1)[0]
    assert "self.operation_area.set_size_request(-1, -1)" in measure
    assert "set_shrink_end_child(False)" in preferred
    assert "set_shrink_start_child(True)" in preferred


def test_only_pointer_interaction_with_divider_persists_operation_ratio():
    source = SOURCE.read_text(encoding="utf-8")
    build_ui = source.split("    def _build_ui(self) -> None:", 1)[1].split(
        "    def _build_menu_bar", 1
    )[0]
    assert "Gtk.GestureClick.new()" in build_ui
    assert 'divider_gesture.connect("pressed", self._on_operation_pane_pointer_pressed)' in build_ui
    assert 'divider_gesture.connect("released", self._on_operation_pane_pointer_released)' in build_ui
    handler = source.split(
        "    def _on_operation_pane_position_changed", 1
    )[1].split("    def _on_operation_pane_height_changed", 1)[0]
    assert "not self._operation_user_interaction" in handler
    assert 'self.state.settings["operation_height_percent"] = self._operation_height_percent' in handler


def test_initial_and_resized_operation_area_uses_measured_height_and_custom_preference():
    source = SOURCE.read_text(encoding="utf-8")
    assert "operation_area_target_height(" in source
    assert "self._operation_height_percent" in source
    assert "operation_area_pane_position(height, target_height)" in source
    assert "round(height * INITIAL_OPERATION_HEIGHT_PERCENT / 100.0)" not in source


def test_operation_area_remeasures_after_width_changes():
    source = SOURCE.read_text(encoding="utf-8")
    handler = source.split(
        "    def _on_operation_pane_width_changed", 1
    )[1].split("    def _refresh_operation_area_layout", 1)[0]
    assert "GLib.idle_add(self._refresh_operation_area_layout)" in handler
    assert "self._operation_user_interaction" in handler
    refresh = source.split(
        "    def _refresh_operation_area_layout", 1
    )[1].split("    def _build_ui", 1)[0]
    assert "self._apply_operation_area_layout()" in refresh



def test_startup_layout_measures_operation_controls_instead_of_using_fixed_percent():
    source = SOURCE.read_text(encoding="utf-8")
    startup = source.split(
        "    def _apply_initial_pane_positions", 1
    )[1].split("    def _on_operation_pane_pointer_pressed", 1)[0]
    assert "_measure_operation_area_required_height" in source
    assert "_apply_operation_area_layout(apply_tree_position=True)" in startup
    assert "INITIAL_OPERATION_HEIGHT_PERCENT" not in startup
    assert "_finish_initial_pane_positions" in startup

def test_help_windows_start_large_and_text_area_expands():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'self._show_text_window(_("Contents"), text, 900, 680)' in source
    assert 'self._show_text_window(_("About"), text, 800, 580)' in source
    text_window = source.split(
        "    def _show_text_window", 1
    )[1].split("    def _show_info", 1)[0]
    assert "scroll.set_hexpand(True)" in text_window
    assert "scroll.set_vexpand(True)" in text_window
    assert "box.set_vexpand(True)" in text_window


def test_legacy_operation_height_is_reset_once_unless_explicitly_customized():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"operation_height_percent_customized": False' in source
    state = source.split("class AppState:", 1)[1].split("class GPRenameWindow", 1)[0]
    assert 'line.partition("=")[0] == "operation_height_percent_customized"' in state
    assert "if not has_operation_height_customization_marker:" in state
    assert 'self.settings["operation_height_percent"] = INITIAL_OPERATION_HEIGHT_PERCENT' in state
    init = source.split("    def __init__(self, app:", 1)[1].split(
        "    def _resolve_initial_path", 1
    )[0]
    assert 'if self.state.settings.get("operation_height_percent_customized", False)' in init


def test_user_drag_marks_operation_height_as_customized():
    source = SOURCE.read_text(encoding="utf-8")
    handler = source.split(
        "    def _on_operation_pane_position_changed", 1
    )[1].split("    def _on_operation_pane_height_changed", 1)[0]
    assert 'self.state.settings["operation_height_percent_customized"] = True' in handler


def test_legacy_saved_operation_ratio_is_migrated_to_initial_default(tmp_path):
    settings_file = tmp_path / "gprename"
    settings_file.write_text("operation_height_percent=55.0\nwidth=1100\n", encoding="utf-8")
    state = _app_state_class(settings_file)()
    assert state.settings["operation_height_percent"] == 15.5
    assert state.settings["operation_height_percent_customized"] is False
    assert state.settings["width"] == 1100


def test_explicitly_customized_operation_ratio_survives_settings_load(tmp_path):
    settings_file = tmp_path / "gprename"
    settings_file.write_text(
        "operation_height_percent=31.0\noperation_height_percent_customized=1\n",
        encoding="utf-8",
    )
    state = _app_state_class(settings_file)()
    assert state.settings["operation_height_percent"] == 31.0
    assert state.settings["operation_height_percent_customized"] is True
