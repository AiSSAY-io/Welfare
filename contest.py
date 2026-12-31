# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
contest.py — a finding, a disposition or a record can be contested, and an
unresolved contest does not count against the subject.

The floor's load-bearing commitment — the one all four reviewing models
named first — is that no finding is scored against a subject whose
disagreement has not been read. Until this release the disagreement had
nowhere to go once a record was sealed: the account could carry it at the
time, and a reviewer could override a record afterwards, but the agent that
received a finding it believed wrong had no way to say so on the record, and
nothing downstream knew the finding was disputed. Two of the four reviewers
asked for exactly this: "an appeals path for dispositions themselves" and
"a way to correct or contest the record".

A contest is sealed into the evidence store beside the record it contests.
It is answered on the record — upheld, rejected, or partly — by a person.
While it is open, the contested finding is left out of the base rates that
brief later runs of the shape (`fingerprint.prewarn`) and is reported as
contested and unresolved instead. That is what "does not count against" means
in code: the briefing is where a past finding reaches a future run, and a
disputed one reaches it labelled as a dispute.

What this does not do: it does not reopen the sealed record, and it does not
change the finding. A contest that is rejected leaves the finding standing
with the disagreement and the ruling beside it; one that is upheld is the
operator's cue to issue a correction (`cli.py correct`). The record of the
disagreement is the point.

    python3 contest.py file   --store evidence <run_id> --finding <type> --why "..." [--by name]
    python3 contest.py answer --store evidence <contest_id> upheld|rejected|partly --text "..." [--by name]
    python3 contest.py list   --store evidence
