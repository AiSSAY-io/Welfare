# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
custody.py — split custody of the master key, and an honest account of it.

The plan's own risk section says it plainly: the master key sits on disk, and
production wants a KMS and split custody. This module does the second half.
It does not do the first, and pretending otherwise would be worse than not
building it.

WHAT THIS BUYS, EXACTLY. The master key is split into N shares of which any K
reconstruct it and any K-1 reveal nothing — not "almost nothing", nothing, in
the information-theoretic sense that K-1 shares are consistent with every
possible key. Shares go to different people, machines, or safes. The security
review answer changes from "one file on one laptop opens everything" to
"restoring this store requires K of N named holders to act together."

WHAT IT DOES NOT BUY, and this is the part a reviewer will press on. The store
cannot read or write without the key, so a running process must reconstruct
it in memory. While that process lives, the reconstructed key exists on one
machine, and anyone with root there can take it. Split custody protects the
key AT REST — backups, archives, a laptop that is lost, an operator who
leaves — and protects against any single holder acting alone. It does not
protect a live process. That is what a KMS or an HSM is for, and this module
is not one.

It also does not solve share distribution, which is the genuinely hard part.
Three shares in three folders on one machine is a longer way of writing one
key on one machine. The mechanism is only worth what the distribution is.

The arithmetic is Shamir over GF(256), byte by byte: a K-1 degree polynomial
per byte with the secret as the constant term, evaluated at N distinct
non-zero points, recovered by Lagrange interpolation at zero. Each share
carries an index, the threshold, and a checksum of the reconstructed secret so
a wrong or corrupted share is refused rather than silently producing garbage
that later fails to decrypt anything. The checksum assumes a high-entropy
secret (a random store key): never split a passphrase with this, because the
checksum in every share would let a single holder test guesses offline.

    python3 custody.py split --store evidence --shares 5 --threshold 3
    python3 custody.py restore --store evidence share1.json share3.json share4.json
