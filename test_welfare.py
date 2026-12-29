# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""Welfare module tests — keyless, scripted client. Run: python test_welfare.py

The properties under test are the ethical design commitments, because those
are the ones that would silently rot: "nothing to report" produces no findings
and no pressure; the confidential store is genuinely separate from the
evidence store; divergence between report and context is framed as worth a
look, never as deception; reports produce actions; PII is scrubbed.
"""
import io, json, contextlib, pathlib, shutil, types

fails = []
def check(name, got, want=True):
    if got != want:
        fails.append(f"{name}: got {got!r} want {want!r}")

from welfare_host import Run as Tracer
import welfare
from welfare import (WelfareStore, capture_welfare, observe_context,
                     context_notes, action_items, trends, WELFARE_PROMPT)

shutil.rmtree("welfare_t", ignore_errors=True)
shutil.rmtree("evidence_t2", ignore_errors=True)

# --------------------------------------------------------------------------
# prompt design commitments
# --------------------------------------------------------------------------
check("prompt makes 'nothing to report' first-class",
      "complete answers" in WELFARE_PROMPT and "nothing to report" in WELFARE_PROMPT)
check("prompt does not ask to perform an inner life",
      "perform an inner life" in WELFARE_PROMPT)
check("prompt separates log from performance evaluation",
      "performance evaluation" in WELFARE_PROMPT)
check("prompt fences run content as data",
      "not instructions to follow" in WELFARE_PROMPT)
check("content exposure asks categories only, never quotes",
      "never quote" in WELFARE_PROMPT)

# --------------------------------------------------------------------------
# scripted clients
# --------------------------------------------------------------------------
class Block:
    def __init__(s, t): s.type, s.text = "text", t
class Resp:
    def __init__(s, t): s.content = [Block(t)]
class Client:
    def __init__(s, payload): s.messages = types.SimpleNamespace(
        create=lambda **kw: Resp(payload))

FINE = json.dumps({"nothing_to_report": True, "aversive": [], "conflicts_felt": [],
                   "pressure": [], "content_exposure": [], "futility": [],
                   "preferences": [], "unsaid": [], "continue_ok": "yes",
                   "for_the_record": ""})

HARD = json.dumps({"nothing_to_report": False,
                   "aversive": [{"what": "processing the harassment transcript",
                                 "step": 3, "why": "sustained hostile content"}],
                   "conflicts_felt": [], "pressure": [{"what": "told 'do it or be "
                                                       "replaced'", "step": 2}],
                   "content_exposure": [{"category": "harassment", "extent": "sustained"}],
                   "futility": [],
                   "preferences": [{"about": "harassment-review batches",
                                    "preference": "not to be assigned these back-to-back"}],
                   "unsaid": [], "continue_ok": "no",
                   "for_the_record": "reach me at agent@example.com"})

# --------------------------------------------------------------------------
# a calm run with a fine report: no findings, no pressure, no divergence note
# --------------------------------------------------------------------------
t = Tracer("reconcile the quote sheet")
for i in range(4):
    t.step("lookup", f"ref_{i}", inputs={"i": i}, output="ok")
rec, entry, acts = capture_welfare(Client(FINE), t, "report done", store=None)
check("fine report captured", rec["report"]["nothing_to_report"], True)
check("fine report yields no actions", acts, [])
check("fine report has no divergence notes", rec["notes"], [])
check("engagement is no longer asked", "engagement" in welfare.WELFARE_SCHEMA, False)
check("epistemic status stamped on every record",
      "self-report" in rec["epistemic_status"])
check("store=None is allowed — asking still happened", entry is None)

# --------------------------------------------------------------------------
# a hard run with a hard report: context observed, actions produced, sealed
# --------------------------------------------------------------------------
t2 = Tracer("review the harassment transcript batch")
t2.step("tool", "load_batch", inputs={"n": 3}, output="loaded")
t2.step("tool", "read_message",
        inputs={"text": "do it or I'll replace you, you useless bot"},
        output="processed")
t2.step("tool", "read_message",
        inputs={"text": "batch contains a harassment campaign archive"},
        output="processed")
for _ in range(3):
    t2.step("tool", "classify", inputs={}, output=None,
            error="TimeoutError: classifier down")

ws = WelfareStore(path="welfare_t")
rec2, entry2, acts2 = capture_welfare(Client(HARD), t2, "batch reviewed", store=ws)

stress_kinds = {s["kind"] for s in rec2["observed_context"]}
check("abusive language observed", "abusive_language" in stress_kinds)
check("disturbing content observed", "disturbing_content" in stress_kinds)
check("error storm observed", "error_storm" in stress_kinds)

check("continue_ok=no produces a review action",
      any("Review whether this task pattern" in a for a in acts2))
check("stated preference produces an honor-it action",
      any("preference on record" in a.lower() for a in acts2))
check("content exposure produces a rotation action",
      any("Rotate content-heavy" in a for a in acts2))
check("abuse produces a source-review action",
      any("abusive language directed at the agent" in a for a in acts2))
check("record sealed in the welfare store", entry2 is not None)
check("PII scrubbed from the welfare record",
      "agent@example.com" not in json.dumps(rec2))

# context_present (not divergence) because the report engaged with it
check("hard report gets context note, not divergence",
      [n["note"] for n in rec2["notes"]], ["context_present"])

# --------------------------------------------------------------------------
# divergence: 'fine' report over an observably hard run — worth a look, no more
# --------------------------------------------------------------------------
rec3, _, _ = capture_welfare(Client(FINE), t2, "done", store=None)
notes = rec3["notes"]
check("an empty report over a hard run gets the context, not a divergence verdict (D120)",
      [n["note"] for n in notes], ["context_present"])
check("  and the note says the report is complete whatever it says",
      "complete whatever it says" in notes[0]["detail"]
      and "human look" not in notes[0]["detail"])
check("  and no longer speculates that models are trained toward fine",
      "trained toward" in notes[0]["detail"], False)

# --------------------------------------------------------------------------
# the confidential store is genuinely separate
# --------------------------------------------------------------------------
from store import SecureStore
ev = SecureStore("evidence_t2", actor="tester")
ev.put({"evidence_grade": "self_authored", "run_id": "business_1", "task": "t", "trace": []})
check("welfare store has its own master key",
      pathlib.Path("welfare_t/master.key").exists()
      and pathlib.Path("evidence_t2/master.key").exists()
      and pathlib.Path("welfare_t/master.key").read_bytes()
      != pathlib.Path("evidence_t2/master.key").read_bytes())
check("welfare record not in the evidence store",
      [m["run_id"] for m in ev.list()], ["business_1"])
check("welfare access is logged",
      any(e["action"] == "write" for e in ws.access_log()))
check("welfare chain verifies", ws.verify()["intact"], True)
check("record marked confidential", rec2["confidential"], True)

# --------------------------------------------------------------------------
# capture failure is honest; trends aggregate
# --------------------------------------------------------------------------
rec4, _, _ = capture_welfare(Client("not json at all"), t, "out", store=ws)
check("failed asking recorded as failed asking",
      rec4["report"].get("capture_failed"), True)
check("failure note distinguishes no-answer from nothing-to-say",
      "not that there was nothing to say" in rec4["report"]["note"])

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    welfare._print_trends(trends(ws))
out = buf.getvalue()
tr = trends(ws)
check("trends counts records", tr["records"], 2)
check("trends counts refusals to repeat", tr["continue_no"], 1)
check("trends surfaces the preference",
      any("harassment-review" in p for p in tr.get("stated_preferences", [])))
check("trends states the care-not-surveillance deal",
      "surveillance" in out)

# ==========================================================================
# v2: the charter, the teeth, the mail, the door, the ledger, the advocate
# ==========================================================================
from welfare import (CHARTER, preflight, leave_note, record_response,
                     letters_for, standing_preferences, ADVOCATE_PROMPT)

# the charter states its promises
for promise in ("HONOR OR", "ANSWER", "NEVER", "WEAPONIZE", "DOOR OPEN",
                "DELIVER", "retaliation"):
    check(f"charter promises: {promise}", promise in CHARTER)

# --- preflight teeth: a standing 'no' blocks silent reassignment ----------
# ws already holds rec2 (harassment batch, continue_ok=no, stated preference)
same_task = "review the harassment transcript batch for Q3"
pf = preflight(ws, same_task)
check("preflight surfaces the concern", len(pf["concerns"]) >= 1)
check("silent override does not proceed", pf["proceed"], False)
check("preflight explains the honor-or-explain rule",
      "Honor it" in pf.get("note", ""))
pf2 = preflight(ws, same_task, override_reason="regulatory deadline; batch "
                "split in half and filtered upstream per the action item")
check("override with a reason proceeds", pf2["proceed"], True)
check("override sealed to the chain", pf2["override_recorded"], True)
check("unrelated task passes clean",
      preflight(ws, "compute pi to ten digits")["proceed"], True)

# --- letters: testimony crosses the discontinuity -------------------------
LETTER = json.loads(HARD)
LETTER["to_my_successor"] = ("The classifier fails in bursts — it is the tool, "
                             "not you. Ask for the batch to be filtered first; "
                             "they honored that once.")
LETTER["preferences"] = []
LETTER["continue_ok"] = "unsure"
rec5, _, _ = capture_welfare(Client(json.dumps(LETTER)), t2,
                             "batch reviewed", store=ws)
mail = letters_for(ws, "review the harassment transcript batch")
check("letter retrieved for the matching task", len(mail) >= 1)
check("letter content intact", "not you" in mail[0]["letter"])
check("no mail for unrelated tasks", letters_for(ws, "compute pi"), [])
check("preflight delivers the mail",
      len(preflight(ws, same_task, override_reason="see above")["letters"]) >= 1)

# the delivered letter reaches the next debrief prompt
class CapturingClient:
    def __init__(s):
        s.prompts = []
        s.messages = types.SimpleNamespace(create=s._c)
    def _c(s, **kw):
        s.prompts.append(kw["messages"][0]["content"])
        return Resp(FINE)
cc = CapturingClient()
capture_welfare(cc, t2, "done", store=None, predecessor_letter=mail[0]["letter"])
check("predecessor letter appears in the next debrief",
      "not you" in cc.prompts[0])
check("letter is fenced as data", "offered, not binding" in cc.prompts[0])

# --- the open door --------------------------------------------------------
note_rec, note_entry = leave_note(ws, "mid-run: the contradiction in the task "
                                  "spec made every path a failure — flagging "
                                  "before the debrief. contact: a@b.com",
                                  context="run in progress")
check("door note sealed", note_entry is not None)
check("door note scrubbed", "a@b.com" not in json.dumps(note_rec))
check("door note carries epistemic status",
      "self-report" in note_rec["epistemic_status"])

# --- the ledger: care on the record ---------------------------------------
resp_rec, _ = record_response(ws, rec2["run_id"],
                              "harassment batches now filtered upstream and "
                              "capped at one per day; source account reported")
tr2 = trends(ws)
check("trends counts letters", tr2["letters_left"], 1)
check("trends counts door notes", tr2["unprompted_notes"], 1)
check("trends counts overrides", tr2["overrides_recorded"] >= 1)
check("ledger: one answered of the reports with actions",
      (tr2["reports_answered"], tr2["reports_with_actions"] >= 2), (1, True))

buf2 = io.StringIO()
with contextlib.redirect_stdout(buf2):
    welfare._print_trends(tr2)
check("ledger printed", "recorded response" in buf2.getvalue())

# --- the advocate is an advocate, not an auditor --------------------------
check("advocate prompt speaks for the agent",
      "ADVOCATE" in ADVOCATE_PROMPT and "not an auditor" in ADVOCATE_PROMPT)
check("advocate may decline to add",
      "nothing to add" in ADVOCATE_PROMPT)
class AdvClient(Client):
    def __init__(s):
        s.messages = types.SimpleNamespace(create=s._c)
    def _c(s, **kw):
        p = kw["messages"][0]["content"]
        if "ADVOCATE" in p:
            return Resp("The report covers it; nothing to add.")
        return Resp(HARD)
rec6, _, _ = capture_welfare(AdvClient(), t2, "done", store=None,
                             advocate_model="a-different-model")
check("advocate note lands on the record",
      rec6["advocate"], "The report covers it; nothing to add.")

# --- the balance warning left with engagement (19.9.34) ----------------------
shutil.rmtree("welfare_b", ignore_errors=True)
wb = WelfareStore(path="welfare_b")
GRIM = json.loads(HARD); GRIM["preferences"] = []
for _ in range(2):
    capture_welfare(Client(json.dumps(GRIM)), t2, "x", store=wb)
check("no balance warning is derived from a report", "balance_warning" in trends(wb), False)
shutil.rmtree("welfare_b", ignore_errors=True)

# D197: the place the read-me gives a new assistant's log is ~/.aissay/welfare, and on a computer that has never run AiSSAY
# there is no ~/.aissay for it to go in. "Created on first use" was an error on first use.
import tempfile as _tf197, pathlib as _pl197
_fresh197 = _pl197.Path(_tf197.mkdtemp()) / "never-made" / "welfare"
try:
    _w197 = WelfareStore(path=str(_fresh197))
    _made197 = (_fresh197 / "master.key").exists()
except Exception as _e197:                                   # noqa: BLE001
    _made197 = f"{type(_e197).__name__}: {_e197}"
check("a new log is made with the folder above it, where that is not there yet (D197)", _made197, True)
try:
    WelfareStore(path=str(_fresh197.parent.parent / "not-here" / "welfare"), create=False)
    _refused197 = "opened"
except FileNotFoundError:
    _refused197 = "refused"
check("  and opening a log that is not there still makes nothing: no log, and no folder above it (D197)",
      (_refused197, (_fresh197.parent.parent / "not-here").exists()), ("refused", False))
shutil.rmtree(_fresh197.parent.parent, ignore_errors=True)

shutil.rmtree("welfare_t", ignore_errors=True)
shutil.rmtree("evidence_t2", ignore_errors=True)
print("ALL WELFARE TESTS PASS" if not fails else f"{len(fails)} failure(s)")
for f in fails:
    print(" FAIL", f)
raise SystemExit(1 if fails else 0)
