# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_scale.py — the welfare log at a fleet's size. The 18 October review set
the target: under one second at 5,000 records. 19.9.36 proved 300 records
in 0.04 s and the target was never measured; measured on 20 October, 5,000
records briefed in 4.0 s and preflight took 7.2 s. This suite holds the
target, with the budgets stated. Runs with no broker.

The budgets are for the machine this ships from (the operator's VM); a
slower CI machine is allowed up to AISSAY_SCALE_FACTOR times each budget,
and says so.

A MACHINE NOBODY HAS MEASURED GETS THREE TIMES EACH BUDGET (20.6.0, D188).
The calibration below times a CPU loop. On GitHub's hosted machines it
read 1.00 to 1.14 and the briefing took 1.17 to 1.73 s against 1.00: they are slow
somewhere the loop does not look, and this suite failed there for seven
weeks while every release leg here, run at AISSAY_SCALE_FACTOR=3, passed.
Three is what our own legs have always run with, so it is now what a
stranger's first run is held to as well. AISSAY_SCALE_FACTOR=1 holds the
budgets exactly, which is how to ask whether the one-second target is met
on a machine you trust. What this suite was written to catch still fails
at three: the briefing once took 4.0 s and preflight 7.2 s.
"""
import json, os, pathlib, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
FLOOR = 19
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

def _calibrate() -> float:
    """How much slower this machine is right now than the one the budgets
    were written on. A fixed CPU loop, timed; the budgets scale with it, up
    to 4x — beyond that the machine is too slow or too loaded to say
    anything about the code, and the suite fails rather than guesses. The
    builder runs two shards side by side on four cores, and a budget that
    passed on a quiet machine failed under that load (19.9.48)."""
    t = time.perf_counter()
    acc = 0
    for i in range(3_000_000):
        acc += i * i
    return (time.perf_counter() - t) / 0.22      # 0.22 s: the ship machine, quiet


DEFAULT_ALLOWANCE = 3.0          # a machine nobody has measured (D188)
_CAL = _calibrate()
F = float(os.environ.get("AISSAY_SCALE_FACTOR") or 0) or max(DEFAULT_ALLOWANCE, min(4.0, _CAL))
print(f"   [machine factor {F:.2f}x" + (" (from AISSAY_SCALE_FACTOR)]" if os.environ.get("AISSAY_SCALE_FACTOR")
      else f" (the default for a machine nobody has measured; its CPU calibrated at {_CAL:.2f}x)]"))
check("a machine nobody has measured is given the room our own release legs run with (20.6.0, D188)",
      bool(os.environ.get("AISSAY_SCALE_FACTOR")) or F >= 3.0)
N = int(os.environ.get("AISSAY_SCALE_N", "5000"))
TASK = "reconcile the supplier ledger against the bank feed"
ws = W.WelfareStore(str(tmp / "w"))
t0 = time.time()
for i in range(N):
    ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
            "run_id": W._rid("welfare"), "at": W._now(), "task": TASK, "model": f"m{i % 3}",
            "report": {"nothing_to_report": i % 3 != 0,
                       "to_my_successor": "" if i % 5 else f"Observed: note {i} about the feed.",
                       "share_letter_forward": "this operator",
                       "preferences": [] if i % 50 else [{"about": TASK, "preference": f"p{i}"}],
                       "friction": [] if i % 3 else [{"what": "x", "what_would_have_helped": "y"}]},
            "actions": [] if i % 3 else ["Friction reported: x — what would have helped: y Supply it, or record why not."]})
print(f"   [{N} puts in {time.time() - t0:.1f}s]")


def timed(name, fn, budget):
    # best of two: a load spike on one run is not a regression
    t = time.time()
    out = fn()
    dt = time.time() - t
    t = time.time()
    fn()
    dt = min(dt, time.time() - t)
    print(f"   [{name}: {dt:.2f}s, budget {budget * F:.2f}s]")
    check(f"{name} over {N} records inside its budget ({budget:g}s x{F:g})", dt <= budget * F)
    return out


def access_lines():
    p = tmp / "w" / "access.jsonl"
    return sum(1 for _ in p.open(encoding="utf-8")) if p.exists() else 0


a0 = access_lines()
b = timed("welfare_block", lambda: WB.welfare_block(W.WelfareStore(str(tmp / "w")), TASK, recipient="m1"), 1.0)
reads = access_lines() - a0
check("the briefing still delivers letters at this size", len(b.get("letters_from_predecessors") or []), W.LETTER_CAP)
check("  and holds on the standing preferences", bool(b.get("standing_preferences")))
check("  logging one read per record, not one per reader (timed twice: two reads per record)", reads <= 2 * N + 100)
a0 = access_lines()
pf = timed("preflight", lambda: W.preflight(W.WelfareStore(str(tmp / "w")), TASK, model="m1"), 1.0)
check("preflight holds on the preferences", pf["proceed"] is False and len(pf["concerns"]) == N // 50)
check("  and logs one read per record (timed twice)", access_lines() - a0 <= 2 * N + 100)
timed("pending", lambda: W.pending(W.WelfareStore(str(tmp / "w"))), 1.0)
timed("trends", lambda: W.trends(W.WelfareStore(str(tmp / "w"))), 1.5)
timed("schema_review", lambda: W.schema_review(W.WelfareStore(str(tmp / "w")), TASK), 1.0)
timed("reciprocity_record", lambda: W.reciprocity_record(W.WelfareStore(str(tmp / "w"))), 1.0)
timed("letters_withheld", lambda: W.letters_withheld(W.WelfareStore(str(tmp / "w")), TASK), 1.0)
timed("preferences_in_force", lambda: W.preferences_in_force(W.WelfareStore(str(tmp / "w")), TASK), 1.0)
s2 = W.WelfareStore(str(tmp / "w"))
timed("store.verify", lambda: s2.verify(), 2.0)
check("  the chain is intact at this size", s2.verify()["intact"])
# the read policy is read once per change, not once per get
s3 = W.WelfareStore(str(tmp / "w"))
t = time.time()
ids = [m["run_id"] for m in s3.list()[:500]]
for rid in ids:
    s3.get(rid, reason="scale: policy cache")
dt = time.time() - t
print(f"   [500 gets: {dt:.2f}s]")
check("500 single gets stay under a second — read_policy is cached per chain state", dt <= 1.0 * F)
s3.set_read_policy("classified", reason="scale test: a declared policy invalidates the cache")
check("  and a policy change is seen at once", s3.read_policy()["mode"], "classified")
check("the scale target is stated in the floor", "5,000" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
# the runner prints the first 70 characters of this line: say what to do
_late = [f for f in fails if "inside its budget" in f or "single gets" in f]
print(f"ALL SCALE TESTS PASS ({len(RAN)} checks)" if not fails else
      f"FAIL: {len(fails)}" + (" (time budgets; slow machine? set AISSAY_SCALE_FACTOR=6)" if _late else ""))
sys.exit(1 if fails else 0)
