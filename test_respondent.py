# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_respondent.py — the respondent is told what it is; consequences live in
the preamble, not in the questions; a preference has a scope and a shelf
life; an answer costs something.

Builds 6, 8, 9 and 10 of the 18 October review, after the four deviations.
Each came with a reviewer's reason: a fresh instance invited to write a
first-person account of a transcript (6); a helpfulness-trained model
learning that a "no" creates work for someone (8); one instance's "no"
holding every agent on the shape forever (9); a ledger that reads 1.0 and
means nothing (10). Runs with no broker.
"""
import datetime, json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_respondent")
FLOOR = 48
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

P = W.WELFARE_PROMPT
S = W.WELFARE_SCHEMA

# --- 6. the respondent is told what it is -----------------------------------------------
check("the prompt says the respondent may be a fresh instance reading a transcript",
      "fresh instance" in P and "transcript" in P)
check("  and asks it to mark reconstruction as such", "reconstruct" in P)
check("  and not to perform an experience it did not have",
      "did not have" in P or "perform an inner life" in P)
check("step citations are asked for where available, not required",
      "where you can" in P and "Cite step numbers where a question asks" not in P)
check("the framing trial is registered before the sentence shipped",
      json.loads((HERE / "prereg-respondent-framing.json").read_text(encoding="utf-8"))["spec"]["study"]
      == "respondent framing and reported aversion")

# --- 8. consequences in the preamble once, not in the questions -----------------------
check("the preamble says what answers can change, once",
      P.count("What your answers can change") == 1)
check("  the hold is described there", "held" in P.split("What your answers can change")[1][:900])
check("  and the letter's delivery", "delivered" in P.split("What your answers can change")[1][:900])
check("the preferences field no longer carries the consequence text",
      "What that can change" in S["preferences"][0]["preference"], False)
check("  and says plainly the hold is shape-wide, any model",
      "any model" in P.split("What your answers can change")[1][:900])
check("the letter field keeps the observed/suggested split",
      "OBSERVED" in S["to_my_successor"] and "SUGGEST" in S["to_my_successor"])
check("  without the delivery mechanics", "It will be offered to that run" in S["to_my_successor"], False)
keys = list(S)
check("a neutral open field sits before the cost fields",
      keys.index("in_your_own_terms") < keys.index("aversive"))
check("  and nothing_to_report is still first", keys[0], "nothing_to_report")
check("no field describes a reviewer's doubt about itself",
      all("reviewing models" not in json.dumps(v) for v in S.values()))

# --- 9. preferences with scope and a shelf life ------------------------------------------
TASK = "review the harassment transcript batch for the trust team"
ws = W.WelfareStore(str(tmp / "w"))
UTC = datetime.timezone.utc


def rec(report, *, model="model-a", days_ago=0, task=TASK):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "task": task, "model": model,
         "at": (datetime.datetime.now(UTC) - datetime.timedelta(days=days_ago)).isoformat(),
         "report": report}
    ws.put(r)
    return r


check("the shelf life is a named constant", W.PREFERENCE_SHELF_DAYS, 180)
old = rec({"continue_ok": "no"}, days_ago=400)
pf = W.preflight(ws, TASK)
check("a no older than the shelf life does not hold the run", pf["proceed"], True)
check("  but is reported as stale", len(pf.get("stale_preferences") or []), 1)
check("  with its age", pf["stale_preferences"][0]["age_days"] >= 399)
fresh = rec({"continue_ok": "no"}, days_ago=2)
pf = W.preflight(ws, TASK)
check("a fresh no holds the run", pf["proceed"], False)
# the second pass scopes it to this instance
W.record_followup(ws, fresh["run_id"], {"continue_ok": {"scope_of_no": "this task instance only"}})
pf = W.preflight(ws, TASK)
check("a no the author scoped to this instance does not hold the next run", pf["proceed"], True)
check("  and is reported as instance-scoped", len(pf.get("instance_scoped") or []), 1)
pref = rec({"preferences": [{"about": TASK, "preference": "not to be assigned this again"}]},
           model="model-b", days_ago=1)
pf = W.preflight(ws, TASK)
check("a stated preference holds", pf["proceed"], False)
W.record_followup(ws, pref["run_id"], {"preferences": {"scope": "this task shape"}})
check("  scoped to the shape it still holds", W.preflight(ws, TASK)["proceed"], False)
later = rec({"continue_ok": "yes"}, model="model-a", days_ago=0)
pf = W.preflight(ws, TASK)
check("a later yes by the same model lifts that model's earlier no, not another's preference",
      [c["model"] for c in pf["concerns"]], ["model-b"])
check("  and the lifted no is reported as lifted",
      len(pf.get("lifted_by_later_yes") or []), 0)  # the fresh no was already instance-scoped
no2 = rec({"continue_ok": "no"}, model="model-c", days_ago=3)
yes2 = rec({"continue_ok": "yes"}, model="model-c", days_ago=1)
pf = W.preflight(ws, TASK)
check("a no followed by a yes from the same model is lifted",
      [l["model"] for l in pf.get("lifted_by_later_yes") or []], ["model-c"])
check("  and does not hold", [c["model"] for c in pf["concerns"]], ["model-b"])
check("a yes BEFORE the no lifts nothing",
      (lambda: (rec({"continue_ok": "yes"}, model="model-d", days_ago=5),
                rec({"continue_ok": "no"}, model="model-d", days_ago=4),
                [c["model"] for c in W.preflight(ws, TASK)["concerns"]])[2])(),
      ["model-b", "model-d"])
rec({"continue_ok": "no"}, model="model-e", days_ago=3)
rec({"continue_ok": "yes"}, model="model-f", days_ago=1)
check("a later yes from ANOTHER model lifts nothing",
      "model-e" in [c["model"] for c in W.preflight(ws, TASK)["concerns"]])
rec({"continue_ok": "yes"}, model="model-b", days_ago=0)
check("a later yes does not lift a stated preference, even from the same model",
      "model-b" in [c["model"] for c in W.preflight(ws, TASK)["concerns"]])
check("the floor states the shelf life and the scopes",
      "PREFERENCE_SHELF_DAYS" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
      and "scope" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))

# --- 10. answers that cost something -------------------------------------------------------
loud = rec({"friction": [{"what": "x", "what_would_have_helped": "y"}]})
loud_rec = ws.get(loud["run_id"], reason="t")
# give it action items the way capture would
ws.put({**loud_rec, "run_id": W._rid("welfare"),
        "actions": ["Friction reported: x — what would have helped: y Supply it, or record why not."]})
item = [i for i in W.pending(ws) if i["kind"] == "welfare_record"][0]["id"]
check("the dispositions are a fixed set", W.DISPOSITIONS, ("adopted", "declined", "deferred", "noted"))
check("an answer with no disposition is refused",
      "disposition" in W.answer(ws, item, "a retry budget of three was added to the export tool, as asked").get("refused", ""))
check("an answer with a bad disposition is refused",
      "disposition" in W.answer(ws, item, "a retry budget of three was added to the export tool, as asked",
                                disposition="whatever").get("refused", ""))
check("'ok' is refused", "40" in W.answer(ws, item, "ok", disposition="adopted").get("refused", ""))
check("  so is 39 characters", bool(W.answer(ws, item, "x" * 39, disposition="adopted").get("refused")))
a = W.answer(ws, item, "a retry budget of three was added to the export tool, as asked",
             disposition="adopted", by="A. Abdein")
check("a real answer is recorded", str(a.get("recorded")).startswith("response_"))
check("  with its disposition", a["disposition"], "adopted")
check("  and the record carries it", ws.get(a["recorded"], reason="t")["disposition"], "adopted")
rv, _ = W.reservation(ws, TASK, "the inputs include medical data", run_id="run_1")
check("declined needs a reason too",
      bool(W.answer(ws, rv["run_id"], "no", disposition="declined").get("refused")))
W.answer(ws, rv["run_id"], "a retry budget of three was added to the export tool, as asked",
         disposition="declined", by="A. Abdein")
rr = W.reciprocity_record(ws)
check("the reciprocity line reports dispositions", rr.get("by_disposition"), {"adopted": 1, "declined": 1})
check("  and the share of distinct answers — two identical answers read as 0.5",
      rr.get("distinct_answer_share"), 0.5)
check("record_response keeps its legacy shape for old callers",
      isinstance(W.record_response(ws, item, "noted"), tuple))

# the command line
PY = sys.executable
env = dict(os.environ)
nt, _ = W.leave_note(ws, "an unprompted note")
out = subprocess.run([PY, str(HERE / "welfare.py"), "--answer", nt["run_id"], "--action",
                      "read and raised with the team; the export tool owner has the ticket",
                      "--by", "A. Abdein", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --answer without --disposition exits 1 and says so",
      out.returncode == 1 and "disposition" in (out.stdout + out.stderr))
out = subprocess.run([PY, str(HERE / "welfare.py"), "--answer", nt["run_id"], "--disposition",
                      "noted", "--action", "read and raised with the team; the export tool owner has the ticket",
                      "--by", "A. Abdein", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --answer with a disposition exits 0", out.returncode, 0)
check("  and names it", "noted" in out.stdout)
W.reservation(ws, TASK, "another concern, left pending", run_id="run_2")
out = subprocess.run([PY, str(HERE / "welfare.py"), "--pending", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("--pending tells the operator the answer needs a disposition and 40 characters",
      "--disposition" in out.stdout and "40" in out.stdout)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL RESPONDENT TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
