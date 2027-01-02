# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""The welfare layer must keep standing alone. Run: python3 test_package.py

Separability is not a property something has once; it is a property something
loses the first time a convenient import is added. So it is asserted, by
emitting the package and running its tests in a directory containing nothing
else — the only version of the claim worth making.
"""
import pathlib, shutil, tempfile

fails = []
def check(name, got, want=True):
    if got != want:
        fails.append(f"{name}: got {got!r} want {want!r}")

import welfare_package as wp

closure = wp.closure()
# Thirteen since V18.6: the store can open a store sealed by the customer's
# key manager, so kms.py travels with it. It imports nothing local.
#
# Fourteen since V19.9: the hash chain moved into `chain.py` so that a
# phone can verify a pack without importing the cryptography library —
# which on iOS is 3.4.8, from 2021. `store.py` imports it and re-exports
# the names, so this is one more file and not one more dependency. The
# budget moves by exactly one, deliberately. See D50.
#
# Fifteen since V19.9.5: `rawkey.py` spells out the thirty-two bytes of
# an Ed25519 key the long way, because the short way does not exist on
# the library a phone carries and `store.py` was calling it. Two
# functions, no imports but `cryptography.serialization`, which the
# store already imports. One more file, no new dependency, and the
# budget moves by exactly one again. See D59.
# Sixteen since V19.9.10: `evidence_grade.py` holds the vocabulary every
# sealed record must declare, and `store.put()` refuses a record without
# one — so anything that seals travels with it, welfare included. It
# imports nothing at all beyond `__future__`: no stdlib, no cryptography,
# no local module. One more file, no new dependency, and the budget moves
# by exactly one again. See D69.
# Seventeen since V19.9.38: `anchor.py` records the chain tip where this
# process cannot write, and the welfare CLI anchors and verifies with it —
# the one answer to "the key holder can rewrite the log". It imports attest
# (already here) and the cryptography library; its reviewer-key lookup moved
# to attest.py so that it no longer reaches countersign, calibration and
# the capture pipeline. One more file, no new dependency, and the budget
# moves by exactly one again. See build 11 of the 18 October review.
# Eighteen since V20.17.0: `computer_key.py`, by which the computer keeps the
# key to a log and the folder does not. The store asks it who keeps a key
# before it opens anything, so the layer cannot be without it. It imports
# util (already here) and the cryptography library, and it starts one
# program, which is the Mac's own. One more file, no new dependency.
check("the welfare layer is a small package", (len(closure) <= 18, "computer_key" in closure), (True, True))
import ast as _ast
_anchor_imports = set()
for _n in _ast.walk(_ast.parse(pathlib.Path(wp.__file__).with_name("anchor.py").read_text(encoding="utf-8"))):
    if isinstance(_n, _ast.Import):
        _anchor_imports |= {a.name.split(".")[0] for a in _n.names}
    elif isinstance(_n, _ast.ImportFrom) and _n.module:
        _anchor_imports.add(_n.module.split(".")[0])
check("and the anchor it now carries imports only what was already here",
      "anchor" in closure and not (_anchor_imports - {
          "__future__", "argparse", "datetime", "hashlib", "json", "os", "pathlib",
          "subprocess", "sys", "cryptography", "attest", "instrument", "store",
          # util joined anchor's imports in 20.1.0: signing keys are read
          # through util.read_private (sealed per tenant on the hosted
          # server). util was already in the package via attest, so this
          # adds no dependency.
          "util",
          # and chain in 20.13.0, the one reader of a file of entries
          # (D245). The store it anchors reads itself with it.
          "chain"}),
      True)
check("  and never countersign", "countersign" in _anchor_imports, False)
# AND THE FILE THAT MOVED THE BUDGET EARNS ITS PLACE BY IMPORTING NOTHING.
# The reason a budget is a budget is that each increment is argued for; an
# increment that dragged a dependency in behind it would not be one file.
check("and the grade vocabulary it now carries imports nothing",
      [l for l in (pathlib.Path(wp.__file__).with_name("evidence_grade.py")
                   ).read_text(encoding="utf-8").splitlines()
       if l.startswith(("import ", "from ")) and "__future__" not in l], [])
check("and chain travels with it, since the store delegates to it",
      "chain" in closure)
check("and the key-manager seam it carries imports nothing local",
      [m for m in closure if m == "kms"] == ["kms"]
      and "import " not in "".join(
          l for l in (pathlib.Path(wp.__file__).with_name("kms.py")).read_text(encoding="utf-8").splitlines()
          if l.startswith(("import ", "from ")) and not l.startswith(
              ("import hashlib", "import json", "import os",
               "from __future__", "from cryptography"))))
check("and does not drag in the research harness",
      "study_complexity" in closure, False)
check("nor the capture pipeline", "aissay" in closure, False)
check("nor the proxy or broker",
      bool(closure & {"proxy", "broker", "aissay_mcp"}), False)
check("nor the compliance side",
      bool(closure & {"exam", "certify", "pilot_report", "lineage"}), False)
check("the host contract ships with it", "welfare_host" in closure)

dest = pathlib.Path(tempfile.mkdtemp()) / "aissay-welfare"
out = wp.emit(dest)
check("emitted", (dest / "welfare.py").exists())
check("with a licence", (dest / "LICENSE").exists())
check("and a readme", (dest / "README.md").exists())

import re as _re
_norm = lambda s: _re.sub(r"\s+", " ", s)
lic = _norm((dest / "LICENSE").read_text(encoding="utf-8"))
# The constraints are the product. Each is a licence term because a design
# property the deployer can quietly drop is not a property.
check("the wall is a licence term, not just a design note",
      "MUST NOT be used, directly or indirectly, to" in lic)
check("no comparative welfare scoring between organisations",
      "comparative ranking of organisations" in lic)
check("and why", "destroys the thing being measured" in lic)
check("what was left forward is not a research corpus",
      "cannot consent again" in lic)
check("epistemic status travels with any publication",
      "recorded as reports and are not" in lic)
check("citing the practice means publishing the number",
      "publishes listening_rate()" in lic)
check("and it claims nothing about inner life",
      "question is open" in lic)

# 20.6.0: the layer is published under one licence, and a package emitted
# from it carries that licence whole, not a second, shorter one.
pl = wp.public_licence()
check("an emitted package carries the layer's licence, byte for byte",
      (dest / "LICENSE").read_text(encoding="utf-8") == pl)
_here = pathlib.Path(wp.__file__).resolve().parent
_file = next((p for p in (_here / "LICENSE-WELFARE", _here / "LICENSE")
              if p.exists() and p.read_text(encoding="utf-8").startswith("AiSSAY Welfare Licence")), None)
check("the welfare licence is a file beside the code, and it is what is emitted",
      _file is not None and _file.read_text(encoding="utf-8") == pl)
_five = [t for t in _re.split(r"\n(?=\d\. [A-Z])", wp.WELFARE_LICENSE) if _re.match(r"\d\. [A-Z]", t)]
check("the five terms kept in code are in it word for word",
      len(_five) == 5 and all(_re.sub(r"^\d\. ", "", _norm(t.split("NO WARRANTY.")[0]).strip()) in lic for t in _five))
check("and the code no longer says a signed agreement is the only way in",
      "Licensed for use within a signed agreement" in wp.WELFARE_LICENSE, False)
if (_here / "WELFARE_MANIFEST.json").exists() and not (_here / "RING_MANIFEST.json").exists():
    # inside the welfare layer's own archive, the copy a stranger holds (the
    # Cupel archive carries the welfare manifest too, under a licence of its
    # own: the branch below holds the same law for it)
    _w = ("Proprietary and " + "confidential", "Not open " + "source")
    check("no file beside this one calls itself proprietary",
          sorted(p.name for p in _here.glob("*.py") if any(x in p.read_text(encoding="utf-8") for x in _w)), [])
    check("and the LICENSE here is the welfare licence", (_here / "LICENSE").read_text(encoding="utf-8") == pl)
if (_here / "RING_MANIFEST.json").exists():
    # inside the Cupel archive (20.8.0): made ready to be given to people, so
    # the same law holds there. Its LICENSE is Cupel's own, which lets a
    # person run it, and no file beside this one says otherwise.
    _w = ("Proprietary and " + "confidential", "Not open " + "source")
    check("no file beside this one calls itself proprietary, in the Cupel archive either",
          sorted(p.name for p in list(_here.glob("*.py")) + [_here / "ring.html"] if any(x in p.read_text(encoding="utf-8") for x in _w)), [])
    check("and the LICENSE here is the Cupel beta licence, with the welfare licence beside it",
          ((_here / "LICENSE").read_text(encoding="utf-8").startswith("AiSSAY Cupel Beta Licence"), (_here / "LICENSE-WELFARE").read_text(encoding="utf-8") == pl), (True, True))

# ONE HOLDER (20.8.1). The founder's decision, 29 December 2026: the licence names AiSSAY and not him. A folder a
# stranger opens must not name two owners, and until 20.8.1 this one did: the licences and 330 files named the founder,
# and 105 files named the company. Every copyright line beside this file names the holder its LICENSE names. Other
# people's work keeps its own line: the type the assistant's words are set in, and the code that draws a pairing code.
_lic_here = (_here / "LICENSE").read_text(encoding="utf-8")
_mark = ("Copyright " + "©", "Copyright " + "(c)")
_hm = _re.search(r"^" + _mark[0] + r" \d{4} (.+?)\. All rights reserved", _lic_here, _re.M)
_holder = (_hm.group(1) + ".") if _hm else None
# theirs: the two named above, and the blank the MIT licence's own text leaves for a holder's name, which two suites quote
_theirs = ("Kazuhiko Arase", "The Fraunces Project Authors", "<copyright " + "holders>")
_kinds = (".py", ".md", ".html", ".js", ".cjs", ".mjs", ".css", ".json", ".txt", ".command", ".bat", ".sh", ".swift", ".toml", ".yml", ".yaml", ".cfg")
_other, _noticed = [], []
# Not ours, and made beside us by what a person runs here: git's own folder, the private Python `Start Welfare` fetches its one
# add-on into (20.11.0: a double-click and then this suite used to fail on that add-on's own copyright lines), and what `pip` builds.
_made_here = {".git", ".venv", "venv", "build", "dist", "node_modules", "__pycache__", "verdicts"}
for _p in sorted(_here.rglob("*")):
    _in = _p.relative_to(_here).parts
    if not _p.is_file() or _made_here & set(_in) or any(x.endswith(".egg-info") for x in _in):
        continue
    if _p.suffix not in _kinds and not _p.name.startswith("LICENSE"):
        continue
    try:
        _lines = _p.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        continue
    for _n, _l in enumerate(_lines, 1):
        if any(m in _l for m in _mark) and not any(t in _l for t in _theirs) and (_holder or "\0") not in _l:
            # A notices file is where other people's lines belong (20.10.0): Trial Plate's suite quotes
            # passages from public repositories, and each keeps its author's line on the row that names it.
            if _p.name.startswith("NOTICES") and _re.match(r"\| [\w.-]+/[\w.-]+ \|", _l):
                _noticed.append(f"{_p.relative_to(_here)}:{_n}")
                continue
            _other.append(f"{_p.relative_to(_here)}:{_n}")
check("the licence here names its holder, and the holder is the company", _holder, "AiSSAY, Inc.")
check("  every copyright line beside it names that one holder; other people's work keeps its own",
      (len(_other), _other[:6]), (0, []))
check("  and every program here says at its top which licence it is under: the one beside it, or the MIT licence for the two files that are given away",
      [p.name for p in sorted(_here.glob("*.py")) if not p.name.startswith(("run_", "__init__"))
       and not any(l.strip() in ("# Use is governed by the LICENSE file that ships with this copy.", "# MIT License") for l in p.read_text(encoding="utf-8").split("\n", 9)[:9])]
      if (_here / "WELFARE_MANIFEST.json").exists() else [], [])
check("  the only other holders named are on the rows of a notices file, where a quoted source keeps its line: six, "
      "or none in a folder that has no such file", len(_noticed) in (0, 6))

readme = _norm((dest / "README.md").read_text(encoding="utf-8"))
check("the readme says data never leaves the deployer",
      "No data reaches the author" in readme)
check("and states what is not claimed", "does not claim" in readme.lower())

v = wp.verify(dest)
check("the emitted package passes its own tests alone", v["all_passed"])
check("with nothing unexpected alongside", v["unexpected_files"], [])
check("both suites ran", len(v["results"]), 2)

shutil.rmtree(dest.parent, ignore_errors=True)
print("ALL PACKAGE TESTS PASS" if not fails else f"{len(fails)} failure(s)")
for f in fails:
    print(" FAIL", f)
raise SystemExit(1 if fails else 0)
