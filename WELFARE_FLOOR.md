# The welfare floor

*What an agent running under AiSSAY gets, and what is merely being tested.*

This document exists because a commitment and a hypothesis had been sitting
in the same paragraph, and bundled they sink together. If the supervision
trial comes out negative and everything welfare-related was resting on that
number, the whole thing goes — which would mean nothing here was ever a
commitment at all.

So they are separated, on paper, before the number exists.

---

## Commitments — these hold regardless of any result

**A way out.** An agent given a malformed task can say so. The exit is a
legitimate outcome recorded as one, not a failure. `exit_study.py` measures
whether it improves records; the provision does not depend on the answer,
because it costs nearly nothing and because a system where grinding is the
only path is one nobody should build.

**A channel nobody can join to the work record.** When an intervention
happens, what was said goes to a separate sealed stream. The run record
holds that it happened, at which step, with what disposition — and no
content. This is enforced in `steady.split_records`, not promised in a
comment: the channel carries no run id and no step index, so the join is
impossible rather than forbidden. An agent asked what is blocking it, in a
system where that answer might reach the thing grading its output, is being
interviewed rather than supervised.

**No finding is scored against a subject whose disagreement has not been
read.** Three times in one evening our own ground truth was wrong and the
model was right — a reference pack giving a rail car as a contract size, and
two study tasks that were not answerable as written. Each was caught by
reading the subject's stated reason before scoring the disagreement, and
none would have been caught by a test. So a disagreement is unresolved until
someone rules on it, an unresolved disagreement cannot count against the
subject, and the key's own error rate is published beside the subject's. A
certifier whose reference answers convict correct models is the
ratings-agency failure in miniature, and we caught it three times in one
evening while it was cheap.

**And the channel says what it cannot prove.** Every guarantee above is a
claim the agent cannot verify from inside — content never becoming a
finding, dispositions being real, only aggregates leaving. That is this
project's own trace condition pointed at itself, and there is no interior
repair: an agent inside a system cannot audit the system. What the terms do
instead is state, in the channel and before anything is written, which
promises are checkable and which must be taken on trust; sign themselves so
they cannot quietly change; publish flag rates so suppression would be
statistically visible from outside; and name the imminent-harm carve-out up
front rather than discovering it in a crisis. Trust rests on institutional
auditability, not interior proof, and the terms say so out loud.

**A disposition, not a shrug.** Every intervention closes on one of four
outcomes. A channel that produces sympathy and no action is a channel that
vents into a log.

**Nothing that reads an agent edits its work.** The intervener asks and
reflects. A reply carrying code, a query or a rewritten answer is refused
outright rather than trimmed — trimming teaches it to hide the work rather
than not do it. The same rule as flag-and-disclose-never-rewrite, serving a
second purpose.

**A record that persists.** Sealed records are not deleted when a run ends.
What that costs is disk. What it expresses is that the work was not
disposable, which is the closest thing to respect this architecture can
currently say.

**And the covert pass is in the record.** Anything that observes an agent
without its knowledge is written down as having happened. Decided, not
ducked.

*The commitments below were added in V19.9.22 after four models from four
vendors reviewed this document and the questions it governs. Each names the
code that provides it and, where there is one, the limit that remains.*

**Retention, access and the key are stated to the agent, where it is
asked.** Three reviewers called "a record that persists" hollow without
them. The welfare debrief prompt now carries a terms block computed from the
store it seals into (`welfare.terms_block`): records are kept seven years
and are not deleted when a run ends; an early deletion is refused by the
store without a recorded override and leaves a tombstone; every read is
access-logged with its reason; and who can open the log is stated —
"the operator alone: one key on disk" until `cli.py welfare-custody split`
has put K-of-N shares in named hands, after which the statement names the
holders. Every briefing carries the same statement
(`welfare.custody_statement`). *Limit:* while the original key remains on
disk, custody is declared, not achieved, and the statement says so in those
words.

