#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
welfare_start.py — what a double-click runs: get the one add-on it needs, once, then open the page.

The welfare layer needs one package that Python does not come with:
`cryptography`, which keeps the log locked. A person who double-clicks does
not have to know that. The first time, it is fetched into a folder of its
own here (`.venv`), and nothing is put anywhere else on the computer.
Delete this folder and it is gone. After that, and for anyone who has the
package already, the page opens at once.

    python3 welfare_start.py            # what "Start Welfare" runs
    python3 welfare_start.py --demo     # anything after it is passed on to welfare_desk.py
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys

NEEDS = ("cryptography>=3.4.8",)
HERE = pathlib.Path(__file__).resolve().parent
FIRST_TIME = """
  First time: fetching the one add-on the log needs to stay locked.
  This takes about a minute and needs the internet, this once.
"""
COULD_NOT = """
  It could not finish getting ready.

  It needs one free add-on, `cryptography`, and could not fetch it. Most
  often that means this computer is not on the internet right now.

  Check the connection and start it again. If you use pip yourself:

      python3 -m pip install -r requirements.txt
"""


def on_windows() -> bool:
    """Where a Python of its own keeps its command, which is the one thing here
    that differs."""
    return os.name == "nt"


def ready(python) -> bool:
    """Whether this Python can load what the layer needs."""
    try:
        return subprocess.run([str(python), "-c", "import cryptography"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL, timeout=120).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _run(cmd) -> bool:
    try:
        return subprocess.run([str(c) for c in cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              stdin=subprocess.DEVNULL).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def own_python(folder=None, run=_run, python=None, able=ready):
    """The Python in a place of its own beside these files, with the add-on
    in it, made the first time. Where that place cannot be made or filled,
    the person's own folder for their Python is tried, and never the
    system's. None when neither worked."""
    python = str(python or sys.executable)
    env = pathlib.Path(folder or HERE) / ".venv"
    py = env / ("Scripts/python.exe" if on_windows() else "bin/python")
    if py.exists() and able(py):
        return str(py)
    print(FIRST_TIME, flush=True)
    get = ["-m", "pip", "install", "--quiet", "--disable-pip-version-check", "--retries", "2"]
    if (py.exists() or run([python, "-m", "venv", env])) and py.exists() and run([py, *get, *NEEDS]) and able(py):
        return str(py)
    if run([python, *get, "--user", *NEEDS]) and able(python):
        return python
    return None


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    page = str(HERE / "welfare_desk.py")
    if ready(sys.executable):
        py = sys.executable
    else:
        py = own_python()
        if py is None:
            print(COULD_NOT)
            return 1
    cmd = [py, page, *argv]
    if not on_windows():
        sys.stdout.flush()
        try:
            os.execv(cmd[0], cmd)                        # one program, so closing the window ends all of it
        except OSError:
            pass
    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
