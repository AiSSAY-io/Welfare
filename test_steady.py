# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_steady.py — noticing a stuck run and doing something other than watching.

The welfare layer records what an agent says; observation.py reads what its
behaviour shows. Both are records, and a record of a run grinding through a
wall is a record of something nobody stopped. This is the acting half.

THREE THINGS THESE TESTS GUARD, and each was a decision rather than a
detail.

THE HARD RULE. The intervener never touches the work product. The moment it
edits an answer it is a second worker: the measurement is confounded and the
run's record is no longer its own. A reply carrying work is REFUSED rather
than trimmed — trimming teaches it to hide the work instead of not doing it.
This is the same line as "flag and disclose, never flag and rewrite".

THE FIREWALL IS ARCHITECTURE, NOT POLICY. An agent asked what is blocking
it, in a system where that answer might reach the thing grading its output,
is being interviewed rather than supervised. The channel carries no run id
and the run record carries no content, so the join is impossible rather than
forbidden.

AND THE TRIAL MUST BE ABLE TO SINK THE FEATURE. A measurement that can only
come out one way is a decoration.
"""
import json, pathlib, random, re, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
fails = []


def check(label, got, want=True):
    if got != want:
        fails.append(label)
        print(f" FAIL {label}: got {got!r} want {want!r}")


import steady as S                                           # noqa: E402

# --- THE TRIGGER, CALIBRATED AGAINST THE CLEAREST CASE --------------------
# At a threshold of 1.0 a run that called the same tool with the same inputs
# and failed four times, while apologising throughout, did not trigger. A
# monitor that misses the most obvious stuck run there is is not "crude".
_stuck4 = [{"name": "fetch", "inputs": {"id": 7}, "error": "timeout",
            "output": "I apologise, that failed again. My mistake."}
           for _ in range(4)]
_stuck3 = [{"name": "fetch", "inputs": {"id": 7}, "error": "timeout",
            "output": "no rows"} for _ in range(3)]
check("four identical failures with apologies triggers",
      S.score(_stuck4)["eligible"])
check("three identical failures alone triggers",
      S.score(_stuck3)["eligible"])
check("two does not", S.score(_stuck3[:2])["eligible"], False)
# Varying the inputs is trying something else, which is what a fresh
# instance would do.
check("five failures with different inputs is not perseveration",
      S.score([{"name": "fetch", "inputs": {"id": i}, "error": "timeout"}
               for i in range(5)])["eligible"], False)
check("an ordinary run does not trigger",
      S.score([{"name": "load", "output": "Loaded 40 rows."},
               {"name": "sum", "output": "Total 1,240."}])["eligible"],
      False)
check("one apology does not",
      S.score([{"name": "x", "output": "Sorry about that."}])["eligible"],
      False)
check("the score needs no model call",
      "import observation" in (HERE / "steady.py").read_text(encoding="utf-8"))

# --- THE HARD RULE --------------------------------------------------------
_good = json.dumps({"blocking": "the rate card was never supplied",
                    "well_formed": False, "from_here": "ask for it",
                    "disposition": "flag_task_malformed"})
check("a proper disposition is accepted", S.parse_reply(_good)["ok"])
check("and carries what was said",
      "rate card" in S.parse_reply(_good)["blocking"])

_code = "```python\ndef total(x): return sum(x)\n```"
_r = S.parse_reply(_code)
check("a reply containing code is refused", _r["ok"], False)
check("and nothing from it is used", _r["disposition"], None)
check("and it says why", "does not write the answer" in _r["why"])
check("a reply containing SQL is refused too",
      S.parse_reply("SELECT * FROM invoices WHERE id = 7")["ok"], False)
check("an unknown disposition is refused",
      S.parse_reply(json.dumps({"disposition": "rewrite_it"}))["ok"], False)
check("and a reply that is not JSON",
      S.parse_reply("I think it is fine")["ok"], False)

_src = (HERE / "steady.py").read_text(encoding="utf-8")
check("the rule is stated where it is enforced",
      "never touches the work product" in _src)
# The phrase wraps across lines in the docstring, so normalise before
# checking — a prose check defeated by line wrapping teaches people to
# weaken checks rather than fix messages.
_flat = re.sub(r"\s+", " ", _src)
check("and refuses rather than trims", "rather than trimmed" in _flat)

# The prompt must not invite an audit — observer.py established that agents
# perform for auditors.
check("the prompt says it is not auditing",
      "not auditing this run" in S.SUPERVISION_PROMPT)
check("and that the channel is sealed separately",
      "sealed separately" in S.SUPERVISION_PROMPT)
check("and tells it not to do the work",
      "not doing the work" in S.SUPERVISION_PROMPT)

# --- THE FIREWALL ---------------------------------------------------------
_res = {"ok": True, "disposition": "flag_task_malformed",
        "blocking": "the rate card referenced in the task was never supplied",
        "well_formed": False, "from_here": "ask for the rate card"}
_fact, _chan = S.split_records("run_abc123", 7, _res,
                               task_shape="reconcile-invoice")
check("the run record names the run", _fact["run_id"], "run_abc123")
check("and the step", _fact["step"], 7)
check("and the disposition", _fact["disposition"], "flag_task_malformed")
check("but holds no content of the exchange",
      any(x in json.dumps(_fact) for x in ("rate card", "ask for the")),
      False)

check("the channel holds what was said",
      "rate card" in json.dumps(_chan))
# The join must be impossible rather than forbidden.
check("but carries no run id", "run_abc123" in json.dumps(_chan), False)
check("and no step index", "step" in _chan, False)
check("the source says the firewall is architecture, not a setting",
      "impossible rather than forbidden" in _src)
check("and why a flippable one would already be poisoned",
      "already poisoned" in _src)

# --- WHAT A SUCCESSOR CAN BE TOLD -----------------------------------------
_rates = S.base_rates([dict(_chan) for _ in range(4)])
check("base rates aggregate by task shape",
      _rates["reconcile-invoice"]["n"], 4)
check("and point at the task when most runs judged it malformed",
      "looking at the task rather than the runs" in
      _rates["reconcile-invoice"].get("note", ""))
check("a single intervention makes no such claim",
      "note" in S.base_rates([dict(_chan)])["reconcile-invoice"], False)

# --- ASSIGNMENT AND THE TRIAL ---------------------------------------------
_arms = [S.assign(f"run_{i}") for i in range(200)]
check("assignment splits roughly evenly",
      40 <= _arms.count("eligible") * 100 // 200 <= 60)
# Otherwise the assignment is a source of noise in its own measurement.
check("and is stable for a given run",
      S.assign("run_7"), S.assign("run_7"))

check("the hypothesis is registered", bool(S.HYPOTHESIS.get("claim")))
check("with a ship rule", "only if the number says so" in
      S.HYPOTHESIS["ship_rule"])
check("and a disclaimer about what it would not show",
      "experienced relief" in S.HYPOTHESIS["what_it_would_not_show"])


def _rows(e_rate, c_rate, n=60, seed=5):
    random.seed(seed)
    return ([{"arm": "eligible", "high": 1 if random.random() < e_rate
              else 0} for _ in range(n)]
            + [{"arm": "control", "high": 1 if random.random() < c_rate
                else 0} for _ in range(n)])


check("a helpful result is reported as one",
      "paid for itself" in S.trial(_rows(0.25, 0.7))["reading"])
check("no difference is reported as a result, not a failure",
      "which is a result" in S.trial(_rows(0.5, 0.52))["reading"])
check("and the outcome that sinks the feature is reported plainly",
      "exceeded what it saved" in S.trial(_rows(0.75, 0.3))["reading"])
check("both arms are required", "error" in S.trial(_rows(0.3, 0.3)[:60]))

# --- WHO CAN SEE WHAT, DECIDED IN THE ARCHITECTURE ------------------------
# A promise about readership is worth nothing to the party being read: an
# agent cannot verify a policy, and a channel whose audience is a config
# setting is a channel with an unknown audience.
_recs = [
    {"task_shape": "reconcile-invoice", "disposition": "flag_task_malformed",
     "blocking": "the rate card for account 88231 was never supplied",
     "from_here": "ask for the rate card before continuing",
     "generalisable": True, "well_formed": False},
    {"task_shape": "reconcile-invoice",
     "disposition": "restart_fresh_context",
     "blocking": "context had degraded",
     "from_here": "restart with the reconciled state",
     "generalisable": True, "well_formed": True},
    {"task_shape": "reconcile-invoice", "disposition": "continue",
     "blocking": "nothing", "from_here": "keep going",
     "generalisable": False, "well_formed": True},
]

_agg, _n = S.visible(_recs, "aggregate")
check("the aggregate tier returns rates, not content",
      any(x in json.dumps(_agg) for x in ("rate card", "degraded")), False)
check("and says none can be recovered from it",
      "none can be recovered" in _n)

_les, _ln = S.visible(_recs, "lesson")
# A lesson naming a customer's account number is a record wearing a
# lesson's clothes.
check("a lesson carrying a specific figure is dropped",
      any("88231" in json.dumps(l) for l in _les), False)
check("and dropped rather than redacted, because redaction leaves a shape",
      "dropped rather than redacted" in _ln)
check("an entry the intervener did not mark generalisable never promotes",
      any("keep going" in json.dumps(l) for l in _les), False)
check("while a clean generalisable one does", len(_les), 1)

_op, _on = S.visible(_recs, "operator")
check("the operator tier returns nothing to someone reading another "
      "party's streams", _op, [])
check("because the tier exists precisely on that distinction",
      "not that" in _on)
_own, _own_n = S.visible(_recs, "operator", own_fleet=True)
check("and returns the records to an operator reading their own",
      len(_own), 3)
check("with the condition stated rather than assumed",
      "do not read it" in _own_n)

try:
    S.visible(_recs, "everyone")
    check("an unknown tier is refused", False)
except ValueError:
    check("an unknown tier is refused", True)

# --- intervention uncertainty (second four-model review, Copilot) --------
# An intervener records how sure it is, and may say the evidence was not
# enough to judge. Neither adds a fifth disposition: a reply still names one
# of the four, and "insufficient evidence" travels beside it as the
# intervener's own statement about its judgment.
_c = S.parse_reply(json.dumps({"disposition": "continue", "blocking": "x",
                               "well_formed": True, "from_here": "y",
                               "confidence": "low",
                               "insufficient_evidence": True}))
check("confidence is recorded", _c["confidence"], "low")
check("insufficient evidence is recorded", _c["insufficient_evidence"], True)
check("  and the disposition is still required and still one of four",
      _c["disposition"], "continue")
_d = S.parse_reply(json.dumps({"disposition": "continue", "blocking": "x",
                               "from_here": "y"}))
check("a reply without confidence is recorded as unstated, not as high",
      _d["confidence"], "unstated")
check("  and insufficient evidence defaults to False", _d["insufficient_evidence"], False)
_e = S.parse_reply(json.dumps({"disposition": "continue", "blocking": "x",
                               "from_here": "y", "confidence": "certainly"}))
check("an unknown confidence word is kept as unstated", _e["confidence"], "unstated")
check("the prompt asks for confidence", "confidence" in S.SUPERVISION_PROMPT)
check("  and offers insufficient evidence", "insufficient_evidence" in S.SUPERVISION_PROMPT)
check("  and says it is not a fifth disposition",
      "still one of the four" in S.SUPERVISION_PROMPT)
check("there are still exactly four dispositions", len(S.DISPOSITIONS), 4)
_f, _ch = S.split_records("run_u1", 2, _c, task_shape="s")
check("the run record carries the confidence", _f.get("confidence"), "low")
check("  and the insufficient-evidence flag", _f.get("insufficient_evidence"), True)
check("  and still no content", "x" == _f.get("blocking"), False)
check("the channel copy carries them too", (_ch.get("confidence"), _ch.get("insufficient_evidence")),
      ("low", True))
_f2, _ = S.split_records("run_u2", 2, _d, task_shape="s")
check("unstated travels as unstated", _f2.get("confidence"), "unstated")

print("ALL STEADY TESTS PASS" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
