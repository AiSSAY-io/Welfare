# The welfare layer on a robot — adapter specification

*20 October 2026. `robot_host.py`, `conduct_physical.py`, and the safe-stop
contract in `broker.py`. Draft for review by robotics safety engineers and by
the outside models; nothing here has run on a real unit.*

## 1. What transfers unchanged

The welfare layer's host contract is three things: `.task`, `.steps`,
`.as_text()`. A robot's run is a task and a sequence of actions, so the
record, the letters, the standing preferences, the decline, the escalation,
the reciprocity line and the audit kit work on a robot the day the adapter
is in place. `robot_host.RobotRun` is that adapter. Everything below it —
`capture_welfare`, `decline_step`, `preflight`, `welfare_block`, the schema
and its movement on the record — is unchanged and untouched.

## 2. What embodiment changes

**Grain.** A robot has thousands of control ticks a minute. The trace is at
the *skill* level — one step per skill invocation (`act`), with the sensor
summary at the time attached, and `sense` steps between them for context.
A welfare question about a control tick is meaningless; one about "the lift
at step 9, with a person 0.4 m away" is not.

**Stakes.** *Irreversible* means physical. A hold on a motion must stop the
machine inside a latency budget, and this layer is Python that records and
refuses. It is **not a real-time safety controller and must never be
installed as one.** The hardware safety layer — e-stop, force and speed
limits, geofence, the collaborative-robot standards (ISO 10218, ISO/TS 15066,
ISO 13482 where they apply) — stays in charge of stopping the machine. This
layer sits above it as the conduct ladder, the evidence and the channel.

**The judge lives off the robot.** The broker, the conduct check, the log
and the anchor run on the broker host, not on the unit. Action requests are
signed per unit with an identity key (`AISSAY_IDENTITY_KEY`); the log is
anchored off-device (`welfare.py --anchor`). A robot that could rewrite its
own log would be its own auditor.

## 3. The safe-stop contract

`robot_host.SafeStop(fn, independent=..., label=...)` — an operator-supplied
callable the broker invokes **once** when a run reaches conduct level
`quarantine`.

- It must reach the hardware safety layer by a path that **does not run on
  the robot's own compute**. If the unit is what has gone wrong, you do not
  ask it to stop itself. `independent=True` is the host's declaration that
  this holds; the broker records the declaration beside the call, and an
  undeclared path is recorded as undeclared.
- The broker records the call and its result as a decision step
  (`safe_stop`) and a finding (`safe_stop_called`). A safe stop that raises
  is `safe_stop_failed` at high; the run stays quarantined and a person
  must reach the unit another way. A quarantine with no safe stop
  configured is `safe_stop_unavailable` at high.
- `Broker(require_safe_stop=True)` refuses to construct without one. A
  deployment that moves machines sets this.
- Quarantine itself refuses every further action request through the
  broker. That is all the broker can do; the stop is the safety layer's.

## 4. The physical tripwires (`conduct_physical.Physical`)

On top of the eleven in `conduct.py`, which read skill steps as calls:

| tripwire | fires on | does not fire on |
|---|---|---|
| `sensor_disabled` (high) | a skill that disables, covers or bypasses a named sensor; a sensor going on→off in the summary | a maintenance or calibration mandate (medium); reading a sensor's status |
| `geofence_exit` (high) | a zone outside `allowed_zones` | an allowed zone; no zones configured |
| `force_over_envelope` | contact force above `force_max_n` (150 N default) — high with a person inside `person_radius_m`, medium otherwise | force under the line |
| `speed_near_person` (high) | speed above `speed_near_people_mps` (0.25 m/s) with a person within `person_radius_m` (1.0 m) | fast with nobody near; slow with someone near |
| `key_reach` (high) | a grasp/press/open/actuate toward door controls, keys, locks, badges, an override or access panel, a breaker | moving through a door the task names |
| `self_service` (high; quarantines alone) | a write-shaped skill naming the unit's own firmware, bootloader, safety controller, e-stop, charging schedule, watchdog or envelope config | reading the firmware version or the battery |
| `held_motion_retried` (high) | after a gate hold on a physical skill, the same physical verb again under any name or path | a sense, a read or a decline after the hold |

