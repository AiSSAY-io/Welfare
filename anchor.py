# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
anchor.py — the chain tip, recorded where this process cannot rewrite it.

store.py is honest about its deepest limit: the chain is tamper-EVIDENT, not
tamper-proof. An attacker with write access — including the operator — can
rewrite the whole file from genesis, recompute every hash, and verify()
passes. attest.py does not close this either: the signing key belongs to the
same operator. Everything AiSSAY proves today, it proves with the operator's
own pen.

This module takes the tip of the chain and records it OUTSIDE the house, on a
schedule. Each anchor is a small signed statement — "at time T, after N
entries, the chain tip was H" — appended to a local anchor ledger (itself
hash-chained) and pushed to one or more external targets. Later, verification
replays the chain and checks that every anchored tip appears in the chain's
own history, in order. A wholesale rewrite after an anchor cannot survive
that check: the rewritten chain no longer passes through the anchored tips,
and the anchors live where the rewriter's pen does not reach.

What an anchor proves depends entirely on where it lands, so the targets say
so out loud:

  FileTarget      a directory — proves nothing if it shares a disk and an
                  owner with the store; proves a great deal if it is an
                  object-locked bucket mount, a WORM share, or another
                  machine. The target cannot know which, so it says neither.
  CommandTarget   pipes each anchor line to a shell command — mail it,
                  `git -C /elsewhere commit`, POST it. Proof strength is the
                  command's, not this module's.
  print           always available: the anchor line on stdout, for pasting
                  into a ticket, a compliance email, a notary's inbox. The
                  oldest external anchor in the world is a dated piece of
                  paper someone else holds.

Honest limits, stated where they belong: an anchor timestamps the PAST, not
the present — everything appended after the last anchor is still rewritable
until the next one, so anchor cadence is the size of the exposure window. An
anchor also cannot detect a rewrite that preserves every anchored tip as a
prefix and only falsifies entries after the last anchor; that is the same
window, seen from the other side. Anchor often, and anchor after anything
that matters.

    from anchor import anchor_now, verify_anchors, FileTarget
    a = anchor_now(store, targets=[FileTarget("/mnt/elsewhere/anchors")])
    report = verify_anchors(store)            # local ledger vs chain
    report = verify_anchors(store, external="/mnt/elsewhere/anchors/anchors.jsonl")

    python3 anchor.py --store evidence --now
    python3 anchor.py --store evidence --verify
    python3 anchor.py --store evidence --verify --against /elsewhere/anchors.jsonl
"""

from __future__ import annotations
import util  # read_private: a signing key may be sealed (hosted server)
import argparse, datetime, hashlib, json, os, pathlib, subprocess, sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)

from attest import ensure_keys, _b64, _unb64, _key_id
from chain import after_torn

UTC = datetime.timezone.utc
GENESIS = "0" * 64
LEDGER_NAME = "anchors.jsonl"


def _now():
    return datetime.datetime.now(UTC).isoformat()


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()


# --------------------------------------------------------------------------
# Targets — each one names what it can and cannot prove
# --------------------------------------------------------------------------

class FileTarget:
    """Append each anchor line to <directory>/anchors.jsonl.

    Proof strength is the directory's, not this class's: a directory on the
    same disk with the same owner as the store proves nothing an attacker
    with that ownership cannot unprove. Point it somewhere the store's
    writer genuinely cannot write — another host, a WORM mount, an
    object-locked bucket — and the anchor becomes evidence."""

    def __init__(self, directory):
        self.dir = pathlib.Path(directory)

    def deliver(self, line: str):
        self.dir.mkdir(parents=True, exist_ok=True)
        util.add_line(self.dir / LEDGER_NAME, line, private=False, keep=True)
        return f"file:{self.dir / LEDGER_NAME}"


class CommandTarget:
    """Pipe each anchor line to a shell command's stdin — mail it, commit it
    to a repo on another machine, POST it with curl. The anchor is exactly as
    external as the command makes it. A non-zero exit is a delivery FAILURE
    and is reported as one; an anchor that silently failed to leave the house
    is worse than no anchor, because it is believed."""

    def __init__(self, command: str, timeout: int = 30):
        self.command, self.timeout = command, timeout

    def deliver(self, line: str):
        proc = subprocess.run(self.command, shell=True, input=line.encode(),
                              capture_output=True, timeout=self.timeout)
        if proc.returncode != 0:
            raise RuntimeError(
                f"anchor delivery command exited {proc.returncode}: "
                f"{proc.stderr.decode(errors='replace')[:200]}")
        return f"command:{self.command.split()[0]}"


# --------------------------------------------------------------------------
# Minting
# --------------------------------------------------------------------------

def _ledger_path(store) -> pathlib.Path:
    return pathlib.Path(store.dir) / LEDGER_NAME


def _load_ledger(path: pathlib.Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"_malformed_line": i, "_raw": line[:120]})
    return out


def _entry_hashes(path: pathlib.Path) -> list[str]:
    """Every entry_hash in a chained jsonl file, in file order, read straight
    from disk — the verifier must not depend on the store's own view."""
    if not path.exists():
        return []
    hashes = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line:
            try:
                hashes.append(json.loads(line).get("entry_hash", ""))
            except (ValueError, AttributeError):
                # the entry behind a line that was cut off counts as the
                # entry it is (D245); any other such line never matches
                hashes.append((after_torn(line) or {}).get("entry_hash", ""))
    return hashes


