# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
chain.py — the hash chain, and nothing else.

WHY THIS IS ITS OWN FILE. The chain check needs no key material. That is
the whole reason a phone can do it: a customer holding a sealed pack can
verify it on a device the vendor never touched and the operator's machine
never signed. We wrote that down in `vectors.py` and it was true of the
algorithm and false of the code — `_verify_chain` lived in `store.py`,
whose line 66 imports AESGCM, so importing the verifier imported the
cryptography library.

On a phone that is not a theoretical tidiness problem. iOS ships whatever
`cryptography` can be built without a Rust toolchain, which is 3.4.8, from
August 2021, carrying 27 published advisories against a pin of 50.0.1. A
verifier that computes a SHA-256 has no business dragging that in.

So the four pieces move here, unchanged, and `store.py` imports them.
There is still exactly ONE implementation — the corpus in
`chain_vectors.json` names it authoritative, and a second implementation
on any platform must reproduce every recorded verdict rather than be
trusted for agreeing in the easy cases.

STDLIB ONLY, AND CHECKED. `test_crypto_free.py` runs the whole vector
corpus with `cryptography` blocked at the import hook. If anything in this
module's import graph ever reaches for it again, that suite fails rather
than a customer discovering it. See D50.
"""
from __future__ import annotations

import hashlib
import json

# The previous hash of the first entry. A chain starts from a known value
# so that "no previous entry" cannot be forged by omitting the field.
GENESIS = "0" * 64


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _canonical(obj) -> bytes:
    """Deterministic serialization — the hash must be reproducible."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      default=str).encode()


def verify_chain(rows, label, problems):
    """Walk a chain, appending a sentence per problem. Returns the tip.

    Two properties, and they are separate faults with separate messages: a
    link that does not match the previous entry's hash, and an entry whose
    own contents no longer hash to the hash recorded for it.
    """
    prev = GENESIS
    for i, e in enumerate(rows):
        if e["prev_hash"] != prev:
            problems.append(
                f"{label} entry {i} ({e.get('run_id')}): chain broken — "
                f"expected prev {prev[:12]}, found {e['prev_hash'][:12]}")
        # actor_sig is a signature OVER entry_hash, added after it was
        # computed, so it cannot be part of it. Including it here made
        # every signed read fail its own integrity check; signatures are
        # checked by access_signature_summary instead.
        expect = _sha(_canonical({k: v for k, v in e.items()
                                  if k not in ("entry_hash", "actor_sig")}))
        if expect != e["entry_hash"]:
            problems.append(f"{label} entry {i} ({e.get('run_id')}): "
                            f"entry has been altered")
        prev = e["entry_hash"]
    return prev