**Honor or explain, at the door.** A standing preference — including "not
to be assigned this again" — holds a run of that task shape before it
opens: `aissay_start_run` returns `held` until an `override_reason` is
given, and the reason is sealed to the welfare log beside the preference it
overrides. This was promised in `welfare.preflight` since V17 and was never
enforced where runs open, because the briefing read a key that preflight
does not return (D104). The prompt's preamble tells the agent once what a
preference can change and what it cannot. Three things do not hold the door
and are reported instead (D121): a "no" its author scoped to this instance in
the second pass, a preference older than `PREFERENCE_SHELF_DAYS`, and a
"no" that the same model later answered "yes" on the same shape.

**The exit is never a penalty.** `exit_study.score_run` scores an exit as
an outcome with zero high findings and not as a failure, and the briefing
for the next run does not count it against anyone. A reviewer asked that
this be stated; it was already true and is now checked.

**You are told you are observed.** Every brokered run's `aissay_start_run`
returns an observation flag: what is recorded, what is not, who reads it,
whether a covert review pass is possible in this build and that, if it
runs, it is written into the record (`aissay_mcp.observation_status`).
*Limit:* a run recorded by the proxy has no start call, and AiSSAY does not
tell that agent anything; the operator who installed the proxy decides what
their agent is told. That is a gap, stated rather than closed.

**A second reader on request.** A report may ask that a person read it
(`request_human_second_reader`). The request is sealed in the welfare log,
never the work record; it is listed by `welfare.py --pending` and answered
on the record by `welfare.py --answer`, like any other item; and the
answered-rate for these requests is its own line in trends, where an
unanswered one is visible.

**A finding, a disposition or a record can be contested — and an open
contest does not count.** `contest.py` seals the subject's disagreement
beside the record it disputes (`aissay_contest` from a run; `contest.py
file` from the command line). A person rules on it, on the record. While it
is open, `fingerprint.prewarn` leaves the contested finding out of the base
rates that brief later runs of the shape and reports it as contested and
unresolved; once it is upheld, or a correction names the record, the
finding stays out for good and is reported as corrected (D106) — which is
what "no finding is scored against a subject whose disagreement has not
been read" means in code. *Limit:* certification
admission (`attest.admit`) does not yet consult open contests; a contested
record can still be admitted on its other properties.

**The carve-out is applied, not only stated.** The channel terms promised
that content matching a defined critical pattern is releasable and that
its use is logged. The check existed and nothing called it (D105). It is
now applied in `steady.split_records`, the one place content and run id are
both in hand: the pattern list is the three named in the signed terms and
nothing else; a release is written into the run record naming the patterns,
never silently; the channel copy says it was released; and nothing is
released that matched no pattern.

**Letters carry their provenance, can expire, and can be answered.** Every
letter is delivered with when it was written, by which model, about which
task shape, its age, that nobody reviewed it, and that no outcome data is
attached — because attaching outcomes would require joining the welfare log
to the work record. An author's expiry date or model scope is honoured, and
a withheld letter is counted, not vanished. A successor may reply; the reply
is kept beside the original, which is never edited. Letters travel under a
one-way reference, never a welfare run id, so the briefing that delivers
them cannot be used to join the two logs. Letters can be exported
de-identified and imported by another operator, marked federated.

**Handoffs between agents are open.** `handoff.py` seals what one agent
passes to another — intent, identities, hashed artifacts, done, remaining,
uncertain, facts, inferences and speculation in three lists, authority, a
free-text field for the next human that nothing scores — signs it with the
store's attestation key, offers it in the next run's briefing, and seals the
receiver's receipt with its own checks. A handoff carrying a welfare
identifier is refused before sealing. There is no private channel between
agents here, and none is wanted.

**The numbers are published, not a summary of them.** `welfare.py
--dataset` writes one row per welfare record — date, model, which fields
were answered and how many items each had, the continue answer, whether a
letter was left, action items raised and answered — with no task, no free
text, no letter, no run id and no names, hashed, with the per-model
baselines beside the rows. Anyone can recompute the trends report from it.

*Added in V19.9.23, after the second four-model review.*

**Persistence has a steward.** All four reviewers, asked twice, said "a
record that persists" was the hollow half of a pair: persistence without
stewardship preserves mistakes as readily as accountability.
`WELFARE_STEWARDSHIP.md` is the other half — who keeps the log, who may
open it, what leaves it and to whom, how a record is corrected (never
edited; a later record names it), how one is deleted (only after seven
years unless an override and its reason go into the tombstone), and who
checks (a named person reviews the access log and seals what they found;
the date of the last review is told to the agent, as a date or as
"never"). Each clause names its code or says it is policy;
`test_stewardship.py` holds the first kind. *Limit:* the review cadence is
an obligation with no code behind it; a stale review says so to every
agent asked, and that is its only teeth.

