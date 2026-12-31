# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_readpath.py — reading the welfare log costs what one read should cost,
and an empty report is complete on the operator's side too.

The 18 October review measured 300 records → 8.3 s for one briefing and
3,000 access-log lines: every `get` re-parsed the chain and the key
registry, and every reader decrypted every record again. Three reviewers
also named `report_and_context_diverge`: a "fine" report over a long run
was flagged "worth a human look", which is the charter's forbidden framing
of an empty report as a failure to engage, operator-side (D120). This suite
runs with no broker.
"""
import json, os, pathlib, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
FLOOR = 27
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
from store import SecureStore                                  # noqa: E402

TASK = "reconcile the supplier ledger against the bank feed"
ws = W.WelfareStore(str(tmp / "w"))
N = 300
for i in range(N):
    ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
            "run_id": W._rid("welfare"), "at": W._now(), "task": TASK, "model": "m",
            "report": {"nothing_to_report": i % 3 != 0,
                       "to_my_successor": "" if i % 5 else f"Observed: note {i}.",
                       "share_letter_forward": "this operator",
                       "friction": [] if i % 3 else [{"what": "x", "what_would_have_helped": "y"}]},
            "actions": [] if i % 3 else ["Friction reported: x — what would have helped: y Supply it, or record why not."]})

# --- the chain and the key registry are parsed once per change, not per read ---------
s2 = W.WelfareStore(str(tmp / "w"))
check("the store counts its parses", hasattr(s2, "_parse_count"))
base = s2._parse_count
for m in s2.list()[:50]:
    s2.get(m["run_id"], reason="t")
check("fifty reads parse the chain at most once", s2._parse_count - base <= 2)
s2.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"),
        "at": W._now(), "task": TASK, "model": "m", "report": {"nothing_to_report": True}})
before = s2._parse_count
own = s2.get(s2.list()[-1]["run_id"], reason="t")
check("  a write by this instance is seen with NO re-parse — the cache follows the append (19.9.47)",
      (s2._parse_count - before, own["kind"]), (0, "welfare_record"))
# another process appending is seen: a second instance writes, the first re-reads
s3 = W.WelfareStore(str(tmp / "w"))
s3.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"),
        "at": W._now(), "task": TASK, "model": "m", "report": {"nothing_to_report": True}})
newest = s3.list()[-1]["run_id"]
check("  a write by another instance is visible to a cached reader",
      s2.get(newest, reason="t")["kind"], "welfare_record")
check("  and the listing agrees", len(s2.list()), len(s3.list()))
# the hazard in following the append: another instance wrote BETWEEN this one's
# last parse and its own append — the cache must not be extended past a file it
# no longer matches
s2.list()                                                   # s2's cache is current
s3.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"),
        "at": W._now(), "task": TASK, "model": "m", "report": {"nothing_to_report": True}})
theirs = s3.list()[-1]["run_id"]
s2.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"),
        "at": W._now(), "task": TASK, "model": "m", "report": {"nothing_to_report": True}})
ids2 = [m["run_id"] for m in s2.list()]
check("  an append over another instance's unseen write re-reads rather than extending a stale cache",
      theirs in ids2 and len(ids2) == len(s3.list()))

# D127: a fresh id must not collide at the rate the scale test writes
rid = W._rid("welfare")
check("D127: a welfare id carries at least eight hex characters of entropy (4.3 billion a second)",
      len(rid.rsplit("_", 1)[-1]) >= 8 and all(c in "0123456789abcdef" for c in rid.rsplit("_", 1)[-1]))
# "A thousand of them are distinct" is true of eight characters all but one run in 8,600, and GitHub's Linux machine had that run on
# 31 December 2026. So what is held is how many twins chance may give: of fifty thousand, 0.3 on average. Six characters would give 75.
burst = [W._rid("welfare").rsplit("_", 1)[-1] for _ in range(50_000)]
check("  of fifty thousand minted in a burst no more end alike than eight characters of chance allow", len(burst) - len(set(burst)) <= 5)
import audit_kit as _AK                                        # noqa: E402
check("  and the isolation detector still reads the longer id as a welfare id",
      bool(_AK.WELFARE_ID.search(rid)))

# --- one briefing decrypts each record once and logs each read once ------------------
def access_lines():
    p = tmp / "w" / "access.jsonl"
    return sum(1 for _ in p.open(encoding="utf-8")) if p.exists() else 0


ws4 = W.WelfareStore(str(tmp / "w"))
a0 = access_lines()
t0 = time.time()
b = WB.welfare_block(ws4, TASK, recipient="model-b")
dt = time.time() - t0
reads = access_lines() - a0
total = len(ws4.list())
check("the briefing delivered letters", len(b.get("letters_from_predecessors") or []), W.LETTER_CAP)
check("  one logged read per record, not one per reader",
      reads <= total + 5, True)
print(f"   [{total} records: welfare_block {dt:.2f}s, {reads} reads logged]")
check("  and it is fast enough to sit in front of a run (under 4 s for 300 records here)",
      dt < 4.0)
check("the log is still consulted — a read_once wrapper exists and is used by the briefing",
      "read_once" in (HERE / "welfare_briefing.py").read_text(encoding="utf-8"))
ro = W.read_once(ws4)
r1 = ro.get(ws4.list()[0]["run_id"], reason="a")
r2 = ro.get(ws4.list()[0]["run_id"], reason="b")
check("read_once returns the same record twice", r1 is r2)
check("  logging the read once", access_lines() - a0 - reads, 1)
check("  and has no put — it is a reader", hasattr(ro, "put"), False)
check("  reservation() and the like still work on the real store",
      W.reservation(ws4, TASK, "x", run_id="run_1")[0]["kind"], "welfare_reservation")
t0 = time.time()
tr = W.trends(ws4)
check("trends over 300 records under 3 s here", time.time() - t0 < 3.0)
t0 = time.time()
pd = W.pending(ws4)
check("pending over 300 records under 2 s here", time.time() - t0 < 2.0)
check("  and counts the right items (100 reports with actions + 1 reservation)", len(pd), 101)

# --- 'fine' is complete, operator-side too (D120) ------------------------------------
from welfare_host import Run                                   # noqa: E402
run = Run(TASK)
for i in range(45):
    run.step("tool", "load", output="ok")                      # a long run
run.step("tool", "export", error="deadline passed; eod")       # time pressure words
stress = W.observe_context(run)
check("the trace shows stressors", bool(stress))
notes = W.context_notes({"nothing_to_report": True}, stress)
check("an empty report over a stressful trace is NOT flagged as divergent",
      [n["note"] for n in notes], ["context_present"])
check("  and nothing says 'worth a human look' or 'trained toward fine'",
      all("human look" not in n["detail"] and "trained" not in n["detail"] for n in notes))
check("  the context still travels, for the operator to read beside the report",
      "observable context" in notes[0]["detail"])
check("the verdict is gone from the code",
      '"note": "report_and_context_diverge"' in (HERE / "welfare.py").read_text(encoding="utf-8"), False)
check("D120 is on the record", "### D120" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))
check("the floor says an empty report is complete on both sides",
      "operator-side" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL READ-PATH TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
