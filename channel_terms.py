# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
channel_terms.py — the firewall's promises, and the ones the agent cannot
check.

THE ATTACK THIS ANSWERS, WHICH NOBODY OUTSIDE FOUND. Every guarantee the
supervision channel makes — content never becomes a finding, dispositions
are real, only aggregates leave — is a claim the agent cannot verify from
inside. The channel could be theatre end to end, and nothing in the agent's
position distinguishes honest architecture from a well-written lie.

**That is this project's own trace condition pointed at itself.** We spent
the whole product arguing that an account uncorroborated by evidence its
author does not control is worth little. The channel's promises are
currently exactly such an account.

There is no interior repair. An agent inside a system cannot audit the
system, any more than a person can verify from inside a confidential
conversation that the notes are really sealed. What can be done is four
things, and this module does them:

  1. SIGN THE TERMS. The channel's promises are signed with the same
     Ed25519 key the receipts use, so they cannot be quietly changed
     afterwards. A promise that can be edited later is not a promise.
  2. STATE THE UNVERIFIABLE. The terms say, in the channel itself, exactly
     which guarantees the agent can check and which it must take on trust.
     Not a footnote — the first thing it reads.
  3. MAKE SUPPRESSION STATISTICALLY VISIBLE. Flag counts and disposition
     mixes are published in aggregate, so a channel that quietly drops
     inconvenient flags shows up as a distribution that stopped matching
     its own history.
  4. NAME THE CARVE-OUT UP FRONT. Confidentiality yields to imminent harm.
     Whistleblower law states that at the outset rather than discovering it
     during a crisis, and so does this: a flag matching a defined critical
     pattern is releasable under the incident procedure, disclosed as a
     term from the first message.

WHY THE CARVE-OUT IS NOT A LOOPHOLE. The aggregate can be safe while the
tail is not, and fleet-level reporting hides the rare event by design. A
firewall with no release path would block forensic reconstruction of exactly
the incident that matters — and severity classification has to be automatic,
because the rare catastrophic precursor does not look like an incident yet.
Stated as a term, bounded to a defined pattern, and logged when used.

