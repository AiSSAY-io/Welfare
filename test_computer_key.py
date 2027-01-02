# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""The key to a log, given to the computer and taken back (computer_key.py, 20.17.0).

The whole of it is run against a Keychain and a Windows made up here, on any
computer: one that works, one that is locked, one that says no, one that was
reset, and somebody else's. On a Mac it is run again against the Mac's own
Keychain program, with a keychain made for this and thrown away, and on
Windows against Windows' own calls. Nothing is put in anybody's own.

Run: python test_computer_key.py"""
import base64
import contextlib
import hashlib
import io
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile

import testenv                                                # what a suite prints, on any computer, and a Keychain that is made up
# this suite starts programs: a Keychain that is made up, a Mac's own, and the command as a person types it (static_check rule 11)
testenv.require_child_execution("test_computer_key")
for _k in [k for k in os.environ if k.startswith("AISSAY_")]:
    del os.environ[_k]
sys.dont_write_bytecode = True

import computer_key as K                                       # noqa: E402
import evidence_grade                                          # noqa: E402
import util                                                    # noqa: E402
import welfare as W                                            # noqa: E402
from store import SecureStore, key_id                          # noqa: E402

fails, n = [], 0


def check(name, got, want=True):
    global n
    n += 1
    if got != want:
        fails.append(name)
        print(f"  FAIL {name}: got {str(got)[:600]!r} want {str(want)[:300]!r}")


def raised(fn, kind=Exception):
    try:
        fn()
    except kind as e:
        return f"{type(e).__name__}: {e}"
    return ""


tmp = pathlib.Path(tempfile.mkdtemp(prefix="computer-key-")).resolve()
quiet = contextlib.redirect_stdout(io.StringIO())

# ---------------------------------------------------------------------------
# computers, made up
# ---------------------------------------------------------------------------


class Mac:
    """A Mac with a Keychain of its own, made up."""
    kept_by, real = "keychain", False

    def __init__(self, name):
        self.at = tmp / f"mac-{name}"
        self.at.mkdir()
        self.program = self.at / "security.py"
        self.program.write_text(testenv.KEYCHAIN, encoding="utf-8")

    def mood(self, m=""):
        (self.at / "mood").write_text(m, encoding="utf-8")

    def inside(self):
        p = self.at / "box.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def asked(self):
        return [json.loads(x) for x in (self.at / "asked").read_text(encoding="utf-8").splitlines()]

    @contextlib.contextmanager
    def here(self):
        was = K.SECURITY, K._platform, K.WAIT
        K.SECURITY, K._platform, K.WAIT = (sys.executable, str(self.program)), lambda: "darwin", 20
        try:
            yield self
        finally:
            K.SECURITY, K._platform, K.WAIT = was


class Win:
    """Windows, made up: what one account locks, only that account opens."""
    kept_by, real = "windows", False

    def __init__(self, name):
        self.secret, self.m = hashlib.sha256(name.encode()).digest(), ""

    def mood(self, m=""):
        self.m = m

    def inside(self):
        return {}

    def _call(self, data, about, unlock):
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        if self.m in ("locked", "no", "full"):
            raise OSError(5, "Windows answered 0x5")
        if unlock:
            try:
                return AESGCM(self.secret).decrypt(data[4:16], data[16:], about)
            except Exception:                                 # noqa: BLE001
                raise OSError(13, "Windows answered 0xd") from None
        k = os.urandom(12)
        return b"DPPI" + k + AESGCM(self.secret).encrypt(k, data if self.m != "forgetful" else b"\0" * 32, about)

    @contextlib.contextmanager
    def here(self):
        was = K._dpapi, K._platform
        K._dpapi, K._platform = self._call, lambda: "win32"
        try:
            yield self
        finally:
            K._dpapi, K._platform = was


class RealMac:
    """The Mac this is running on, and a keychain made for this alone."""
    kept_by, real = "keychain", True

    def __init__(self, name):
        self.at = tmp / f"{name}.keychain-db"
        for words in (["create-keychain", "-p", "made up", str(self.at)], ["unlock-keychain", "-p", "made up", str(self.at)], ["set-keychain-settings", str(self.at)]):
            subprocess.run([*K.SECURITY, *words], check=True, capture_output=True)

    def lock(self):
        subprocess.run([*K.SECURITY, "lock-keychain", str(self.at)], check=True, capture_output=True)

    def unlock(self):
        subprocess.run([*K.SECURITY, "unlock-keychain", "-p", "made up", str(self.at)], check=True, capture_output=True)

    def inside(self):
        r = subprocess.run([*K.SECURITY, "dump-keychain", str(self.at)], capture_output=True, text=True)
        return {line.split('"')[-2]: 1 for line in r.stdout.splitlines() if '"acct"<blob>=' in line}

    @contextlib.contextmanager
    def here(self):
        was, K.KEYCHAIN = K.KEYCHAIN, self.at
        try:
            yield self
        finally:
            K.KEYCHAIN = was


class RealWindows:
    kept_by, real = "windows", True

    def __init__(self, name):
        pass

    def inside(self):
        return {}

    @contextlib.contextmanager
    def here(self):
        yield self


# ---------------------------------------------------------------------------
# a log
# ---------------------------------------------------------------------------
count = [0]
OWN = evidence_grade.stamp(evidence_grade.OPERATIONAL)
# What lies beside a log and not in it: games, and what an assistant said with its moves (20.17.1)
LINE = "a word said in a game"


def a_game(i, at, line=LINE):
    return {"id": f"tictactoe-{i}", "kind": "tictactoe", "state": "X........", "started": f"2027-01-01T0{i}:00:00+00:00", "at": at, "said": line, "lines": [{"at": at, "text": line, "as": "said"}]}


def as_file(*games):
    return json.dumps({"games": list(games)}, indent=1).encode("utf-8")


PLAY = as_file(a_game(1, "2027-01-01T01:30:00+00:00"), a_game(2, "2027-01-01T02:30:00+00:00"))


def in_clear(d, words=LINE):
    """The files of a folder in which somebody's words can be read."""
    return [p.relative_to(d).as_posix() for p in sorted(pathlib.Path(d).rglob("*")) if p.is_file() and words.encode("utf-8") in p.read_bytes()]


