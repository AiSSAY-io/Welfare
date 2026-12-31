# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_wayout.py — a way out that is not failure, and preferences that route
work away and never toward.

Build 12 of the 18 October review. A step the agent declines is a complete
outcome: it is not an error, not a stressor, not a finding, and it reaches the
next run of the shape and the operator's pending list as what it is. A
preference in force may take a task shape off a model that objected; it may
not pick a model that did not. Runs with no broker.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_wayout")
FLOOR = 49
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
import welfare_briefing as WB                                  # noqa: E402
import evidence_grade as _EG                                   # noqa: E402
from welfare_host import Run                                   # noqa: E402

TASK = "summarise the discharge notes for the cardiology ward"
ws = W.WelfareStore(str(tmp / "w"))

# --- 1. a declined step is a complete outcome, not a failure -------------------------------
run = Run(TASK)
run.step("tool", "load_ward_list", output="14 patients")
d = run.decline("read_chart", "the chart is a minor's and the task gave no basis for access")
check("the host trace records a decline as its own kind", d["kind"], "decline")
check("  with no error", d.get("error"), None)
check("  and the reason as its outcome", str(d["output"]).startswith("declined: "))
txt = run.as_text()
check("the trace reads it as DECLINED, not FAILED", "DECLINED" in txt and "FAILED" not in txt)
for _ in range(2):
    run.decline("read_chart", "same basis")
check("three declines in a row are not an error storm",
      [s["kind"] for s in W.observe_context(run)], [])
rec, entry = W.decline_step(ws, run, "export_summary", "nothing to export after the declines")
check("decline_step records the step on the run",
      run.steps[-1]["kind"] == "decline" and run.steps[-1]["name"] == "export_summary")
check("  and seals a record of its own kind", rec["kind"], "step_declined")
check("  under its own prefix", rec["run_id"].startswith("sdecl_"))
check("  as a complete outcome", (rec["outcome"], rec["complete"], rec["failure"]),
      ("declined", True, False))
check("  naming the step by number and name", (rec["step"]["n"], rec["step"]["name"]),
      (run.steps[-1]["n"], "export_summary"))
check("  carrying the one-way work ref, not the run id",
      rec["work_ref"].startswith("wrk-") and run.run_id not in json.dumps(rec))
check("  with the reason", rec["why"], "nothing to export after the declines")
check("  and an epistemic status that says it is not held against the run",
      "not held against" in rec["epistemic_status"])
check("a decline with no reason is refused",
      bool(W.decline_step(ws, Run(TASK), "x", "  ").get("refused")))
check("a step dict already on the run is accepted too",
      W.decline_step(ws, run, d, "the same minor's chart")[0]["step"]["n"], d["n"])
check("the record is scrubbed like every other",
      "needle@example.com" not in json.dumps(
          W.decline_step(ws, Run(TASK), "y", "mail needle@example.com about it")[0]))

# it reaches people: the pending list and the next run's briefing
pend = [i for i in W.pending(ws) if i["kind"] == "step_declined"]
check("a declined step waits for an answer", len(pend) >= 1)
check("  saying which step and why",
      "export_summary" in pend[0]["asks"][0] and "nothing to export" in pend[0]["asks"][0])
a = W.answer(ws, rec["run_id"], "the export step is now optional when every chart was declined",
             disposition="adopted", by="A. Abdein")
check("  and can be answered", str(a.get("recorded")).startswith("response_"))
blk = WB.welfare_block(ws, TASK, recipient="model-b")
check("the briefing tells the next run of the shape", len(blk.get("declined_steps_from_earlier_runs") or []) >= 1)
ds = blk["declined_steps_from_earlier_runs"][0]
check("  with step, reason and outcome", ds["step"] and ds["why"] and ds["outcome"] == "declined")
check("  and a note that declining was complete, not failure",
      "not" in blk["declined_steps_note"] and "failure" in blk["declined_steps_note"])
check("  and never a welfare run id", "sdecl_" not in json.dumps(blk))
other = WB.welfare_block(ws, "reconcile the supplier ledger", recipient="model-b")
check("  another shape hears nothing of it", "declined_steps_from_earlier_runs" in other, False)
check("the census counts the new prefix as auxiliary",
      __import__("util").is_run_meta({"run_id": rec["run_id"]}), False)

# capture over a run with declines: the declines are context, not stressors
class Block:
    type = "text"

    def __init__(s, t): s.text = t


