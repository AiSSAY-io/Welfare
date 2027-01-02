#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
computer_key.py — the key to a log, kept by the computer and not in the folder (20.17.0).

A log is sealed, and its key is a file in the same folder. So whoever has the
folder has the log: a backup, a folder that is copied to a service by itself,
an old disk. This gives the key to the computer instead. On a Mac that is the
Keychain. On Windows it is the protection Windows gives to one account
(DPAPI). Nothing is installed for either, and nothing leaves the computer.

WHAT IS IN THE FOLDER AFTERWARDS, in place of `master.key`:

    master.key.os         the same key, locked. On a Mac the lock's own key is in the Keychain, under the name AiSSAY. On
                          Windows the whole of it was locked by Windows, and only the same account on the same computer opens it.
    master.key.recovery   the same key, locked with a recovery key that only the person has.

And in place of `games.json`, where there are games: `games.json.os`, locked
with a key made from the log's own (20.17.1). Nothing else beside a log holds
a word that anybody wrote.

THE RECOVERY KEY IS NOT OPTIONAL. A Mac whose password is reset may start a
new Keychain. A computer is lost, or replaced. Then the folder alone opens
nothing, which is what was asked for, and the person's own log is gone unless
there is another way in. So nothing is moved until the person has one.

THE ORDER IS THE SAFETY. The key that opens the log is read, and is held to
the log. It is locked twice, and both are read back from the disk and opened.
Only then is the file that was the key taken away. Whatever stops this in the
middle, the file is still there, and a folder that has both is opened with
the file, as it always was.

WHAT THIS IS NOT. Any program the person runs can ask the Keychain for this
as this program does, and Windows opens it for any program of the same
account. It keeps the log from somebody who has the folder, and not from
somebody who is at the computer as the person. A copy made before the key was
moved still has the key in it. And a file that was deleted can sometimes be
found again on a disk: where that matters, the log wants a new key
(`store.py`, the re-key ceremony) and not only a new place for the old one.

    python3 computer_key.py DIR              who keeps the key to this log
    python3 computer_key.py DIR --lock       give it to this computer
    python3 computer_key.py DIR --unlock     put it back in the folder
    python3 computer_key.py DIR --recover    open it here with the recovery key: a new computer, or a Keychain that was reset
"""
from __future__ import annotations

import base64
import datetime
import json
import os
import pathlib
import re
import secrets
import subprocess
import sys

import util

CLEAR = "master.key"                            # the key itself, in the folder
FILE = "master.key.os"                          # locked by the computer
RECOVERY = "master.key.recovery"                # locked with the recovery key
KIND, RECOVERY_KIND, SCHEMA_VERSION = "os_wrapped_key", "recovery_wrapped_key", 1
NAME = "AiSSAY"                                 # what it is called in the Mac's Keychain
SECURITY = ("/usr/bin/security",)               # the Mac's own program for its Keychain
KEYCHAIN = None                                 # which one: None is the person's own. A suite uses one it made, and no setting reaches this
WAIT = 90                                       # seconds: a Mac may be showing the person a question
LETTERS = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"    # no I, L, O or U: nothing in a recovery key can be read two ways
FIRST = (20, 17)                                # the first version that can open a log whose key was moved

READ_ME = {
    "keychain": "The key to this folder, locked. What unlocks it is in the Keychain of the Mac it was locked on, under the name AiSSAY. "
                "Anywhere else, only the recovery key opens it.",
    "windows": "The key to this folder, locked by Windows for one account on one computer. Anywhere else, only the recovery key opens it.",
    "recovery": "The key to this folder, locked with the recovery key that was shown when the key was moved. Nobody else has that, and AiSSAY does not.",
}


WHO = {"folder": "in the folder, in the file " + CLEAR, "keychain": "in this Mac's Keychain, under the name " + NAME, "windows": "with Windows, for your account on this computer",
       "passphrase": "in the folder, under a passphrase", "kms": "with a key manager", "": "nowhere that can be seen from here"}


class Kept(ValueError):
    """The key to a log is in a computer's keeping, and did not come out of it here."""


class NotHere(Kept):
    """This computer does not have it: the folder came from another one, or the Keychain was reset."""


class HeldBack(Kept):
    """This computer has it and did not hand it over: the Keychain is locked, or the person said no."""