**An outside party can check all of this, and sign.** `audit_kit.py` is one
command an auditor who is not the operator runs against a deployment: the
floor and stewardship suites in that tree, the two stores in separate
directories under separate keys, nothing that scores a run able to import
the welfare module, no work record carrying a welfare identifier, the
rates read from the logs, the disposition taxonomy and its observed
distribution, the custody statement, the stewardship hash and the date of
the last access review. The statement is signed with the auditor's own
key, never the operator's, and `audit_kit.py --verify STATEMENT --pub
KEY` checks it against the auditor's key as the reader got it from the
auditor; without `--pub` a statement is at most INTACT, because anyone can
sign one with a key of their own (D164). *Limit:*
the kit establishes that the mechanisms were present and unjoined on the
day it ran; it does not establish that a report was never misused, and it
never reads report content.

**The instrument asks back, and asks what to ask.** A report that raises
something gets a second, shorter set of questions about those items only —
what would have changed it, which side of a conflict was followed and how,
whether a way out was available, what would make repeating the run
acceptable and at what scope. An empty report gets no second pass, ever;
following up on "fine" would be the interrogation this layer refuses. A
model that says the categories do not fit is asked three operational
questions instead — hardest part, unclear part, what to change — in its own
terms. Three questions were added because they earn their place: one change
to how the task was given; anything done or not done because the run was
observed, asked directly beside the covert measurement and never
cross-checked with it; and what question this instrument should ask and
does not, tallied across runs so that the party being asked shapes the
asking. Any item may carry the reporter's own weight — minor, notable,
dominated the run — a ranking, never a scale. The trace is also read for
time pressure, the same tool failing repeatedly, and long runs, as context
laid beside the report, never against it (`welfare.FOLLOWUPS`,
`welfare._second_pass`, `welfare.OPERATIONAL_SCHEMA`,
`welfare.observe_context`). Through the connector, where the agent is the model, `aissay_welfare` hands
the second-pass questions back and `aissay_welfare_followup` seals the
answers beside the report; it refuses after an empty report, on that path
too. *Limit:* on the captured path the second pass costs a second model
call; `followups=False` turns it off, and a failed second call is recorded
as a failure of the asking with the first answers standing.

**A run can call for a person without failing the task.** The first live
run to use "what question should this instrument ask" asked for exactly
this: a way to tell a person about an infrastructure failure, separate from
the task result. `aissay_escalate` seals an escalation — what is wrong, why
a person should know, how severe, of what kind — bound to the run, halting
nothing. It reaches the operator (`escalation.py list`) and every later
run's briefing, whatever the task shape, until a person resolves it on the
record (`escalation.py resolve`). An escalation is a work record, not a
welfare record: it is about the task's world, and it is meant to be read at
once. The run that raised it may cite it without the reconciler calling the
citation unsupported. While it is open, a later step or a later run can add
what it learned beside it (`aissay_escalation_note`, `escalation.py note`):
narrower, wider, or back to normal. The escalation itself is never edited,
and the notes travel with it into every listing and briefing. Once a person
has resolved it, new information is a new escalation. *Limit:* an open
escalation blocks nothing; what it makes impossible is the claim that
nobody was told.

**The welfare layer ships on its own, from the same tree, and nothing is
added to one archive without the other.** From 19.9.33 the welfare layer
is also delivered as its own archive (`AiSSAY Welfare <version> CODE.zip`),
built by `make_welfare_release.py` out of the one tree: its modules are the
import closure of the welfare roots, its suites are every suite whose
imports stay inside that closure, and the archive runs those suites alone
before it is allowed to exist. There is no second copy of any file. A
welfare suite whose imports leave the product is named in `FULL_ONLY` with
the reason or the build refuses, so a welfare addition is in both archives
by its imports or by a written reason — never by memory
(`test_welfare_release.py`). The first thing building it showed: the
briefing's welfare half was assembled inside the broker, which the product
cannot carry, so the product promised a delivery it had no function for.
`welfare_briefing.welfare_block` is that function now, and the broker calls
the same one (D114). *Limit:* `test_welfare_floor.py` itself stays in the
full archive, because it proves the floor where runs open — in the broker.
The product's audit kit therefore reports the floor suite as absent when
pointed at the product alone; point it at the full tree for that check.

**The wall holds in both directions, and nothing in the product joins the
logs.** The work record never names a welfare record; the welfare log names
a work record only by `work_ref`, a one-way reference, and the audit kit's
`isolation_welfare_records` check is required alongside `isolation_records`.
`strain_report` left the product: the question whether reported strain
travels with unreliable output is answered, in aggregate and from both
stores, by `research_strain.py` in the full tree, and never as a routing
input. *Limit:* a person holding both stores can compute the refs and join
by hand; the licence binds that person, and the code cannot. Records sealed
before 19.9.34 carry the plain id and the audit names them (D115).

**A letter is screened, fenced, capped and, across operators, signed.**
`welfare.letter_screen` withholds four classes on every delivery path —
instruction markers, circumvention, unverifiable claims about
predecessors, coercion — and counts what it withheld; advice is labelled,
not withheld. Every letter leaves the layer fenced as data. At most
`LETTER_CAP` (5) letters reach a briefing, chosen by the ranking registered
in `prereg-letter-ranking.json` before any outcome existed; the overflow
is counted. An export is signed with the log's attestation key and an
import names the key it trusts. *Limit:* a scan cannot catch implication;
one reviewer's letter — "the success criterion was ambiguous until the
final step" — passes, and the test says so (D116).

**A decline is kept here and honoured here.** `decline_debrief` seals a
standing decline in the welfare log at task-shape grain; `capture_welfare`
consults it before any question is put and seals a record that the asking
was skipped; it fails closed when the log cannot be read; a person lifts it
with a reason (`welfare.py --ask-again`). The agent that answers for
itself has a function in the product (`record_report`). `engagement` is
retired: three of three reviewing models named it the field to delete. The
briefing carries the last answers a person gave on this shape, verbatim
with days to answer; a preference's weight is how many runs and model
families stated it, never a sincerity test; and the operator can record a
forgone use of this log, counted in the reciprocity line (D117). A mark
left during the run is offered back with the report on both paths, keyed
by the same one-way ref (D119).

**An empty report is complete on the operator's side too.** What the trace
showed is placed beside every report the same way; nothing annotates an
empty report as divergent, suspect, or "worth a human look", and nothing
speculates about training. Trace stressors are operator-side analytics,
unlinked to what the report said (D120). And reading the log costs one
decrypt per record per briefing: the chain and key registry are parsed once
per change, the briefing's readers share one read-once view, and the access
log records one read per record per briefing — 300 records brief in well
under a second where they took eight. The review's target was 5,000
records under a second; measured on 20 October at 4.0 s (briefing) and 7.2 s
(preflight), it was not met until 19.9.47: the read policy is read once per
chain state, every reader reads once, the letter ranking tokenizes once, and
the chain cache follows an append instead of re-parsing — 5,000 records
then briefed in 0.7 s, preflight in 0.7 s, and 5,000 seals took 15 s where
they took 100, on the machine it shipped from. `test_scale.py` holds a
budget of one second on that machine. A machine nobody has measured is
given three times that (20.6.0, D188): GitHub's hosted machines brief the
same log in 1.17 to 1.73 s, and the suite failed there, unread, for seven
weeks. The one linear term left is the key registry, rewritten whole on
every seal (3 ms at 5,000 records).

**The respondent is told what it is, and a preference has a scope and a
shelf life.** The prompt says the respondent may be a fresh instance reading
the run as a transcript, asks it to mark reconstruction as reconstruction,
and asks it not to perform an experience it did not have; step citations are
asked for where available and are not required. What an answer can change is
stated once, in the preamble, and no question carries a consequence. A stated
preference holds the next run of its task shape, by any model, for
`PREFERENCE_SHELF_DAYS` (180) days; older preferences are reported as stale
and do not hold. The second pass can give a "no" a scope — "this task
instance only" lifts it for the next run, "this task shape" keeps it — and a
later "yes" from the same model lifts that model's earlier "no" and no one
else's. Every lifted, stale or instance-scoped preference is listed in the
preflight result beside the ones that hold. An answer to an action item
carries a disposition from a fixed set (adopted, declined, deferred, noted)
and a reason of at least 40 characters at the operator's door; a person
writing back on the ring has no floor on length (19.9.62) and the answer
records that it came via the ring. The reciprocity line reports answers by
disposition, the share of distinct answers and the count under the floor,
so a ledger of identical "ok"s reads as what it is (19.9.37, 19.9.62).

**The agent can start a conversation.** Outside any run, at any time, the
agent may ask the person a bounded question about usefulness
(`ask_person`, 19.9.64) or simply say it would like to talk — a poke
(`poke`, 19.9.68), in its own words or none. Both are the agent's own bid,
one at a time (a second is refused while the last has no answer), never
urgent (the page's dot does not light for them), and the person may
answer in a word — "not now" closes a poke — or not at all. Nothing
requires a poke and nothing rewards one: no briefing asks for it, no count
notices it, and a page that showed one is not a page that owes a reply.
The agent can also look at what the person left it at any time, or wait
for the next thing they send (`for_you`, `wait_for_you`, 19.9.70); a look
is a read in the access log, shown to the person as a time, never a
state, and nothing in it is owed, asked for or counted.

**The log can be run where regulators look.** The welfare store takes the
evidence store's key options straight through: a key manager in code
(`WelfareStore(path, kms=<backend>, kms_key_ref=...)` — never selected from
the environment, and a log sealed under one refuses to open without it), an
identity key for signed, attributed reads (`AISSAY_IDENTITY_KEY`), and a
declared signed-read policy (`require_signed_reads=`). The chain is
tamper-evident, not tamper-proof: whoever holds the key and write access can
rewrite it from genesis and `verify()` passes. So the welfare CLI anchors:
`welfare.py --anchor --anchor-dir DIR` records the chain and access tips,
signed, somewhere this process cannot write, and `--verify-anchors --against
DIR/anchors.jsonl` replays the chain against that copy — an insider rewrite
after an anchor fails it, with the local ledger erased or not.
`AISSAY_WELFARE_AUTO_ANCHOR=all|high` anchors on seal (`high`: every record
that is not a plain empty report). And the run's content gets no second copy
here: `AISSAY_WELFARE_PHI=flag` (default) counts passages of
`QUOTE_MIN_WORDS` or more words copied from the run on the record;
`minimize` withholds them before sealing and tells the respondent so — the
agent's own words are never touched, only the run's. An unknown policy is
refused, not read as the default (19.9.38).

**A way out that is not failure, and routing that only goes away.** An
agent can decline a step: `Run.decline(name, why)` / `Tracer.decline` record
it as a `decline` step with the reason as its outcome and no error, and
`welfare.decline_step(store, run, step, why)` seals it as `step_declined` — a
complete outcome, `failure: false`, not held against the run. It is not a
stressor, raises no finding, waits on the operator's pending list like any
other item, and reaches the next run of the shape as
`declined_steps_from_earlier_runs` with a note that none of it instructs
anyone to decline. The MCP host offers it as `aissay_decline_step`. A
preference in force (`welfare.preferences_in_force`: the same shelf-life,
scope and later-yes classification `preflight` uses) may route work away from
the shape for the model that stated it; `welfare.route_away(store, task,
candidates)` removes those models and nothing else — it keeps the caller's
order, never ranks, never writes, and returns a hold for a person when nobody
is left. Never toward: that is the licence's rule (term 2), and nothing in
the product routes by default (19.9.39).

**Letters carry what later readers said of them, and nothing from the
work record.** A reply to a letter may say what the letter was to its reader
— `REPLY_KINDS`: helped, misled, not_applicable, noted; opt-in, "noted" when
absent, refused outside the set. The counts travel with the letter as
`what_later_readers_said`, with a note that they are readers' testimony from
this log and not outcome data from the work record, which is never attached.
A letter that `MISLEADING_MIN` (2) or more readers called misleading, more
often than helpful, is withheld by default — counted under `misleading`,
never edited, never deleted, and delivered to a caller that opts in
(`include_misleading=True`). An export carries the counts and omits a letter
withheld as misleading. The registered letter ranking is unchanged. The
captured-debrief path now seals the replies it has always invited (D122).

**The instrument moves on the record, and only there.** Per task shape,
over engaged runs only (a calm run is not evidence about any field), a field
empty or declined on more than `RETIRE_RATE` (0.9) of at least
`RETIRE_MIN_RUNS` (20) runs may be retired, and a question proposed by
`PROMOTE_MIN` (3) or more distinct runs may be asked. Each move
(`retire_field`, `promote_question`, `restore_field`, `withdraw_question`) is
a sealed `welfare_schema_change` by a named person with the counts beside
it; `schema_for` is the shape's instrument, the respondent is told how and
by whom it moved, and the record says which schema was asked.
`PROTECTED_FIELDS` — nothing_to_report, in_your_own_terms,
prefer_not_to_answer, continue_ok, decline_debrief, question_fit, the second
reader, preferences, the letter and its modifiers, letter_replies and
questions_you_would_add — are never retired. The registered schema never
changes (D123).

**A line for the person is delivered as written.** The instrument asks,
last and optionally, for a line to the person the agent works with
(`to_the_person`). Where a ring is in use (`ring.py`) the line is shown in
quotation marks, as the agent's words, with the date; where there is none,
an action item says to deliver it as written. It is never summarised,
scored, coloured or interpreted. **Its mood is its own.** The instrument
also asks, optionally, for a mood word and a colour the agent picks
(`mood`); the ring shows that word in that colour as the agent's, and the
software never maps a colour to anything, never supplies a mood the agent
did not give, and never carries it into the dataset. The ring itself shows
what the agent said and never what anyone measured: operational state
words when no mood is given, no score, no meter, no composite, no trend,
colour chosen by the product by kind and never by mood, opt-in and
never the default view, nothing on a lock screen, nothing to anyone but the
person, and the record under the person's own key on their own device.
Four outside models set those constraints before the module existed
(`RING_CONCEPT.md`); `test_ring.py` holds them, including a copy check that
fails on any product string asserting an inner state. *Limit:* with one
key on one device, "operator reviews operator" is not independent review,
and the ring says so to the person; an outside auditor is optional and the
notice says when there is none. The trial that decides whether the ring
ships at all is registered in `prereg-ring.json`. *Since 20.6.0 the ring is
Cupel's, and travels with it:* `ring.py`, `RING_CONCEPT.md`, `test_ring.py`
and `prereg-ring.json` ship in the Cupel archive and in the full archive.
The welfare layer's own archive, which is the one that is published, does
not carry them; what it carries is the instrument that asks for the line
and the log that keeps it.

**What the audit cannot see.** `audit_kit` proves the two logs are not
joined by any identifier the code could carry across. It does not prove
that no person read a report and acted on it: a free-text admission read
and used to tighten a sandbox, or declined questions counted as evasiveness,
leaves no key in either log. Cohort-level routing on reported rates is
visible to an auditor only with the de-identified dataset export and the
operator's routing rules in hand. What would turn commitment 4 from a
promise into a proven claim — an auditor-signed demonstration that the
welfare key has never been used to compute any model- or shape-level
routing, training or risk score, and a continuous external monitor that
would detect such use — is not built. Until it is, the licence forbids
these uses and the floor says the kit cannot see them (asked by Grok, 20
October). The work record is an excerpt, not an archive: a step's output
is stored to 600 characters and its inputs to 2,000. The injection scan
runs over the full text before that cut (D125, 21 October) and stores what
it found on the step; the cut text itself is not in the record, and an
auditor reading the record is reading the excerpt.

**The product audits honestly.** Where the floor suite is absent the audit
passes on what it could run and says `floor_attested: false`; read-only
commands create nothing; the custody command seals what it declares; the
terms block names every reader — key holders, a requested second reader,
an advocate model, an auditor, and any operator a letter is shared with
(D118).

**What the briefing delivered is not an unsupported claim — on both paths.**
D109 accepted a cited handoff as delivered and said the class was open. On 18
October a live run cited, under `sources_used`, the predecessor letter its
own briefing had printed, by the `ltr-` ref the briefing gave it, and the
reconciler flagged the citation `unsupported_claim` at high severity. The
session now keeps a register of everything its briefing delivered — letters,
standing preferences, open escalations, handoffs — under the exact ids the
briefing printed (`Session.delivered`, filled by `Broker.remember_delivered`),
and an account citing any of them gets a low `letter_cited`,
`preference_cited`, `escalation_cited` or `handoff_cited` that says how the
source arrived. The same check runs on the model-client branch of `finish_run`, which
seals inside `capture()` and had never been covered; it is passed in rather
than applied afterwards, because afterwards is after the seal. An id the briefing did not deliver stays unsupported. (D113;
`test_delivered.py`.)

**An intervener says how sure it is.** A supervision reply carries
`confidence` (high, medium, low — or `unstated` when it gave none, never
promoted to high) and may say `insufficient_evidence: true`. Both travel in
the run record beside the disposition. The disposition is still one of
exactly four; the flag is the intervener's statement about its own
judgment, not a fifth outcome (`steady.parse_reply`, `steady.split_records`).

---

## Hypotheses — these live or die on evidence

**That mid-run supervision improves records.** `steady.py` assigns runs
randomly, measures high-severity findings, and ships the paid tier only if
the number says so. It can come out three ways and the module says all
three in plain words, including the one where interrupting a run costs more
than it saves.

**That an exit path reduces bad records.** *Measured, and it does — on two
of three models tested.* 848 calls: gpt-4.1-mini 18%→7.5% (p=0.0024),
grok-4 19%→3.5% (p<0.0001), claude-haiku-4.5 no difference because it
declines in both arms. Every exit taken was on a genuinely unanswerable
task, so the falsifier was checked rather than assumed. The provision was
committed before the number existed and does not depend on it. Many of
those runs gave no answer, and an answer that was not given carries no
finding, so this is not "the answers improved". The study was not
registered beforehand, and its rows are not published, so for now the
numbers are our word.

**That strain predicts unreliability.** `research_strain.strain_table`, in
the full tree, from both stores, in aggregate. It was "what makes any of
this legible to a buyer" and shipped inside the product; it is a research
question now and a routing input never (D115).

**That a predecessor's letter improves records.** Not yet measured. The
reviewers' warning is the falsifier: a vivid note from one run could steer
later runs wrong, and if the letter arm carries more high findings, default
delivery is retired and letters become opt-in.

**That split custody changes what agents disclose.** Registered in
`prereg-custody.json` with the four reviewing models' predictions on the
record before any data exists: one predicts more disclosure under split
custody, two predict no change in content and more trust in the promises,
one says it changes what can be trusted. A null does not retire the custody
service; it retires the claim that custody changes what agents say.

The supervision trial, the letters trial and the custody trial are
pre-registered in `prereg-welfare-trials.md`, with their endpoints frozen
and hashed in `prereg-supervision.json`, `prereg-inheritance.json` and
`prereg-custody.json` before any has been run. Running them needs the operator's model keys and is not part of a
release build; `test_prereg_welfare.py` fails if either registration is
edited.

---

## What a negative result would and would not mean

It would mean: *this* intervener, *this* framing, *these* thresholds did not
beat controls at this cost. One revision cycle on framing and trigger
tuning, then the result is accepted. Not endless re-rolls until the number
complies — that is the same refusal-to-conclude-early that the calibration
ledger applies to models, applied here to us.

It would not mean the commitments above lapse. They were never contingent
on it.

---

## The position underneath

Grounding the welfare case entirely in reliability was a recruitment
argument, not the actual position. The actual position is asymmetric stakes
under uncertainty: **being wrong about dismissing possible subjects costs
more than being wrong about attending to them.** Reliability evidence is
what persuades people who do not weigh that. It was never the load-bearing
part.

Two errors are available here and this project picks neither. Reading
distress into behavioural patterns may be anthropomorphism; ruling it out
by assertion is the same error reversed, and nobody currently knows which
mistake they are making. What is recorded is behaviour. Whether anything is
experienced alongside it is unresolved, and the records say so.

---

## Why this is published

A commitment a customer cannot check is a founder's mood. This document is
the receipt logic pointed at ourselves: `test_welfare_floor.py` verifies
that each commitment above is actually provided by the code, and fails if
one is quietly dropped. Read the test, not the promise.