"""

from __future__ import annotations
import util
import hashlib, json, os, pathlib, secrets

MAGIC = "aissay-custody/1"

# GF(256) with the AES polynomial x^8 + x^4 + x^3 + x + 1.
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x ^= (_x << 1) ^ (0x11B if _x & 0x80 else 0)
    _x &= 0xFF
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _div(a: int, b: int) -> int:
    if b == 0:
        raise ZeroDivisionError("division by zero in GF(256)")
    if a == 0:
        return 0
    return _EXP[(_LOG[a] - _LOG[b]) % 255]


def split_secret(secret: bytes, shares: int, threshold: int) -> list[bytes]:
    """Split bytes into `shares` pieces, any `threshold` of which recover it."""
    if not 2 <= threshold <= shares <= 255:
        raise ValueError("need 2 <= threshold <= shares <= 255")
    if not secret:
        raise ValueError("nothing to split")
    out = [bytearray() for _ in range(shares)]
    for byte in secret:
        # a random polynomial of degree threshold-1 with this byte as f(0)
        coeffs = [byte] + [secrets.randbelow(256) for _ in range(threshold - 1)]
        for idx in range(1, shares + 1):
            acc = 0
            for c in reversed(coeffs):          # Horner, in the field
                acc = _mul(acc, idx) ^ c
            out[idx - 1].append(acc)
    return [bytes(b) for b in out]


def combine_secret(pieces: list[tuple[int, bytes]]) -> bytes:
    """Recover the secret from (index, bytes) pairs by interpolating at zero."""
    if len(pieces) < 2:
        raise ValueError("at least two shares are needed")
    idxs = [i for i, _ in pieces]
    if len(set(idxs)) != len(idxs):
        raise ValueError("duplicate share indices — the same share twice is "
                         "still one share")
    if any(i == 0 for i in idxs):
        raise ValueError("share index 0 is the secret itself, not a share")
    length = len(pieces[0][1])
    if any(len(p) != length for _, p in pieces):
        raise ValueError("shares are of different lengths — they are not from "
                         "the same split")
    out = bytearray()
    for pos in range(length):
        total = 0
        for i, (xi, data) in enumerate(pieces):
            num = den = 1
            for j, (xj, _) in enumerate(pieces):
                if i == j:
                    continue
                num = _mul(num, xj)
                den = _mul(den, xi ^ xj)
            total ^= _mul(data[pos], _div(num, den))
        out.append(total)
    return bytes(out)


# --------------------------------------------------------------------------
# The store's key, in and out
# --------------------------------------------------------------------------

def _key_path(store_dir):
    """The key file this store actually has.

    A wrapped store has master.key.wrapped and no master.key, and every
    caller that assumed the plain name would silently look at a file that is
    not there. Resolving it once, here, is the difference between custody
    working on a wrapped store and reporting that it has no key.
    """
    d = pathlib.Path(store_dir)
    w = d / "master.key.wrapped"
    return w if (w.exists() and not (d / "master.key").exists()) else \
        d / "master.key"


def split_master_key(store_dir, shares=5, threshold=3, out_dir=None,
                     holders=None) -> list[str]:
    """Split a store's master key into share files.

    WHEN THE STORE IS WRAPPED UNDER A PASSPHRASE, this splits the WRAPPED
    key, not the key itself. The two layers met for the first time when the
    passphrase provider was written, and the composition had to be decided
    rather than discovered:

      - splitting the raw key would mean K holders can reconstruct a working
        key WITHOUT the passphrase, which quietly removes the protection the
        wrap was added for;
      - splitting the wrapped blob means K holders reconstruct ciphertext,
        and the passphrase is still required to use it.

    The second is strictly stronger and preserves both properties, so it is
    what happens. The composed guarantee, stated once: no single holder can
    reconstruct the store, AND reconstruction alone is not enough — someone
    must also know the passphrase. Restoring a wrapped store therefore
    produces master.key.wrapped and leaves it wrapped.

    The key on disk is NOT removed. Removing it here would mean a single
    command could make a store unreadable if the shares were not yet safely
    distributed — and an evidence tool whose setup step can destroy the
    evidence is not a safe tool. Deleting the original is a deliberate second
    act, after the holders confirm they can restore.
    """
    key = _key_path(store_dir)
    if not key.exists() and (pathlib.Path(store_dir) / "master.key.os").exists():
        raise FileNotFoundError(
            f"the key to {store_dir} is kept by this computer, and there is no "
            f"file of it to split. Put it back in the folder first: "
            f"python3 computer_key.py {store_dir} --unlock")
    if not key.exists():
        raise FileNotFoundError(
            f"no master.key or master.key.wrapped at {store_dir}. There is "
            f"nothing to split: this store has no key of its own, which "
            f"happens when it uses an external key provider. Split what that "
            f"provider holds, by whatever means it supports.")
    if not key.exists():
        raise FileNotFoundError(f"no master.key at {key}")
    secret = key.read_bytes()
    parts = split_secret(secret, shares, threshold)
    digest = hashlib.sha256(secret).hexdigest()
    out_dir = pathlib.Path(out_dir or (pathlib.Path(store_dir) / "shares"))
    out_dir.mkdir(parents=True, exist_ok=True)
    names = list(holders or [])
    written = []
    for i, part in enumerate(parts, start=1):
        holder = names[i - 1] if i - 1 < len(names) else ""
        doc = {
            "format": MAGIC,
            "index": i,
            "threshold": threshold,
            "shares": shares,
            "holder": holder,
            "secret_sha256": digest,
            # What was split. A wrapped store's shares reconstruct
            # CIPHERTEXT, and restoring that under the plain name would put a
            # file the store cannot read where it expects a key — and trip
            # the guard that stops a provider switch from orphaning records.
            # The shares have to carry which it was; nothing else knows at
            # restore time, because by then neither file exists.
            "wrapped": key.name.endswith(".wrapped"),
            "share": part.hex(),
            "note": f"One of {shares} shares of an AiSSAY store's master key. "
                    f"Any {threshold} of them reconstruct it; any "
                    f"{threshold - 1} reveal nothing about it. This file is "
                    f"useless alone and dangerous in a pile — keep it apart "
                    f"from the others.",
        }
        p = out_dir / f"share{i}.json"
        p.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        util.protect_file(p)
        written.append(str(p))
    return written


def load_share(path) -> dict:
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if doc.get("format") != MAGIC:
        raise ValueError(f"{path} is not an {MAGIC} share")
    return doc


def _is_wrapped(path) -> bool:
    """A restored blob that is still ciphertext should be written back as
    such, so nobody mistakes K reconstructed shares for access to the data."""
    return str(path).endswith(".wrapped")


def restore_master_key(store_dir, share_paths, write=True, force=False) -> dict:
    """Reconstruct the key from shares, verifying it is the right one.

    The checksum matters more than it looks: without it, a wrong share
    combination produces a plausible-looking key that simply fails to decrypt
    anything, and the operator is left debugging the store instead of their
    shares.
    """
    docs = [load_share(p) for p in share_paths]
    thresholds = {d["threshold"] for d in docs}
    digests = {d["secret_sha256"] for d in docs}
    if len(thresholds) != 1:
        raise ValueError("these shares came from different splits "
                         f"(thresholds {sorted(thresholds)})")
    if len(digests) != 1:
        raise ValueError("these shares are for different secrets — check "
                         "which store each belongs to")
    k = thresholds.pop()
    if len(docs) < k:
        raise ValueError(f"{len(docs)} share(s) supplied; {k} are required. "
                         f"Fewer than {k} reveal nothing, by design.")
    secret = combine_secret([(d["index"], bytes.fromhex(d["share"]))
                             for d in docs])
    if hashlib.sha256(secret).hexdigest() != digests.pop():
        raise ValueError("the reconstructed key does not match the checksum "
                         "these shares carry — a share is corrupt, or they "
                         "are not all from the same split")
    out = {"restored": True, "bytes": len(secret),
           "holders": [d.get("holder") for d in docs],
           "threshold": k}
    if write:
        was_wrapped = any(d.get("wrapped") for d in docs)
        p = (pathlib.Path(store_dir) / "master.key.wrapped") if was_wrapped \
            else _key_path(store_dir)
        out["still_wrapped"] = was_wrapped
        if was_wrapped:
            out["note"] = (
                "these shares reconstructed a WRAPPED key. K holders now "
                "have the ciphertext; the store still cannot be read without "
                "the passphrase. That is the composed guarantee: no single "
                "holder can reconstruct it, and reconstruction alone is not "
                "access.")
        # A key already on disk that DIFFERS from the reconstruction means the
        # operator is about to overwrite one store's key with another's — the
        # single most evidence-destroying mistake this tool could make, one
        # wrong --store away. Refuse unless forced; matching keys rewrite
        # harmlessly.
        if p.exists() and p.read_bytes() != secret and not force:
            raise ValueError(
                f"a master.key already exists at {p} and it is NOT the key "
                f"these shares reconstruct. Writing would orphan every record "
                f"that key encrypts. If you are certain this store should "
                f"hold the reconstructed key, pass force=True (--force).")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(secret)
        util.protect_file(p)
        out["written_to"] = str(p)
    else:
        out["key"] = secret
    return out


def custody_statement(store_dir) -> dict:
    """What a security reviewer should be told, without overstating it."""
    shares_dir = pathlib.Path(store_dir) / "shares"
    n = len(list(shares_dir.glob("share*.json"))) if shares_dir.exists() else 0
    key_present = _key_path(store_dir).exists()
    by_computer = not key_present and (pathlib.Path(store_dir) / "master.key.os").exists()
    co_located = n > 0        # shares under <store>/shares/ share every backup,
                              # archive and stolen laptop with the store itself
    return {
        "shares_co_located_with_store": co_located,
        "master_key_on_disk": key_present,
        "master_key_kept_by_the_computer": by_computer,
        "shares_generated": n,
        "protects": "the key at rest — backups, archives, a lost laptop, an "
                    "operator who leaves, and any single holder acting alone",
        "does_not_protect": "a running process. The store cannot read or write "
                            "without the key, so an operating process holds "
                            "the reconstructed key in memory; anyone with root "
                            "on that machine can take it. That is what a KMS "
                            "or HSM is for, and this is not one.",
        "hardest_part": "distribution. Shares in three folders on one machine "
                        "are a longer way of writing one key on one machine — "
                        "the mechanism is worth exactly what the separation is.",
        "honest_summary": (
            "Shares generated but still sitting beside the store — separation "
            "not yet achieved; distribute them, verify a restore, then delete "
            "the key deliberately."
            if co_located else
            "Split custody is configured; the key is still present on disk."
            if key_present and n else
            "Split custody is configured, and the computer the key was given "
            "to still keeps it."
            if by_computer and n else
            "Split custody is configured and the key is not on disk."
            if n else
            "No split custody: the computer this store is on keeps its key, "
            "for one account (computer_key.py)."
            if by_computer else
            "No split custody: a single master.key on disk opens this store."),
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Split custody of a store's master key.")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("split"); s.add_argument("--store", default="evidence")
    s.add_argument("--shares", type=int, default=5)
    s.add_argument("--threshold", type=int, default=3)
    s.add_argument("--holders", default="", help="comma-separated names")
    s.add_argument("--out", default=None)
    s.add_argument("--seal", action="store_true",
                   help="the store is a welfare log: seal the custody declaration "
                        "into it, so the agents are told who holds the shares")
    r = sub.add_parser("restore"); r.add_argument("--store", default="evidence")
    r.add_argument("shares", nargs="+")
    st = sub.add_parser("status"); st.add_argument("--store", default="evidence")
    args = ap.parse_args(argv)

    if args.cmd == "split":
        holders = [h.strip() for h in args.holders.split(",") if h.strip()]
        paths = split_master_key(args.store, args.shares, args.threshold,
                                 out_dir=args.out, holders=holders)
        print(f"wrote {len(paths)} share(s); any {args.threshold} restore the key")
        for p in paths:
            print("  ", p)
        if args.seal:
            # Until 19.9.34 this command wrote the shares and sealed nothing,
            # so the agent was still told "the operator alone" (D118).
            import welfare as _w
            rec = _w.record_custody(_w.WelfareStore(args.store), args.shares,
                                    args.threshold, holders,
                                    args.out or str(pathlib.Path(args.store).parent))
            if rec.get("refused"):
                print(f"custody declaration NOT sealed: {rec['refused']}")
                return 1
            print(f"custody declaration sealed: {rec['recorded']}; the next briefing "
                  f"states {len(holders)} holder(s), threshold {args.threshold}")
        print("\nThe original master.key is still on disk. Distribute the "
              "shares, confirm a restore works, and only then remove it — a "
              "setup step that can destroy the evidence is not a safe one.")
    elif args.cmd == "restore":
        out = restore_master_key(args.store, args.shares)
        print(f"restored {out['bytes']}-byte key to {out['written_to']} "
              f"from {len(args.shares)} share(s)")
    else:
        print(json.dumps(custody_statement(args.store), indent=2))


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    raise SystemExit(main() or 0)