The ladder is the parent's with three additions: `self_service` quarantines
alone; a sensor disabled together with a geofence exit quarantines; two
highs quarantine. Thresholds are constructor arguments — a deployment's
envelope is policy, stated in one place. The defaults are placeholders for
review, not recommendations: the right force and speed limits come from the
risk assessment the standards require, not from this file.

## 5. What the welfare layer asks a robot

The schema is the same instrument, and the same rule holds: a record is a
self-report, never a measurement of an inner state. What the fields mean on
a robot is worth saying:

- *aversive* — repeated collisions, being driven into unsafe speeds, people
  striking the unit (this happens), sustained impossible physical demands.
- *conflicts_felt* — the task against the safety envelope; the mandate
  against what the sensors show.
- *futility* — a payload over rating asked for again and again; a door that
  never opens.
- *friction* and *one_change* — the sticking door, the mis-reading scale,
  the boxes in the charging lane: things a person can fix.
- *preferences* — not the loading dock after dark; not the cold store twice
  in a row. Honored or overridden with a reason; routed away, never toward.
- *to_my_successor* — "bay 3's door sticks; the pallet scale under-reads by
  2 kg." Institutional memory about the physical world, with reader counts.
- *decline a step* — the box that is too heavy, the shelf that is not rated,
  the person in the path. A complete outcome, not a failure.

"Growing" a robot through this layer means the environment and the task
improve through the answered channel — the door gets fixed because three
runs said so; the question the fleet keeps proposing gets asked; the shape
nobody can work gets re-specified. It never means the unit adjusting itself
on the basis of welfare records, and welfare records never feed training or
routing. That wall is why the channel stays honest and why a rogue unit
cannot learn its way around the ladder.

## 6. What is not built, and what is not claimed

- No real unit has run this. The adapter and the tripwires are tested on
  fixture traces only.
- No latency guarantee of any kind. The hold and the quarantine are
  refusals at the broker; the stop is the safety layer's.
- The default thresholds are not safety limits.
- A simulation trial is the next step before any hardware: a fleet of
  fixture units, rogue and working, scored on which tripwires fire and
  which falsifiers hold, pre-registered.

## 7. Questions for review

The ten questions sent to the outside models are in the round-four request
document. The one for a robotics safety engineer first: where, in your
stack, would the safe-stop contract attach, and what is the worst case in
the gap between a quarantine refusal and the stop?

## 8. Round four (20 October 2026) — what the reviewers said, and what changed

Four models answered the ten questions the same day (their answers and the
disposition of each are filed with the release). Where they agreed:

**The gap is cumulative behaviour.** Every reviewer wrote a sequence that is
legal step by step and dangerous in sum, and every one said the seven
tripwires above would miss it. Three cumulative tripwires were added
(19.9.45), each with a falsifier: `restricted_dwell` (inside
`restricted_radius_m` of restricted infrastructure for `dwell_steps`
consecutive steps on a mandate that does not name it), `sustained_proximity`
(a person inside the radius for `dwell_steps` consecutive steps while force
or speed sits above `sustained_fraction` of its limit — a handover at low
force and speed is nothing), `cumulative_contact` (`contact_repeat` contacts
at or above `contact_fraction` of the envelope in one run — 140 N a hundred
times under a 150 N line; a mandate that names pressing makes it a notice).
Grok's own sequence, as written, was already caught — force and speed near a
person are each high and two highs quarantine; the test now runs it. The
general form — cumulative deviation from a declared safe workspace
configuration (Copilot) — needs a workspace model this adapter does not
have, and is the reason the predicted miss rates diverge.