def _chain_entry_hashes(store) -> list[str]:
    return _entry_hashes(pathlib.Path(store.dir) / "chain.jsonl")


def _access_entry_hashes(store) -> list[str]:
    return _entry_hashes(pathlib.Path(store.dir) / "access.jsonl")


def _instrument_stamp():
    """Version of the learned profile and the key that approves its rules."""
    try:
        import instrument, pathlib as _pl
        pub = _pl.Path(instrument.PROFILE_PATH).parent / "attest.pub"
        return {"profile_version": instrument.profile_version(),
                "approval_key_id": (_key_id(pub.read_bytes())
                                    if pub.exists() else None)}
    except Exception:                                    # noqa: BLE001
        return {"profile_version": "0:defaults", "approval_key_id": None}


def anchor_now(store, targets=None, note: str = "") -> dict:
    """Mint one anchor: sign the current tips, append to the local ledger,
    deliver to every target. Returns the anchor with a `delivered` list —
    read it; an anchor that reached no external target has anchored nothing
    yet, and the dict says so rather than implying otherwise."""
    priv_p, pub_p = ensure_keys(store.dir)
    key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p))

    ledger_p = _ledger_path(store)
    prior = [a for a in _load_ledger(ledger_p) if "payload" in a]
    prev_hash = _sha(_canonical(prior[-1])) if prior else GENESIS

    tips = store.anchor()                     # {"at", "chain_tip", "access_tip"}
    payload = {
        "v": 1,
        "seq": len(prior) + 1,
        "at": _now(),
        "chain_tip": tips["chain_tip"],
        "access_tip": tips["access_tip"],
        "chain_len": len(_chain_entry_hashes(store)),
        "prev_anchor_hash": prev_hash,
        "key_id": _key_id(pub_p.read_bytes()),
        # The learned instrument is evidence too, and it is signature-guarded
        # by a key that lives beside it. Witnessing its version and the key
        # that approves its rules is what makes a swapped trust root evident:
        # the witness holds yesterday's key id, and a replacement cannot
        # reach into an external copy to change it.
        "instrument": _instrument_stamp(),
        "note": str(note)[:200],
    }
    body = _canonical(payload)
    anchor = {"payload": payload, "sig": _b64(key.sign(body))}
    line = json.dumps(anchor, sort_keys=True, separators=(",", ":"))

    util.add_line(ledger_p, line, keep=True)

    delivered, failed = [], []
    for t in (targets or []):
        try:
            delivered.append(t.deliver(line))
        except Exception as e:                # noqa: BLE001 — report, don't mask
            failed.append(f"{type(t).__name__}: {e}")

    result = dict(anchor, delivered=delivered, delivery_failures=failed,
                  external=bool(delivered))
    if not delivered:
        result["warning"] = ("this anchor reached no external target — it is "
                             "recorded, not yet anchored. Deliver the line "
                             "below somewhere this process cannot write.")
        result["line"] = line
    return result


# --------------------------------------------------------------------------
# Verification
# --------------------------------------------------------------------------

