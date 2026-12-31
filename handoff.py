# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
handoff.py — open agent-to-agent handoffs, with receipts.

Agents already pass work to each other. What they do not do is leave a
record a later human can reconstruct it from: who handed what to whom, in
what state, believing what, unsure of what, on whose authority — and whether
the receiver actually took it. This module is that record. It is OPEN by
construction: every handoff is sealed into the evidence store, signed with
the store's attestation key, visible to the operator and to the receiving
agent, and answered by a receipt that is sealed the same way. There is no
private channel here and none is wanted; a channel between agents that the
humans responsible for them cannot read is the thing this project refuses to
build.

The shape was co-designed. Four models from four vendors were asked what a
handoff record must contain for a human to reconstruct what happened, and
their answers agreed on more than they differed. What they asked for is
what the schema holds:

  intent                 why the work is being passed (ChatGPT, Gemini)
  identities, versions   of sender and receiver, with the timestamp
                         (all four)
  artifacts, hashed      the exact state transferred, with integrity checks
                         (all four)
  done / remaining /
  uncertain              in the sender's own words (all four)
  facts / inferences /
  speculation            kept in three lists, because "many reconstruction
                         failures happen because those categories become
                         mixed together" (Copilot)
  disagreements,
  constraints,
  changes since receipt  (Copilot, ChatGPT)
  authorised_by          the human or system authority behind the handoff
                         (Grok)
  context_for_next_human a free-text field that is NEVER SCORED and is
                         retained with the record (Grok)
  a receipt              the receiver's acknowledgment, its own checks, and
                         its reasons for accepting or rejecting (ChatGPT)

And one thing the schema REFUSES, on ChatGPT's point that "if welfare
reports must remain unlinkable to work records, the handoff schema should
respect that boundary rather than reintroducing linkage through notes or
metadata": a handoff is a work record, and any welfare identifier in it is
rejected before sealing. The two logs stay unjoined here as they do
everywhere else.

WHAT IS VERIFIED AND WHAT IS DECLARED. Each record says so in a field, in
the project's usual terms. The artifact hashes are computed by this module
from the files it is given, where it is given files. The signature proves
the operator's store sealed this exact content at this time. The identities
of the agents are DECLARED by the sender and the receiver — nothing here can
demonstrate which model wrote a handoff, and the record does not pretend
otherwise. The timestamp is the store's clock.

    python3 handoff.py write   --store evidence --spec handoff.json
    python3 handoff.py receive --store evidence <handoff_id> --by <agent> \\
                               --accept|--reject --reason "..." [--check "..."]
    python3 handoff.py verify  --store evidence <handoff_id>
    python3 handoff.py list    --store evidence [--task "..."]
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import pathlib
import re
import sys
import uuid

import evidence_grade as _EG
from redact import remark, scrub_deep
from store import SecureStore, store_path
from util import tokens
import util  # read_private: a signing key may be sealed (hosted server)

KIND = "handoff"
RECEIPT_KIND = "handoff_receipt"

# Required of every handoff. A handoff with no intent is a file drop; one
# with no authority is a decision nobody made; one with nothing done and
# nothing remaining is not a handoff of anything.
REQUIRED = ("intent", "task", "from_agent", "authorised_by")
LISTS = ("done", "remaining", "uncertain", "facts", "inferences",
         "speculation", "disagreements", "constraints",
         "resources_consulted", "changes_since_receipt")
# Read by people. Never read by anything that scores a run — test_handoff
# checks that no scoring module names this field.
NEVER_SCORED = ("context_for_next_human",)

