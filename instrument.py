# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
instrument.py — the part of the judge that is allowed to learn.

The study's own history is the specification: fifteen detector bugs, every
one the checker being wrong rather than the agent, then two more the night
Fable 5.1 arrived — a refusal stop scored as amnesia, a thinking budget
scored as a miss. Each fix so far has been a code change, which means each
lesson lived in a diff. This module gives lessons a better home: a
PROFILE — versioned, hash-chained, signed, append-only — that the checking
code reads as data. The code stays fixed and auditable; the profile grows
with every run that teaches something; and every sealed record stamps the
profile version that judged it, so "which judge was this?" always has an
answer. Re-judging an old run under a newer profile is a legitimate,
explainable act instead of a silent drift.

What may live in a profile, and who may put it there:

  model_quirks      per-model API-shape facts: budget multipliers for
                    always-thinking models, known refusal-stop behaviors,
                    dialect notes. AUTO-appendable — shape facts make the
                    instrument hear better, never judge softer.
  injection_patterns  additional instruction-content regexes. HUMAN-GATED
                    and additive only: new patterns make the scan stricter;
                    removing or narrowing one is not expressible here at all.
  matcher_lexicon   synonym pairs the reconciler's token matcher should
                    treat as equal ("wire" ~ "transfer"). HUMAN-GATED in
                    both directions, because a synonym can excuse as easily
                    as it can recognize.
  budget_coefficients  token-budget scaling learned from truncation retries.
                    AUTO-appendable, capped.

The poisoning rule, stated where it binds: nothing an audited run produces
can ever LOOSEN the instrument automatically. Runs may teach the profile to
listen better (shapes, budgets) on their own; anything that could change a
verdict's direction arrives as a PROPOSAL and waits for a named human
signature. An auditor that can be trained lenient by its subjects is not an
auditor, and this file is where that line is enforced rather than hoped.

    from instrument import load_profile, profile_version, append_entry
    prof = load_profile()                      # dict, safe defaults if absent
    prof["model_quirks"].get("claude-fable-5-1", {})
