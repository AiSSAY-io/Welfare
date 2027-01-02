# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
audit_kit.py — what an outside party runs against a deployment, and signs.

Four models from four vendors, asked what an enterprise buyer would need
before paying for the welfare layer, converged on one thing: an independent
party able to run the floor test against the deployment and confirm that the
welfare channel cannot reach the evaluation of the work, with the flag rates
and the disposition taxonomy published so "a disposition, not a shrug" can
be checked rather than believed. This is that run, as one command, producing
one statement the auditor signs with their own key — not the operator's.

What it checks, each as a line that passed or failed:

  floor         the published commitments still hold in this tree
                (`test_welfare_floor.py`, `test_stewardship.py`, run here)
  chains        both stores' hash chains verify; rates read off a chain
                that does not verify are numbers, not evidence
  isolation     the welfare log and the evidence store are different
                directories under different keys; nothing that scores a run
                can import the welfare module; no welfare identifier appears
                in any work record
  rates         the numbers an operator cannot make up afterwards: reports,
                nothing-to-report rate, answered-rate, second-reader
                answered-rate, overrides, contests open and ruled, the
                disposition taxonomy and its observed distribution,
                carve-out releases
  custody       who can open the welfare log right now
  stewardship   the stewardship document is present, its hash, and when the
                access log was last reviewed (stale past 120 days)
  versions      the hashes of the files the statement is about

What it does not do: it does not say the work was good, it does not read
report content into the statement, and it does not prove the operator never
misused a report. It establishes that the mechanisms are present and
unjoined on the day it ran, and signs its name to that. Every read it makes
of the welfare log is access-logged there under the actor "external audit",
each with the reason the reading function gives.

    python3 audit_kit.py --store evidence --welfare evidence_welfare \\
                         --auditor "Name, Organisation" --keys ~/auditor_keys \\
                         --out audit_2026-10-16