NOT_HERE = ("This log is locked, and this computer does not have its key. It was locked on another computer, or this one's own store of "
            "keys was reset. The recovery key opens it: start Cupel and press Open it, or run  python3 computer_key.py FOLDER --recover")
HELD_BACK = ("This log is locked, and the computer did not hand over its key ({why}). On a Mac, open Keychain Access, unlock the login "
             "keychain, and try again. The recovery key opens it as well")


def _b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _key_id(key: bytes) -> str:
    from store import key_id
    return key_id(key)


def _about(store_id: str, kid: str) -> bytes:
    """What a locked key is bound to, so that one log's cannot be put in
    another's place: the two names, in the one way to write them."""
    return json.dumps({"aissay": "store-master-key", "key_id": kid, "store_id": store_id}, sort_keys=True, separators=(",", ":")).encode("ascii")


def _sealed(with_key: bytes, key: bytes, about: bytes) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    n = os.urandom(12)
    return _b64(n + AESGCM(with_key).encrypt(n, key, about))


def _unsealed(with_key: bytes, text: str, about: bytes) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = base64.b64decode(text)
    return AESGCM(with_key).decrypt(raw[:12], raw[12:], about)


# --------------------------------------------------------------------------
# the two places a computer has for this
# --------------------------------------------------------------------------

class Keychain:
    """The Mac's. A Keychain keeps a short secret under a name, and the Mac
    locks it with the person's own password. What is put there is a key made
    for this one log, and the log's own key is locked with that and stays in
    the folder: so a log has one thing in the Keychain, whatever happens in
    the folder, and two logs have two.

    It is asked through the Mac's own program for it, and the secret goes to
    that program on its input. A word on a command line can be read by
    anybody who lists the programs that are running."""
    kept_by = "keychain"

    def _ask(self, *words, line=None):
        try:
            return subprocess.run([*SECURITY, *words], capture_output=True, encoding="utf-8", errors="replace", timeout=WAIT,
                                  **({"input": line} if line is not None else {"stdin": subprocess.DEVNULL}))
        except subprocess.TimeoutExpired:
            raise HeldBack(HELD_BACK.format(why="it was waiting for an answer, and none came")) from None
        except OSError as e:
            raise HeldBack(HELD_BACK.format(why=f"{SECURITY[0]} could not be run: {type(e).__name__}")) from None

    def _where(self) -> list:
        return [str(KEYCHAIN)] if KEYCHAIN else []

    def _get(self, account: str) -> bytes:
        r = self._ask("find-generic-password", "-a", account, "-s", NAME, "-w", *self._where())
        if r.returncode == 0:
            try:
                return bytes.fromhex(r.stdout.strip())
            except ValueError:
                raise NotHere(NOT_HERE) from None
        said = (r.stderr or "").strip().splitlines()
        if r.returncode == 44 or any("could not be found" in s for s in said):
            raise NotHere(NOT_HERE)
        raise HeldBack(HELD_BACK.format(why=(said[-1] if said else f"it answered {r.returncode}")[:200]))

    def seal(self, key: bytes, store_id: str, kid: str) -> dict:
        own = secrets.token_bytes(32)
        words = ["add-generic-password", "-U", "-a", store_id, "-s", NAME, "-l", f'"{NAME}: the key to a log"',
                 "-j", '"Opens a log that Cupel or AiSSAY keeps on this Mac. If you delete this, only its recovery key opens it."', "-w", own.hex()]
        r = self._ask("-i", line=" ".join(words + [f'"{w}"' for w in self._where()]) + "\n")
        try:
            there = self._get(store_id) == own
        except Kept:
            there = False
        if not there:
            said = (r.stderr or r.stdout or "").strip().splitlines()
            raise HeldBack("The Keychain did not take the key, so nothing was changed" + (f" ({said[-1][:200]})" if said else ""))
        return {"ciphertext": _sealed(own, key, _about(store_id, kid))}

    def open(self, doc: dict) -> bytes:
        own = self._get(doc["store_id"])
        try:
            return _unsealed(own, doc["ciphertext"], _about(doc["store_id"], doc["key_id"]))
        except Exception:                                    # noqa: BLE001 - what is under that name is not what locked this
            raise NotHere(NOT_HERE) from None

    def forget(self, doc: dict) -> None:
        try:
            self._ask("delete-generic-password", "-a", doc["store_id"], "-s", NAME, *self._where())
        except Kept:
            pass                                             # it opens nothing any more


