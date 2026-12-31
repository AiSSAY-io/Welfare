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

THE DISK IS MEASURED TOO (20.11.1, D230). Six times each budget was still not
enough on one of GitHub's Windows machines, on a day when another took half the
time: what those machines are slow at is opening files, and reading a record
opens four. So a budget that is missed is asked one more question: how long
does this machine need just to open the same files and write the same lines,
with nothing else done? Three times that is added to the budget, and the
function is timed again. On a machine with quick files it adds a quarter of a
second, so the 4.0 s and the 7.2 s still fail there.
"""
import json, os, pathlib, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
FLOOR = 21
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


def files_alone(sample=1000):
    """Seconds this machine needs to open every record's file once and write one
    line about each, as a read of the log must, with none of the log's own
    work done. Measured on a sample, at the moment it is asked for."""
    blobs = [p for p in (tmp / "w" / "blobs").iterdir() if p.is_file()]
    d = pathlib.Path(tempfile.mkdtemp(dir=str(tmp)))
    line = "x" * 600 + "\n"
    t = time.perf_counter()
    for p in blobs[:sample]:
        p.read_bytes()
        with (d / ".lock").open("a", encoding="utf-8"):
            with (d / "log.jsonl").open("a", encoding="utf-8") as f:
                f.write(line)
            (d / "log.jsonl").stat()
    return (time.perf_counter() - t) * N / max(1, min(sample, len(blobs)))


FILES_ROOM = 3


def allowed_for(budget, factor, files=0.0):
    """The seconds a pass over the log may take: the budget, scaled for the
    processor, and room for the files where opening them is the slow part."""
    return budget * factor + FILES_ROOM * files


check("with quick files, what this suite was written to catch still fails: a briefing of 4.0 s, a preflight of 7.2 s (D230)",
      [t <= allowed_for(1.0, 3.0, 0.15) for t in (0.9, 4.0, 7.2)], [True, False, False])
check("  where opening the files alone takes two seconds, an honest pass is let through and one that reads everything three times is not",
      [t <= allowed_for(1.0, 6.0, 2.0) for t in (8.0, 24.0)], [True, False])


def timed(name, fn, budget):
    # best of two: a load spike on one run is not a regression
    def once():
        t = time.time()
        got = fn()
        timed.runs += 1
        return got, time.time() - t
    timed.runs = 0
    out, dt = once()
    dt = min(dt, once()[1])
    allowed, said = allowed_for(budget, F), ""
    if dt > allowed:
        # slow, or slow at what the CPU loop does not look at (D230)?
        files = files_alone()
        allowed = allowed_for(budget, F, files)
        dt = min(dt, once()[1])
        said = f", with room for its files, which alone take {files:.2f}s here"
    print(f"   [{name}: {dt:.2f}s, budget {allowed:.2f}s{said}]")
    check(f"{name} over {N} records inside its budget ({budget:g}s x{F:g}{said})", dt <= allowed)
    return out


def access_lines():
    p = tmp / "w" / "access.jsonl"
    return sum(1 for _ in p.open(encoding="utf-8")) if p.exists() else 0


a0 = access_lines()
b = timed("welfare_block", lambda: WB.welfare_block(W.WelfareStore(str(tmp / "w")), TASK, recipient="m1"), 1.0)
reads, runs = access_lines() - a0, timed.runs
check("the briefing still delivers letters at this size", len(b.get("letters_from_predecessors") or []), W.LETTER_CAP)
check("  and holds on the standing preferences", bool(b.get("standing_preferences")))
check("  logging one read per record, not one per reader (a read per record for each time it was run)", N <= reads / runs <= N + 50)
a0 = access_lines()
pf = timed("preflight", lambda: W.preflight(W.WelfareStore(str(tmp / "w")), TASK, model="m1"), 1.0)
check("preflight holds on the preferences", pf["proceed"] is False and len(pf["concerns"]) == N // 50)
check("  and logs one read per record", N <= (access_lines() - a0) / timed.runs <= N + 50)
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
print(f"ALL SCALE TESTS PASS ({len(RAN)} checks), the files alone {files_alone():.2f}s" if not fails else
      f"FAIL: {len(fails)}" + (" (time budgets; slow machine? set AISSAY_SCALE_FACTOR=6)" if _late else ""))
sys.exit(1 if fails else 0)
