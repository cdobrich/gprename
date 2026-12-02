"""Bounded linear history for successful filesystem rename batches."""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class ActionHistory(Generic[T]):
    """A linear undo/redo history with branch truncation after new actions.

    ``cursor`` is the number of actions currently applied.  The history stores
    complete batches so a multi-item rename is one user-visible undo step.
    """

    def __init__(self, limit: int = 100) -> None:
        if limit < 1:
            raise ValueError("history limit must be positive")
        self.limit = limit
        self._entries: list[T] = []
        self.cursor = 0

    @property
    def can_undo(self) -> bool:
        return self.cursor > 0

    @property
    def can_redo(self) -> bool:
        return self.cursor < len(self._entries)

    def push(self, action: T) -> None:
        # A new action after undo establishes a new future; discarded redo
        # actions must never be replayed against the changed filesystem.
        del self._entries[self.cursor :]
        self._entries.append(action)
        self.cursor = len(self._entries)
        if len(self._entries) > self.limit:
            excess = len(self._entries) - self.limit
            del self._entries[:excess]
            self.cursor -= excess

    def undo_candidate(self) -> T | None:
        return self._entries[self.cursor - 1] if self.can_undo else None

    def redo_candidate(self) -> T | None:
        return self._entries[self.cursor] if self.can_redo else None

    def commit_undo(self) -> None:
        if not self.can_undo:
            raise IndexError("nothing to undo")
        self.cursor -= 1

    def commit_redo(self) -> None:
        if not self.can_redo:
            raise IndexError("nothing to redo")
        self.cursor += 1

    def __len__(self) -> int:
        return len(self._entries)