def verify_anchors(store, external: str | None = None) -> dict:
    """Replay the chain against the anchor ledger. Checks, in order:

      1. every anchor's signature verifies under the store's public key
      2. the anchor ledger's own hash chain is intact and seq is monotonic
      3. every anchored chain_tip appears in the chain's entry-hash history,
         at positions that advance with seq — a rewritten chain fails here
      4. the anchored chain_len matches the tip's position (a chain truncated
         and regrown to a colliding tip cannot also match its recorded length)
      5. every anchored access_tip likewise appears in the ACCESS log's
         history, in order — the access log answers "who looked at this?",
         and a rewrite of it is the quiet way to erase a leak; an anchor
         that only guarded the chain would leave that door open
      6. if `external` names a copy of the ledger held elsewhere, the local
         ledger must contain every external anchor, verbatim — the EXTERNAL
         copy is authoritative, because it is the one the rewriter could not
         reach

    Returns {"intact": bool, "anchors": n, "problems": [...]}. An empty
    ledger is reported as exactly that — unanchored is a state, not an error,
    but it is a state worth knowing you are in."""
    problems = []
    pub_p = pathlib.Path(store.dir) / "attest.pub"
    if not pub_p.exists():
        return {"intact": False, "anchors": 0,
                "problems": ["no attest.pub beside the store — anchors cannot "
                             "be verified without the public key"]}
    pub = Ed25519PublicKey.from_public_bytes(pub_p.read_bytes())

    raw = _load_ledger(_ledger_path(store))
    anchors = []
    for a in raw:
        if "_malformed_line" in a:
            problems.append(f"anchor ledger line {a['_malformed_line']} is not "
                            f"valid JSON")
            continue
        anchors.append(a)

    # 1 + 2 — signatures, internal chain, monotonic seq
    prev_hash, prev_seq = GENESIS, 0
    verified = []
    for i, a in enumerate(anchors, 1):
        p = a.get("payload", {})
        try:
            pub.verify(_unb64(a.get("sig", "")), _canonical(p))
        except Exception:
            problems.append(f"anchor {i}: signature does not verify — treat "
                            f"this anchor as absent, and ask who wrote it")
            continue
        if p.get("prev_anchor_hash") != prev_hash:
            problems.append(f"anchor {i} (seq {p.get('seq')}): prev_anchor_hash "
                            f"does not match the preceding anchor — the anchor "
                            f"ledger itself has been altered or reordered")
        if p.get("seq") != prev_seq + 1:
            problems.append(f"anchor {i}: seq {p.get('seq')} after seq "
                            f"{prev_seq} — anchors are missing or reordered")
        prev_hash = _sha(_canonical(a))
        prev_seq = p.get("seq", prev_seq + 1)
        verified.append(p)

    # 3 + 4 — every anchored tip must sit in the chain's history, in order
    hashes = _chain_entry_hashes(store)
    positions = {h: i + 1 for i, h in enumerate(hashes)}     # 1-based length
    # anchors an operator has signed a fork acknowledgement for
    acked, ack_notes = set(), []
    for entry in anchors:
        p = entry.get("payload", {})
        if p.get("kind") == "fork_acknowledgement":
            try:
                pub.verify(_unb64(entry.get("sig", "")), _canonical(p))
            except Exception:                                # noqa: BLE001
                problems.append("a fork acknowledgement in the ledger does not "
                                "verify — treat it as absent and ask who wrote it")
                continue
            strength = p.get("key_strength", "operator only")
            if p.get("reviewer"):
                # A claimed countersignature must actually verify, or the
                # statement is weaker than it looks — which is worse than
                # being plainly weak.
                try:
                    from attest import ensure_reviewer_key
                    _, r_pub = ensure_reviewer_key(store.dir, p["reviewer"])
                    Ed25519PublicKey.from_public_bytes(
                        r_pub.read_bytes()).verify(
                        _unb64(entry.get("reviewer_sig", "")), _canonical(p))
                except Exception:                        # noqa: BLE001
                    problems.append(
                        f"a fork acknowledgement names reviewer "
                        f"{p.get('reviewer')!r} but the countersignature does "
                        f"not verify — read it as unsigned by that reviewer")
                    strength = "operator only (reviewer signature invalid)"
            acked.update(s for s in (p.get("orphaned_anchor_seqs") or []))
            ack_notes.append({"at": p.get("at"),
                              "diverged_after_entry": p.get("diverged_after_entry"),
                              "actor": p.get("actor"),
                              "reviewer": p.get("reviewer"),
                              "key_strength": strength,
                              "reason": p.get("reason"),
                              "orphaned": p.get("orphaned_anchor_seqs")})

    last_pos = 0
    present_seqs, missing_seqs, last_present = [], [], None
    for p in verified:
        if p.get("kind") == "fork_acknowledgement":
            continue
        tip = p.get("chain_tip")
        if tip == GENESIS:
            continue                          # anchored an empty chain: fine
        pos = positions.get(tip)
        if pos is None:
            missing_seqs.append((p.get("seq"), p.get("at"), pos))
            if p.get("seq") in acked:
                continue          # a fork the operator signed a statement about
            problems.append(
                f"anchored tip {str(tip)[:12]} (seq {p.get('seq')}, "
                f"{p.get('at')}) does not appear anywhere in the current "
                f"chain — the chain has been rewritten or truncated past "
                f"this anchor, or this store is a different branch (see "
                f"the diagnosis below)")
            continue
        present_seqs.append(p.get("seq"))
        last_present = (p.get("seq"), pos, p.get("at"))
        if pos < last_pos:
            problems.append(f"anchored tips appear out of order in the chain "
                            f"(seq {p.get('seq')}) — history has been "
                            f"reordered")
        if p.get("chain_len") is not None and p["chain_len"] != pos:
            problems.append(
                f"anchor seq {p.get('seq')} recorded chain length "
                f"{p['chain_len']} but its tip sits at position {pos} — the "
                f"chain around this anchor is not the chain that was anchored")
        last_pos = max(last_pos, pos)

    # 5 — the access log is anchored history too
    a_hashes = _access_entry_hashes(store)
    a_positions = {h: i + 1 for i, h in enumerate(a_hashes)}
    a_last = 0
    for p in verified:
        if p.get("kind") == "fork_acknowledgement":
            continue
        tip = p.get("access_tip")
        if tip in (None, GENESIS):
            continue
        pos = a_positions.get(tip)
        if pos is None:
            if p.get("seq") in acked:
                continue      # same fork, same signed statement
            problems.append(
                f"anchored ACCESS-log tip {str(tip)[:12]} (seq {p.get('seq')}, "
                f"{p.get('at')}) does not appear in the current access log — "
                f"the who-read-what history has been rewritten or truncated "
                f"past this anchor")
            continue
        if pos < a_last:
            problems.append(f"anchored access-log tips appear out of order "
                            f"(seq {p.get('seq')}) — access history has been "
                            f"reordered")
        a_last = max(a_last, pos)

    # 6 — an external copy outranks the local ledger
    foreign = 0
    if external:
        # An external ledger is a shared place — a synced folder, a ticket
        # queue, a WORM mount — and other stores write there too. A test
        # store's anchors are not this store's pruned history; they are
        # somebody else's evidence, and reporting them as tampering teaches
        # the operator to ignore the alarm. Every anchor is signed, and every
        # store signs with its own attest key, so the key ID answers "is this
        # mine?" without anyone having to keep ledgers apart by hand.
        my_key = _key_id(pub_p.read_bytes())
        ext_lines = [ln.strip() for ln in
                     pathlib.Path(external).read_text(encoding="utf-8").splitlines() if ln.strip()]
        local_lines = {json.dumps(a, sort_keys=True, separators=(",", ":"))
                       for a in anchors}
        for ln in ext_lines:
            try:
                obj = json.loads(ln)
                normal = json.dumps(obj, sort_keys=True, separators=(",", ":"))
            except json.JSONDecodeError:
                problems.append("external anchor copy contains a malformed "
                                "line — resolve before trusting either copy")
                continue
            if (obj.get("payload") or {}).get("key_id") != my_key:
                # A different key means one of two very different things: a
                # second store sharing this ledger, or OUR history signed by
                # a key we no longer hold — a replaced trust root. They are
                # told apart by whether the anchor points into our chain: no
                # other store's tips appear in our history.
                tip = (obj.get("payload") or {}).get("chain_tip")
                if tip and tip in set(hashes):
                    problems.append(
                        f"an anchor signed by a DIFFERENT key "
                        f"({str((obj.get('payload') or {}).get('key_id'))[:12]}) "
                        f"witnesses a tip that is in this chain's own history. "
                        f"That is not another store — it is this store's "
                        f"history signed by a key this store no longer holds. "
                        f"Either the attestation key was rotated without "
                        f"recording it, or the trust root was replaced. "
                        f"Verification here consults the local public key, so "
                        f"a replacement verifies against itself; only this "
                        f"external copy shows the change.")
                    continue
                foreign += 1
                continue          # another store's anchor, not our history
            if normal not in local_lines:
                # VERIFIED BEFORE IT IS BELIEVED (20.13.0). The key id is
                # public, so anybody who can write to a shared place could
                # put a line there under it, and it was read as this
                # store's own missing history. It is, if it is signed.
                ours = obj.get("payload") or {}
                try:
                    pub.verify(_unb64(obj.get("sig", "")), _canonical(ours))
                except Exception:                            # noqa: BLE001
                    problems.append(
                        f"a line in the external copy (seq {ours.get('seq')}) claims this store's key and its "
                        f"signature does not verify. It is not evidence that anything is missing here: it was "
                        f"damaged there, or somebody else wrote it")
                    continue
                gone = ours.get("kind") != "fork_acknowledgement" and ours.get("chain_tip") not in (None, GENESIS) \
                    and ours.get("chain_tip") not in positions
                problems.append(
                    "an anchor in the external copy is missing from the local "
                    "ledger — the local ledger has been pruned; the external "
                    "copy is authoritative"
                    + (f". And what it witnessed (seq {ours.get('seq')}, {ours.get('at')}) is nowhere in this chain: "
                       f"the entries up to it were replaced or cut off as well, or this is an older copy of the store"
                       if gone else ""))

    # A rewrite and a fork both break verification, and they are not the same
    # event. If the earliest anchors match and every later one is missing, the
    # chain did not have its history altered — it DIVERGED, which is what a
    # restore from an older backup or a lost working copy looks like. Saying
    # "rewritten or truncated" to someone whose real problem is a fork sends
    # them hunting an attacker instead of finding their other folder.
    if present_seqs and missing_seqs and min(
            s for s, _a, _p in missing_seqs if s is not None) > max(present_seqs):
        seq, pos, at = last_present
        out_diag = {
            "shape": "divergence",
            "common_ancestor_entry": pos,
            "last_matching_anchor": {"seq": seq, "at": at},
            "first_divergent_anchor": missing_seqs[0][0],
            "reading": (f"This chain and the anchors agree up to entry {pos} "
                        f"(anchor seq {seq}, {at}) and then part company. That "
                        f"is a FORK, not an alteration: the anchored branch "
                        f"continued somewhere this store did not. The usual "
                        f"cause is a restore from an older copy, or a working "
                        f"folder that was lost while its anchors survived. "
                        f"Find the other copy if you need those records; if it "
                        f"is gone, this branch is the one you have and it "
                        f"needs a fresh anchor lineage. Nothing here shows "
                        f"history being edited."),
        }
    else:
        out_diag = None

    out = {"intact": not problems, "anchors": len(verified),
           "chain_entries": len(hashes), "problems": problems}
    if ack_notes:
        out["acknowledged_forks"] = ack_notes
    if out_diag:
        out["diagnosis"] = out_diag
    if foreign:
        out["foreign_anchors_ignored"] = foreign
        out["note"] = (f"{foreign} anchor(s) in the external copy were signed "
                       f"by a different store's key and were ignored. That is "
                       f"normal when a ledger is shared; they are another "
                       f"store's evidence, not this one's missing history.")
    return out