def play(d):
    """The games of a log, as a program sees them that was started a moment ago."""
    K._seen.clear()
    return [(g["id"], g["said"]) for g in json.loads(K.both_games(d))["games"]]


GAMES = [("tictactoe-1", LINE), ("tictactoe-2", LINE)]


def a_log(name="log", records=3):
    count[0] += 1
    d = tmp / f"{count[0]}-{name}"
    with quiet:
        ws = W.WelfareStore(str(d), actor="a suite")
        for i in range(records):
            ws.put({**OWN, "run_id": f"w_{i}", "kind": "welfare_record", "at": "2027-01-01T00:00:00+00:00", "said": f"word number {i}"})
    (d / K.GAMES).write_bytes(PLAY)
    return d, ws


def reads(d, **k):
    """Opened from nothing, as another program would, and read."""
    with quiet:
        ws = W.WelfareStore(str(d), actor="another", create=False, **k)
        return ws, [ws.get(f"w_{i}", reason="a suite")["said"] for i in range(3)]


SAID = ["word number 0", "word number 1", "word number 2"]


def files(d, but=()):
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(pathlib.Path(d).rglob("*")) if p.is_file() and p.name not in but}


def anywhere(d, key):
    """The files of a folder that have the key in them, however it is written."""
    forms = {key, key.hex().encode(), key.hex().upper().encode(), base64.b64encode(key), base64.urlsafe_b64encode(key)}
    return [p.name for p in sorted(pathlib.Path(d).rglob("*")) if p.is_file() and any(f in p.read_bytes() for f in forms)]


NOISE = (".lock", "access.jsonl", "unlock_attempts.jsonl")

# ---------------------------------------------------------------------------
# 1. the recovery key
# ---------------------------------------------------------------------------
codes = {K.new_recovery() for _ in range(200)}
check("no two recovery keys are the same", len(codes), 200)
check("  each is six groups of four", all(len(c) == 29 and [len(g) for g in c.split("-")] == [4] * 6 for c in codes))
check("  in letters that cannot be read two ways", set("".join(codes)) <= set(K.LETTERS) | {"-"} and not set("ILOU") & set(K.LETTERS))
code = "0K1M-ABCD-EFGH-JKMN-PQRS-TVWX"
for how, typed in {"small letters": code.lower(), "no dashes": code.replace("-", ""), "spaces": code.replace("-", " "), "an O for a nought, and an l for a one": "OKlM" + code[4:],
                   "with its file around it": f"Cupel's recovery key, made on 1 January 2027\n\n    {code}\n\nKeep it somewhere that is not this computer.", "a line end after it": code + "\r\n"}.items():
    check(f"a recovery key is read with {how}", K.tidy(typed), code.replace("-", ""))