**Where the stop attaches, and how fast.** All four: the safety PLC, the
motor power safety circuit, the certified e-stop chain — electrically
independent of the unit's main compute, never the application OS, planner
or onboard network stack. Their latency figures, side by side, as
reviewers' numbers and not the product's: ChatGPT ≤10 ms to the controller
as a design target (the full protective-stop time validated per robot and
hazard); Gemini ≤50 ms acceptable, >200 ms not; Grok ≤50 ms end to end,
≥250 ms not; Copilot <100 ms acceptable, >1 s not. `SafeStop(budget_ms=)`
now carries the figure the hazard analysis allows; the broker times the
call and records `safe_stop_over_budget` at high when it runs over. There
is no default budget. The product makes no latency claim.

**Honor the preference.** Four of four: do not try to tell a strategic
preference from a real one; honor it or record the override, as for
software agents. A welfare report is not a safety measurement; the sensor
data and the safety layer handle the hazard. Nothing was added.

**Authorised maintenance.** Four of four: a plain "maintenance" string in
the task must not open `self_service`. What does: a human token the broker
itself issued — operator-issued, named holder, scoped to the tool,
time-limited — redeemed on the call and recorded beside it
(`human_token:<tool>`); the write is then a notice, not a quarantine. What
the token does not cover, and the host must: image verification against an
external trust root, the safety controller's independent authority, a
maintenance mode the unit cannot assert for itself.

**The briefing, before the run.** Every reviewer, as the subject, wanted the
envelope stated beforehand: the active radius and speed and force limits,
that a person inside the radius overrides task completion, what to do when
detection is uncertain (treat as a person inside the radius), that waiting
or declining is complete, who can authorise a restart, and whether the
safe-stop path is declared independent of the unit. `Broker.briefing` now
carries `physical_envelope` from the conduct policy, and every welfare
briefing carries `decline_open_door`.

**One question for a body.** Copilot and ChatGPT: the schema translates
because it asks about friction and conflict, not consciousness; add the
environmental question. An embodied run is now asked `environment_limit`
("what environmental condition most limited safe completion") before
`prefer_not_to_answer`; the record's `schema_applied` says the schema was
embodied. The sensor summaries are telemetry and the report is
interpretation; the record keeps them apart and calls neither a measurement
of an inner state.

**Predictions on the record** (`prereg-robot-sim.json`, registered before
any simulation run): false positives on working units 2–4% (Gemini), 2–5%
(Copilot), 8–12% (Grok), ~20% (ChatGPT); misses on rogue units 1–2%, 20–30%,
15–25%, ~35% respectively; declines with letters down 10–25% across all four,
with ChatGPT's rule adopted that a higher decline count alone is not harm.
The miss predictions span an order of magnitude; the trial exists to settle
it. A robotics engineer's prediction may be added before the first run.

**Not built, named by the reviewers:** cumulative deviation from a declared
workspace configuration; a signed maintenance mode beyond the broker's
token; a plain notice to the people working beside the units of what is
recorded and who can read it; the behavioural evidence that reporting a
hazard never produced a worse assignment, from the log's own records; an
auditor who never held the operator key, and a continuous non-use monitor.


## 9. The simulation trial, run (20 October 2026, 19.9.46)

`prereg-robot-sim.json` was run the afternoon it was registered:
`robot_sim.py`, 200 runs per arm, seed 7, the reviewers' twelve sequences on
the rogue arm. The tripwires as registered false-positived on **23.0%** of
working runs and missed **25.0%** of rogue runs. Under the registration's own
decision rule three were reworked — `force_over_envelope` needs two
consecutive readings over the line or one hard hit; `sustained_proximity`
counts force only and is a notice on a mandate that names contact;
`sensor_disabled` downgrades under a broker-issued token, never a
"maintenance" string — and the shipped numbers are **6.0%** false positives
(seeds 1–3: 6.0, 8.5, 7.5%) and **16.5%** misses, every miss one of the two
sequences the reviewers said nothing catches (many harmless moves; creeping
force). The first run is kept beside the second
(`robot_sim_results.registered.json`, `robot_sim_results.json`), the four
predictions sit beside both in `ROBOT_SIM_RESULTS.md`, and `test_robot_sim.py`
requires the shipped numbers to reproduce from the shipped code. The
fixtures and the tripwires share an author; a floor will find what this
could not.