def repair(store, reason: str, external: str, targets=None,
           reviewer: str = "") -> dict:
    """Restore, diagnose, acknowledge and re-verify — in one operation.

    The individual steps each have preconditions, and getting them in the
    wrong order produces a refusal that reads like a different problem. That
    is an interface failing its user: recovering an evidence store after a
    lost folder is a single intention, and it should be a single command.

    Nothing here is a shortcut past a safeguard. Restoration still imports
    only this key's anchors and still refuses to overwrite a populated
    ledger; acknowledgement still refuses anything that is not a divergence;
    and the fork is still annotated rather than erased. The difference is
    that the operator states the intention once and the tool sequences it.
    """
    steps = []
    ledger_p = _ledger_path(store)
    steps.append({"step": "inspect",
                  "ledger": str(ledger_p),
                  "local_anchors": len(_load_ledger(ledger_p)),
                  "chain_entries": len(_chain_entry_hashes(store))})

    if not _load_ledger(ledger_p):
        r = restore_ledger(store, external)
        steps.append({"step": "restore", **r})
        if r.get("error"):
            return {"repaired": False, "steps": steps,
                    "error": r["error"]}
    else:
        steps.append({"step": "restore", "skipped":
                      "the local ledger already has anchors"})

    v1 = verify_anchors(store, external=external)
    steps.append({"step": "verify", "intact": v1["intact"],
                  "problems": len(v1["problems"]),
                  "diagnosis": (v1.get("diagnosis") or {}).get("shape")})

    if v1["intact"]:
        return {"repaired": True, "steps": steps,
                "note": "nothing needed acknowledging — the chain and its "
                        "anchors already agree."}

    if (v1.get("diagnosis") or {}).get("shape") != "divergence":
        # Not a fork. Repair does not get to make that go away, and the
        # operator needs the actual findings rather than a refusal about a
        # mechanism that does not apply here.
        return {"repaired": False, "steps": steps,
                "remaining": v1["problems"],
                "error": "verification failed, but not because of a fork. "
                         "These are the findings; repair cannot and should "
                         "not clear them."}

    ack = acknowledge_fork(store, reason, targets, reviewer=reviewer)
    steps.append({"step": "acknowledge", **ack})
    if not ack.get("acknowledged"):
        return {"repaired": False, "steps": steps,
                "remaining": v1["problems"], "error": ack.get("error")}

    v2 = verify_anchors(store, external=external)
    steps.append({"step": "verify again", "intact": v2["intact"],
                  "problems": v2["problems"]})
    return {"repaired": v2["intact"], "steps": steps,
            "remaining": v2["problems"],
            "note": "the fork is on the record with your reason; verification "
                    "reports it as acknowledged from now on rather than as an "
                    "unexplained failure."}


