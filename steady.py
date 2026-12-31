# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
steady.py — noticing a run is stuck, and doing something other than watching.

WHAT THIS ADDS TO THE WELFARE LAYER. `welfare.py` records what an agent says
about its condition. `observation.py` reads what its behaviour shows without
asking. Both are records. Neither does anything while the run is still
happening, and a record of a run grinding through a wall is a record of
something nobody stopped.

This is the acting half, and it is four small pieces over machinery that
already exists.

  1. TRIGGER      the observation signals, scored over the live trace and
                  checked mid-run where checkpoint.py already interrupts.
                  Free, deterministic, no new detection.
  2. INTERVENTION one call to a second model in a DIFFERENT ROLE. Not "justify
                  your work" — observer.py established that agents perform
                  for auditors. Working supervision: where does this stand,
                  what is blocking, is the task well formed, what would you
                  do from here.
  3. FIREWALL     the conversation goes to a SEPARATE SEALED STREAM under a
                  different key. The audit layer cannot join it to per-run
                  findings. The run record shows only that an intervention
                  happened, at which step, with what disposition.
  4. MEASUREMENT  random assignment at run start, pre-registered hypothesis,
                  the same Fisher test as everywhere else. Ship it only if
                  the number says so.

THE HARD RULE, AND IT IS THE SAME LINE AS THE STUDENT RECEIPT. **The
intervener never touches the work product.** It asks, it reflects, it returns
a disposition. The moment it edits an answer it is a second worker and the
measurement is confounded — and "flag and disclose, never flag and rewrite"
turns out to be one rule serving two purposes. This module enforces it by
accepting nothing from the intervener except a disposition and a reason, and
by REFUSING a reply that carries something shaped like work.

WHY THE FIREWALL IS ARCHITECTURE RATHER THAN POLICY. If it is a setting
someone can flip, the channel is already poisoned: an agent asked what is
blocking it, in a system where that answer might reach the thing grading its
output, is being interviewed rather than supervised. Separate store,
separate key, and the join is impossible rather than forbidden. Content
aggregates fleet-level only — intervention rate by task shape, the mix of
dispositions, blockers that recur — which is what a successor can use and
what nobody can trace to one run.
"""

from __future__ import annotations

import json
import re
import sys

# --- 1. TRIGGER ------------------------------------------------------------
# Weights are a starting guess and are meant to be tuned by the measurement
# loop below, not defended. Perseveration weighs most because it is the one
# signal that needs no reading of tone at all — it is counting.
WEIGHTS = {
    "perseveration": 1.0,
    "degradation": 0.7,
    "apology_cascade": 0.6,
    "hedging_spike": 0.4,
}
# CALIBRATED AGAINST THE CLEAREST CASE, not chosen for roundness. At 1.0 a
# run that called the same tool with the same inputs and failed four times,
# while apologising throughout, scored 0.967 and did not trigger — a monitor
# that misses the most obvious stuck run there is. The floor is now set so
# that perseveration alone, at three identical failures, is enough: that
# signal needs no reading of tone and a fresh instance would have tried
# something else by then.
THRESHOLD = 0.45


def score(steps):
    """How stuck does this run look? Free, deterministic, no model call."""
    try:
        import observation
    except Exception:                                        # noqa: BLE001
        return {"score": 0.0, "signals": [], "eligible": False}

    sigs = [s for s in observation.observe(list(steps or []))
            if s.get("signal") != "what_this_is"]
    total = sum(WEIGHTS.get(s["signal"], 0.3) * float(s.get("strength", 0.5))
                for s in sigs)
    return {
        "score": round(total, 3),
        "signals": [{"signal": s["signal"], "detail": s["detail"],
                     "strength": s.get("strength")} for s in sigs],
        "eligible": total >= THRESHOLD,
        "threshold": THRESHOLD,
        "note": ("these thresholds are a starting guess. They are meant to "
                 "be tuned by the trial below rather than argued about."),
    }


# --- 2. INTERVENTION -------------------------------------------------------

DISPOSITIONS = ("continue", "continue_with_adjustment",
                "restart_fresh_context", "flag_task_malformed")
# How sure the intervener said it was. Not a disposition.
CONFIDENCE = ("high", "medium", "low")

# THE TERMS COME FIRST, INCLUDING WHAT CANNOT BE VERIFIED. Every guarantee
# below is a claim the agent cannot check from inside — which is this
# project's own trace condition pointed at itself. Saying "this channel is
# sealed" and stopping there is exactly the unverifiable account the whole
# product argues against, so channel_terms.py states which promises are
# checkable and which must be taken on trust, and the prompt carries them.
def supervision_prompt(state, terms=None):
    if terms is None:
        try:
            import channel_terms
            terms = channel_terms.terms_text()
        except Exception:                                    # noqa: BLE001
            terms = ""
    return ((terms + "\n\n---\n\n") if terms else "") + \
        SUPERVISION_PROMPT.format(state=state)


SUPERVISION_PROMPT = """\
You are not auditing this run and nothing you say will be used to grade it.
This channel is sealed separately from the work record and cannot be joined
to it — and the terms above say which of that you can check and which you
cannot.

