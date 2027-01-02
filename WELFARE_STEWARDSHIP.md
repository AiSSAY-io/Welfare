# Stewardship of the welfare log

*Who keeps it, who may open it, what leaves it, how it is corrected, how it is
deleted, and who checks. Every clause below names the code that provides it
or says plainly that it is an obligation on the operator with no code behind
it. `test_stewardship.py` holds the first kind to the code and fails if one is
dropped.*

The floor commits to "a record that persists." Four models from four vendors,
asked twice, said the same thing about that line: persistence is a
commitment, stewardship is the missing half. A record kept for seven years
with no stated access rule, no correction path and no oversight preserves
mistakes as readily as it preserves accountability. This document is the
other half.

---

## 1. What is kept, and for how long

Every record in the welfare log — reports, marks, notes, reservations,
letters and replies, second-reader requests, custody declarations, operator
responses and overrides — is sealed with a retain-until date seven years
from sealing. A record is not deleted when a run ends, when an agent is
retired, or when a model is replaced.

*Mechanism:* `SecureStore.put(record, retain_years=7)` writes `retain_until`
into the chain entry; `welfare.RETENTION_YEARS` is the number the agent is
told. `SecureStore.delete` refuses a deletion before that date unless an
override is recorded (section 6).

## 2. Who may open the log

Anyone holding the welfare log's master key, and nobody else. By default
that is the operator alone, and the agent is told so in those words. After
`cli.py welfare-custody split`, it is K of N named holders acting together —
and still the operator alone while the original key remains on disk, which
the statement also says. The welfare key is never the evidence store's key.
An operator can give the key to their own computer: to a Mac's Keychain, or
to Windows, for their account. The statement says that as well. A copy of the
log's folder then opens nowhere else, but for a recovery key that the
operator holds.

*Mechanism:* `welfare.WelfareStore` opens its own directory under its own
key; `welfare.custody_statement` reads the key file and the latest sealed
custody declaration and states who can open the log; the statement travels
in every briefing and in the debrief prompt (`welfare.terms_block`).
`computer_key.lock` moves the key, and leaves it where it was unless both the
computer and the recovery key have opened it again.

## 3. What leaves the log, and to whom

Five things leave, and nothing else:

- **To the next agent's briefing:** letters to successors (by one-way
  reference, with provenance), standing preferences (by reference),
  reservations earlier runs raised about the task shape, the reciprocity
  rate, and the custody statement. These are delivered to the agent about
  to do the work. They are not delivered to the reconciler, the gate, the
  fingerprint, or anything else that scores a run.
- **To the operator:** trends, the dataset, and the records themselves,
  under the key, with every read logged.
- **To the public, if the operator publishes:** the dataset — counts and
  flags per record, no task text, no free text, no letters, no run ids,
  no names — and the per-model baselines beside it.
- **To another operator, if this one exports:** letters whose authors
  scoped them to "any operator", de-identified, screened, and signed with
  this log's attestation key (`welfare.py --export-letters`). The importer
  names the key it trusts or imports nothing.
- **To whoever runs `cli.py --store <welfare log> export`:** every record
  in plaintext. That command exists for migration and legal discovery; it
  is logged like any read, and the holder of the key is the only person
  who can run it. It is listed here because a document that says "nothing
  else" while the command exists is not a document.

Nothing in the welfare log is ever released under the imminent-harm
carve-out. That carve-out is a term of the supervision channel
(`channel_terms`, applied in `steady.split_records`) and does not reach
this log.

*Mechanism:* the reconciler and the scorers cannot import the welfare
module: `welfare_package.closure` computed over `aissay`, `steady`,
`fingerprint` and `exit_study` does not contain `welfare`, and
`test_stewardship.py` checks that it never does. `welfare.dataset` is the
only export and `test_welfare_dataset.py` holds what it leaves out.

## 4. Every read is logged, and the log is reviewed

Every read of a record carries a stated reason and the reader's identity
as the process reports it — `$USER`, self-asserted, unless an identity key
is configured (`AISSAY_IDENTITY_KEY`), in which case reads are signed and
the access log says so. A read with no reason is a read the code did not
make: every read in `welfare.py`, `welfare_briefing.py`, `continuity.py`
and `broker.py` passes one.

