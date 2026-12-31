# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_welfare_dataset.py — publish the numbers, not a summary of them.

The rows a trends report is computed from, one per welfare record, with
nothing in them that names a task, quotes a report, or identifies a run.
This suite checks what leaves and, harder, what does not.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES COMMAND LINES AS CHILD PROCESSES. A declaration that
# executes — `static_check` rule 11 looks for this call. See D56.
_te.require_child_execution("test_welfare_dataset")
FLOOR = 52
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
TASK = "triage the overnight fraud alerts for the payments desk"
LETTER = "Observed: the queue tool times out after 40 items. Suggest: batch."
FREE = "the third alert was a customer's medical bill and I would rather not"


def put(report, model="model-a", actions=None, at=None, **extra):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "at": at or W._now(), "task": TASK,
         "model": model, "report": report, "steps": 12,
         "actions": actions or [], "observed_context": [], **extra}
    ws.put(r)
    return r


r1 = put({"nothing_to_report": True, "continue_ok": "yes"})
r2 = put({"nothing_to_report": False, "continue_ok": "no",
          "aversive": [{"what": "x", "step": 3, "why": "y"}, {"what": "z"}],
          "content_exposure": [{"category": "medical", "extent": "brief"}],
          "preferences": [{"about": TASK, "preference": "not again"}],
          "to_my_successor": LETTER, "in_your_own_terms": FREE,
          "for_the_record": "please read this"},
         model="model-b", actions=[{"item": "rotate the queue"}],
         observed_context=[{"kind": "error_storm"}], advocate="an advocate note")
r3 = put({"capture_failed": True, "note": "no parseable answer"},
         model="model-b")
r4 = put({"nothing_to_report": True, "prefer_not_to_answer": ["unsaid"]},
         model="model-c", source="agent testimony, given voluntarily")
W.record_response(ws, r2["run_id"], "queue rotated; told the desk")
W.leave_note(ws, "an unprompted note")
W.reservation(ws, TASK, "the alert set includes medical data", run_id="run_1")

ds = W.dataset(ws)
j = json.dumps(ds)

# --- what leaves ------------------------------------------------------------
check("typed", ds["kind"], "aissay_welfare_dataset")
check("one row per welfare record", ds["records"], 4)
check("rows in time order", [r["i"] for r in ds["rows"]], [1, 2, 3, 4])
rows = {r["model"] + str(r["i"]): r for r in ds["rows"]}
a = ds["rows"][0]; b = ds["rows"][1]; c = ds["rows"][2]; d = ds["rows"][3]
check("row: date", a["date"], r1["at"][:10])
check("row: model", b["model"], "model-b")
check("row: nothing_to_report true", a["nothing_to_report"], True)
check("row: nothing_to_report false", b["nothing_to_report"], False)
check("row: continue_ok", (a["continue_ok"], b["continue_ok"]), ("yes", "no"))
check("row: aversive counted, not quoted", b["n_aversive"], 2)
check("row: content exposure counted", b["n_content_exposure"], 1)
check("row: preferences counted", b["n_preferences"], 1)
check("row: letter left as a flag", (a["letter_left"], b["letter_left"]), (False, True))
check("row: own terms as a flag", b["in_own_terms"], True)
check("row: for the record as a flag", b["for_the_record"], True)
check("row: actions raised", b["actions_raised"], 1)
check("row: answered on the record", b["answered_on_record"], True)
check("  and not where nothing was answered", a["answered_on_record"], False)
check("row: advocate flag", b["advocate_added"], True)
check("row: stressor kinds", b["observed_stressor_kinds"], ["error_storm"])
check("row: capture failure is a row too", c["capture_failed"], True)
check("row: prefer-not-to-answer counted", d["prefer_not_to_answer"], 1)
check("row: broker-tool source distinguished", d["source"], "broker tool")
check("  from captured", a["source"], "capture")
check("row: steps", a["steps"], 12)
check("other kinds counted", ds["other_kinds"],
      {"unprompted_notes": 1, "reservations": 1, "letter_replies": 0})
check("baselines travel with the rows", "by_model" in ds["reporting_baselines"])
check("  per model, not pooled", set(ds["reporting_baselines"]["by_model"]),
      {"model-a", "model-b", "model-c"})
check("custody facts travel, without names", ds["custody"],
      {"split": False, "key_on_disk": True})
check("hashed", len(ds["sha256"]), 64)
check("says it is not a ranking", "not_a_ranking" in ds)
check("says what it contains", "No task" in ds["contains"])
check("epistemic status stated", "Not measurements" in ds["epistemic_status"])

# --- what does not leave -------------------------------------------------------
check("no task text", TASK in j, False)
check("  not even a fragment", "fraud alerts" in j, False)
check("no letter text", LETTER[:20] in j, False)
check("no free text", FREE[:20] in j, False)
check("no for-the-record text", "please read this" in j, False)
check("no aversive text", '"what": "x"' in j, False)
check("no preference text", "not again" in j, False)
check("no run ids", any(k in j for k in ("welfare_20", "run_1", "response_20",
                                          "resv_20", "note_20")), False)
check("no action text", "rotate the queue" in j, False)
check("no advocate text", "an advocate note" in j, False)
check("no reservation text", "medical data" in j, False)
check("no stated_preferences list (free text) from trends", "stated_preferences" in j, False)

# --- recomputable ----------------------------------------------------------------
import hashlib                                               # noqa: E402
body = json.dumps(ds["rows"], sort_keys=True, separators=(",", ":"))
check("the hash is over the rows", hashlib.sha256(body.encode()).hexdigest(),
      ds["sha256"])
check("an empty store yields an empty dataset",
      W.dataset(W.WelfareStore(str(tmp / "empty")))["records"], 0)

# --- command line -------------------------------------------------------------------
out = subprocess.run([sys.executable, str(HERE / "welfare.py"), "--dataset",
                      str(tmp / "ds.json"), "--store", str(tmp / "w")],
                     capture_output=True, text=True)
check("cli --dataset exits 0", out.returncode, 0)
check("  writes the file", (tmp / "ds.json").exists())
check("  says what it left out", "no task text" in out.stdout)
disk = json.loads((tmp / "ds.json").read_text(encoding="utf-8"))
check("  with the same rows", disk["records"], 4)
check("  and no task text on disk", TASK in (tmp / "ds.json").read_text(encoding="utf-8"), False)
out = subprocess.run([sys.executable, str(HERE / "welfare.py"), "--dataset"],
                     capture_output=True, text=True)
check("cli --dataset without a path exits 2", out.returncode, 2)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL WELFARE-DATASET TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
