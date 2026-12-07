# GPRename — Modern Python GTK 4 Rewrite
```
   ___   ___  __
  / _ \ / _ \/__\ ___ ____   ____ ________   ___
 / /_\// /_)/ \/// _ \  _ \ / _  |  _   _ \ / _ \
/ /_\\/ ___/ _  \  __/ | | | (_| | | | | | |  __/
\____/\/   \/ \_/\___|_| |_|\__,_|_| |_| |_|\___|
```
 ***********************************************

This source tree is a complete rewrite of the supplied GPRename (version 2023-04-29) program for modern Linux.

<img width="2493" height="1280" alt="Screenshot_20261207_022929" src="https://github.com/user-attachments/assets/38fa2127-7cf4-47a7-b5fc-50b55d31eafd" />

---

GPRename is a complete batch renamer for files and directories.

Original copyright (C) 2001 gprename-users@lists.sourceforge.net

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License or
any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
file COPYING that came with this software for details.

Home Page       - https://github.com/cdobrich/gprename
Wikipedia       - https://en.wikipedia.org/wiki/GPRename

## What Changed

The original program was a Perl application using `Gtk3.pm` and the GTK 3 Perl bindings. The supplied error:

    Can't locate Gtk3.pm in @INC ...

could not be fixed on my modern Linux system, as it was a package-management problem.

The new application has been rewritten in **Python 3 with GTK 4 / PyGObject**.
The old Perl GUI is not used, and this new app source contains no `use Gtk3`,
`Gtk3::`, Perl `Glib`, or CPAN dependency.

The rewrite also removes obsolete GTK 3 widgets such as `GtkTreeView`,
`GtkMenuBar`, `GtkTable`, and the GTK 3 event-loop construction. The
filesystem browser uses GTK 4's `Gtk.TreeListModel`/`Gtk.ListView`, menus use Gio actions and `Gtk.PopoverMenuBar`, and dialogs are GTK 4 windows.

## Retained GPRename Functions

- File and directory batch renaming.
- Case conversion:
  - ALL UPPERCASE
  - all lowercase
  - CamelCase
  - Only the first letter
  - Only The First Letter And After
- Insert text at a position.
- Delete a range.
- Replace/remove text.
- Literal and regular-expression replacement.
- `:1`, `:2`, ... regular-expression capture references.
- Numeric renaming with prefix/suffix and increment.
- Zero auto-fill.
- Keep original names before or after generated numbers.
- Preview.
- Multi-selection.
- Undo.
- Hidden-file display.
- Filename/path filter.
- Show path.
- Automatic preview.
- Remember last directory.
- Fullscreen.
- Rename safety checking.
- Log viewing and clearing.
- Command-line path opening.
- Desktop entry and manual page.
- XDG configuration directory support.

## Safer Rename Implementation

The original program performed each rename through `<name>_gp`. The rewrite
uses a unique temporary file in the destination directory for every selected item, then completes the rename. This makes case-only changes and rename cycles such as `a -> b` and `b -> a` work without overwriting an unrelated file.

By default, destinations that already exist outside the selected rename set
are rejected. The security option remains available, but it should only be used deliberately.

## Build, Dependencies, and Install

GPRename uses the operating system's GTK 4 and PyGObject packages. Install
those native dependencies first:

    make install-deps

The dependency helper currently recognizes APT (Debian/Ubuntu), DNF
(Fedora and compatible distributions), Zypper (openSUSE), Pacman (Arch),
and urpmi (Mandriva-family systems). OpenMandriva is detected separately
because its RPM package names differ; the helper installs `python-gi`,
`gtk4.0`, and `lib64gtk-gir4.0` using DNF or urpmi. It requests administrator
privileges when needed. On distributions with a different package manager,
install the GTK 4 runtime, PyGObject, and Gtk/Gdk 4.0 introspection data using
that distribution's package manager.

Then build and install:

    make
    sudo make install

`make install` checks that the Python interpreter used for installation can
load GTK 4 before copying application files. If the check fails, run
`make install-deps` and retry.

The default installation layout is:

    /usr/local/bin/gprename
    /usr/local/lib/gprename/theme.py
    /usr/local/lib/gprename/history.py

The executable adds this private module directory to its own import path, so
it does not depend on the current working directory or a global `PYTHONPATH`.

A different prefix can be selected:

    sudo make install PREFIX=/usr

For package-building or staged installations, `DESTDIR` is also supported.
To remove the installed application:

    sudo make uninstall

For direct source-tree execution, first install dependencies and then run:

    python3 src/gprename

The runtime requirements are:

- Python 3
- GTK 4 (Gtk and Gdk introspection namespaces, version 4.0)
- PyGObject (`gi` Python package)

If GTK 4 is unavailable to the selected Python interpreter, GPRename reports
the missing runtime and points to `make install-deps` rather than exposing an
unhandled GTK namespace traceback. No attempt is made to install or repair the
obsolete Perl/Gtk3 dependency chain.

## Different Languages

To run GPRename in another language, you need to open the application like so: `LANGUAGE=fr gprename`

The complete list of available languages is in the locale directory.

# Testing / Unit Tests

Run the following:

    python -m pytest tests/

## Source Preservation

The original project's translation `.po` files, license, icon, and historical documentation can be retained alongside this source tree. The GTK 4 rewrite uses gettext where a compiled `gprename` catalog is available and otherwise falls back cleanly to English.

### Adaptive operation panel sizing

The Operations area is sized from GTK 4's measured natural height at startup.
This measurement includes the active desktop theme, font metrics, button sizes,
and width-dependent wrapping, rather than assuming a fixed percentage of the
main window. The measured height is enforced as the lower pane's minimum, so
manual divider movement cannot hide operation controls. A larger user-selected
height remains preferred across window resizes and subsequent launches. The
measurement is refreshed when the available window width changes.