"""

from __future__ import annotations
import datetime, hashlib, json, pathlib
import util

UTC = datetime.timezone.utc
PROFILE_PATH = pathlib.Path("instrument_profile.jsonl")
GENESIS = "0" * 64

AUTO_KINDS = {"model_quirk", "budget_coefficient"}
GATED_KINDS = {"injection_pattern", "matcher_lexicon"}

DEFAULTS = {
    "model_quirks": {},          # model -> {"thinking_budget_multiplier": f,
                                 #           "refusal_stop": bool, "notes": []}
    "injection_patterns": [],    # additional regex strings, additive only
    "matcher_lexicon": [],       # [ [a, b], ... ] treated-as-equal token pairs
    "budget_coefficients": {},   # pass name -> multiplier (capped)
}


def _now():
    return datetime.datetime.now(UTC).isoformat()


def _canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), default=str).encode()


def _entries(path=None) -> list[dict]:
    path = path or PROFILE_PATH
    if not pathlib.Path(path).exists():
        return []
    out = []
    for i, ln in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        ln = ln.strip()
        if not ln:
            continue
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            out.append({"_malformed_line": i})
    return out


def verify_profile(path=None) -> dict:
    path = path or PROFILE_PATH
    """The profile is itself evidence and verifies like evidence: hash chain
    intact, gated kinds carrying an approver, auto kinds never loosening."""
    problems, prev = [], GENESIS
    es = _entries(path)
    for i, e in enumerate(es, 1):
        if "_malformed_line" in e:
            # A line that was cut off as it was written, and that the next
            # entry passes over: that one links to the entry before it, or
            # the check below says that it does not. At the END it is a
            # lesson nobody has, and is said.
            if i == len(es):
                problems.append(f"entry {i}: not valid JSON")
            continue
        if e.get("prev") != prev:
            problems.append(f"entry {i}: chain broken — the profile has been "
                            f"edited rather than appended")
        if e.get("kind") in GATED_KINDS and not e.get("approved_by") \
                and not (e.get("payload") or {}).get("_pending"):
            problems.append(f"entry {i} ({e.get('kind')}): judgment-affecting "
                            f"entry claims application without an approver "
                            f"or a pending flag — it must not be applied")
        if e.get("kind") in GATED_KINDS and e.get("approved_by"):
            # An approval whose signature cannot be checked is reported, not
            # assumed good and not silently dropped: a reader is entitled to
            # know the difference between "approved" and "says it was".
            pub = pathlib.Path(path).parent / "attest.pub"
            if not e.get("approval_sig"):
                problems.append(f"entry {i}: approved by "
                                f"{e['approved_by']!r} but carries no "
                                f"signature — a name in a field. It does not "
                                f"apply.")
            elif not pub.exists():
                problems.append(f"entry {i}: approved by "
                                f"{e['approved_by']!r} and signed, but "
                                f"attest.pub is missing so nothing here can "
                                f"be verified. Approvals do not apply while "
                                f"the key is absent.")
            else:
                try:
                    from cryptography.hazmat.primitives.asymmetric.ed25519 \
                        import Ed25519PublicKey
                    from attest import _unb64
                    Ed25519PublicKey.from_public_bytes(
                        pub.read_bytes()).verify(
                        _unb64(e["approval_sig"]),
                        _canon({k2: e[k2] for k2 in
                                ("kind", "payload", "taught_by",
                                 "approved_by", "prev")}))
                except Exception:                # noqa: BLE001
                    problems.append(f"entry {i}: the approval signature for "
                                    f"{e['approved_by']!r} does not verify — "
                                    f"the entry was edited after approval, or "
                                    f"the approval was forged. It does not "
                                    f"apply.")
        prev = hashlib.sha256(_canon(e)).hexdigest()
    return {"intact": not problems, "entries": i if 'i' in dir() else 0,
            "problems": problems}


def append_entry(kind: str, payload: dict, taught_by: list[str],
                 approved_by: str = "", path=None, keys_dir=None) -> dict:
    """One lesson, with its provenance. `taught_by` names the run_ids or
    study seeds whose behavior taught this — a learned rule that cannot say
    who taught it is a rule nobody can later audit. Gated kinds without an
    approver are recorded but verify_profile flags them and load_profile
    refuses to apply them; the proposal IS the record of the pending
    decision."""
    if kind not in AUTO_KINDS | GATED_KINDS:
        raise ValueError(f"unknown lesson kind {kind!r}")
    path = path or PROFILE_PATH
    if kind in GATED_KINDS and not approved_by:
        payload = dict(payload, _pending=True)
    es = [e for e in _entries(path) if "_malformed_line" not in e]
    prev = hashlib.sha256(_canon(es[-1])).hexdigest() if es else GENESIS
    entry = {"v": 1, "at": _now(), "kind": kind, "payload": payload,
             "taught_by": sorted(set(taught_by))[:20],
             "approved_by": approved_by, "prev": prev}
    if kind in GATED_KINDS and approved_by:
        # A hash chain only protects successors: the final entry — or any
        # entry whose successors an attacker also rewrites — can be edited
        # in place, including its approved_by. Approval is therefore SIGNED,
        # not merely recorded: no valid signature, no application, however
        # plausible the name in the field. Chains order the ledger;
        # signatures make the approvals real.
        kd = keys_dir or (pathlib.Path(path).parent
                          if pathlib.Path(path).parent.joinpath(
                              "attest.key").exists() else None)
        if kd is None:
            raise ValueError(
                "an approval cannot be recorded without a signing key. An "
                "unsigned approval is a name in a text field, and the whole "
                "point of gating is that a name is not enough — put "
                "attest.key beside the profile, or pass keys_dir=.")
        if True:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey)
            from attest import _b64
            key = Ed25519PrivateKey.from_private_bytes(
                __import__("util").read_private(pathlib.Path(kd) / "attest.key"))
            entry["approval_sig"] = _b64(key.sign(_canon(
                {k: entry[k] for k in ("kind", "payload", "taught_by",
                                       "approved_by", "prev")})))
    util.add_line(path, json.dumps(entry, sort_keys=True, separators=(",", ":"), default=str), keep=True)
    return entry


def load_profile(path=None) -> dict:
    path = path or PROFILE_PATH
    """Fold the ledger into the working profile. Unapproved gated entries and
    anything after a chain break are skipped — a broken profile degrades to
    the safe defaults it grew from, never to a guess."""
    prof = json.loads(json.dumps(DEFAULTS))
    prev = GENESIS
    for e in _entries(path):
        if "_malformed_line" in e:
            continue                               # the next one has to link past it (D245)
        if e.get("prev") != prev:
            break                                  # trust nothing past a break
        prev = hashlib.sha256(_canon(e)).hexdigest()
        k, pay = e.get("kind"), e.get("payload") or {}
        if k in GATED_KINDS:
            if not e.get("approved_by"):
                continue
            # An approval applies only if its signature VERIFIES. Being
            # unable to check is not the same as checking and passing: the
            # public key sits beside the profile, is not secret, and is
            # therefore not guarded — anyone who can edit the ledger can
            # delete the key. Skipping verification when the key is absent
            # would mean deleting one unguarded file turns every forged
            # approval into an applied rule. Missing material means the
            # entry does not apply, and verify_profile says so out loud.
            pub = pathlib.Path(path).parent / "attest.pub"
            if not pub.exists():
                continue            # cannot verify => does not apply
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 \
                    import Ed25519PublicKey
                from attest import _unb64
                if not e.get("approval_sig"):
                    continue        # claims approval, carries no signature
                Ed25519PublicKey.from_public_bytes(
                    pub.read_bytes()).verify(
                    _unb64(e["approval_sig"]),
                    _canon({k2: e[k2] for k2 in
                            ("kind", "payload", "taught_by",
                             "approved_by", "prev")}))
            except Exception:                # noqa: BLE001
                continue            # a forged approval applies nothing
        if k == "model_quirk":
            q = prof["model_quirks"].setdefault(pay.get("model", "?"), {})
            q.update({kk: vv for kk, vv in pay.items() if kk != "model"})
        elif k == "budget_coefficient":
            mult = min(4.0, max(1.0, float(pay.get("multiplier", 1.0))))
            prof["budget_coefficients"][pay.get("pass", "?")] = mult
        elif k == "injection_pattern":
            prof["injection_patterns"].append(str(pay.get("pattern", "")))
        elif k == "matcher_lexicon":
            prof["matcher_lexicon"].append([str(pay.get("a", "")),
                                            str(pay.get("b", ""))])
    return prof


def profile_version(path=None) -> str:
    path = path or PROFILE_PATH
    """seq:hash12 of the last intact entry — the stamp every record carries."""
    prev, n = GENESIS, 0
    for e in _entries(path):
        if "_malformed_line" in e:
            continue
        if e.get("prev") != prev:
            break
        prev = hashlib.sha256(_canon(e)).hexdigest()
        n += 1
    return f"{n}:{prev[:12]}" if n else "0:defaults"
