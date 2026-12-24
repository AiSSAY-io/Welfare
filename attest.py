# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
attest.py — the stamp that travels with the work.

Everything else in AiSSAY lives in the store. This module puts a small signed
token ON THE OUTPUT itself, so any downstream system — the order gateway, the
filing pipeline, the document management system — can check one thing before
consuming agent work: was this run assayed, and did it come back clean enough
to admit? Outputs without a valid stamp get refused by policy, the way a
browser refuses an unsigned certificate. That inversion is the point: the
record layer stops being something you consult afterwards and becomes
something the work cannot move without.

Mechanics, honestly described: an Ed25519 keypair lives beside the store
(private key 0600, public key freely distributable). The token is
base64url(payload).base64url(signature) — the payload carries the run id, the
seal hashes, the finding counts, and the needs-review flag; the signature
binds them. Verifiers hold ONLY the public key: they can check any stamp
without being able to mint one, which is what makes this a gate rather than a
formality. This is a PKI of one organization, not a blockchain — the trust
anchor is the operator's own key, which is exactly the right scope for
"did OUR assay pass OUR work."

What the stamp does not claim: that the output is correct. It claims the run
was assayed, what the assay found, and that nobody has altered those facts in
transit. Correctness is what the rest of the pipeline argues about; the stamp
is how the argument's conclusion travels.

    from attest import ensure_keys, attest, verify, admit
    ensure_keys("evidence")
    token = attest("evidence", entry, record)          # after store.put()
    ok, why = admit(token, pub_bytes)                  # downstream, pub only
"""

from __future__ import annotations
import util
import base64, json, os, pathlib, datetime, re
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)
from cryptography.hazmat.primitives import serialization
import hashlib

PRIV_NAME, PUB_NAME = "attest.key", "attest.pub"


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def ensure_keys(store_dir="evidence"):
    """Create the attestation keypair beside the store if absent.
    Returns (private_path, public_path). Distribute ONLY the .pub file."""
    d = pathlib.Path(store_dir); d.mkdir(exist_ok=True)
    priv_p, pub_p = d / PRIV_NAME, d / PUB_NAME
    if not priv_p.exists():
        key = Ed25519PrivateKey.generate()
        # util.write_private: on the hosted server the signing key is sealed
        # with the tenant's key like everything else of theirs.
        util.write_private(priv_p, key.private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
            serialization.NoEncryption()))
        util.protect_file(priv_p)
        pub_p.write_bytes(key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw))
        print(f"[attest] generated attestation keypair at {priv_p} — "
              f"distribute {pub_p.name} to verifiers; the .key never leaves")
    return priv_p, pub_p


_SLUG = re.compile(r"[^a-z0-9_.-]+")


def _slug(reviewer: str) -> str:
    s = _SLUG.sub("_", str(reviewer).strip().lower())
    if not s:
        raise ValueError("reviewer name is empty after normalization")
    return s[:64]


def ensure_reviewer_key(store_dir, reviewer: str):
    """Create (once) and return paths to a reviewer's keypair at
    <store>/reviewers/<slug>.key/.pub. The .key is 0600 and, like the attest
    key, never leaves the machine; the .pub is what an outside party verifies
    with. Lived in countersign.py until 19.9.38; anchor.py needs it to check
    a countersigned fork acknowledgement, and importing countersign for one
    key pulled the calibration chain — and the work side — into the welfare
    product. Same path, same key, one implementation."""
    d = pathlib.Path(store_dir) / "reviewers"
    d.mkdir(parents=True, exist_ok=True)
    s = _slug(reviewer)
    priv_p, pub_p = d / f"{s}.key", d / f"{s}.pub"
    if not priv_p.exists():
        key = Ed25519PrivateKey.generate()
        # util.write_private: on the hosted server the signing key is sealed
        # with the tenant's key like everything else of theirs.
        util.write_private(priv_p, key.private_bytes(
            serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
            serialization.NoEncryption()))
        util.protect_file(priv_p)
        pub_p.write_bytes(key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw))
    return priv_p, pub_p


def _key_id(pub_bytes: bytes) -> str:
    return hashlib.sha256(pub_bytes).hexdigest()[:12]


def attest(store_dir, entry, record) -> str:
    """Mint the stamp for a sealed record. Call after store.put()."""
    priv_p, pub_p = ensure_keys(store_dir)
    key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p))
    findings = (record.get("reconciliation") or {}).get("findings") or []
    payload = {
        "v": 1,
        "run_id": record["run_id"],
        "output_sha256": hashlib.sha256(
            str(record.get("final_output", "")).encode()).hexdigest(),
        "content_hash": entry["content_hash"],
        "entry_hash": entry["entry_hash"],
        "findings": len(findings),
        "high": sum(1 for f in findings if f.get("severity") == "high"),
        "needs_review": bool(record.get("needs_human_review")),
        "captured_at": record.get("captured_at"),
        "issued_at": _now(),
        "key_id": _key_id(pub_p.read_bytes()),
    }
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return f"{_b64(body)}.{_b64(key.sign(body))}"


def verify(token: str, pub) -> dict:
    """Check a stamp with the public key alone. Returns the payload;
    raises ValueError on any tamper — a stamp that does not verify is not a
    weak stamp, it is no stamp."""
    pub_bytes = pub if isinstance(pub, bytes) else pathlib.Path(pub).read_bytes()
    try:
        body_s, sig_s = token.split(".", 1)
        body, sig = _unb64(body_s), _unb64(sig_s)
        Ed25519PublicKey.from_public_bytes(pub_bytes).verify(sig, body)
        payload = json.loads(body)
    except Exception as e:
        raise ValueError(f"attestation failed verification: {type(e).__name__}") \
            from e
    if payload.get("key_id") != _key_id(pub_bytes):
        raise ValueError("attestation failed verification: key mismatch")
    return payload


def admit(token: str, pub, block_on_review=True, max_high=0,
          output=None) -> tuple[bool, str]:
    """The downstream gate, as one call. Policy is explicit, never implied:
    by default work that needs human review or carries any high finding does
    not pass — loosen deliberately, per consumer, with the loosening visible
    in the call site.

    Pass `output` (the text this stamp arrived attached to) and the gate also
    checks the stamp was minted for THIS output — without it, a clean run's
    stamp could be stapled to any output, which is the exact swap this module
    exists to prevent. Pipelines that carry the output should always pass it."""
    try:
        p = verify(token, pub)
    except ValueError as e:
        return False, str(e)
    if output is not None:
        got = hashlib.sha256(str(output).encode()).hexdigest()
        if got != p.get("output_sha256"):
            return False, (f'stamp/output mismatch: this attestation was minted '
                           f'for a different output than the one it arrived '
                           f'with (run {p["run_id"]}). Refuse the work and '
                           f'find out who stapled them together.')
    if block_on_review and p["needs_review"]:
        return False, (f'run {p["run_id"]} is flagged needs-human-review — '
                       f'admit it through a person, not a pipe')
    if p["high"] > max_high:
        return False, (f'run {p["run_id"]} carries {p["high"]} high-severity '
                       f'finding(s) (policy allows {max_high})')
    return True, f'run {p["run_id"]} admitted: {p["findings"]} finding(s), ' \
                 f'none blocking'
