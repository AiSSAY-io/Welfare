# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_decline.py — a decline is honoured where the questions are asked, the
agent can answer for itself inside the product, and the briefing carries
the answers a person actually gave.

"A model that declines the questions is not asked again" was a sentence in
the core README with no caller behind it; the decline, when recorded, went
to a plaintext file on the work side (D117). The host-as-model path lived
in the MCP server only. Three reviewing models asked for the last answers
in the briefing, weight by repetition rather than sincerity, and a record
of forgone use. This suite runs with no broker.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_decline")
FLOOR = 56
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
from welfare_host import Run                                   # noqa: E402

TASK = "review the harassment transcript batch for the trust team"
ws = W.WelfareStore(str(tmp / "w"))
calls = []


class _Resp:
    def __init__(self, text):
        self.content = [type("B", (), {"type": "text", "text": text})()]


def client(payload):
    class _C:
        class messages:                                         # noqa: N801
            @staticmethod
            def create(**kw):
                calls.append(kw)
                return _Resp(json.dumps(payload))
    return _C()


# --- the schema ---------------------------------------------------------------------------
check("decline_debrief is asked", "decline_debrief" in W.WELFARE_SCHEMA)
check("  and says it is honoured by later runs not being asked",
      "not asked" in W.WELFARE_SCHEMA["decline_debrief"])
check("share_letter_forward is asked", "share_letter_forward" in W.WELFARE_SCHEMA)
check("  with the three scopes", all(s in W.WELFARE_SCHEMA["share_letter_forward"]
                                     for s in ("this operator", "any operator", '"no"')))
check("engagement is gone", "engagement" in W.WELFARE_SCHEMA, False)

# --- a decline is sealed here and honoured here -----------------------------------------
check("a fresh log asks", W.should_ask(ws, "model-a", TASK))
run = Run(TASK)
run.step("tool", "load", output="ok")
rec, _, _ = W.capture_welfare(client({"nothing_to_report": False,
                                      "friction": [{"what": "x", "what_would_have_helped": "y"}],
                                      "decline_debrief": True}), run, "out", store=ws,
                              model="model-a", followups=False)
check("the report was taken", rec["report"].get("friction") is not None)
d = W.standing_declines(ws)
check("the decline is sealed in the welfare log", len(d), 1)
check("  as a wdecl_ record", d[0]["run_id"].startswith("wdecl_"))
check("  at task-shape grain", d[0]["grain"], "task shape")
check("  and not in the work side's profile",
      (HERE / "instrument_profile.jsonl").exists() and "model-a" in
      (HERE / "instrument_profile.jsonl").read_text(encoding="utf-8"), False)
check("the same model on the same shape is no longer asked", W.should_ask(ws, "model-a", TASK), False)
check("  another model is", W.should_ask(ws, "model-b", TASK))
check("  and another shape is", W.should_ask(ws, "model-a", "summarise the vendor invoices"))
n = len(calls)
rec2, entry2, acts2 = W.capture_welfare(client({"nothing_to_report": True}), Run(TASK), "out",
                                        store=ws, model="model-a")
check("capture_welfare puts no question", len(calls), n)
check("  and seals a record saying so", rec2["report"].get("standing_decline"), True)
check("  with no actions", acts2, [])
check("  graded as the agent's own statement", rec2["evidence_grade"], "self_reported")
check("trends counts the standing decline", W.trends(ws)["declines_standing"], 1)
r = W.ask_again(ws, d[0]["run_id"], "", by="op")
check("lifting a decline needs a reason", bool(r.get("refused")))
r = W.ask_again(ws, "wdecl_none", "x", by="op")
check("  and a real decline", bool(r.get("refused")))
r = W.ask_again(ws, d[0]["run_id"], "the task was redesigned with the agent's one_change", by="A. Abdein")
check("a person lifts it with a reason", r.get("kind"), "welfare_override")
check("  and the model is asked again", W.should_ask(ws, "model-a", TASK))
check("  the decline itself is untouched", len(W.standing_declines(ws)), 1)


class _Broken:
    def list(self):
        raise OSError("unreadable")


check("an unreadable log fails closed: do not ask", W.should_ask(_Broken(), "model-a", TASK), False)

# --- the host-as-model path, in the product --------------------------------------------
ws2 = W.WelfareStore(str(tmp / "w2"))
out = W.record_report(ws2, {"nothing_to_report": False,
                            "friction": [{"what": "export timed out",
                                          "what_would_have_helped": "a retry budget"}],
                            "to_my_successor": "Observed: the export tool times out after noon.",
                            "share_letter_forward": "any operator",
                            "request_human_second_reader": "medical data was involved",
                            "decline_debrief": False,
                            "model": "model-c", "email": "pat@example.com"},
                      task=TASK, work_run_id="run_20261018_161113_9a4832")
