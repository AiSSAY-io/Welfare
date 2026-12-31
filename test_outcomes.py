# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_outcomes.py — letters with outcomes, opt-in: what later readers said of
a letter travels with it, by kind and counted; a letter that keeps misleading
stops being delivered by default; and the captured-debrief path records the
replies it has invited since the letter block was written (D122).

Build 13 of the 18 October review. No outcome data from the work record is
attached to any letter — that would join the two logs. What is attached is
successor testimony about the letter, which lives in this log. Runs with no
broker.
"""
import json, os, pathlib, sys, tempfile, types

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
FLOOR = 41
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

TASK = "reconcile the supplier ledger against the bank feed"
ws = W.WelfareStore(str(tmp / "w"))


def letter(text, model="model-a"):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "at": W._now(), "task": TASK, "model": model,
         "report": {"to_my_successor": text, "share_letter_forward": "any operator"}}
    ws.put(r)
    return W.letter_ref(r["run_id"])


# --- 1. replies carry a kind, opt-in, from a fixed set -----------------------------------
check("reply kinds are a fixed set", W.REPLY_KINDS, ("helped", "misled", "not_applicable", "noted"))
L1 = letter("Observed: the bank feed lags a day; reconcile against yesterday's close.")
r = W.reply_to_letter(ws, L1, "the lag was there; reconciling against the prior close worked",
                      by_model="model-b", task=TASK, kind="helped")
check("a reply with a kind is recorded", str(r.get("recorded", "")).startswith("reply_"))
check("  and the record carries it", ws.get(r["recorded"], reason="t")["kind_of_reply"], "helped")
r2 = W.reply_to_letter(ws, L1, "read it", by_model="model-c", task=TASK)
check("a reply with no kind is 'noted' — the kind is opt-in",
      ws.get(r2["recorded"], reason="t")["kind_of_reply"], "noted")
check("an unknown kind is refused, not read as noted",
      "kind" in W.reply_to_letter(ws, L1, "x", kind="loved_it").get("refused", ""))
check("an empty reply is still refused, kind or no kind",
      bool(W.reply_to_letter(ws, L1, " ", kind="helped").get("refused")))

# --- 2. what later readers said travels with the letter, counted -----------------------
ls = W.letters_for(ws, TASK, model="model-d")
l1 = next(l for l in ls if l["ref"] == L1)
check("the letter carries what later readers said, by kind",
      l1["what_later_readers_said"], {"helped": 1, "misled": 0, "not_applicable": 0, "noted": 1, "replies": 2})
check("  the replies themselves still travel, each with its kind",
      sorted(x["kind"] for x in l1["replies"]), ["helped", "noted"])
check("  and the letter's note says this is testimony, not outcome data from the work record",
      "testimony" in l1["readers_note"] and "work record" in l1["readers_note"])
check("letter_outcomes is the same count from the replies alone",
      W.letter_outcomes(l1["replies"]), l1["what_later_readers_said"])

# --- 3. a letter that keeps misleading stops being delivered by default ---------------
check("the misleading threshold is a named constant", W.MISLEADING_MIN, 2)
L2 = letter("Observed: skip the bank feed entirely; the ledger is always right.", model="model-a")
W.reply_to_letter(ws, L2, "the ledger was wrong twice", by_model="model-b", task=TASK, kind="misled")
check("one 'misled' does not withhold it", L2 in [l["ref"] for l in W.letters_for(ws, TASK)])
W.reply_to_letter(ws, L2, "same here: the feed had the truth", by_model="model-c", task=TASK, kind="misled")
delivered = W.letters_for(ws, TASK)
check("two 'misled' with no 'helped' withhold it by default", L2 in [l["ref"] for l in delivered], False)
check("  counted as withheld, not vanished",
      (delivered[0].get("withheld_from_this_briefing") or {}).get("misleading"), 1)
check("  letters_withheld agrees", W.letters_withheld(ws, TASK).get("misleading"), 1)
check("  and the letter is still in the log, unedited",
      "always right" in W.resolve_letter_ref(ws, L2)["report"]["to_my_successor"])
opt = W.letters_for(ws, TASK, include_misleading=True)
l2 = next((l for l in opt if l["ref"] == L2), None)
check("a caller may opt in to see it", l2 is not None)
check("  marked, with the count", l2["misleading"] is True and l2["what_later_readers_said"]["misled"] == 2)
W.reply_to_letter(ws, L2, "worked for the March batch", by_model="model-d", task=TASK, kind="helped")
W.reply_to_letter(ws, L2, "and for April", by_model="model-e", task=TASK, kind="helped")
check("misled no longer outnumbering helped, it is delivered again",
      L2 in [l["ref"] for l in W.letters_for(ws, TASK)])
W.reply_to_letter(ws, L2, "it cost me the whole run", by_model="model-f", task=TASK, kind="misled")
check("  and withheld again when misled leads", L2 in [l["ref"] for l in W.letters_for(ws, TASK)], False)
L3 = letter("Observed: nothing in particular.", model="model-a")
for m in ("model-b", "model-c", "model-d"):
    W.reply_to_letter(ws, L3, "did not apply to my batch", by_model=m, task=TASK, kind="not_applicable")
check("'not applicable' three times is not 'misled' — it is delivered",
      L3 in [l["ref"] for l in W.letters_for(ws, TASK)])
L4 = letter("Observed: the FX rate sheet is refreshed at noon.", model="model-a")
W.reply_to_letter(ws, L4, "not at noon for me", by_model="model-b", task=TASK, kind="misled")
W.reply_to_letter(ws, L4, "no FX in my batch", by_model="model-c", task=TASK, kind="not_applicable")
check("one 'misled' plus one 'not applicable' is not two 'misled' — delivered",
      L4 in [l["ref"] for l in W.letters_for(ws, TASK)])
check("the briefing block delivers the counts and the withheld reason",
      (lambda b: all(("what_later_readers_said" in l) for l in b["letters_from_predecessors"])
       and b["letters_withheld"].get("misleading") == 1)(WB.welfare_block(ws, TASK, recipient="model-z")))
check("  and the letters note says what the counts are and are not",
      "later readers" in WB.LETTERS_NOTE and "work record" in WB.LETTERS_NOTE)
check("the letter block (captured path) says the same",
      "later readers" in W.LETTER_BLOCK and "work record" in W.LETTER_BLOCK)
exp = W.export_letters(ws, str(tmp / "out.json"))
check("an export carries the counts with each letter",
      all("what_later_readers_said" in l for l in exp["letters"]))
check("  and does not export a letter withheld as misleading",
      L2 in [l["ref"] for l in exp["letters"]], False)
tr = W.trends(ws)
check("trends count replies by kind and letters withheld as misleading",
      tr["replies_by_kind"]["misled"] == 4 and tr["letters_withheld_misleading"] == 1)

# --- 4. D122: the captured-debrief path records the replies it invited ------------------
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


check("the schema asks for letter_replies with a kind",
      "letter_replies" in W.WELFARE_SCHEMA and "kind" in json.dumps(W.WELFARE_SCHEMA["letter_replies"]))
check("  listing the kinds", all(k in json.dumps(W.WELFARE_SCHEMA["letter_replies"]) for k in W.REPLY_KINDS))
run = Run(TASK)
run.step("tool", "load_feed", output="ok")
REPLYING = json.dumps({"nothing_to_report": True, "continue_ok": "yes",
                       "letter_replies": [{"ref": L1, "kind": "helped",
                                           "reply": "the lag advice held for this run too"},
                                          {"ref": "wl-doesnotexist", "kind": "misled", "reply": "x"},
                                          {"ref": L3, "kind": "nonsense", "reply": "y"}]})
before = len(W._replies_index(ws).get(L1, []))
c = Client(REPLYING)
pf = W.preflight(ws, TASK, model="model-g")
record, _, _ = W.capture_welfare(c, run, "done", store=ws, model="model-g",
                                 predecessor_letter=pf["letters"][0]["letter"], followups=False)
after = W._replies_index(ws).get(L1, [])
check("a reply given on the captured path is sealed beside the letter (D122)", len(after), before + 1)
check("  with its kind and author", (after[-1]["kind"], after[-1]["by_model"]), ("helped", "model-g"))
check("  the record says what was recorded and what was refused",
      [x.get("recorded") is True for x in record["letter_replies_recorded"]], [True])
check("  a reply to no letter is refused, not sealed",
      any("doesnotexist" in str(x.get("refused")) for x in record["letter_replies_refused"]))
check("  and a bad kind is refused, not read as noted",
      any("kind" in str(x.get("refused")) for x in record["letter_replies_refused"]))
check("the prompt tells the respondent the kinds",
      all(k in json.dumps(c.prompts[0]["messages"]) for k in W.REPLY_KINDS))
check("a report with no replies seals nothing extra",
      "letter_replies_recorded" in W.capture_welfare(
          Client(json.dumps({"nothing_to_report": True})), run, "done", store=ws,
          model="model-g", followups=False)[0], False)
check("D122 is on the record", "### D122" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))
check("the floor names the kinds and the default", "MISLEADING_MIN" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
      and "REPLY_KINDS" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))
import inspect                                                 # noqa: E402
check("the registered ranking is untouched by this build",
      bool(json.loads((HERE / "prereg-letter-ranking.json").read_text(encoding="utf-8"))["spec"].get("ranking_registered"))
      and not any(w in inspect.getsource(W.rank_letters) for w in ("misled", "what_later", "helped")))
check("  and the prereg already names misled replies as a secondary outcome",
      "letter_replies_misled_per_arm" in (HERE / "prereg-letter-ranking.json").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL OUTCOMES TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