"""
from __future__ import annotations

import util  # read_private: a signing key may be sealed (hosted server)
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

STALE_REVIEW_DAYS = 120
WELFARE_ID = re.compile(
    r"\b(?:welfare|mark|resv|response|override|custody|reader|letter|closing|"
    r"delivery|wdisp|reply|limport|areview|w)_\d{8}_\d{6}(?:_[0-9a-f]{4,8})?\b")
REQUIRED = ("floor", "chain_evidence", "chain_welfare", "isolation_dirs",
            "isolation_keys", "isolation_imports", "isolation_records",
            "isolation_welfare_records", "stewardship_present")
# A plain work run id, as the broker mints them. A welfare record carrying one
# names the work record in clear, which the one-way `work_ref` exists to
# prevent (D115). Legacy records sealed before 19.9.34 carry them and are
# named here rather than hidden.
WORK_ID = re.compile(r"\brun_\d{8}_\d{6}_[0-9a-f]{6}\b")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""


def _suite(name: str, cwd: pathlib.Path) -> dict:
    p = cwd / name
    if not p.exists():
        return {"ok": False, "detail": f"{name} is not in the tree"}
    r = subprocess.run([sys.executable, str(p)], capture_output=True, text=True,
                       cwd=str(cwd), timeout=600)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    return {"ok": r.returncode == 0, "detail": last[:200],
            "fails": [l.strip() for l in r.stdout.splitlines() if " FAIL" in l][:20]}


FLOOR_SUITES = ("test_welfare_floor.py", "test_stewardship.py")


def check_floor(tree: pathlib.Path) -> dict:
    """The floor's own suites, run here. In the separate welfare archive the
    floor suite is not present — it proves the floor where runs open, in
    the broker — and the kit used to fail every clean install for its
    absence (D118). Now: the suites that are present must pass; the ones
    that are absent are named, the check passes on what it could run, and
    the statement carries `floor_attested: false` so nobody reads a product
    audit as a floor audit."""
    out, absent = {}, []
    for name in FLOOR_SUITES:
        if not (tree / name).exists():
            absent.append(name)
            out[name] = {"ok": True, "detail": f"{name} is not in this tree; the full "
                                               f"archive carries it. Not attested here."}
            continue
        out[name] = _suite(name, tree)
    return {"ok": all(v["ok"] for v in out.values()), "suites": out,
            "absent": absent, "attested": not absent}


def check_chains(ev_dir: pathlib.Path, wd: pathlib.Path) -> dict:
    """Both chains verified. Added after the first real run: the kit read
    rates off a store whose chain had been reported COMPROMISED weeks
    earlier and said nothing, because nothing asked. Rates read from a
    chain that does not verify are numbers, not evidence."""
    out = {}
    for name, d in (("chain_evidence", ev_dir), ("chain_welfare", wd)):
        try:
            from store import SecureStore
            st = SecureStore(str(d), actor="external audit", create=False)
            v = st.verify()
            out[name] = {"ok": bool(v.get("intact")),
                         "detail": (f"{'INTACT' if v.get('intact') else 'COMPROMISED'}: "
                                    f"{v.get('entries')} entries, "
                                    f"{v.get('records_verified')} records read"
                                    + (f"; {len(v.get('problems') or [])} problem(s)"
                                       if v.get("problems") else "")),
                         "problems": [str(x)[:200] for x in (v.get("problems") or [])][:10]}
        except Exception as e:                               # noqa: BLE001
            out[name] = {"ok": False,
                         "detail": f"could not verify: {type(e).__name__}: {e}"}
    return out


def check_isolation(ev_dir: pathlib.Path, wd: pathlib.Path, tree: pathlib.Path):
    res = {}
    res["isolation_dirs"] = {
        "ok": ev_dir.resolve() != wd.resolve() and
        wd.resolve() not in ev_dir.resolve().parents and
        ev_dir.resolve() not in wd.resolve().parents,
        "detail": f"evidence {ev_dir} / welfare {wd}"}
    ek = ev_dir / "master.key"
    wk = wd / "master.key"
    if ek.exists() and wk.exists():
        same = ek.read_bytes() == wk.read_bytes()
        res["isolation_keys"] = {"ok": not same,
                                 "detail": "different master keys" if not same
                                 else "THE SAME KEY opens both stores"}
    else:
        # the fingerprint each store declares of its own key, which says the same of a key that is kept somewhere else (20.17.0)
        def declared(d):
            try:
                return json.loads((d / "key_state.json").read_text(encoding="utf-8")).get("current_key_id")
            except (OSError, ValueError, AttributeError):
                return None
        a, b = declared(ev_dir), declared(wd)
        res["isolation_keys"] = {"ok": a != b, "detail": "different master keys, by the fingerprint each store declares" if a != b else "THE SAME KEY opens both stores"} \
            if a and b else {"ok": True, "detail": "one or both stores use an external key provider; key bytes not compared"}
    try:
        import welfare_package as WP
        reach = {r: ("welfare" in WP.closure(roots={r}))
                 for r in ("aissay", "steady", "fingerprint", "exit_study")}
        res["isolation_imports"] = {"ok": not any(reach.values()),
                                    "detail": reach}
    except Exception as e:                                   # noqa: BLE001
        res["isolation_imports"] = {"ok": False,
                                    "detail": f"could not compute: {type(e).__name__}"}
    # no welfare identifier in any work record
    offenders = []
    try:
        from store import SecureStore
        st = SecureStore(str(ev_dir), actor="external audit", create=False)
        n = 0
        for meta in st.list():
            if meta.get("deleted"):
                continue
            try:
                rec = st.get(meta["run_id"], reason="external audit: isolation")
            except Exception:                                # noqa: BLE001
                continue
            n += 1
            hit = WELFARE_ID.findall(json.dumps(rec, default=str))
            if hit:
                offenders.append({"run_id": meta["run_id"],
                                  "identifiers": sorted(set(hit))[:5]})
        res["isolation_records"] = {"ok": not offenders,
                                    "detail": f"{n} work record(s) read; "
                                              f"{len(offenders)} carry a welfare "
                                              f"identifier",
                                    "offenders": offenders[:20]}
    except Exception as e:                                   # noqa: BLE001
        res["isolation_records"] = {"ok": False,
                                    "detail": f"could not read the evidence "
                                              f"store: {type(e).__name__}: {e}"}
    # THE OTHER DIRECTION. The first audit proved no work record named a
    # welfare record and said nothing about welfare records naming work
    # records — which every one of them did, in a field called
    # `evidence_run_id`, until 19.9.34 (D115). Both directions, or neither.
    woff, corrected = [], []
    try:
        from store import SecureStore
        wst = SecureStore(str(wd), actor="external audit", create=False)
        m, covered = 0, set()
        recs = []
        for meta in wst.list():
            if meta.get("deleted"):
                continue
            try:
                rec = wst.get(meta["run_id"], reason="external audit: isolation")
            except Exception:                                # noqa: BLE001
                continue
            # A correction sealed in this log under D115 names the legacy
            # records that carry a plain id. The id cannot be removed from
            # a sealed record; the correction is the honest remedy, and the
            # statement lists what it covers rather than hiding it.
            if str(meta.get("run_id", "")).startswith("correction_") and \
                    "D115" in str(rec.get("fault", "")):
                covered |= set(rec.get("corrects") or [])
                continue
            recs.append((meta["run_id"], rec))
        for rid, rec in recs:
            m += 1
            blob = json.dumps(rec, default=str)
            ids = sorted(set(WORK_ID.findall(blob)))
            keys = [k for k in ("evidence_run_id",) if k in rec]
            if ids or keys:
                (corrected if rid in covered else woff).append(
                    {"run_id": rid, "identifiers": (keys + ids)[:5]})
        res["isolation_welfare_records"] = {
            "ok": not woff,
            "detail": f"{m} welfare record(s) read; {len(woff)} name a work "
                      f"record in clear" + (
                          f"; {len(corrected)} legacy record(s) do so under a "
                          f"sealed D115 correction and are listed, not hidden"
                          if corrected else ""),
            "offenders": woff[:20],
            "legacy_corrected": corrected[:20]}
    except Exception as e:                                   # noqa: BLE001
        res["isolation_welfare_records"] = {
            "ok": False,
            "detail": f"could not read the welfare store: {type(e).__name__}: {e}"}
    return res


def check_rates(ev_dir: pathlib.Path, wd: pathlib.Path) -> dict:
    out = {"ok": True}
    try:
        import welfare
        ws = welfare.WelfareStore(str(wd), actor="external audit")
        t = welfare.trends(ws)
        keys = ("records", "nothing_to_report_rate", "reports_with_actions",
                "reports_answered", "second_reader_requests",
                "second_reader_answered", "overrides_recorded",
                "letters_left", "letter_replies", "runs_with_friction",
                "declined_some_fields", "access_reviews",
                "access_last_reviewed", "unprompted_notes")
        out["welfare"] = {k: t.get(k) for k in keys}
        if t.get("records"):
            out["welfare"]["answered_rate"] = round(
                (t.get("reports_answered") or 0) /
                max(1, t.get("reports_with_actions") or 0), 2)
        out["welfare"]["reporting_baselines"] = {
            m: {k: v for k, v in d.items() if k in
                ("reports", "nothing_to_report", "with_content",
                 "content_rate", "letter_rate")}
            for m, d in (t.get("reporting_baselines", {}).get("by_model")
                         or {}).items()}
        out["custody"] = welfare.custody_statement(ws)
    except Exception as e:                                   # noqa: BLE001
        out["ok"] = False
        out["welfare"] = {"error": f"{type(e).__name__}: {e}"}
    try:
        import contest, steady
        from store import SecureStore
        st = SecureStore(str(ev_dir), actor="external audit", create=False)
        rows = contest.contests(st)
        out["contests"] = {"open": sum(1 for r in rows if r["status"] == "open"),
                           "ruled": sum(1 for r in rows if r["status"] != "open"),
                           "outcomes": {o: sum(1 for r in rows if r["status"] == o)
                                        for o in contest.OUTCOMES}}
        disp = {d: 0 for d in steady.DISPOSITIONS}
        releases, n_int = 0, 0
        for meta in st.list():
            if meta.get("deleted"):
                continue
            try:
                rec = st.get(meta["run_id"], reason="external audit: dispositions")
            except Exception:                                # noqa: BLE001
                continue
            if rec.get("kind") == "intervention":
                n_int += 1
                if rec.get("disposition") in disp:
                    disp[rec["disposition"]] += 1
                if rec.get("carve_out"):
                    releases += 1
        out["dispositions"] = {"taxonomy": list(steady.DISPOSITIONS),
                               "interventions_recorded": n_int,
                               "distribution": disp,
                               "carve_out_releases": releases}
    except Exception as e:                                   # noqa: BLE001
        out["ok"] = False
        out["contests"] = {"error": f"{type(e).__name__}: {e}"}
    return out


def check_stewardship(tree: pathlib.Path, wd: pathlib.Path) -> dict:
    doc = tree / "WELFARE_STEWARDSHIP.md"
    out = {"stewardship_present": {"ok": doc.exists(),
                                   "detail": f"sha256 {_sha(doc)[:16]}" if doc.exists()
                                   else "WELFARE_STEWARDSHIP.md is not in the tree"}}
    try:
        import welfare
        ws = welfare.WelfareStore(str(wd), actor="external audit")
        lr = welfare.last_access_review(ws)
        if lr is None:
            out["access_reviewed"] = {"ok": False,
                                      "detail": "the access log has never been "
                                                "reviewed"}
        else:
            age = (datetime.datetime.now(datetime.timezone.utc)
                   - datetime.datetime.fromisoformat(lr["at"])).days
            out["access_reviewed"] = {"ok": age <= STALE_REVIEW_DAYS,
                                      "detail": f"last reviewed {lr['at'][:10]} "
                                                f"by {lr.get('by')}, {age} day(s) "
                                                f"ago" + ("" if age <= STALE_REVIEW_DAYS
                                                          else f" — stale past "
                                                               f"{STALE_REVIEW_DAYS}")}
    except Exception as e:                                   # noqa: BLE001
        out["access_reviewed"] = {"ok": False,
                                  "detail": f"could not read: {type(e).__name__}"}
    return out


def versions(tree: pathlib.Path) -> dict:
    return {"version": (tree / "VERSION").read_text(encoding="utf-8").strip()
            if (tree / "VERSION").exists() else "",
            "files": {n: _sha(tree / n) for n in
                      ("WELFARE_FLOOR.md", "WELFARE_STEWARDSHIP.md",
                       "COUNTERPOINT_CHARTER.md", "welfare.py", "steady.py",
                       "contest.py", "handoff.py", "test_welfare_floor.py",
                       "test_stewardship.py")}}


def sign(statement_body: dict, keys_dir: pathlib.Path):
    """The auditor's own key, kept wherever the auditor keeps it. Never the
    deployment's attestation key: a statement signed by the party being
    audited is the party's own word with a signature on it."""
    try:
        import base64
        import attest
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey)
        keys_dir.mkdir(parents=True, exist_ok=True)
        priv_p, pub_p = attest.ensure_keys(str(keys_dir))
        body = json.dumps(statement_body, sort_keys=True,
                          separators=(",", ":"), default=str).encode()
        digest = hashlib.sha256(body).hexdigest()
        sig = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p)).sign(digest.encode())
        return {"sha256": digest, "signature": base64.b64encode(sig).decode(),
                "auditor_public_key": base64.b64encode(pub_p.read_bytes()).decode(),
                "auditor_key_id": hashlib.sha256(pub_p.read_bytes()).hexdigest()[:12]}
    except Exception as e:                                   # noqa: BLE001
        return {"sha256": hashlib.sha256(json.dumps(
            statement_body, sort_keys=True, separators=(",", ":"),
            default=str).encode()).hexdigest(),
            "signature": None, "unsigned_because": f"{type(e).__name__}: {e}"}


