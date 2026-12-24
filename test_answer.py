# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_answer.py — the operator can see what asks for an answer, and answer it,
without writing Python.

The charter's third promise is that action items get responses on the
record. On the first live report (18 October 2026) the operator had a
second-reader request and friction waiting and no command for either. This
suite holds `welfare.pending`, `welfare.answer`, and the two flags.
"""
import os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_answer")
FLOOR = 40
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

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL ANSWER TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
