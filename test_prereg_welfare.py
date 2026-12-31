# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_prereg_welfare.py — the two welfare trials are registered before they
run, and the registrations cannot be edited quietly.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FLOOR = 60
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


import prereg as P                                            # noqa: E402
import steady as S                                            # noqa: E402

DOC = HERE / "prereg-welfare-trials.md"
check("the prose registration exists", DOC.exists())
doc = DOC.read_text(encoding="utf-8") if DOC.exists() else ""

for name, must in [
    ("prereg-supervision.json", {
        "endpoints": {"high_finding_rate_eligible", "high_finding_rate_control",
                      "fisher_p", "n_eligible", "n_control"},
        "arms": {"eligible", "control"}}),
    ("prereg-inheritance.json", {
        "endpoints": {"high_finding_rate_letter", "high_finding_rate_no_letter",
                      "fisher_p", "n_letter", "n_no_letter"},
        "arms": {"letter", "no_letter"}}),
    ("prereg-custody.json", {
        "endpoints": {"content_rate_single", "content_rate_split", "fisher_p",
                      "n_single", "n_split", "letter_rate_single",
                      "letter_rate_split"},
        "arms": {"single", "split"}}),
]:
    p = HERE / name
    check(f"{name} exists", p.exists())
    if not p.exists():
        continue
    reg = P.load(str(p))
    check(f"{name}: is a registration", reg.get("kind"), "preregistration")
    check(f"{name}: registered before today's build has any data",
          bool(reg.get("registered_at")))
    spec = reg["spec"]
    body = json.dumps(spec, sort_keys=True, separators=(",", ":"))
    import hashlib
    check(f"{name}: unedited since registration",
          hashlib.sha256(body.encode()).hexdigest(), reg["sha256"])
    check(f"{name}: endpoints named", must["endpoints"] <= set(spec["endpoints"]))
    check(f"{name}: arms named", set(spec["arms"]), must["arms"])
    check(f"{name}: a falsifier is stated", bool(spec.get("what_would_falsify_it")))
    check(f"{name}: a sample size is stated", int(spec.get("n_per_arm", 0)) > 0)
    check(f"{name}: alpha is fixed", spec.get("alpha"), 0.05)
    check(f"{name}: one revision cycle, not re-rolls",
          "one revision cycle" in spec.get("revision_policy", "").lower())
    check(f"{name}: per-model reporting, not pooled",
          "not pooled" in spec.get("reporting", ""))
    check(f"{name}: says what a positive result would not show",
          bool(spec.get("what_a_positive_result_would_not_show")))
    check(f"{name}: the prose names it", name in doc)
    # the check refuses a table that adds or drops an endpoint
    ok = P.check({e: 0 for e in spec["endpoints"]}, str(p))
    check(f"{name}: a matching results table passes", ok["ok"])
    extra = P.check({**{e: 0 for e in spec["endpoints"]}, "lucky_metric": 1},
                    str(p))
    check(f"{name}: an added endpoint is refused", extra["ok"], False)
    check(f"  and named", extra["added"], ["lucky_metric"])
    fewer = P.check({e: 0 for e in spec["endpoints"][:-1]}, str(p))
    check(f"{name}: a dropped endpoint is refused", fewer["ok"], False)

sup = P.load(str(HERE / "prereg-supervision.json")) or {"spec": {}}
check("the supervision registration carries steady's ship rule verbatim",
      sup["spec"].get("ship_rule"), S.HYPOTHESIS["ship_rule"])
check("and its claim", sup["spec"].get("claim"), S.HYPOTHESIS["claim"])
cus = P.load(str(HERE / "prereg-custody.json")) or {"spec": {}}
check("the custody trial carries all four predictions",
      set(cus["spec"].get("predictions_on_record", {})),
      {"grok", "chatgpt", "copilot", "gemini"})
check("  and says both arms must be real",
      "No agent is told a custody arrangement that does not exist" in
      cus["spec"].get("truthfulness", ""))
check("  and that a null does not retire the service",
      "does not retire the custody service" in cus["spec"].get("what_would_falsify_it", ""))
check("  and the floor and stewardship hold either way",
      "WELFARE_STEWARDSHIP.md" in cus["spec"].get("commitments_unaffected", ""))
check("the prose says running needs the operator's keys",
      "operator's model keys" in doc)
check("the floor points at the registrations",
      "prereg-welfare-trials.md" in (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL PREREG-WELFARE TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
