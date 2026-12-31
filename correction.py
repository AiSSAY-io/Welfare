# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
correction.py — sealing the fact that an earlier record was wrong.

A deviation log covers the code. It does not reach the records the code
already sealed. When a fault is found in the machinery that produces
evidence, the artifacts made under it are still out there, still verifying,
still saying whatever they said — and a chain that can only be appended to
is exactly the right place to say otherwise.

The rule is append, never overwrite. Editing a sealed record to make it
honest would destroy the one property that makes it evidence, and a store
that quietly improves its own history is worth nothing. So a correction is
its own record, sealed like any other, naming the runs it corrects and what
was wrong with them. Both stand. A reader who pulls the original finds the
correction attached to it; a reader who pulls the correction is told which
records it speaks about.

    from correction import issue, corrections_for, is_corrected

    issue(store, ["run_2026..."],
          fault="D13",
          what_was_wrong="sealed clean over a reconciliation that never ran",
          issued_by="a.abdein")

A correction does not claim to know what the original run SHOULD have said.
It cannot: the checks that did not run still have not run, and inventing
their output would be a worse fault than the one being corrected. It says
what was not done, and leaves the record's claims standing as claims nobody
checked.
"""

from __future__ import annotations
import datetime

UTC = datetime.timezone.utc

TYPE = "correction"


def issue(store, affected, fault: str, what_was_wrong: str,
          issued_by: str = "", remedy: str = "", reason: str = ""):
    """Seal a correction naming the records it corrects.

    affected          run ids this correction speaks about. Required and
                      non-empty: a correction that names nothing corrects
                      nothing and would sit in the chain looking like
                      diligence.
    fault             the deviation id, where there is one (D13).
    what_was_wrong    what the affected records claimed that was not true.
    remedy            what a reader should do with them now.
    """
    affected = [str(a) for a in (affected or []) if str(a).strip()]
    if not affected:
        raise ValueError(
            "a correction must name the records it corrects. An unattached "
            "correction is a note, and notes do not change what a record "
            "means to whoever reads it next.")
    if not str(what_was_wrong).strip():
        raise ValueError(
            "a correction must say what was wrong. 'This record has been "
            "corrected' tells a reader to distrust it without telling them "
            "what to distrust.")
    now = datetime.datetime.now(UTC).isoformat()
    rec = {
        # "not a run — this record corrects other records", as the coverage
        # line below says. The store's own entry about its own contents.
        **__import__("evidence_grade").stamp("operational"),
        "schema_version": "0.2",
        "run_id": f"correction_{now.replace(':', '').replace('-', '')[:15]}_"
                  f"{abs(hash(tuple(affected))) % 0xffffff:06x}",
        "type": TYPE,
        "captured_at": now,
        "corrects": affected,
        "fault": str(fault or "unattributed"),
        "what_was_wrong": str(what_was_wrong),
        "remedy": str(remedy or "treat the finding counts in the affected "
                                "records as unknown rather than clean"),
        "reason": str(reason or ""),
        "issued_by": str(issued_by or "unattributed"),
        # A correction is a statement about records, not an observation of
        # work. It must never be mistaken for a run: no trace, no account,
        # and a coverage line that says so in words rather than leaving the
        # absence of a trace to be interpreted.
        "trace": [],
        "coverage": "not a run — this record corrects other records",
        "needs_human_review": True,
        "limits": "This correction does not say what the affected runs "
                  "should have reported. The checks that did not run still "
                  "have not run, and supplying their output after the fact "
                  "would be a worse fault than the one being corrected.",
    }
    if store is not None:
        store.put(rec)
    return rec


def corrections_for(store, run_id: str) -> list:
    """Every correction in this store that names `run_id`.

    Reads the chain index where it can and falls back to opening records,
    because a store sealed before corrections existed has no index field
    for them and must still be searchable — a remedy that only works on
    stores created after the remedy is not a remedy.
    """
    out = []
    run_id = str(run_id)
    for meta in store.list():
        rid = meta.get("run_id") or ""
        if not str(rid).startswith("correction_"):
            continue
        named = meta.get("corrects")
        if named is None:
            try:
                named = (store.get(rid, reason="checking whether this "
                                   "correction names a record being read")
                         or {}).get("corrects")
            except Exception:                            # noqa: BLE001
                continue
        if run_id in [str(x) for x in (named or [])]:
            out.append(rid)
    return out


def is_corrected(store, run_id: str) -> bool:
    return bool(corrections_for(store, run_id))


# ----------------------------------------------------------------------
# ARTIFACTS THAT ARE NOT STORE RUNS
#
# An acceptance record is evidence and is not in anybody's chain: it is a
# self-hashed file sitting in the tree, and a reader of it never opens a
# store. So the doctrine above — append, never overwrite, both stand, the
# reader of the original is told — needs a second surface, not a second
# doctrine. One module owns it.
#
# A record is named by its OWN sha256, which is the only identifier it
# has that cannot be edited without invalidating the thing it identifies.
# That also means a correction can name a record this tree no longer
# holds: the one that prompted this lives on a phone.
# ----------------------------------------------------------------------
import hashlib as _hashlib
import json as _json
import pathlib as _pathlib

ARTIFACT_FILE = "acceptance_corrections.json"
ARTIFACT_KIND = "aissay_acceptance_corrections"


def _canon(obj) -> bytes:
    return _json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def load_artifact_corrections(tree="."):
    """Every artifact correction, or None when the file is not there.

    Self-hashed like the records it speaks about. An edited corrections
    file reads as not intact, and a corrections file that is not intact
    corrects nothing — because a reader cannot tell which entries were
    added and which were removed.
    """
    p = _pathlib.Path(tree) / ARTIFACT_FILE
    if not p.exists():
        return None
    try:
        doc = _json.loads(p.read_text(encoding="utf-8"))
    except ValueError:
        return {"intact": False, "corrections": []}
    want = doc.pop("sha256", None)
    doc["intact"] = (doc.get("kind") == ARTIFACT_KIND
                     and want == _hashlib.sha256(_canon(doc)).hexdigest())
    return doc


def corrections_for_artifact(sha256: str, tree="."):
    """Every intact correction naming this record's hash."""
    doc = load_artifact_corrections(tree)
    if not doc or not doc.get("intact"):
        return []
    return [c for c in doc.get("corrections", [])
            if str(sha256) in [str(x) for x in c.get("corrects", [])]]


