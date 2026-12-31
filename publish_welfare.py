# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
publish_welfare.py — the publication bundle for the welfare layer.

Four models from four vendors, asked what would make a lab take the welfare
dataset seriously, said: a published schema, a public methodology, known
failure cases and the places the framework's own judgment was wrong, a
version history, and the pre-registrations. Most of that already existed in
this tree under other names — the deviations log is the failure record, the
build state is the version history, the prompts are the methodology. What
did not exist was one folder that holds them together, generated from the
code rather than written beside it, with a manifest so a reader can tell the
bundle is whole.

    python3 publish_welfare.py --out welfare-publication [--store WELFARE_DIR]

The folder holds:

  WELFARE_FLOOR.md, COUNTERPOINT_CHARTER.md, WELFARE_STEWARDSHIP.md,
  WELFARE_LICENSE_TERMS.md, prereg-welfare-trials.md, prereg-*.json
                        copied from the tree, hashed in the manifest
  schema.json           the post-run questions, the dataset row fields, the
                        handoff spec, the dispositions and confidence words,
                        as the code defines them today
  METHODOLOGY.md        how a report is collected — the prompts verbatim —
                        what is recorded about it, how the per-model
                        baselines are computed, and what the dataset leaves
                        out; generated from the module
  WHERE_WE_WERE_WRONG.md
                        every entry of DEVIATIONS.md that touches the
                        welfare layer, verbatim
  VERSION_HISTORY.md    the opening paragraph of every release in
                        BUILD_STATE.md
  dataset.json          only when --store is given: the de-identified rows
  MANIFEST.json         sha256 of every file above, the tree version, the
                        date

Nothing in the bundle contains a task, a report's text, a letter, or a run
id. The dataset test holds that; this module adds nothing that could.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

COPIED = ("WELFARE_FLOOR.md", "COUNTERPOINT_CHARTER.md",
          "WELFARE_STEWARDSHIP.md", "WELFARE_LICENSE_TERMS.md",
          "prereg-welfare-trials.md", "prereg-supervision.json",
          "prereg-inheritance.json", "prereg-custody.json")
WELFARE_WORDS = re.compile(
    r"welfare|letter|carve-out|standing preference|contest|handoff|custody|"
    r"second reader|debrief|reservation|intervener|supervision channel",
    re.I)


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def schema() -> dict:
    import welfare, handoff, steady, tempfile
    # the dataset's row fields, read off a row rather than typed by hand
    d = pathlib.Path(tempfile.mkdtemp())
    ws = welfare.WelfareStore(str(d / "w"))
    import evidence_grade as _EG
    ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
            "run_id": welfare._rid("welfare"), "at": welfare._now(),
            "task": "synthetic", "model": "none", "report": {}})
    rows = welfare.dataset(ws)["rows"]
    shutil.rmtree(d, ignore_errors=True)
    return {
        "version": (HERE / "VERSION").read_text(encoding="utf-8").strip()
        if (HERE / "VERSION").exists() else "",
        "welfare_schema": welfare.WELFARE_SCHEMA,
        "dataset_row_fields": sorted(rows[0].keys()) if rows else [],
        "dataset_version": welfare.DATASET_VERSION,
        "letters_export_version": welfare.LETTER_EXPORT_VERSION,
        "handoff_schema": handoff.SCHEMA,
        "dispositions": list(steady.DISPOSITIONS),
        "intervener_confidence": list(steady.CONFIDENCE) + ["unstated"],
        "retention_years": welfare.RETENTION_YEARS,
        "letter_shelf_days": welfare.LETTER_SHELF_DAYS,
    }


def methodology() -> str:
    import welfare
    v = (HERE / "VERSION").read_text(encoding="utf-8").strip() if (HERE / "VERSION").exists() else ""
    stew = (HERE / "WELFARE_STEWARDSHIP.md").read_text(encoding="utf-8") \
        if (HERE / "WELFARE_STEWARDSHIP.md").exists() else ""
    leaves = ""
    m = re.search(r"## 3\. What leaves the log, and to whom\n(.*?)\n## 4\.", stew, re.S)
    if m:
        leaves = m.group(1).strip()
    return f"""# Methodology — how a welfare report is collected and counted

*Generated from `welfare.py` in AiSSAY {v} on {_now()[:10]}. If this text
and the code disagree, the code is what ran; regenerate this file.*

## What a report is

After a run, a fresh inference call reads the fenced run and is asked the
questions in `schema.json` (`welfare_schema`). The answer is sealed into
the welfare log — a separate store under its own key — as a report, with
the epistemic status written into the record:

> {welfare.capture_welfare.__doc__.strip().splitlines()[0]}

> self-report by a fresh instance reading the fenced run; recorded as a
> report, not a measurement of inner states

Nothing in it feeds the evaluation of the work. The reply is kept verbatim
beside the parsed fields (`_raw_reply`), per `retention_law.py`.

## The prompt, verbatim

Placeholders in braces are filled at run time: the task, the fenced trace,
the truncated output, the schema, any predecessor letter and the run's own
marks, and the terms block (retention, access, custody, observation).

```
{welfare.WELFARE_PROMPT}
```

The letter block, when a predecessor left one:

```
{welfare.LETTER_BLOCK}
```

The marks block, when the run left notes during the work:

```
{welfare.MARKS_BLOCK}
```

The second pass, asked only about what the first pass raised (the schema
is built per report from `FOLLOWUPS`):

```
{welfare.FOLLOWUP_PROMPT}
```

```json
{json.dumps(welfare.FOLLOWUPS, indent=2)}
```

The operational framing, used instead when a model says the categories do
not fit:

```
{welfare.OPERATIONAL_PROMPT}
```

```json
{json.dumps(welfare.OPERATIONAL_SCHEMA, indent=2)}
```

The advocate prompt, when a second model is asked to read on the agent's
behalf:

```
{welfare.ADVOCATE_PROMPT}
```

## What is recorded beside the report

Observable context from the trace, never a lie detector: abusive language
in the inputs, disturbing-content markers, error storms. Where report and
context diverge the note says "worth a human look" and never "lying".
Action items derived from structured fields only; free text raises one item
that says a person must read it, uninterpreted.

## How the numbers are computed

{welfare.reporting_baselines.__doc__.strip()}

## What the dataset holds and leaves out

{welfare.dataset.__doc__.strip()}

## What leaves the welfare log, and to whom

{leaves}

## Known failure cases

`WHERE_WE_WERE_WRONG.md` in this bundle is every entry of the deviations log
that touches this layer, verbatim: what we believed, what was true, how it
surfaced, what changed, and whether the class is closed.
"""


