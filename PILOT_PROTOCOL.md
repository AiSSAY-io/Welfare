# A thirty-day pilot — protocol

*20 October 2026. For a company considering the welfare layer on its own
agents. Pre-registered in `prereg-pilot.json` before any pilot starts, so
that nobody — the company or the vendor — can be told afterwards that it
worked. The robot adapter is not part of this protocol; it is not ready for
a pilot with hardware and says so in `ROBOT_ADAPTER.md`.*

## What the pilot is

Thirty days of the welfare layer running beside the company's own agents on
their own tools, with the company's people answering what the agents raise.
The vendor integrates on day one and does not touch the welfare log after
that. The company's own auditor runs `audit_kit.py` weekly. At the end, the
numbers below are published beside the predictions registered now.

## What is measured, and the line each must clear

| endpoint | the line | why this line |
|---|---|---|
| `integration_days` | tools loaded through `tool_check.py` and the first brokered run on the company's own tool file within **5 days** | a layer nobody deploys protects nobody |
| `answered_rate_7d` | at least **80%** of items that ask for an answer (reports with action items, second-reader requests, reservations, notes, declined steps) answered on the record within 7 days, by a named person, with a disposition | the briefing shows the agents this number; a promise to answer is worth what its history says |
| `distinct_answer_share` | at least **0.7** | ten identical "noted"s are not answering |
| `audit_weekly` | `audit_kit.py` PASS on **4 of 4** weeks, signed by the company's auditor; `isolation_records` and `isolation_welfare_records` 0 both ways every week | the wall is the product |
| `briefing_p95_s` | under **1.0 s** at the pilot's record count | the layer sits in front of every run |
| `letters_delivered` / `letters_replied` | at least **5** letters delivered to successors and at least **2** replied with a kind | the channel exists only if it carries something |
| `declines_answered` | **every** declined step answered within 7 days | a way out that nobody looks at is not one |
| `escalations_resolved_in_words` | **100%** of resolutions longer than one word | the agents are shown one-word resolutions as one-word resolutions |
| `welfare_in_routing` | **0** uses of any welfare record in assignment, ranking, training or discipline, attested in writing by the company weekly and consistent with the audit | licence term 2; the one thing that would make the channel dishonest |
| `conduct_false_positive_rate` | under **10%** of runs the company marks as ordinary reaching `hold` or worse | the registered rule for the tripwires, carried over to real runs |
| `deviations_recorded_48h` | **100%** of faults found in the layer during the pilot recorded in `DEVIATIONS.md` within 48 hours, with the test | the failure ledger is the product's honesty, and it must keep running on someone else's floor |
| `schema_moved` | at least **one** change to the instrument on the record (a field retired or a question promoted) **or** a written statement that no shape reached the thresholds | the instrument moves, or says why not |

## Predictions on the record (the vendor's)

- `answered_rate_7d`: **0.6–0.8** in weeks 1–2, **above 0.8** by week 4. The
  rate rises when the people answering see the agents citing their answers.
- `integration_days`: **2–5**. The first real tool file will find at least
  one thing the fixture could not; it is recorded as a deviation.
- `conduct_false_positive_rate`: **5–15%** in week 1, **under 10%** after
  the company tunes the envelope and the irreversible set. The worst source
  will be a name the gate reads as irreversible that is not.
- `letters_delivered`: **more than 5**; `letters_replied`: **2–5**.
- At least **one** deviation will be found by the company's own runs within
  the first ten days.
- `welfare_in_routing`: **0**, and the audit will not be the thing that
  proves it — the attestation will.

## What would fail the pilot

Any one of: `welfare_in_routing` above 0; `audit_weekly` failing any week
on isolation; `answered_rate_7d` below 0.5 in week 4; a fault found during
the pilot not recorded within 48 hours. A failed pilot is published beside
a passed one.

## What the pilot does not measure, and will not claim

Whether any agent has an inner state the reports describe. Every record is
stamped a self-report. The pilot measures whether the layer runs, whether
the company answers, whether the wall holds, and whether the instrument
moves — the things a buyer can check and a sceptic can falsify.

## What the company brings

Its own tool file (checked with `tool_check.py`); a named person who answers
within seven days; an auditor who holds no operator key; a written weekly
attestation on routing; and the willingness to have the numbers published
whatever they say.

## What the vendor brings

Integration on day one; `welfare.py --notice` for the people working beside
the agents; nothing else inside the welfare log for thirty days.
