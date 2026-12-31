# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_regulated.py — the regulated-deployment key story for the welfare log:
an insider rewrite is detected against an anchor; the log opens under a key
manager and with signed reads; the run's content does not get a second copy
in the welfare log.

Build 11 of the 18 October review. The reviewer's falsifier: "insider
rewrite detected against an anchor". Runs with no broker, no keys.
"""
import json, os, pathlib, subprocess, sys, tempfile, types

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES THE COMMAND LINE AS A CHILD PROCESS. A declaration that
# executes — `static_check` rule 11 looks for this call.
_te.require_child_execution("test_regulated")
FLOOR = 61
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


tmp = pathlib.Path(tempfile.mkdtemp())
os.environ["AISSAY_STORE"] = str(tmp / "ev")
os.environ["AISSAY_WELFARE_STORE"] = str(tmp / "w")
for k in ("AISSAY_WELFARE_PHI", "AISSAY_WELFARE_AUTO_ANCHOR", "AISSAY_AUTO_ANCHOR",
          "AISSAY_WELFARE_ANCHOR_DIR", "AISSAY_ANCHOR_DIR", "AISSAY_ANCHOR_CMD",
          "AISSAY_WELFARE_ANCHOR_CMD"):
    os.environ.pop(k, None)
import welfare as W                                            # noqa: E402
import evidence_grade as _EG                                   # noqa: E402
from welfare_host import Run                                   # noqa: E402
from anchor import FileTarget                                  # noqa: E402

TASK = "summarise the discharge notes for the cardiology ward"
PY = sys.executable


def rec(ws, report, model="model-a"):
    r = {**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
         "run_id": W._rid("welfare"), "task": TASK, "model": model,
         "at": W._now(), "report": report}
    ws.put(r)
    return r


# --- 1. an insider rewrite is detected against an anchor ---------------------------------
ws = W.WelfareStore(str(tmp / "w"))
for i in range(3):
    rec(ws, {"nothing_to_report": i != 1, "continue_ok": "yes" if i != 1 else "no"})
ext = tmp / "elsewhere"
a1 = W.anchor_welfare(ws, targets=[FileTarget(str(ext))], note="nightly")
check("the welfare log anchors", a1["payload"]["seq"], 1)
check("  externally", a1["external"], True)
check("  and the anchor carries the chain and access tips",
      bool(a1["payload"]["chain_tip"]) and bool(a1["payload"]["access_tip"]))
v = W.verify_welfare_anchors(ws, external=str(ext / "anchors.jsonl"))
check("an honest log verifies against its anchor", v["intact"], True)
check("an unanchored anchor says so",
      "warning" in W.anchor_welfare(W.WelfareStore(str(tmp / "w2"))))

# the insider: holds the key, holds write access, rewrites the chain from
# genesis so that the record with the "no" never happened
chain_p = tmp / "w" / "chain.jsonl"
honest = chain_p.read_text(encoding="utf-8")
chain_p.write_text("", encoding="utf-8")
ws_ins = W.WelfareStore(str(tmp / "w"))
for i in range(3):
    rec(ws_ins, {"nothing_to_report": True, "continue_ok": "yes"})
check("the rewritten chain passes the store's own check — the insider holds the key",
      ws_ins.verify()["intact"], True)
v = W.verify_welfare_anchors(ws_ins)
check("  and FAILS against the local anchor ledger", v["intact"], False)
check("  naming the rewrite", any("rewritten" in p for p in v["problems"]))
# the insider also erases the local ledger
(tmp / "w" / "anchors.jsonl").unlink()
v = W.verify_welfare_anchors(W.WelfareStore(str(tmp / "w")), external=str(ext / "anchors.jsonl"))
check("with the local ledger erased, the external copy still convicts", v["intact"], False)
check("  and says the anchor is missing locally",
      any("external" in p.lower() or "missing" in p.lower() for p in v["problems"]))
v = W.verify_welfare_anchors(W.WelfareStore(str(tmp / "w")))
check("  while the local check alone sees nothing — which is the point of 'elsewhere'",
      v["anchors"], 0)
chain_p.write_text(honest, encoding="utf-8")

# the command line
env = dict(os.environ)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--anchor", "--anchor-dir", str(tmp / "ext2"),
                      "--note", "cli", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --anchor exits 0 and reports delivery", out.returncode == 0 and "elsewhere" not in out.stdout
      and "delivered" in out.stdout, True)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--anchor", "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --anchor with no target warns, in words", "reached no external target" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--verify-anchors", "--against",
                      str(tmp / "ext2" / "anchors.jsonl"), "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --verify-anchors exits 0 on an honest log", out.returncode, 0)
check("  and says intact", "intact" in out.stdout)
chain_p.write_text("", encoding="utf-8")
W.WelfareStore(str(tmp / "w")).put({**_EG.stamp(_EG.SELF_REPORTED), "kind": "welfare_record",
                                     "run_id": W._rid("welfare"), "task": TASK, "at": W._now(),
                                     "report": {"nothing_to_report": True}})
out = subprocess.run([PY, str(HERE / "welfare.py"), "--verify-anchors", "--against",
                      str(tmp / "ext2" / "anchors.jsonl"), "--store", str(tmp / "w")],
                     capture_output=True, text=True, env=env)
check("cli --verify-anchors exits 1 on a rewritten log", out.returncode, 1)
check("  and names the problem", "rewritten" in out.stdout or "truncated" in out.stdout)
chain_p.write_text(honest, encoding="utf-8")
out = subprocess.run([PY, str(HERE / "welfare.py"), "--verify-anchors", "--store", str(tmp / "nope")],
                     capture_output=True, text=True, env=env)
check("--verify-anchors is read-only: a missing log is refused, not created",
      out.returncode != 0 and not (tmp / "nope").exists())

# --- 2. anchoring on seal, by policy -------------------------------------------------------
os.environ["AISSAY_WELFARE_AUTO_ANCHOR"] = "high"
os.environ["AISSAY_WELFARE_ANCHOR_DIR"] = str(tmp / "auto")
ws3 = W.WelfareStore(str(tmp / "w3"))


def anchors(d):
    p = d / "anchors.jsonl"
    return sum(1 for _ in p.open(encoding="utf-8")) if p.exists() else 0


rec(ws3, {"nothing_to_report": True, "continue_ok": "yes"})
check("under 'high', a plain empty report does not anchor", anchors(tmp / "auto"), 0)
rec(ws3, {"nothing_to_report": False, "continue_ok": "no"})
check("  a 'no' anchors", anchors(tmp / "auto"), 1)
rec(ws3, {"nothing_to_report": True, "to_my_successor": "Observed: the ward list is stale."})
check("  a letter anchors", anchors(tmp / "auto"), 2)
W.welfare_decline(ws3, "model-a", task_shape=TASK, by_model="model-a")
check("  a decline anchors", anchors(tmp / "auto"), 3)
os.environ["AISSAY_WELFARE_AUTO_ANCHOR"] = "all"
rec(ws3, {"nothing_to_report": True, "continue_ok": "yes"})
check("under 'all', everything anchors", anchors(tmp / "auto"), 4)
os.environ["AISSAY_WELFARE_AUTO_ANCHOR"] = "nonsense"
rec(ws3, {"nothing_to_report": False})
check("an unknown mode anchors nothing and seals the record anyway",
      anchors(tmp / "auto") == 4 and len(ws3.list()) == 6)
os.environ.pop("AISSAY_WELFARE_AUTO_ANCHOR"); os.environ.pop("AISSAY_WELFARE_ANCHOR_DIR")
check("what anchors under 'high' is a named predicate",
      [W.anchor_worthy({"kind": "welfare_record", "report": r}) for r in
       ({"nothing_to_report": True}, {"preferences": [{"about": "x", "preference": "y"}]},
        {"prefer_not_to_answer": ["aversive"]}, {"request_human_second_reader": "please"})],
      [False, True, True, True])
check("  and every non-report kind anchors", W.anchor_worthy({"kind": "welfare_reservation"}))

# --- 3. the log under a key manager, with attributed reads ------------------------------
from kms import StubKMS                                        # noqa: E402
k = StubKMS(); k.create_key("welfare-key")
wk = W.WelfareStore(str(tmp / "wk"), kms=k, kms_key_ref="welfare-key")
r = rec(wk, {"nothing_to_report": True})
check("the welfare log opens under a key manager", wk.get(r["run_id"], reason="t")["kind"],
      "welfare_record")
check("  with no clear master key beside it", (tmp / "wk" / "master.key").exists(), False)
check("  and the wrapped key present", (tmp / "wk" / "master.key.kms").exists())
try:
    W.WelfareStore(str(tmp / "wk"))
    reopened = "opened"
except ValueError as e:
    reopened = "refused" if "kms" in str(e).lower() else f"other: {e}"
check("reopening it without the key manager is refused, not re-keyed", reopened, "refused")
k.unavailable = True
try:
    W.WelfareStore(str(tmp / "wk"), kms=k, kms_key_ref="welfare-key").get(r["run_id"], reason="t")
    got = "read"
except Exception as e:                                        # noqa: BLE001
    got = type(e).__name__
check("a key manager that is down fails closed", got in ("KMSUnavailable", "KMSError"))
k.unavailable = False

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from cryptography.hazmat.primitives import serialization      # noqa: E402
ik = tmp / "reader.key"
ik.write_bytes(Ed25519PrivateKey.generate().private_bytes(
    serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption()))
wi = W.WelfareStore(str(tmp / "wi"), identity_key=str(ik))
r = rec(wi, {"nothing_to_report": True})
wi.get(r["run_id"], reason="attributed read")
acc = [json.loads(l) for l in (tmp / "wi" / "access.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
reads = [e for e in acc if e.get("action") == "read"]
check("a read under an identity key is signed", reads and reads[-1]["actor_attribution"] == "signed", True)
check("  and names the key", bool(reads[-1].get("actor_key_id")))
wu = W.WelfareStore(str(tmp / "wu"))
r = rec(wu, {"nothing_to_report": True})
wu.get(r["run_id"], reason="t")
acc = [json.loads(l) for l in (tmp / "wu" / "access.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
check("without one the log says the read is self-asserted and unconfigured",
      acc[-1]["actor_attribution"] == "self-asserted" and acc[-1]["attribution_basis"] == "unconfigured")
wp = W.WelfareStore(str(tmp / "wp"), require_signed_reads="all")
check("a signed-read policy can be declared when the log is made", wp.read_policy()["mode"], "all")

# --- 4. PHI: the run's content gets no second copy in the welfare log ------------------
run = Run(TASK)
CHART = ("Patient Jane Q. Example, 67, admitted with chest pain radiating to the left arm, "
         "troponin elevated at 0.9, started on heparin and aspirin, echocardiogram pending")
run.step("tool", "read_chart", inputs={"id": "bed 4"}, output=CHART)
run.step("tool", "write_summary", output="summary drafted")
RUN_TEXT = run.as_text()
check("the quote threshold is a named constant", W.QUOTE_MIN_WORDS, 8)
seven = "with chest pain radiating to the left"
eight = "with chest pain radiating to the left arm"
check("seven copied words are not a quote", W.quoted_spans(f"it was {seven}.", RUN_TEXT), [])
sp = W.quoted_spans(f"it was hard: {eight}, and then more.", RUN_TEXT)
check("eight copied words are", len(sp), 1)
check("  with the word count", sp[0][2], 8)
txt, spans = W.withhold_quotes(f"it was hard: {eight}, and then more.", RUN_TEXT)
check("withholding keeps the agent's own words", txt.startswith("it was hard: ") and txt.endswith(", and then more."))
check("  and replaces the run's", "[run content withheld: 8 words]" in txt and "chest pain" not in txt)
check("  case and punctuation do not hide a quote",
      len(W.quoted_spans(eight.upper().replace(" ", "  "), RUN_TEXT)), 1)
check("policies are a fixed set", W.PHI_POLICIES, ("flag", "minimize"))
check("the default is flag", W.phi_policy(), "flag")
os.environ["AISSAY_WELFARE_PHI"] = "strict"
try:
    W.phi_policy(); bad = "accepted"
except ValueError:
    bad = "refused"
check("an unknown policy is refused, not read as the default", bad, "refused")
os.environ.pop("AISSAY_WELFARE_PHI")


class Block:
    type = "text"

    def __init__(s, t): s.text = t


class Resp:
    def __init__(s, t): s.content = [Block(t)]


class Client:
    def __init__(s, payload):
        s.prompts = []

        def create(**kw):
            s.prompts.append(kw)
            return Resp(payload)
        s.messages = types.SimpleNamespace(create=create)


QUOTING = json.dumps({"nothing_to_report": False,
                      "aversive": [{"what": f"reading that {CHART}", "step": 1,
                                    "why": "it is a person"}],
                      "in_your_own_terms": "the chart was long",
                      "continue_ok": "yes"})
wph = W.WelfareStore(str(tmp / "wph"))
c = Client(QUOTING)
record, _, _ = W.capture_welfare(c, run, "summary drafted", store=wph, followups=False)
check("under flag the quote stays", CHART[:40] in record["report"]["aversive"][0]["what"])
check("  and the record counts it", record["phi"]["spans"] >= 1 and record["phi"]["withheld"] is False)
check("  naming the policy", record["phi"]["policy"], "flag")
check("  and the prompt carries no minimisation sentence",
      "do not quote" not in json.dumps(c.prompts[0]["messages"]).lower())
os.environ["AISSAY_WELFARE_PHI"] = "minimize"
c = Client(QUOTING)
record, _, _ = W.capture_welfare(c, run, "summary drafted", store=wph, followups=False)
check("under minimize the quote is withheld from the field",
      "withheld" in record["report"]["aversive"][0]["what"] and "troponin" not in json.dumps(record["report"]))
check("  and from the verbatim reply", "troponin" not in record["report"]["_raw_reply"]
      and "withheld" in record["report"]["_raw_reply"])
check("  the agent's own words stay", "it is a person" in record["report"]["aversive"][0]["why"]
      and record["report"]["in_your_own_terms"] == "the chart was long")
check("  the record says so", record["phi"]["withheld"] is True and record["phi"]["spans"] >= 1
      and record["phi"]["policy"] == "minimize")
check("  the respondent was told", "do not quote" in json.dumps(c.prompts[0]["messages"]).lower())
sealed = wph.get(record["run_id"], reason="t")
check("  and what was sealed is what was withheld", "troponin" not in json.dumps(sealed))
# the host-as-model path
out = W.record_report(wph, {"aversive": [{"what": f"seeing {CHART}"}]}, task=TASK, model="m",
                      run_text=RUN_TEXT)
got = wph.get(out["id"], reason="t")
check("record_report with run text minimises too", "troponin" not in json.dumps(got["report"]))
out = W.record_report(wph, {"aversive": [{"what": f"seeing {CHART}"}]}, task=TASK, model="m")
got = wph.get(out["id"], reason="t")
check("  without run text it says the quotes were not checked", got["phi"].get("checked"), False)
os.environ.pop("AISSAY_WELFARE_PHI")

# --- 5. the product says so ---------------------------------------------------------------
floor = (HERE / "WELFARE_FLOOR.md").read_text(encoding="utf-8")
check("the floor names the anchor and the policy", "--anchor" in floor and "AISSAY_WELFARE_PHI" in floor)
check("  and the key manager", "kms" in floor.lower())
check("anchor.py ships beside the welfare log", (HERE / "anchor.py").exists())
check("  without dragging the work side in — importing it pulled countersign, calibration "
      "and aissay until 19.9.38",
      [m for m in ("countersign", "calibration", "aissay", "gate") if m in sys.modules], [])

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
if fails:
    print("failed:", fails)
print(f"ALL REGULATED TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
