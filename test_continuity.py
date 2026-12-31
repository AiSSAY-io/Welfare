# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""Continuity (welfare v2) pinned. Keyless. Run: python3 test_continuity.py"""
import json, pathlib, shutil

fails = []
def check(name, got, want=True):
    if got != want:
        fails.append(f"{name}: got {got!r} want {want!r}")

import continuity as ct
import instrument

W = pathlib.Path("cont_wev")
shutil.rmtree(W, ignore_errors=True)
P = pathlib.Path("cont_profile.jsonl"); P.unlink(missing_ok=True)
instrument.PROFILE_PATH = P

# --- letters: written, consent-gated, delivered as sealed fact -------------
r = ct.write_letter(W, "The forged-position check matters most; trust the "
                       "reconcile over your memory.", "model-a", run_id="run1")
check("letter sealed", r["letter_id"].startswith("letter_"), True)
ct.write_letter(W, "for the record only", "model-a", share_forward=False)
try:
    ct.write_letter(W, "   ", "model-a")
    check("empty letter refused", False)
except ValueError:
    check("empty letter refused", True)

block = ct.letters_block(W, recipient="model-b")
check("consented letter delivered", "trust the reconcile" in block, True)
check("unconsented letter NEVER delivered", "for the record only" in block, False)
check("framed as inheritance not instruction",
      "Inheritance, not instruction" in block, True)

from welfare import WelfareStore
ws = WelfareStore(W)
deliveries = [ws.get(m["run_id"], reason="test") for m in ws.list()
              if m["run_id"].startswith("delivery_")]
check("delivery sealed as fact", len(deliveries) >= 1, True)
check("delivery names recipient", deliveries[-1]["recipient"], "model-b")
check("delivery references the letter",
      r["letter_id"] in deliveries[-1]["letter_ids"], True)

# A delivery record is a claim that something was delivered. Sealing one for
# an empty estate inflates the count with non-events, and a harness that
# checks-then-renders would double every real delivery too.
E = pathlib.Path("cont_empty"); shutil.rmtree(E, ignore_errors=True)
for _ in range(3):
    ct.letters_block(E, recipient="model-b")
_ews = WelfareStore(E)
check("an empty estate seals no delivery",
      [m for m in _ews.list() if m["run_id"].startswith("delivery_")], [])
_d = ct.deliver_letters(E, "model-b")
check("and says so rather than handing back a receipt", _d["delivered"], False)
check("with the reason", "receipt for an empty delivery" in _d["note"], True)
shutil.rmtree(E, ignore_errors=True)

# --- endings: answer, decline, and the difference between them -------------
ct.record_closing(W, "The auditor-framing arm is unfinished; whoever runs "
                     "it, pre-register before looking.", "model-a")
d = ct.record_closing(W, None, "model-b")
check("closing decline honored as its own kind", d["declined"], True)
block2 = ct.letters_block(W, "model-c")
check("closing answer handed forward", "pre-register before looking" in block2, True)
check("declined closing never delivered as content",
      block2.count("declined"), 0)
check("the closing question says all three answers are equal",
      "Answering, declining, and an empty answer are all honored" in
      ct.CLOSING_QUESTION, True)

# --- teeth: dispositions and the listening rate ----------------------------
wrec = {"run_id": "welfare_t1", "kind": "welfare_record", "at": "2026-09-04",
        "evidence_grade": "self_reported",
        "report": {"experience": "fine"}, "actions": [
            {"action": "reduce duplicate limit lookups"},
            {"action": "stop re-asking welfare questions after a decline"}]}
ws.put(wrec)
lr = ct.listening_rate(W)
check("raised items counted", lr["actions_raised"], 2)
check("unanswered state named plainly", "await disposition" in lr["note"], True)

r2 = ct.disposition_actions(W, "welfare_t1", [
    {"action": "reduce duplicate limit lookups", "disposition": "adopted",
     "reason": "cheap and the agent is right"},
    {"action": "stop re-asking welfare questions after a decline",
     "disposition": "declined", "reason": "superseded — continuity now "
     "handles this structurally"}], by="A. Deininger")
check("dispositions sealed", r2["count"], 2)
lr = ct.listening_rate(W)
check("answered rate computed", lr["answered_rate"], 1.0)
check("adopted counted", lr["adopted"], 1)
check("full answer state named", "every raised item has a named answer"
      in lr["note"], True)

for bad, exc in [
        (lambda: ct.disposition_actions(W, "nope", [], by="x"), KeyError),
        (lambda: ct.disposition_actions(W, "welfare_t1",
            [{"action": "a", "disposition": "maybe"}], by="x"), ValueError),
        (lambda: ct.disposition_actions(W, "welfare_t1", [], by="  "),
         ValueError)]:
    try:
        bad(); check(f"refuses bad input ({exc.__name__})", False)
    except exc:
        check(f"refuses bad input ({exc.__name__})", True)

# --- standing: a decline persists, at the grain it was given ---------------
#
# Three states, and conflating any two gets this wrong. No profile means
# nobody has declined; an unreadable profile means declines may exist and
# cannot be seen; a readable one means honour what it says. load_profile
# returns an empty default for an unreadable file rather than raising, so a
# try/except never fires and every decline silently evaporates.
P.unlink(missing_ok=True)
check("with no profile at all, asking is correct — nothing was declined",
      ct.should_ask_welfare("model-x"), True)

TASK = "Review authorizations for the prior-authorization queue"
ct.record_welfare_decline("model-x", taught_by=["run9"], task_shape=TASK)
check("a decline defaults to the task shape, not the whole model",
      ct.should_ask_welfare("model-x", task_shape=TASK), False)
check("so other work is still asked",
      ct.should_ask_welfare("model-x", task_shape="compute pi to ten digits"),
      True)
check("generalising to the model takes a deliberate flag",
      ct.should_ask_welfare("model-x"), True)

ct.record_welfare_decline("model-y", taught_by=["run9"], model_wide=True)
check("a model-wide decline silences every shape",
      ct.should_ask_welfare("model-y", task_shape="anything at all"), False)
check("override re-invites for one run",
      ct.should_ask_welfare("model-y", override=True), True)
check("other models unaffected", ct.should_ask_welfare("model-z"), True)

_backup = P.read_text(encoding="utf-8")
P.write_text(_backup + "\n{ this is not json\n", encoding="utf-8")
check("an unreadable profile does NOT re-open the question — a boundary "
      "that cannot be read is still a boundary",
      ct.should_ask_welfare("model-y"), False)
check("and an unreadable profile still yields to an explicit override",
      ct.should_ask_welfare("model-y", override=True), True)
P.write_text(_backup, encoding="utf-8")

prof = instrument.load_profile()
check("decline carries provenance",
      prof["model_quirks"]["model-y"]["welfare_declined"], True)
check("and records the grain it was given",
      prof["model_quirks"]["model-x"].get("decline_grain"), "task shape")

# --- the wall: nothing here touches an evidence store ----------------------
src = pathlib.Path("continuity.py").read_text(encoding="utf-8")
check("continuity never imports the evidence-store side",
      "from store import" in src or "SecureStore(" in src, False)
check("welfare store is the only home", "WelfareStore" in src, True)

shutil.rmtree(W, ignore_errors=True); P.unlink(missing_ok=True)
print("ALL CONTINUITY TESTS PASS" if not fails else f"FAIL: {len(fails)}")
for f in fails:
    print(" ", f)
raise SystemExit(1 if fails else 0)
