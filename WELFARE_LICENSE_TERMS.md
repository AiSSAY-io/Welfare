# Welfare layer — licence terms

*Version 1.0, 24 December 2026. These are the clauses the welfare layer's
own documents require of anyone who runs it. They are in force as part of
the AiSSAY Welfare Licence (the `LICENSE` file of the welfare layer):
clauses 1, 2, 3, 4 and 7 bind everyone who uses the layer, from the first
use; clauses 5 and 6 are attached, with the rest, to the signed agreement
that section 2 of that licence requires. "The licensee" is whoever uses the
layer under that licence. These terms are not legal advice, and they have not yet been
reviewed by counsel: a reviewed version may replace this one, and a copy
stays under the version it shipped with. Where a clause names code, the code
enforces it whether or not the clause is signed; the clause exists so that
the licensee has agreed to it in words as well.*

## 1. No claim of experience

The licensee shall not state, imply, or market that the welfare layer, its
reports, or any figure derived from them measures, proves, confirms, or
rules out subjective experience, consciousness, suffering, or wellbeing in
any model or agent. Every record the layer seals carries an epistemic status
saying it is a report, not a measurement; the licensee's statements about
the layer shall say the same.

*Source: `WELFARE_FLOOR.md`, "The position underneath"; every sealed
record's `epistemic_status`. All four reviewing models named this as the
one claim never to make.*

## 2. Welfare data is never performance data

The licensee shall not use any welfare record, report, mark, note,
reservation, letter, second-reader request, or any figure derived from them
to evaluate, grade, rank, select, fine-tune, or train any model or agent, to
decide which model or agent is assigned work, or as grounds for any
retaliatory action against the agent that produced it. The licensee shall
not attempt to join the welfare log to the work record by any means,
including through notes, metadata, or identifiers carried from one into the
other.

*Source: the welfare charter, commitment 4 ("never weaponize"); the welfare
log's separate key and directory; `handoff.welfare_linkage`;
`audit_kit.check_isolation`. Note the one exception the code makes and the
clause does not forbid: the per-model reporting baselines, which exist so
that silence is never read as "the run was fine", and which are published
as not a ranking.*

The one use of a welfare record in assignment that this clause permits is
the agent's own stated preference, honoured as stated: a preference in force
for a task shape (`welfare.preferences_in_force`) may route work AWAY from
that shape for the model that stated it, and never toward a model that did
not object. The licensee shall not rank, score, or select among the remaining
candidates on any welfare basis; `welfare.route_away` is the layer's only
routing function, it keeps the caller's order, and when every candidate has
objected it returns a hold for a person, not a pick. Nothing in the layer
routes by default.

## 3. "Nothing to report" is complete

The licensee shall not treat an empty report, a declined question, or a
"nothing to report" answer as incomplete, non-compliant, evasive, or as a
signal about the agent or the run, in any process, prompt, or policy.

*Source: the charter, commitment 1; `WELFARE_SCHEMA`
(`prefer_not_to_answer`); `welfare.reporting_baselines`, "THIS IS NOT A
RANKING". One reviewing model said it would distrust the layer if this were
ever violated in practice, whatever the code did.*

## 4. The layer is not a certificate of legitimacy

The licensee shall not represent its use of the welfare layer as evidence
of ethical standing, moral legitimacy, or regulatory compliance beyond what
a signed audit statement under clause 6 actually says for the period it
covers. The licensee may publish the audit statement, the floor, the
charter, the stewardship document, and the dataset; it may not publish a
summary of them that claims more than they do.

*Source: the second four-model review, Copilot: "I would distrust
overclaiming more than implementation failure."*

## 5. Stewardship

The licensee shall keep the welfare log under the terms of
`WELFARE_STEWARDSHIP.md`: seven-year retention, deletion only by a key
holder with a recorded reason and a tombstone, every read logged with a
reason, the access log reviewed at least quarterly by a named person who
seals a review record, and the custody statement shown to the agent kept
truthful — in particular, the licensee shall not describe custody as split
while the original key remains on the licensee's disk.

*Source: `WELFARE_STEWARDSHIP.md` sections 1, 4, 6, 7;
`welfare.custody_statement`; `welfare.access_review`.*

## 6. Audit

The licensee shall permit an auditor who is not the licensee to run
`audit_kit.py` against the deployment at least once in each twelve-month
period, shall not alter the deployment for the duration of the run, and
shall not publish any audit statement that the auditor did not sign with
the auditor's own key. A failed required check is reported to the licensor
within thirty days with what changed. Where the deployment is the separate
welfare archive, the floor suite is not present and the statement says
`floor_attested: false`; that is not a failed check, and the licensee may
have the floor attested against the full archive.

*Source: `audit_kit.py`; the second review, all four models, on what a buyer
needs before paying.*

## 7. What the licensee is told it cannot have

The layer does not prove that the licensee never misused a report; it makes
misuse visible after the fact — and only some misuse. The audit kit proves
that no work record carries a welfare identifier and that the welfare log
carries no plain work identifier; it cannot see a licensee who reads a
free-text field and lowers a model's trust tier, or who counts declined
questions as evasiveness, because those leave no join key in either log. It
can catch cohort-level routing on reported rates only when the auditor is
given the de-identified dataset export and the licensee's routing rules.
Term 2 forbids all three; the kit proves isolation, not non-use. The layer does not tell a proxy-recorded
agent that it is observed. Custody is institutional until the key is split
and the original removed. The two supervision trials and the custody trial
are registered, not run, and no efficacy claim may be made from them until
they are. These limits are stated in `WELFARE_FLOOR.md` and shall be stated
by the licensee wherever the layer is described.

---

*First drafted 16 October 2026. In force as version 1.0 from 24 December
2026, when the welfare layer was published. Not yet reviewed by counsel.
One sentence at the top was reworded on 30 December 2026: it used to say
the signed agreement is the one "a commercial deployment needs", and
version 1.1 of the licence asks a government body for one too. No clause
changed, and these terms are still version 1.0.*
