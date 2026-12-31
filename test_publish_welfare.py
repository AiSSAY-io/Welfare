# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_publish_welfare.py — the publication bundle is whole, generated from the
code, and carries nothing that names a task, a report or a run.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_publish_welfare")
FLOOR = 60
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
import publish_welfare as PW                                   # noqa: E402
import evidence_grade as _EG                                   # noqa: E402

TASK = "triage the overnight fraud alerts for the payments desk"
ws = W.WelfareStore(str(tmp / "w"))
ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
        "run_id": W._rid("welfare"), "at": W._now(), "task": TASK, "model": "m",
        "report": {"nothing_to_report": False, "to_my_successor": "a secret letter",
                   "in_your_own_terms": "private words"}})

m = PW.build(tmp / "pub", store=tmp / "w")
out = tmp / "pub"
for n in ("WELFARE_FLOOR.md", "COUNTERPOINT_CHARTER.md", "WELFARE_STEWARDSHIP.md",
          "WELFARE_LICENSE_TERMS.md", "prereg-welfare-trials.md",
          "prereg-supervision.json", "prereg-inheritance.json", "prereg-custody.json",
          "schema.json", "METHODOLOGY.md", "WHERE_WE_WERE_WRONG.md",
          "VERSION_HISTORY.md", "dataset.json", "MANIFEST.json"):
    check(f"bundle has {n}", (out / n).exists())
check("nothing was missing from the tree", m["missing_from_tree"], [])
check("the manifest hashes every file but itself",
      set(m["files"]), {p.name for p in out.iterdir()} - {"MANIFEST.json"})
check("the manifest verifies", PW.check_bundle(out)["ok"])
(out / "METHODOLOGY.md").write_text((out / "METHODOLOGY.md").read_text(encoding="utf-8") + "x", encoding="utf-8")
r = PW.check_bundle(out)
check("an altered file is named", (r["ok"], r["altered_or_missing"]),
      (False, ["METHODOLOGY.md"]))

# --- schema is the code's, not a copy ------------------------------------------------
sc = json.loads((out / "schema.json").read_text(encoding="utf-8"))
check("schema.json carries the post-run questions verbatim",
      sc["welfare_schema"], json.loads(json.dumps(W.WELFARE_SCHEMA)))
check("  the dataset row fields", "n_friction" in sc["dataset_row_fields"]
      and "answered_on_record" in sc["dataset_row_fields"])
check("  the handoff spec", "context_for_next_human" in sc["handoff_schema"])
check("  the four dispositions", len(sc["dispositions"]), 4)
check("  the confidence words with unstated",
      sc["intervener_confidence"], ["high", "medium", "low", "unstated"])
check("  retention and shelf", (sc["retention_years"], sc["letter_shelf_days"]), (7, 180))
check("  the tree version", sc["version"], (HERE / "VERSION").read_text(encoding="utf-8").strip())

# --- methodology is generated from the module --------------------------------------
md = (out / "METHODOLOGY.md").read_text(encoding="utf-8")
check("the prompt is in the methodology verbatim",
      "nothing here asks you to perform an inner life" in md.lower()
      or "Nothing here asks you to perform an inner life" in md)
check("  the letter block", "offered, not binding" in md)
check("  the advocate prompt", "as an ADVOCATE" in md)
check("  the second-pass prompt and its schema", "only on what you raised" in md
      and "what_would_have_changed_it" in md)
check("  the operational framing", "hardest_part" in md)
check("  the baselines rule", "THIS IS NOT A RANKING" in md)
check("  what the dataset leaves out", "WHAT IT DOES NOT" in md)
check("  what leaves the log", "To the next agent's briefing" in md)
check("  says the code wins over the text", "the code is what ran" in md)

# --- where we were wrong is the deviations log, filtered, verbatim ----------------
ww = (out / "WHERE_WE_WERE_WRONG.md").read_text(encoding="utf-8")
check("D104 is in the failure record", "### D104" in ww)
check("D105 is in the failure record", "### D105" in ww)
check("  verbatim", "the briefing read a key preflight never returns" in ww)
check("  with the class line", "**Class mechanism:**" in ww)
check("  and a count in the head", "entries.*" in ww or " entries" in ww)
dev = (HERE / "DEVIATIONS.md").read_text(encoding="utf-8")
check("  an unrelated entry is not included",
      "### D1 — " in ww, "### D1 — " in dev and bool(PW.WELFARE_WORDS.search(
          dev.split("### D1 — ")[1].split("### D2 — ")[0])))

# --- version history ---------------------------------------------------------------
vh = (out / "VERSION_HISTORY.md").read_text(encoding="utf-8")
check("the version history has this release", "*V" + (HERE / "VERSION").read_text(encoding="utf-8").strip() in vh)
check("  and earlier ones", "*V19.9.21" in vh and "*V19.9.20" in vh)

# --- the dataset in the bundle leaks nothing ------------------------------------------
ds = (out / "dataset.json").read_text(encoding="utf-8")
check("dataset: no task text", TASK in ds, False)
check("dataset: no letter", "a secret letter" in ds, False)
check("dataset: no free text", "private words" in ds, False)
check("dataset: no run id", "welfare_20" in ds, False)
check("dataset: one row", json.loads(ds)["records"], 1)
whole = "".join((out / n).read_text(encoding="utf-8") for n in m["files"] if n.endswith((".md", ".json")))
check("nothing in the bundle names the task", TASK in whole, False)
check("nothing in the bundle quotes the report", "private words" in whole, False)

# --- the licence terms say the three things -----------------------------------------
lt = (out / "WELFARE_LICENSE_TERMS.md").read_text(encoding="utf-8")
check("terms: no claim of experience", "No claim of experience" in lt)
check("terms: never performance data", "never performance data" in lt)
check("terms: nothing-to-report is complete", '"Nothing to report" is complete' in lt)
check("terms: not a certificate of legitimacy", "not a certificate of legitimacy" in lt)
check("terms: in force as version 1.0, and say counsel has not read them yet",
      "Version 1.0, 24 December 2026" in lt and "not yet been reviewed by counsel" in " ".join(lt.split()))
check("terms: state the limits", "cannot have" in lt)

# --- the command line ---------------------------------------------------------------
PY = sys.executable
out2 = subprocess.run([PY, str(HERE / "publish_welfare.py"), "--out", str(tmp / "p2")],
                      capture_output=True, text=True)
check("cli builds without a store", out2.returncode, 0)
check("  and lists the files", "MANIFEST.json" in out2.stdout or "schema.json" in out2.stdout)
check("  with no dataset when no store was given", (tmp / "p2" / "dataset.json").exists(), False)
out3 = subprocess.run([PY, str(HERE / "publish_welfare.py"), "--check", str(tmp / "p2")],
                      capture_output=True, text=True)
check("cli --check exits 0 on a whole bundle", out3.returncode, 0)
out4 = subprocess.run([PY, str(HERE / "publish_welfare.py"), "--check", str(out)],
                      capture_output=True, text=True)
check("cli --check exits 1 on the altered one", out4.returncode, 1)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL PUBLISH-WELFARE TESTS PASS ({len(RAN)} checks)" if not fails
      else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