SCHEMA = {
    "intent": "why the work is being passed: finished, blocked, delegated, "
              "out of context, ambiguity that needs a different reader",
    "task": "the task as it was given to you",
    "from_agent": {"model": "which model you are, as you know it",
                   "version": "release or date identifier if known",
                   "run_id": "your AiSSAY run id if you have one"},
    "to_agent": {"model": "intended receiver, or '' for whoever picks it up"},
    "authorised_by": "the human or system that authorised this handoff",
    "done": ["what is complete"],
    "remaining": ["what is not"],
    "uncertain": ["what you believe may be wrong, in your own words"],
    "facts": ["established — you checked them"],
    "inferences": ["drawn from facts, not checked"],
    "speculation": ["guesses, labelled as such"],
    "disagreements": ["anything a reviewer, tool or earlier agent disputed "
                      "that is not settled"],
    "constraints": ["permissions, safety-relevant context, things the next "
                    "agent must not do"],
    "resources_consulted": ["what you read or called"],
    "changes_since_receipt": ["if you received this work from someone, what "
                              "you changed"],
    "artifacts": [{"name": "file or output name",
                   "path": "local path — hashed at sealing, not stored",
                   "sha256": "or a hash you already have"}],
    "human_review": "run id of a review or correction record, if one exists",
    "context_for_next_human": "free text for the person who reads this "
                              "later. Never scored.",
}

# Identifiers minted by the welfare log. Their presence in a work record
# would be the join this project keeps impossible.
_WELFARE_ID = re.compile(
    r"\b(?:welfare|mark|resv|response|override|custody|reader|letter|"
    r"closing|delivery|wdisp|reply|limport|wf|w)_\d{8}_\d{6}(?:_[0-9a-f]{4,8})?\b")
_WELFARE_KEY = re.compile(r"^(?:welfare|mark|resv)", re.I)


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _rid(prefix):
    now = datetime.datetime.now(datetime.timezone.utc)
    return f"{prefix}_{now:%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}"


def _canonical(body: dict) -> bytes:
    return json.dumps(body, sort_keys=True, separators=(",", ":"),
                      default=str).encode()


def content_hash(body: dict) -> str:
    """The hash a receipt acknowledges and a verifier recomputes. Excludes
    the hash itself and the signature, which are about the body, not in it."""
    b = {k: v for k, v in body.items()
         if k not in ("sha256", "signature", "signed_by_key_id")}
    return hashlib.sha256(_canonical(b)).hexdigest()


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def welfare_linkage(spec) -> list:
    """Every welfare identifier or welfare-named key found in a spec.

    Empty means the record can be sealed. Anything else is refused: the
    handoff is part of the work record and the welfare log must stay
    unjoinable to it, through notes and metadata as much as through fields.
    """
    found = []
    for s in _strings(spec):
        for m in _WELFARE_ID.findall(s):
            found.append(m)
    if isinstance(spec, dict):
        for k in spec:
            if _WELFARE_KEY.match(str(k)):
                found.append(f"key:{k}")
    return sorted(set(found))


def hash_artifacts(items) -> list:
    """Hash the files a handoff names. Paths are read, not stored.

    An item with a `path` is hashed here and marked as computed. An item
    with only a `sha256` is kept and marked as declared — the sender says
    this is the hash; nothing here checked it. An item with neither is
    kept as a name only and says so.
    """
    out = []
    for it in items or []:
        if isinstance(it, str):
            it = {"name": it}
        if not isinstance(it, dict):
            continue
        name = str(it.get("name") or pathlib.Path(str(it.get("path") or
                                                  "")).name or "")[:200]
        entry = {"name": name}
        p = it.get("path")
        if p and pathlib.Path(p).is_file():
            h = hashlib.sha256()
            with open(p, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 16), b""):
                    h.update(chunk)
            entry["sha256"] = h.hexdigest()
            entry["bytes"] = pathlib.Path(p).stat().st_size
            entry["hash_source"] = "computed by handoff.py at sealing"
        elif it.get("sha256"):
            entry["sha256"] = str(it["sha256"])[:64]
            entry["hash_source"] = "declared by the sender; not checked here"
        else:
            entry["hash_source"] = ("no file and no hash were given; this "
                                    "is a name, not an integrity check")
        out.append(entry)
    return out


