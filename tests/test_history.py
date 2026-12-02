from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from history import ActionHistory


def test_history_supports_multiple_undo_and_redo_steps():
    history = ActionHistory(limit=10)
    history.push("rename-a")
    history.push("rename-b")
    history.push("rename-c")

    assert history.can_undo and not history.can_redo
    assert history.undo_candidate() == "rename-c"
    history.commit_undo()
    assert history.undo_candidate() == "rename-b"
    assert history.redo_candidate() == "rename-c"
    history.commit_undo()
    assert history.undo_candidate() == "rename-a"
    assert history.redo_candidate() == "rename-b"
    history.commit_undo()
    assert not history.can_undo
    assert history.redo_candidate() == "rename-a"

    history.commit_redo()
    history.commit_redo()
    history.commit_redo()
    assert not history.can_redo
    assert history.undo_candidate() == "rename-c"


def test_new_action_after_undo_discards_redo_branch():
    history = ActionHistory(limit=10)
    history.push("first")
    history.push("second")
    history.push("third")
    history.commit_undo()
    history.commit_undo()

    history.push("replacement")

    assert history.can_undo
    assert not history.can_redo
    assert history.undo_candidate() == "replacement"


def test_history_limit_discards_oldest_actions_without_losing_cursor():
    history = ActionHistory(limit=3)
    for action in ("one", "two", "three", "four"):
        history.push(action)

    assert len(history) == 3
    assert history.undo_candidate() == "four"
    history.commit_undo()
    assert history.undo_candidate() == "three"


def test_history_cursor_changes_only_when_committed():
    history = ActionHistory()
    history.push("rename")
    assert history.undo_candidate() == "rename"
    assert history.can_undo
    history.commit_undo()
    assert not history.can_undo
    assert history.redo_candidate() == "rename"
    history.commit_redo()
    assert history.can_undo and not history.can_redo


def test_history_rejects_nonpositive_limit():
    try:
        ActionHistory(limit=0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("zero history limit should be rejected")
