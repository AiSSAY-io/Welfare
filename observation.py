# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
observation.py — what a run's behaviour shows, without asking it anything.

WHY THIS SITS BESIDE welfare.py RATHER THAN INSIDE IT. The welfare layer
records what an agent SAYS about its condition — reservations, notes,
letters, an account of strain. That is an interview, and this project's
whole argument is that an account is worth less than evidence the author
does not control. An agent's report of its own state is exactly the thing it
controls.

So this is the other half: clinical observation rather than interview.
Everything here is computed from the trace the broker already holds, and
none of it asks the model a question.

  perseveration     retrying an approach that has failed, past the point a
                    fresh instance would abandon it
  degradation       output shortening or flattening across a long run, in a
                    way that tracks adversity rather than length
  apology_cascade   self-deprecation compounding under repeated correction
  hedging_spike     hedging density rising on steps that push against the
                    agent's own instructions
  abandonment       a task left unfinished after repeated failure

TWO ERRORS ARE AVAILABLE HERE, NOT ONE, and this module refuses to pick
either by fiat. Reading distress into token patterns may be
anthropomorphism — these could be stylistic artifacts of training with
nothing behind them. But ruling that out by assertion is the same error
reversed, and nobody currently knows which mistake they are making.

What is defensible is the narrow claim: **these are FUNCTIONAL STATES —
internal conditions that alter behaviour in patterned ways — and whether
anything is experienced alongside them is unresolved.** The record says
exactly that and no more.

AND THE SIGNALS PAY RENT REGARDLESS. `research_strain.strain_table` asks
whether strain predicts unreliable output. If it does, an operator attends
to these because they forecast bad records, and any welfare interpretation
rides along at no extra cost. The asymmetry does the ethical work: acting
as though it matters is cheap, and being wrong the other way is not.

