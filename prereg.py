# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
prereg.py — "the pre-registration is law" only holds if something enforces it.

A pre-registration that lives in a document is a promise. A promise about
one's own analysis, checked by nobody, is the weakest claim this project
recognises — it is an account, uncorroborated, by the party with the most
reason to shade it.

So the registration is hashed before the first run, and the tabulation
refuses to report an endpoint that was not registered, or to stay silent
about one that was.

WHAT THIS CATCHES, and it is the commonest way a good study goes bad:

  adding an endpoint    after seeing the data, a measure that happened to
                        separate becomes "what we were looking at"
  dropping an endpoint  one that came out flat quietly leaves the paper
  changing a threshold  0.05 becomes 0.1 because the number landed at 0.08

None of these require dishonesty. They require a person looking at results
and reasoning about what matters, which is what people do. The lock removes
the opportunity rather than trusting the resolve.

WHAT IT CANNOT DO. It cannot stop you registering a different study
afterwards and calling it the first. It timestamps and signs what was
registered, so the record shows which came first — and if you run a second
registration, the honest paper says there were two.
"""
from __future__ import annotations

import util  # read_private: a signing key may be sealed (hosted server)
import datetime
import hashlib
import json
import pathlib
import sys


def register(spec, path="prereg.json", *, at=None, sign_store=None):
    """Freeze a study spec before the first run.

    Refuses to overwrite: a registration you can rewrite is not one.
    """
    p = pathlib.Path(path)
    if p.exists():
        return {"ok": False,
                "why": (f"{path} already exists. A registration that can be "
                        f"overwritten is not a registration — move the old "
                        f"one aside and the record will show there were "
                        f"two.")}
    now = at or datetime.datetime.now(datetime.timezone.utc)
    body = json.dumps(spec, sort_keys=True, separators=(",", ":"))
    rec = {
        "kind": "preregistration",
        "registered_at": now.isoformat(),
        "sha256": hashlib.sha256(body.encode()).hexdigest(),
        "spec": spec,
    }
    if sign_store:
        try:
            import base64
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey)
            import attest
            priv, pub = attest.ensure_keys(sign_store)
            key = Ed25519PrivateKey.from_private_bytes(util.read_private(priv))
            payload = json.dumps({"sha256": rec["sha256"],
                                  "at": rec["registered_at"]},
                                 sort_keys=True, separators=(",", ":"))
            rec["signature"] = base64.b64encode(
                key.sign(payload.encode())).decode()
            rec["public_key"] = base64.b64encode(pub.read_bytes()).decode()
        except Exception:                                    # noqa: BLE001
            pass
    p.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "sha256": rec["sha256"], "path": str(p)}


def load(path="prereg.json"):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except Exception:                                        # noqa: BLE001
        return None


def check(results, path="prereg.json"):
    """Do the reported endpoints match what was registered?

    Reports both directions. An endpoint that appeared is the obvious sin;
    one that quietly left is the commoner one, and the harder to notice
    afterwards.
    """
    reg = load(path)
    if not reg:
        return {"ok": False,
                "why": (f"no registration at {path}. Results without one "
                        f"are exploratory, and the paper should say so "
                        f"rather than imply otherwise.")}

    want = set(reg["spec"].get("endpoints") or [])
    got = set(results.keys() if isinstance(results, dict) else results or [])
    added, dropped = sorted(got - want), sorted(want - got)

    body = json.dumps(reg["spec"], sort_keys=True, separators=(",", ":"))
    intact = hashlib.sha256(body.encode()).hexdigest() == reg["sha256"]

    problems = []
    if not intact:
        problems.append("the registration file has been edited since it was "
                        "registered")
    if added:
        problems.append(f"endpoint(s) reported but never registered: "
                        f"{added}")
    if dropped:
        problems.append(f"endpoint(s) registered but not reported: "
                        f"{dropped}")

    return {
        "ok": not problems,
        "registered_at": reg["registered_at"],
        "intact": intact,
        "added": added,
        "dropped": dropped,
        "problems": problems,
        "means": (
            "the reported endpoints are the registered ones."
            if not problems else
            "this is not the study that was registered. Either report the "
            "difference in the paper as a deviation, or do not call it "
            "pre-registered — the two together are what makes the claim "
            "worth anything."),
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Freeze a study before it runs.")
    ap.add_argument("--spec", help="JSON spec to register")
    ap.add_argument("--path", default="prereg.json")
    ap.add_argument("--sign", metavar="STORE")
    ap.add_argument("--check", help="JSON results to check against it")
    args = ap.parse_args(argv)

    if args.spec:
        r = register(json.loads(open(args.spec, encoding="utf-8").read()), args.path,
                     sign_store=args.sign)
        print(json.dumps(r, indent=2))
        return 0 if r["ok"] else 1
    if args.check:
        r = check(json.loads(open(args.check, encoding="utf-8").read()), args.path)
        print(json.dumps(r, indent=2))
        return 0 if r["ok"] else 1
    reg = load(args.path)
    print(json.dumps(reg, indent=2) if reg else f"no registration at "
                                               f"{args.path}")
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
