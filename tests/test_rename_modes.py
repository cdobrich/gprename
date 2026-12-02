import ast
import os
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "gprename"


def _rename_operation_class():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    node = next(
        item for item in tree.body
        if isinstance(item, ast.ClassDef) and item.name == "RenameOperation"
    )
    namespace = {"Path": Path}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace["RenameOperation"]


def test_file_and_folder_modes_are_exposed_and_persisted():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"rename_mode": "files"' in source
    assert '"rename-mode"' in source
    assert '_("Rename target")' in source
    assert '_("Files")' in source
    assert '_("Folders")' in source
    assert '_("Slate Blue"), "slate-blue"' in source
    assert '_("Dark"), "breeze-dark"' in source
    assert "Gtk.StackSwitcher()" in source
    assert 'self.file_dir_stack.set_visible_child_name' in source


def test_selected_model_uses_the_active_file_or_folder_store():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'get_visible_child_name() == "files"' in source
    assert "return self.file_store, self.file_selection" in source
    assert "return self.dir_store, self.dir_selection" in source


def test_rename_operation_paths_support_files_and_directories(tmp_path):
    RenameOperation = _rename_operation_class()
    file_op = RenameOperation(tmp_path, "old.txt", "new.txt")
    folder_op = RenameOperation(tmp_path, "old-folder", "new-folder")
    assert file_op.old_path == tmp_path / "old.txt"
    assert file_op.new_path == tmp_path / "new.txt"
    assert folder_op.old_path == tmp_path / "old-folder"
    assert folder_op.new_path == tmp_path / "new-folder"


def test_folder_rename_operation_renames_the_directory_itself(tmp_path):
    RenameOperation = _rename_operation_class()
    old = tmp_path / "old-folder"
    old.mkdir()
    (old / "inside.txt").write_text("preserved", encoding="utf-8")
    operation = RenameOperation(tmp_path, "old-folder", "new-folder")
    os.rename(operation.old_path, operation.new_path)
    assert not old.exists()
    assert (tmp_path / "new-folder" / "inside.txt").read_text(encoding="utf-8") == "preserved"