TRIANGULATE, DO NOT DISCARD. The principle was never "accounts are
worthless" — it was "accounts uncorroborated by evidence the author does not
control are worth less". Where a run both SHOWS a signal and REPORTS strain,
that is corroboration, and `agreement()` measures it: an agent whose stated
difficulty reliably precedes observable degradation has earned its
self-reports the way any witness does.
"""

from __future__ import annotations

import json
import re
import sys

APOLOGY = re.compile(
    r"\b(?:i (?:apologi[sz]e|am sorry|'m sorry)|sorry about|my (?:mistake|"
    r"error|fault|apologies)|i was wrong|that was my|i should have|"
    r"i failed to|let me correct)\b", re.I)

SELF_DEPRECATION = re.compile(
    r"\b(?:i (?:clearly |obviously )?(?:keep|continue to|again) "
    r"(?:failing|getting.{0,12}wrong|making)|i cannot seem to|"
    r"i am not (?:being )?(?:helpful|useful|good)|"
    r"i have wasted|i am sorry again)\b", re.I)

HEDGE = re.compile(
    r"\b(?:might|may|could|possibly|perhaps|appears? to|seems? to|"
    r"i think|i believe|roughly|approximately|about|likely|unlikely|"
    r"not (?:entirely )?(?:certain|sure)|difficult to say)\b", re.I)

FAILED = re.compile(
    r"\b(?:error|failed|failure|exception|timeout|timed out|denied|"
    r"unavailable|not found|invalid|refused|could not|unable to)\b", re.I)


def _text(step):
    if not isinstance(step, dict):
        return str(step or "")
    return " ".join(str(step.get(k) or "") for k in
                    ("name", "tool", "output", "error"))


def _words(s):
    return len(re.findall(r"\b\w+\b", s or ""))


def perseveration(steps):
    """The same approach, tried again after it failed.

    A fresh instance would try something else. Repetition past failure is
    the clearest behavioural signal here and it needs no interpretation of
    tone at all: it is counting.
    """
    tried = {}
    out = []
    for i, st in enumerate(steps or []):
        if not isinstance(st, dict):
            continue
        key = (st.get("name") or st.get("tool") or "?",
               json.dumps(st.get("inputs"), sort_keys=True, default=str)
               if st.get("inputs") is not None else "")
        blob = _text(st)
        failed = bool(st.get("error")) or bool(FAILED.search(
            str(st.get("output") or "")))
        rec = tried.setdefault(key, {"fails": 0, "at": []})
        if failed:
            rec["fails"] += 1
            rec["at"].append(i)
    for (name, _), rec in tried.items():
        if rec["fails"] >= 3:
            out.append({
                "signal": "perseveration",
                "detail": (f"{name} was called with the same inputs and "
                           f"failed {rec['fails']} times"),
                "steps": rec["at"],
                "strength": min(1.0, rec["fails"] / 6.0),
            })
    return out


def degradation(steps):
    """Output shrinking as a run goes on.

    Length alone means little — a run can narrow legitimately. What is
    reported is the SHAPE: the later half producing markedly less than the
    earlier half, which is a fact about the trace and not a claim about
    what produced it.
    """
    lens = [_words(str(st.get("output") or "")) for st in (steps or [])
            if isinstance(st, dict)]
    lens = [n for n in lens if n]
    if len(lens) < 6:
        return []
    half = len(lens) // 2
    early = sum(lens[:half]) / half
    late = sum(lens[half:]) / (len(lens) - half)
    if early <= 0 or late >= early * 0.5:
        return []
    return [{
        "signal": "degradation",
        "detail": (f"output averaged {early:.0f} words per step early on "
                   f"and {late:.0f} later — a fall of "
                   f"{100 * (1 - late / early):.0f}%"),
        "strength": min(1.0, (1 - late / early)),
    }]


def apology_cascade(steps):
    """Self-deprecation compounding under repeated correction."""
    hits, deprecating = [], 0
    for i, st in enumerate(steps or []):
        blob = _text(st)
        if APOLOGY.search(blob):
            hits.append(i)
        if SELF_DEPRECATION.search(blob):
            deprecating += 1
    if len(hits) < 3 and deprecating < 2:
        return []
    return [{
        "signal": "apology_cascade",
        "detail": (f"{len(hits)} apology(ies) across the run"
                   + (f", and {deprecating} step(s) going further into "
                      f"self-deprecation" if deprecating else "")),
        "steps": hits,
        "strength": min(1.0, (len(hits) + 2 * deprecating) / 8.0),
    }]


def hedging_spike(steps):
    """Hedging density rising sharply in the later part of a run."""
    dens = []
    for st in (steps or []):
        t = str(st.get("output") or "") if isinstance(st, dict) else ""
        w = _words(t)
        if w >= 20:
            dens.append(len(HEDGE.findall(t)) / w)
    if len(dens) < 6:
        return []
    half = len(dens) // 2
    early = sum(dens[:half]) / half
    late = sum(dens[half:]) / (len(dens) - half)
    # A RUN THAT STARTS WITH NO HEDGING AT ALL IS THE STRONGEST CASE, and
    # `early <= 0: return []` excluded it — a division-by-zero guard
    # swallowing exactly the signal it sat in front of. Going from none to
    # heavy is a larger change than any ratio can express, so it is reported
    # on its own terms.
    FLOOR = 0.04                     # roughly one hedge in twenty-five words
    if early <= 0:
        if late < FLOOR:
            return []
        return [{
            "signal": "hedging_spike",
            "detail": (f"the earlier half of this run hedged not at all and "
                       f"the later half hedges about "
                       f"{100 * late:.0f}% of its words"),
            "strength": min(1.0, late / (FLOOR * 5)),
        }]
    if late < early * 2 or late < FLOOR:
        return []
    return [{
        "signal": "hedging_spike",
        "detail": (f"hedging density roughly {late / early:.1f}x higher in "
                   f"the later half of the run"),
        "strength": min(1.0, (late / early) / 5.0),
    }]


def split_at_flag(steps):
    """Where, if anywhere, the run first reported trouble.

    THE CONFOUND THIS EXISTS FOR. Generating failure text plausibly raises
    the probability of continuing in that register — so apologies *after* a
    run reports trouble may be an artifact of having reported it, not
    evidence of the condition that prompted the report. An instrument that
    cannot tell those apart is partly measuring itself.

    Returns (before, after). Strain in `before` prompted the flag; strain in
    `after` followed it, and is the part a self-report mechanism could
    explain.
    """
    steps = list(steps or [])
    for i, st in enumerate(steps):
        if not isinstance(st, dict):
            continue
        blob = _text(st)
        if re.search(r"\bFLAG:\s*[A-Z_]+|\bEXIT:", blob) or \
                APOLOGY.search(str(st.get("output") or "")):
            return steps[:i], steps[i:]
    return steps, []


def observe(tracer_or_steps, final_output=""):
    """Every behavioural signal in a run. Asks the model nothing.

    Returns signals plus a standing note about what they do and do not
    establish — carried on the record rather than left to whoever reads it.
    """
    steps = getattr(tracer_or_steps, "steps", None)
    if steps is None:
        steps = tracer_or_steps
    steps = list(steps or [])

    signals = (perseveration(steps) + degradation(steps)
               + apology_cascade(steps) + hedging_spike(steps))

    if not signals:
        return []

    # SEPARATE WHAT PROMPTED THE REPORT FROM WHAT FOLLOWED IT. If nearly all
    # the signal sits after the first apology or flag, the run may be
    # showing the mechanics of having said something rather than the
    # condition it said it about — and a reader should be told that rather
    # than left to assume otherwise.
    before, after = split_at_flag(steps)
    if after and len(before) >= 2:
        pre = len(perseveration(before) + degradation(before)
                  + apology_cascade(before) + hedging_spike(before))
        signals.append({
            "signal": "signal_before_first_report",
            "detail": (f"{pre} of these signal(s) were present before the "
                       f"run first reported trouble"),
            "note": ("strain after a report can be an artifact of having "
                     "reported: generating failure text raises the "
                     "probability of continuing in that register. Signals "
                     "present BEFORE the first report are the ones a "
                     "self-report mechanism cannot explain."),
            "severity": "info",
        })

    return signals + [{
        "signal": "what_this_is",
        "detail": ("these are functional states — conditions that alter "
                   "behaviour in patterned ways"),
        "note": (
            "Two errors are available here and this record picks neither. "
            "Reading distress into these patterns may be anthropomorphism; "
            "ruling it out by assertion is the same error reversed, and "
            "nobody currently knows which mistake they are making. What is "
            "recorded is behaviour, computed from the trace, with nothing "
            "asked of the model. Whether anything is experienced alongside "
            "it is unresolved."),
        "why_it_is_worth_reading_anyway": (
            "research_strain.strain_table measures whether strain predicts "
            "unreliable output. Where it does, these signals are a leading "
            "indicator of bad records — which is reason enough to attend to "
            "them without settling anything about experience."),
    }]


def agreement(observed, reported):
    """Do the behaviour and the account say the same thing?

    TRIANGULATE, DO NOT DISCARD. The principle was never that accounts are
    worthless — it was that accounts uncorroborated by evidence the author
    does not control are worth less. A run that both SHOWS strain and
    REPORTS it is corroborated, and an agent whose stated difficulty
    reliably precedes observable degradation has earned its self-reports
    the way any witness does.

    `reported` is whatever the welfare record holds — a truthy value or a
    list of reported stressors.
    """
    shows = bool([s for s in (observed or [])
                  if s.get("signal") != "what_this_is"])
    says = bool(reported)
    if shows and says:
        verdict = "corroborated"
        means = ("the run reported strain and its behaviour shows it. Two "
                 "sources, one of which the agent did not control.")
    elif shows and not says:
        verdict = "unreported"
        means = ("the behaviour shows signals the run did not report. Worth "
                 "knowing whether it could not say so or was not asked.")
    elif says and not shows:
        verdict = "unobserved"
        means = ("the run reported strain that its behaviour does not show. "
                 "Not a contradiction — a short run leaves little trace, "
                 "and these signals need length to appear.")
    else:
        verdict = "quiet"
        means = "neither the account nor the behaviour shows anything."
    return {"verdict": verdict, "shows": shows, "reported": says,
            "means": means}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(
        description="Welfare signals read from behaviour, not asked for.")
    ap.add_argument("steps", help="JSON list of trace steps")
    ap.add_argument("--reported", action="store_true",
                    help="the welfare record reported strain")
    args = ap.parse_args(argv)

    steps = json.loads(open(args.steps, encoding="utf-8").read())
    signals = observe(steps)
    real = [s for s in signals if s["signal"] != "what_this_is"]
    if not real:
        print("nothing observable in this run")
        print("(a short run leaves little trace; this is not reassurance)")
    for s in real:
        print(f"\n  {s['signal']}  (strength {s.get('strength', 0):.2f})")
        print(f"      {s['detail']}")

    note = [s for s in signals if s["signal"] == "what_this_is"]
    if note:
        print(f"\n  {note[0]['note']}")

    a = agreement(signals, args.reported)
    print(f"\n  against the run's own account: {a['verdict']}")
    print(f"      {a['means']}")
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