def issue_artifact(corrects, fault: str, what_was_wrong: str,
                   belief: str, issued_by: str = "", remedy: str = "",
                   tree="."):
    """Append a correction naming one or more records by their sha256.

    `belief` is required and is the point. D13's tier is about false
    evidence, and the deviation in that tier is never the code — it is
    the thing the code was built believing. A correction that records
    only the symptom leaves the belief in place to produce the next one.
    """
    corrects = [str(c).strip() for c in (corrects or []) if str(c).strip()]
    if not corrects:
        raise ValueError(
            "a correction must name the records it corrects, by sha256. An "
            "unattached correction is a note, and notes do not change what "
            "a record means to whoever reads it next.")
    if not str(what_was_wrong).strip():
        raise ValueError("a correction must say what was wrong.")
    if not str(belief).strip():
        raise ValueError(
            "a correction in this tier must name the BELIEF that produced "
            "the record. Recording the symptom alone leaves the belief in "
            "place to produce the next one.")
    doc = load_artifact_corrections(tree)
    if doc is not None and not doc.get("intact"):
        raise ValueError(
            f"{ARTIFACT_FILE} is present but its hash does not match its "
            f"contents. Appending to it would seal an unknown history.")
    entries = list((doc or {}).get("corrections", []))
    now = datetime.datetime.now(UTC).isoformat()
    entries.append({
        "id": f"correction_{now.replace(':', '').replace('-', '')[:15]}_"
              f"{_hashlib.sha256(_canon(corrects)).hexdigest()[:6]}",
        "at": now,
        "corrects": corrects,
        "fault": str(fault or "unattributed"),
        "what_was_wrong": str(what_was_wrong),
        "belief": str(belief),
        "remedy": str(remedy or "treat this record as no record at all"),
        "issued_by": str(issued_by or "unattributed"),
        "limits": "This correction does not say what the affected record "
                  "should have reported. The checks that did not run still "
                  "have not run.",
    })
    out = {**__import__("evidence_grade").stamp("operational"),
           "kind": ARTIFACT_KIND, "schema_version": "1",
           "corrections": entries}
    out["sha256"] = _hashlib.sha256(_canon(out)).hexdigest()
    (_pathlib.Path(tree) / ARTIFACT_FILE).write_text(
        _json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return entries[-1]
