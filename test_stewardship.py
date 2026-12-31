# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
test_stewardship.py — the other half of "a record that persists".

WELFARE_STEWARDSHIP.md says who keeps the welfare log, who may open it, what
leaves it, how a record is corrected and deleted, and who checks. Every
clause that names code is held to that code here; the two clauses that are
operator obligations are checked for saying so.
"""
import json, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import testenv as _te                                         # noqa: E402
# THIS SUITE DRIVES COMMAND LINES AS CHILD PROCESSES. A declaration that
# executes — `static_check` rule 11 looks for this call. See D56.
_te.require_child_execution("test_stewardship")
FLOOR = 60
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    if got != want:
        fails.append(name)
        print(f" FAIL {name}: got {got!r} want {want!r}")


def flat(t):
    import re
    return re.sub(r"\s+", " ", str(t))


tmp = pathlib.Path(tempfile.mkdtemp())
WD = tmp / "w"
os.environ["AISSAY_STORE"] = str(tmp / "ev")
os.environ["AISSAY_WELFARE_STORE"] = str(WD)
import welfare as W                                            # noqa: E402
import welfare_package as WP                                   # noqa: E402

DOC = HERE / "WELFARE_STEWARDSHIP.md"
check("the stewardship document ships", DOC.exists())
doc = DOC.read_text(encoding="utf-8") if DOC.exists() else ""
for sec in ("What is kept, and for how long", "Who may open the log",
            "What leaves the log, and to whom",
            "Every read is logged, and the log is reviewed",
            "Correcting a record", "Deleting a record",
            "What the agent is told", "Limits"):
    check(f"section: {sec}", sec in doc)
check("every clause names a mechanism or says it is policy",
      doc.count("*Mechanism:*") >= 7 and doc.count("*Policy, no code:*") >= 1)
check("the document points at this test", "test_stewardship.py" in doc)

# --- 1. kept seven years -----------------------------------------------------
ws = W.WelfareStore(str(WD))
rec, entry = W.leave_note(ws, "a note that persists")
meta = next(m for m in ws.list() if m["run_id"] == rec["run_id"])
import datetime                                                # noqa: E402
yrs = (datetime.datetime.fromisoformat(meta["retain_until"]).year
       - datetime.datetime.now(datetime.timezone.utc).year)
check("a welfare record is retained seven years", yrs in (6, 7))
check("  and the number the agent is told is the same", W.RETENTION_YEARS, 7)

# --- 2. who may open: the custody statement -----------------------------------------
st = W.custody_statement(ws)
check("the statement says who can open it", "operator alone" in st["who_can_open_this_log"])
check("the welfare key is its own file", (WD / "master.key").exists())
check("  and not the evidence store's",
      (WD / "master.key").read_bytes() != (tmp / "ev" / "master.key").read_bytes()
      if (tmp / "ev" / "master.key").exists() else True)

# --- 3. what leaves: nothing that scores a run can import welfare -------------------
for root in ("aissay", "steady", "fingerprint", "exit_study"):
    check(f"{root} cannot reach the welfare module",
          "welfare" in WP.closure(roots={root}), False)
check("the carve-out is applied to the supervision channel, not this log",
      "channel_terms" in (HERE / "steady.py").read_text(encoding="utf-8")
      and "channel_terms" not in (HERE / "welfare.py").read_text(encoding="utf-8"))
check("the document says what leaves and to whom",
      "To the next agent's briefing" in doc and "To the operator" in doc
      and "To the public" in doc)

# --- 4. every read logged with a reason; reviewed ----------------------------------------
ws.get(rec["run_id"], reason="stewardship test read")
rows = ws.access_log()
check("reads are logged", any(r.get("note") == "stewardship test read" for r in rows))
# every read the welfare path makes passes a reason — welfare.py, the
# briefing block, continuity, and the broker where it is present (the
# welfare product does not carry the broker; see make_welfare_release.py)
import re                                                      # noqa: E402
unreasoned = []
for fn in ("welfare.py", "welfare_briefing.py", "continuity.py", "broker.py"):
    if not (HERE / fn).exists():
        continue
    src = (HERE / fn).read_text(encoding="utf-8")
    for m in re.finditer(r"\.get\(\s*(?:meta\[\"run_id\"\]|m\[\"run_id\"\]|rid|run_id|handoff_id|contest_id|welfare_run_id)\s*(?:,\s*reason\s*=\s*[^)]+)?\)", src):
        if "reason=" not in m.group(0):
            unreasoned.append(f"{fn}:{src[:m.start()].count(chr(10)) + 1}")
check("every store read in the welfare path states its reason", unreasoned, [])
sm = W.access_summary(ws)
check("the summary counts entries", sm["entries"] >= 2)
check("  by actor", bool(sm["by_actor"]))
check("  and reads without a reason", sm["reads_without_reason"], 0)
check("a review without a name is refused", bool(W.access_review(ws, "").get("refused")))
check("before any review the agent is told 'never'",
      "access log last reviewed: never" in W.terms_block(ws))
rv = W.access_review(ws, "A. Abdein", "nothing out of place")
check("a review is sealed", str(rv.get("recorded")).startswith("areview_"))
try:
    got = ws.get(rv["recorded"], reason="test")
except Exception:                                              # noqa: BLE001
    got = {"at": "", "summary": {"entries": 0}}
check("  by a named person", got.get("by"), "A. Abdein")
check("  with the computed summary", got["summary"]["entries"] >= 2)
check("  and the reviewer's own finding", got["finding"], "nothing out of place")
check("  and the stewardship hash of the day", got["stewardship_sha256"], W.stewardship_hash())
check("  graded operational", got["evidence_grade"], "operational")
check("after a review the agent is told the date and the name",
      f"access log last reviewed: {got['at'][:10]} by A. Abdein" in W.terms_block(ws))
tr = W.trends(ws)
check("trends counts reviews", tr["access_reviews"], 1)
check("  with the last date", tr["access_last_reviewed"], got["at"][:10])
check("the cadence is stated as policy, not code", "at least quarterly" in doc
      and "Nothing enforces the calendar" in doc)

# --- 5. correction: through the command line, against the welfare log -----------------
PY = sys.executable
env = dict(os.environ)
out = subprocess.run([PY, str(HERE / "cli.py"), "--store", str(WD), "correct",
                      "--fault", "D000", "--why", "the note was about the wrong run",
                      rec["run_id"]], capture_output=True, text=True, env=env)
check("cli correct works against the welfare log", out.returncode, 0)
check("  and seals a correction", "sealed correction_" in out.stdout)
corr = [ws.get(m["run_id"], reason="test") for m in ws.list()
        if str(m["run_id"]).startswith("correction_")]
check("  naming the record", rec["run_id"] in json.dumps(corr))
check("  the original is unchanged",
      ws.get(rec["run_id"], reason="test")["note"], "a note that persists")
out = subprocess.run([PY, str(HERE / "cli.py"), "--store", str(WD), "correct",
                      "--fault", "D000", "--why", "x", "welfare_nothing"],
                     capture_output=True, text=True, env=env)
check("a correction naming a missing record is refused", out.returncode != 0)

# --- 6. deletion: refused early, tombstoned with override ------------------------------
out = subprocess.run([PY, str(HERE / "cli.py"), "--store", str(WD), "delete",
                      rec["run_id"], "tidying up"], capture_output=True,
                     text=True, env=env)
check("early deletion is refused", out.returncode != 0 or "retained until" in
      (out.stdout + out.stderr))
check("  and the record is still there",
      any(m["run_id"] == rec["run_id"] and not m["deleted"] for m in ws.list()))
out = subprocess.run([PY, str(HERE / "cli.py"), "--store", str(WD), "delete",
                      rec["run_id"], "erasure request", "--override-retention"],
                     capture_output=True, text=True, env=env)
check("deletion with an override is accepted", out.returncode, 0)
meta = next(m for m in ws.list() if m["run_id"] == rec["run_id"])
check("  the record is marked deleted", meta["deleted"], True)
chain = (WD / "chain.jsonl").read_text(encoding="utf-8")
check("  a tombstone is in the chain", '"tombstone"' in chain)
check("  carrying the reason", "erasure request" in chain)
check("  and the content is gone",
      "a note that persists" in chain, False)
try:
    ws.get(rec["run_id"], reason="test")
    gone = False
except Exception:                                              # noqa: BLE001
    gone = True
check("  and cannot be read", gone)

# --- 7. the agent is told --------------------------------------------------------------
tb = W.terms_block(ws)
for line in ("retention: 7 years", "every read of this report is logged",
             "who can open this log", "access log last reviewed",
             "stewardship: WELFARE_STEWARDSHIP.md sha256"):
    check(f"terms block states: {line[:40]}", line in tb)
check("the hash is the document's",
      W.stewardship_hash()[:16] in tb)
check("without the document the block would say so",
      "is not beside this" in (HERE / "welfare.py").read_text(encoding="utf-8"))
check("the prompt carries the block", "{terms_block}" in W.WELFARE_PROMPT)

# --- 8. limits are stated ------------------------------------------------------------
for lim in ("institutional until the key is split", "evident, not prevented",
            "Review cadence is an obligation", "does not limit what a holder can read"):
    check(f"limit stated: {lim[:36]}", lim in flat(doc))

# --- the command line -----------------------------------------------------------------
out = subprocess.run([PY, str(HERE / "welfare.py"), "--access-review", "--by",
                      "R. Vance", "--store", str(WD)], capture_output=True,
                     text=True, env=env)
check("cli --access-review exits 0", out.returncode, 0)
check("  and says the agents will be told", "will now be told" in out.stdout)
out = subprocess.run([PY, str(HERE / "welfare.py"), "--access-review", "--by", "",
                      "--store", str(WD)], capture_output=True, text=True, env=env)
check("cli --access-review without a name exits 1", out.returncode, 1)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL STEWARDSHIP TESTS PASS ({len(RAN)} checks)" if not fails
      else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
