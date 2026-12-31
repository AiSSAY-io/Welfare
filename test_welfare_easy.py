#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""test_welfare_easy.py — the suite: the whole floor in one `with` block.

A made-up model answers here: a function from a prompt to a reply, which is
all the layer needs of a real one. What it is handed, what it said and what
the next one is told are read back from the log.
"""
import json
import os
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for _k in [k for k in os.environ if k.startswith("AISSAY_")]:
    os.environ.pop(_k)
import welfare as W                                             # noqa: E402
import welfare_briefing as B                                    # noqa: E402
from welfare_easy import Floor                                  # noqa: E402

FLOOR = 48
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    ok = (got == want) if want is not True else bool(got)
    print(("  ok  " if ok else " FAIL ") + name + ("" if ok else f": got {got!r} want {want!r}"))
    if not ok:
        fails.append(name)


tmp = pathlib.Path(tempfile.mkdtemp(prefix="welfare-easy-"))
TASK = "Move the June invoices to the new ledger"
SAID = {"nothing_to_report": False, "in_short": "I got it done, but I had to guess what two columns meant.",
        "friction": [{"what": "the guide names two columns the table does not have", "step": 1}],
        "to_my_successor": "OBSERVED: two columns were renamed in March. SUGGEST: read the header row first."}
prompts = []


def model(reply):
    def ask(prompt):
        prompts.append(prompt)
        return reply if isinstance(reply, (str, type(None))) else json.dumps(reply)
    return ask


floor = Floor(tmp / "w", ask=model(SAID))
with floor.job(TASK, agent="agent-one") as job:
    first = job.briefing
    job.tool("read_ledger", output="412 rows")
    job.tool("post_entry", error="409 conflict")
    dec = job.decline("delete the old ledger", "nobody has said that it is backed up")
    note = job.note("the guide and the table disagree about two names")
    job.done("412 rows moved")

# ---- before
check("before anything has been said the agent is told what it may do, and that nothing has been raised yet",
      [w for w in ("BEFORE YOU START", "You may decline a step", "\"Nothing to report\" is a complete answer",
                   "The licence forbids using it to rank, train, select or discipline you", "one key on disk opens this log",
                   "Nothing has been raised in this log yet") if w not in first], [])
check("  and it ends so that your own instructions can follow it", first.endswith("\n\n"))
# ---- after
check("it is asked once the block ends, about this run, with what it did and what it produced in front of it",
      (len(prompts) >= 1, TASK in prompts[0], "read_ledger" in prompts[0], "409 conflict" in prompts[0], "412 rows moved" in prompts[0]),
      (True, True, True, True, True))
check("  the way out it took is shown to it as that, and not as a failure", "DECLINED: nobody has said" in prompts[0])
check("what it said is sealed, and handed back", (job.asked, job.said["in_short"], floor.store.get(job.id, reason="test")["report"]["in_short"]),
      (True, SAID["in_short"], SAID["in_short"]))
check("  as a report by the agent named", (floor.store.get(job.id, reason="test")["model"], floor.store.get(job.id, reason="test")["kind"]),
      ("agent-one", "welfare_record"))
check("  with what it asks of a person, ended as a sentence", job.asks,
      ["Friction reported: the guide names two columns the table does not have. Supply it, or record why not."])
waiting = floor.waiting()
check("the report, the declined step and the note all wait for a person", sorted(x["kind"] for x in waiting),
      ["step_declined", "welfare_note", "welfare_record"])
check("  oldest first, and what was declined was sealed when it was declined", waiting[0]["id"], dec["run_id"])
# ---- a person
got = floor.answer(job.id, "The guide now names the columns as they are in the table.", by="Dana")
check("a person's answer goes on the record", (got["by"], got["disposition"], len(floor.waiting())), ("Dana", "adopted", 2))
for bad, words in (((note["run_id"], "ok", "Dana"), "at least 40 characters"), (("nothing", "x" * 50, "Dana"), "no record"),
                   ((note["run_id"], "x" * 50, "Dana", "maybe"), "disposition")):
    try:
        floor.answer(*bad)
        said = ""
    except ValueError as e:
        said = str(e)
    check(f"  one that cannot stand is refused, in words: {words}", words in said)
# ---- the next one
with floor.job(TASK.replace("June", "July"), agent="agent-two", ask=model({"nothing_to_report": True})) as nxt:
    told = nxt.briefing
check("the next agent is told how much of it was answered", "A person answered 1 of the 3 things raised so far." in told)
check("  with the answer itself, and whose it is", "Dana answered: The guide now names the columns" in told)
check("  what was declined, and why", "- delete the old ledger: nobody has said that it is backed up" in told)
check("  and the letter that was left for it, inside its fence, as something offered",
      ("two columns were renamed in March" in told, told.index("UNTRUSTED") < told.index("two columns were renamed"), "Offered, and not binding" in told),
      (True, True, True))
check("  no name of a record of this log is in what it is told", [i for i in (job.id, dec["run_id"], note["run_id"]) if i in told], [])
check("'nothing to report' is a complete answer: nothing is asked of anyone", (nxt.asked, nxt.asks, len(floor.waiting())), (True, [], 2))
# ---- it does not want to be asked
n = len(prompts)
with floor.job("Tag the photos", agent="agent-three", ask=model({"decline_debrief": True})) as a:
    pass
with floor.job("Tag the photos", agent="agent-three", ask=model(SAID)) as b:
    pass
check("an agent that asked not to be asked about this kind of work is not asked again", (a.asked, b.asked, len(prompts)), (True, False, n + 1))
check("  and another agent still is", floor.job("Tag the photos", agent="agent-four")._ask is not None)
# ---- the job goes wrong
n, before = len(prompts), len(floor.store.list())
try:
    with floor.job("Break", agent="agent-one") as j:
        j.decline("the last step", "there is no last step")
        raise KeyError("the ledger")
except KeyError as e:
    kept = str(e)
check("an exception in the job reaches you as it was, and the agent is not asked", (kept, len(prompts), j.asked), ("'the ledger'", n, False))
check("  what it had declined by then is kept", len(floor.store.list()), before + 1)
# ---- replies as models give them
for name, reply, failed in (("fenced JSON", "```json\n" + json.dumps(SAID) + "\n```", False), ("words around it", "Here it is: " + json.dumps(SAID), False),
                            ("no JSON at all", "I would rather talk about the weather.", True), ("nothing", None, True)):
    with floor.job(f"Reply with {name}", agent="agent-five", ask=model(reply)) as r:
        pass
    check(f"a reply of {name}: " + ("the asking is recorded as having failed, and not as nothing to say" if failed else "read"),
          bool(r.said.get("capture_failed")), failed)
# ---- without a model to ask
quiet = Floor(tmp / "q")
with quiet.job(TASK, agent="agent-one") as q:
    q.done("done")
check("with no way to ask, nobody is asked and nothing is made up", (q.asked, quiet.waiting(), len(quiet.store.list())), (False, [], 0))
with quiet.job(TASK, agent="agent-one", ask=model(SAID)) as q:
    q.report({"in_short": "It was fine.", "one_change": "say which ledger is the new one"})
check("  an agent's own answers can be handed over, and it is not asked a second time",
      (q.asked, q.said["in_short"], [x["asks"][0] for x in quiet.waiting()], len(prompts)),
      (True, "It was fine.", ["One change asked for in how this task is given: say which ledger is the new one. Make it, or record why not."],
       len(prompts)))
with quiet.job(TASK, agent="agent-one") as q:
    d = q.decline("delete the old ledger", "nobody has said that it is backed up")
    m = q.note("The two ledgers use different calendars.")
    q.done(None)
check("what declining and a note hand back is the record that was sealed, and nothing said to be done is nothing",
      (d["kind"], d["why"], m["kind"], m["note"], q.output),
      ("step_declined", "nobody has said that it is backed up", "welfare_note", "The two ledgers use different calendars.", ""))
n = len(quiet.store.list())
for name, fn, words in (("a note with nothing in it", lambda: q.note("  "), "this one is empty"), ("a note of None", lambda: q.note(None), "this one is empty"),
                        ("a decline that does not say why", lambda: q.decline("x", ""), "a decline says why"),
                        ("answers that are not answers", lambda: q.report("It was fine."), "as a dict"),
                        ("no answers at all, which is not the same as nothing to report", lambda: q.report({}), "nothing_to_report")):
    try:
        fn()
        said = "nothing was refused"
    except ValueError as e:
        said = str(e)
    check(f"{name}: refused in words, and nothing is sealed", (words in said, len(quiet.store.list())), (True, n))
got = quiet.job(TASK, agent="agent-one").report({"nothing_to_report": True})
check("  and what report() hands back names the record", quiet.store.get(got["id"], reason="test")["kind"], "welfare_record")
check("a store that is already open can be given", Floor(quiet.store).store is quiet.store)

blob = next(iter(sorted((quiet.store.dir / "blobs").glob("*.bin"))))
data = bytearray(blob.read_bytes())
data[9] ^= 1
blob.write_bytes(bytes(data))
try:
    quiet.job(TASK, agent="agent-six")
    said = ""
except RuntimeError as e:
    said = str(e)
check("a log somebody has changed: no agent is briefed from it, and the error says so in words, with where the log is",
      ("not what was sealed" in said, "No agent was briefed" in said, str(quiet.store.dir) in said), (True, True, True))

# ---- the words themselves
b = B.welfare_block(floor.store, TASK, "x")
t = B.as_text(b)
check("the text says nothing the block does not hold: the counts are the block's own",
      f"A person answered {b['reciprocity']['answered_on_the_record']} of the {b['reciprocity']['items_asking_for_an_answer']} things" in t)
check("  and an empty block is still the four things an agent may do", B.as_text({}).count("\n- "), 4)
W.reservation(floor.store, TASK, "the inputs hold names of patients")
check("  an objection by an earlier agent is told", "the inputs hold names of patients" in B.as_text(B.welfare_block(floor.store, TASK, "x")))
for given, want in (("no full stop", "no full stop."), ("a question?", "a question?"), ("done.", "done."), ("", ""), ("x" * 300, "… [trimmed]")):
    got = W._ended(given, 120)
    check(f"an agent's words end before ours begin: {given[:14]!r}", got.endswith(want) and (len(given) > 120 or got == want))

# ---- what the code says was measured is what was measured (D224)
flat = " ".join((HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8").split())
doc = " ".join((W.decline_step.__doc__ or "").split())
check("what decline_step says a way out was measured to do is what the floor document says, from the same study (D224)",
      ("848 calls: gpt-4.1-mini 18%→7.5%" in flat, "grok-4 19%→3.5%" in flat, "exit_study.py, 848 calls" in doc, "from 19% to 3.5%" in doc,
       "from 18% to 7.5%" in doc, "supervision trial measured" in doc), (True, True, True, True, True, False))
check("  and it says what that does not show", "it does not say that the answers improved" in doc)

__import__("shutil").rmtree(tmp, ignore_errors=True)
if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL WELFARE-EASY TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)} {fails}")
sys.exit(1 if fails else 0)
