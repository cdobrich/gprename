#!/usr/bin/env python3
"""Check that the selected Python interpreter can load GTK 4 via PyGObject."""

import sys


def main() -> int:
    try:
        import gi
        gi.require_version("Gtk", "4.0")
        gi.require_version("Gdk", "4.0")
        from gi.repository import Gdk, Gtk  # noqa: F401
    except (ImportError, ValueError) as exc:
        print(
            "GPRename's GTK 4 runtime is not available to this Python "
            "interpreter. Run 'make install-deps', then retry installation.\n"
            f"Python: {sys.executable}\n"
            f"Details: {exc}",
            file=sys.stderr,
        )
        return 1
    print(f"GTK 4 runtime is available to {sys.executable}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