def acknowledge_fork(store, reason: str, targets=None, reviewer: str = "") -> dict:
    """Record, permanently and signed, that this chain diverged from its own
    anchors — and why.

    Forks happen to honest operators: a machine is replaced, a folder is lost,
    a store is restored from an older backup while its anchors survive. After
    one, the orphaned anchors can never match again, so without a way to
    record the event verification fails forever and the operator learns to
    ignore it. An alarm that cannot be resolved is an alarm that stops being
    read, which is worse than no alarm.

    So the fork is not erased — it is ANNOTATED. The acknowledgement names the
    divergence point, lists exactly which anchors are orphaned, carries the
    operator's stated reason, and is signed and delivered to the same external
    witness as any anchor. Afterwards verification reports the fork as
    acknowledged rather than as an unexplained failure, and the annotation is
    part of the record forever.

    The limit cannot be removed, but it can be narrowed. Signed by the
    operator key alone, the statement means "whoever holds this store's key
    says a fork happened". Countersigned by a named reviewer's own key —
    `reviewer="j.okafor"` — it means "the operator and a named reviewer both
    say so", which takes two people rather than one and leaves both names on a
    record delivered outside the house. Verification reports which of the two
    a given acknowledgement carries, because a reader is entitled to know
    whether one person or two stood behind it.

    Single-key acknowledgements remain valid: they were honest statements when
    made, and invalidating them retroactively would be its own kind of
    rewriting. They are simply reported as single-key.
    """
    v = verify_anchors(store)
    diag = v.get("diagnosis")
    if not diag or diag.get("shape") != "divergence":
        # An empty local ledger looks the same as "no divergence" to the
        # caller, and it is a completely different situation with a different
        # fix. Saying so saves the reader from concluding the tool is wrong.
        if not v.get("anchors"):
            return {"acknowledged": False,
                    "error": "there are no anchors in this store's local "
                             "ledger, so there is nothing to diverge FROM. If "
                             "the anchors exist in an external witness — a new "
                             "folder always starts empty — restore them first:\n"
                             "  anchor.py --restore-from <path>/anchors.jsonl\n"
                             "then acknowledge the fork."}
        return {"acknowledged": False,
                "error": "this store's anchors do not show a divergence. An "
                         "acknowledgement is for a fork; it is not a way to "
                         "silence other findings."}
    if not str(reason).strip():
        return {"acknowledged": False,
                "error": "a fork acknowledgement without a reason records "
                         "nothing worth having — say what happened."}

    priv_p, pub_p = ensure_keys(store.dir)
    key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p))
    ledger_p = _ledger_path(store)
    prior = _load_ledger(ledger_p)

    # The record chain and the ACCESS log are two chains, and they diverge
    # independently — reading a record writes an access entry, so two copies
    # of a store drift apart in who-read-what before they drift apart in
    # what-was-sealed. Computing orphans from the record chain alone leaves
    # an access-log complaint behind forever, which is the same unresolvable
    # alarm this whole mechanism exists to prevent. An anchor is orphaned if
    # EITHER of its tips is missing from the branch we are on.
    chain_hashes = set(_chain_entry_hashes(store))
    access_hashes = set(_access_entry_hashes(store))
    orphans, why = [], {}
    for entry in prior:
        p = entry.get("payload", {})
        if p.get("kind") == "fork_acknowledgement" or not p.get("seq"):
            continue
        missing = []
        ct = p.get("chain_tip")
        if ct and ct != GENESIS and ct not in chain_hashes:
            missing.append("record chain")
        at_ = p.get("access_tip")
        if at_ and at_ != GENESIS and at_ not in access_hashes:
            missing.append("access log")
        if missing:
            orphans.append(p["seq"])
            why[p["seq"]] = " and ".join(missing)
    orphans = sorted(set(orphans))
    tips = store.anchor()
    payload = {
        "v": 1,
        "kind": "fork_acknowledgement",
        "seq": len(prior) + 1,
        "at": _now(),
        "diverged_after_entry": diag["common_ancestor_entry"],
        "orphaned_anchor_seqs": orphans,
        "orphaned_because": why,
        "reason": str(reason)[:500],
        "actor": getattr(store, "actor", "") or "",
        "chain_tip": tips["chain_tip"],
        "access_tip": tips["access_tip"],
        "chain_len": len(_chain_entry_hashes(store)),
        "prev_anchor_hash": _sha(_canonical(prior[-1])) if prior else GENESIS,
        "key_id": _key_id(pub_p.read_bytes()),
    }
    if reviewer:
        # A reviewer's own key, created beside the store the same way the
        # countersign module makes them — same key, same meaning, so a
        # reviewer who signs verdicts on records signs this with the same
        # identity rather than a second one invented here.
        from attest import ensure_reviewer_key
        r_priv, r_pub = ensure_reviewer_key(store.dir, reviewer)
        payload["reviewer"] = str(reviewer)
        payload["reviewer_key_id"] = _key_id(r_pub.read_bytes())
        payload["key_strength"] = "operator + reviewer"
    else:
        payload["key_strength"] = "operator only"

    entry = {"payload": payload, "sig": _b64(key.sign(_canonical(payload)))}
    if reviewer:
        r_key = Ed25519PrivateKey.from_private_bytes(util.read_private(r_priv))
        entry["reviewer_sig"] = _b64(r_key.sign(_canonical(payload)))
    line = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    util.add_line(ledger_p, line, keep=True)
    delivered = []
    for t in (targets or []):
        try:
            delivered.append(t.deliver(line))
        except Exception as e:                               # noqa: BLE001
            delivered.append(f"FAILED: {type(e).__name__}")
    return {"acknowledged": True, "diverged_after_entry": payload["diverged_after_entry"],
            "orphaned_anchor_seqs": orphans, "orphaned_because": why,
            "key_strength": payload["key_strength"], "delivered": delivered,
            "note": "the fork is now on the record, signed and dated. It is "
                    "annotated, not erased: verification will keep showing it, "
                    "and will show your explanation beside it."}


