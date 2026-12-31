# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""test_interrupted.py — a write that a computer did not finish costs that
write, and nothing before it or after it (D245).

A log here is a file that is added to, a line at a time. A laptop's battery
runs out, a process is killed, a disk is full, and the last line is the
beginning of a line. Until 20.13.0 the store read past such a line and then
wrote the next one straight after it: that entry was in no list, and after
one more nothing in the store could be read, by anybody, with every record
in it unharmed.

So the suite is the fault, at every place it can happen. It cuts a line after
each of its bytes and goes on as a person would: opens the log, writes,
opens it again. What is asked each time is the same. Every whole entry that
was there is there, every one written since is there, the store says it is
intact, and it says that a write was interrupted.

    python3 test_interrupted.py
"""
import base64
import contextlib
import hashlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401

FLOOR = 90                        # five more where a file's permissions mean something, and one where a program can be run
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


TMP = pathlib.Path(tempfile.mkdtemp())
os.environ["AISSAY_WELFARE_STORE"] = str(TMP / "w")
import chain as C                                              # noqa: E402
import evidence_grade as EG                                    # noqa: E402
import redact                                                  # noqa: E402
import store as S                                              # noqa: E402
import util                                                    # noqa: E402
import welfare as W                                            # noqa: E402


def rec(name, **more):
    return {**EG.stamp(EG.OPERATIONAL), "run_id": name, "task": "t", "kind": "x", **more}


def opened(path, actor="t"):
    with contextlib.redirect_stdout(io.StringIO()):
        return S.SecureStore(str(path), actor=actor)


def made(name, n=3):
    st = opened(TMP / name)
    for i in range(n):
        st.put(rec(f"r{i}"))
    return st


def listed(st):
    return [m["run_id"] for m in st.list()]


def as_it_was(d):
    """Every file of the store, so that it can be put back."""
    return {p: p.read_bytes() for p in d.rglob("*") if p.is_file()}


def put_back(d, files):
    for p in list(d.rglob("*")):
        if p.is_file() and p not in files:
            p.unlink()
    for p, data in files.items():
        p.write_bytes(data)


# === THE RECORD CHAIN, CUT AFTER EVERY BYTE OF A LINE =======================
st = made("chain")
D = TMP / "chain"
chain_file, before = D / "chain.jsonl", as_it_was(D)
whole = chain_file.read_bytes()
last = whole.splitlines(keepends=True)[-1]
start = len(whole) - len(last)
check("the last line is an entry", json.loads(last)["run_id"], "r2")
above = len(whole.splitlines()) - 1                            # how many entries stand before it

unread = [n for n in range(1, len(last)) if (lambda r: (len(r["entries"]), r["torn"], r["unreadable"]) != (
    (above, True, []) if n < len(last) - 1 else (above + 1, False, [])))(C.read_entries(whole[:start + n].decode()))]
check("cut after any byte, what stands before it is read", unread, [])

bad, kept_aside = [], []
cuts = sorted(set(range(1, len(last), 11)) | {1, 2, 3, len(last) - 3, len(last) - 2, len(last) - 1})
for n in cuts:
    put_back(D, before)
    chain_file.write_bytes(whole[:start + n])
    lost = n < len(last) - 1                                   # at its last byte only the line's end is missing, and the entry is whole
    want = ["r0", "r1"] + ([] if lost else ["r2"])
    a = opened(D)
    first = listed(a)
    a.put(rec("a0"))
    b = opened(D)
    b.put(rec("a1"))
    v = opened(D).verify()
    got = listed(opened(D))
    if first != want or got != want + ["a0", "a1"] or not v["intact"] or v["records_verified"] != len(got) \
            or len(v["interrupted_writes"]) != int(lost) or v["joined_lines"]:
        bad.append((n, first, got, v["problems"][:1], v["interrupted_writes"]))
    aside = D / "chain.torn.jsonl"
    if lost:
        row = json.loads(aside.read_text(encoding="utf-8"))
        if base64.b64decode(row["base64"]) != last[:n] or row["sha256"] != hashlib.sha256(last[:n]).hexdigest() \
                or v["interrupted_writes"][0] != {"log": "chain", "entry": above, "bytes": n, "sha256": row["sha256"]}:
            kept_aside.append(n)
    elif aside.exists():
        kept_aside.append(n)
check(f"cut at any of {len(cuts)} places, nothing before it and nothing after it is lost, and the store says so", bad, [])
check("  and what was cut off is kept beside the log, whole, under its hash", kept_aside, [])

# a record whose entry was cut off can be written again, under its own name
put_back(D, before)
chain_file.write_bytes(whole[:start + 40])
a = opened(D)
a.put(rec("r2", note="again"))
check("the record whose entry was cut off can be written again",
      (listed(opened(D)), opened(D).get("r2", reason="t").get("note")), (["r0", "r1", "r2"], "again"))

# === WHAT A POWER CUT LEAVES THAT A KILLED PROCESS DOES NOT ==================
for what, tail in (("nothing but zeros where the line should be", b"\0" * len(last)),
                   ("zeros after the beginning of the line", last[:50] + b"\0" * 200),
                   ("a line that ends as a line does and is none", last[:50] + b"\0" * 40 + b"\n"),
                   ("the bytes of something else", bytes(range(128, 256)) * 3)):
    put_back(D, before)
    chain_file.write_bytes(whole[:start] + tail)
    a = opened(D)
    seen = listed(a)
    a.put(rec("a0"))
    opened(D).put(rec("a1"))
    v = opened(D).verify()
    check(f"after {what}, the log goes on", (seen, listed(opened(D)), v["intact"], len(v["interrupted_writes"])),
          (["r0", "r1"], ["r0", "r1", "a0", "a1"], True, 1))

# === THE LOG OF WHO READ WHAT ===============================================
put_back(D, before)
access = D / "access.jsonl"
a_whole = access.read_bytes()
a_last = a_whole.splitlines(keepends=True)[-1]
bad = []
for n in sorted(set(range(1, len(a_last), 23)) | {1, len(a_last) - 2, len(a_last) - 1}):
    put_back(D, before)
    access.write_bytes(a_whole[:len(a_whole) - len(a_last) + n])
    a = opened(D)
    try:
        a.get("r0", reason="reading on")
        a.put(rec("a0"))
        v = opened(D).verify()
        rows = opened(D).access_log()
    except Exception as e:                                      # noqa: BLE001
        bad.append((n, type(e).__name__))
        continue
    if not v["intact"] or len(v["interrupted_writes"]) != int(n < len(a_last) - 1) \
            or not any(r["note"].startswith("reading on") for r in rows):
        bad.append((n, v["problems"][:1], v["interrupted_writes"]))
check("a line cut off in the access log stops nobody from reading or writing", bad, [])

put_back(D, before)
lines = a_whole.splitlines(keepends=True)
access.write_bytes(b"".join(lines[:1]) + b"\0\xff\0\xfe\n" + b"".join(lines[2:]))      # not even text
a = opened(D)
v = a.verify()
check("a line spoiled in the middle of it: the log is still read", a.get("r0", reason="x")["run_id"], "r0")
check("  and the check names the line, and the link that is missing",
      (v["intact"], any("line 2 of the access log" in p for p in v["problems"]), any("access entry" in p and "broken" in p for p in v["problems"])),
      (False, True, True))
out, n = a.export(TMP / "leaving")
check("  and nobody is kept from taking their records away by it: the log goes with them as it is", (n, (out / "access.jsonl").read_bytes().splitlines()[1]), (len(listed(a)), b"\0\xff\0\xfe"))

# === A LINE THAT IS JSON AND NO ENTRY =======================================
# `0` and `null` are JSON, and were taken for entries: the next thing that
# asked one for its hash stopped, and with it every read.
for what in ("0", "null", "[]", '"x"', '{"a": 1}', '{"entry_hash": "' + "0" * 64 + '"}'):
    for name in ("chain.jsonl", "access.jsonl"):
        for end in ("", "\n"):
            put_back(D, before)
            f = D / name
            f.write_bytes(f.read_bytes() + (what + end).encode())
            try:
                a = opened(D)
                first = a.get("r0", reason="x")["run_id"]
                a.put(rec("a0"))
                v = opened(D).verify()
                got = (first, listed(opened(D)), v["intact"], [w["log"] for w in v["interrupted_writes"]], (D / (name[:-6] + ".torn.jsonl")).exists())
            except Exception as x:                              # noqa: BLE001
                got = type(x).__name__
            if got != ("r0", ["r0", "r1", "r2", "a0"], True, [name[:-6]], True):
                bad.append((what, name, end, got))
check("one at the end of either log is set aside, kept and told of, and stops nothing", bad, [])
for what in (b"null\n", b'{"a": 1}\n'):
    put_back(D, before)
    rows = access.read_bytes().splitlines(keepends=True)
    access.write_bytes(b"".join(rows[:1]) + what + b"".join(rows[1:]))
    v = opened(D).verify()
    check(f"  {what.decode().strip()} in the middle of the log of reads is named, and passed over",
          (v["intact"], [p for p in v["problems"] if "line 2 of the access log" in p] != []), (False, True))
    rows = chain_file.read_bytes().splitlines(keepends=True)
    chain_file.write_bytes(b"".join(rows[:1]) + what + b"".join(rows[1:]))
    try:
        listed(opened(D))
        check("  and in the middle of the chain it is refused", False)
    except ValueError as x:
        check("  and in the middle of the chain it is refused, with the line named", "line 2 of chain.jsonl" in str(x))
# checked before anything else is written, the store says that its last line is one of these; checked again, that it was set aside
for name, says in (("chain.jsonl", "chain has a torn"), ("access.jsonl", "access log has a torn")):
    put_back(D, before)
    (D / name).write_bytes((D / name).read_bytes() + b'{"at": "2026-1')
    v = opened(D).verify()
    check(f"  a last line of {name} that was cut off is told of by the first check there is", (v["intact"], [p for p in v["problems"] if says in p] != []), (False, True))

# --- an entry behind a cut-off line, in the log of reads --------------------
put_back(D, before)
e = json.loads(access.read_bytes().splitlines()[-1])
e = {**{k: v for k, v in e.items() if k not in ("entry_hash", "actor_sig")}, "note": "after a crash", "prev_hash": e["entry_hash"]}
e["entry_hash"] = C._sha(C._canonical(e))
access.write_bytes(access.read_bytes() + b'{"at": "2026-12-31T0' + (json.dumps(e) + "\n").encode())
opened(D).get("r0", reason="going on")
v = opened(D).verify()
check("an entry behind a cut-off line in the log of reads is found, and the log goes on after it",
      (v["intact"], [r["note"][:13] for r in opened(D).access_log() if r["note"][:8] in ("after a ", "going on")]), (True, ["after a crash", "going on  att"]))

# --- a line longer than what is read at one time ----------------------------
put_back(D, before)
for _ in range(2):
    opened(D).get("r0", reason="why: " + "y" * 200_000)
v = opened(D).verify()
check("a very long line at the end of the log of reads is read to its beginning, and is no cut-off one",
      (v["intact"], v["interrupted_writes"], [len(r["note"]) for r in opened(D).access_log() if "why: " in r["note"]] != []), (True, [], True))

# === A STORE THAT THE FAULT HAS BEEN IN ALREADY =============================
def as_before_20_13(entry_of, torn):
    """What the store before 20.13.0 did: the next entry, straight after what
    was cut off, linked to the last whole one."""
    text = chain_file.read_bytes() + torn
    entries = C.read_entries(chain_file.read_text(encoding="utf-8"))["entries"]
    e = {**entry_of, "prev_hash": entries[-1]["entry_hash"]}
    e["entry_hash"] = C._sha(C._canonical(e))
    chain_file.write_bytes(text + json.dumps(e).encode() + b"\n")
    return e


put_back(D, before)
opened(D).put(rec("lost0"))
opened(D).put(rec("lost1"))
two = [json.loads(l) for l in chain_file.read_text(encoding="utf-8").splitlines()[-2:]]
bare = [{k: v for k, v in e.items() if k not in ("prev_hash", "entry_hash")} for e in two]
chain_file.write_bytes(whole)
as_before_20_13(bare[0], b'{"type": "record", "run_id": "half", "index": {"a": 1}, "at": "2026')
check("the entry that an older version wrote into a cut-off line is found again", listed(opened(D)), ["r0", "r1", "r2", "lost0"])
entry = json.dumps({"type": "hold", "run_id": "r0", "on": False, "at": "2026-12-31T00:00:00+00:00"})
as_before_20_13(bare[1], b"")
a = opened(D)
check("  and one after it", listed(a), ["r0", "r1", "r2", "lost0", "lost1"])
v = a.verify()
check("  the store is intact, and says that it took a line apart", (v["intact"], v["joined_lines"]), (True, 1))
check("  every record in it opens", [a.get(r, reason="t")["run_id"] for r in listed(a)], listed(a))
a.put(rec("a0"))
check("  and it goes on", (listed(opened(D)), opened(D).verify()["intact"]), (["r0", "r1", "r2", "lost0", "lost1", "a0"], True))
out, n = a.export(str(TMP / "out"))
exported = [json.loads(l) for l in (out / "chain.jsonl").read_text(encoding="utf-8").splitlines()]
problems = []
C.verify_chain(exported, "chain", problems)
check("  what it exports is whole lines, and they verify", (len(exported), problems), (above + 4, []))

# the newest line is the joined one: what follows must not take it for a torn one
chain_file.write_bytes(whole)
as_before_20_13(bare[0], b'{"type": "rec')
a = opened(D)
a.put(rec("a0"))
check("an entry found behind a cut-off line is not set aside by the next write",
      (listed(opened(D)), (D / "chain.torn.jsonl").exists()), (["r0", "r1", "r2", "lost0", "a0"], False))

# twice in a row, and with another object inside the entry
chain_file.write_bytes(whole)
as_before_20_13(bare[0], b'{"type": {"type": {')
as_before_20_13(bare[1], b'{')
check("it can have happened twice", listed(opened(D)), ["r0", "r1", "r2", "lost0", "lost1"])

# nothing is taken that is not an entry
chain_file.write_bytes(whole)
e = as_before_20_13(bare[0], b'{"type": "rec')
good = chain_file.read_bytes()
for what, data in (("changed by one letter", good.replace(b'"run_id": "lost0"', b'"run_id": "lost9"')),
                   ("linked to another entry", whole + b'{"type": "rec' + json.dumps({**e, "prev_hash": "0" * 64}).encode() + b"\n"),
                   ("with something after it", good.rstrip(b"\n") + b" and more\n")):
    chain_file.write_bytes(data)
    check(f"an entry behind a cut-off line, {what}, is not taken", listed(opened(D)), ["r0", "r1", "r2"])
    chain_file.write_bytes(data + whole.splitlines(keepends=True)[-1])
    try:
        listed(opened(D))
        check("  and a chain that goes on after it is refused", False)
    except ValueError as x:
        check("  and a chain that goes on after it is refused, with the line named", f"line {above + 2} of chain.jsonl" in str(x))
linked = {k: v for k, v in bare[0].items()}
linked["prev_hash"] = "f" * 64
linked["entry_hash"] = C._sha(C._canonical(linked))
check("an entry is taken for what it hashes to, and with a link given, for that too",
      (C.after_torn('{"a' + json.dumps(linked)) is not None, C.after_torn('{"a' + json.dumps(linked), "0" * 64)), (True, None))
first_line = whole.decode("utf-8").splitlines(keepends=True)[0]
astray = C.read_entries(first_line + '{"cut' + json.dumps(linked) + "\n")
check("  so one that names another line than the one before it is not taken when a log is read", (len(astray["entries"]), astray["joined"], astray["torn"]), (1, 0, True))
signed = {**linked, "actor_sig": "a signature is of the hash, so it is not in it"}
check("  and one that is signed is found, signature and all", C.after_torn('{"a' + json.dumps(signed)), signed)
check("  and a very long line of nothing is read quickly", C.after_torn("{" * 200000), None)

# === TWO AT ONCE, AFTER A CRASH ==============================================
put_back(D, before)
chain_file.write_bytes(whole[:-30])
access.write_bytes(a_whole[:-30])
pair, went_wrong = [opened(D, actor=f"p{i}") for i in range(2)], []


def writes(which):
    try:
        for i in range(8):
            pair[which].put(rec(f"p{which}_{i}"))
            pair[which].get("r0", reason=f"p{which}")
    except Exception as x:                                      # noqa: BLE001
        went_wrong.append(f"{type(x).__name__}: {x}")


threads = [threading.Thread(target=writes, args=(i,)) for i in range(2)]
[t.start() for t in threads]
[t.join() for t in threads]
v = opened(D).verify()
check("two that write at once after a crash lose nothing", (went_wrong, len(listed(opened(D))), v["intact"], len(v["interrupted_writes"])), ([], 18, True, 2))

# === A DISK THAT IS FULL =====================================================
put_back(D, before)
a = opened(D)
hold = util.on_disk
calls = []


def full_once(f):
    calls.append(1)
    if len(calls) == 3:                                         # the blob, the keys, and then the chain's own line
        f.flush()
        os.truncate(chain_file, chain_file.stat().st_size - 25)
        raise OSError(28, "No space left on device")
    hold(f)


S.util.on_disk = full_once
try:
    a.put(rec("full"))
    check("a full disk is said, not swallowed", False)
except OSError as x:
    check("a full disk is said, not swallowed", x.errno, 28)
finally:
    S.util.on_disk = hold
a.put(rec("a0"))
check("  and once there is room the same program goes on", (listed(a), listed(opened(D)), opened(D).verify()["intact"]),
      (["r0", "r1", "r2", "a0"], ["r0", "r1", "r2", "a0"], True))

# === THE PERSON AND THE ONE THEY WRITE TO ====================================
ws = W.WelfareStore(str(TMP / "w"))
W.leave_note(ws, "the first thing I wanted to say")
f = pathlib.Path(TMP / "w") / "chain.jsonl"
f.write_bytes(f.read_bytes() + b'{"type": "record", "run_id": "note_')
W.leave_note(W.WelfareStore(str(TMP / "w")), "and what I said after the lights went out")
W.leave_note(W.WelfareStore(str(TMP / "w")), "and after that")
again = W.WelfareStore(str(TMP / "w"))
texts = [again.get(m["run_id"], reason="t").get("note") for m in again.list() if str(m["run_id"]).startswith("note_")]
check("in a welfare log, every note is there after a crash", texts,
      ["the first thing I wanted to say", "and what I said after the lights went out", "and after that"])

# === THE OTHER LOGS, AND THE ONE WAY TO ADD A LINE ===========================
log = TMP / "some.jsonl"
util.add_line(log, json.dumps({"n": 1}))
log.write_bytes(log.read_bytes() + b'{"n": 2, "cut')
util.add_line(log, json.dumps({"n": 3}))
util.add_line(log, '{"n": 4}\n')
check("a line added after a cut-off one is a line of its own", log.read_bytes(), b'{"n": 1}\n{"n": 2, "cut\n{"n": 3}\n{"n": 4}\n')
check("  and the reader says which line is not one", util.json_lines(log), ([{"n": 1}, {"n": 3}, {"n": 4}], [2]))
check("  no file is no entries", util.json_lines(TMP / "none.jsonl"), ([], []))
if util.posix_modes():
    check("  a new log is its owner's alone", oct(log.stat().st_mode & 0o777), "0o600")
    util.add_line(TMP / "shown.jsonl", "{}", private=False)
    check("  unless it is meant to be shown", (TMP / "shown.jsonl").stat().st_mode & 0o600, 0o600)

prev, rows = "", []
for i in range(5):
    rows.append(json.dumps({"n": i, "prev": prev}, sort_keys=True))
    prev = hashlib.sha256(rows[-1].encode()).hexdigest()
check("a log whose lines name each other verifies", C.verify_lines("\n".join(rows)), {"intact": True, "entries": 5, "cut_off": []})
check("  one taken out is missed: the first, or any in the middle",
      [C.verify_lines("\n".join(rows[:i] + rows[i + 1:]))["intact"] for i in range(5)], [False, False, False, False, True])
check("  one changed is missed", C.verify_lines("\n".join(rows[:2] + [rows[2].replace('"n": 2', '"n": 7')] + rows[3:]))["intact"], False)
twin = [rows[0], rows[1], json.dumps({"n": "twin", "prev": json.loads(rows[1])["prev"]}, sort_keys=True)]
check("  two written in the same moment name the same one, and that is no removal", C.verify_lines("\n".join(twin))["intact"])
check("  one that says it is the first, further on, is a break: with it, whatever stood before could be another's",
      [C.verify_lines("\n".join(rows[:i] + [json.dumps({"n": "x", "prev": ""})]))["intact"] for i in (1, 2, 4)], [True, False, False])
cut = [rows[0], rows[1], rows[2][:9]]
cut.append(json.dumps({"n": "after", "prev": hashlib.sha256(cut[-1].encode()).hexdigest()}))
check("  a line cut off as it was written is counted, and is no break", C.verify_lines("\n".join(cut)), {"intact": True, "entries": 4, "cut_off": [3]})

# who tried to open a store with a passphrase on it
os.environ["AISSAY_KEY_PROVIDER"], os.environ["AISSAY_PASSPHRASE"] = "passphrase", "not a secret: a test"
try:
    P = TMP / "locked"
    opened(P).put(rec("r0"))
    for _ in range(3):
        opened(P)
    tries = P / "unlock_attempts.jsonl"
    v = opened(P).verify()
    check("the log of who opened the store is checked with the store", (v["intact"], v["unlock_log"]["entries"] >= 4), (True, True))
    tries.write_bytes(tries.read_bytes() + b'{"at": "2026-12-31T00:00')
    opened(P)
    v = opened(P).verify()
    check("  a line cut off in it is no fault", (v["intact"], len(v["unlock_log"]["cut_off"])), (True, 1))
    kept = tries.read_bytes().splitlines(keepends=True)
    tries.write_bytes(b"".join(kept[1:]))
    v = opened(P).verify()
    check("  its first line taken out is", (v["intact"], any("who tried to open" in p for p in v["problems"])), (False, True))
finally:
    del os.environ["AISSAY_KEY_PROVIDER"], os.environ["AISSAY_PASSPHRASE"]

# === A FILE PUT IN PLACE WHOLE, OR NOT AT ALL =================================
order = []
real_sync, real_move = os.fsync, os.replace
os.fsync = lambda fd: (order.append("on the disk"), real_sync(fd))[1]
os.replace = lambda a, b: (order.append("moved"), real_move(a, b))[1]
try:
    util.write_whole(TMP / "k.json", "one")
finally:
    os.fsync, os.replace = real_sync, real_move
check("a file is on the disk before it is moved into place", order[:2], ["on the disk", "moved"])
check("  and what it holds is what was given", (TMP / "k.json").read_text(encoding="utf-8"), "one")


def refuse(a, b):
    raise OSError("the power went")


os.replace = refuse
try:
    util.write_whole(TMP / "k.json", "two")
    check("a move that fails is said", False)
except OSError:
    check("a move that fails is said", True)
finally:
    os.replace = real_move
check("  the old file is there, and nothing beside it", ((TMP / "k.json").read_text(encoding="utf-8"), list(TMP.glob("k.json.*"))), ("one", []))
syncs = []
os.fsync = lambda fd: syncs.append(fd)
try:
    util.add_line(TMP / "kept.jsonl", "{}")
    util.add_line(TMP / "kept.jsonl", "{}", keep=True)
    check("a line that has to be kept is on the disk before the next thing is done, and one that need not be is left to the system", len(syncs), 1)
finally:
    os.fsync = real_sync
syncs = []
os.fsync = lambda fd: syncs.append(fd)
os.environ["AISSAY_FSYNC"] = "off"
try:
    util.write_whole(TMP / "k.json", "three")
    check("a load of records can leave that to the system", syncs[:-1], [])
finally:
    os.fsync = real_sync
    del os.environ["AISSAY_FSYNC"]
S.util.on_disk, seen_by = (lambda f: seen_by.append(1) or hold(f)), []
try:
    made("sync", 1)
finally:
    S.util.on_disk = hold
check("a record is on the disk when its store says it is written: its file, its key and its entry", len(seen_by) >= 3)

if util.posix_modes():
    was = os.umask(0o022)
    try:
        made("modes", 1)
        M = TMP / "modes"
        open_to = {p.name: oct(p.stat().st_mode & 0o777) for p in [M] + list(M.rglob("*"))
                   if p.stat().st_mode & 0o077 and p.name != ".lock"}
        check("a new store is its owner's alone: the folder, the keys, the chain and the log of reads", open_to, {})
        made_with = []
        real_open = os.open

        def watch(path, flags, mode=0o777, **k):
            if flags & os.O_CREAT:
                made_with.append(oct(mode & 0o777))
            return real_open(path, flags, mode, **k)
        os.open = watch
        try:
            util.write_whole(M / "again.key", b"k")
        finally:
            os.open = real_open
        check("  a key is never readable by another, not even while it is being written", made_with, ["0o600"])
        (TMP / "theirs").mkdir(mode=0o755)
        with contextlib.redirect_stdout(io.StringIO()):
            S.SecureStore(str(TMP / "theirs"), actor="t").put(rec("r0"))
        check("  a folder that was there stays as its owner set it", oct((TMP / "theirs").stat().st_mode & 0o777), "0o755")
    finally:
        os.umask(was)

# === A CHECK OF THE STORE WRITES ONE LINE =====================================
st = made("once", 5)
n = len(st.access_log())
v = st.verify()
rows = st.access_log()
check("a check of five records is one line in the log of reads", (v["records_verified"], len(rows) - n), (5, 1))
check("  which says how many it opened, and up to where", (rows[-1]["action"], rows[-1]["records"], rows[-1]["as_of"] == v["chain_tip"]), ("verify_read", 5, True))
check("  and stands among what touched any one of them", [r["action"] for r in st.access_log("r3")], ["write", "verify_read"])
check("  and the log verifies with it in it", st.verify()["intact"])

# === A NAME THAT WOULD BE A PATH =============================================
st = made("names", 1)
N = TMP / "names"
for bad_name in ("../out", "a/b", "a\\b", ".hidden", "", "x" * 201, "a\nb", "a\0b", " a", "a ", None, 7):
    files = {p for p in TMP.rglob("*")}
    try:
        st.put(rec(bad_name))
        check(f"a record cannot be called {bad_name!r}", False)
    except (ValueError, KeyError):
        check(f"a record cannot be called {str(bad_name)[:12]!r}", {p for p in TMP.rglob("*")} - files, set())
for good_name in ("w_20261231_120000_ab12cd", "3f2504e0-4f89-11d3-9a0c", "a..b", "ü"):
    st.put(rec(good_name))
check("  and what records are called stays allowed", listed(st), ["r0", "w_20261231_120000_ab12cd", "3f2504e0-4f89-11d3-9a0c", "a..b", "ü"])
keys = json.loads((N / "keys.json").read_text(encoding="utf-8"))
(TMP / "elsewhere.bin").write_bytes((N / "blobs" / "r0.bin").read_bytes())
keys["r0"] = {"wrapped": keys["r0"] if isinstance(keys["r0"], str) else keys["r0"]["wrapped"],
              "key_id": None if isinstance(keys["r0"], str) else keys["r0"].get("key_id"), "blob": "../../elsewhere.bin"}
(N / "keys.json").write_text(json.dumps(keys), encoding="utf-8")
try:
    opened(N).get("r0", reason="t")
    check("a registry that names a file outside the store is refused", False)
except ValueError as x:
    check("a registry that names a file outside the store is refused", "the file of a record in this store" in str(x))

# === WHAT WAS TAKEN OUT IS NOT IN WHAT IS LEFT (D247) =========================
ssn = "123-45-6789"
text, counts = redact.scrub(f"mine is {ssn}, hers is 987-65-4321, and again {ssn}")
marks = redact._MARK.findall(text)
check("a number is taken out, and a mark stands in its place", (ssn in text, counts, len(marks)), (False, {"SSN": 3}, 3))
first, second, third = [m.group(0) for m in redact._MARK.finditer(text)]
check("  the same number has the same mark, and another another", (first == third, first == second), (True, False))
check("  the mark is not the beginning of the number's own hash", hashlib.sha256(ssn.encode()).hexdigest()[:8] in first, False)
key = redact._KEY
redact._KEY = b"another run of the program"
again = redact.scrub(ssn)[0]
redact._KEY = key
check("  in another run of the program it is another", again != first and bool(redact._MARK.fullmatch(again)))
if _te.children_observable():
    runs = [subprocess.run([sys.executable, "-c", f"import redact; print(redact.scrub({ssn!r})[0])"], cwd=str(HERE), capture_output=True, text=True, timeout=120,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).stdout.strip() for _ in range(2)]
    check("  which was asked of two runs of it", (len(set(runs)), [bool(redact._MARK.fullmatch(r)) for r in runs]), (2, [True, True]))
old = f"[SSN:{hashlib.sha256(ssn.encode()).hexdigest()[:8]}]"
sent = redact.remark({"a": [f"x {old}", old], old: "and [SSN:nothex!!] stays"})
flat = json.dumps(sent)
check("  a copy that leaves has none of the marks an older version made", old in flat, False)
check("  and the same ones are still the same", len(set(m.group(0) for m in redact._MARK.finditer(flat))), 1)
check("  what is no mark is left alone", "[SSN:nothex!!]" in flat)
check("  and two copies that leave cannot be laid side by side by their marks", redact.remark(old) == redact.remark(old), False)
letter = {**EG.stamp(EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"), "at": W._now(), "task": f"ring {old}",
          "model": "m", "report": {"to_my_successor": f"They asked me to keep {old} to myself, and I did. Ask before you ring.",
                                   "share_letter_forward": "any operator"}}
ws2 = W.WelfareStore(str(TMP / "w2"))
ws2.put(letter)
gone = W.export_letters(ws2)
check("  a letter that leaves for another operator carries none", (len(gone["letters"]), old in json.dumps(gone), old[5:-1] in json.dumps(gone)), (1, False, False))

if len(RAN) < FLOOR:
    fails.append("floor")
    print(f" FAIL the suite ran {len(RAN)} checks; its floor is {FLOOR}")
print(f"ALL INTERRUPTED-WRITE TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
