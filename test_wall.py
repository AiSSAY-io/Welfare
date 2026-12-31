# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_wall.py — the wall between the welfare log and the work record holds
in both directions, and the product carries no function that joins them.

The 18 October review found the wall one-way: the audit kit proved no work
record named a welfare record, while every welfare record carried a plain
work run id and `strain_report` joined the two and recommended routing.
Three outside models, asked which charter commitment they would not
believe, all named NEVER WEAPONIZE and pointed at that function (D115).

This suite runs with no broker: a welfare store, an evidence store, the
audit kit.
"""
import json, os, pathlib, re, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402,F401
FLOOR = 31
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
import audit_kit as AK                                         # noqa: E402
import evidence_grade as _EG                                   # noqa: E402
from store import SecureStore                                  # noqa: E402
from welfare_host import Run                                   # noqa: E402

WORK_ID = re.compile(r"\brun_\d{8}_\d{6}_[0-9a-f]{6}\b")
RUN = "run_20261018_161113_9a4832"

# --- the one-way reference ---------------------------------------------------------
ref = W.work_ref(RUN)
check("a work ref is one-way", ref.startswith("wrk-") and RUN not in ref)
check("  deterministic", W.work_ref(RUN), ref)
check("  distinct per run", W.work_ref("run_20261018_161113_9a4833") != ref)
check("  empty in, empty out", W.work_ref(""), "")

ws = W.WelfareStore(str(tmp / "w"))
# marks and reservations are keyed by the ref, found by the plain id
mk, _ = W.mark(ws, RUN, "the criteria table is ambiguous", step=3)
check("a mark stores the ref, not the id", mk["about_run"], ref)
check("  and is found by the plain id", [m["note"] for m in W.marks_for(ws, RUN)],
      ["the criteria table is ambiguous"])
check("  and by the ref", len(W.marks_for(ws, ref)), 1)
rv, _ = W.reservation(ws, "work the queue", "medical data in the inputs", run_id=RUN)
check("a reservation stores the ref", rv["about_run"], ref)
check("  and the briefing's view carries the ref, never the id",
      W.reservations_for(ws, "work the queue")[0]["from_run"], ref)


# --- a captured report names no work record ---------------------------------------------
class _Resp:
    def __init__(self, text):
        self.content = [type("B", (), {"type": "text", "text": text})()]


class _Client:
    class messages:                                             # noqa: N801
        @staticmethod
        def create(**kw):
            return _Resp(json.dumps({"nothing_to_report": False,
                                     "friction": [{"what": "x", "what_would_have_helped": "y"}]}))


run = Run("work the queue")
run.run_id = RUN
run.step("tool", "load_pa_queue", output="4 pending")
rec, entry, acts = W.capture_welfare(_Client(), run, "out", store=ws,
                                     evidence_run_id=RUN, followups=False)
check("the record carries the ref", rec.get("work_ref"), ref)
check("  and no evidence_run_id key", "evidence_run_id" in rec, False)
check("  and no plain work id anywhere in it", WORK_ID.findall(json.dumps(rec, default=str)), [])
check("  marks were still found for the run", rec["report"].get("_marks_offered"), 1)

# --- the product has no join ------------------------------------------------------------
check("strain_report is gone from the welfare module", hasattr(W, "strain_report"), False)
src = (HERE / "welfare.py").read_text(encoding="utf-8")
check("  and the routing sentence with it", "Route strained runs" in src, False)
check("  and nothing in the product imports the research module",
      [p.name for p in HERE.glob("*.py")
       if re.search(r"^\s*(from|import) research_strain", p.read_text(encoding="utf-8"), re.M)
       and p.name not in ("test_edge.py",)], [])

# --- the audit kit checks both directions ---------------------------------------------
ev = SecureStore(str(tmp / "ev"), actor="t")
ev.put({**_EG.stamp(_EG.OPERATIONAL), "kind": "run", "run_id": RUN, "task": "work the queue"})
iso = AK.check_isolation(tmp / "ev", tmp / "w", HERE)
check("work records carry no welfare id", iso["isolation_records"]["ok"])
check("welfare records carry no work id", iso["isolation_welfare_records"]["ok"],
      True)
check("  and the check says how many it read",
      "welfare record(s) read" in iso["isolation_welfare_records"]["detail"])
# a legacy record with a plain work id is named, not hidden
legacy = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
          "run_id": W._rid("welfare"), "at": W._now(), "task": "t", "model": "m",
          "report": {"nothing_to_report": True}, "evidence_run_id": RUN}
ws.put(legacy)
iso2 = AK.check_isolation(tmp / "ev", tmp / "w", HERE)
check("a welfare record naming a work record fails the check",
      iso2["isolation_welfare_records"]["ok"], False)
check("  and is named", iso2["isolation_welfare_records"]["offenders"][0]["run_id"],
      legacy["run_id"])
check("  with the key or id it carried",
      any("evidence_run_id" in str(x) or RUN in str(x)
          for x in iso2["isolation_welfare_records"]["offenders"][0]["identifiers"]))
check("the check is required, not advisory", "isolation_welfare_records" in AK.REQUIRED)
# the honest remedy for a legacy record: a correction in the welfare log,
# naming it under D115 — listed in the statement, not hidden, not failing
import correction as _corr                                       # noqa: E402
_corr.issue(ws, [legacy["run_id"]], fault="D115",
            what_was_wrong="sealed before 19.9.34 with the plain work run id",
            issued_by="test")
iso3 = AK.check_isolation(tmp / "ev", tmp / "w", HERE)
check("a corrected legacy record no longer fails the check", iso3["isolation_welfare_records"]["ok"])
check("  but is listed as legacy under the correction",
      iso3["isolation_welfare_records"]["legacy_corrected"][0]["run_id"], legacy["run_id"])
check("  and the detail says so", "not hidden" in iso3["isolation_welfare_records"]["detail"])
check("a correction under another fault covers nothing", (lambda: (
    _corr.issue(ws, ["welfare_other"], fault="D99", what_was_wrong="x", issued_by="t"),
    AK.check_isolation(tmp / "ev", tmp / "w", HERE)["isolation_welfare_records"]["ok"])[1])())

# --- the words -----------------------------------------------------------------------------
cs = W.custody_statement(ws)
check("the custody statement no longer claims an absence of join keys",
      "absence of join keys" in json.dumps(cs), False)
check("  and says what the ref does", "one-way" in json.dumps(cs))
floor = (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
check("the floor states both directions", "both directions" in floor and "work_ref" in floor)
check("D115 is on the record", "### D115" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL WALL TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