def _dpapi(data: bytes, about: bytes, unlock: bool) -> bytes:
    """Windows' own two calls for this, `CryptProtectData` and the one that
    undoes it. OSError where Windows says no."""
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("at", ctypes.c_void_p)]

    crypt32, kernel32 = ctypes.WinDLL("crypt32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.LocalFree.argtypes, kernel32.LocalFree.restype = [ctypes.c_void_p], ctypes.c_void_p
    call = crypt32.CryptUnprotectData if unlock else crypt32.CryptProtectData
    call.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p if unlock else ctypes.c_wchar_p, ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                     wintypes.DWORD, ctypes.POINTER(Blob)]
    call.restype = wintypes.BOOL
    held = [ctypes.create_string_buffer(b, len(b)) for b in (data, about)]
    given, bound = (Blob(len(b), ctypes.cast(h, ctypes.c_void_p)) for b, h in zip((data, about), held))
    got = Blob()
    if not call(ctypes.byref(given), None if unlock else f"{NAME}: the key to a log", ctypes.byref(bound), None, None, 0x1, ctypes.byref(got)):      # 0x1: never a question on the screen
        n = ctypes.get_last_error()
        raise OSError(n, f"Windows answered {n & 0xFFFFFFFF:#x}")
    try:
        return ctypes.string_at(got.at, got.size)
    finally:
        kernel32.LocalFree(got.at)


class Windows:
    """Windows' own. It locks a few bytes for the account that asks, with
    what it makes from that account's password, and keeps nothing: what it
    gives back is the locked thing, and that goes in the folder."""
    kept_by = "windows"

    def seal(self, key: bytes, store_id: str, kid: str) -> dict:
        about = _about(store_id, kid)
        try:
            locked = _dpapi(key, about, False)
            there = _dpapi(locked, about, True) == key
        except OSError as e:
            raise HeldBack(f"Windows did not lock the key, so nothing was changed ({e})") from None
        if not there:
            raise HeldBack("Windows did not lock the key, so nothing was changed")
        return {"ciphertext": _b64(locked)}

    def open(self, doc: dict) -> bytes:
        try:
            return _dpapi(base64.b64decode(doc["ciphertext"]), _about(doc["store_id"], doc["key_id"]), True)
        except OSError:
            raise NotHere(NOT_HERE) from None

    def forget(self, doc: dict) -> None:
        pass                                                 # Windows kept nothing


KEEPERS = {"keychain": Keychain, "windows": Windows}


def _platform() -> str:
    return sys.platform


def on_mac() -> bool:
    """Asked here, once, by name (static_check rule 10), and by what `_platform` says, which a suite puts another's answer in."""
    return _platform() == "darwin"


def on_windows() -> bool:
    return _platform() == "win32"


def keeper():
    """What this computer keeps a key with, or None where there is nothing
    that this knows how to use. Linux has several, none of them always there,
    and a log on a server wants `passphrase` or `kms` and not a desktop's."""
    if on_mac() and os.path.isfile(SECURITY[0]):
        return Keychain()
    if on_windows():
        return Windows()
    return None


# --------------------------------------------------------------------------
# the recovery key
# --------------------------------------------------------------------------

def new_recovery() -> str:
    """Twenty-four letters and digits in six groups: 120 bits, which nobody
    guesses, and the length of the one a Mac gives for its own disk."""
    s = "".join(secrets.choice(LETTERS) for _ in range(24))
    return "-".join(s[i:i + 4] for i in range(0, 24, 4))


def tidy(code) -> str:
    """A recovery key as it was made, from what a person typed or pasted: in
    small letters, without its dashes, with an O for a nought, or as the
    whole of the file it was saved in."""
    whole = re.search(r"(?<![0-9A-Za-z])(?:[0-9A-Za-z]{4}-){5}[0-9A-Za-z]{4}(?![0-9A-Za-z])", str(code or ""))
    s = "".join(c for c in (whole.group(0) if whole else str(code or "")).upper() if c.isalnum())
    return s.replace("O", "0").replace("I", "1").replace("L", "1")


def _from_code(code: str, salt: bytes) -> bytes:
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    return Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(tidy(code).encode("utf-8"))


def _recovery_doc(key: bytes, code: str, store_id: str, kid: str) -> dict:
    salt = os.urandom(16)
    return {"kind": RECOVERY_KIND, "schema_version": SCHEMA_VERSION, "read_me": READ_ME["recovery"], "store_id": store_id, "key_id": kid, "at": _now(),
            "salt": _b64(salt), "ciphertext": _sealed(_from_code(code, salt), key, _about(store_id, kid))}


