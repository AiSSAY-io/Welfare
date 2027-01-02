# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""testenv.py — a suite owns every path and port its subject reads or writes.

THE AMBIENT-STATE RULE, ONE LEVEL DOWN.

`test_launcher.py` opens by stripping every `AISSAY_*` variable, under a
heading saying ambient state does not get a vote. It then repointed the
environment file to a temporary one and left the run directory, the log
directory and the service ports pointing at the real machine. On a machine
where AiSSAY has never been started — every machine this project's own
tests ran on — that is invisible. On the operator's laptop, where the
product was actually running, eight checks failed: a live PID file plus a
listener made `status()` report a foreign port as ours, and the broker
refused to start on a port-in-use before it ever reached the token check
the suite was asserting about.

The launcher was right every time. The suite was reading his machine.

The rule this file exists to make cheap: anything a suite's subject reads
or writes — environment file, run directory, log directory, ports — is
owned by the suite and handed to it explicitly. Anything inherited from the
host machine is ambient state voting. Stripping variables at import is a
belt, not the mechanism: any import afterwards can put them back, and one
did.

This is the filesystem twin of the read-back rule. A value that travels
between representations must be read back at the boundary; a suite that
tests a subject with state on disk must own that state.

Not a test suite: the name has no underscore, so `test_*.py` discovery
does not pick it up.
"""
from __future__ import annotations

import contextlib
import pathlib
import shutil
import socket
import sys
import tempfile

# A suite prints the name of a check that failed, and a name quotes what the
# product shows: an arrow, a word in Arabic. A Windows pipe has no such
# letter, and a suite there stopped at the one line that said what was wrong.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="backslashreplace")
    except (AttributeError, ValueError, OSError):
        pass


def free_port() -> int:
    """A port nothing is listening on, right now.

    Racy by construction — between this returning and a caller binding,
    anything could take it. That is acceptable for a fixture and is not
    acceptable for a product, which is why the launcher checks at bind
    time rather than trusting a number it was handed.
    """
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def isolated_launcher(mod, env_text: str = "", *, ports: bool = True):
    """Point a launcher module's whole footprint at a temporary directory.

    `mod` is `aissay_run` (or anything exposing the same four names). On
    entry: `ENV_FILE`, `RUN` and `LOGS` move under a fresh temporary
    directory, and every service gets a port nothing holds. On exit every
    one of them is restored, including on an exception, because a fixture
    that leaks its state into the next suite is the fault it exists to
    prevent wearing a different hat.

    Yields the temporary directory, so a caller can look at what the
    subject wrote.

    `ports=False` leaves the service ports alone, for the one case that
    needs a real port conflict — see the live-machine fixture in
    `test_launcher.py`, which plants a listener on the suite's OWN port so
    the refusal ordering is asserted rather than assumed.
    """
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aissay-suite-"))
    envf = tmp / ".aissay-env"
    envf.write_text(env_text, encoding="utf-8")
    # THROUGH THE ONE HELPER, like every other key-writing path in this
    # tree. a bare POSIX mode does almost nothing on Windows, and nine call
    # sites once believed otherwise; a fixture that writes a file the
    # suite then asserts the PERMISSIONS of must go the same way, or the
    # suite would be testing a mode the fixture did not really set.
    import util
    util.protect_file(envf, quiet=True)

    saved = {"ENV_FILE": mod.ENV_FILE, "RUN": mod.RUN, "LOGS": mod.LOGS}
    saved_ports = {n: mod.SERVICES[n]["port"] for n in mod.SERVICES}
    try:
        mod.ENV_FILE = envf
        mod.RUN = tmp / "run"
        mod.LOGS = tmp / "logs"
        mod.RUN.mkdir(parents=True, exist_ok=True)
        mod.LOGS.mkdir(parents=True, exist_ok=True)
        if ports:
            for n in mod.SERVICES:
                mod.SERVICES[n]["port"] = free_port()
        yield tmp
    finally:
        mod.ENV_FILE = saved["ENV_FILE"]
        mod.RUN = saved["RUN"]
        mod.LOGS = saved["LOGS"]
        for n, p in saved_ports.items():
            if n in mod.SERVICES:
                mod.SERVICES[n]["port"] = p
        shutil.rmtree(tmp, ignore_errors=True)


# ----------------------------------------------------------------------
# CHILD PROCESSES, AND THE PLATFORMS THAT DO NOT HAVE THEM
#
# iOS gives an application none. The shell runs commands in-process, a
# spawned command reports the parent's own pid, and a command spawned by a
# spawned command does not run at all while a return code comes back
# regardless. Measured on an iPhone 18,2 — see D55.
#
# TWO THINGS LIVE HERE, AND THEY ARE FOR DIFFERENT SUITES.
#
# `run_module` is for the common case, which the triage found to be most
# of them: a check that ran a CLI as a child only to read its output. The
# property under test is what the program DOES, not that it did it in
# another process. Calling it in-process tests the same property, keeps
# the check beside its neighbours, and leaves the class entirely — on a
# phone that is coverage gained rather than moved.
#
# `require_real_children` is for the few where the child IS the property:
# signals, pipes, fd inheritance, a fresh interpreter. Those suites
# declare the contract at the top and refuse wholesale when it is not met.
# One suite, one platform contract.
# ----------------------------------------------------------------------
HERE = _pl_here = __import__("pathlib").Path(__file__).resolve().parent

import contextlib as _ctx
import io as _io
import json as _json
import os as _os2
import platform as _pf2
import pathlib as _pl2
import runpy as _runpy
import secrets as _secrets
import shutil as _shutil
import subprocess as _sp
import sys as _sys2
import tempfile as _tf2
import types as _types


class Ran:
    """What `run_module` gives back, shaped like CompletedProcess so a
    converted check reads the same as the one it replaces."""

    def __init__(self, returncode, stdout, stderr):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr

    def __repr__(self):
        return (f"Ran(returncode={self.returncode!r}, "
                f"stdout={self.stdout[:40]!r}…)")


def run_module(argv, cwd=None, env=None, module=None):
    """Run a module's `__main__` in this process and capture what it did.

    argv    the command line WITHOUT the interpreter: ["arithmetic.py",
            "rows.txt"] or ["--selftest"] with `module` given.
    cwd     a directory to run in, restored afterwards.
    env     variables to set for the call, restored afterwards.

    SystemExit becomes the return code, which is what the child gave.
    Anything else raised is re-raised: a suite must not read a crash in
    its subject as an ordinary non-zero exit.
    """
    argv = [str(a) for a in argv]
    path = _pl2.Path(module) if module else _pl2.Path(argv[0])
    if not path.is_absolute():
        # A RELATIVE PATH MEANS RELATIVE TO WHERE THIS RUNS. Suites copy a
        # module into a scratch tree and run THAT copy; resolving to the
        # real tree instead ran the wrong file and reported on the wrong
        # one. Found by converting `compliance_pages.py --check`, which
        # started checking the shipped pages rather than the planted ones.
        here_first = (_pl2.Path(cwd) / path.name) if cwd else None
        path = here_first if (here_first and here_first.exists()) \
            else HERE / path.name
    out, err = _io.StringIO(), _io.StringIO()
    saved_argv, saved_cwd = _sys2.argv, _os2.getcwd()
    saved_env = {k: _os2.environ.get(k) for k in (env or {})}
    code = 0
    try:
        _sys2.argv = [str(path)] + argv[1:] if module is None else \
            [str(path)] + argv
        for k, v in (env or {}).items():
            _os2.environ[k] = str(v)
        if cwd:
            _os2.chdir(str(cwd))
        with _ctx.redirect_stdout(out), _ctx.redirect_stderr(err):
            try:
                _runpy.run_path(str(path), run_name="__main__")
            except SystemExit as e:
                # `sys.exit("a message")` PRINTS THAT MESSAGE TO STDERR
                # and exits 1. A real child does this at interpreter
                # level; caught in-process the message vanishes, and a
                # check reading stderr for the refusal saw nothing. Found
                # converting the compliance-page generator, whose
                # refusals all arrive this way.
                if isinstance(e.code, int) or e.code is None:
                    code = e.code or 0
                else:
                    print(e.code, file=_sys2.stderr)
                    code = 1
    finally:
        _sys2.argv = saved_argv
        _os2.chdir(saved_cwd)
        for k, v in saved_env.items():
            if v is None:
                _os2.environ.pop(k, None)
            else:
                _os2.environ[k] = v
    return Ran(code, out.getvalue(), err.getvalue())


CHILD_CONTRACT = "requires real child processes, observable through files"


# ----------------------------------------------------------------------
# ANSWERING FROM ANOTHER MACHINE'S RECORD
#
# The guards in this file are written for a platform that is not the one
# they are developed on, and the only faithful place to run them sits on
# the far side of shipping. `platform_probe.py --write` records a machine;
# setting AISSAY_PLATFORM_PROFILE to that record makes the probes below
# answer from it.
#
# THREE THINGS KEEP THIS HONEST.
#
#   It is off unless asked for. No default, no auto-detection, no file
#   picked up because it happened to be lying in the tree.
#
#   It is loud. The first probe answered from a record prints which
#   record, on stderr, once.
#
#   It cannot be laundered. The profile is self-hashed and an edited one
#   is refused; `replay_note()` is stamped into anything a run writes, so
#   a result produced by a desktop imitating a phone can never be read as
#   a result from the phone. See D60.
# ----------------------------------------------------------------------
_REPLAY = False           # not yet looked for
_REPLAY_ANNOUNCED = False


def replay_profile():
    """The profile this run answers from, or None. Looked up once."""
    global _REPLAY
    if _REPLAY is False:
        try:
            import platform_probe as _pp
            _REPLAY = _pp.replayed()
        except ImportError:
            _REPLAY = None
    return _REPLAY


def replay_note() -> str:
    """One sentence for any record written under a replay, or ""."""
    d = replay_profile()
    if not d:
        return ""
    return (f"ANSWERED FROM A RECORDED PROFILE ({d.get('name')}, measured "
            f"{d.get('at')} on {d.get('system')} {d.get('machine')}). This "
            f"machine is {_sys2.platform} {_pf2.machine()} and did not "
            f"answer for itself. This is not a result from that platform.")


def _replayed_fact(name: str):
    """(answered, why) from the recorded profile, or (None, "")."""
    global _REPLAY_ANNOUNCED
    d = replay_profile()
    if not d:
        return None, ""
    f = d.get("facts", {}).get(name)
    if not f:
        return None, ""
    if not _REPLAY_ANNOUNCED:
        _REPLAY_ANNOUNCED = True
        print(f"[replay] capability questions are being answered from "
              f"{d.get('name')}, not from this machine.", file=_sys2.stderr)
    return bool(f.get("ok")), (f.get("why") or "")


def child_process_probe():
    """Why real child processes are unavailable here, or None.

    At the same depth and shape as the checks it guards: spawn a command,
    have it write a nonce and a chosen exit code to a FILE, and require
    both to arrive from a process that is not this one.
    """
    ok, why = _replayed_fact("child_is_separate_process")
    if ok is not None:
        return None if ok else (why or "the recorded profile says a spawned "
                                       "command is not a separate process.")
    d = _pl2.Path(_tf2.mkdtemp())
    try:
        nonce = _secrets.token_hex(4)
        kid = d / "kid.py"
        kid.write_text(
            "import json, os, sys, pathlib\n"
            "pathlib.Path(sys.argv[1]).write_text(json.dumps("
            "{'pid': os.getpid(), 'nonce': sys.argv[2]}))\n"
            "raise SystemExit(5)\n", encoding="utf-8")
        out = d / "kid.json"
        r = _sp.run([_sys2.executable, str(kid), str(out), nonce],
                    capture_output=True, text=True, timeout=60)
        if not out.exists():
            return ("a spawned command did not run at all — it wrote no "
                    "file. On this platform commands are executed "
                    "in-process and a spawned command cannot itself spawn.")
        got = _json.loads(out.read_text(encoding="utf-8"))
        if got.get("nonce") != nonce:
            return "a spawned command did not receive its arguments intact."
        if got.get("pid") == _os2.getpid():
            return (f"a spawned command reports this process's own pid "
                    f"({_os2.getpid()}), so there is no child process — the "
                    f"shell runs commands in-process and `subprocess` is an "
                    f"emulation.")
        if r.returncode != 5:
            return (f"a spawned command's exit code did not survive: asked "
                    f"for 5, received {r.returncode}.")
        try:
            log = d / "fd.txt"
            with log.open("w", encoding="utf-8") as fh:
                _sp.run([_sys2.executable, "-c", "print('fd')"], stdout=fh,
                        stderr=_sp.STDOUT, timeout=60)
        except OSError as e:
            return (f"this platform will not hand a child process a file "
                    f"descriptor to write to ({type(e).__name__}: {e}).")
        return None
    except OSError as e:
        return f"{type(e).__name__}: {e}"
    finally:
        _shutil.rmtree(d, ignore_errors=True)


def require_real_children(suite: str):
    """Declare this suite's platform contract, or refuse it wholesale.

    A DECLARATION THAT EXECUTES. Not a comment and not a string constant:
    a string can drift from behaviour, and the call IS the behaviour.
    `static_check` rule 11 looks for this call, so a suite that spawns
    without it is a finding.

    Refusing is not skipping. Zero checks are counted, nothing is claimed,
    and the refusal goes to the verdict file as well as the screen —
    because on the platform this exists for, the exit code is one of the
    broken things.
    """
    why = child_process_probe()
    if not why:
        return
    msg = (f"REFUSED: this suite {CHILD_CONTRACT}, and this platform does "
           f"not provide it.\n  {why}\n"
           f"  No checks were run. That is not a pass and not a failure of "
           f"the code under test; it is a platform that cannot host this "
           f"suite.")
    print(msg)
    # Under the RUNNING suite's name as well as this one's — see
    # `_file_refusal`. A refusal filed only under the declaring module is
    # a refusal the runner reads as a failure.
    _file_refusal(suite, why, msg)
    raise SystemExit(2)


# ----------------------------------------------------------------------
# TWO CAPABILITIES, NOT ONE
#
# The probe above asks for a SEPARATE PROCESS: its own pid, its own
# `sys.path`, signals that reach it. That is what a suite needs when the
# child is the property.
#
# A runner needs less, and conflating the two would have been expensive.
# `run_tests.py` on iOS spawns a suite, the suite runs, and its exit code
# and output arrive — measured, depth 1 is faithful there. It is only the
# SECOND level that does not exist. So demanding a distinct pid from the
# runner would have refused the whole test run on the one platform this
# work exists to characterise, on the strength of a property the runner
# never needed.
#
# So: `require_child_execution` for launching and observing, which
# a-Shell provides; `require_real_children` for a genuinely separate
# process, which it does not. Rule 11 accepts either declaration, because
# either one is a file saying out loud what it depends on.
# ----------------------------------------------------------------------
EXECUTION_CONTRACT = ("requires that a spawned command runs and its exit "
                      "code and output come back")


def child_execution_probe():
    """Why a spawned command cannot be launched and observed, or None.

    Deliberately does NOT check the pid. A platform that runs the command
    in this process still ran it, and a runner that only needs the result
    has no business refusing over how it was produced.
    """
    # A DIFFERENT QUESTION, SO A DIFFERENT FACT. `child_runs` is whether
    # a command executes at all; `child_is_separate_process` is whether
    # it is its own process. On the phone the first is true and the
    # second is false, and reading one for the other would have refused
    # the whole test run on a platform that can host most of it.
    ok, why = _replayed_fact("child_runs")
    if ok is not None:
        return None if ok else (why or "the recorded profile says a spawned "
                                       "command does not run at all.")
    d = _pl2.Path(_tf2.mkdtemp())
    try:
        nonce = _secrets.token_hex(4)
        kid = d / "kid.py"
        kid.write_text(f"print({nonce!r})\nraise SystemExit(6)\n", encoding="utf-8")
        r = _sp.run([_sys2.executable, str(kid)], capture_output=True,
                    text=True, timeout=60)
        if r.returncode != 6:
            return (f"a spawned command's exit code did not survive: asked "
                    f"for 6, received {r.returncode}.")
        if nonce not in (r.stdout or ""):
            return ("a spawned command's output did not come back: the "
                    "capture was empty or did not contain what the command "
                    "printed.")
        return None
    except OSError as e:
        return f"{type(e).__name__}: {e}"
    finally:
        _shutil.rmtree(d, ignore_errors=True)


def _running_suite():
    """The suite this process was started as, or None.

    A REFUSAL HAS TO BE FILED UNDER THE NAME THE RUNNER WILL LOOK UP.
    `require_child_execution("ios_acceptance")` refusing inside
    `test_supply` wrote nothing the runner could find, so a correct
    refusal was counted as a failure — the exact confusion D55 exists to
    remove, reintroduced by naming the verdict after the module that
    raised it rather than the suite that is running. See D64.
    """
    try:
        first = _pl2.Path(_sys2.argv[0]).name
    except Exception:                                        # noqa: BLE001
        return None
    if not first.endswith(".py"):
        return None
    if not (first.startswith(("test_", "mock_"))
            or first in ("run_tests.py", "ios_acceptance.py",
                         "windows_acceptance.py", "aws_kms_acceptance.py")):
        return None
    return first[:-3]


def _file_refusal(name: str, why: str, msg: str):
    """Write the refusal where a reader will look for it: under the
    running suite's name, and under the declaring module's if different."""
    try:
        import verdict as _v
    except Exception:                                        # noqa: BLE001
        return
    for who in {n for n in (_running_suite(), name) if n}:
        try:
            _v.write(HERE, who, passed=False, checks=0, note=msg,
                     failures=[f"refused: {why}"])
        except Exception:                                    # noqa: BLE001
            pass


def require_child_execution(name: str):
    """Declare that this file launches commands and reads their results.

    A DECLARATION THAT EXECUTES — rule 11 looks for this call. It refuses
    only when a spawned command cannot be launched or observed at all, at
    which point nothing this file does could mean anything.
    """
    why = child_execution_probe()
    if not why:
        return
    msg = (f"REFUSED: {name} {EXECUTION_CONTRACT}, and this platform does "
           f"not provide it.\n  {why}")
    print(msg, file=_sys2.stderr)
    _file_refusal(name, why, msg)
    raise SystemExit(2)


# ----------------------------------------------------------------------
# A CRYPTO LIBRARY OLD ENOUGH TO BE MISSING THE CALLS
#
# iOS ships cryptography 3.4.8 — August 2021, the last release before the
# library required a Rust build, which is why nothing newer exists there.
# It lacks the raw key-material accessors this tree uses, and a suite that
# needs them died mid-run with
#
#     AttributeError: '_Ed25519PrivateKey' object has no attribute
#     'private_bytes_raw'
#
# which reads like our bug. A refusal names the limit once. A traceback is
# an undiagnosed failure somebody has to triage, and on that platform it
# was eight of them.
#
# PROBED BY USE, NOT BY VERSION NUMBER. Asking the version would be
# discrimination by resemblance — a rebuild, a backport or a vendored fork
# can carry any number. The question is whether the call works.
# ----------------------------------------------------------------------
CRYPTO_CONTRACT = ("requires a cryptography build carrying the raw "
                   "key-material accessors")


def modern_crypto_probe(keyclass=None):
    """Why this cryptography build cannot do what the tree needs, or None.

    `keyclass` is a SEAM, for the same reason `_Kernel32` and
    `liveness_probe` are seams: the library that lacks these calls cannot
    be installed here, and its classes are C extensions that cannot be
    monkeypatched, so without a seam this function could never be
    exercised at all — and an unexercised refusal is the shape of a check
    that cannot fail.
    """
    if keyclass is None:
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey as keyclass)
        except ImportError as e:
            return f"the cryptography library is not importable ({e})."
    try:
        k = keyclass.generate()
        k.private_bytes_raw()
        k.public_key().public_bytes_raw()
    except AttributeError:
        ver = "unknown"
        try:
            import cryptography
            ver = cryptography.__version__
        except Exception:                                    # noqa: BLE001
            pass
        return (f"this build ({ver}) has no raw key-material accessors — "
                f"`private_bytes_raw` and `public_bytes_raw` arrived after "
                f"it. iOS ships 3.4.8 because the library has required a "
                f"Rust build since 35.0 and nobody builds Rust for iOS.")
    except Exception as e:                                   # noqa: BLE001
        return f"generating a key failed ({type(e).__name__}: {e})."
    return None


def require_modern_crypto(name: str):
    """Declare this suite's dependency on the newer key API, or refuse it.

    A DECLARATION THAT EXECUTES, same as the child-process contracts.
    Refusing names the limit once, in a sentence; the alternative is an
    AttributeError halfway through that looks like a defect in this code.
    """
    why = modern_crypto_probe()
    if not why:
        return
    msg = (f"REFUSED: {name} {CRYPTO_CONTRACT}, and this platform does not "
           f"provide it.\n  {why}\n"
           f"  No checks were run. That is not a pass and not a failure of "
           f"the code under test; it is a platform limit, and the support "
           f"table carries it as one.")
    print(msg)
    try:
        import verdict as _v
        _v.write(HERE, name, passed=False, checks=0, note=msg,
                 failures=[f"refused: {why}"])
    except Exception:                                        # noqa: BLE001
        pass
    raise SystemExit(2)


# ----------------------------------------------------------------------
# A GUARD THAT CONTAINS ITS PROBE
#
# `shutil.which("node")` proves the TOOL exists. It says nothing about
# whether a child can be observed, and on a platform where a tool might be
# present while capture lies, that guard is half a declaration.
#
# So the inline form is the conjunction:
#
#     if shutil.which("node") and testenv.children_observable():
#
# and the skip is COUNTED AND PRINTED, never silent, with the floor set to
# the without-tool count so an absence cannot mask a truncation.
#
# This is the form for a check that spawns an OPTIONAL EXTERNAL TOOL and
# already degrades correctly without it. A suite whose SUBJECT is the
# child still declares at module top and refuses wholesale. Putting the
# module-top form on four suites that only spawn when node is present
# turned a graceful skip into a wholesale refusal and discarded checks
# that were passing. See D57.
_CHILDREN_OBSERVABLE = None


def children_observable(recheck: bool = False) -> bool:
    """Whether a spawned command can be run and observed here.

    Cached: the probe spawns, and a guard asked once per check would pay
    for itself many times over in a suite. `recheck=True` for the tests
    that need to see it change.
    """
    global _CHILDREN_OBSERVABLE
    if _CHILDREN_OBSERVABLE is None or recheck:
        _CHILDREN_OBSERVABLE = child_process_probe() is None
    return _CHILDREN_OBSERVABLE


def why_not_observable() -> str:
    """The sentence for the skip line, so it is never a bare 'skipped'."""
    return child_process_probe() or ""


# ----------------------------------------------------------------------
# A STAND-IN FOR THE APP THAT STARTS A PROGRAM AND TALKS TO IT (20.9.0)
#
# Cupel's connector for Claude is a program Claude's desktop app starts and
# speaks to over its standard input and output, one line of JSON at a time.
# The suites that hold it stand where the app stands. The standing is the
# same in each, so it is written once: start the program in a home folder
# and a working folder the suite owns, write it lines, read its lines, keep
# everything it ever wrote on either stream, and end it by ending its input.
def node_here(at_least: int = 18):
    """(path, version) of a Node new enough on the PATH, or (None, why not).
    The why is a sentence for a SKIP line, so a skip is never a bare one."""
    n = _shutil.which("node")
    if not n:
        return None, "there is no `node` on the PATH"
    try:
        v = _sp.run([n, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        major = int(v.lstrip("v").split(".")[0])
    except (OSError, ValueError, _sp.SubprocessError):
        return None, "`node --version` did not answer"
    return (n, v) if major >= at_least else (None, f"the `node` on the PATH is {v}, and {at_least} or newer is asked for")


def _a_script_starts_by_its_path(folder) -> bool:
    """Whether this computer starts a text file that names, on its first
    line, the program to read it with. Asked by doing it: a Mac and a Linux
    machine do, and Windows starts a program and nothing else."""
    f = pathlib.Path(folder) / "does-a-script-start"
    f.write_text(f"#!{_sys2.executable}\nraise SystemExit(7)\n", encoding="utf-8")
    f.chmod(0o755)
    try:
        return _sp.run([str(f)], capture_output=True, timeout=60).returncode == 7
    except (OSError, _sp.SubprocessError):
        return False
    finally:
        f.unlink()


def stand_in(folder, name, code) -> str:
    """A program that does what `code` (Python) says, started by its path
    alone: for a suite that needs something other than a real Python where
    a Python is expected. A script, where a script starts by its path.
    Where only a program does, the small one pip puts there for every
    command it installs, made with pip's own maker of them. Its path."""
    folder = pathlib.Path(folder)
    if _a_script_starts_by_its_path(folder):
        f = folder / name
        f.write_text(f"#!{_sys2.executable}\n{code}", encoding="utf-8")
        f.chmod(0o755)
        return str(f)
    from pip._vendor.distlib.scripts import ScriptMaker
    maker = ScriptMaker(None, str(folder))
    maker.executable, maker.variants, maker.script_template = _sys2.executable, {""}, code.replace("%", "%%")
    return str(maker.make(f"{name} = nothing:nothing")[0])


