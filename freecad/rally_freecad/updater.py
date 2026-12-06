"""Keeps Rally up to date with the latest commit on its GitHub branch.

On startup, a background thread asks GitHub for the branch's newest commit.
If it differs from the installed one, it downloads that exact commit, checks
it looks like a Rally add-on, and swaps the files in. New code takes effect
on the next FreeCAD restart.

Skipped when Rally is installed from a git checkout or a symlink (developer
setup), so local work is never overwritten.
"""

import io
import json
import os
import shutil
import ssl
import tempfile
import threading
import urllib.request
import zipfile

import FreeCAD as App
import FreeCADGui as Gui

from . import settings
from .qt import QtCore

REPO = "RileyDavidson-Evans/Rally-for-Onshape"
BRANCH = "freecad-addon"
SUBFOLDER = "freecad"
_TIMEOUT = 15
_REQUIRED = ("InitGui.py", "package.xml", os.path.join("rally_freecad", "app.py"))

INSTALL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# -- environment checks ---------------------------------------------------------

def is_dev_install():
    """True for git checkouts and symlinked installs."""
    if os.path.islink(INSTALL_DIR.rstrip(os.sep)):
        return True
    path = INSTALL_DIR
    for _ in range(3):  # the add-on folder or up to two parents
        if os.path.exists(os.path.join(path, ".git")):
            return True
        path = os.path.dirname(path)
    return False


def _ssl_context():
    try:
        import certifi  # bundled with many FreeCAD builds

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _get(url, accept=None):
    request = urllib.request.Request(url, headers={"User-Agent": "Rally-for-FreeCAD"})
    if accept:
        request.add_header("Accept", accept)
    with urllib.request.urlopen(request, timeout=_TIMEOUT, context=_ssl_context()) as response:
        return response.read()


# -- update steps --------------------------------------------------------------

def latest_sha():
    data = _get(f"https://api.github.com/repos/{REPO}/commits/{BRANCH}")
    return json.loads(data.decode("utf-8"))["sha"]


def download(sha, target):
    """Extract the add-on folder of commit ``sha`` into ``target``."""
    archive = zipfile.ZipFile(io.BytesIO(_get(f"https://github.com/{REPO}/archive/{sha}.zip")))
    top = archive.namelist()[0].split("/")[0]
    prefix = f"{top}/{SUBFOLDER}/"
    for name in archive.namelist():
        if not name.startswith(prefix) or name.endswith("/"):
            continue
        relative = name[len(prefix):]
        out = os.path.normpath(os.path.join(target, relative))
        if not out.startswith(os.path.abspath(target) + os.sep):
            raise ValueError(f"unsafe path in archive: {name}")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(archive.read(name))
    missing = [r for r in _REQUIRED if not os.path.exists(os.path.join(target, r))]
    if missing:
        raise ValueError(f"download is missing {', '.join(missing)}")


def replace_install(staged):
    """Swap the installed files for the staged copy, keeping a backup until done."""
    backup = INSTALL_DIR.rstrip(os.sep) + ".rally-backup"
    shutil.rmtree(backup, ignore_errors=True)
    shutil.copytree(INSTALL_DIR, backup)
    try:
        for entry in os.listdir(INSTALL_DIR):
            path = os.path.join(INSTALL_DIR, entry)
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        for entry in os.listdir(staged):
            source = os.path.join(staged, entry)
            dest = os.path.join(INSTALL_DIR, entry)
            if os.path.isdir(source):
                shutil.copytree(source, dest)
            else:
                shutil.copy2(source, dest)
    except Exception:
        shutil.rmtree(INSTALL_DIR, ignore_errors=True)
        shutil.copytree(backup, INSTALL_DIR)
        raise
    finally:
        shutil.rmtree(backup, ignore_errors=True)


def check_and_update(installed):
    """Returns the new commit SHA if Rally was updated, otherwise None.

    Runs on a worker thread, so it never touches FreeCAD parameters or Qt.
    """
    sha = latest_sha()
    if sha == installed:
        return None
    with tempfile.TemporaryDirectory(prefix="rally-update-") as staged:
        download(sha, staged)
        replace_install(staged)
    return sha


# -- background runner ------------------------------------------------------------

class _Notifier(QtCore.QObject):
    """Carries the worker thread's result back to the GUI thread."""

    finished = QtCore.Signal(str, str)  # (sha, error)

    def __init__(self):
        super().__init__()
        self.finished.connect(self._report)

    def _report(self, sha, error):
        if error:
            App.Console.PrintLog(f"Rally: update check failed: {error}\n")
            return
        if not sha:
            App.Console.PrintLog("Rally: up to date.\n")
            return
        settings.set_installed_sha(sha)
        message = f"Rally updated to {sha[:7]}. Restart FreeCAD to use the new version."
        App.Console.PrintMessage(message + "\n")
        try:
            Gui.getMainWindow().statusBar().showMessage(message, 15000)
        except Exception:
            pass


_notifier = None


def start_background_update():
    global _notifier
    if not settings.auto_update():
        return
    if is_dev_install():
        App.Console.PrintLog("Rally: dev install (git/symlink), skipping auto-update.\n")
        return
    _notifier = _Notifier()
    installed = settings.installed_sha()

    def worker():
        try:
            sha = check_and_update(installed)
            _notifier.finished.emit(sha or "", "")
        except Exception as exc:
            _notifier.finished.emit("", str(exc))

    threading.Thread(target=worker, name="RallyUpdater", daemon=True).start()
