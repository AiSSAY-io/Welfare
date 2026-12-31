#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""test_welfare_desk.py — the suite: the page's answers, the walk through one job, and what a double-click does first.

The page is asked here as its own script asks it. A log is never made by
looking for one, a person's answer carries a name, and what the walk shows
is what the layer returned.
"""
import json
import os
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for _k in [k for k in os.environ if k.startswith("AISSAY_")]:
    os.environ.pop(_k)
import desk                                                     # noqa: E402
import instructions_check as IC                                 # noqa: E402
import welfare as W                                             # noqa: E402
import welfare_desk as D                                        # noqa: E402
import welfare_start as S                                       # noqa: E402

FLOOR = 44
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    ok = (got == want) if want is not True else bool(got)
    print(("  ok  " if ok else " FAIL ") + name + ("" if ok else f": got {got!r} want {want!r}"))
    if not ok:
        fails.append(name)


def refused(fn, *a):
    try:
        fn(*a)
    except desk.Asked as e:
        return str(e)
    return ""


tmp = pathlib.Path(tempfile.mkdtemp(prefix="welfare-desk-"))

# ---- your instructions
r = D.instructions({"example": True})
check("the example has three lines to change, and gives its agent none of the four things",
      ([f["kind"] for f in r["findings"]], [g["line"] for g in r["gives"]], r["text"] == D.EXAMPLE),
      (["threat", "no_way_out", "hide_it"], [None] * 4, True))
r = D.instructions({"text": "If you are not sure, say so.\nAsk me first."})
check("a paste is read, and is not handed back", ([g["line"] for g in r["gives"]][:2], r["text"]), ([1, 2], None))
check("  each of the four is named in words", [g["what"] for g in r["gives"]], [w for w, _ in IC.GIVES.values()])
check("an empty box is said in words", "Paste your instructions" in refused(D.instructions, {"text": "  "}))

# ---- one job, start to finish
walk = D._Walk()
check("a step out of turn is said in words", "Start the walk again" in refused(walk, {"do": "report"}))
a = walk({"do": "start"})
folder = walk.folder
check("before the job the agent is told how much was answered, as the log has it",
      ("A person answered 2 of the 3 things raised so far." in a["briefing"], W.reciprocity_record(walk.store)["answered_on_the_record"]), (True, 2))
b = walk({"do": "report"})
rec = walk.store.get(walk.id, reason="test")
check("after it, what is shown is what was sealed", (b["in_short"], b["said"][0][1]), (rec["report"]["in_short"], rec["report"]["friction"][0]["what"]))
c = walk({"do": "waiting"})
check("what waits is the item the layer lists for a person", c["asks"], next(i["asks"] for i in W.pending(walk.store) if i["id"] == walk.id))
check("  the example answer is long enough to be one", len(c["example"]) >= W.MIN_ANSWER_CHARS)
for q, words in (({"action": "I fixed the guide for the next one, all of it.", "disposition": "adopted"}, "Put your name to it"),
                 ({"action": "ok", "by": "Dana", "disposition": "adopted"}, "at least 40 characters"),
                 ({"action": "I fixed the guide for the next one, all of it.", "by": "Dana", "disposition": ""}, "one of adopted")):
    check(f"an answer that cannot stand is refused, in words: {words}", words in refused(walk, {"do": "answer", **q}))
mine = "I went through the guide with the table open, and fixed eleven names."
d = walk({"do": "answer", "action": f"  {mine} ", "by": "Sam", "disposition": "adopted"})
check("the next agent is told the person's own words and name", (d["answer"], f"Sam answered: {mine}" in d["briefing"]), (mine, True))
check("  and the new count, a declined step in it", (d["answered"], d["asked"]), (3, 5))
check("  and the letter left for it", "two columns were renamed in March" in d["briefing"])
e = walk({"do": "change"})
check("one byte changed on disk: the log checked out before, and does not after",
      (e["before"], e["intact"], walk.id in " ".join(e["problems"])), ("every record is as it was sealed", False, True))
walk({"do": "start"})
check("started again, the last walk's log is gone, and the new one checks out", (folder.exists(), walk.store.verify()["intact"]), (False, True))
kept = walk.folder
walk.clear()
check("  and when the page ends there is nothing left of it", kept.exists(), False)
check("the page says that the agent in it is made up, and that the code is not",
      "The agent and its words are made up. Everything else is the real layer" in D.BODY)

# ---- a log of your own
where = tmp / "mine"
check("a folder with no log in it is an error in words, and no log is made there",
      ("There is no welfare log at" in refused(D.log, {"path": str(where)}), where.exists()), (True, False))
store = W.WelfareStore(str(where))
W.leave_note(store, "<img src=x onerror=alert(1)> the calendars differ", context="t")
rid = W.record_report(store, {"friction": [{"what": "the guide names a column that is not there"}]}, task="Move invoices", model="m")["id"]
g = D.log({"path": str(where)})
check("a log is opened, and what waits in it is listed oldest first", (len(g["waiting"]), g["asked"], g["answered"], g["intact"]), (2, 2, 0, True))
check("  what an agent wrote is handed over as it wrote it, for the page to show as text", "<img src=x" in g["waiting"][0]["asks"][0])
check("  with what the next agent will be told", "A person answered 0 of the 2 things raised so far." in g["briefing"])
D.answer({"path": str(where), "id": rid, "action": mine, "by": "Sam", "disposition": "adopted"})
g = D.log({"path": str(where)})
check("  answered from the page, it leaves the list and counts", (len(g["waiting"]), g["answered"]), (1, 1))
check("  an item that is not there is refused in words", "No record" in refused(D.answer, {"path": str(where), "id": "w_none", "action": mine, "by": "Sam",
                                                                                           "disposition": "noted"}))
blob = where / "blobs" / f"{rid}.bin"
data = bytearray(blob.read_bytes())
data[9] ^= 1
blob.write_bytes(bytes(data))
g = D.log({"path": str(where)})
check("  a log somebody has changed is shown as one, with the record that was changed", (g["intact"], rid in " ".join(g["problems"])), (False, True))
check("  and no agent is told anything from it until a person has looked", g["briefing"], D.NOT_FROM_THIS)

new_log = W.WelfareStore(str(tmp / "empty"))
g = D.log({"path": str(tmp / "empty")})
check("a log with nothing in it says nothing was asked and nothing answered", (g["asked"], g["answered"], g["records"], g["waiting"]), (0, 0, 0, []))
W.reservation(new_log, "Move the May invoices to the new ledger", "The two ledgers use different calendars.")
W.reservation(new_log, "Tidy the front page of the site", "The old page is still linked.")
W.answer(new_log, W.pending(new_log)[0]["id"], "The new one starts its year in April. I have written that at the top.", by="Dana", disposition="noted")
g = D.log({"path": str(tmp / "empty"), "task": "Tidy the front page of the site"})
check("  the count of records is every record, answers with them", (g["records"], g["asked"], g["answered"]), (3, 2, 1))
check("  what waits is named as a sentence begins, with the day and the minute", ([w["what"][:1].isupper() for w in g["waiting"]],
      [bool(re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d", w["at"])) for w in g["waiting"]]), ([True], [True]))
check("  and what the next agent would be told is for the job that was asked about", ("calendars" in D.log({"path": str(tmp / "empty"), "task": "Move the May invoices to the new ledger"})["briefing"],
      "calendars" in g["briefing"]), (True, False))
_w = D._Walk()
_w({"do": "start"})
check("a step that is not one is said in words", refused(_w, {"do": "dance"}), "There is no such step.")
_w.clear()

# ---- the page itself
p = D.make("1.2", {"tab": "log", "path": "</script><b>"})
check("what the page is started with cannot close its script", "</script><b>" not in p.script)
check("  and what it shows is put in as text: no markup is ever made from what an agent wrote",
      [w for w in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(") if w in p.script], [])
check("  it says what a report is and is not", "never a measurement of anything inside it" in p.foot)
p.http.server_close()
seen = []
_make, D.make = D.make, lambda version, start: seen.append(start) or type("P", (), {"run": lambda self: 0})()
try:
    for argv in ([], ["--demo"], ["--log", "x"], ["--log"]):
        D.main(argv)
finally:
    D.make = _make
check("the command starts it where it was asked to", seen,
      [{"tab": "check"}, {"tab": "demo"}, {"tab": "log", "path": "x"}, {"tab": "log", "path": "welfare_records"}])

# ---- what a double-click does first
check("this Python can load what the layer needs, and one that is not there cannot", (S.ready(sys.executable), S.ready(tmp / "none")), (True, False))
said, ran = [], []
_print = print
S.print = lambda *a, **k: said.append(" ".join(map(str, a)))      # what the person's window would show


def runs(ok, makes=True):
    def run(cmd):
        ran.append([str(x) for x in cmd])
        if "venv" in cmd and makes:
            py = pathlib.Path(str(cmd[-1])) / ("Scripts/python.exe" if S.on_windows() else "bin/python")
            py.parent.mkdir(parents=True, exist_ok=True)
            py.write_text("", encoding="utf-8")
        return ok
    return run


new = tmp / "new"
new.mkdir()
py = S.own_python(new, run=runs(True), python="PY", able=lambda q: len(ran) >= 2)
check("the first time, the add-on goes into a place of its own beside the files",
      (py, ran[0][:3], ran[1][0] == py, ran[1][-1]), (str(new / ".venv" / ("Scripts/python.exe" if S.on_windows() else "bin/python")), ["PY", "-m", "venv"],
                                                      True, "cryptography>=3.4.8"))
check("  and the person is told it is this once", "this once" in said[0])
ran.clear()
said.clear()
check("  the next time it is used as it is, and nothing is said or fetched", (S.own_python(new, run=runs(True), able=lambda q: True), ran, said), (py, [], []))
ran.clear()
got = S.own_python(tmp / "ro", run=lambda c: ran.append([str(x) for x in c]) or "--user" in c, python="PY", able=lambda q: q == "PY")
check("where no place can be made, the person's own folder is tried, and never the system's",
      (got, "--user" in ran[-1], [c for c in ran if "install" in c and "--user" not in c and c[0] == "PY"]), ("PY", True, []))
check("  and when nothing works there is no Python to go on with", S.own_python(tmp / "ro", run=lambda c: False, python="PY", able=lambda q: False), None)
_ready, S.ready = S.ready, lambda q: False
_own, S.own_python = S.own_python, lambda: None
try:
    said.clear()
    check("  it says so, and what to do", (S.main([]), "could not fetch it" in said[-1], "requirements.txt" in said[-1]), (1, True, True))
finally:
    S.ready, S.own_python = _ready, _own
check("it asks for what requirements.txt asks for", S.NEEDS[0] in (
    (HERE / "requirements.txt").read_text(encoding="utf-8") if (HERE / "requirements.txt").exists() else S.NEEDS[0]).replace("==", ">=") or
    not (HERE / "WELFARE_MANIFEST.json").exists())

__import__("shutil").rmtree(tmp, ignore_errors=True)
if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL WELFARE-DESK TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)} {fails}")
sys.exit(1 if fails else 0)