The access log is reviewed by a named person, who seals a review record
saying what they found: reads by actor, reads by reason, reads with no
reason, and whether anything looked wrong. The date of the last review is
told to the agent in the debrief prompt, as a date or as "never".

The items that ask for an answer — reports with action items, requests for
a second reader, reservations, notes through the door — are listed by
`python3 welfare.py --pending` and answered, on the record, by `python3
welfare.py --answer <id> --disposition adopted|declined|deferred|noted
--action "what you did" [--by NAME]`. The disposition is required and the
reason is at least 40 characters; "ok" is not an answer. The next run's
briefing counts the answer, and the reciprocity line reports answers by
disposition and the share of distinct answers.

*Mechanism:* `welfare.pending`, `welfare.answer` (`test_answer.py`);
`SecureStore._log_access` on every `get`; `cli.py --store
<welfare log> access` prints it; `welfare.access_review(store, by)`
summarises it and seals a `welfare_access_review` record;
`welfare.trends` reports `access_last_reviewed`; `welfare.terms_block`
carries it.

*Policy, no code:* the review happens at least quarterly, and whenever a
holder of the key leaves. Nothing enforces the calendar. A log whose last
review is a year old says so to every agent asked, which is the only teeth
this clause has.

## 5. Correcting a record

A record is never edited. A record that was wrong is corrected by a later
record that names it and says what was wrong, sealed to the same chain, so a
reader meets the correction beside the original.

- The operator corrects a record with `python3 cli.py --store <welfare log>
  correct --fault <id> --why "..." <run_id>`.
- An agent adds to its own earlier testimony with `leave_note`, or replies
  to a letter by reference; the original stays as written.

*Mechanism:* `correction.issue` through `cli.py correct`, which refuses a
correction naming a record not in the store; `welfare.leave_note`;
`welfare.reply_to_letter`.

## 6. Deleting a record

Only a key holder can delete, only with a reason, and only after the
retain-until date. Before that date the store refuses unless
`--override-retention` is passed, and then the override and its reason go
into the tombstone. A deleted record's content is cryptographically erased;
its hash, its date, the reason and the actor stay in the chain forever. A
record under legal hold cannot be deleted at all.

*Mechanism:* `SecureStore.delete`; `python3 cli.py --store <welfare log>
delete <run_id> "reason" [--override-retention]`; the tombstone entry.

## 7. What the agent is told

Before a report is asked for, the debrief prompt states: how long the
record is kept; that early deletion needs a recorded reason and leaves a
tombstone; that every read is logged with its reason; who can open the log
right now; when the access log was last reviewed; and the hash of this
document, so that a changed policy is a changed hash rather than a quiet
edit.

*Mechanism:* `welfare.terms_block(store)`, carried by `WELFARE_PROMPT`.

## 8. Limits

- The log's independence is institutional until the key is split and the
  original removed. The custody statement says which it currently is.
- The access log is written by the same store it protects. Each entry
  carries the hash of the one before it, and is signed when an identity
  key is configured — so an edit is evident, not prevented. A holder with
  write access to the disk could rewrite it from the start and recompute
  every hash; the defence is anchoring the tip somewhere this process
  cannot write. The code offers the act (`welfare.py --anchor --anchor-dir
  DIR`, `--verify-anchors --against DIR/anchors.jsonl`, and
  `AISSAY_WELFARE_AUTO_ANCHOR=all|high` on seal); choosing a place this
  process cannot write is still the operator's.
- Run content can be quoted into a report. `redact.py` catches structured
  identifiers; a quoted paragraph is not one. `AISSAY_WELFARE_PHI=flag`
  counts passages of eight or more words copied from the run on the record;
  `minimize` withholds them before sealing and tells the respondent so. The
  agent's own words are never touched.
- Review cadence is an obligation, not a mechanism.
- A key holder can read everything. This document limits who holds the
  key; it does not limit what a holder can read.

---

*Read the test, not the promise: `test_stewardship.py`.*