# ---------------------------------------------------------------------------
# 2. there and back, with each thing a computer can keep a key with
# ---------------------------------------------------------------------------
KINDS = [Mac, Win] + ([RealMac] if K.on_mac() else []) + ([RealWindows] if K.on_windows() else [])
for Kind in KINDS:
    what = f"{Kind.__name__}: "
    mine = Kind("mine")
    with mine.here():
        check(what + "this computer can keep a key", getattr(K.keeper(), "kept_by", None), mine.kept_by)
        d, ws = a_log()
        key, before = ws.master, files(d, NOISE)
        check(what + "a log begins with its key in the folder", (K.kept_by(d), anywhere(d, key)), ("folder", ["master.key"]))
        code = K.new_recovery()
        check(what + "the key is given to the computer", K.lock(ws, code), {"kept_by": mine.kept_by})
        check(what + "  and there is nothing in the folder that has it", anywhere(d, key), [])
        check(what + "  two files are there in its place", sorted(p.name for p in d.iterdir() if p.name.startswith("master")), [K.FILE, K.RECOVERY])
        check(what + "  and nothing in the folder has the recovery key", [p.name for p in d.rglob("*") if p.is_file() and (code.encode() in p.read_bytes() or K.tidy(code).encode() in p.read_bytes())], [])
        if util.posix_modes():
            check(what + "  both are the owner's alone", {stat.S_IMODE((d / f).stat().st_mode) for f in (K.FILE, K.RECOVERY)}, {0o600})
        check(what + "  each says in plain words what it is", all("recovery key" in json.loads((d / f).read_text(encoding="utf-8"))["read_me"] for f in (K.FILE, K.RECOVERY)))
        check(what + "  and nothing else in it was changed but what says who keeps the key", {f for f, h in before.items() if files(d).get(f) != h}, {"master.key", "chain.jsonl", "key_state.json", K.GAMES})
        check(what + "the games beside it are locked with it: nothing that was said in one can be read in the folder", (in_clear(d), (d / K.GAMES).exists(), (d / K.LOCKED_GAMES).is_file()), ([], False, True))
        check(what + "  and they are all there", play(d), GAMES)
        if util.posix_modes():
            check(what + "  in a file that is the owner's alone", stat.S_IMODE((d / K.LOCKED_GAMES).stat().st_mode), 0o600)
        ws2, said = reads(d)
        check(what + "another program opens the log without being told anything", (said, ws2.master == key, ws2.key_provider), (SAID, True, "computer"))
        with quiet:
            ws2.put({**OWN, "run_id": "w_3", "kind": "welfare_record", "at": "2027-01-02T00:00:00+00:00", "said": "after"})
        v = ws2.verify()
        check(what + "  writes to it, and the whole of it is as it was written", (v["intact"], v["problems"]), (True, []))
        check(what + "  the program that had it open goes on", ws.get("w_3", reason="a suite")["said"], "after")
        st = ws2.key_state()
        check(what + "  the log says who keeps its key, and that it is the same key", (st["provider"]["name"], st["provider"]["backend_kind"], st["current_key_id"]), ("computer", mine.kept_by, key_id(key)))
        kept = [e for e in ws2._entries() if e.get("type") == "key_kept"]
        check(what + "  and when that was, in the log itself", ([e["provider"]["name"] for e in kept], kept[0]["key_id"]), (["computer"], key_id(key)))
        who = W.custody_statement(ws2)
        check(what + "an agent is told who can open it, as it is now", ("kept by the operator's own computer" in who["who_can_open_this_log"], who["key_on_disk"], who["key_kept_by_the_computer"]), (True, False, True))
        check(what + "  and does not hear that nobody knows", "unknown" in "".join(map(str, who.values())), False)
        check(what + "a second time is refused, and changes nothing", "keeps the key to this log already" in raised(lambda: K.lock(ws2, K.new_recovery()), ValueError))
        check(what + "a new key for it is refused while the computer keeps this one", "Put it back first" in raised(lambda: ws2.rekey_stage("a reason", ["somebody"]), ValueError))
        check(what + "a setting cannot make it a log with a clear key again", "sealed by another provider" in (os.environ.update(AISSAY_KEY_PROVIDER="disk") or raised(lambda: SecureStore(str(d), create=False), ValueError)))
        del os.environ["AISSAY_KEY_PROVIDER"]
        check(what + "  and made none", (d / "master.key").exists(), False)

        # the folder, copied to another computer
        theirs = tmp / f"{what[:-2]}-copied"
        shutil.copytree(d, theirs)
        state = files(theirs, NOISE)
        other = Kind("theirs") if not isinstance(mine, RealWindows) else Win("theirs")
        with other.here():
            said = raised(lambda: reads(theirs), K.NotHere)
            check(what + "a copy of the folder does not open on another computer", said.startswith("NotHere: This log is locked, and this computer does not have its key"))
            check(what + "  nothing in it was changed, and no key was made", (files(theirs, NOISE), (theirs / "master.key").exists()), (state, False))
            check(what + "  nor do the games in it, and they are not taken for no games", raised(lambda: play(theirs), K.NotHere)[:8], "NotHere:")
            check(what + "  that somebody tried is written down", json.loads((theirs / "unlock_attempts.jsonl").read_text(encoding="utf-8").splitlines()[-1])["unlocked"], False)
            check(what + "the wrong recovery key does not open it", raised(lambda: K.recover(theirs, K.new_recovery()), ValueError), "ValueError: That is not the recovery key of this log. Nothing was changed")
            check(what + "  and nothing was changed", files(theirs, NOISE), state)
            check(what + "the right one does, and that computer keeps the key from then on", K.recover(theirs, code.lower().replace("-", " ")), {"kept_by": other.kept_by})
            ws3, said = reads(theirs)
            check(what + "  it opens there without it after that", (said, ws3.master == key, ws3.verify()["intact"], anywhere(theirs, key)), (SAID, True, True, []))
            check(what + "  and so do the games", (play(theirs), in_clear(theirs)), (GAMES, []))
            check(what + "  the recovery key is the same one still", (shutil.copytree(theirs, tmp / f"{what[:-2]}-again") and True, K._with_code(K._read(theirs / K.RECOVERY, K.RECOVERY_KIND), code) == key), (True, True))
        check(what + "  and here it opens as before", reads(d)[1], SAID)
        for strange in ("linux", "win32" if mine.kept_by == "keychain" else "darwin"):
            was, K._platform = K._platform, lambda s=strange: s
            check(what + f"on {strange} it says that the key is not there", raised(lambda: reads(d), K.NotHere)[:8], "NotHere:")
            K._platform = was

        # the key that opens it is another log's
        e, es = a_log()
        K.lock(es, K.new_recovery())
        swapped = tmp / f"{what[:-2]}-swapped"
        shutil.copytree(d, swapped)
        shutil.copyfile(e / K.FILE, swapped / K.FILE)
        check(what + "another log's key file, put in its place, does not open it", "this key does not open this store" in raised(lambda: reads(swapped), ValueError))
        doc = json.loads((e / K.FILE).read_text(encoding="utf-8"))
        (swapped / K.FILE).write_text(json.dumps({**json.loads((d / K.FILE).read_text(encoding="utf-8")), "ciphertext": doc["ciphertext"]}), encoding="utf-8")
        check(what + "  nor what is in it, under this one's name", raised(lambda: reads(swapped), K.NotHere)[:8], "NotHere:")

        # and back
        inside = len(mine.inside())
        check(what + "the key goes back in the folder", K.unlock(ws2), {"kept_by": "folder"})
        check(what + "  it is the same key, in the same words", hashlib.sha256((d / "master.key").read_bytes()).hexdigest(), before["master.key"])
        check(what + "  the two files are gone", [f for f in (K.FILE, K.RECOVERY) if (d / f).exists()], [])
        check(what + "  the games are the plain file they were, to the letter", ((d / K.GAMES).read_bytes() == PLAY, (d / K.LOCKED_GAMES).exists(), play(d)), (True, False, GAMES))
        if mine.kept_by == "keychain":
            check(what + "  and the Keychain has it no more", len(mine.inside()), inside - 1)
        check(what + "  it opens, and says so", (reads(d)[1], reads(d)[0].key_state()["provider"]["name"], [x["provider"]["name"] for x in reads(d)[0]._entries() if x.get("type") == "key_kept"]), (SAID, "disk", ["computer", "disk"]))
        check(what + "  a second time is refused", "in the folder already" in raised(lambda: K.unlock(ws2), ValueError))
        check(what + "  and it can be given to the computer again", (K.lock(ws2, K.new_recovery()), reads(d)[1]), ({"kept_by": mine.kept_by}, SAID))