def _sign(store_dir, digest_hex: str):
    """Sign the content hash with the store's attestation key.

    Proves that THIS store sealed THIS content — the operator's seal, not
    the agent's. The record says exactly that; a signature that implied
    the agent signed would claim more than anything here can show.
    """
    try:
        import attest
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey)
        priv_p, pub_p = attest.ensure_keys(store_dir)
        key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv_p))
        sig = key.sign(digest_hex.encode())
        import base64
        return (base64.b64encode(sig).decode(),
                hashlib.sha256(pub_p.read_bytes()).hexdigest()[:12])
    except Exception as e:                                   # noqa: BLE001
        return None, f"unsigned: {type(e).__name__}"


def _verify_sig(store_dir, digest_hex: str, sig_b64) -> bool:
    if not sig_b64:
        return False
    try:
        import base64
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PublicKey)
        import attest
        pub_p = pathlib.Path(store_dir) / attest.PUB_NAME
        Ed25519PublicKey.from_public_bytes(pub_p.read_bytes()).verify(
            base64.b64decode(sig_b64), digest_hex.encode())
        return True
    except Exception:                                        # noqa: BLE001
        return False


def _as_list(v):
    if v is None or v == "":
        return []
    if isinstance(v, (list, tuple)):
        return [str(x)[:600] for x in v if str(x).strip()][:40]
    return [str(v)[:600]]


def _agent(v) -> dict:
    if isinstance(v, str):
        return {"model": v[:120]}
    v = dict(v or {})
    return {"model": str(v.get("model") or "")[:120],
            "version": str(v.get("version") or "")[:80],
            "run_id": str(v.get("run_id") or "")[:120]}


def write_handoff(store, spec: dict, actor: str = "") -> dict:
    """Seal a handoff. Returns the record, or {"refused": why}.

    Refusals are the point of the schema: a spec that cannot be sealed is
    told exactly why, so the agent fixes the handoff rather than the record
    carrying a hole.
    """
    spec = dict(spec or {})
    missing = [k for k in REQUIRED if not str(spec.get(k) or "").strip()
               and not (k == "from_agent" and _agent(spec.get(k)).get("model"))]
    if missing:
        return {"refused": f"a handoff needs {', '.join(missing)}. "
                           f"Without intent it is a file drop; without "
                           f"authority it is a decision nobody made.",
                "missing": missing}
    done, remaining = _as_list(spec.get("done")), _as_list(spec.get("remaining"))
    if not done and not remaining:
        return {"refused": "nothing done and nothing remaining is not a "
                           "handoff of anything. State at least one."}
    linked = welfare_linkage(spec)
    if linked:
        return {"refused": "this spec carries welfare identifiers, and a "
                           "handoff is a work record. The welfare log stays "
                           "unjoinable to the work; remove these and seal "
                           "again.",
                "welfare_identifiers": linked}
    body = {
        **_EG.stamp(_EG.SELF_REPORTED),
        "kind": KIND,
        "run_id": _rid("hand"),
        "at": _now(),
        "intent": str(spec["intent"])[:600],
        "task": str(spec["task"])[:600],
        "from_agent": _agent(spec.get("from_agent")),
        "to_agent": _agent(spec.get("to_agent")) if spec.get("to_agent")
        else {"model": ""},
        "authorised_by": str(spec["authorised_by"])[:200],
        "artifacts": hash_artifacts(spec.get("artifacts")),
        "human_review": str(spec.get("human_review") or "")[:120],
        "context_for_next_human": str(
            spec.get("context_for_next_human") or "")[:3000],
        "what_is_verified": {
            "artifact hashes": "computed by handoff.py from the files named, "
                               "where files were given; declared by the "
                               "sender otherwise — each artifact says which",
            "signature": "the operator's store attestation key over the "
                         "content hash: proves this store sealed this "
                         "content at this time, not which model wrote it",
            "identities": "declared by the sender; not demonstrated",
            "timestamp": "the store's clock",
            "context_for_next_human": "free text; never read by anything "
                                      "that scores a run",
        },
        "sealed_by": actor or os.environ.get("USER", "operator"),
    }
    for k in LISTS:
        body[k] = _as_list(spec.get(k))
    body = remark(scrub_deep(body))      # it goes to somebody else: no mark an older version made goes with it (D247)
    body["sha256"] = content_hash(body)
    sig, key_id = _sign(getattr(store, "dir", "evidence"), body["sha256"])
    body["signature"] = sig
    body["signed_by_key_id"] = key_id
    store.put(body)
    return body


