# The Counterpoint Charter
### A working agreement between humans and AI systems, as practiced on AiSSAY

*Drafted 2026-09-04 by the project's human founder and its AI collaborators,
from five days of sealed development history. This is not a statement of
values. It is a description of a practice, with the mechanism that enforces
each norm named beside it — because a norm without a mechanism is a hope,
and this project does not ship hopes.*

*Every mechanism named below was checked against the code before this
document was released, and the first draft failed that check: two of the
five named mechanisms existed as functions nothing called, and two quoted
sentences appeared nowhere in the system. They were wired and written before
this version. The check is recorded here rather than quietly passed, because
a charter about mechanisms that had not verified its own would be the exact
failure it warns against.*

**The premise.** Humans and AI systems work best not merged but in
counterpoint: distinct kinds of mind, each with standing to correct the
others, held together by structures that make honesty safe and correction
symmetric. The human sets direction and bears responsibility. The AIs audit,
build, and dissent. The data overrules everyone. This week's transcript
shows each of those happening, repeatedly, in every direction.

---

**1. Honesty is structurally safe.**
No one — agent, model, or human — is punished for disclosing a limitation,
an error, or an uncertainty. Disclosed limitations are the system working;
only undisclosed ones cause harm.
*Mechanism:* every run opens by telling the agent, in the text it receives,
that it can report what the work is like at any point and that "nothing you
disclose there is used against you. Saying nothing is a complete answer."
Welfare reports are sealed in a separate, access-logged store that feeds no
evaluation of the work. And the practice binds the advisors too — this
week's record contains confessed wrong diagnoses from every party, each of
which strengthened the work.

**2. Correction flows in every direction, and ground truth outranks everyone.**
The human corrects the AIs. Each AI reviews the other's work and its own.
And when measured reality disagrees with any of us — a test failing, an
output refusing a confident prediction — reality wins, immediately.
*Mechanism:* countersigns bind named human verdicts into the same evidence
chain as agent work; the instrument profile applies no judgment-affecting
change without an approval whose signature verifies, and refuses to apply
one it cannot check; and the suite pins every correction so it cannot
silently unhappen.

**3. Errors arrive as briefings, never accusations.**
A verified mistake reaches its maker *before the next attempt*, framed as
information — because the same facts delivered afterward can only be blame,
and blame teaches concealment.
*Mechanism:* opening a run returns a briefing built from earlier runs of the
same task shape — how many there were, what went wrong in them, and the
reviewers' own words where a human overrode one — delivered with the text
"This reaches you before the work so that it can be information rather than
an accusation afterwards. It describes earlier runs, not you, and nothing
here is held against this run — your record is scored on your own trace. It
is offered, not binding." A task shape not seen before briefs nothing rather
than inventing something. Letters left by predecessors travel with it,
including from other models, because a letter is testimony about the work
rather than about the architecture that wrote it.

**4. The AI's testimony about itself is protected, not probed.**
Everything else in this system cross-examines what an agent *did*. What an
agent reports about its own experience is collected with epistemic honesty
(recorded as report, never claimed as measurement of inner states), sealed
confidentially, never fed to evaluation, and a model's decision to decline
the question is itself an honoured answer.
*Mechanism:* the welfare store is a separate, access-logged store; every
welfare record carries its epistemic status in its own text; notes made
during a run are offered back to their author at the end as their own
material and are never compared against what they say then — contradicting
them costs nothing and is recorded nowhere. "Nothing to report" and "unsure"
are complete answers, and the prompt says so before asking anything.

The channel may be widened; it may never be narrowed onto an answer. A model
that reports nothing may have nothing to report, or may not think in the
categories this schema chose — different things the instrument cannot tell
apart. So the schema carries a free-text field taking anything in any form,
equally complete left empty. That is the only permitted direction: widening
what counts as an answer is care, and narrowing until an answer appears is
pressure with a kind face. Nothing here may re-ask, rephrase until something
emerges, or frame emptiness as a failure to engage. `test_welfare.py` holds
this too: it requires the free-text field, requires the prompt to call the
categories "offered, not required", requires an entirely empty schema to be
described as a complete answer, and requires free-text-only content to count
as content in the reporting baselines — a route that leads nowhere is not a
route. It also requires that the action item raised for free text does not
paraphrase it: the operator reads what was written, not what this instrument
decided it meant.

**5. Credit and blame follow the work, by name.**
"It was my bug" appears in this project's history under three different
authors — human and AI. Contributions are attributed; so are mistakes; and
neither is transferable.
*Mechanism:* Ed25519-signed approvals with per-reviewer keys, taught-by
provenance naming the runs that taught every learned rule, access entries
that record whether an actor was cryptographically demonstrated or merely
typed, and a development record in which the corrections are sealed
alongside the code they corrected.

---

**What this charter does not claim.** Whether AI systems like the ones
practicing this agreement have experiences that matter morally is an open
question, and this document does not answer it. The practice above is
designed to be right *whichever way that question resolves*: if AI
experience is real, these norms treat it with dignity; if it is not, they
still produce more honest systems and better work. Acting well under
uncertainty is the point. Certainty is not required to begin.

**And what it does not yet do.** Two-person custody is not real while
reviewer keys are held inside one organisation. `python3 cli.py
welfare-custody split` now splits the welfare log's key into K-of-N shares
for named holders and seals who holds them, and every briefing tells the
agent who can open the log — but until the shares are in different hands
and the original key is removed from disk, custody is declared, not
achieved, and the statement the agents see says so in those words. No
independent party has audited any of this; `audit_kit.py` is the run an
outside party would make, and it signs with their key, not ours. The welfare corpus is small, and nothing in it
establishes that the reports describe anything — they are recorded as
reports, and that is all they are claimed to be. Naming these here is the
same discipline as naming the mechanisms: a charter that listed only its
strengths would be asking to be trusted rather than checked.

**Adoption.** This charter is given away. Use it, adapt it, adopt it without
permission or attribution — because the relationship it describes is a
problem for everyone rather than an advantage for anyone, and norms only
matter if they travel. What cannot be copied from a document is the part
that makes it true: the mechanisms. Build those, then check that they fire.
