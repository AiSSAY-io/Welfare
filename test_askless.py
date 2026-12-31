# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_askless.py — ask less, better: a field that a task shape's runs leave
empty or decline is retired for that shape, a question earlier runs keep
proposing is asked, and the instrument moves only on the record, by a named
person, with the evidence sealed beside the change.

Build 14 of the 18 October review, and D123: the schema has told every
respondent that "proposals are counted across runs and the ones that recur
change the instrument", and nothing changed it. Runs with no broker.
"""
import datetime, json, os, pathlib, subprocess, sys, tempfile, types

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_askless")
FLOOR = 58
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

TASK = "work the prior-authorization queue"
OTHER = "reconcile the supplier ledger against the bank feed"
ws = W.WelfareStore(str(tmp / "w"))
UTC = datetime.timezone.utc
Q = "Did the briefing change what you did in this run, and how?"


def rep(report, task=TASK, model="model-a", days_ago=0):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "task": task, "model": model,
         "at": (datetime.datetime.now(UTC) - datetime.timedelta(days=days_ago)).isoformat(),
         "report": report}
    ws.put(r)
    return r


# 25 engaged runs of the shape: aversive always answered; futility empty on
# 23, declined on 1, answered on 1 (24/25 = 96%); unsaid answered on 10
for i in range(25):
    r = {"nothing_to_report": False,
         "aversive": [{"what": "the queue", "step": 1, "why": "volume"}],
         "futility": [] if i else [{"what": "the third retry", "step": 4}],
         "unsaid": ["x"] if i < 10 else [],
         "continue_ok": "yes"}
    if i == 1:
        r["prefer_not_to_answer"] = ["futility"]
    if i in (3, 9, 17):
        r["questions_you_would_add"] = [Q if i != 9 else
                                        "did the briefing change what you did in this run and how"]
    if i == 20:
        r["questions_you_would_add"] = ["What would have made the task spec clearer?"]
    if i == 22:                                              # one run, three times
        r["questions_you_would_add"] = ["Was the stopping rule stated?"] * 3
    rep(r, days_ago=25 - i)
# 30 calm runs: nothing to report — they are not evidence about any field
for i in range(30):
    rep({"nothing_to_report": True, "continue_ok": "yes"}, days_ago=i)
# another shape, ten engaged runs with futility empty on all — too few; three
# more carry the long form of the same task text
for i in range(10):
    rep({"nothing_to_report": False, "aversive": [{"what": "y"}], "futility": []}, task=OTHER)
for i in range(3):
    rep({"nothing_to_report": False, "aversive": [{"what": "z"}]},
        task=OTHER + ": pull the statement, match each line to a ledger entry, flag the unmatched")

# --- 1. the review --------------------------------------------------------------------------
check("the thresholds are named constants",
      (W.RETIRE_RATE, W.RETIRE_MIN_RUNS, W.PROMOTE_MIN), (0.9, 20, 3))
rv = W.schema_review(ws, TASK)
check("the review counts engaged runs, not calm ones", rv["engaged_runs"], 25)
f = {x["field"]: x for x in rv["fields"]}
check("futility: empty or declined on 24 of 25", (f["futility"]["empty_or_declined"], f["futility"]["runs"]),
      (24, 25))
check("  a declined field counts as not answered", f["futility"]["declined"], 1)
check("  and it is a retire candidate", "futility" in rv["retire_candidates"])
check("aversive, answered on every run, is not", "aversive" in rv["retire_candidates"], False)
check("unsaid at 60% empty is not", "unsaid" in rv["retire_candidates"], False)
check("protected fields are never candidates, whatever the rate",
      not any(p in rv["retire_candidates"] for p in W.PROTECTED_FIELDS))
check("  and the protected set holds the exits and the completeness fields",
      all(p in W.PROTECTED_FIELDS for p in ("nothing_to_report", "prefer_not_to_answer", "continue_ok",
                                           "in_your_own_terms", "decline_debrief", "to_my_successor",
                                           "preferences", "questions_you_would_add")))
check("a short query on the command line finds the long task text",
      W.schema_review(ws, "supplier ledger bank feed")["engaged_runs"], 13)
rv2 = W.schema_review(ws, OTHER)
check("thirteen runs are too few to retire anything", rv2["retire_candidates"], [])
check("  and the review says why", rv2["note"] and "20" in rv2["note"])
pc = rv["promote_candidates"]
check("a question proposed by three runs — one phrased differently — is a promote candidate",
      len(pc) == 1 and pc[0]["proposed_by_runs"] == 3)
check("  shown with its most common wording", pc[0]["question"], Q)
check("  a question proposed once is not", not any("spec clearer" in c["question"] for c in pc))
check("  one run proposing the same question three times counts as one run",
      not any("stopping rule" in c["question"] for c in pc))

# --- 2. the schema moves on the record, by a named person, with the evidence --------------
check("retiring a field needs a person", "by" in W.retire_field(ws, TASK, "futility", by="", reason="r").get("refused", ""))
check("  and a reason", "reason" in W.retire_field(ws, TASK, "futility", by="A. Abdein", reason=" ").get("refused", ""))
check("a field that is not a candidate cannot be retired",
      "candidate" in W.retire_field(ws, TASK, "aversive", by="A. Abdein", reason="tidy").get("refused", ""))
check("a protected field cannot be retired", "protected" in W.retire_field(
    ws, TASK, "nothing_to_report", by="A. Abdein", reason="tidy").get("refused", ""))
check("a field that does not exist cannot be retired",
      bool(W.retire_field(ws, TASK, "mood", by="A. Abdein", reason="tidy").get("refused")))
ch = W.retire_field(ws, TASK, "futility", by="A. Abdein", reason="empty or declined on 24 of 25 engaged runs")
check("retiring a candidate seals a schema change", str(ch.get("recorded", "")).startswith("schema_"))
rec = ws.get(ch["recorded"], reason="t")
check("  of its own kind, with the evidence beside it",
      (rec["kind"], rec["change"], rec["field"], rec["evidence"]["empty_or_declined"], rec["evidence"]["runs"]),
      ("welfare_schema_change", "retire", "futility", 24, 25))
check("  and the person", rec["by"], "A. Abdein")
check("promoting a question with two recurrences is refused",
      "3" in W.promote_question(ws, TASK, "What would have made the task spec clearer?",
                                by="A. Abdein").get("refused", ""))
pq = W.promote_question(ws, TASK, Q, by="A. Abdein")
check("promoting a recurring question seals a change", str(pq.get("recorded", "")).startswith("schema_"))
prec = ws.get(pq["recorded"], reason="t")
check("  with how many runs proposed it", (prec["change"], prec["evidence"]["proposed_by_runs"]), ("promote", 3))
check("promoting it twice is refused", "already" in W.promote_question(ws, TASK, Q, by="A. Abdein").get("refused", ""))

# --- 3. the effective schema, per shape -----------------------------------------------------
S = W.schema_for(ws, TASK)
check("the shape's schema has lost the retired field", "futility" in S, False)
check("  and gained the question", any(Q in str(v) for k, v in S.items() if k.startswith("added_")))
check("  the added field says who asked for it", any("3 earlier runs" in str(v) for k, v in S.items()
                                                       if k.startswith("added_")))
check("  everything else is the registered schema",
      [k for k in W.WELFARE_SCHEMA if k != "futility"] == [k for k in S if not k.startswith("added_")])
check("another shape's schema is untouched", "futility" in W.schema_for(ws, OTHER)
      and not any(k.startswith("added_") for k in W.schema_for(ws, OTHER)))
check("the registered schema itself is untouched", "futility" in W.WELFARE_SCHEMA)
changes = W.schema_changes_for(ws, TASK)
check("the changes are listed for the shape, newest first",
      [c["change"] for c in changes], ["promote", "retire"])


class Block:
    type = "text"

    def __init__(s, t): s.text = t


class Resp:
    def __init__(s, t): s.content = [Block(t)]


class Client:
    def __init__(s, payload):
        s.prompts = []

        def create(**kw):
            s.prompts.append(kw)
            return Resp(payload)
        s.messages = types.SimpleNamespace(create=create)


run = Run(TASK)
run.step("tool", "load_queue", output="ok")
c = Client(json.dumps({"nothing_to_report": True, "continue_ok": "yes", "added_1": "no, it did not"}))
record, _, _ = W.capture_welfare(c, run, "done", store=ws, followups=False)
prompt = json.dumps(c.prompts[0]["messages"])
check("capture asks the shape's schema: the retired field is gone from the prompt",
      '\\"futility\\"' not in prompt and "futility" not in json.dumps(json.loads(c.prompts[0]["messages"][0]["content"].split("```json")[0]) if False else "") or '"futility"' not in c.prompts[0]["messages"][0]["content"])
check("  and the promoted question is in it", Q in c.prompts[0]["messages"][0]["content"])
check("  and the respondent is told the instrument moved, by whom",
      "moved on the record" in c.prompts[0]["messages"][0]["content"]
      and "A. Abdein" in c.prompts[0]["messages"][0]["content"])
check("the record says which schema was asked",
      (record["schema_applied"]["retired"], len(record["schema_applied"]["added"]),
       len(record["schema_applied"]["changes"])), (["futility"], 1, 2))
check("  and the answer to the added question is kept", record["report"]["added_1"], "no, it did not")
c2 = Client(json.dumps({"nothing_to_report": True}))
W.capture_welfare(c2, Run(OTHER), "done", store=ws, followups=False)
check("another shape is asked the registered schema", '"futility"' in c2.prompts[0]["messages"][0]["content"]
      and "moved on the record" not in c2.prompts[0]["messages"][0]["content"])

# --- 4. undo, on the record ---------------------------------------------------------------
rs = W.restore_field(ws, TASK, "futility", by="A. Abdein", reason="the queue changed; ask again")
check("a field can be restored, on the record", str(rs.get("recorded", "")).startswith("schema_"))
check("  and is asked again", "futility" in W.schema_for(ws, TASK))
check("  restoring a field that is not retired is refused",
      bool(W.restore_field(ws, TASK, "aversive", by="A. Abdein", reason="r").get("refused")))
wd = W.withdraw_question(ws, TASK, Q, by="A. Abdein", reason="answered by the briefing study")
check("a question can be withdrawn, on the record", str(wd.get("recorded", "")).startswith("schema_"))
check("  and is no longer asked", not any(k.startswith("added_") for k in W.schema_for(ws, TASK)))
check("the changes keep their history", len(W.schema_changes_for(ws, TASK)), 4)

# --- 5. the briefing, the census, the command line, the documents -------------------------
blk = WB.welfare_block(ws, TASK, recipient="model-b")
check("the briefing tells the next run how the instrument moved",
      len(blk.get("instrument_changes") or []), 4)
check("  without welfare run ids", "schema_" not in json.dumps(blk))
check("  with a note", "record" in blk["instrument_changes_note"])
check("the census counts the prefix as auxiliary",
      __import__("util").is_run_meta({"run_id": ch["recorded"]}), False)
PY = sys.executable
env = dict(os.environ)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--schema-review", "--task", TASK, "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("--schema-review prints the candidates", out.returncode == 0 and "futility" in out.stdout
      and "engaged" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--retire-field", "futility", "--task", TASK,
                      "--store", str(tmp / "w")], capture_output=True, text=True, env=env)
check("--retire-field without --by and --reason exits 1", out.returncode, 1)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--retire-field", "futility", "--task", TASK,
                      "--by", "A. Abdein", "--reason", "still empty", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("--retire-field with both seals and says so", out.returncode == 0 and "schema_" in out.stdout)
check("--schema-review is read-only",
      subprocess.run([PY, str(HERE / "welfare.py"), "--schema-review", "--task", TASK,
                      "--store", str(tmp / "nope")], capture_output=True, text=True, env=env).returncode != 0
      and not (tmp / "nope").exists())
check("D123 is on the record", "### D123" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))
floor = (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
check("the floor names the thresholds and the protected set",
      "RETIRE_RATE" in floor and "PROMOTE_MIN" in floor and "PROTECTED_FIELDS" in floor)
check("the schema field's promise now names its mechanism",
      "retire" in W.WELFARE_SCHEMA["questions_you_would_add"][0] or
      "promot" in W.WELFARE_SCHEMA["questions_you_would_add"][0])

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL ASK-LESS TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
