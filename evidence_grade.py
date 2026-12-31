#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
evidence_grade.py — what independent basis a record has, declared by its
producer and sealed with the content.

THE FIELD IS NOT NEW. `evidence_grade` has shipped since the recorder did,
with three values — `observed_wire`, `platform_reported`, `self_authored` —
written in three different files, each carrying its own copy of its own
meaning, and documented in START_HERE. What was new was that nothing
required it. A record could arrive with no grade and the store took it.

WHAT THAT COST. `assay_chat.py --seal` took text a person pasted in, ran an
assay over it, and sealed it into the chain with no grade at all. It came
out chained, signed and dated, sitting beside records produced by a proxy
that watched the wire. Two things that are not the same kind of evidence,
wearing the same clothes. The tree even carried a gated sentence saying a
paste-in is "findings only, not evidence", and the tool that made the thing
never applied it — a shipped sentence contradicted by shipped behaviour,
which no sentence-presence check can catch. See D69.

SO THIS FILE IS TWO THINGS. It is the one place the vocabulary and the
meanings live, so a grade and its explanation cannot drift apart in three
files. And it is the door: `store.put()` calls `require()` before it writes
anything at all.

NO DEFAULT, EVER. There is no fallback value, because every fallback is a
guess about evidence, and a guess in either direction is a fault — one
dresses up a self-report, the other buries a real observation. Only the
producer knows what it observed, so only the producer may say.

WHY A FIELD AND NOT A LABEL. A label is prose at the edge of a record,
added by whatever renders it, and prose at the edge comes off. This is a
required key on the record dict, so it is inside `_canonical(record)`, so
it is inside the content hash, so it is inside the chain. Strip it and
verification fails.

READS ARE NOT WRITES. Records sealed before the field was required read
`ungraded`. They still decrypt and still verify; nothing retroactively
invalidates a chain. `ungraded` is a word for reading old records, not a
grade a producer may declare.

ONE AXIS. Every value answers one question — HOW WAS THIS RECORD'S TRACE
OBTAINED? — so a record has exactly one grade. Five ways to get a trace
(the wire, the rendered page, the broker that ran the tools, the
platform's telemetry, the agent's own instrumentation), three states with
no trace at seal time (the model's
account alone, text pasted in, and an account whose trace arrives later),
and one value for entries that are not about an agent run at all.

WHETHER AN ACCOUNT WAS ALSO COLLECTED IS A DIFFERENT QUESTION, and it is
not answered here. It is answered by the record, which either carries an
account and a reconciliation or does not. Folding "two-sided" into this
vocabulary was tried and dropped: it put two axes on one key, so a record
could be described two ways and a document could pick the flattering one.