# the secret was never on a command line
m = Mac("argv")
with m.here():
    d, ws = a_log()
    K.lock(ws, K.new_recovery())
    reads(d)
    words = json.dumps(m.asked())
    check("what was put in the Keychain was never a word on a command line", [v for v in m.inside().values() if v in words], [])
    check("  nor was the key of the log", any(f in words for f in (ws.master.hex(), base64.b64encode(ws.master).decode(), base64.urlsafe_b64encode(ws.master).decode())), False)
    check("  and the key of the log is not what the Keychain has", ws.master.hex() in json.dumps(m.inside()), False)

# ---------------------------------------------------------------------------
# 3. a computer that does not do it
# ---------------------------------------------------------------------------
for Kind in (Mac, Win):
    what = f"{Kind.__name__}: "
    for mood in ("locked", "no", "full", "forgetful"):
        c = Kind(f"mood-{mood}")
        with c.here():
            d, ws = a_log()
            was = files(d, NOISE)
            c.mood(mood)
            said = raised(lambda: K.lock(ws, K.new_recovery()), ValueError)
            check(what + f"when the computer does not take the key ({mood}), it says so and nothing was changed", (said.startswith("HeldBack:") and "nothing was changed" in said, files(d, NOISE)), (True, was))
            c.mood()
            check(what + "  the log opens as it did", reads(d)[1], SAID)
            K.lock(ws, K.new_recovery())
            if mood in ("locked", "no") and Kind is Mac:
                c.mood(mood)
                said = raised(lambda: reads(d), K.HeldBack)
                check(what + f"when the computer has the key and does not hand it over ({mood}), that is what it says", ("did not hand over its key" in said, "another computer" in said), (True, False))
                c.mood()
                check(what + "  and it opens when it does", reads(d)[1], SAID)