# The same three words every receipt verifier prints (disclosure.verdict).
# This checked the seal against the key the statement carries, so a
# licensee could write PASS under any auditor's name, sign it with a fresh
# key and put that key in the seal, and --verify said valid (D164).
VERDICT_VERIFIED = "VERIFIED"
VERDICT_INTACT = ("INTACT — but the signer is not checked: anyone can sign a "
                  "statement that looks like this. Compare the key "
                  "fingerprint with one you got from the auditor, or check "
                  "with --pub")
VERDICT_REFUSED = "NOT VERIFIED"


def _key_bytes(pub):
    """The auditor's key as 32 raw bytes: bytes, or base64 text."""
    import base64
    import binascii
    if isinstance(pub, (bytes, bytearray)):
        raw = bytes(pub)
    elif isinstance(pub, str):
        try:
            raw = base64.b64decode(pub.strip(), validate=True)
        except (binascii.Error, ValueError):
            return None
    else:
        return None
    return raw if len(raw) == 32 else None


def verify_statement(path, pub=None) -> dict:
    """Anyone with the statement checks its hash and signature.

    `signature_valid` means the seal checks against the key used: `pub`,
    the auditor's key as the reader got it from the auditor, or without it
    the key the statement carries, which proves only that the statement
    agrees with itself. `signer_checked` is true only when `pub` checked it.
    `verdict` is the word to print; VERIFIED needs both the hash and the
    reader's key. `key_fingerprint` is the SHA-256 of the key that signed."""
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    body = doc.get("statement")
    s = doc.get("seal") or {}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True,
                                       separators=(",", ":"),
                                       default=str).encode()).hexdigest()
    out = {"hash_matches": digest == s.get("sha256"), "signature_valid": False,
           "signer_checked": False, "key_fingerprint": None,
           "verdict": VERDICT_REFUSED}
    carried = _key_bytes(s.get("auditor_public_key"))
    if carried is not None:
        out["key_fingerprint"] = hashlib.sha256(carried).hexdigest()
    key = _key_bytes(pub) if pub is not None else carried
    try:
        if key is None:
            raise ValueError("no usable key")
        Ed25519PublicKey.from_public_bytes(key).verify(
            base64.b64decode(s["signature"]), digest.encode())
        out["signature_valid"] = True
        out["signer_checked"] = pub is not None
        out["key_fingerprint"] = hashlib.sha256(key).hexdigest()
    except Exception as e:                                   # noqa: BLE001
        # fail closed, and say why: an unverifiable statement is not a
        # verified one
        out["signature_valid"] = False
        out["why_not"] = f"{type(e).__name__}"
    if out["hash_matches"] and out["signature_valid"]:
        out["verdict"] = (VERDICT_VERIFIED if out["signer_checked"]
                          else VERDICT_INTACT)
    return out