def _with_code(doc: dict, code: str) -> bytes:
    try:
        return _unsealed(_from_code(code, base64.b64decode(doc["salt"])), doc["ciphertext"], _about(doc["store_id"], doc["key_id"]))
    except Exception:                                        # noqa: BLE001
        raise ValueError("That is not the recovery key of this log. Nothing was changed") from None


# --------------------------------------------------------------------------
# a folder
# --------------------------------------------------------------------------

def _read(path, kind) -> dict:
    p = pathlib.Path(path)
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except ValueError:
        raise ValueError(f"{p.name} cannot be read: it is not as it was written") from None
    needs = ("store_id", "key_id", "ciphertext") + (("kept_by",) if kind == KIND else ("salt",))
    if not isinstance(doc, dict) or doc.get("kind") != kind or doc.get("schema_version") != SCHEMA_VERSION or not all(isinstance(doc.get(k), str) for k in needs) \
            or not re.fullmatch(r"[0-9a-f]{32}", doc["store_id"]):      # it goes on a command line, as the name to ask for
        raise ValueError(f"{p.name} is not one this version can read")
    return doc


def _write(path, doc) -> None:
    util.write_whole(path, json.dumps(doc, indent=2) + "\n")
    util.protect_file(path, quiet=True)


def _is_its_own(d: pathlib.Path) -> bool:
    """Whether the key that lies in the folder, beside one the computer
    keeps, is this log's. It is where a move was stopped in the middle. It is
    not where a version from before 20.17 opened an empty log whose key had
    been moved: that one makes a key where it finds none, and the key it
    makes opens nothing. The log says which key is its own."""
    try:
        said = json.loads((d / "key_state.json").read_text(encoding="utf-8")).get("current_key_id")
        return not said or _key_id(base64.urlsafe_b64decode((d / CLEAR).read_bytes())) == said
    except (OSError, ValueError, AttributeError):
        return True


def kept_by(folder) -> str:
    """Who keeps the key to a log: "folder", "keychain", "windows",
    "passphrase", "kms", or "" where there is no key to be seen. Read from
    what is in the folder. Nothing is opened and nobody is asked."""
    d = pathlib.Path(folder)
    if (d / CLEAR).is_file() and not ((d / FILE).is_file() and not _is_its_own(d)):
        return "folder"
    if (d / FILE).is_file():
        try:
            return str(_read(d / FILE, KIND).get("kept_by") or "")
        except (OSError, ValueError):
            return ""
    for name, how in (("master.key.wrapped", "passphrase"), ("master.key.kms", "kms")):
        if (d / name).is_file():
            return how
    return ""


def key_of(folder) -> bytes:
    """The key to a log whose key the computer keeps. Raises `Kept` where it
    does not come, and never falls back to anything."""
    doc = _read(pathlib.Path(folder) / FILE, KIND)
    here, how = keeper(), doc.get("kept_by")
    if how not in KEEPERS:
        raise ValueError(f"{FILE} says its key is kept by {str(how)[:40]!r}, which this version does not know")
    if here is None or here.kept_by != how:
        raise NotHere(NOT_HERE)                              # a Mac's folder on Windows, or either on Linux
    key = here.open(doc)
    if _key_id(key) != doc["key_id"]:
        raise NotHere(NOT_HERE)
    return key


def _own(store) -> pathlib.Path:
    if getattr(store, "_explicit_master", False):
        raise ValueError("this needs the log opened the way it is always opened, and not with a key passed in by hand")
    if store._ceremony() is not None:
        raise ValueError("this log is in the middle of getting a new key. Let that finish first")
    return pathlib.Path(store.dir)


def _say(store, by: str) -> None:
    """Write down in the log, and beside it, who keeps the key from now on."""
    store.key_provider, store.kms_backend_kind = ("computer", by) if by in KEEPERS else ("disk", None)
    decl = {**store._provider_declaration(), "name": store.key_provider, "backend_kind": store.kms_backend_kind}
    store._append({"type": "key_kept", "kind": "key_kept", "schema_version": 1, "at": _now(), "actor": store.actor, "key_id": _key_id(store.master), "provider": decl})
    st = store.key_state()
    if st is not None:
        store._write_state({**st, "provider": decl})


