# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_pilot.py — the pilot kit on the product side: the notice for the people
beside the agents is generated from the deployment's own records and says
what is true of it; the pilot is registered with its lines and the vendor's
predictions before any pilot starts. Runs with no broker.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_pilot")
FLOOR = 24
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

ws = W.WelfareStore(str(tmp / "w"))
n = W.floor_notice(ws)
check("the notice says what is recorded", "What is recorded" in n and "self-report" in n.replace("own report", "self-report"))
check("  who can read it, from the custody statement", "one key opens this log" in n and "the operator alone" in n)
check("  that the access log has not been reviewed, when it has not", "has not yet been reviewed" in n)
check("  how long it is kept, from the constant", f"{W.RETENTION_YEARS} years" in n)
check("  what it may never be used for", "never be used for" in n and "AWAY" in n and "licence" in n)
check("  how to raise a concern", "access-review" in n and "escalate" in n)
check("  that the two logs are kept apart by code, not policy", "one-way reference" in n)
check("  and that it was generated, with the date", "Generated" in n and "from the deployment's records" in n)
W.access_review(ws, by="A. Abdein", finding="first review")
n2 = W.floor_notice(ws)
check("after a review the notice names the date", "last reviewed by a named person on 20" in n2)
W.record_custody(ws, 3, 2, ["Ann", "Bo", "Cy"], where="/elsewhere", by="A. Abdein")
n3 = W.floor_notice(ws)
check("after a custody split the notice says so", "split: 2 of 3" in n3)
check("the notice never carries a run id", not any(p in n3 for p in ("welfare_", "w_2026", "areview_", "custody_")))

PY = sys.executable
out = subprocess.run([PY, str(HERE / "welfare.py"), "--notice", "--out", str(tmp / "NOTICE.md"),
                      "--store", str(tmp / "w")], capture_output=True, text=True, env=dict(os.environ))
check("--notice writes a file", out.returncode == 0 and (tmp / "NOTICE.md").exists())
check("  with the same text", (tmp / "NOTICE.md").read_text(encoding="utf-8") == n3)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--notice", "--store", str(tmp / "nope")],
                     capture_output=True, text=True, env=dict(os.environ))
check("  and is read-only: a missing log is refused, not created",
      out.returncode != 0 and not (tmp / "nope").exists())

reg = json.loads((HERE / "prereg-pilot.json").read_text(encoding="utf-8"))
check("the pilot is registered", reg["kind"] == "preregistration" and reg["spec"]["protocol"] == "PILOT_PROTOCOL.md")
check("  with thirteen endpoints and a line for each",
      len(reg["spec"]["endpoints"]) == 13 and set(reg["spec"]["endpoints"]) == set(reg["spec"]["lines"]))
check("  the vendor's predictions on the record", "answered_rate_7d" in reg["spec"]["predictions_on_record"]["vendor"])
check("  and the company's slot open until day one", "before day one" in reg["spec"]["predictions_on_record"]["company"])
check("  what would fail it, stated", "welfare_in_routing above 0" in reg["spec"]["what_would_fail_it"])
check("  and what a pass would not show", "inner state" in reg["spec"]["what_a_positive_result_would_not_show"])
import prereg                                                  # noqa: E402
check("  the registration is intact",
      prereg.check(dict.fromkeys(reg["spec"]["endpoints"]), str(HERE / "prereg-pilot.json"))["intact"])
proto = (HERE / "PILOT_PROTOCOL.md").read_text(encoding="utf-8")
check("the protocol carries every endpoint by name", all(e in proto for e in reg["spec"]["endpoints"]))
check("  says the robot adapter is not in it", "not part of this protocol" in proto)
check("  and that a failed pilot is published", "failed pilot is published" in proto)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL PILOT TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