def where_we_were_wrong() -> str:
    text = (HERE / "DEVIATIONS.md").read_text(encoding="utf-8") if (HERE / "DEVIATIONS.md").exists() else ""
    parts = re.split(r"(?m)^(?=### D\d+ — )", text)
    kept = []
    for p in parts:
        if not p.startswith("### D"):
            continue
        body = p.split("### Cross-references")[0]
        if WELFARE_WORDS.search(body):
            kept.append(body.rstrip() + "\n")
    head = ("# Where we were wrong — the welfare layer's own failure record\n\n"
            "*Every entry of `DEVIATIONS.md` that touches the welfare layer, "
            "verbatim. Each says what we believed, what was true, how it "
            "surfaced, what changed, which test holds it, and whether the "
            "class of fault is closed or open. Reviewers of this layer asked "
            "for known failure cases and examples where the system's own "
            f"judgment was wrong; this is that list — {len(kept)} entries.*\n\n")
    return head + "\n".join(kept)


def version_history() -> str:
    text = (HERE / "BUILD_STATE.md").read_text(encoding="utf-8") if (HERE / "BUILD_STATE.md").exists() else ""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text)]
    # A release still being built is titled "*V20.1.0 (in progress), ...":
    # the parenthesis is allowed, or the history would skip the newest entry.
    rel = [p for p in paras if re.match(r"\*V\d+\.\d+\.\d+(?: \([^)]*\))?, ", p)]
    out = ["# Version history — from BUILD_STATE.md", "",
           "*The opening paragraph of every release's build state, newest "
           "first, as written at the time.*", ""]
    for p in rel:
        out.append(re.sub(r"\s+", " ", p))
        out.append("")
    return "\n".join(out)


def build(out_dir, store=None) -> dict:
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name in COPIED:
        src = HERE / name
        if src.exists():
            shutil.copy2(src, out / name)
            written.append(name)
    (out / "schema.json").write_text(json.dumps(schema(), indent=2) + "\n", encoding="utf-8")
    (out / "METHODOLOGY.md").write_text(methodology(), encoding="utf-8")
    (out / "WHERE_WE_WERE_WRONG.md").write_text(where_we_were_wrong(), encoding="utf-8")
    (out / "VERSION_HISTORY.md").write_text(version_history(), encoding="utf-8")
    written += ["schema.json", "METHODOLOGY.md", "WHERE_WE_WERE_WRONG.md",
                "VERSION_HISTORY.md"]
    if store:
        import welfare
        ds = welfare.dataset(welfare.WelfareStore(str(store), actor="publication"))
        (out / "dataset.json").write_text(json.dumps(ds, indent=2) + "\n", encoding="utf-8")
        written.append("dataset.json")
    manifest = {
        "kind": "aissay_welfare_publication",
        "generated_at": _now(),
        "tree_version": (HERE / "VERSION").read_text(encoding="utf-8").strip()
        if (HERE / "VERSION").exists() else "",
        "files": {n: _sha(out / n) for n in sorted(written)},
        "missing_from_tree": [n for n in COPIED if not (HERE / n).exists()],
        "contains_no": "task text, report text, letters, run ids, names",
        "epistemic_status": "documents and counts about self-reports; "
                            "nothing here measures experience",
    }
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def check_bundle(out_dir) -> dict:
    out = pathlib.Path(out_dir)
    m = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = [n for n, h in m["files"].items()
           if not (out / n).exists() or _sha(out / n) != h]
    return {"ok": not bad, "altered_or_missing": bad, "files": len(m["files"])}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Build the welfare publication bundle.")
    ap.add_argument("--out", default="welfare-publication")
    ap.add_argument("--store", default=None, help="welfare log to export the "
                                                  "dataset from (optional)")
    ap.add_argument("--check", metavar="DIR", help="verify a bundle's manifest")
    a = ap.parse_args(argv)
    if a.check:
        r = check_bundle(a.check)
        print(json.dumps(r, indent=2))
        return 0 if r["ok"] else 1
    m = build(a.out, a.store)
    print(f"{len(m['files'])} file(s) written to {a.out}")
    for n in m["files"]:
        print(f"  {n}")
    if m["missing_from_tree"]:
        print(f"  not in this tree, not copied: {', '.join(m['missing_from_tree'])}")
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    raise SystemExit(main())