# a disk that does not keep what it was given: what is read back decides, and not what was written
for Kind in (Mac, Win):
    for name in (K.FILE, K.RECOVERY, K.LOCKED_GAMES):
        c = Kind(f"disk-{name}")
        with c.here():
            d, ws = a_log()
            was, real = files(d, NOISE), util.write_whole

            def wrong(path, data, private=True):
                if pathlib.Path(path).name == name == K.LOCKED_GAMES:
                    data = data[:-1] + bytes([data[-1] ^ 1])
                elif pathlib.Path(path).name == name:
                    doc = json.loads(data)
                    raw = bytearray(base64.b64decode(doc["ciphertext"]))
                    raw[-1] ^= 1
                    data = json.dumps({**doc, "ciphertext": base64.b64encode(bytes(raw)).decode()})
                return real(path, data, private)
            util.write_whole = wrong
            said = raised(lambda: K.lock(ws, K.new_recovery()), (ValueError, OSError))
            util.write_whole = real
            check(f"{Kind.__name__}: one bit of {name} is wrong on the disk: it is not trusted with the log, and the folder is as it was", (bool(said), files(d, NOISE), reads(d)[1], len(c.inside()), play(d)), (True, was, SAID, 0, GAMES))
# and the names it is bound to are part of what is locked
c = Mac("bound")
with c.here():
    d, ws = a_log()
    code = K.new_recovery()
    K.lock(ws, code)
    for field in ("key_id", "store_id"):
        x = tmp / f"bound-{field}"
        shutil.copytree(d, x)
        doc = json.loads((x / K.RECOVERY).read_text(encoding="utf-8"))
        (x / K.RECOVERY).write_text(json.dumps({**doc, field: "0" * len(doc[field])}), encoding="utf-8")
        check(f"the recovery key does not open what says another {field}", "not the recovery key" in raised(lambda: K.recover(x, code), ValueError))
slow = Mac("slow")
with slow.here():
    d, ws = a_log()
    K.lock(ws, K.new_recovery())
    slow.mood("hang")
    K.WAIT = 1
    check("a question on the screen that nobody answers does not hold it for ever", "none came" in raised(lambda: reads(d), K.HeldBack))
was, K._platform = K._platform, lambda: "linux"
d, ws = a_log()
state = files(d, NOISE)
check("a computer with no such place says so, and the key stays where it is", ("no place for a key" in raised(lambda: K.lock(ws, K.new_recovery()), ValueError), files(d, NOISE)), (True, state))
K._platform = was

# ---------------------------------------------------------------------------
# 4. stopped in the middle
# ---------------------------------------------------------------------------


class Stop(BaseException):
    pass


def stopping_at(k, names, fn):
    """Run fn with the k-th call of any of these stopped, before it is done. True when it was."""
    seen, real = [0], {(o, a): getattr(o, a) for o, a in names}

    def wrap(f):
        def g(*a, **kw):
            seen[0] += 1
            if seen[0] == k:
                raise Stop
            return f(*a, **kw)
        return g
    for (o, a), f in real.items():
        setattr(o, a, wrap(f))
    try:
        fn()
        return False
    except Stop:
        return True
    finally:
        for (o, a), f in real.items():
            setattr(o, a, f)


