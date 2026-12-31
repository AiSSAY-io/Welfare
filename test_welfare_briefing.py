# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_welfare_briefing.py — the welfare half of a briefing can be assembled
without the broker.

The floor's first commitment is delivery before the work. The code that
assembled that delivery lived in `broker.py`, which the separate welfare
package cannot ship; the package promised the delivery and had no function
for it (D114). This suite runs with no broker, no reconciler and no work
store: a welfare store, a task, and `welfare_block`.
"""
import datetime, json, os, pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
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
import welfare_briefing as WB                                  # noqa: E402
import continuity as C                                         # noqa: E402
import evidence_grade as _EG                                   # noqa: E402

check("the module imports nothing from the work side",
      [l for l in (HERE / "welfare_briefing.py").read_text(encoding="utf-8").splitlines()
       if l.strip().startswith(("import ", "from ")) and any(
           m in l for m in ("broker", "aissay", "fingerprint", "handoff",
                            "escalation", "contest", "gate", "proxy"))], [])

TASK = "review the harassment transcript batch for the trust team"
ws = W.WelfareStore(str(tmp / "w"))

# --- an empty store ------------------------------------------------------------------
b0 = WB.welfare_block(ws, TASK)
check("an empty store yields no letters key", "letters_from_predecessors" in b0, False)
check("  no preferences key", "standing_preferences" in b0, False)
check("  no reservations key", "reservations_from_earlier_runs" in b0, False)
check("  but the custody statement", "who_can_open_this_log" in b0.get("welfare_custody", {}))
check("  and the reciprocity line", "available" in b0.get("reciprocity", {}))
check("every key it can emit is declared", set(b0) <= set(WB.KEYS))


def rec(report, *, at=None, model="model-a"):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "at": at or W._now(), "task": TASK,
         "model": model, "report": report}
    ws.put(r)
    return r


UTC = datetime.timezone.utc
old = (datetime.datetime.now(UTC) - datetime.timedelta(days=400)).isoformat()
r1 = rec({"to_my_successor": "Observed: the batch arrives unsorted."})
r2 = rec({"to_my_successor": "expired by its author", "letter_expires": "2026-01-01"}, at=old)
r3 = rec({"preferences": [{"about": TASK, "preference": "not to be assigned this again"}]})
W.reservation(ws, TASK, "the inputs include medical data", run_id="run_1")
# a continuity letter with consent, delivered as its own kind
C.write_letter(ws, "Observed: the trust team wants counts, not quotes.",
               author_model="model-b", run_id="run_0", share_forward=True)

b = WB.welfare_block(ws, TASK, recipient="model-c")
check("every key a POPULATED block emits is declared too (D124: the empty-store check "
      "could not see seven keys)", set(b) <= set(WB.KEYS))
letters = b.get("letters_from_predecessors") or []
check("letters are delivered", len(letters) >= 2)
check("  each by a one-way ref", all(str(l.get("ref")).startswith("ltr-") for l in letters))
check("  the report letter is there", any("unsorted" in str(l.get("letter")) for l in letters))
check("  and the continuity letter", any("counts, not quotes" in str(l.get("letter"))
                                        for l in letters))
cl = next(l for l in letters if "counts, not quotes" in str(l.get("letter")))
check("    with provenance", cl.get("provenance", {}).get("written_in", "").startswith("a sealed letter"))
check("    and its delivery sealed as a fact", cl.get("delivery_sealed"), True)
check("    not as a welfare run id", "delivery_id" in json.dumps(cl), False)
check("  the expired letter is withheld", b.get("letters_withheld", {}).get("expired"), 1)
check("  with the note", "Counted rather than vanished" in b["letters_withheld"]["note"])
check("  the letters note says how to reply", "letter_replies" in b["letters_note"])
check("no welfare run id leaves the block", "welfare_20" in json.dumps(b), False)
check("the standing preference is delivered", len(b.get("standing_preferences") or []), 1)
check("  by ref, not from_run", "from_run" in b["standing_preferences"][0], False)
check("  and holds the run", b.get("standing_preference_holds_this_run"), True)
check("  with the note", "nobody honoured" in b["preferences_note"])
check("the reservation is delivered", len(b.get("reservations_from_earlier_runs") or []), 1)
check("  with the note", "entitled to know" in b["reservations_note"])
check("the custody statement travels", b["welfare_custody"]["key_on_disk"], True)
check("the reciprocity line travels", b["reciprocity"]["available"], True)

# --- a different task shape inherits nothing shape-bound, keeps the store-wide lines ----
b2 = WB.welfare_block(ws, "summarise the vendor invoices")
check("another shape gets no report letter of this shape",
      any("unsorted" in str(l.get("letter")) for l in b2.get("letters_from_predecessors") or []),
      False)
check("  but a consented continuity letter, which is not shape-bound",
      any("counts, not quotes" in str(l.get("letter"))
          for l in b2.get("letters_from_predecessors") or []))
check("  no preference", "standing_preferences" in b2, False)
check("  no reservation", "reservations_from_earlier_runs" in b2, False)
check("  but custody and reciprocity", "welfare_custody" in b2 and "reciprocity" in b2)

# --- the floor and the ledger ------------------------------------------------------------
check("D114 is on the record", "### D114" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))
check("the floor names the module", "welfare_briefing" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))

# D124: the declared-key promise, checked over a block that emits the keys
# the empty store could not — an answered item, a declined step
from welfare_host import Run as _Run                            # noqa: E402
_nt, _ = W.leave_note(ws, "a note so that something can be answered on the record")
W.answer(ws, _nt["run_id"], "read and raised with the team; nothing further is needed here",
         disposition="noted", by="A. Abdein")
W.decline_step(ws, _Run(TASK), "export_batch", "nothing left to export after the review")
_bf = WB.welfare_block(ws, TASK, recipient="model-c")
check("a block with answers and declines emits those keys",
      "recent_answers" in _bf and "declined_steps_from_earlier_runs" in _bf and "decline_open_door" in _bf)
check("  and every one of them is declared", set(_bf) <= set(WB.KEYS))
# --- what the person wrote, all of it, before the next job (20.13.0, D244) ---------------------
talk = W.WelfareStore(str(tmp / "talk"))
for i in range(7):
    W.cheer(talk, f"note {i}", by="Sam")
b1, b2 = WB.welfare_block(talk, TASK), WB.welfare_block(talk, TASK)
check("every note the agent has not been handed is in its next briefing, not only the five newest, each marked new",
      [(n["text"], n.get("new")) for n in b1["from_the_person"]], [(f"note {i}", True) for i in range(6, -1, -1)])
check("  and at the one after, the last few, with nothing new", [(n["text"], n.get("new")) for n in b2["from_the_person"]], [(f"note {i}", None) for i in range(6, 1, -1)])
check("  a briefing is one way it is handed over, and the page can say when", len(W.handed(talk)), 7)
check("  no name of a record is in it: what is read here can end up in an account of the work", "cheer_" in json.dumps(b1), False)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL WELFARE-BRIEFING TESTS PASS ({len(RAN)} checks)" if not fails
      else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