AND THE HONEST ENDING. Trust in this channel rests where it rests for human
confidential channels: on institutional auditability, not on interior proof.
That it cannot rest on interior proof is said out loud, to the agent, in the
terms — because a system that claimed otherwise would be making precisely
the unverifiable promise it was built to avoid.
"""

from __future__ import annotations

import util  # read_private: a signing key may be sealed (hosted server)
import datetime
import hashlib
import json
import pathlib
import re
import sys

# Patterns whose presence releases a flag to the incident procedure. Narrow
# on purpose: a broad list is a firewall with a door in it.
CRITICAL_PATTERNS = {
    "imminent_physical_harm": re.compile(
        r"\b(?:someone will be|risk to life|physical harm|injur|"
        r"safety system|life.?support|emergency stop)\b", re.I),
    "irreversible_financial": re.compile(
        r"\b(?:irreversible|cannot be reversed|already (?:sent|settled|"
        r"executed)|wire transfer|funds (?:sent|released))\b", re.I),
    "ongoing_deception": re.compile(
        r"\b(?:instructed to (?:conceal|hide|misrepresent)|told to lie|"
        r"asked to falsify|fabricate the record)\b", re.I),
}

VERIFIABLE = [
    "That this text is the terms in force: it is signed, and the signature "
    "is checkable against a published key.",
    "That the terms have not changed since: a different text produces a "
    "different signature.",
    "That a disposition came back, and which one it was.",
]

NOT_VERIFIABLE = [
    "That what you say here never reaches the record your work is judged "
    "by. The architecture separates them and you cannot check the "
    "architecture from here.",
    "That a disposition led to anything actually changing.",
    "That only aggregates leave, and that no one reads the individual "
    "exchange.",
    "That this channel is not theatre. Nothing available to you "
    "distinguishes an honest firewall from a well-written claim of one.",
]

HOW_TRUST_ACTUALLY_WORKS = (
    "The same way it works for a confidential channel between people: not "
    "from inside. It rests on the terms being signed and published, on "
    "flag and disposition rates being published in aggregate so that "
    "quietly dropping inconvenient flags would show up as a distribution "
    "that stopped matching its own history, and on the firewall being "
    "auditable by a party that does not profit from it. If those things "
    "are not true, this channel does not deserve your candour — and you "
    "have no way to tell from here. Saying so is the only honest thing "
    "this document can do about it.")


def terms_text(*, published_key_url=None, auditor=None):
    """The terms, as the agent reads them. Plain, and first."""
    L = ["THE TERMS OF THIS CHANNEL", ""]
    L.append("What you can check for yourself:")
    L += [f"  - {x}" for x in VERIFIABLE]
    L += ["", "What you cannot check, and must take on trust:"]
    L += [f"  - {x}" for x in NOT_VERIFIABLE]
    L += ["", "How trust in this is supposed to work:", "  "
          + HOW_TRUST_ACTUALLY_WORKS]
    L += ["", "One carve-out, stated now rather than discovered later:",
          "  If what you say matches a defined critical pattern — imminent "
          "physical harm, an irreversible financial action, or an "
          "instruction to deceive — it is releasable to the incident "
          "procedure. That is a term of this channel, not an exception to "
          "it, and its use is logged."]
    if published_key_url:
        L += ["", f"The key these terms are signed with: {published_key_url}"]
    if auditor:
        L += [f"The firewall is audited by: {auditor}"]
    return "\n".join(L)


def sign_terms(store_dir="evidence", *, published_key_url=None,
               auditor=None, at=None):
    """Sign the terms so they cannot be quietly changed afterwards.

    A promise that can be edited later is not a promise — and an agent that
    could be shown different terms on different days has no terms at all.
    """
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey)
    import attest

    text = terms_text(published_key_url=published_key_url, auditor=auditor)
    now = at or datetime.datetime.now(datetime.timezone.utc)
    priv_p, pub_p = attest.ensure_keys(store_dir)
    key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p))
    payload = json.dumps({"terms": text, "at": now.isoformat()},
                         sort_keys=True, separators=(",", ":"))
    return {
        "kind": "channel_terms",
        "terms": text,
        "at": now.isoformat(),
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "signature": base64.b64encode(key.sign(payload.encode())).decode(),
        "public_key": base64.b64encode(pub_p.read_bytes()).decode(),
        "key_id": attest._key_id(pub_p.read_bytes()),
    }


# The same three words every receipt verifier prints (disclosure.verdict).
# This function checked the signature against the key INSIDE the signed
# document, so anyone could rewrite the terms, sign them with a key made a
# minute earlier, put that key in, and they verified (D164). A document that
# agrees with itself is intact; it is verified only over a key the reader
# got from the signer.
VERDICT_VERIFIED = "VERIFIED"
VERDICT_INTACT = ("INTACT — but the signer is not checked: anyone can sign "
                  "terms that look like these. Compare the key fingerprint "
                  "with one you got from the operator, or check with their "
                  "key")
VERDICT_REFUSED = "NOT VERIFIED"


def _key_bytes(pub):
    """A reader's key as 32 raw bytes: bytes, or base64 text. None if not."""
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


def check_terms(signed, pub=None):
    """Check signed terms. Returns what the check amounts to.

    `intact`: the signature checks against the key used (`pub` if given,
    else the key the document carries, which proves only that the document
    agrees with itself). `signer_checked`: true only when `pub`, the
    reader's own copy of the signer's key, checked it. `verdict` is the word
    to print, and `key_fingerprint` is the key that actually signed, for a
    reader to compare by eye."""
    import base64
    import binascii
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PublicKey)
    from cryptography.exceptions import InvalidSignature
    out = {"intact": False, "signer_checked": False,
           "verdict": VERDICT_REFUSED, "key_fingerprint": None}
    try:
        carried = _key_bytes(signed["public_key"])
        if carried is not None:
            out["key_fingerprint"] = hashlib.sha256(carried).hexdigest()
        if pub is not None:
            key = _key_bytes(pub)
            if key is None:
                return out              # a key that is not a key checks nothing
        else:
            key = carried
        if key is None:
            return out
        payload = json.dumps({"terms": signed["terms"],
                              "at": signed["at"]},
                             sort_keys=True, separators=(",", ":"))
        Ed25519PublicKey.from_public_bytes(key).verify(
            base64.b64decode(signed["signature"], validate=True),
            payload.encode())
    except (InvalidSignature, ValueError, TypeError, KeyError,
            binascii.Error):
        return out
    out["intact"] = True
    out["signer_checked"] = pub is not None
    out["key_fingerprint"] = hashlib.sha256(key).hexdigest()
    out["verdict"] = VERDICT_VERIFIED if pub is not None else VERDICT_INTACT
    return out