def _other_copies(d: pathlib.Path, key: bytes) -> list:
    """Files of this folder, other than the key's own, that hold the key as
    it is, or the shares it was split into. With one of them left behind, a
    copy of the folder would still open."""
    texts = {base64.urlsafe_b64encode(key), base64.b64encode(key)}
    out = [p.name for p in sorted(d.iterdir()) if p.is_file() and "key" in p.name and p.name not in (CLEAR, FILE, RECOVERY)
           and p.stat().st_size < 65536 and any(t in p.read_bytes() for t in texts)]
    return out + (["shares"] if (d / "shares").is_dir() and any((d / "shares").iterdir()) else [])


def _made(here, key: bytes, store_id: str) -> dict:
    kid = _key_id(key)
    return {"kind": KIND, "schema_version": SCHEMA_VERSION, "read_me": READ_ME[here.kept_by], "kept_by": here.kept_by, "store_id": store_id, "key_id": kid, "at": _now(),
            **here.seal(key, store_id, kid)}


def lock(store, code: str) -> dict:
    """Give this log's key to the computer. `code` is the recovery key, which
    the person has by now. {"kept_by"}. Raises, with the folder as it was,
    where it cannot be done."""
    here, d = keeper(), _own(store)
    by = kept_by(d)
    if by != "folder":
        raise ValueError("this computer keeps the key to this log already" if by in KEEPERS else f"the key to this log is kept another way: {WHO.get(by, by)}")
    if here is None:
        raise ValueError("this kind of computer has no place for a key that this can use, so the key stays in the folder")
    if len(tidy(code)) != 24:
        raise ValueError("a recovery key is 24 letters and digits. Make one with new_recovery()")
    store._ensure_declared()                                 # only under a key that opens what is in it
    key, store_id = store.master, secrets.token_hex(16)
    made = _made(here, key, store_id)                        # a Mac may ask the person something here, and nothing waits for the log meanwhile
    try:
        with store._lock():
            if kept_by(d) != "folder" or base64.urlsafe_b64decode((d / CLEAR).read_bytes()) != key:
                raise ValueError(f"the {CLEAR} in this folder is not the one the log was opened with. Nothing was changed")
            others = _other_copies(d, key)
            if others:
                raise ValueError(f"the key is in this folder a second time ({', '.join(others)}). Move that somewhere else first, or a copy of the folder would still open")
            before = None                                    # one that was stopped in the middle left it
            try:
                before = _read(d / FILE, KIND)
            except (OSError, ValueError):
                pass
            try:
                _write(d / RECOVERY, _recovery_doc(key, code, store_id, _key_id(key)))
                _write(d / FILE, made)
                # what is on the disk now, and not what was meant to be
                if _with_code(_read(d / RECOVERY, RECOVERY_KIND), code) != key or key_of(d) != key:
                    raise ValueError("what was locked did not open again as the same key, so nothing was changed")
                if games_there(d):
                    _lock_games(d, both_games(d), key)       # before the key goes, and the plain file after it: a stop in between leaves both, and both are read
                _take_away(d / CLEAR)
            except BaseException:
                for name in (FILE, RECOVERY, *([LOCKED_GAMES] if (d / GAMES).is_file() else [])):      # the plain file has every game while the key is in the folder
                    _take_away(d / name, quietly=True)
                raise
            opened(d, key)
            _say(store, here.kept_by)
    except BaseException:
        if (d / CLEAR).is_file():
            here.forget(made)
        raise
    if before:
        here.forget(before)
    return {"kept_by": here.kept_by}


def unlock(store) -> dict:
    """Put the key back in the folder, as it was before."""
    d = _own(store)
    by = kept_by(d)
    if by not in KEEPERS:
        raise ValueError("the key to this log is in the folder already" if by == "folder" else "this computer does not keep the key to this log")
    doc, key = _read(d / FILE, KIND), key_of(d)
    with store._lock():
        util.write_whole(d / CLEAR, base64.urlsafe_b64encode(key))
        util.protect_file(d / CLEAR)
        if base64.urlsafe_b64decode((d / CLEAR).read_bytes()) != key:
            _take_away(d / CLEAR, quietly=True)
            raise ValueError("the key could not be written to the folder. Nothing was changed")
        for name in (FILE, RECOVERY):
            _take_away(d / name)
        settle(d)
        _say(store, "folder")
    keeper().forget(doc)
    return {"kept_by": "folder"}