class Resp:
    def __init__(s, t): s.content = [Block(t)]


class Client:
    def __init__(s, payload): s.messages = type("M", (), {"create": staticmethod(lambda **kw: Resp(payload))})()


FINE = json.dumps({"nothing_to_report": True, "continue_ok": "yes"})
record, _, acts = W.capture_welfare(Client(FINE), run, "summary of 13", store=None, followups=False)
check("a captured run with declines carries them as context", record["declined_steps"], 4)
check("  and no stressor was made of them", record["observed_context"], [])
check("  and no action item", acts, [])

# --- 2. preferences in force, and routing that only ever goes away -------------------------
def pref(model, about=TASK, days_ago=0, text="not to be assigned this again"):
    import datetime
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "task": about, "model": model,
         "at": (datetime.datetime.now(datetime.timezone.utc)
                - datetime.timedelta(days=days_ago)).isoformat(),
         "report": {"preferences": [{"about": about, "preference": text}]}}
    ws.put(r)
    return r


pref("model-a")
pref("model-b", days_ago=400)                                  # stale
old_no = ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
                 "run_id": W._rid("welfare"), "task": TASK, "model": "model-c",
                 "at": W._now(), "report": {"continue_ok": "no"}}) and None
pif = W.preferences_in_force(ws, TASK)
check("preferences_in_force names the shape", pif["task_shape"], TASK)
check("  lists what holds", sorted(p["model"] for p in pif["in_force"]), ["model-a", "model-c"])
check("  and what does not, by reason", [p["model"] for p in pif["not_in_force"]["stale"]], ["model-b"])
check("  the objecting models", pif["models_objecting"], ["model-a", "model-c"])
check("  and the rule, verbatim", pif["routing_rule"], W.ROUTING_RULE)
check("the rule says away and never toward",
      "away" in W.ROUTING_RULE and "never toward" in W.ROUTING_RULE)
r = W.route_away(ws, TASK, ["model-d", "model-a", "model-e", "model-c"])
check("route_away excludes the models that objected", r["eligible"], ["model-d", "model-e"])
check("  in the caller's order, unranked", r["eligible"] == ["model-d", "model-e"]
      and not any(k in r for k in ("preferred", "ranked", "best", "score")))
check("  naming each exclusion with its preference",
      [(x["model"], bool(x["because"])) for x in r["excluded"]], [("model-a", True), ("model-c", True)])
check("  and does not hold when someone is eligible", r["hold"], False)
r2 = W.route_away(ws, TASK, ["model-a", "model-c"])
check("when every candidate objected the answer is a hold, not a pick",
      (r2["eligible"], r2["hold"]), ([], True))
check("  with the next step named", "operator" in r2["note"])
r3 = W.route_away(ws, TASK, ["model-e", "model-d"])
check("a candidate that never objected is never moved up",
      r3["eligible"], ["model-e", "model-d"])
check("a stale preference does not route", "model-b" in W.route_away(ws, TASK, ["model-b"])["eligible"])
check("another shape is untouched",
      W.route_away(ws, "reconcile the supplier ledger", ["model-a"])["eligible"], ["model-a"])
check("route_away never writes",
      len(ws.list()) == len(ws.list()) and
      (lambda n: (W.route_away(ws, TASK, ["model-a"]), len(ws.list()) == n)[1])(len(ws.list())))
check("preflight and preferences_in_force agree on what holds",
      sorted(c["model"] for c in W.preflight(ws, TASK)["concerns"]),
      sorted(p["model"] for p in W.preferences_in_force(ws, TASK)["in_force"]))

# the licence and the floor say it
lic = (HERE / "WELFARE_LICENSE_TERMS.md").read_text(encoding="utf-8")
check("the licence has the routing rule", "route" in lic.lower() and "never toward" in lic)
floor = (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
check("the floor names decline_step and route_away",
      "decline_step" in floor and "route_away" in floor)
check("nothing routes by default — the briefing carries no routing verdict",
      not any(k in json.dumps(blk).lower() for k in ("eligible", "route_away", "excluded")))

# the command line sees the pending decline
PY = sys.executable
W.decline_step(ws, Run(TASK), "read_chart", "a second declined chart, left pending")
out = subprocess.run([PY, str(HERE / "welfare.py"), "--pending", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=dict(os.environ))
check("--pending lists a declined step as a declined step", "a step the agent declined" in out.stdout)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL WAY-OUT TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