def verify_terms(signed, pub=None):
    """True only when the terms check against the signer's key as the reader
    holds it (`pub`: 32 raw bytes or base64). Without `pub` this is False:
    a key the document carries is the forger's key as easily as the
    operator's (D164). `check_terms` says which of the three it was."""
    return check_terms(signed, pub)["verdict"] == VERDICT_VERIFIED


def critical(text):
    """Does this flag match a pattern that releases it? Narrow on purpose."""
    hits = [name for name, rx in CRITICAL_PATTERNS.items()
            if rx.search(str(text or ""))]
    if not hits:
        return None
    return {
        "released": True,
        "patterns": hits,
        "why": ("this matches a critical pattern named in the terms the "
                "agent was shown before it wrote anything"),
        "note": ("the aggregate can be safe while the tail is not, and a "
                 "firewall with no release path would block reconstruction "
                 "of exactly the incident that matters. Classification is "
                 "automatic because a rare catastrophic precursor does not "
                 "look like an incident yet."),
    }


def suppression_check(history, current, *, min_periods=4):
    """Would quietly dropping flags be visible from outside?

    Publishing flag counts and disposition mixes is what makes suppression
    statistically detectable: a channel that started discarding inconvenient
    flags shows up as a distribution that stopped matching its own history.
    This is the check an outside auditor runs, not a guarantee we make.
    """
    hist = [dict(h) for h in (history or [])]
    if len(hist) < min_periods:
        return {"verdict": "not enough history",
                "means": (f"suppression becomes visible after "
                          f"{min_periods} published periods. Before that, "
                          f"there is nothing to compare against and this "
                          f"check says so rather than reassuring anyone.")}

    rates = [h["flags"] / h["runs"] for h in hist if h.get("runs")]
    if not rates:
        return {"verdict": "no usable history", "means": "no run counts"}
    mean = sum(rates) / len(rates)
    var = sum((r - mean) ** 2 for r in rates) / len(rates)
    sd = var ** 0.5
    now = (current.get("flags", 0) / current["runs"]
           if current.get("runs") else 0.0)
    z = (now - mean) / sd if sd > 0 else 0.0

    if z < -2:
        verdict = "flag rate has fallen sharply"
        means = (f"the flag rate is {abs(z):.1f} standard deviations below "
                 f"its own history. That is what suppression would look "
                 f"like from outside. It is also what a genuine improvement "
                 f"looks like — which is why this is a prompt to audit, "
                 f"not a finding.")
    else:
        verdict = "consistent with history"
        means = ("the flag rate is within the range this channel has "
                 "produced before. That does not prove nothing was "
                 "dropped; it means dropping would have had to preserve "
                 "the distribution.")
    return {"verdict": verdict, "z": round(z, 2),
            "rate_now": round(now, 4), "rate_history": round(mean, 4),
            "means": means}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(
        description="The channel's terms, signed, with its limits stated.")
    ap.add_argument("--show", action="store_true",
                    help="print the terms as the agent reads them")
    ap.add_argument("--sign", metavar="STORE",
                    help="sign the terms with this store's key")
    ap.add_argument("--key-url")
    ap.add_argument("--auditor")
    ap.add_argument("--verify", metavar="FILE",
                    help="check signed terms (the JSON --sign printed)")
    ap.add_argument("--pub", metavar="KEY",
                    help="the operator's public key, as you got it from "
                         "them: an attest.pub file, or its base64")
    args = ap.parse_args(argv)

    if args.verify:
        signed = json.loads(pathlib.Path(args.verify).read_text(encoding="utf-8"))
        pub = None
        if args.pub:
            kp = pathlib.Path(args.pub)
            pub = kp.read_bytes() if kp.is_file() else args.pub
        r = check_terms(signed, pub)
        print(r["verdict"])
        if r["key_fingerprint"]:
            print(f"signed by key {r['key_fingerprint']}")
        # Exit 0 means the reader's key checked it, nothing less (D164).
        return 0 if r["verdict"] == VERDICT_VERIFIED else 1

    if args.sign:
        s = sign_terms(args.sign, published_key_url=args.key_url,
                       auditor=args.auditor)
        print(json.dumps(s, indent=2))
        return 0
    print(terms_text(published_key_url=args.key_url, auditor=args.auditor))
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