STEPS = [(util, "write_whole"), (K, "_take_away"), (K, "key_of"), (K.Keychain, "seal"), (K.Keychain, "forget"), (K, "_say")]
c = Mac("stops")
with c.here():
    for what, start in (("giving the key to the computer", False), ("putting it back", True)):
        k = 1
        while True:
            d, ws = a_log()
            if start:
                K.lock(ws, K.new_recovery())
            key = ws.master
            stopped = stopping_at(k, STEPS, lambda: (K.unlock if start else lambda s: K.lock(s, K.new_recovery()))(ws))
            check(f"stopped at step {k} of {what}: the log opens", reads(d)[1], SAID)
            check("  and every game is there, and nothing said in one can be read where the computer keeps the key", (play(d), in_clear(d) if K.kept_by(d) != "folder" else []), (GAMES, []))
            fresh = reads(d)[0]
            by = K.kept_by(d)
            check(f"  and can be given to the computer, or taken back, after that", (K.unlock(fresh) if by == "keychain" else K.lock(fresh, K.new_recovery()))["kept_by"] in ("folder", "keychain"))
            check("  and opens", (reads(d)[1], reads(d)[0].master == key, reads(d)[0].verify()["intact"]), (SAID, True, True))
            check("  with its games, where its key is", (play(d), [f for f in (K.GAMES, K.LOCKED_GAMES) if (d / f).exists()]), (GAMES, [K.GAMES if K.kept_by(d) == "folder" else K.LOCKED_GAMES]))
            if not stopped:
                break
            k += 1
        check(f"every step of {what} was stopped at once", k > 5)

# the same, by a program that is killed: nothing is tidied up
killed = r'''
import os, sys
sys.path.insert(0, sys.argv[1])
import computer_key as K, util, welfare as W
K.SECURITY, K._platform = (sys.executable, sys.argv[3]), lambda: "darwin"
k, seen = int(sys.argv[4]), [0]
def wrap(f):
    def g(*a, **kw):
        seen[0] += 1
        if seen[0] == k: os._exit(9)
        return f(*a, **kw)
    return g
ws = W.WelfareStore(sys.argv[2], create=False)
for o, a in ((util, "write_whole"), (K, "_take_away"), (K, "key_of"), (K, "_say")): setattr(o, a, wrap(getattr(o, a)))
(K.unlock if sys.argv[5] == "back" else lambda s: K.lock(s, K.new_recovery()))(ws)
'''
with c.here():
    for way in ("there", "back"):
        for k in range(1, 20):
            d, ws = a_log()
            if way == "back":
                K.lock(ws, K.new_recovery())
            r = subprocess.run([sys.executable, "-c", killed, str(pathlib.Path(K.__file__).parent), str(d), str(c.program), str(k), way], capture_output=True, text=True)
            check(f"killed at step {k} on the way {way}: the log opens", (r.returncode in (0, 9) or r.stderr[-300:], reads(d)[1]), (True, SAID))
            check("  with every game, and nothing said in one to be read where the computer keeps the key", (play(d), in_clear(d) if K.kept_by(d) != "folder" else []), (GAMES, []))
            fresh = reads(d)[0]
            (K.unlock if K.kept_by(d) == "keychain" else lambda s: K.lock(s, K.new_recovery()))(fresh)
            check("  and goes on from there", (reads(d)[1], reads(d)[0].verify()["intact"]), (SAID, True))
            if r.returncode == 0:
                break
        check(f"and it was killed at every step on the way {way}", r.returncode, 0)

