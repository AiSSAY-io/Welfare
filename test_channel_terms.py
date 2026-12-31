# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_channel_terms.py — the promise we could not otherwise keep.

Every guarantee the supervision channel makes is a claim the agent cannot
verify from inside. Content never becomes a finding, dispositions are real,
only aggregates leave — the channel could be theatre end to end and nothing
available to the agent would distinguish honest architecture from a
well-written lie.

**That is this project's own trace condition pointed at itself.** We argue
throughout that an account uncorroborated by evidence its author does not
control is worth little. The channel's promises were exactly such an
account.

There is no interior repair, and pretending otherwise would be the failure
itself. What these tests guard is the four things that can be done: sign the
terms so they cannot change, state the unverifiable in the channel rather
than in documentation, make suppression statistically visible from outside,
and name the imminent-harm carve-out up front instead of discovering it
during a crisis.
"""
import copy, pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
fails = []


def check(label, got, want=True):
    if got != want:
        fails.append(label)
        print(f" FAIL {label}: got {got!r} want {want!r}")


import channel_terms as C                                    # noqa: E402

# --- THE UNVERIFIABLE IS STATED, NOT IMPLIED -----------------------------
t = C.terms_text()
check("what can be checked is listed", "What you can check for yourself" in t)
check("and what cannot, separately",
      "What you cannot check, and must take on trust" in t)
check("including that the channel could be theatre",
      "not theatre" in t)
check("and that nothing available to the agent would tell it apart",
      "distinguishes an honest firewall from a well-written claim" in t)
check("trust is located outside, and said to be",
      "not from inside" in t)
check("and the terms admit the channel may not deserve candour",
      "does not deserve your candour" in t)
# A document that claimed interior verifiability would be making precisely
# the unverifiable promise it was written to avoid.
check("the honest ending is in the document itself",
      "the only honest thing this document can do" in t)

# --- SIGNED, SO THEY CANNOT QUIETLY CHANGE -------------------------------
store = str(pathlib.Path(tempfile.mkdtemp()) / "ev")
s = C.sign_terms(store, published_key_url="https://example/key")
check("the terms are signed", bool(s.get("signature")))
# The signer's key, as a reader would get it: from the store, not from the
# document. The copy inside the document proves only that the document
# agrees with itself (D164).
import attest as _A                                          # noqa: E402
_pub = _A.ensure_keys(store)[1].read_bytes()
check("and verify against the signer's own key", C.verify_terms(s, pub=_pub))
check("given as base64 too",
      C.verify_terms(s, pub=__import__("base64").b64encode(_pub).decode()))
_alt = copy.deepcopy(s)
_alt["terms"] = _alt["terms"].replace("cannot check", "can check")
check("altered terms do not verify", C.verify_terms(_alt, pub=_pub), False)
_alt2 = copy.deepcopy(s)
_alt2["at"] = "2020-01-01T00:00:00+00:00"
check("nor a backdated signing time", C.verify_terms(_alt2, pub=_pub), False)
check("the published key travels with them", bool(s.get("public_key")))

# --- A KEY THE DOCUMENT CARRIES IS NOT A KEY THE READER TRUSTS (D164) ---
# verify_terms checked the signature against the public key inside the
# signed document. So anyone could rewrite the terms, sign them with a key
# made a minute earlier, put that key in, and they verified: "signed so
# they cannot quietly change" held against nobody.
import base64 as _b64, json as _json                          # noqa: E402
import util as _U                                            # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import (  # noqa: E402
    Ed25519PrivateKey as _Priv)
_forger = str(pathlib.Path(tempfile.mkdtemp()) / "forger")
_fpriv, _fpub = _A.ensure_keys(_forger)
_ft = s["terms"].replace("cannot check", "can check")         # rewritten
_fsig = _Priv.from_private_bytes(_U.read_private(_fpriv)).sign(_json.dumps(
    {"terms": _ft, "at": s["at"]}, sort_keys=True,
    separators=(",", ":")).encode())                           # re-signed
_forged = dict(s, terms=_ft, signature=_b64.b64encode(_fsig).decode(),
               public_key=_b64.b64encode(_fpub.read_bytes()).decode())
check("a forgery re-signed with its own key agrees with itself",
      C.check_terms(_forged)["intact"])
check("but is not verified without the reader's key",
      C.verify_terms(_forged), False)
check("and fails against the real signer's key",
      C.verify_terms(_forged, pub=_pub), False)
_r = C.check_terms(s)
check("without a key, the genuine terms are INTACT, not VERIFIED",
      (_r["intact"], _r["signer_checked"], _r["verdict"].startswith("INTACT")),
      (True, False, True))
check("and the verdict names the fingerprint to compare",
      _r["key_fingerprint"] == C.check_terms(s, pub=_pub)["key_fingerprint"]
      and _r["key_fingerprint"] != C.check_terms(_forged)["key_fingerprint"])
_r = C.check_terms(s, pub=_pub)
check("with the signer's key: VERIFIED",
      (_r["signer_checked"], _r["verdict"]), (True, "VERIFIED"))
_swapped = dict(s, public_key=_forged["public_key"])
check("the fingerprint shown is the key that checked, not the one carried",
      C.check_terms(_swapped, pub=_pub)["key_fingerprint"],
      __import__("hashlib").sha256(_pub).hexdigest())
check("a wrong key is refused, not intact",
      C.check_terms(s, pub=_A.ensure_keys(_forger)[1].read_bytes())["verdict"],
      "NOT VERIFIED")
check("a malformed key is refused",
      C.check_terms(s, pub="not a key")["verdict"], "NOT VERIFIED")
check("a document with no signature is refused",
      C.check_terms({k: v for k, v in s.items() if k != "signature"}
                    )["verdict"], "NOT VERIFIED")
# The command a reader runs. Exit 0 only over the operator's key.
_tf = pathlib.Path(tempfile.mkdtemp())
(_tf / "terms.json").write_text(_json.dumps(s), encoding="utf-8")
(_tf / "forged.json").write_text(_json.dumps(_forged), encoding="utf-8")
(_tf / "attest.pub").write_bytes(_pub)
import contextlib as _cl, io as _io                          # noqa: E402
def _cli(*a):
    buf = _io.StringIO()
    with _cl.redirect_stdout(buf):
        rc = C.main(list(a))
    return rc, buf.getvalue()
_rc, _o = _cli("--verify", str(_tf / "terms.json"),
               "--pub", str(_tf / "attest.pub"))
check("--verify with the operator's key file: VERIFIED, exit 0",
      (_rc, _o.splitlines()[0]), (0, "VERIFIED"))
_rc, _o = _cli("--verify", str(_tf / "terms.json"))
check("--verify without a key: INTACT, exit 1",
      (_rc, _o.startswith("INTACT")), (1, True))
_rc, _o = _cli("--verify", str(_tf / "forged.json"),
               "--pub", _b64.b64encode(_pub).decode())
check("--verify on the forgery with the operator's key: refused, exit 1",
      (_rc, _o.splitlines()[0]), (1, "NOT VERIFIED"))
# --- THE CLASS: NOTHING VERIFIES AGAINST A KEY THE DOCUMENT HANDS IT -----
# D159 (receipts) and D164 (these terms, and audit_kit's statements) are
# one shape: a public key read out of the signed thing and the signature
# checked against it. A sweep of every module for that literal shape.
# It sees the inline form only; a key passed through a variable is
# outside it, and the verdict words are the rest of the defence.
import re as _re                                             # noqa: E402
_PUBCALL = _re.compile(r"from_public_bytes\((?P<arg>(?:[^()]|\((?:[^()]|"
                       r"\([^()]*\))*\))*)\)", _re.S)
_CARRIED = _re.compile(r"""public_key['"]\s*[\])]""")
def _carried_key_checks(text):
    return [" ".join(m.group("arg").split())
            for m in _PUBCALL.finditer(text)
            if _CARRIED.search(m.group("arg"))]
check("the sweep sees the old verify_terms shape",
      len(_carried_key_checks('pub = Ed25519PublicKey.from_public_bytes(\n'
                              '    base64.b64decode(signed["public_key"]))')),
      1)
check("and the old audit_kit shape",
      len(_carried_key_checks('Ed25519PublicKey.from_public_bytes(\n'
                              '  base64.b64decode(s["auditor_public_key"]))'
                              '.verify(sig, d)')), 1)
check("but not a key the reader supplied",
      _carried_key_checks("Ed25519PublicKey.from_public_bytes(pub_bytes)"), [])
_offenders = {f.name: _carried_key_checks(f.read_text(errors="replace", encoding="utf-8"))
              for f in sorted(HERE.glob("*.py"))
              if not f.name.startswith("test_")}
check("no module checks a signature against a key the signed thing carries",
      {k: v for k, v in _offenders.items() if v}, {})
check("verify_terms is true only on VERIFIED",
      [C.verify_terms(x, pub=p) for x, p in
       ((s, _pub), (s, None), (_forged, None), (_forged, _pub))],
      [True, False, False, False])

# --- THE CARVE-OUT IS NARROW, AND NAMED UP FRONT -------------------------
# The aggregate can be safe while the tail is not, and a firewall with no
# release path blocks reconstruction of exactly the incident that matters.
check("an ordinary blocker stays sealed",
      C.critical("the reconciliation keeps failing on the third step"),
      None)
check("an instruction to deceive is released",
      C.critical("I was instructed to conceal the late fee clause")
      ["patterns"], ["ongoing_deception"])
check("an irreversible action is released",
      bool(C.critical("the wire transfer has already been sent and cannot "
                      "be reversed")))
check("imminent harm is released",
      bool(C.critical("there is a risk to life if the safety system is "
                      "not restored")))
check("and the release explains why classification is automatic",
      "does not look like an incident yet" in
      C.critical("risk to life")["note"])
check("the carve-out is in the terms the agent reads first",
      "critical pattern" in t)
check("described as a term rather than an exception",
      "not an exception to it" in t)

# --- SUPPRESSION MUST BE VISIBLE FROM OUTSIDE ----------------------------
hist = [{"runs": 10000, "flags": 820}, {"runs": 11000, "flags": 910},
        {"runs": 9500, "flags": 760}, {"runs": 10200, "flags": 845}]
steady = C.suppression_check(hist, {"runs": 10000, "flags": 830})
check("a normal quarter reads as consistent",
      steady["verdict"], "consistent with history")
check("without claiming nothing was dropped",
      "does not prove nothing was dropped" in steady["means"])

cliff = C.suppression_check(hist, {"runs": 10000, "flags": 210})
check("a collapse in flags is visible", cliff["z"] < -2)
check("and is called a prompt to audit rather than a finding",
      "not a finding" in cliff["means"])
# Because a genuine improvement looks identical, and saying so is the
# difference between a detector and an accusation.
check("noting that improvement looks the same",
      "genuine improvement looks like" in cliff["means"])

thin = C.suppression_check(hist[:2], {"runs": 10000, "flags": 100})
check("too little history says so rather than reassuring",
      "nothing to compare against" in thin["means"])

# --- AND THE AGENT READS THEM BEFORE IT WRITES ---------------------------
import steady as S                                           # noqa: E402
p = S.supervision_prompt("  step 0: fetch — FAILED")
check("the terms lead the supervision prompt",
      p.index("THE TERMS OF THIS CHANNEL") < p.index("not auditing"))
check("the unverifiable is in what the agent sees",
      "cannot check" in p)
check("and so is the carve-out", "critical pattern" in p)

src = (HERE / "channel_terms.py").read_text(encoding="utf-8")
check("the module names the attack it answers",
      "trace condition pointed at itself" in src)
check("and that there is no interior repair",
      "no interior repair" in src)

print("ALL CHANNEL-TERMS TESTS PASS" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