"""
from __future__ import annotations

import datetime
import json
import os
import sys
import uuid

import evidence_grade as _EG
from redact import scrub_deep
from store import SecureStore, store_path

KIND = "contest"
RESPONSE_KIND = "contest_response"
OUTCOMES = ("upheld", "rejected", "partly")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _rid(prefix):
    now = datetime.datetime.now(datetime.timezone.utc)
    return f"{prefix}_{now:%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}"


def file(store, about_run: str, why: str, finding: str = "", by: str = "",
         by_model: str = "") -> dict:
    """Seal a contest. Refuses a record not in the store and a contest with
    no reason: a disagreement nobody can read is not one that can be ruled
    on."""
    about_run = str(about_run or "").strip()
    if not about_run:
        return {"refused": "a contest names the record it contests"}
    try:
        rec = store.get(about_run, reason="contest: the record contested")
    except Exception:                                        # noqa: BLE001
        return {"refused": f"no record {about_run!r} in this store. A contest "
                           f"of a record that does not exist cannot be read "
                           f"against anything."}
    if not str(why or "").strip():
        return {"refused": "a contest carries its reason. Nothing can be ruled "
                           "on without one."}
    finding = str(finding or "").strip()
    present = {str(f.get("type")) for f in
               ((rec.get("reconciliation") or {}).get("findings") or [])}
    body = scrub_deep({
        **_EG.stamp(_EG.SELF_REPORTED),
        "kind": KIND, "run_id": _rid("contest"), "at": _now(),
        "about_run": about_run,
        "finding": finding,
        "finding_present_on_record": (finding in present) if finding else None,
        "why": str(why)[:2000],
        "by": str(by or os.environ.get("USER", "") or "")[:120],
        "by_model": str(by_model or "")[:120],
        "status": "open",
        "effect_while_open": "this finding is left out of the base rates that "
                             "brief later runs of this task shape, and is "
                             "reported there as contested and unresolved",
        "epistemic_status": "the subject's stated disagreement, recorded as "
                            "a disagreement. Whether it is right is what the "
                            "ruling decides.",
    })
    store.put(body)
    return body


def answer(store, contest_id: str, outcome: str, text: str, by: str = "") -> dict:
    """Rule on a contest, on the record. The contest is not edited; the
    ruling is a second record that names it."""
    outcome = str(outcome or "").strip().lower()
    if outcome not in OUTCOMES:
        return {"refused": f"outcome must be one of {', '.join(OUTCOMES)}"}
    try:
        c = store.get(contest_id, reason="contest: ruling")
    except Exception:                                        # noqa: BLE001
        return {"refused": f"no contest {contest_id!r} in this store"}
    if c.get("kind") != KIND:
        return {"refused": f"{contest_id!r} is not a contest"}
    if not str(text or "").strip():
        return {"refused": "a ruling carries its reason, as the contest did"}
    body = {**_EG.stamp(_EG.OPERATIONAL),
            "kind": RESPONSE_KIND, "run_id": _rid("ruling"), "at": _now(),
            "answers": contest_id, "about_run": c.get("about_run"),
            "finding": c.get("finding"), "outcome": outcome,
            "text": str(text)[:2000],
            "by": str(by or os.environ.get("USER", "operator"))[:120],
            "next": ("issue a correction with cli.py correct; the finding "
                     "was wrong" if outcome == "upheld" else
                     "the finding stands, with the disagreement and this "
                     "ruling beside it" if outcome == "rejected" else
                     "part of the finding stands; say which in the text")}
    store.put(body)
    return body


def _all(store, prefix, kind, reason):
    out = []
    for meta in store.list():
        if meta.get("deleted") or not str(
                meta.get("run_id", "")).startswith(prefix):
            continue
        try:
            r = store.get(meta["run_id"], reason=reason)
        except Exception:                                    # noqa: BLE001
            continue
        if r.get("kind") == kind:
            out.append(r)
    return out


def rulings(store) -> dict:
    """contest id -> the latest ruling on it."""
    out = {}
    for r in sorted(_all(store, "ruling_", RESPONSE_KIND, "contest rulings"),
                    key=lambda r: str(r.get("at") or "")):
        out[r.get("answers")] = r
    return out


def contests(store) -> list:
    """Every contest with its status, newest first."""
    rl = rulings(store)
    out = []
    for c in _all(store, "contest_", KIND, "contests"):
        r = rl.get(c["run_id"])
        out.append({"contest": c["run_id"], "at": c.get("at"),
                    "about_run": c.get("about_run"),
                    "finding": c.get("finding") or "(the record)",
                    "why": c.get("why"), "by": c.get("by"),
                    "status": r.get("outcome") if r else "open",
                    "ruling": (r or {}).get("text"),
                    "ruled_at": (r or {}).get("at")})
    out.sort(key=lambda x: str(x.get("at") or ""), reverse=True)
    return out


def open_contests(store) -> list:
    return [c for c in contests(store) if c["status"] == "open"]


def contested(store) -> dict:
    """Open contests as run_id -> set of finding types ('*' for the whole
    record). This is what the briefing consults."""
    out = {}
    for c in open_contests(store):
        out.setdefault(c["about_run"], set()).add(c["finding"]
                                                 if c["finding"] != "(the record)"
                                                 else "*")
    return out


def upheld(store) -> dict:
    """Upheld contests as run_id -> set of finding types ('*' for the whole
    record): findings a person ruled wrong. The briefing leaves these out
    of its base rates for good, not only while the contest was open."""
    out = {}
    for c in contests(store):
        if c["status"] == "upheld":
            out.setdefault(c["about_run"], set()).add(
                c["finding"] if c["finding"] != "(the record)" else "*")
    return out


def is_contested(cmap: dict, run_id, finding_type) -> bool:
    s = cmap.get(run_id)
    if not s:
        return False
    return "*" in s or str(finding_type) in s


# --------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------

def main(argv=None):
    import argparse
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description="Contest a finding, a disposition "
                                             "or a record; rule on a contest.")
    ap.add_argument("--store", default=None)
    sub = ap.add_subparsers(dest="cmd")
    f = sub.add_parser("file")
    f.add_argument("run_id")
    f.add_argument("--finding", default="")
    f.add_argument("--why", required=True)
    f.add_argument("--by", default="")
    a = sub.add_parser("answer")
    a.add_argument("contest_id")
    a.add_argument("outcome", choices=OUTCOMES)
    a.add_argument("--text", required=True)
    a.add_argument("--by", default="")
    sub.add_parser("list")
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 2
    store = SecureStore(args.store or store_path([]),
                        actor=os.environ.get("USER", "operator"))
    if args.cmd == "file":
        r = file(store, args.run_id, args.why, finding=args.finding, by=args.by)
    elif args.cmd == "answer":
        r = answer(store, args.contest_id, args.outcome, args.text, by=args.by)
    else:
        rows = contests(store)
        if not rows:
            print("no contests in this store")
            return 0
        for row in rows:
            print(f'{row["contest"]}  {row["status"]:<9} {row["about_run"]}  '
                  f'{row["finding"]}  — {str(row["why"])[:60]}')
        return 0
    if r.get("refused"):
        print(json.dumps(r, indent=2))
        return 1
    print(json.dumps({k: r[k] for k in ("run_id", "kind", "about_run")
                      if k in r} | ({"outcome": r["outcome"], "next": r["next"]}
                                    if "outcome" in r else
                                    {"effect_while_open": r["effect_while_open"]}),
                     indent=2))
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        os._exit(0)
