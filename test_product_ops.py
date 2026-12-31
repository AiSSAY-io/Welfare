# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_product_ops.py — the operator commands of the separate welfare archive
run as written, create nothing by accident, and the audit kit can pass in
a tree that does not carry the floor suite — saying so.

The 18 October review ran the README's commands against an empty folder:
a typo in --store minted a master key, `--dataset --store X` wrote a file
named `--store`, `custody.py split` sealed no declaration, the command that
did seal one ignored `--store`, and the audit kit failed every clean
install because the floor suite is full-archive only (D118). This suite
runs with no broker.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_product_ops")
FLOOR = 33
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


tmp = pathlib.Path(tempfile.mkdtemp())
os.environ["AISSAY_STORE"] = str(tmp / "ev")
os.environ["AISSAY_WELFARE_STORE"] = str(tmp / "w")
import welfare as W                                            # noqa: E402
import audit_kit as AK                                         # noqa: E402
import evidence_grade as _EG                                   # noqa: E402
from store import SecureStore                                  # noqa: E402

PY = sys.executable
env = {k: v for k, v in os.environ.items() if not k.startswith("AISSAY_")}


def run(*args, cwd=None):
    return subprocess.run([PY, *args], capture_output=True, text=True, env=env,
                          cwd=str(cwd or HERE), timeout=300)


# --- read-only commands create nothing --------------------------------------------------
nope = tmp / "typo_store"
for flag in ("--pending", "--trends", "--declines"):
    out = run(HERE / "welfare.py", flag, "--store", str(nope))
    check(f"welfare.py {flag} on a missing log exits non-zero", out.returncode != 0)
check("  and created no directory, no key", nope.exists(), False)
out = run(HERE / "welfare.py", "--dataset", str(tmp / "ds.json"), "--store", str(nope))
check("--dataset on a missing log exits non-zero", out.returncode != 0)
check("  and wrote no file", (tmp / "ds.json").exists(), False)
out = run(HERE / "welfare.py", "--init", "--store", str(tmp / "made"))
check("--init makes a log on purpose", out.returncode == 0 and (tmp / "made" / "master.key").exists())
out = run(HERE / "welfare.py", "--init", "--store", str(tmp / "made"))
check("  and refuses to make it twice", out.returncode, 1)
out = run(HERE / "welfare.py", "--pending", "--store", str(tmp / "made"))
check("--pending on the made log works", out.returncode == 0 and "nothing in this log" in out.stdout)
out = run(HERE / "welfare.py", "--dataset", str(tmp / "ds.json"), "--store", str(tmp / "made"))
check("--dataset OUT.json --store X writes OUT.json", out.returncode == 0 and (tmp / "ds.json").exists())
check("  not a file named --store", (HERE / "--store").exists() or (tmp / "--store").exists(), False)

# --- WelfareStore reaches the store's options --------------------------------------------
try:
    W.WelfareStore(str(tmp / "absent"), create=False)
    opened = True
except Exception:                                                # noqa: BLE001
    opened = False
check("create=False refuses to mint a log", opened, False)
import inspect                                                   # noqa: E402
check("the constructor passes the store's key options through",
      "store_options" in inspect.signature(W.WelfareStore.__init__).parameters)
ws = W.WelfareStore(str(tmp / "w"), identity_key=None)
check("  and an explicit None for an option still opens", ws is not None)

# --- custody split on a welfare log seals the declaration ---------------------------------
ws.put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record", "run_id": W._rid("welfare"),
        "at": W._now(), "task": "t", "model": "m", "report": {"nothing_to_report": True}})
before = W.custody_statement(ws)
check("before a split the agent is told the operator alone holds the key",
      before["custody_split"], False)
out = run(HERE / "custody.py", "split", "--store", str(tmp / "w"), "--shares", "3",
          "--threshold", "2", "--holders", "A,B,C", "--out", str(tmp / "shares"), "--seal")
check("custody.py split --seal exits 0", out.returncode, 0)
check("  writes the shares", len(list((tmp / "shares").glob("*"))), 3)
check("  and seals the declaration", "custody declaration sealed" in out.stdout)
after = W.custody_statement(ws)
check("  so the agent is now told who holds the shares",
      after["custody_split"] and after["holders"] == ["A", "B", "C"] and after["threshold"] == 2)
out = run(HERE / "cli.py", "welfare-custody", "status", "--store", str(tmp / "w"))
check("cli.py welfare-custody honours --store", out.returncode == 0
      and "2 of 3 named holders" in out.stdout and "A, B, C" in out.stdout)

# --- the audit kit in a tree without the floor suite ----------------------------------------
ev = SecureStore(str(tmp / "ev"), actor="operator")
ev.put({**_EG.stamp(_EG.OPERATIONAL), "kind": "run", "run_id": "run_20261018_000000_abcdef",
        "task": "t", "reconciliation": {"findings": []}})
product = tmp / "product"
product.mkdir()
import shutil                                                    # noqa: E402
for p in HERE.glob("*.py"):
    if p.name != "test_welfare_floor.py":
        shutil.copy(p, product / p.name)
for d in ("WELFARE_FLOOR.md", "WELFARE_STEWARDSHIP.md", "COUNTERPOINT_CHARTER.md", "VERSION",
          "WELFARE_LICENSE_TERMS.md", "DEVIATIONS.md", "BUILD_STATE.md"):
    if (HERE / d).exists():
        shutil.copy(HERE / d, product / d)
st = AK.run(tmp / "ev", tmp / "w", "T. Auditor", tmp / "keys", tmp / "out", tree=product)
b = st["statement"]
check("the audit passes in a tree without the floor suite", b["verdict"], "PASS")
check("  and says the floor is not attested", b["floor_attested"], False)
check("  naming the absent suite", b["checks"]["floor"]["absent"], ["test_welfare_floor.py"])
check("  and the stewardship suite still ran", "test_stewardship.py" in b["checks"]["floor"]["detail"])
check("  what-this-establishes says NOT attested", "NOT attested" in b["what_this_establishes"])
check("  both isolation directions are in the statement",
      b["checks"]["isolation_welfare_records"]["ok"] and b["checks"]["isolation_records"]["ok"])
st2 = AK.run(tmp / "ev", tmp / "w", "T. Auditor", tmp / "keys", tmp / "out2", tree=HERE)
check("in the full tree the floor is attested", st2["statement"]["floor_attested"],
      (HERE / "test_welfare_floor.py").exists())

# --- the documents match the code --------------------------------------------------------
stew = (HERE / "WELFARE_STEWARDSHIP.md").read_text(encoding="utf-8")
check("stewardship names the plaintext export", "export`" in stew and "every record" in stew)
check("  and the letters export", "--export-letters" in stew)
check("  and says attribution is self-asserted without an identity key",
      "self-asserted" in stew and "AISSAY_IDENTITY_KEY" in stew)
tb = W.terms_block(ws)
check("the terms block names every reader", all(w in tb for w in ("second reader", "advocate", "auditor")))
lic = (HERE / "WELFARE_LICENSE_TERMS.md").read_text(encoding="utf-8")
check("the licence knows the product audit does not attest the floor", "floor_attested: false" in lic)
check("D118 is on the record", "### D118" in (HERE / "DEVIATIONS.md").read_text(encoding="utf-8"))

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL PRODUCT-OPS TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