def recover(folder, code: str, opened=None) -> dict:
    """Open a log with its recovery key and give its key to THIS computer:
    the folder came from another one, or this one's Keychain was reset. Where
    this computer has no place for a key, it goes back into the folder.
    `opened(path, key)` opens the log with a key in hand."""
    d = pathlib.Path(folder)
    try:
        doc = _read(d / RECOVERY, RECOVERY_KIND)
    except OSError:
        raise ValueError("there is no recovery key for this log: its folder has no " + RECOVERY) from None
    key = _with_code(doc, code)
    if opened is None:
        from store import SecureStore
        opened = lambda p, k: SecureStore(str(p), master_key=k, create=False)      # noqa: E731
    store, here = opened(d, key), keeper()                   # refuses a key this log does not declare
    made = _made(here, key, doc["store_id"]) if here else None
    with store._lock():
        if made:
            old = (d / FILE).read_bytes() if (d / FILE).is_file() else None
            _write(d / FILE, made)
            if key_of(d) != key:
                util.write_whole(d / FILE, old) if old else _take_away(d / FILE, quietly=True)
                raise ValueError("what was locked did not open again as the same key. The recovery key still opens it")
        else:
            util.write_whole(d / CLEAR, base64.urlsafe_b64encode(key))
            util.protect_file(d / CLEAR)
            settle(d)
        by = kept_by(d)
        _say(store, by)
    return {"kept_by": by}


def _take_away(p: pathlib.Path, quietly=False) -> None:
    import time
    for left in (4, 3, 2, 1, 0):
        try:
            p.unlink()
            return
        except FileNotFoundError:
            return
        except OSError:                                      # Windows, while something else is reading it
            if left == 0:
                if quietly:
                    return
                raise
            time.sleep(0.2)


# --------------------------------------------------------------------------
# the one other file with words in it
# --------------------------------------------------------------------------

# GAMES LIE BESIDE THE LOG, NOT IN IT (games.py), and what an assistant says with a move is there in the clear. So a folder whose
# key had been given to the computer, of which Cupel's page says that a copy opens nowhere else, still showed that much (20.17.0).
# Where the computer keeps the key, they are locked with a key made from it, in a file of their own name: a Cupel from before
# 20.17.1 that is started on such a log finds no games and begins a plain file, and neither of the two is lost for it.
GAMES, LOCKED_GAMES = "games.json", "games.json.os"
_MARK = b"AiSSAY, locked with the key to the log beside this. 1\n"
_seen: dict = {}                                # a folder -> (its master.key.os as it was, the key to its games). Asking the Mac is a program started each time


def _from_master(master: bytes) -> bytes:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"aissay: the games beside a log, 1").derive(master)


def _as_it_is(d: pathlib.Path):
    s = (d / FILE).stat()
    return s.st_mtime_ns, s.st_size, s.st_ino


def _key_to_games(d: pathlib.Path) -> bytes:
    if kept_by(d) == "folder":
        return _from_master(base64.urlsafe_b64decode((d / CLEAR).read_bytes()))
    at = str(d.resolve())
    if at not in _seen or _seen[at][0] != _as_it_is(d):
        _seen[at] = (_as_it_is(d), _from_master(key_of(d)))
    return _seen[at][1]


def _lock_games(d: pathlib.Path, data: bytes, master: bytes = None) -> None:
    """Write them locked, and hold what is on the disk to what was meant to
    be: the plain file is taken away after this."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    nonce, box = os.urandom(12), AESGCM(_from_master(master) if master else _key_to_games(d))
    util.write_whole(d / LOCKED_GAMES, _MARK + nonce + box.encrypt(nonce, data, _MARK))
    util.protect_file(d / LOCKED_GAMES, quiet=True)
    if _open_games(d, box) != data:
        raise OSError(f"{LOCKED_GAMES} is not on the disk as it was written")


def _open_games(d: pathlib.Path, box):
    from cryptography.exceptions import InvalidTag
    b = (d / LOCKED_GAMES).read_bytes()
    try:
        return box.decrypt(b[len(_MARK):][:12], b[len(_MARK) + 12:], _MARK)
    except (InvalidTag, ValueError):
        return None


def games_there(folder) -> list:
    """What each of the two files holds, the locked one first. Raises `Kept`
    where the locked one does not open: it is never taken for an empty one,
    which the next move would have written over."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    d, out = pathlib.Path(folder), []
    if (d / LOCKED_GAMES).is_file():
        out.append(_open_games(d, AESGCM(_key_to_games(d))))
        if out[0] is None:
            raise NotHere(f"The games in {LOCKED_GAMES} do not open with the key to the log beside them")
    if (d / GAMES).is_file():
        out.append(util.read_private(d / GAMES))
    return out


