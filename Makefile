# GPRename: Python 3 + GTK 4 application.
# Modules are installed privately under PREFIX/lib/gprename.

PREFIX ?= /usr/local
DESTDIR ?=
PYTHON ?= python3
BINDIR = $(DESTDIR)$(PREFIX)/bin
LIBDIR = $(DESTDIR)$(PREFIX)/lib/gprename
DATADIR = $(DESTDIR)$(PREFIX)/share
APPLICATIONDIR = $(DATADIR)/applications
ICONDIR = $(DATADIR)/icons/hicolor/48x48/apps
MANDIR = $(DATADIR)/man/man1

.PHONY: all install install-deps check-runtime uninstall clean check

all: check

check:
	$(PYTHON) -m py_compile src/gprename src/theme.py src/history.py scripts/check-runtime.py

# Install system packages using the detected native package manager. This is
# explicit because package installation requires administrator privileges.
install-deps:
	./scripts/install-deps

# Fail before copying files if the Python interpreter selected for installation
# cannot load the GTK 4 introspection namespaces required by the application.
check-runtime:
	$(PYTHON) scripts/check-runtime.py

install: check check-runtime
	install -d "$(BINDIR)" "$(LIBDIR)" "$(APPLICATIONDIR)" "$(ICONDIR)" "$(MANDIR)"
	install -m 755 src/gprename "$(BINDIR)/gprename"
	install -m 644 src/theme.py src/history.py "$(LIBDIR)/"
	install -m 644 share/applications/gprename.desktop "$(APPLICATIONDIR)/gprename.desktop"
	install -m 644 share/icons/hicolor/48x48/apps/gprename.png "$(ICONDIR)/gprename.png"
	install -m 644 share/man/man1/gprename.1 "$(MANDIR)/gprename.1"
	@echo "GPRename installed to $(BINDIR)/gprename"
	@echo "Private Python modules installed to $(LIBDIR)"

uninstall:
	rm -f "$(BINDIR)/gprename"
	rm -f "$(APPLICATIONDIR)/gprename.desktop"
	rm -f "$(ICONDIR)/gprename.png"
	rm -f "$(MANDIR)/gprename.1"
	rm -rf "$(LIBDIR)"

clean:
	rm -rf src/__pycache__ scripts/__pycache__