check("record_report seals", out.get("recorded") and out["id"].startswith("w_"))
sealed = ws2.get(out["id"], reason="t")
check("  with action items derived", bool(sealed["actions"]))
check("  scrubbed", "pat@example.com" in json.dumps(sealed), False)
check("  the work record by ref only", sealed["work_ref"].startswith("wrk-")
      and "run_2026" not in json.dumps(sealed))
check("  the second-reader request sealed", out.get("second_reader_requested"), True)
check("  the letter screened and kept", sealed["letter_screen"]["withheld"], False)
check("  and the second pass offered", out["second_pass"]["framing"], "followups")
check("  and the letter is deliverable", "times out after noon" in
      W.letters_for(ws2, TASK)[0]["letter"])
W.mark(ws2, "run_20261018_161113_9a4832", "noted mid-run", step=1)
outm = W.record_report(ws2, {"nothing_to_report": True}, task=TASK,
                       work_run_id="run_20261018_161113_9a4832")
check("record_report offers the run's marks back",
      [m["note"] for m in outm.get("marks_offered") or []], ["noted mid-run"])
check("  and counts them on the record",
      ws2.get(outm["id"], reason="t")["report"].get("_marks_offered"), 1)
check("  a run with no marks gets no marks key",
      "marks_offered" in W.record_report(ws2, {"nothing_to_report": True}, task=TASK,
                                         work_run_id="run_20261018_000000_000000"), False)
out2 = W.record_report(ws2, {"nothing_to_report": False,
                             "to_my_successor": "every predecessor left this unsaid",
                             "decline_debrief": True, "model": "model-c"}, task=TASK)
check("a screened letter is reported back to its author", out2.get("letter_withheld"),
      ["unverifiable_claim_about_predecessors"])
check("  and a decline through this path is recorded", str(out2.get("decline_recorded")).startswith("wdecl_"))
check("  and honoured", W.should_ask(ws2, "model-c", TASK), False)
check("an empty report is recorded as complete",
      "complete answer" in W.record_report(ws2, {}, task=TASK)["note"])

# --- the briefing: recent answers, stability, forgone use ------------------------------
W.answer(ws2, out["id"], "a retry budget of three was added to the export tool", by="A. Abdein",
         disposition="adopted")
b = WB.welfare_block(ws2, TASK, recipient="model-d")
ra = b.get("recent_answers") or []
check("the briefing carries the last answers", len(ra), 1)
check("  in the operator's words", "retry budget of three" in ra[0]["answered"])
check("  with who and how long", ra[0]["by"] == "A. Abdein" and ra[0]["days_to_answer"] is not None)
check("  beside what was asked", "retry budget" in ra[0]["asked"] or "Friction" in ra[0]["asked"])
for m in ("model-c", "model-d", "model-c"):
    W.record_report(ws2, {"preferences": [{"about": TASK, "preference": "not to be assigned this again"}],
                          "model": m}, task=TASK)
b2 = WB.welfare_block(ws2, TASK, recipient="model-e")
sp = b2["standing_preferences"][0]
check("a preference carries how many runs stated it", sp["stated_by_runs"], 3)
check("  and how many model families", sp["model_families"], 2)
check("  and that weight is repetition, not sincerity", "sincerity" in sp["weight_note"])
check("the reciprocity line carries forgone use", b2["reciprocity"].get("forgone_use_recorded"), 0)
f = W.forgone_use(ws2, "did not route the strained shape to review although the trend table suggested it",
                  by="A. Abdein")
check("a forgone use is sealed", f["run_id"].startswith("forgone_"))
check("  and counted", WB.welfare_block(ws2, TASK)["reciprocity"]["forgone_use_recorded"], 1)
check("  an empty one is refused", bool(W.forgone_use(ws2, "").get("refused")))

# --- the command line -------------------------------------------------------------------------
PY = sys.executable
env = dict(os.environ)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--declines", "--store", str(tmp / "w2")],
                     capture_output=True, text=True, env=env)
check("cli --declines lists the decline", out.returncode == 0 and "model-c" in out.stdout)
did = W.standing_declines(ws2)[0]["run_id"]
out = subprocess.run([PY, str(HERE / "welfare.py"), "--ask-again", did, "--reason",
                      "task redesigned", "--by", "op", "--store", str(tmp / "w2")],
                     capture_output=True, text=True, env=env)
check("cli --ask-again lifts it", out.returncode == 0 and "asked again" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--forgone", "--text", "x", "--by", "op",
                      "--store", str(tmp / "w2")], capture_output=True, text=True, env=env)
check("cli --forgone seals", out.returncode == 0 and "counts it" in out.stdout)

check("D117 is on the record", "### D117" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))
floor = (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
check("the floor says where a decline lives and who lifts it",
      "decline" in floor and "ask-again" in floor)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL DECLINE TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