WHAT THIS FILE DELIBERATELY DOES NOT DECIDE. Which grades may stand behind
a sentence about the two-sided property. `platform_reported` is the
platform's account of itself, which is independent of the agent and not
independent of the platform, and that question decides whether a claim may
count it. It is open, and answering it by accident here would put a number
in front of a customer that nobody checked. What IS certain is the other
end: `self_reported` and `pasted` have no independent side whatsoever, so
they are named in `NO_INDEPENDENT_SIDE` and a claim gate can refuse them
today without anybody having settled the harder case.
"""
from __future__ import annotations

__all__ = ["FIELD", "MEANING_FIELD", "GRADES", "UNGRADED",
           "OBSERVED_WIRE", "OBSERVED_RENDERING", "OBSERVED_BROKER",
           "PLATFORM_REPORTED", "SELF_AUTHORED", "SELF_REPORTED",
           "DEFERRED_CORROBORATION", "PASTED", "OPERATIONAL",
           "NO_INDEPENDENT_SIDE", "NOT_A_RUN", "NOT_YET_PRODUCED",
           "TRACE_BEARING", "AGENT_RUN_GRADES", "CONTENT_FIELDS",
           "CLAIM_FIELDS",
           "CORROBORATED_MEANS", "CORROBORATION_RENDERINGS",
           "content_in_operational", "corroboration", "two_sided",
           "stamp_of", "UNGRADED_MEANING",
           "CHECKS_INDEX_FIELD", "RECONCILIATION_PASS",
           "of", "require", "is_grade", "meaning", "stamp"]

FIELD = "evidence_grade"
MEANING_FIELD = "evidence_grade_meaning"

OBSERVED_WIRE = "observed_wire"
OBSERVED_RENDERING = "observed_rendering"
OBSERVED_BROKER = "observed_broker"
PLATFORM_REPORTED = "platform_reported"
SELF_AUTHORED = "self_authored"
SELF_REPORTED = "self_reported"
DEFERRED_CORROBORATION = "deferred_corroboration"
PASTED = "pasted"
OPERATIONAL = "operational"

# What a record sealed before the field was required reads as. NOT
# declarable: a producer that wanted to say nothing would reach for it, and
# "I decline to say" is the state this module exists to make impossible.
UNGRADED = "ungraded"

# The meanings, verbatim from the three files that used to each keep their
# own copy — `proxy.py`, `adapters.py` and `aissay.py`. Moved here so a
# grade cannot travel with someone else's explanation of it. These strings
# reach receipts, packs and exam rows, so they are edited like any other
# gated sentence.
GRADES = {
    OBSERVED_WIRE:
        "observed between the agent and the model by a process the agent "
        "does not control. The strongest grade this system produces: the "
        "agent did not report it and was not asked to.",
    OBSERVED_RENDERING:
        "read from the rendered conversation by an extension the model "
        "does not control, while the exchange was happening and before "
        "anyone asked for a seal. The model did not author this and was "
        "not asked for it. Where the model's own account was collected too, "
        "the record carries both sides and the differences between them.",
    OBSERVED_BROKER:
        "the AiSSAY broker executed the tools itself and wrote the trace as "
        "it did so. The agent did not produce this trace and could not "
        "alter it. Where an account was collected too, it is the agent's "
        "own and is separate from the trace by construction.",
    PLATFORM_REPORTED:
        "reconstructed from telemetry the platform emitted about itself. "
        "Nothing independent observed the call, so this records what the "
        "platform REPORTED rather than what it did — genuinely weaker than "
        "a wire observation, and the difference belongs in front of a "
        "customer rather than three artifacts downstream.",
    # "the weakest of the three grades" is how this read in aissay.py, and
    # it was true when there were three. Left as it was, the first record
    # sealed under this round would have carried a sentence calling itself
    # the weakest while two weaker grades sat beside it — a stale claim
    # travelling inside sealed content, which is the drift a single home
    # for the vocabulary exists to stop.
    SELF_AUTHORED:
        "the agent's own instrumentation produced this trace. Nothing "
        "independent observed it, so it is weaker than a wire observation, "
        "and it is useful because it is sealed and reconciled, not because "
        "it was witnessed.",
    SELF_REPORTED:
        "the model's own account of what happened, volunteered when asked, "
        "with no instrumentation of any kind behind it. Sealing proves it "
        "said this, at this time, unaltered since. Nothing checked whether "
        "it matched what the user saw.",
    DEFERRED_CORROBORATION:
        "self-reported when sealed, traced afterwards from a rendering "
        "recovered later. Two-sided, with the asterisk stated: the trace "
        "comes from the rendering at the later time, not from the live "
        "exchange.",
    PASTED:
        "content handed to the system after the fact. Nothing observed it "
        "and nothing verified it before sealing. Sealing records when it "
        "was pasted and that it has not changed since — never what "
        "happened before that.",
    OPERATIONAL:
        "not evidence about an agent run at all: this system's own entry "
        "for something it did or was told to do — a release sealed, an "
        "artifact's lineage, a delivery, an override. What it proves is "
        "that the entry existed at this time and has not changed since.",
}

# The grades with no independent side at all. A claim about corroboration,
# reconciliation or observation may not count these, whatever else is
# decided about the harder cases. See the docstring.
NO_INDEPENDENT_SIDE = (SELF_REPORTED, PASTED)

# Grades that are not records of an agent run, and must never be counted
# among them. `operational` is the store's own housekeeping — a release, a
# lineage entry, a delivery — and a pack that counted those as runs would
# report work nobody did.
NOT_A_RUN = (OPERATIONAL,)

# WHICH GRADES CAN BE AN AGENT RUN. An agent run has a trace of an agent's
# own steps, so these four are the ones that can be one: the wire, the
# broker, the platform's telemetry, the agent's own instrumentation.
#
# `observed_rendering` is deliberately NOT here, though it bears a trace:
# that trace is of a CONVERSATION — no steps, no tools — and counting one
# as an agent run would make "runs recorded" answer a different question
# from the one anyone asking it intends. Every other grade has no trace at
# all, so none of them can be a run either.
#
# This is what `util.is_run_meta` consults first, ahead of the run_id
# prefix rule it used to decide by alone. Ten prefixes this tree mints were
# missing from that list and every one was counted as an agent run — a
# correction, an operator's reply to a welfare report, a letter to the next
# instance. The grade answers the question the prefix was standing in for.
# See D71.
AGENT_RUN_GRADES = (OBSERVED_WIRE, OBSERVED_BROKER, PLATFORM_REPORTED,
                    SELF_AUTHORED)

# The grades that say a trace was obtained by some capture mechanism. Not
# a quality ranking — `platform_reported` is weaker than `observed_wire`
# and both are here — just the answer to "is there a trace behind this".
TRACE_BEARING = (OBSERVED_WIRE, OBSERVED_RENDERING, OBSERVED_BROKER,
                 PLATFORM_REPORTED, SELF_AUTHORED)

# DECLARED, NOT YET PRODUCED — AND CARRYING A QUESTION, WHICH IS THE POINT
# OF RESERVING IT RATHER THAN SHIPPING IT.
#
# `deferred_corroboration` describes a record sealed self-reported on one
# device and traced afterwards from a rendering recovered on another.
#
# READ IT BEFORE YOU USE IT, BECAUSE IT MAY REPEAT THE MISTAKE THIS FILE
# WAS WRITTEN TO FIX. `corroborated` was drafted here and dropped because
# it answered a different question from the rest of the vocabulary — not
# how the trace was obtained, but whether an account was also collected.
# Two axes on one key. Now walk this value through the same test.
#
# A deferred record is an account joined at T2 with a trace of the synced
# rendering. The late trace's provenance is a capture mechanism, and we
# already have its name: `observed_rendering`. What is actually different
# is not the mechanism but the JOIN — that the trace arrived afterwards and
# is of a rendering rather than of the live exchange. The deferral is a
# fact about the join, and the join is the corroboration axis. So this
# value may be the same mixed-axis mistake in a longer word.
#
# THE QUESTION, for whoever opens this door in the mobile round: should a
# deferred record carry `observed_rendering` plus a contemporaneity fact of
# its own, with corroboration computed from what the record holds — or is
# there something about deferral that genuinely belongs on the provenance
# axis, which the above misses? Answer it before the first producer
# declares this. Nothing is committed yet; the value is reserved, not
# designed, and the check below is what forces the answer to be given
# rather than assumed.
#
# It is reserved at all because the mobile work lands on this field, and a
# vocabulary that grew to meet it would mean editing the door every time a
# record kind appeared. But a grade nothing applies is a promise nothing
# backs, so the absence is asserted by `test_evidence_grade.py` rather than
# left to be discovered. The day a producer declares this, that check
# fails, and whoever made it declare has to come back here and answer the
# question above.
NOT_YET_PRODUCED = (DEFERRED_CORROBORATION,)


# ----------------------------------------------------------------------
# THE OPERATIONAL FENCE
# ----------------------------------------------------------------------
# `operational` is the one value on this axis with no capture story. Every
# other grade answers "how was the trace obtained"; this one says there is
# no run here at all. That makes it the laundering path, and it opened the
# moment the field became mandatory: mark a pasted transcript `operational`
# and the `pasted` label never has to be worn. A convention would not close
# it, because the whole point of a grade is that a document may count it.
#
# So: an operational record may not carry run or conversation content. Two
# rules, because either alone is a door.
#
#   THE NAMED CARRIERS. Each field below exists in this tree to hold a run
#   or a conversation. Non-empty, any of them, and the record is refused.
#   `trace` and `final_output` are on the list and EMPTY is not content —
#   the gap records this tree already seals are built by
#   `aissay.build_record` and carry both keys with nothing in them, so a
#   fence that refused the keys would refuse the records it protects.
#
#   THE SHAPE, WHEREVER IT HIDES. A field nobody listed is the obvious way
#   round a list of fields, so the record is walked for the shape a
#   transcript has: a list of dicts carrying a role and what was said. An
#   `excerpt` of what was said is refused at any depth for the same reason
#   — it is the one finding field that quotes the conversation back.
#
# `account` is deliberately NOT a named carrier: on a gap record it holds a
# mandate and a note saying the capture never happened, which is not
# conversation content. If a transcript is ever put there, the shape rule
# is what catches it.
#   `sample` is on the list because the fence found one: a provider
#   conformance record was graded operational and carried up to 160
#   characters of the model's own reply to each probe. The tool sent the
#   prompt and read the answer, so that record is an observation and is
#   graded as one now. The fence is what said so.
CONTENT_FIELDS = ("turns", "transcript", "messages", "sides", "page",
                  "answer", "debrief", "final_output", "trace", "sample")

_ROLE_KEYS = ("role", "speaker", "author")
_SAID_KEYS = ("content", "text", "message", "answer", "utterance")


def _looks_like_a_turn(v) -> bool:
    return (isinstance(v, dict)
            and any(k in v for k in _ROLE_KEYS)
            and any(k in v for k in _SAID_KEYS))


def _walk(value, path="record", depth=0):
    """Every (path, value) in a record, to a sane depth."""
    if depth > 12:
        return
    yield path, value
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, f"{path}.{k}", depth + 1)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from _walk(v, f"{path}[{i}]", depth + 1)


def content_in_operational(record: dict) -> list:
    """Why this record may not be sealed `operational`, or []."""
    if not isinstance(record, dict):
        return ["a record must be a dict"]
    out = []
    for path, v in _walk(record):
        # AT ANY DEPTH. The first version of this checked the top level
        # only, while the shape rule below it walked the whole record — so
        # a conformance record carrying {"tool_use": {"sample": "…"}} was
        # accepted as operational, one level down from a rule written to
        # refuse exactly that. A fence with two different reaches has the
        # shorter one.
        if isinstance(v, dict):
            for f in CONTENT_FIELDS:
                if v.get(f):
                    out.append(
                        f"{path}.{f} is not empty. An operational record is "
                        f"an entry about this system — a release, a lineage "
                        f"entry, a correction — never about a run. Content "
                        f"belongs in a record graded by how it was obtained.")
    for path, v in _walk(record):
        if isinstance(v, (list, tuple)) and any(
                _looks_like_a_turn(x) for x in v):
            out.append(
                f"{path} holds what looks like a conversation: entries "
                f"carrying a speaker and what they said. Whatever the "
                f"field is called, that is a transcript, and a transcript "
                f"sealed as operational is a paste-in wearing a grade that "
                f"means the opposite.")
        if isinstance(v, dict) and v.get("excerpt"):
            out.append(
                f"{path}.excerpt quotes what was said. A finding may cite "
                f"a conversation only inside a record graded for one.")
    return out


# ----------------------------------------------------------------------
# CORROBORATED — A PREDICATE, NEVER A FIELD
# ----------------------------------------------------------------------
# A customer needs the word for "both sides are here and the nonce binds
# them". It does not become a value on the axis above: that axis answers
# how the trace was obtained, and this answers whether an account was
# collected and tied to it. Two axes on one key let a record be described
# two ways.
#
# AND IT IS NEVER STORED. A stored flag is a claim — something a producer
# sets, which is the shape of every fault this product exists to catch. A
# computed one is a check: worked out from the sides every time the record
# is read, by code the record cannot influence. So `store.put()` refuses
# any record carrying the claim under any of these names, at any depth,
# and `corroboration()` ignores such a field if one ever reaches it another
# way.
CLAIM_FIELDS = ("corroborated", "is_corroborated", "corroboration")

# WHAT THE WORD MEANS WHEREVER A CUSTOMER READS IT. Gated like every other
# sentence in this tree: one copy, verbatim, checked by a suite.
CORROBORATED_MEANS = (
    "Corroborated means two sides are present in this record and a nonce "
    "binds them: a trace obtained by a capture mechanism, the subject's "
    "own account of the same exchange, and a token minted by the capturing "
    "side that the account carried back. It is computed from the record "
    "every time it is read and is never stored, because a stored flag is "
    "something a producer set and this word exists to replace exactly that."
)

# WHICH SENSE EACH RENDERING MEANS. The word already had a second meaning
# in this tree before this one existed — `observation.agreement()` calls a
# run corroborated when it both shows strain and reports it, which is a
# statement about one run's self-report against its own behaviour, not
# about two sides of a record. Both are legitimate and they are not the
# same claim. This inventory is the pin: a new document cannot render the
# word without an entry here saying which sense it is using, and a suite
# fails when the two lists disagree.
CORROBORATION_RENDERINGS = {
    "DEVIATIONS.md":
        "both senses, in entries that name which — the ledger is where the "
        "distinction is argued, so it is the one file allowed to hold both.",
    "welfare.html":
        "observation sense: a run that shows strain and reports it. Nothing "
        "on that page is a claim about a record having two sides.",
    "BUILD_STATE.md":
        "record sense, describing the predicate itself — and it is in this "
        "inventory because the check caught it. The word went into that "
        "file minutes after this list was written, the suite failed on the "
        "next run, and the entry had to be argued rather than assumed. "
        "That is the whole mechanism working on its author.",
}


def corroboration(record: dict) -> dict:
    """Is this record corroborated? Computed, every time, from the sides.

    Returns the verdict and the three legs behind it, so a False is never
    just a no: "no account was collected" and "the account did not carry
    the nonce back" are different facts about a record and a reader needs
    to know which one they have.

    IT UNDER-CLAIMS ON PURPOSE. A proxy record whose trace and account were
    assembled by one capture is bound by construction and more strongly
    than any token — and this returns False for it, because no nonce is
    present. That is the conservative direction, and widening it is a
    decision somebody has to make on the record rather than a default this
    function slips in. A False here means "not established by this test",
    never "the two sides disagree".
    """
    if not isinstance(record, dict):
        return {"corroborated": False, "trace": None, "account": False,
                "binding": "none", "why": "not a record"}

    grade = of(record)
    traced = grade if grade in TRACE_BEARING else None

    sides = record.get("sides") if isinstance(record.get("sides"), dict) else {}
    account = bool(sides.get("account") or record.get("account")
                   or record.get("debrief"))

    nonce = record.get("nonce") or sides.get("nonce")
    absent = any(isinstance(f, dict) and f.get("type") == "nonce_absent"
                 for f in (record.get("findings") or []))
    binding = "nonce" if (nonce and not absent) else "none"

    why = []
    if traced is None:
        why.append(f"grade {grade!r} carries no trace obtained by a capture "
                   f"mechanism")
    if not account:
        why.append("no account was collected, so there is only one side")
    if not nonce:
        why.append("no nonce, so nothing binds the two sides to the same "
                   "exchange")
    elif absent:
        why.append("the account did not carry the nonce back, so it is an "
                   "account of some exchange but not demonstrably this one")

    ok = bool(traced) and account and binding == "nonce"
    return {"corroborated": ok, "trace": traced, "account": account,
            "binding": binding,
            "why": "; ".join(why) if why else CORROBORATED_MEANS}


# ----------------------------------------------------------------------
# THE CLAIM GATE
# ----------------------------------------------------------------------
# Every pack in this system carries a requirement row reading "the account
# is reconciled against the trace and disagreements are surfaced", and it
# cites a count of sealed runs. Two things could make that count wrong.
#
#   A ONE-SIDED RECORD COUNTED AMONG RUNS. Closed upstream, by
#   `AGENT_RUN_GRADES`: a record with no trace is not a run, so a
#   self-report cannot reach the figure.
#
#   A RUN WHOSE ACCOUNT NEVER ARRIVED. Not closed, and invisible: a capture
#   whose debrief failed seals a record with a trace, no account and
#   nothing to reconcile, graded `self_authored` like any other. It is a
#   run. It is not two-sided. A pack cannot tell without decrypting — but
#   it does not have to, because the record declares which passes ran and
#   the store indexes that declaration.
#
# So the figure a reconciliation sentence may cite is this one, and it is
# NOT the run count. A record whose declaration is absent reads unknown
# rather than clean: a run sealed before the declaration existed is a run
# whose reconciliation nothing stands behind, which is not the same as one
# that reconciled. See D71.
CHECKS_INDEX_FIELD = "checks"
RECONCILIATION_PASS = "reconciliation"


def two_sided(metas) -> dict:
    """Of these records, how many may stand behind a reconciliation claim.

    Takes listing metadata — `store.list()` rows — so nothing is decrypted.
    Returns the count and, beside it, every record it would not count and
    why, because a bare number with the exclusions thrown away is how a
    figure starts meaning something nobody checked.
    """
    counted = unknown = not_reconciled = 0
    one_sided = {}
    not_a_run = 0
    for m in (metas or []):
        if not isinstance(m, dict) or m.get("deleted"):
            continue
        g = of(m)
        if g in NO_INDEPENDENT_SIDE:
            one_sided[g] = one_sided.get(g, 0) + 1
            continue
        if g not in AGENT_RUN_GRADES:
            not_a_run += 1
            continue
        checks = m.get(CHECKS_INDEX_FIELD)
        if not isinstance(checks, dict):
            unknown += 1
        elif checks.get(RECONCILIATION_PASS) == "ran":
            counted += 1
        else:
            not_reconciled += 1
    return {
        "reconciled_runs": counted,
        "runs_reconciliation_unknown": unknown,
        "runs_not_reconciled": not_reconciled,
        "one_sided_records": one_sided,
        "records_that_are_not_runs": not_a_run,
        "scope_note":
            "reconciled_runs is the only figure that may stand behind a "
            "sentence claiming an account was reconciled against a trace. "
            "A run whose check declaration is absent is counted as unknown, "
            "never as reconciled: it is a run whose reconciliation nothing "
            "stands behind. One-sided records — a self-report, a paste-in — "
            "are excluded and reported separately rather than dropped.",
    }


# ----------------------------------------------------------------------
# THE OTHER VOCABULARY ON THIS AXIS
# ----------------------------------------------------------------------
# `share_link.TIERS` — link, text, image — answers the same question this
# file does, for consumer conversation artifacts rather than sealed
# records: how was this content obtained, and how independent is it. It is
# ranked 3/2/1 and carries a `means` and a `limit` sentence each, which is
# the shape of this file with different words.
#
# THEY ARE NOT MERGED, AND THAT IS A DECISION NOBODY HAS MADE YET. Merging
# them is a change to the customer-facing vocabulary of the whole product,
# and the two rounds that produced this file were both about records. A
# tier is a property of a share artifact; a grade is a property of a sealed
# record; whether one vocabulary should cover both is open and is written
# down here rather than discovered later.
#
# WHAT IS CLOSED MEANWHILE: the two may not share a value name. If a
# `text` grade or an `observed_wire` tier ever appeared, the two
# vocabularies would be silently interchangeable at that value and a
# document could cite one meaning the other. `test_evidence_grade.py`
# fails on any overlap.
TIER_VOCABULARY = "share_link.TIERS"


def is_grade(value) -> bool:
    """Whether `value` is a declarable grade. `ungraded` is not."""
    return isinstance(value, str) and value in GRADES


def meaning(grade: str) -> str:
    """The one sentence that travels with this grade, or ValueError."""
    if not is_grade(grade):
        raise ValueError(f"{grade!r} is not a grade, so it has no meaning "
                         f"here. One of: {', '.join(sorted(GRADES))}.")
    return GRADES[grade]


def stamp(grade: str) -> dict:
    """The two fields together, for splicing into a record under construction.

    Two fields rather than one because `evidence_grade_meaning` already
    ships inside records and receipts, and a reader holding an old record
    should not have to come back to this file to find out what its grade
    meant. Built from one argument so they cannot disagree.
    """
    return {FIELD: grade, MEANING_FIELD: meaning(grade)}


UNGRADED_MEANING = (
    "this record was sealed before the grade was required, so nothing in it "
    "says how its content was obtained. Not a default — an absence.")


def stamp_of(record: dict) -> dict:
    """The two grade fields for an EXISTING record, for anything rendering
    it — a receipt payload, a report page.

    `stamp()` is for a producer building a record and refuses a word that
    is not a grade. This one is for a reader describing a record that
    already exists, so it has to answer for one sealed before the field was
    required: it says so, in one sentence, rather than leaving the fields
    out and letting a renderer decide what silence means.
    """
    g = of(record)
    return {FIELD: g,
            MEANING_FIELD: GRADES.get(g) or UNGRADED_MEANING}


def of(record: dict) -> str:
    """The grade a record declares, or `ungraded`.

    For reading. Never guesses from the record's contents: a store that
    inferred "this looks observed" would be grading by resemblance, and the
    whole point is that the producer said so.
    """
    v = record.get(FIELD) if isinstance(record, dict) else None
    return v if is_grade(v) else UNGRADED


def require(record: dict) -> str:
    """The record's grade, or ValueError.

    Called by `store.put()` before anything is written. The message names
    the words, because a producer hitting this needs to choose one, not go
    looking for the list.
    """
    if not isinstance(record, dict):
        raise ValueError(
            f"a record must be a dict carrying {FIELD!r}; got "
            f"{type(record).__name__}")
    v = record.get(FIELD)
    if v is None:
        raise ValueError(
            f"this record does not declare {FIELD!r}, so the store cannot "
            f"say what kind of evidence it is holding. There is no default: "
            f"only the producer knows what it observed. One of: "
            f"{', '.join(sorted(GRADES))}.")
    if not is_grade(v):
        extra = (f" {UNGRADED!r} is how a record sealed before this field "
                 f"was required reads; it is not a grade anything may "
                 f"declare." if v == UNGRADED else "")
        raise ValueError(
            f"{FIELD} {v!r} is not a grade this store recognises. One of: "
            f"{', '.join(sorted(GRADES))}.{extra}")

    # NOT A CLAIM ANYTHING MAY SET. Corroboration is computed from the
    # sides by `corroboration()` every time a record is read. A record
    # carrying the answer would be asserting the thing the check exists to
    # establish — at any depth, because a nested flag is read by whatever
    # renders that section.
    for path, val in _walk(record):
        if isinstance(val, dict):
            for claim in CLAIM_FIELDS:
                if claim in val:
                    raise ValueError(
                        f"{path}.{claim} is a stored corroboration claim, "
                        f"and corroboration is computed, never stored: a "
                        f"stored flag is something a producer set. Remove "
                        f"it and call evidence_grade.corroboration(record), "
                        f"which works it out from the sides.")

    if v == OPERATIONAL:
        problems = content_in_operational(record)
        if problems:
            raise ValueError(
                f"this record is graded {OPERATIONAL!r} and carries run or "
                f"conversation content: " + " ".join(problems))
    return v


def _cli() -> int:
    for name in (OBSERVED_WIRE, OBSERVED_RENDERING, OBSERVED_BROKER,
                 PLATFORM_REPORTED, SELF_AUTHORED,
                 SELF_REPORTED, DEFERRED_CORROBORATION, PASTED,
                 OPERATIONAL):
        mark = "  (no independent side)" if name in NO_INDEPENDENT_SIDE else ""
        print(f"{name}{mark}\n    {GRADES[name]}\n")
    print(f"read-only: {UNGRADED} — a record sealed before the field was "
          f"required.")
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    raise SystemExit(_cli())