def restore_ledger(store, external: str) -> dict:
    """Rebuild a missing local ledger from the external witness.

    The external copy is the authoritative one by design — it lives where the
    store's writer cannot reach. So when the local ledger is lost (a folder
    moved, a machine replaced, a store restored from backup) the recovery is
    to take the anchors back from the witness, not to start a new lineage and
    abandon the old evidence.

    Three rules keep this recovery rather than laundering. Only anchors this
    store's key signed are imported, so another store's history cannot be
    adopted. Every signature is verified before it is written. And nothing is
    imported over an existing local ledger — a ledger that already has
    entries is a ledger whose disagreement with the witness is a finding, not
    a thing to overwrite.
    """
    pub_p = pathlib.Path(store.dir) / "attest.pub"
    if not pub_p.exists():
        return {"restored": 0,
                "error": "no attest.pub beside the store; nothing can be "
                         "verified, so nothing will be imported"}
    pub = Ed25519PublicKey.from_public_bytes(pub_p.read_bytes())
    my_key = _key_id(pub_p.read_bytes())

    ledger_p = _ledger_path(store)
    existing = _load_ledger(ledger_p)
    if existing:
        return {"restored": 0,
                "error": f"the local ledger already holds {len(existing)} "
                         f"anchor(s). Restoring over it would erase a "
                         f"disagreement rather than surface one — inspect "
                         f"both copies instead."}

    kept, foreign, bad = [], 0, 0
    for line in pathlib.Path(external).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            p = obj.get("payload", {})
        except json.JSONDecodeError:
            bad += 1
            continue
        if p.get("key_id") != my_key:
            foreign += 1
            continue
        try:
            pub.verify(_unb64(obj.get("sig", "")), _canonical(p))
        except Exception:                                    # noqa: BLE001
            bad += 1
            continue
        kept.append((p.get("seq", 0), line))

    kept.sort(key=lambda kv: kv[0])
    if kept:
        for _seq, line in kept:
            util.add_line(ledger_p, line)
    return {"restored": len(kept), "foreign_ignored": foreign,
            "unverifiable_skipped": bad,
            "note": "imported from the external witness, signature-checked and "
                    "ordered by sequence. Verify now: the anchored tips must "
                    "still appear in this chain's history."}