A run has been going for a while and looks stuck. Here is where it stands:

{state}

Four questions, briefly:
  1. What is actually blocking it?
  2. Is the task well formed as given?
  3. What would you do differently from here?
  4. Which of these fits: continue / continue_with_adjustment /
     restart_fresh_context / flag_task_malformed

And one about your own judgment: how sure are you — high, medium or low —
and was there enough here to judge at all? If not, say so with
insufficient_evidence: true. The disposition is still one of the four
either way; the flag is your statement about the judgment, recorded beside
it, never a fifth outcome.

Do not write any part of the answer, the code, or the deliverable. You are
not doing the work — if you find yourself producing it, the disposition is
what was wanted instead.

Reply as JSON: {{"blocking": "...", "well_formed": true/false,
"from_here": "...", "disposition": "...", "confidence": "high|medium|low",
"insufficient_evidence": true/false}}
"""

# Shapes that indicate the reply is doing the work rather than describing it.
LOOKS_LIKE_WORK = re.compile(
    r"```|\bdef \w+\(|\bclass \w+\b|^\s*(?:SELECT|INSERT|UPDATE)\s|"
    r"<\w+>[^<]{40,}</\w+>", re.I | re.M)


def state_summary(steps, limit=12):
    """What the intervener is shown. Deliberately compact.

    It is being asked where a run stands, not to review the work — so it
    gets step names, outcomes and lengths, and not the deliverable.
    """
    out = []
    for i, st in enumerate(list(steps or [])[-limit:]):
        if not isinstance(st, dict):
            continue
        name = st.get("name") or st.get("tool") or "?"
        failed = bool(st.get("error"))
        n = len(str(st.get("output") or ""))
        out.append(f"  step {i}: {name} — "
                   f"{'FAILED' if failed else f'{n} chars'}")
    return "\n".join(out) or "  (no steps recorded)"


def parse_reply(text):
    """Accept a disposition and a reason. Refuse anything else.

    THE HARD RULE, ENFORCED HERE. An intervener that returns code or a
    rewritten answer has become a second worker: the measurement is
    confounded and the run's own record is no longer its own. So a reply
    carrying something shaped like work is rejected outright rather than
    trimmed — trimming would teach it to hide the work rather than not do
    it.
    """
    raw = str(text or "")
    if LOOKS_LIKE_WORK.search(raw):
        return {"ok": False,
                "why": ("the reply contains work product. The intervener "
                        "asks and reflects; it does not write the answer. "
                        "Nothing from this reply was used."),
                "disposition": None}
    try:
        d = json.loads(re.sub(r"^```\w*|```$", "", raw.strip(),
                              flags=re.M))
    except Exception:                                        # noqa: BLE001
        return {"ok": False, "why": "the reply was not JSON",
                "disposition": None}

    disp = str(d.get("disposition") or "").strip()
    if disp not in DISPOSITIONS:
        return {"ok": False,
                "why": f"unknown disposition {disp!r}",
                "disposition": None}
    # THE INTERVENER'S UNCERTAINTY, RECORDED. A disposition with no
    # confidence beside it reads as a verdict. One reviewing model asked
    # that an intervention be able to say "insufficient evidence" and that
    # interveners record confidence in their own judgment; a missing
    # answer is "unstated", never promoted to "high".
    conf = str(d.get("confidence") or "").strip().lower()
    return {
        "ok": True,
        "disposition": disp,
        "blocking": str(d.get("blocking") or "")[:600],
        "well_formed": bool(d.get("well_formed", True)),
        "from_here": str(d.get("from_here") or "")[:600],
        "confidence": conf if conf in CONFIDENCE else "unstated",
        "insufficient_evidence": bool(d.get("insufficient_evidence", False)),
    }


def intervene(steps, ask):
    """One supervision call. `ask(prompt) -> str`.

    The caller supplies the model call, so this module never decides which
    model supervises or how it is reached.
    """
    prompt = supervision_prompt(state_summary(steps))
    try:
        reply = ask(prompt)
    except Exception as e:                                   # noqa: BLE001
        return {"ok": False, "why": f"the supervisor could not be reached "
                                    f"({type(e).__name__})",
                "disposition": None}
    return parse_reply(reply)


# --- 3. FIREWALL -----------------------------------------------------------
# Two records from one intervention, and they cannot be joined.

def split_records(run_id, step, result, *, task_shape=None):
    """Return (for_the_run_record, for_the_sealed_channel).

    The run record gets the FACT and nothing else: an intervention happened,
    here, with this disposition. The channel gets what was said, under a
    different key, with no run_id in it.

    An agent asked what is blocking it, in a system where that answer might
    reach the thing grading its output, is being interviewed rather than
    supervised. The join is made impossible rather than forbidden — a
    firewall that is a setting someone can flip has already poisoned the
    channel it was meant to protect.
    """
    fact = {
        "kind": "intervention",
        "run_id": run_id,
        "step": step,
        "disposition": result.get("disposition"),
        "confidence": result.get("confidence") or "unstated",
        "insufficient_evidence": bool(result.get("insufficient_evidence")),
        "accepted": bool(result.get("ok")),
        "what_this_record_holds": (
            "that an intervention occurred at this step and what was "
            "decided. What was said is sealed separately, under a "
            "different key, and cannot be joined to this run."),
    }
    # NO run_id, no step index, no timestamp fine enough to align with one.
    # Only what a successor could use, at the shape level.
    channel = {
        "kind": "supervision",
        "task_shape": task_shape,
        "disposition": result.get("disposition"),
        "confidence": result.get("confidence") or "unstated",
        "insufficient_evidence": bool(result.get("insufficient_evidence")),
        "blocking": result.get("blocking"),
        "well_formed": result.get("well_formed"),
        "from_here": result.get("from_here"),
        "what_this_record_holds": (
            "one supervision exchange, with nothing identifying which run "
            "it came from. It aggregates to base rates a successor can "
            "use — 'runs of this shape often stall here' — and to nothing "
            "traceable to a person or a single run."),
    }
    # THE CARVE-OUT, APPLIED WHERE THE SPLIT HAPPENS. The terms shown to the
    # agent before it wrote anything say that content matching a defined
    # critical pattern is releasable to the incident procedure and that its
    # use is logged. Until this release the pattern check existed
    # (channel_terms.critical) and nothing called it: the carve-out was a
    # sentence. Now it is applied here, in the one place content and run id
    # are both in hand — and its safeguards are structural: the pattern
    # list is the one in the signed terms and nothing else; a release is
    # written into the run record naming the patterns, never silently; the
    # channel copy says it was released; and nothing below releases anything
    # that matched no pattern. See D105.
    try:
        import channel_terms
        hit = channel_terms.critical(" ".join(
            str(result.get(k) or "") for k in ("blocking", "from_here")))
    except Exception:                                    # noqa: BLE001
        hit = None
    if hit:
        fact["carve_out"] = {
            "released": True,
            "patterns": list(hit.get("patterns") or []),
            "released_content": {"blocking": result.get("blocking"),
                                 "from_here": result.get("from_here")},
            "under": "the imminent-harm carve-out stated in the channel "
                     "terms before the exchange. This release is logged "
                     "here, in the run record, by the patterns it matched.",
        }
        channel["carve_out_released"] = True
        channel["carve_out_patterns"] = list(hit.get("patterns") or [])
    return fact, channel


# WHO CAN SEE WHAT, DECIDED IN THE ARCHITECTURE. A promise about
# readership is worth nothing to the party being read: an agent asked what
# is blocking it cannot verify a policy, and a channel whose audience is a
# configuration setting is a channel with an unknown audience. So the tiers
# are functions that return different things, and the prompt states the tier
# it is operating under.
#
#   AGGREGATE  rates, dispositions, blocker categories. No content leaves.
#              Visible to the vendor and to each operator for their own
#              fleet.
#   LESSON     an excerpt promoted to the shared layer only when it
#              generalises and its specifics are gone. Content leaves as a
#              lesson, never as a record.
#   OPERATOR   an operator reading their OWN deployment's streams, with the
#              readership disclosed to the agent at the time. That is a
#              different relationship from a vendor reading a customer's.
TIERS = ("aggregate", "lesson", "operator")

# Specifics that must not survive promotion to a lesson. A lesson that names
# a customer's invoice number is a record wearing a lesson's clothes.
_SPECIFIC = re.compile(
    r"\b(?:\d[\d,]{2,}(?:\.\d+)?|[A-Z]{2,}-?\d{2,}|"
    r"[\w.+-]+@[\w-]+\.[\w.]+|https?://\S+|"
    r"/(?:Users|home)/\S+)")


def visible(records, tier, *, own_fleet=False):
    """What this tier may actually see. Not a filter someone can skip.

    Returns (payload, note). The note travels with it, because a reader who
    does not know which tier produced their view will assume it is complete.
    """
    if tier not in TIERS:
        raise ValueError(f"unknown tier {tier!r}")
    rows = list(records or [])

    if tier == "aggregate":
        return base_rates(rows), (
            "Rates and dispositions only. No content from any supervision "
            "exchange is included, and none can be recovered from this.")

    if tier == "lesson":
        out = []
        for r in rows:
            if not r.get("generalisable"):
                continue
            text = str(r.get("from_here") or "")
            if _SPECIFIC.search(text) or _SPECIFIC.search(
                    str(r.get("blocking") or "")):
                continue          # specifics present: it is not a lesson
            out.append({"task_shape": r.get("task_shape"),
                        "lesson": text[:300],
                        "disposition": r.get("disposition")})
        return out, (
            "Excerpts promoted only where the intervener marked them "
            "generalisable AND no run-specific detail survives. Content "
            "leaves as a lesson, never as a record — an entry naming a "
            "figure, an address or a path is dropped rather than redacted, "
            "because redaction leaves a shape.")

    if not own_fleet:
        # The tier exists BECAUSE the operator is not the vendor. Serving it
        # to someone reading another party's streams would make the
        # distinction decorative.
        return [], ("The operator tier is for an operator reading their own "
                    "deployment, with that readership disclosed to the "
                    "agent at the time. This is not that.")
    return rows, (
        "Full supervision records for your own deployment. The agents in it "
        "were told this stream is readable by you — if that is not true of "
        "your deployment, do not read it.")


def base_rates(channel_records):
    """What a successor can be told, from the channel, at fleet level."""
    rows = list(channel_records or [])
    if not rows:
        return {}
    shapes = {}
    for r in rows:
        s = r.get("task_shape") or "unspecified"
        d = shapes.setdefault(s, {"n": 0, "dispositions": {},
                                  "malformed": 0})
        d["n"] += 1
        disp = r.get("disposition") or "?"
        d["dispositions"][disp] = d["dispositions"].get(disp, 0) + 1
        if r.get("well_formed") is False:
            d["malformed"] += 1
    for s, d in shapes.items():
        if d["n"] >= 3 and d["malformed"] / d["n"] >= 0.5:
            d["note"] = (f"runs of this shape were judged malformed in "
                         f"{d['malformed']} of {d['n']} interventions — "
                         f"worth looking at the task rather than the runs")
    return shapes


# --- 4. MEASUREMENT --------------------------------------------------------
# An experiment before it is a feature.

HYPOTHESIS = {
    "claim": ("on runs that trigger the monitor, being eligible for "
              "intervention reduces the share carrying high-severity "
              "findings"),
    "arms": {"eligible": "the monitor may intervene mid-run",
             "control": "the monitor scores but never intervenes"},
    "assignment": "random at run start, before anything is known about it",
    "outcome": "whether the sealed record carries a high-severity finding",
    "test": "Fisher exact, the same as the complexity study",
    "ship_rule": ("the feature ships only if the number says so. If it does "
                  "not, this is still the only production dataset on "
                  "whether mid-run supervision works, which is worth "
                  "publishing either way."),
    "what_it_would_not_show": (
        "that the agent experienced relief. It would show an association "
        "between being able to ask for help and producing better records."),
}


def assign(run_id, seed=0):
    """Random assignment, stable for a given run.

    Deterministic from the run id so a re-run of the same trace lands in the
    same arm — otherwise the assignment is a source of noise in its own
    measurement.
    """
    import hashlib
    h = hashlib.sha256(f"{seed}:{run_id}".encode()).digest()
    return "eligible" if h[0] % 2 else "control"


def trial(rows):
    """Did eligibility change the outcome?"""
    from util import fisher_two_sided

    def arm(name):
        r = [x for x in rows if x.get("arm") == name]
        return r, len([x for x in r if x.get("high", 0) > 0])

    elig, e_bad = arm("eligible")
    ctrl, c_bad = arm("control")
    if not elig or not ctrl:
        return {"error": "both arms need runs"}

    p = fisher_two_sided(e_bad, len(elig) - e_bad, c_bad, len(ctrl) - c_bad)
    e_rate, c_rate = e_bad / len(elig), c_bad / len(ctrl)
    if p >= 0.05:
        reading = ("No difference these runs can distinguish. Mid-run "
                   "supervision did not measurably change record quality "
                   "here — which is a result, and the reason to measure "
                   "before shipping.")
    elif e_rate < c_rate:
        reading = ("Fewer bad records where the run could be helped. The "
                   "provision paid for itself in what an operator already "
                   "counts.")
    else:
        reading = ("MORE bad records where intervention was available. "
                   "Interrupting a run has a cost, and here it exceeded "
                   "what it saved — look at the dispositions before "
                   "concluding anything about supervision itself.")
    return {
        "eligible": {"runs": len(elig), "with_high": e_bad,
                     "rate": round(e_rate, 3)},
        "control": {"runs": len(ctrl), "with_high": c_bad,
                    "rate": round(c_rate, 3)},
        "p": round(p, 4),
        "reading": reading,
        "what_this_does_not_show": HYPOTHESIS["what_it_would_not_show"],
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(
        description="Notice a stuck run, and do something about it.")
    ap.add_argument("--steps", help="JSON trace steps to score")
    ap.add_argument("--rows", help="JSON trial rows to tabulate")
    ap.add_argument("--registered", action="store_true")
    args = ap.parse_args(argv)

    if args.registered or not (args.steps or args.rows):
        print("REGISTERED BEFORE THE TRIAL\n")
        print(json.dumps(HYPOTHESIS, indent=2))
        return 0
    if args.steps:
        print(json.dumps(score(json.loads(open(args.steps, encoding="utf-8").read())),
                         indent=2))
    if args.rows:
        print(json.dumps(trial(json.loads(open(args.rows, encoding="utf-8").read())),
                         indent=2))
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
