from pathlib import Path
import subprocess


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "src" / "gprename"


def test_make_install_copies_private_python_modules_into_prefix_lib():
    makefile = (PROJECT / "Makefile").read_text(encoding="utf-8")
    assert "LIBDIR = $(DESTDIR)$(PREFIX)/lib/gprename" in makefile
    assert 'install -m 644 src/theme.py src/history.py "$(LIBDIR)/"' in makefile
    assert 'rm -rf "$(LIBDIR)"' in makefile


def test_executable_searches_installed_private_module_directory():
    source = SOURCE.read_text(encoding="utf-8")
    assert '_INSTALLED_MODULE_DIR = _APP_DIR.parent / "lib" / "gprename"' in source
    assert 'if (_module_dir / "theme.py").is_file()' in source
    assert 'sys.path.insert(0, _module_path)' in source


def test_source_execution_keeps_adjacent_module_directory_available():
    source = SOURCE.read_text(encoding="utf-8")
    assert "_APP_DIR = Path(__file__).resolve().parent" in source
    assert "for _module_dir in (_APP_DIR, _INSTALLED_MODULE_DIR):" in source


def test_install_checks_gtk_runtime_before_copying_application():
    makefile = (PROJECT / "Makefile").read_text(encoding="utf-8")
    assert "install: check check-runtime" in makefile
    assert "$(PYTHON) scripts/check-runtime.py" in makefile


def test_runtime_checker_validates_both_gtk4_namespaces_and_reports_setup_command():
    checker = (PROJECT / "scripts" / "check-runtime.py").read_text(encoding="utf-8")
    assert 'gi.require_version("Gtk", "4.0")' in checker
    assert 'gi.require_version("Gdk", "4.0")' in checker
    assert "make install-deps" in checker


def test_application_reports_actionable_message_for_missing_gtk_runtime():
    source = SOURCE.read_text(encoding="utf-8")
    assert "except ImportError as exc:" in source
    assert "except (ImportError, ValueError) as exc:" in source
    assert "make install-deps" in source


def test_dependency_installer_supports_major_linux_package_managers():
    installer = (PROJECT / "scripts" / "install-deps").read_text(encoding="utf-8")
    for manager in ("apt-get", "dnf", "zypper", "pacman", "urpmi"):
        assert f"command -v {manager}" in installer
    for package in (
        "python3-gi", "gir1.2-gtk-4.0", "python3-gobject", "gtk4",
        "python-gobject", "python-gi", "gtk4.0", "lib64gtk-gir4.0",
    ):
        assert package in installer
    assert '[ -r /etc/openmandriva-release ]' in installer


def test_make_install_and_uninstall_preserve_prefix_and_destdir_support():
    makefile = (PROJECT / "Makefile").read_text(encoding="utf-8")
    assert "PREFIX ?= /usr/local" in makefile
    assert "DESTDIR ?=" in makefile
    assert "$(DESTDIR)$(PREFIX)/bin" in makefile
    assert "$(DESTDIR)$(PREFIX)/lib/gprename" in makefile


def test_readme_documents_dependency_setup_and_installed_module_layout():
    readme = (PROJECT / "README.md").read_text(encoding="utf-8")
    assert "make install-deps" in readme
    assert "/usr/local/lib/gprename/theme.py" in readme
    assert "python3 src/gprename" in readme
    assert "sudo make uninstall" in readme


def test_runtime_checker_handles_missing_gtk_introspection_namespace(tmp_path):
    import os
    import sys

    fake_gi = tmp_path / "gi.py"
    fake_gi.write_text(
        "def require_version(namespace, version):\n"
        "    raise ValueError(f'Namespace {namespace} not available for version {version}')\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(tmp_path)
    result = subprocess.run(
        [sys.executable, str(PROJECT / "scripts" / "check-runtime.py")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert result.returncode == 1
    assert "GTK 4 runtime is not available" in result.stderr
    assert "Namespace Gtk not available for version 4.0" in result.stderr
    assert "make install-deps" in result.stderr


def test_installed_executable_loads_private_modules_before_gtk_validation(tmp_path):
    import os
    import shutil
    import sys

    prefix = tmp_path / "usr"
    bindir = prefix / "bin"
    libdir = prefix / "lib" / "gprename"
    bindir.mkdir(parents=True)
    libdir.mkdir(parents=True)
    shutil.copy2(SOURCE, bindir / "gprename")
    shutil.copy2(PROJECT / "src" / "theme.py", libdir / "theme.py")
    shutil.copy2(PROJECT / "src" / "history.py", libdir / "history.py")

    fake_modules = tmp_path / "fake-modules"
    fake_modules.mkdir()
    (fake_modules / "gi.py").write_text(
        "def require_version(namespace, version):\n"
        "    raise ValueError(f'Namespace {namespace} not available for version {version}')\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(fake_modules)
    result = subprocess.run(
        [sys.executable, str(bindir / "gprename")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert result.returncode == 1
    assert "requires the GTK 4 introspection runtime" in result.stderr
    assert "No module named 'theme'" not in result.stderr
    assert "Namespace Gtk not available for version 4.0" in result.stderr