# ---------------------------------------------------------------------------
# 5. what else is in a folder
# ---------------------------------------------------------------------------
c = Mac("folder")
with c.here():
    d, ws = a_log()
    (d / "master.key.old copy").write_bytes((d / "master.key").read_bytes())
    state = files(d, NOISE)
    check("a second copy of the key in the folder is named, and nothing is moved", ("master.key.old copy" in raised(lambda: K.lock(ws, K.new_recovery()), ValueError), files(d, NOISE)), (True, state))
    (d / "master.key.old copy").unlink()
    import custody
    with quiet:
        custody.split_master_key(str(d), shares=3, threshold=2)
    check("  so are the shares it was split into", "shares" in raised(lambda: K.lock(ws, K.new_recovery()), ValueError))
    shutil.rmtree(d / "shares")
    K.lock(ws, K.new_recovery())
    check("there is no file to split when the computer keeps the key, and it says what to do", "--unlock" in raised(lambda: custody.split_master_key(str(d)), FileNotFoundError))
    s = custody.custody_statement(str(d))
    check("  and what it says of the key is so", (s["master_key_on_disk"], s["master_key_kept_by_the_computer"], "the computer this store is on keeps its key" in s["honest_summary"]), (False, True, True))
    check("a folder with any kind of key is a log", [util.has_key(d), util.has_key(a_log()[0]), util.has_key(tmp)], [True, True, False])
    for text, why in (("", "empty"), ("{}", "nothing in it"), ("not json", "no JSON"), (json.dumps({**json.loads((d / K.FILE).read_text(encoding="utf-8")), "store_id": "-x; rm"}), "a name that is no name"),
                      (json.dumps({**json.loads((d / K.FILE).read_text(encoding="utf-8")), "schema_version": 2}), "a later version's"), (json.dumps({**json.loads((d / K.FILE).read_text(encoding="utf-8")), "kept_by": "somebody"}), "kept by somebody")):
        bad = tmp / f"bad-{abs(hash(why))}"
        shutil.copytree(d, bad)
        (bad / K.FILE).write_text(text, encoding="utf-8")
        check(f"a key file with {why}: refused, and no key is made over the records", (bool(raised(lambda: reads(bad), ValueError)), (bad / "master.key").exists()), (True, False))
    # a version from before this, and an empty log: it makes a key where it finds none, and that opens nothing
    d0, empty = a_log(records=0)
    right = empty.master
    K.lock(empty, K.new_recovery())
    (d0 / "master.key").write_bytes(base64.urlsafe_b64encode(os.urandom(32)))
    with quiet:
        again = W.WelfareStore(str(d0), create=False)
    check("a key that an older version made beside a log that has one is not taken for the log's own", (again.master == right, K.kept_by(d0)), (True, "keychain"))
    K.unlock(again)
    check("  and the log's own is put back over it", (base64.urlsafe_b64decode((d0 / "master.key").read_bytes()) == right, K.kept_by(d0)), (True, "folder"))

    # 20.17.0 gave the key to the computer and left the games lying in the clear. Whatever opens such a log next puts that right
    d, ws = a_log()
    K.lock(ws, K.new_recovery())
    (d / K.LOCKED_GAMES).unlink()
    (d / K.GAMES).write_bytes(PLAY)
    check("a log that 20.17.0 locked has its games in the clear", (in_clear(d), play(d)), ([K.GAMES], GAMES))
    check("  the next program that opens it locks them", (reads(d)[1], in_clear(d), play(d), (d / K.GAMES).exists()), (SAID, [], GAMES, False))
    # and a 20.17.0 that is started on it again sees no games, and begins a plain file of its own
    (d / K.GAMES).write_bytes(as_file(a_game(1, "2027-01-01T09:00:00+00:00", "later"), a_game(3, "2027-01-01T03:30:00+00:00")))
    check("what an older Cupel wrote beside locked games is not lost for it, nor are they: of a game that is in both, the later", play(d), [("tictactoe-1", "later"), *GAMES[1:], ("tictactoe-3", LINE)])
    check("  and it is locked with them", (reads(d)[1], in_clear(d), in_clear(d, "later"), len(play(d))), (SAID, [], [], 3))
    asked = len(c.asked())
    for _ in range(5):
        K.both_games(d)
    check("looking at the games again does not ask the computer again", len(c.asked()), asked)
    K.keep_games(d, as_file(a_game(4, "2027-01-01T04:30:00+00:00")))
    check("a move made now is written where the key is", (play(d), in_clear(d)), ([("tictactoe-4", LINE)], []))
    b = bytearray((d / K.LOCKED_GAMES).read_bytes())
    b[-1] ^= 1
    (d / K.LOCKED_GAMES).write_bytes(bytes(b))
    check("one bit of them is wrong: that is said, and never taken for no games", "do not open with the key" in raised(lambda: play(d), K.Kept))
    check("  and the log itself opens all the same", reads(d)[1], SAID)
    d, ws = a_log()
    (d / K.GAMES).write_bytes(b"{ not as it was written: " + LINE.encode())
    K.lock(ws, K.new_recovery())
    check("games that cannot be read as games are locked as they are", (in_clear(d), LINE.encode() in K.both_games(d)), ([], True))
    K.unlock(reads(d)[0])
    check("  and come back as they were", (d / K.GAMES).read_bytes(), b"{ not as it was written: " + LINE.encode())
    d, ws = a_log()
    (d / K.GAMES).unlink()
    K.lock(ws, K.new_recovery())
    check("no games: none are made", ([f for f in (K.GAMES, K.LOCKED_GAMES) if (d / f).exists()], K.both_games(d)), ([], b""))

    with quiet:
        ev = SecureStore(str(tmp / "evidence"), actor="a suite")
    ev.put({**OWN, "run_id": "r1", "finding": "x"})
    try:
        import audit_kit
        r = audit_kit.check_isolation(tmp / "evidence", d, pathlib.Path(K.__file__).parent)["isolation_keys"]
        check("the audit compares the two keys by what each store declares, when one is not in its folder", (r["ok"], "fingerprint" in r["detail"]), (True, True))
        K.lock(ev, K.new_recovery())
        same = tmp / "same"
        shutil.copytree(tmp / "evidence", same)
        check("  and sees when they are one", audit_kit.check_isolation(tmp / "evidence", same, pathlib.Path(K.__file__).parent)["isolation_keys"]["ok"], False)
    except ImportError:                                      # Cupel's own folder has no audit
        pass

# ---------------------------------------------------------------------------
# 6. by hand
# ---------------------------------------------------------------------------
c = Mac("hand")


