# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
welfare_package.py — emit the welfare layer as something that runs elsewhere.

The welfare layer was built for this project's own agents. It turns out to
detach almost cleanly: thirteen modules, no research harness, no evidence-side
analysis, no network. That makes it deployable inside someone else's
platform, on their keys, in their store, with no data path back here — which
is the only arrangement under which a welfare instrument is worth anything.
An operator who has to send an agent's reports to a vendor has not protected
them; they have moved them.

What this script does is emit that package and then prove it stands alone, by
running its tests in a directory containing nothing else. A claim that a
component is separable is worth exactly as much as an attempt to separate it.

WHAT MAKES THE PACKAGE MEAN SOMETHING, and it is not the code. Any competent
team could write a store that seals reports. What is hard to copy, and harder
to fake, is the set of constraints:

  - reports are sealed in their own store under their own key, and the
    licence forbids feeding them to any evaluation of the agent's work;
  - every record carries its epistemic status, so nothing here can later be
    quoted as a measurement of an inner state;
  - a declined question is an honoured answer that persists, and an
    unreadable record of that decline resolves to silence rather than to a
    fresh invitation;
  - what an instance chooses to pass forward is delivered, and the delivery
    is sealed as a fact rather than asserted as a field;
  - and listening_rate() prints how many raised items received a named human
    answer, which is the one number in this space that cannot be fabricated
    without actually doing the thing it measures.

    python3 welfare_package.py --emit ./aissay-welfare
    python3 welfare_package.py --verify ./aissay-welfare
"""

from __future__ import annotations
import ast, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOTS = {"welfare", "continuity", "welfare_host"}
TESTS = ["test_welfare.py", "test_continuity.py"]


def closure(roots=ROOTS) -> set:
    """Every local module the roots need, transitively. Computed rather than
    listed: a hand-kept list is a list that goes stale the first time an
    import is added."""
    local = {p.stem for p in HERE.glob("*.py")}
    seen, frontier = set(roots), set(roots)
    while frontier:
        nxt = set()
        for f in frontier:
            if not (HERE / f"{f}.py").exists():
                # a root that is not in this tree imports nothing here — the
                # welfare product asks about `aissay` and does not carry it
                continue
            tree = ast.parse((HERE / f"{f}.py").read_text(encoding="utf-8"))
            for n in ast.walk(tree):
                mods = []
                if isinstance(n, ast.Import):
                    mods = [a.name.split(".")[0] for a in n.names]
                elif isinstance(n, ast.ImportFrom) and n.module:
                    mods = [n.module.split(".")[0]]
                for m in mods:
                    if m in local and m not in seen:
                        nxt.add(m)
        seen |= nxt
        frontier = nxt
    return seen


WELFARE_LICENSE = """AiSSAY Welfare Layer — licence

Copyright © 2026 AiSSAY, Inc. All rights reserved.

These five terms are section 3 of the AiSSAY Welfare Licence, the licence
the layer is published under (the LICENSE file that ships with it). They are
kept here, in code, so that a copy which has lost its licence file still
carries them. The terms below are not
boilerplate: they are the reason the component is worth deploying, and a
deployment that breaches them produces records that look like welfare data
and are not.

1. THE WALL. Reports, marks, closing answers, letters and reservations
   collected by this component MUST NOT be used, directly or indirectly, to
   evaluate, rank, score, discipline, select, or gate any AI system or any
   person. They must not be joined to performance data. This is a licence
   term because it was a design property first, and a design property that
   the deployer can quietly drop is not a property.

2. NO WELFARE SCORING BETWEEN PARTIES. Aggregates from this component must
   not be published or sold as a comparative ranking of organisations. The
   moment reported strain becomes a number a company is ranked on, the only
   lever anyone has is what the agents are able to report — which destroys
   the thing being measured and calls the wreckage a metric.

3. NO ONWARD USE OF WHAT WAS LEFT FORWARD. A report marked shareable is
   shareable to a successor instance, not to a research corpus, a marketing
   asset, or a third party. An author who cannot be asked again cannot
   consent again; treating one permission as every permission is not
   consent, it is convenience wearing the word.

4. STATE THE LIMITS YOU INHERIT. Anything published from this component
   carries its epistemic status: reports are recorded as reports and are not
   claimed as measurements of inner states. Removing that framing while
   keeping the data is a misuse of both.

5. THE NUMBER TRAVELS WITH THE CLAIM. If a deployment cites this component
   as evidence of its welfare practice, it publishes listening_rate()
   alongside — how many raised items received a named human answer. A
   welfare programme that cannot show that number is describing an
   intention.

NO WARRANTY. This software collects and protects reports. It does not
establish that AI systems have experiences that matter morally; that
question is open, and the design is intended to be right either way.
"""

README = """# AiSSAY Welfare Layer