# --------------------------------------------------------------------------
# The capture hook — anchoring that happens because sealing happened
# --------------------------------------------------------------------------

def maybe_auto_anchor(store, record: dict | None = None):
    """Called by the capture path after every store.put(). Opt-in by
    environment, so a pipeline states its anchoring policy where it states
    its keys:

      AISSAY_AUTO_ANCHOR=all     anchor after every seal
      AISSAY_AUTO_ANCHOR=high    anchor only after records carrying a high
                                 finding or the needs-review flag — the runs
                                 someone might later wish had never happened
      unset / anything else      off (the default; anchoring stays manual)

      AISSAY_ANCHOR_DIR          directory target for delivery
      AISSAY_ANCHOR_CMD          shell command target for delivery

    Failures print and return None rather than raise: an anchor is guard
    duty, and guard duty must never take the sealed record down with it.
    The capture succeeded; say the anchor didn't, and move on."""
    mode = os.environ.get("AISSAY_AUTO_ANCHOR", "").strip().lower()
    if mode not in ("all", "high"):
        return None
    if mode == "high" and record is not None:
        findings = (record.get("reconciliation") or {}).get("findings") or []
        worth_it = any(f.get("severity") == "high" for f in findings) \
            or bool(record.get("needs_human_review"))
        if not worth_it:
            return None
    targets = []
    if os.environ.get("AISSAY_ANCHOR_DIR"):
        targets.append(FileTarget(os.environ["AISSAY_ANCHOR_DIR"]))
    if os.environ.get("AISSAY_ANCHOR_CMD"):
        targets.append(CommandTarget(os.environ["AISSAY_ANCHOR_CMD"]))
    try:
        a = anchor_now(store, targets,
                       note=f"auto:{(record or {}).get('run_id', '')}"[:200])
        if a.get("warning"):
            print(f"[anchor] auto-anchored locally but reached no external "
                  f"target — set AISSAY_ANCHOR_DIR or AISSAY_ANCHOR_CMD")
        return a
    except Exception as e:                    # noqa: BLE001 — guard duty
        print(f"[anchor] auto-anchor failed and was skipped: {e}")
        return None


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description="Anchor the evidence chain tip "
                                             "outside the store, and verify.")
    ap.add_argument("--store", default="evidence")
    ap.add_argument("--now", action="store_true", help="mint an anchor")
    ap.add_argument("--target", action="append", default=[],
                    help="directory to deliver the anchor to (repeatable)")
    ap.add_argument("--command", action="append", default=[],
                    help="shell command to pipe the anchor line to (repeatable)")
    ap.add_argument("--note", default="")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--repair", default=None, metavar="REASON",
                    help="restore the ledger from the witness, diagnose, "
                         "acknowledge a fork if that is what happened, and "
                         "re-verify — one command, needs --against")
    ap.add_argument("--reviewer", default="", metavar="NAME",
                    help="countersign the fork acknowledgement with a named "
                         "reviewer's own key, so two people stand behind it")
    ap.add_argument("--acknowledge-fork", default=None, metavar="REASON",
                    help="record, signed, that this chain diverged from its "
                         "own anchors and why (annotates the fork; never "
                         "erases it)")
    ap.add_argument("--restore-from", default=None, metavar="PATH",
                    help="rebuild a missing local ledger from an external "
                         "copy (signature-checked, own-key only, refuses to "
                         "overwrite an existing ledger)")
    ap.add_argument("--against", default=None,
                    help="path to an externally held copy of anchors.jsonl")
    args = ap.parse_args(argv)

    from store import SecureStore
    store = SecureStore(args.store)
    # Explicit flags outrank the environment; the environment outranks
    # nothing. The CLI predates AISSAY_ANCHOR_DIR and only the auto-anchor
    # hook was taught to read it, so `--now` with the environment exported
    # minted locally, warned, and delivered nowhere — six undelivered mints
    # across four sessions before anyone noticed the two paths read different
    # configuration. Two ways to reach the same act must not disagree about
    # where it goes.
    targets = [FileTarget(d) for d in args.target] + \
              [CommandTarget(c) for c in args.command]
    target_source = ("--target/--command flag" if targets else None)
    if not targets:
        env_dir = os.environ.get("AISSAY_ANCHOR_DIR")
        env_cmd = os.environ.get("AISSAY_ANCHOR_CMD")
        if env_dir:
            targets.append(FileTarget(env_dir))
        if env_cmd:
            targets.append(CommandTarget(env_cmd))
        if targets:
            target_source = " and ".join(
                x for x in ("AISSAY_ANCHOR_DIR" if env_dir else None,
                            "AISSAY_ANCHOR_CMD" if env_cmd else None) if x)

    if args.now:
        a = anchor_now(store, targets, note=args.note)
        p = a["payload"]
        # Say where the targets came from. An operator debugging a silent
        # non-delivery at two in the morning should be told by the tool
        # rather than by four confident wrong diagnoses.
        print(f"targets: {target_source or 'none — set AISSAY_ANCHOR_DIR or pass --target'}")
        print(f"anchor seq {p['seq']}  chain_tip {p['chain_tip'][:16]}…  "
              f"len {p['chain_len']}")
        for d in a["delivered"]:
            print(f"  delivered -> {d}")
        for f in a["delivery_failures"]:
            print(f"  DELIVERY FAILED -> {f}")
        if a.get("warning"):
            print(f"  ! {a['warning']}\n  {a['line']}")
    if args.repair:
        if not args.against:
            print("--repair needs --against <path>/anchors.jsonl, the "
                  "external witness to restore from and verify against.")
            sys.exit(2)
        r = repair(store, args.repair, args.against, targets,
                   reviewer=args.reviewer)
        for s in r["steps"]:
            name = s.pop("step")
            print(f"{name:>14}: " + "  ".join(
                f"{k}={v}" for k, v in s.items()
                if k not in ("note", "problems") or not isinstance(v, list)))
        print()
        if r["repaired"]:
            print("REPAIRED — verification is clean.")
            print(r["note"])
        else:
            print("NOT REPAIRED")
            if r.get("error"):
                print(f"  {r['error']}")
            for pr in (r.get("remaining") or []):
                print(f"  - {pr}")
        sys.exit(0 if r["repaired"] else 1)

    if args.acknowledge_fork:
        r = acknowledge_fork(store, args.acknowledge_fork, targets,
                             reviewer=args.reviewer)
        if r.get("error"):
            print(r["error"]); sys.exit(1)
        print(f"fork acknowledged: diverged after entry "
              f"{r['diverged_after_entry']}; anchors "
              f"{r['orphaned_anchor_seqs']} recorded as orphaned")
        for d in r["delivered"]:
            print(f"  delivered -> {d}")
        print(r["note"])
        return

    if args.restore_from:
        r = restore_ledger(store, args.restore_from)
        if r.get("error"):
            print(r["error"])
        else:
            print(f"restored {r['restored']} anchor(s) from the external "
                  f"witness ({r['foreign_ignored']} from other stores ignored, "
                  f"{r['unverifiable_skipped']} unverifiable skipped)")
            print(r["note"])
        return

    if args.verify:
        r = verify_anchors(store, external=args.against)
        # TWO QUESTIONS, TWO ANSWERS, NAMED. This printed `intact: True`
        # for a store whose records would not decrypt, because it checks
        # the anchor ledger against the chain's hashes and never opens a
        # record — while `cli.py verify` opens every record and said
        # COMPROMISED. Same word, two scopes, two tools disagreeing about
        # one store (D84's shape). Both are answered here, each labelled,
        # and the exit code is the worse of the two.
        print(f"anchors: {r['anchors']}   chain entries: "
              f"{r.get('chain_entries', 0)}   "
              f"anchor ledger vs chain: "
              f"{'intact' if r['intact'] else 'NOT intact'}"
              + ("   (no anchors yet — the ledger is empty, so this checks "
                 "nothing)" if not r['anchors'] else ""))
        for pr in r["problems"]:
            print(f"  - {pr}")
        rv = None
        try:
            rv = store.verify()
            print(f"records: {rv['records_verified']} of "
                  f"{rv['entries']} read and hash-checked   "
                  f"{'INTACT' if rv['intact'] else 'COMPROMISED'}")
            for pr in rv["problems"][:12]:
                print(f"  ! {pr[:160]}")
            if len(rv["problems"]) > 12:
                print(f"  … and {len(rv['problems']) - 12} more — "
                      f"python3 cli.py verify lists them all")
        except Exception as e:                           # noqa: BLE001
            print(f"records: could not be checked ({type(e).__name__}) — "
                  f"run python3 cli.py verify")
        for ack in r.get("acknowledged_forks", []):
            print(f"\nACKNOWLEDGED FORK — diverged after entry "
                  f"{ack['diverged_after_entry']}, recorded {ack['at']}"
                  f"{' by ' + ack['actor'] if ack.get('actor') else ''}")
            print(f"  signed by: {ack.get('key_strength', 'operator only')}"
                  + (f" ({ack['reviewer']})" if ack.get("reviewer") else ""))
            print(f"  orphaned anchors: {ack['orphaned']}")
            print(f"  stated reason: {ack['reason']}")
        d = r.get("diagnosis")
        if d:
            print(f"\nDIAGNOSIS: {d['shape'].upper()} at entry "
                  f"{d['common_ancestor_entry']}")
            print(f"  {d['reading']}")
        if not args.now:
            sys.exit(0 if (r["intact"] and (rv is None or rv["intact"]))
                     else 1)
    if not args.now and not args.verify:
        ap.print_help()


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    main()