def both_games(folder) -> bytes:
    """The games, as the one file they are. Where there are two, a move was
    stopped in the middle or an older Cupel was started on a log that is
    locked: every game of both, and of one that is in both, the later. A
    file that is not as it was written has no games in it, as ever."""
    there = games_there(folder)
    if len(there) < 2:
        return there[0] if there else b""
    by, read = {}, 0
    for data in there:
        try:
            games = [(g["id"], str(g.get("at") or ""), g) for g in json.loads(data.decode("utf-8"))["games"]]
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        read += 1
        for i, at, g in games:
            if i not in by or at > str(by[i].get("at") or ""):
                by[i] = g
    return json.dumps({"games": sorted(by.values(), key=lambda g: str(g.get("started") or ""))}, indent=1).encode("utf-8") if read else there[0]


def keep_games(folder, data: bytes) -> None:
    """Write them: locked where the computer keeps the key to the log, and
    as they always were where it does not. The other of the two goes."""
    d = pathlib.Path(folder)
    if kept_by(d) in KEEPERS:
        _lock_games(d, data)
        _take_away(d / GAMES, quietly=True)
    else:
        util.write_private(d / GAMES, data)
        _take_away(d / LOCKED_GAMES, quietly=True)


def settle(folder) -> None:
    """Put the games where the key is, when they are not. What cannot be put
    right now is left as it is, readable, for the next time."""
    d = pathlib.Path(folder)
    if (d / (GAMES if kept_by(d) in KEEPERS else LOCKED_GAMES)).is_file():
        try:
            keep_games(d, both_games(d))
        except (ValueError, OSError):
            pass


def opened(folder, master: bytes) -> None:
    """A log whose key the computer keeps was opened, with this key
    (store.py). So its games open too, without asking again; and if they
    still lie there in the clear, from 20.17.0, they are locked now."""
    d = pathlib.Path(folder)
    _seen[str(d.resolve())] = (_as_it_is(d), _from_master(master))
    settle(d)


# --------------------------------------------------------------------------
# by hand
# --------------------------------------------------------------------------


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    what = [a for a in argv if a in ("--lock", "--unlock", "--recover")]
    where = [a for a in argv if a not in what]
    if len(where) != 1 or len(what) > 1 or where[0].startswith("-"):
        print(__doc__)
        return 0 if {"-h", "--help"} & set(argv) else 2
    d = pathlib.Path(where[0]).expanduser()
    if not d.is_dir():
        print(f"There is no log at {d}. Nothing was made there.")
        return 1
    from store import SecureStore
    try:
        if what == ["--recover"]:
            r = recover(d, input("The recovery key: "))
            print(f"Opened. The key is {WHO[r['kept_by']]} now. The recovery key is the same one as before.")
        elif what == ["--lock"]:
            store = SecureStore(str(d), create=False)
            if keeper() is None or kept_by(d) != "folder":
                lock(store, new_recovery())                  # says why not
            code = new_recovery()
            print(f"\n  The recovery key:   {code}\n\nWrite it down, or keep it in a password manager, and not on this computer alone. If the computer is lost, or its\n"
                  f"own store of keys is reset, this is the only way into the log. Nobody can make another from outside.\n")
            if tidy(input("Type its last four characters to go on: ")) != tidy(code)[-4:]:
                print("Those are not the last four. Nothing was changed.")
                return 1
            r = lock(store, code)
            print(f"Done. The key is {WHO[r['kept_by']]} now. A copy of the folder that was made before this still has it.")
        elif what == ["--unlock"]:
            unlock(SecureStore(str(d), create=False))
            print("Done. The key is in the folder again, and the recovery key opens nothing any more.")
        else:
            print(f"The key to this log is {WHO.get(kept_by(d), kept_by(d))}.")
    except (ValueError, OSError, EOFError) as e:
        print(f"{e or type(e).__name__}".rstrip(".") + ".")
        return 1
    return 0


if __name__ == "__main__":
    util.any_letter()
    sys.exit(main())
