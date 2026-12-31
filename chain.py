# Copyright © 2026 AiSSAY, Inc. All rights reserved.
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


# -- lines that a computer did not finish writing (20.13.0, D245) ----------
#
# A file of entries is added to, a line at a time, and a computer can stop
# in the middle of one. What is left is the beginning of a line. The rule
# for reading is that such a line costs itself: what stands before it and
# what comes after it are entries, and hold or fail as entries.

def is_entry(e) -> bool:
    """Whether what a line holds is an entry of a chain: it says what stands
    before it and what it hashes to. `0`, `null` and somebody's `{"a": 1}`
    are JSON too, and were taken for one."""
    return isinstance(e, dict) and isinstance(e.get("prev_hash"), str) and isinstance(e.get("entry_hash"), str)


def after_torn(line: str, tip: str | None = None) -> dict | None:
    """The whole entry at the end of a line that begins with a torn one, or
    None. Until 20.13.0 the entry after an interrupted write went on in the
    middle of its line, and so it is in stores that were written to since.
    Taken only where it hashes to itself and, given `tip`, links to it: no
    torn text does that by chance, and nothing else is taken."""
    read, at = json.JSONDecoder().raw_decode, line.find("{", 1)
    while at > 0:
        try:
            e, end = read(line, at)
        except ValueError:
            e, end = None, 0
        if isinstance(e, dict) and not line[end:].strip() and tip in (None, e.get("prev_hash")) \
                and e.get("entry_hash") == _sha(_canonical({k: v for k, v in e.items() if k not in ("entry_hash", "actor_sig")})):
            return e
        at = line.find("{", at + 1)
    return None


def read_entries(text: str) -> dict:
    """What a file of entries holds, in its order: {"entries", "joined",
    "torn", "unreadable"}. `joined` counts the entries found behind a torn
    line, `torn` says that the last line is one and nothing came after it,
    and `unreadable` numbers any other line that is no entry. Such a line is
    not an interrupted write: the caller decides what it is."""
    lines = [(n, l) for n, l in enumerate(text.splitlines(), 1) if l.strip()]
    out, joined, torn, unreadable = [], 0, False, []
    for i, (n, l) in enumerate(lines):
        try:
            e = json.loads(l)
        except ValueError:
            e = None
        if is_entry(e):
            out.append(e)
            continue
        after = after_torn(l, out[-1]["entry_hash"] if out else GENESIS)
        if after is not None:
            joined += 1
            out.append(after)
        elif i == len(lines) - 1:
            torn = True
        else:
            unreadable.append(n)
    return {"entries": out, "joined": joined, "torn": torn, "unreadable": unreadable}


def verify_lines(text: str) -> dict:
    """A log whose every line names the hash of the line before it (`prev`):
    who was given access, who tried to open the store. Read as lines, so a
    line cut off as it was written is counted and is not a break.

    Two programs can add to such a log in the same moment, and then both
    name the same line. That is not a removal, so what is asked of a line is
    that it names one that stands before it. A line taken out, from the
    middle or from the beginning, or changed, is named by the next one and
    is not there. LIMIT: lines taken off the END leave nothing behind that
    names them, and no check of this file alone can show that."""
    seen, cut, at = set(), [], 0
    for at, line in enumerate([l for l in text.splitlines() if l.strip()], 1):
        try:
            e = json.loads(line)
        except ValueError:
            e = None
        if not isinstance(e, dict):
            cut.append(at)
        elif (e.get("prev") or "") not in (seen or {""}) and not (e.get("prev") == "" and at <= 2):
            return {"intact": False, "entries": at, "broke_at": at - 1, "cut_off": cut}
        seen.add(_sha(line.encode("utf-8")))
    return {"intact": True, "entries": at, "cut_off": cut}