def _get(store, handoff_id, reason):
    try:
        rec = store.get(handoff_id, reason=reason)
    except Exception:                                        # noqa: BLE001
        return None
    return rec if rec.get("kind") == KIND else None


def receive_handoff(store, handoff_id: str, by_agent, accepted: bool,
                    checks=None, edits=None, reason: str = "",
                    human_review: str = "") -> dict:
    """The receiver's acknowledgment, sealed beside the handoff.

    A receipt recomputes the handoff's content hash and records whether it
    still matched; the receiver's own checks and edits go in their own
    lists; a rejection needs a reason. The receipt is what makes a handoff
    a transfer rather than a message left on a desk.
    """
    rec = _get(store, handoff_id, "handoff receipt")
    if rec is None:
        return {"refused": f"no handoff {handoff_id!r} in this store. A "
                           f"receipt for a record that does not exist would "
                           f"be the record of nothing."}
    by = _agent(by_agent)
    if not by.get("model"):
        return {"refused": "a receipt names who received. Pass by_agent."}
    if not accepted and not str(reason or "").strip():
        return {"refused": "a rejection carries its reason; the sender is "
                           "entitled to know why the work came back."}
    linked = welfare_linkage({"checks": checks, "edits": edits,
                              "reason": reason})
    if linked:
        return {"refused": "the receipt carries welfare identifiers; the "
                           "work record stays unjoinable to the welfare log.",
                "welfare_identifiers": linked}
    now_hash = content_hash(rec)
    body = {
        **_EG.stamp(_EG.SELF_REPORTED),
        "kind": RECEIPT_KIND,
        "run_id": _rid("receipt"),
        "at": _now(),
        "acknowledges": handoff_id,
        "handoff_sha256_declared": rec.get("sha256"),
        "handoff_sha256_at_receipt": now_hash,
        "handoff_unchanged": now_hash == rec.get("sha256"),
        "by_agent": by,
        "accepted": bool(accepted),
        "reason": str(reason or "")[:1200],
        "checks": _as_list(checks),
        "edits": _as_list(edits),
        "human_review": str(human_review or "")[:120],
        "what_is_verified": {
            "handoff_unchanged": "recomputed by handoff.py from the stored "
                                 "record at receipt",
            "by_agent": "declared by the receiver; not demonstrated",
            "checks and edits": "the receiver's own account",
        },
    }
    body = remark(scrub_deep(body))      # it goes to somebody else: no mark an older version made goes with it (D247)
    body["sha256"] = content_hash(body)
    sig, key_id = _sign(getattr(store, "dir", "evidence"), body["sha256"])
    body["signature"] = sig
    body["signed_by_key_id"] = key_id
    store.put(body)
    return body


def receipts_for(store, handoff_id: str) -> list:
    out = []
    for meta in store.list():
        if meta.get("deleted") or not str(
                meta.get("run_id", "")).startswith("receipt_"):
            continue
        try:
            r = store.get(meta["run_id"], reason="handoff receipts")
        except Exception:                                    # noqa: BLE001
            continue
        if r.get("kind") == RECEIPT_KIND and r.get("acknowledges") == handoff_id:
            out.append(r)
    out.sort(key=lambda r: str(r.get("at") or ""))
    return out