def bare_env(home, **more) -> dict:
    """The smallest environment a suite starts a program in: a home folder
    the suite owns, the PATH, and, where the computer has them, the names
    Windows will not run a program without. A Node started there with no
    SYSTEMROOT stops before its first line, and the suite then reports a
    program that never ran as one that answered wrongly."""
    keep = {k: _os2.environ[k] for k in ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP") if k in _os2.environ}
    return {**keep, "HOME": str(home), "USERPROFILE": str(home), "PATH": _os2.environ.get("PATH", ""), **more}


class StdioPeer:
    """Starts `cmd` and speaks JSON-RPC to it, one line each way."""

    def __init__(self, cmd, env, cwd):
        import queue as _queue
        import threading as _threading
        self.p = _sp.Popen([str(c) for c in cmd], stdin=_sp.PIPE, stdout=_sp.PIPE, stderr=_sp.PIPE, env=dict(env), cwd=str(cwd))
        self.q, self.raw, self.err, self.kept, self.n = _queue.Queue(), [], [], {}, 0
        self._empty = _queue.Empty
        _threading.Thread(target=self._read, args=(self.p.stdout, self.q, self.raw), daemon=True).start()
        _threading.Thread(target=self._read, args=(self.p.stderr, None, self.err), daemon=True).start()

    @staticmethod
    def _read(stream, q, keep):
        for line in iter(stream.readline, b""):
            keep.append(line.decode("utf-8", "replace").rstrip("\n"))
            if q is not None:
                q.put(keep[-1])

    def raw_send(self, text):
        self.p.stdin.write(text.encode("utf-8") + b"\n")
        self.p.stdin.flush()

    def send(self, obj):
        self.raw_send(_json.dumps(obj, ensure_ascii=False))

    def line(self, timeout=60):
        """The next line it wrote where answers go, parsed; None when it wrote none in time. A line that is not
        JSON comes back as {"_not_json": the line}: that is a finding for the suite to report, not a way to stop it."""
        try:
            text = self.q.get(timeout=timeout)
        except self._empty:
            return None
        try:
            return _json.loads(text)
        except ValueError:
            return {"_not_json": text}

    def reply_to(self, id_, timeout=90):
        """The response carrying this id, whenever it comes; others that arrive first are kept for their own askers."""
        import time as _time
        end = _time.time() + timeout
        while id_ not in self.kept and _time.time() < end:
            m = self.line(timeout=max(0.1, end - _time.time()))
            if isinstance(m, dict) and "id" in m and isinstance(m["id"], (str, int)):
                self.kept[m["id"]] = m
            elif m is not None:
                self.kept.setdefault("_other", []).append(m)
        return self.kept.pop(id_, None)

    def ask(self, method, params=None, timeout=90):
        self.n += 1
        msg = {"jsonrpc": "2.0", "id": self.n, "method": method}
        if params is not None:
            msg["params"] = params
        self.send(msg)
        return self.reply_to(self.n, timeout) or {}

    def tool(self, name, arguments=None, timeout=90):
        """Call a tool: (its answer, parsed when it is JSON; whether it is marked an error; the whole reply)."""
        r = self.ask("tools/call", {"name": name, **({} if arguments is None else {"arguments": arguments})}, timeout)
        res = r.get("result") or {}
        text = (res.get("content") or [{}])[0].get("text", "")
        try:
            return _json.loads(text), res.get("isError"), r
        except ValueError:
            return text, res.get("isError"), r

    def close(self, timeout=20):
        """End its input and wait: its exit code, or the words "did not end" (and then it is stopped)."""
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            return self.p.wait(timeout=timeout)
        except _sp.TimeoutExpired:
            self.p.kill()
            return "did not end"


# A MAC'S KEYCHAIN, MADE UP (20.17.0): the four things computer_key.py asks the Mac's own program for, answered as that program
# answers them, with what is kept in a file beside it. The word in the file `mood` makes it locked, or make it say no, or be full,
# or keep something else than it was given, or never answer. Start it with this Python: `(sys.executable, str(path))`.
KEYCHAIN = r'''import json, pathlib, shlex, sys, time
here = pathlib.Path(__file__).resolve().parent
with open(here / "asked", "a") as f: f.write(json.dumps(sys.argv[1:]) + "\n")
mood = (here / "mood").read_text().strip() if (here / "mood").exists() else ""
box = here / "box.json"
kept = json.loads(box.read_text()) if box.exists() else {}
def run(w):
    what, opts, i = w[0], {}, 1
    while i < len(w):
        if w[i] in ("-a", "-s", "-l", "-j") or (w[i] == "-w" and what.startswith("add")): opts[w[i]] = w[i + 1]; i += 2
        else: opts[w[i]] = True; i += 1
    name = opts.get("-a", "") + "/" + opts.get("-s", "")
    if mood == "hang": time.sleep(60)
    if mood == "locked": sys.stderr.write("security: SecKeychainItemCopyContent: User interaction is not allowed.\n"); return 36
    if mood == "no": sys.stderr.write("security: SecKeychainSearchCopyNext: User canceled the operation.\n"); return 128
    if what == "add-generic-password":
        if mood == "full": sys.stderr.write("security: SecKeychainItemCreateFromContent: write permissions error.\n"); return 61
        kept[name] = opts["-w"] if mood != "forgetful" else "00" * 32
        box.write_text(json.dumps(kept)); return 0
    if name not in kept: sys.stderr.write("security: SecKeychainSearchCopyNext: The specified item could not be found in the keychain.\n"); return 44
    if what == "find-generic-password": print(kept[name]); return 0
    if what == "delete-generic-password": del kept[name]; box.write_text(json.dumps(kept)); return 0
    return 2
if sys.argv[1:2] == ["-i"]:
    for line in sys.stdin:
        if line.strip(): run(shlex.split(line))
    sys.exit(0)
sys.exit(run(sys.argv[1:]))
'''
