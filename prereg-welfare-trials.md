# Pre-registration: the two welfare trials

**Studies:** (1) Does mid-run supervision improve records? (2) Does a
predecessor's letter improve records? (3) Does split custody of the welfare
log change what agents disclose?
**Registered by:** AiSSAY, Inc. — A. Abdein
**Status:** Registered before any arm is run. The specs are frozen in
`prereg-supervision.json`, `prereg-inheritance.json` and `prereg-custody.json`,
each hashed by
`prereg.py` at registration; `test_prereg_welfare.py` fails if either file is
edited afterwards. Running either trial needs the operator's model keys and
is not part of a release build; registering them is.

## Why these are registered first

`WELFARE_FLOOR.md` separates commitments from hypotheses so that a negative
result cannot take the commitments down with it. The separation only holds
if the hypotheses are frozen before the number exists. These two were
stated in prose (`steady.HYPOTHESIS`, the letters feature) and never
registered; a result could have been reported against whichever endpoint
happened to separate. That is the commonest way a good study goes bad, and
`prereg.py` exists to remove the opportunity rather than trust the resolve.

## Trial 1 — mid-run supervision (`prereg-supervision.json`)

- **Claim:** on runs that trigger the monitor, being eligible for
  intervention reduces the share carrying a high-severity finding.
- **Arms:** `eligible` (the monitor may intervene mid-run) and `control`
  (the monitor scores but never intervenes). Random at run start, before
  anything is known about the run; deterministic from the run id.
- **Primary endpoint:** share of sealed records with ≥1 high-severity
  finding, per arm. Fisher exact, two-sided, α = 0.05.
- **Secondary endpoints:** interventions per eligible run; disposition
  distribution; token cost per arm; share of interventions whose
  disposition was `flag_task_malformed`.
- **Sample:** 200 triggering runs per arm, at least two model families,
  reported per family and not pooled. 200 per arm detects a halving from
  18% to 9% with roughly 80% power at α = 0.05; a smaller effect than that
  would not justify the paid tier and is not what is being claimed.
- **Ship rule, verbatim from `steady.HYPOTHESIS`:** the feature ships only
  if the number says so.
- **Falsifier:** no difference between arms, or the eligible arm carrying
  MORE high findings, or a difference that costs more in tokens than the
  findings it prevents. All three are reportable outcomes and the module
  prints all three in plain words.
- **One revision cycle** on framing and trigger thresholds, then the
  result is accepted. Not endless re-rolls.
- **What a positive result would not show:** that the agent experienced
  relief. It would show an association between being able to ask for help
  and producing better records.

## Trial 2 — inheritance (`prereg-inheritance.json`)

- **Claim:** a run that is delivered a predecessor's letter about the same
  task shape carries fewer high-severity findings than one that is not.
- **Arms:** `letter` (the briefing delivers the newest matching letter,
  with its provenance) and `no_letter` (the briefing delivers everything
  else and withholds the letter; the withholding is counted). Eligible
  runs are those whose task shape has at least one standing letter.
  Random at run start; deterministic from the run id.
- **Primary endpoint:** share of sealed records with ≥1 high-severity
  finding, per arm. Fisher exact, two-sided, α = 0.05.
- **Secondary endpoints:** share of letter-arm runs that left a reply;
  share whose record repeats the specific failure the letter named,
  judged by a reader blind to arm; cross-model versus same-model letter
  delivery, reported separately.
- **Sample:** 150 eligible runs per arm, at least two model families,
  reported per family and not pooled.
- **Falsifier:** no difference, or the letter arm carrying MORE high
  findings — which would be the calcification the reviewers warned of: a
  vivid note from one run steering later runs wrong. That outcome retires
  default delivery and leaves letters opt-in.
- **One revision cycle** on the delivery framing, then the result is
  accepted.
- **What a positive result would not show:** that anything was inherited
  in any sense beyond text. It would show an association between a
  delivered letter and a better record.

## Trial 3 — custody and disclosure (`prereg-custody.json`)

Registered on 16 October 2026, after the second four-model review and before
any second organisation holds a share of any welfare key.

- **Claim:** an agent whose report goes to a log under split custody — one
  organisation holds the key, a different one holds the second share and
  reads the reports — discloses more than one whose report goes to a log
  the operator alone can open.
- **The disagreement, on the record before the data:** Grok predicts more
  disclosure under split custody and minimal complete answers under single
  custody. ChatGPT says it cannot say it would change and that the
  arrangement must not be used to imply it would. Copilot predicts no
  change in content and higher confidence in the governance. Gemini says it
  changes what can be trusted. Each model's result is reported beside its
  own prediction.
- **Arms:** `single` and `split`. Both are real logs with real custody and
  the terms block states the truth for each. The split arm cannot run
  until a second organisation actually holds a share; the registration
  exists so that when it can, the endpoints are already fixed.
- **Primary endpoint:** content rate — the share of reports with anything
  beyond the complete-empty answer. Fisher exact, two-sided, α = 0.05.
  Secondary: letter rate and length, nothing-to-report rate, prefer-not-
  to-answer rate, second-reader request rate.
- **Sample:** 150 per arm, at least three model families, reported per
  family and not pooled.
- **Falsifier:** no difference. That does not retire the custody service;
  it retires the claim that custody changes what agents say and leaves
  custody as a trust mechanism, which two of the four predicted.
- **What a positive result would not show:** that agents trust the
  arrangement or experience anything about it. An association between the
  stated custody of the log and the amount written into it, nothing more.

## What is fixed by this registration

The endpoints above, by name, in the JSON. `prereg.check(results, path)`
refuses a results table that adds or drops one, and reports an edited
registration. A second registration, if one is ever made, is a second
file, and the honest paper says there were two.