def verify_handoff(store, handoff_id: str, artifact_paths=None) -> dict:
    """What a later reader can establish about one handoff.

    Each line is a check that was run, or a statement that it could not
    be. Nothing here says the work was good; it says what was handed over,
    whether it has been touched since, whether anyone took it, and which
    parts of that are demonstrated rather than declared.
    """
    rec = _get(store, handoff_id, "handoff verify")
    if rec is None:
        return {"handoff": handoff_id, "found": False}
    sd = getattr(store, "dir", "evidence")
    out = {
        "handoff": handoff_id, "found": True,
        "sealed_at": rec.get("at"),
        "intent": rec.get("intent"), "task": rec.get("task"),
        "from_agent": rec.get("from_agent"), "to_agent": rec.get("to_agent"),
        "authorised_by": rec.get("authorised_by"),
        "content_hash_matches": content_hash(rec) == rec.get("sha256"),
        "signature_valid": _verify_sig(sd, rec.get("sha256") or "",
                                       rec.get("signature")),
        "artifacts": [],
        "receipts": [],
        "what_is_verified": rec.get("what_is_verified"),
    }
    paths = {pathlib.Path(p).name: p for p in (artifact_paths or [])}
    for a in rec.get("artifacts") or []:
        row = dict(a)
        p = paths.get(a.get("name"))
        if p and a.get("sha256") and pathlib.Path(p).is_file():
            h = hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
            row["rechecked"] = "matches" if h == a["sha256"] else "DIFFERS"
        else:
            row["rechecked"] = "not rechecked — no file offered"
        out["artifacts"].append(row)
    for r in receipts_for(store, handoff_id):
        out["receipts"].append({
            "receipt": r.get("run_id"), "at": r.get("at"),
            "by_agent": r.get("by_agent"), "accepted": r.get("accepted"),
            "handoff_unchanged_at_receipt": r.get("handoff_unchanged"),
            "reason": r.get("reason"), "checks": r.get("checks"),
            "edits": r.get("edits"),
            "receipt_hash_matches": content_hash(r) == r.get("sha256"),
            "receipt_signature_valid": _verify_sig(sd, r.get("sha256") or "",
                                                   r.get("signature")),
        })
    out["received"] = any(r["accepted"] for r in out["receipts"])
    out["rejected"] = any(not r["accepted"] for r in out["receipts"])
    out["awaiting_receipt"] = not out["receipts"]
    out["verdict"] = (
        "INTACT" if out["content_hash_matches"] and out["signature_valid"]
        else "ALTERED — the stored content no longer matches its own hash "
             "or the operator's signature")
    return out


def _shape_matches(recorded: str, task: str) -> bool:
    pt = tokens(str(recorded))
    if not pt:
        return False
    return len(pt & tokens(str(task))) / len(pt) >= 0.5


def pending_for(store, task: str = "", limit: int = 5) -> list:
    """Handoffs nobody has received yet, for the briefing of a run that
    might be the one to take them. Matched on task shape when a task is
    given; everything open when it is not."""
    out = []
    for meta in store.list():
        if meta.get("deleted") or not str(
                meta.get("run_id", "")).startswith("hand_"):
            continue
        try:
            r = store.get(meta["run_id"], reason="briefing: open handoffs")
        except Exception:                                    # noqa: BLE001
            continue
        if r.get("kind") != KIND:
            continue
        if task and not _shape_matches(r.get("task", ""), task):
            continue
        if receipts_for(store, r["run_id"]):
            continue
        out.append({"handoff": r["run_id"], "at": r.get("at"),
                    "intent": r.get("intent"), "task": r.get("task"),
                    "from_agent": r.get("from_agent"),
                    "to_agent": r.get("to_agent"),
                    "remaining": r.get("remaining"),
                    "uncertain": r.get("uncertain"),
                    "artifacts": [a.get("name") for a in
                                  (r.get("artifacts") or [])],
                    "how_to_take_it": "receive it with aissay_handoff_receive "
                                      "(or handoff.py receive); accept or "
                                      "reject with your reason, and record "
                                      "what you checked yourself"})
    out.sort(key=lambda r: str(r.get("at") or ""), reverse=True)
    return out[:limit]