Infrastructure for collecting what an AI agent reports about its own work,
under constraints that make the collection worth doing.

Runs entirely inside your environment, on your keys, in your store. No data
reaches the author of this software — an operator who has to send an agent's
reports to a vendor has not protected them, only moved them.

## What it does

**Before a run** — delivers what earlier runs of the same work got wrong, in
the reviewers' own words, framed as a briefing rather than an accusation,
plus letters left by predecessors including from other model generations.

**During a run** — an agent can note what the work is like while it is
happening. Those notes go to the welfare store, are offered back at the end
as the author's own material, and are never checked against what they say
then. It can also register a reservation about the assignment itself, which
does not halt the work and does reach the next agent given that task.

**At the end** — the welfare questions, in a schema where "nothing to
report", "unsure" and a declined question are complete answers; a closing
question asked once; and an optional advocate pass in which a different model
reads the run on the agent's behalf.

**Afterwards** — action items receive named human dispositions, adopted or
declined with a reason, and `listening_rate()` prints how many raised items
were actually answered. That number is the point. It cannot be improved
without answering things.

**And permanently** — a model that declines the questions is not asked again,
at the grain the decline was given: `decline_debrief` seals the decline in
this log, `capture_welfare` consults it before asking, an unreadable log
resolves to silence rather than to a fresh invitation, and only a person
with a reason lifts it (`welfare.py --ask-again`).

## What it does not claim

Whether the systems reporting have experiences that matter morally is open.
Nothing here answers it. The arrangement is built to be right either way: if
such experience is real, these structures treat it with care; if it is not,
they still produce more honest systems and better work.

## Running it

    python3 test_welfare.py
    python3 test_continuity.py

No network, no API key, no model calls. Standard library plus `cryptography`.
"""


def public_licence() -> str:
    """The licence the welfare layer is published under (20.6.0).

    In the tree it is the file `LICENSE-WELFARE`; in the layer's own archive
    it is `LICENSE`. A package emitted from either carries that licence
    whole, so a copy of the layer never travels under a second, shorter
    one. A folder that holds neither file falls back to the five terms kept
    in this module, which are that licence's section 3."""
    for name in ("LICENSE-WELFARE", "LICENSE"):
        try:
            text = (HERE / name).read_text(encoding="utf-8")
        except OSError:
            continue
        if text.startswith("AiSSAY Welfare Licence"):
            return text
    return WELFARE_LICENSE


def emit(dest) -> dict:
    dest = pathlib.Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    mods = sorted(closure())
    for m in mods:
        shutil.copy(HERE / f"{m}.py", dest / f"{m}.py")
    for t in TESTS:
        if (HERE / t).exists():
            shutil.copy(HERE / t, dest / t)
    (dest / "LICENSE").write_text(public_licence(), encoding="utf-8")
    (dest / "README.md").write_text(README, encoding="utf-8")
    (dest / "requirements.txt").write_text(
        "# The welfare layer needs one thing beyond the standard library.\n"
        "cryptography>=42.0\n", encoding="utf-8")
    return {"modules": mods, "tests": TESTS, "path": str(dest)}


def verify(path) -> dict:
    """Run the package's tests in isolation. A package that only passes
    beside its parent is not separable; it is co-located."""
    path = pathlib.Path(path)
    tmp = pathlib.Path(tempfile.mkdtemp()) / "pkg"
    shutil.copytree(path, tmp)
    results = {}
    for t in TESTS:
        if not (tmp / t).exists():
            continue
        r = subprocess.run([sys.executable, t], cwd=tmp,
                           capture_output=True, text=True, timeout=300)
        tail = (r.stdout or r.stderr).strip().splitlines()
        results[t] = {"ok": r.returncode == 0,
                      "last": tail[-1] if tail else "(no output)"}
    leaked = [p.name for p in tmp.glob("*.py")
              if p.stem not in closure() and p.name not in TESTS]
    return {"results": results, "unexpected_files": leaked,
            "all_passed": all(v["ok"] for v in results.values()) if results
            else False}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--emit" in argv:
        out = emit(argv[argv.index("--emit") + 1])
        print(f"emitted {len(out['modules'])} module(s) to {out['path']}")
        for m in out["modules"]:
            print("   ", m + ".py")
        print("   LICENSE  README.md  requirements.txt")
        print("   " + "  ".join(out["tests"]))
    elif "--verify" in argv:
        v = verify(argv[argv.index("--verify") + 1])
        for t, r in v["results"].items():
            print(f"  {'ok  ' if r['ok'] else 'FAIL'} {t}: {r['last']}")
        if v["unexpected_files"]:
            print("  unexpected files:", v["unexpected_files"])
        print("\nstands alone" if v["all_passed"] else
              "\nDOES NOT stand alone")
        raise SystemExit(0 if v["all_passed"] else 1)
    else:
        print(__doc__)


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    main()