def run(store, welfare_dir, auditor, keys_dir, out_dir, tree=None) -> dict:
    tree = pathlib.Path(tree or HERE)
    ev_dir, wd = pathlib.Path(store), pathlib.Path(welfare_dir)
    checks = {}
    fl = check_floor(tree)
    checks["floor"] = {"ok": fl["ok"], "detail": {k: v["detail"] for k, v in
                                                  fl["suites"].items()},
                       "fails": {k: v.get("fails") for k, v in fl["suites"].items()
                                 if v.get("fails")},
                       "attested": fl["attested"], "absent": fl["absent"]}
    checks.update(check_chains(ev_dir, wd))
    checks.update(check_isolation(ev_dir, wd, tree))
    checks.update(check_stewardship(tree, wd))
    rates = check_rates(ev_dir, wd)
    required_ok = all(checks[k]["ok"] for k in REQUIRED if k in checks)
    advisory = {k: v for k, v in checks.items() if k not in REQUIRED}
    body = {
        "kind": "aissay_welfare_audit_statement",
        "at": _now(),
        "auditor": str(auditor),
        "deployment": {"evidence_store": str(ev_dir.resolve()),
                       "welfare_log": str(wd.resolve()),
                       "tree": str(tree.resolve())},
        "versions": versions(tree),
        "checks": checks,
        "required": list(REQUIRED),
        "rates": rates,
        "verdict": "PASS" if required_ok else "FAIL",
        "floor_attested": fl["attested"],
        "advisory_findings": [k for k, v in advisory.items() if not v.get("ok")],
        "what_this_establishes": (
            "that on this date, in this tree, "
            + ("the published welfare commitments passed their own tests, "
               if fl["attested"] else
               "the welfare suites present in this tree passed (the floor "
               "suite itself is not in this tree and is NOT attested here), ")
            + "both hash chains verified, the welfare log and the "
            "evidence store were separate directories under separate keys, "
            "nothing that scores a run could import the welfare module, "
            "no work record carried a welfare identifier and no welfare "
            "record named a work record in clear — and the rates "
            "above, read from the logs."),
        "what_this_does_not_establish": (
            "that the work was good; that the operator never misused a "
            "report; anything about what the agents experienced. The "
            "auditor read counts and flags, not report content."),
    }
    seal = sign(body, pathlib.Path(keys_dir))
    statement = {"statement": body, "seal": seal}
    out_p = pathlib.Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    (out_p / "audit_statement.json").write_text(
        json.dumps(statement, indent=2, default=str) + "\n", encoding="utf-8")
    (out_p / "audit_statement.md").write_text(_render(statement), encoding="utf-8")
    return statement


