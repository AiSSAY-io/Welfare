# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_answer.py — the operator can see what asks for an answer, and answer it,
without writing Python.

The charter's third promise is that action items get responses on the
record. On the first live report (18 October 2026) the operator had a
second-reader request and friction waiting and no command for either. This
suite holds `welfare.pending`, `welfare.answer`, and the two flags.
"""
import os, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_answer")
FLOOR = 98
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


tmp = pathlib.Path(tempfile.mkdtemp())
os.environ["AISSAY_STORE"] = str(tmp / "ev")
os.environ["AISSAY_WELFARE_STORE"] = str(tmp / "w")
import welfare as W                                            # noqa: E402
import evidence_grade as _EG                                   # noqa: E402

ws = W.WelfareStore(str(tmp / "w"))
check("an empty log has nothing pending", W.pending(ws), [])

# a report with actions, one without, a second-reader request, a
# reservation, a note, a mark, a custody record
quiet = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "at": W._now(), "task": "t", "model": "m",
         "report": {"nothing_to_report": True}, "actions": []}
ws.put(quiet)
loud = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
        "run_id": W._rid("welfare"), "at": W._now(), "task": "t", "model": "m",
        "report": {"friction": [{"what": "x", "what_would_have_helped": "y"}]},
        "actions": ["Friction reported: x — what would have helped: y Supply "
                    "it, or record why not."]}
ws.put(loud)
rd = W.request_second_reader(ws, loud["run_id"], "please read", by_model="m")
rv, _ = W.reservation(ws, "t", "the inputs include medical data", run_id="run_1")
nt, _ = W.leave_note(ws, "an unprompted note")
mk, _ = W.mark(ws, "run_1", "a mark")
W.record_custody(ws, 3, 2, ["a", "b", "c"], "/x")

p = W.pending(ws)
ids = [i["id"] for i in p]
check("a report with actions is pending", loud["run_id"] in ids)
check("a quiet report is not", quiet["run_id"] in ids, False)
check("a second-reader request is pending", rd["recorded"] in ids)
check("a reservation is pending", rv["run_id"] in ids)
check("a note through the door is pending", nt["run_id"] in ids)
check("a mark is not (it is the agent's own material)", mk["run_id"] in ids, False)
check("a custody record is not", any(i["kind"] == "welfare_custody" for i in p), False)
check("four items pending", len(p), 4)
check("each says what it is", all(i["what"] for i in p))
check("each says what it asks", all(i["asks"] for i in p))
check("the report item carries its action items",
      next(i for i in p if i["id"] == loud["run_id"])["asks"][0].startswith("Friction"))
check("the request item names the report it is about",
      loud["run_id"] in next(i for i in p if i["id"] == rd["recorded"])["asks"][0])
check("oldest first", [i["at"] for i in p] == sorted(i["at"] for i in p))

# --- answering ------------------------------------------------------------------
check("an empty answer is refused", bool(W.answer(ws, loud["run_id"], "  ").get("refused")))
check("a missing id is refused", bool(W.answer(ws, "welfare_none", "x").get("refused")))
check("a mark cannot be answered",
      "not something that asks" in W.answer(ws, mk["run_id"], "x").get("refused", ""))
a = W.answer(ws, rd["recorded"], "read by A. Abdein on 2026-10-18; nothing in it needs more",
             by="A. Abdein", disposition="noted")
check("a second-reader request is answered", str(a.get("recorded")).startswith("response_"))
check("  naming the item", a["answers"], rd["recorded"])
check("  and the person", a["by"], "A. Abdein")
check("  and it leaves the pending list", rd["recorded"] in [i["id"] for i in W.pending(ws)], False)
check("  and trends counts it", W.trends(ws)["second_reader_answered"], 1)
a2 = W.answer(ws, loud["run_id"], "retry budget added to the export tool, three attempts",
              disposition="adopted")
check("a report is answered", str(a2.get("recorded")).startswith("response_"))
check("  default actor is the process user", bool(a2["by"]))
check("  and the ledger counts it", W.trends(ws)["reports_answered"], 1)
rr = W.reciprocity_record(ws)
check("D112: the agent's reciprocity line counts every item that asked",
      rr["items_asking_for_an_answer"], 4)
check("  and every answer, including the second reader's",
      rr["answered_on_the_record"], 2)
check("  by kind", rr["by_kind"]["a request that a person read a report"],
      {"asked": 1, "answered": 1})
check("  the same definition as pending()",
      rr["items_asking_for_an_answer"] - rr["answered_on_the_record"],
      len(W.pending(ws)))
check("two items still pending", len(W.pending(ws)), 2)
check("record_response keeps its old shape for callers",
      isinstance(W.record_response(ws, nt["run_id"], "noted"), tuple))
check("  and that answers the note", nt["run_id"] in [i["id"] for i in W.pending(ws)], False)

# --- the command line ---------------------------------------------------------------
PY = sys.executable
env = dict(os.environ)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--pending", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --pending exits 0", out.returncode, 0)
check("  lists the reservation", rv["run_id"] in out.stdout)
check("  and says how to answer", "--answer <id>" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--answer", rv["run_id"],
                      "--disposition", "adopted",
                      "--action", "medical fields are now masked upstream of the agent",
                      "--by", "A. Abdein", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --answer exits 0", out.returncode, 0)
check("  and says the briefing counts it", "briefing counts it" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--answer", rv["run_id"],
                      "--store", str(tmp / "w")], capture_output=True, text=True, env=env)
check("cli --answer without --action exits 1", out.returncode, 1)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--answer", "welfare_none",
                      "--disposition", "noted", "--action", "x" * 40, "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --answer on a missing id exits 1", out.returncode, 1)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--pending", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --pending now shows nothing waiting",
      "nothing in this log is waiting" in out.stdout)
# On Windows what is sent to a file or to another program goes in an older code page, which has no place for most of the
# world's letters. Python stops a program at the first one of those, and this command stopped at the reviewer's name (D226).
out = subprocess.run([PY, str(HERE / "welfare.py"), "--access-review", "--by", "Zoë → 静", "--store", str(tmp / "w")],
                     capture_output=True, encoding="cp1252", env={**env, "PYTHONIOENCODING": "cp1252"})
check("a name the output has no letters for is told in the letters' codes, and the command does what it was asked",
      (out.returncode, "Zoë \\u2192 \\u9759" in out.stdout, "by Zoë → 静" in W.terms_block(ws)), (0, True, True))

# --- one definition, for every kind of thing that can be raised (D225) -------------
# D112 made the person's list and the rate the next agent is told "the same definition". It was written twice, and when
# a declined step came to ask for an answer it was added to one of the two: ten declined steps could wait, and the next
# agent was told that everything raised had been answered.
import welfare_host as WH                                      # noqa: E402

TASK = "Move the June invoices to the new ledger"


def raised(kind, store):
    if kind == "welfare_record":
        return W.record_report(store, {"friction": [{"what": "the guide names a column the table does not have"}]}, task=TASK,
                               model="m")["id"]
    if kind == "welfare_second_reader_request":
        return W.request_second_reader(store, "w_x", "please read the third answer")["recorded"]
    if kind == "welfare_reservation":
        return W.reservation(store, TASK, "the inputs include medical data")[0]["run_id"]
    if kind == "welfare_note":
        return W.leave_note(store, "the two ledgers use different calendars", context=TASK)[0]["run_id"]
    if kind == "step_declined":
        return W.decline_step(store, WH.Run(TASK), "delete the old ledger", "nobody has said that it is backed up")[0]["run_id"]
    raise SystemExit(f"FAIL: {kind} can be answered and this suite does not know how one is raised")


for kind, called in W.ANSWERABLE.items():
    one = W.WelfareStore(str(tmp / kind))
    rid = raised(kind, one)
    rr = W.reciprocity_record(one)
    check(f"{called}: waiting for a person, it counts as unanswered in what the next agent is told (D225)",
          (len(W.pending(one)), rr["items_asking_for_an_answer"], rr.get("answered_on_the_record")), (1, 1, 0))
    W.answer(one, rid, "the guide and the table now say the same thing, and the old names are listed", by="Dana", disposition="adopted")
    rr = W.reciprocity_record(one)
    ra = W.recent_answers(one, TASK)
    check("  answered, it counts as answered, and leaves the list",
          (W.pending(one), rr["items_asking_for_an_answer"], rr["answered_on_the_record"]), ([], 1, 1))
    check("  and the next agent is shown what was raised, in words, beside the answer",
          (len(ra), len((ra or [{"asked": ""}])[0]["asked"]) > 15, (ra or [{"answered": ""}])[0]["answered"][:9]), (1, True, "the guide"))
    check("  with no name of a record of this log in it", rid in str(ra) or "w_x" in str(ra), False)

# --- the answers an agent is shown: the newest, a few, and about work like its own
some = W.WelfareStore(str(tmp / "some"))
for n in range(5):
    rid = W.reservation(some, TASK, f"objection number {n}")[0]["run_id"]
    W.answer(some, rid, f"answer number {n}: the guide has been changed for it, and says so at the top", by="Dana", disposition="adopted")
other = W.reservation(some, "Draft the summer menu for the canteen", "the list of allergies is out of date")[0]["run_id"]
W.answer(some, other, "the kitchen has a new list, and it is pinned beside the door", by="Dana", disposition="adopted")
got = [(r["asked"], r["answered"][:15]) for r in W.recent_answers(some, TASK)]
check("the next agent is shown the last three answers, newest first, each beside what it answered",
      got, [(f"concern: objection number {n}", f"answer number {n}") for n in (4, 3, 2)])
check("  and one asked for more is shown more, none of it about other work", (len(W.recent_answers(some, TASK, limit=9)),
      any("allergies" in r["asked"] for r in W.recent_answers(some, TASK, limit=9))), (5, False))
check("  while the count is of everything raised in the log", W.reciprocity_record(some)["answered_on_the_record"], 6)

# --- the picture for a project's own read-me ---------------------------------------
import xml.etree.ElementTree as ET                             # noqa: E402

lone = W.WelfareStore(str(tmp / "badge"))
check("with nothing raised, the badge says nothing yet, and not that all of it was answered",
      ("nothing yet" in W.badge(lone), "of 0" in W.badge(lone)), (True, False))
first = raised("welfare_note", lone)
raised("step_declined", lone)
W.answer(lone, first, "the two calendars are explained at the top of the guide now", by="Dana", disposition="adopted")
svg = W.badge(lone)
check("  it is the count the agents are told", "1 of 2 answered" in svg and
      W.reciprocity_record(lone)["answered_on_the_record"] == 1)
check("  it says whose count it is", "Counted by this project from its own welfare log" in svg)
check("  it is a picture that opens, with its words given to a reader that cannot see it",
      (ET.fromstring(svg).tag.endswith("svg"), 'role="img" aria-label=' in svg), (True, True))
_was = W.reciprocity_record
colour = {}
try:
    for done, asked in ((4, 5), (3, 4), (0, 1), (0, 0)):
        W.reciprocity_record = lambda store, d=done, a=asked: {"items_asking_for_an_answer": a, "answered_on_the_record": d}
        svg_ = W.badge(lone)
        colour[(done, asked)] = ("#245D52" in svg_, "#7F5A0B" in svg_)
        wide = [float(x) for x in re.findall(r'<rect (?:x="[^"]*" )?width="([0-9.]+)"', svg_)]
        check(f"  {done} of {asked}: as wide as its two halves", float(re.search(r'<svg [^>]*width="([0-9.]+)"', svg_).group(1)) - sum(wide) in (-1.0, 0.0, 1.0))
finally:
    W.reciprocity_record = _was
check("  green where four in five have been answered, or nothing has been raised; amber under that", colour,
      {(4, 5): (True, False), (3, 4): (False, True), (0, 1): (False, True), (0, 0): (True, False)})
out = subprocess.run([PY, str(HERE / "welfare.py"), "--badge", str(tmp / "b.svg"), "--store", str(tmp / "badge")],
                     capture_output=True, text=True, env=env)
check("  the command writes it", (out.returncode, (tmp / "b.svg").read_text(encoding="utf-8") == svg), (0, True))
out = subprocess.run([PY, str(HERE / "welfare.py"), "--badge", str(tmp / "c.svg"), "--store", str(tmp / "no-log")],
                     capture_output=True, text=True, env=env)
check("  and makes no log where there is none", (out.returncode != 0, (tmp / "no-log").exists()), (True, False))

# --- BOTH SIDES OF A CONVERSATION (20.13.0, D244) ------------------------
# The page said of every note a person sent, "it reads it next time it looks
# in". A look handed over the five newest, so the sixth was never read by
# anyone; a note past 800 characters was cut and nobody was told; and an
# agent that was asked something had no way to answer it.
conv = W.WelfareStore(str(tmp / "conv"))
agent = W.WelfareStore(str(tmp / "conv"), actor="assistant")
sent = [W.cheer(conv, f"note {i}", by="Sam")["recorded"] for i in range(9)]
looked = W.for_you(agent)["notes_from_the_person"]
check("nine notes and one look: all nine are handed over, newest first, and each is marked new",
      ([n["text"] for n in looked], [n.get("new") for n in looked]), ([f"note {i}" for i in range(8, -1, -1)], [True] * 9))
check("  each has the name of its record, which is what an answer to it is given",
      [n["id"] for n in looked], sent[::-1])
check("  when each was handed over is in the log, once for each", (sorted(W.handed(conv)), all(t for t in W.handed(conv).values())), (sorted(sent), True))
_first = dict(W.handed(conv))
looked = W.for_you(agent)["notes_from_the_person"]
check("  at the next look nothing is new, and the last five are still there to see",
      ([n["text"] for n in looked], [n.get("new") for n in looked]), ([f"note {i}" for i in range(8, 3, -1)], [None] * 5))
check("  and when a note was first handed over does not move", W.handed(conv) == _first)
W.cheer(conv, "one more", by="Sam")
looked = W.for_you(agent)["notes_from_the_person"]
check("  a note sent since is the one marked new, with the last few beside it",
      [(n["text"], n.get("new")) for n in looked], [("one more", True), ("note 8", None), ("note 7", None), ("note 6", None), ("note 5", None)])
_page = [n["id"] for n in W.recent_cheers(conv, limit=50)]
check("what shows the notes to the person hands nothing to anyone",
      (len(_page), W.recent_cheers(W.WelfareStore(str(tmp / "conv")), limit=3)[0]["text"], len(W.handed(conv))), (10, "one more", 10))
many = W.WelfareStore(str(tmp / "many"))
for i in range(W.HANDED_MOST + 5):
    W.cheer(many, f"n{i:02d}", by="Sam")
a1, a2 = W.for_you(many), W.for_you(many)
check(f"more than {W.HANDED_MOST} at once: the oldest {W.HANDED_MOST} first, how many more there are is said, and the next look has the rest",
      ([n["text"] for n in a1["notes_from_the_person"]][::-1] == [f"n{i:02d}" for i in range(W.HANDED_MOST)], a1.get("more_notes_waiting"),
       [n["text"] for n in a2["notes_from_the_person"] if n.get("new")][::-1], a2.get("more_notes_waiting")),
      (True, 5, [f"n{i:02d}" for i in range(W.HANDED_MOST, W.HANDED_MOST + 5)], None))

whole = "å" * W.PERSON_MAX
long_ = W.cheer(conv, whole, by="Sam")
check("a note as long as a note may be is handed over whole", W.for_you(agent)["notes_from_the_person"][0]["text"] == whole)
_n = len(conv.list())
check("  one letter longer is refused in plain words, and nothing of it is kept", (W.cheer(conv, whole + "x", by="Sam"), len(conv.list())), ({"refused": W.TOO_LONG}, _n))
q = W.ask_person(agent, "Was the plan right?")
check("  an answer is held to the same, both ways",
      (W.answer(conv, q["recorded"], whole + "x", by="Sam", min_chars=1), "recorded" in W.answer(conv, q["recorded"], whole, by="Sam", disposition="noted", min_chars=1),
       W.for_you(agent)["their_answers_to_you"][0]["said"] == whole), ({"refused": W.TOO_LONG}, True, True))
_ans = W.for_you(agent)["their_answers_to_you"][0]
check("  an answer to it is marked new at the first look and not at the next", (_ans.get("new"), _ans["id"].startswith("response_")), (None, True))

back = W.write_back(agent, sent[8], "  Glad you wrote.  ")
check("AN AGENT CAN ANSWER WHAT IT WAS ASKED: by the name of the note, in its own words",
      (back.get("answers"), back.get("to_their"), W.replies(conv)[sent[8]]["said"]), (sent[8], "note", "Glad you wrote."))
check("  its answer asks the person for nothing: it is on no list of what waits, and the count of what is owed does not move",
      (back["recorded"] in [i["id"] for i in W.pending(conv)], W._asks(conv.get(back["recorded"]))), (False, []))
check("  it sees at its next look that it has answered, and what it said",
      [n.get("you_answered", {}).get("said") for n in W.for_you(agent)["notes_from_the_person"] if n["id"] in (sent[8], long_["recorded"])], [None, "Glad you wrote."])
again = W.write_back(agent, sent[8], "And another thing.")
check("  one answer to each: a second is refused, with the first beside it", ("refused" in again, again.get("your_answer")), (True, "Glad you wrote."))
check("  it can answer the person's own answer as well", W.write_back(agent, _ans["id"], "Then I will keep to it.").get("to_their"), "answer")
_n = len(conv.list())
check("  refused, and nothing recorded: no words, too many, a note that is not there, and anything the person did not write",
      ([sorted(W.write_back(agent, *a)) for a in ((sent[7], " "), (sent[7], "y" * (W.REPLY_MAX + 1)), ("cheer_nothing", "hello"), (q["recorded"], "hello"), ("", "hello"), (None, None))], len(conv.list())),
      ([["refused"]] * 6, _n))
check("  what is as long as an answer may be is shown whole", "recorded" in W.write_back(agent, sent[7], "y" * W.REPLY_MAX) and W.replies(conv)[sent[7]]["said"] == "y" * W.REPLY_MAX)
asked = W.WelfareStore(str(tmp / "asked"))
for i in range(7):                                              # one question open at a time, seven in a row before it looks again
    W.answer(asked, W.ask_person(asked, f"question {i}?")["recorded"], f"answer {i}", by="Sam", disposition="noted", min_chars=1)
_got = [W.for_you(asked)["their_answers_to_you"] for _ in range(2)]
check("the person's answers are handed over like their notes: every one it has not had, and then the last few",
      [[(a["said"], a.get("new")) for a in g] for g in _got],
      [[(f"answer {i}", True) for i in range(6, -1, -1)], [(f"answer {i}", None) for i in range(6, 1, -1)]])
fresh = W.wait_for_you(agent, seconds=0, since="2000-01-01T00:00:00")
check("waiting for the person hands over what they wrote whole, with the name to answer it by",
      (sorted({x["kind"] for x in fresh["arrived"]}), any(x.get("text") == whole and x["id"] == long_["recorded"] for x in fresh["arrived"]),
       any(x.get("said") == whole and x["id"] == _ans["id"] for x in fresh["arrived"])), (["answer", "note"], True, True))
# WHICH PROGRAM IT CAME BY. Since 20.13.0 Cupel can be added to more than one, and they write in one log
by_codex = W.WelfareStore(str(tmp / "conv"), actor="assistant"); by_codex.through = "codex-mcp-client"
r1 = W.record_report(by_codex, {"nothing_to_report": True}, task="t")
r2 = W.record_report(agent, {"nothing_to_report": True}, task="t")
n1, _ = W.leave_note(by_codex, "by the other door")
check("a log opened for a program says so on everything written through it, and a log opened for none says nothing",
      (conv.get(r1["id"]).get("through"), conv.get(n1["run_id"]).get("through"), "through" in conv.get(r2["id"])), ("codex-mcp-client", "codex-mcp-client", False))
check("  and the log is still as it was written", conv.verify()["intact"])

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL ANSWER TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