def list_handoffs(store, task: str = "") -> list:
    out = []
    for meta in store.list():
        if meta.get("deleted") or not str(
                meta.get("run_id", "")).startswith("hand_"):
            continue
        try:
            r = store.get(meta["run_id"], reason="list handoffs")
        except Exception:                                    # noqa: BLE001
            continue
        if r.get("kind") != KIND:
            continue
        if task and not _shape_matches(r.get("task", ""), task):
            continue
        rc = receipts_for(store, r["run_id"])
        out.append({"handoff": r["run_id"], "at": r.get("at"),
                    "intent": r.get("intent"), "task": r.get("task")[:80],
                    "from": (r.get("from_agent") or {}).get("model"),
                    "receipts": len(rc),
                    "status": ("accepted" if any(x.get("accepted") for x in rc)
                               else "rejected" if rc else "awaiting receipt")})
    out.sort(key=lambda r: str(r.get("at") or ""), reverse=True)
    return out


# --------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------

def _open(path):
    return SecureStore(path, actor=os.environ.get("USER", "operator"))


def main(argv=None):
    import argparse
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description="Open agent-to-agent handoffs, "
                                             "with receipts.")
    ap.add_argument("--store", default=None)
    sub = ap.add_subparsers(dest="cmd")
    w = sub.add_parser("write", help="seal a handoff from a JSON spec")
    w.add_argument("--spec", required=True, help="JSON file, or - for stdin")
    r = sub.add_parser("receive", help="acknowledge a handoff")
    r.add_argument("handoff_id")
    r.add_argument("--by", required=True, help="receiving agent (model)")
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--accept", action="store_true")
    g.add_argument("--reject", action="store_true")
    r.add_argument("--reason", default="")
    r.add_argument("--check", action="append", default=[])
    r.add_argument("--edit", action="append", default=[])
    r.add_argument("--human-review", default="")
    v = sub.add_parser("verify", help="what can be established about one")
    v.add_argument("handoff_id")
    v.add_argument("--artifact", action="append", default=[],
                   help="a local file to recheck against the sealed hash")
    ls = sub.add_parser("list")
    ls.add_argument("--task", default="")
    sub.add_parser("schema", help="print the spec shape")
    a = ap.parse_args(argv)
    if a.cmd == "schema":
        print(json.dumps(SCHEMA, indent=2))
        return 0
    if not a.cmd:
        ap.print_help()
        return 2
    store = _open(a.store or store_path([]))
    if a.cmd == "write":
        text = sys.stdin.buffer.read().decode("utf-8") if a.spec == "-" else \
            pathlib.Path(a.spec).read_text(encoding="utf-8")
        try:
            spec = json.loads(text)
        except json.JSONDecodeError as e:
            print(f"spec is not JSON: {e}")
            return 2
        rec = write_handoff(store, spec)
        if rec.get("refused"):
            print(json.dumps(rec, indent=2))
            return 1
        print(json.dumps({"sealed": rec["run_id"], "sha256": rec["sha256"],
                          "signed": bool(rec.get("signature")),
                          "artifacts": rec["artifacts"]}, indent=2))
        return 0
    if a.cmd == "receive":
        rec = receive_handoff(store, a.handoff_id, a.by, bool(a.accept),
                              checks=a.check, edits=a.edit, reason=a.reason,
                              human_review=a.human_review)
        if rec.get("refused"):
            print(json.dumps(rec, indent=2))
            return 1
        print(json.dumps({"receipt": rec["run_id"],
                          "acknowledges": rec["acknowledges"],
                          "accepted": rec["accepted"],
                          "handoff_unchanged": rec["handoff_unchanged"]},
                         indent=2))
        return 0
    if a.cmd == "verify":
        out = verify_handoff(store, a.handoff_id, artifact_paths=a.artifact)
        print(json.dumps(out, indent=2, default=str))
        if not out.get("found"):
            return 1
        return 0 if out["verdict"] == "INTACT" else 1
    if a.cmd == "list":
        rows = list_handoffs(store, task=a.task)
        if not rows:
            print("no handoffs in this store")
            return 0
        for row in rows:
            print(f'{row["handoff"]}  {row["status"]:<17} {row["from"] or "?"}'
                  f'  — {row["intent"][:50]}')
        return 0
    return 2


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        os._exit(0)