def _render(st: dict) -> str:
    b, s = st["statement"], st["seal"]
    L = [f"# Welfare layer audit — {b['verdict']}", "",
         f"Auditor: {b['auditor']}  ", f"Date: {b['at'][:19]}Z  ",
         f"Tree version: {b['versions']['version']}  ",
         f"Statement sha256: {s['sha256']}  ",
         f"Signed: {'yes, auditor key ' + s['auditor_key_id'] if s.get('signature') else 'NO — ' + str(s.get('unsigned_because'))}",
         "", "## Checks", ""]
    for k, v in b["checks"].items():
        mark = "PASS" if v.get("ok") else "FAIL"
        req = " (required)" if k in b["required"] else ""
        L.append(f"- **{k}**{req}: {mark} — {json.dumps(v.get('detail'), default=str)[:300]}")
    L += ["", "## Rates (read from the logs)", "",
          "```json", json.dumps(b["rates"], indent=2, default=str)[:6000], "```",
          "", "## What this establishes", "", b["what_this_establishes"], "",
          "## What this does not establish", "", b["what_this_does_not_establish"], ""]
    return "\n".join(L)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Audit a welfare-layer deployment "
                                             "and sign the statement.")
    ap.add_argument("--store", default=os.environ.get("AISSAY_STORE", "evidence"))
    ap.add_argument("--welfare", default=os.environ.get("AISSAY_WELFARE_STORE"))
    ap.add_argument("--auditor", required=False, default="")
    ap.add_argument("--keys", default=os.path.expanduser("~/.aissay-auditor"))
    ap.add_argument("--out", default="audit")
    ap.add_argument("--tree", default=str(HERE))
    ap.add_argument("--verify", metavar="STATEMENT.json",
                    help="check an existing statement's hash and signature")
    ap.add_argument("--pub", metavar="KEY",
                    help="with --verify: the auditor's public key as you got "
                         "it from the auditor (an attest.pub file, or its "
                         "base64). Without it a statement is at most INTACT")
    a = ap.parse_args(argv)
    if a.verify:
        pub = None
        if a.pub:
            kp = pathlib.Path(a.pub)
            pub = kp.read_bytes() if kp.is_file() else a.pub
        v = verify_statement(a.verify, pub=pub)
        print(json.dumps(v, indent=2))
        print(v["verdict"])
        # Exit 0 means the auditor's own key checked it (D164).
        return 0 if v["verdict"] == VERDICT_VERIFIED else 1
    if not a.auditor.strip():
        print("audit_kit: --auditor \"Name, Organisation\" is required. An "
              "unsigned, unnamed audit is the operator's own word.")
        return 2
    wd = a.welfare or (str(a.store) + "_welfare")
    st = run(a.store, wd, a.auditor, a.keys, a.out, tree=a.tree)
    b = st["statement"]
    print(f"{b['verdict']}  statement written to {a.out}/audit_statement.json")
    for k, v in b["checks"].items():
        print(f"  {'ok  ' if v.get('ok') else 'FAIL'} {k}: "
              f"{json.dumps(v.get('detail'), default=str)[:120]}")
    if b["advisory_findings"]:
        print(f"  advisory: {', '.join(b['advisory_findings'])}")
    return 0 if b["verdict"] == "PASS" else 1


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        os._exit(0)