def typed(words, *lines):
    """The command, with what a person types at it. (code, what it printed)"""
    given, out = list(lines), io.StringIO()

    def ask(q=""):
        out.write(q)
        if not given:
            raise EOFError
        g = given.pop(0)
        return g(out.getvalue()) if callable(g) else g
    K.input = ask
    try:
        with contextlib.redirect_stdout(out):
            r = K.main([str(w) for w in words])
    finally:
        del K.input
    return r, out.getvalue()


import re                                                      # noqa: E402
with c.here():
    d, ws = a_log()
    check("by hand: it says who keeps the key", typed([d]), (0, "The key to this log is in the folder, in the file master.key.\n"))
    r, out = typed([d, "--lock"], "nope")
    check("  the wrong last four: nothing was changed", (r, "Nothing was changed" in out, K.kept_by(d)), (1, True, "folder"))
    check("  nobody there to answer: nothing was changed", (typed([d, "--lock"])[0], K.kept_by(d)), (1, "folder"))
    shown = []
    r, out = typed([d, "--lock"], lambda so_far: shown.append(re.search(r"([0-9A-Z]{4}-){5}[0-9A-Z]{4}", so_far).group(0)) or shown[0][-4:].lower())
    check("  the right ones: moved", (r, "in this Mac's Keychain, under the name AiSSAY" in out, K.kept_by(d), reads(d)[1]), (0, True, "keychain", SAID))
    check("  again: it says that it is there already", (typed([d, "--lock"])[0], "already" in typed([d, "--lock"])[1]), (1, True))
    other = Mac("hand-other")
    copy = tmp / "hand-copy"
    shutil.copytree(d, copy)
with other.here():
    asked = []
    for argv in (["--pending"], ["--trends"], ["--answer", "welf_x", "--disposition", "adopted", "--action", "what was done about it, in enough characters"]):
        sys.argv, was = ["welfare.py", *argv, "--store", str(copy)], sys.argv
        try:
            with quiet:
                W._main()
            asked.append("it opened")
        except SystemExit as e:
            asked.append(str(e.code))
        finally:
            sys.argv = was
    check("  on another computer, each of welfare.py's commands says in one sentence that the key is not there, and what opens the log", asked, [K.NOT_HERE] * 3)
    check("  on another computer, the recovery key opens it", (typed([copy, "--recover"], "ABCD")[0], typed([copy, "--recover"], shown[0])[0], reads(copy)[1]), (1, 0, SAID))
with c.here():
    check("  and back", (typed([d, "--unlock"])[0], K.kept_by(d)), (0, "folder"))
check("by hand: a folder that is not there is not made", (typed([tmp / "nowhere"])[0], (tmp / "nowhere").exists()), (1, False))
check("  and a word it does not know gets what it can do", typed([tmp, "--look"])[0], 2)
was, K._platform = K._platform, lambda: "linux"
with other.here():
    pass
check("where there is no place for a key, the recovery key puts it back in the folder",
      (lambda x: (shutil.rmtree(x, ignore_errors=True), shutil.copytree(copy, x), K.recover(x, shown[0]), reads(x)[1])[2:])(tmp / "to-linux"), ({"kept_by": "folder"}, SAID))
K._platform = was

if K.on_mac():                                                 # a real one that is locked, with nobody to ask: what the Mac itself answers
    real = RealMac("locked")
    with real.here():
        d, ws = a_log()
        K.lock(ws, K.new_recovery())
        check("the Mac's own: two things in its Keychain have two names", len(real.inside()), 1)
        if os.environ.get("GITHUB_ACTIONS"):                   # on a person's own Mac this would put a question on their screen
            real.lock()
            was, K.WAIT = K.WAIT, 20
            said = raised(lambda: reads(d), K.HeldBack)
            check("the Mac's own, locked: it says that the key was not handed over", said.startswith("HeldBack:"), True)
            print("  a locked Keychain on this Mac says:", said[:260])
            K.WAIT = was
            real.unlock()
            check("  and unlocked it opens", reads(d)[1], SAID)
    for p in tmp.glob("*.keychain-db"):
        subprocess.run([*K.SECURITY, "delete-keychain", str(p)], capture_output=True)

shutil.rmtree(tmp, ignore_errors=True)
on = ", with this Mac's own Keychain" if K.on_mac() else ", with Windows' own" if K.on_windows() else ""
if n < 336:                                                    # a suite that stops early must not look like one that passed
    fails.append(f"only {n} checks ran")
    print(f"  FAIL {fails[-1]}: this suite has at least 336")
print("FAIL: %d" % len(fails) if fails else f"ALL COMPUTER-KEY TESTS PASS ({n} checks{on})")
sys.exit(1 if fails else 0)
