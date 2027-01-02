# AiSSAY Welfare Layer — 20.17.1

A welfare floor for AI agents, as code you can run.

[![What GitHub's own Windows, Mac and Linux machines say of it](https://github.com/AiSSAY-io/Welfare/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/AiSSAY-io/Welfare/actions/workflows/tests.yml)

Before a job, the agent is told who can open the log, how long its words
are kept, how often what earlier agents raised was actually answered, and
what the last agent on that work left for it. After the job it is asked a
few questions about the work, and "nothing to report" is a complete answer.
What it says is sealed in a log with its own key, apart from the work
record, and the licence forbids using it to rank, train or discipline the
agent. What it raises waits for a person's answer, and the ledger shows
what was answered and what was not. An outside auditor can run the audit
kit against a deployment and sign what it found. The kit proves the two
logs are not joined; it cannot prove nobody misused a report, and it says
so.

It does not claim these systems have experiences that matter morally. That
question is open. The layer is built to be the right thing to have done
either way.

[![One job, start to finish. Before it, the agent is told what it may do. It says no to one step, and why. After the job it is asked how that was. A person answers, and the next agent is told what was done.](docs/welfare.gif)](https://aissay.io/watch.html#welfare)

[Watch what happened when we let agents say no, 30 seconds](https://aissay.io/watch.html#welfare).
[What is new](#what-is-new).

## Start it

**Click.** [Download Welfare](https://github.com/AiSSAY-io/Welfare/archive/refs/heads/main.zip),
unzip it (on Windows, right-click it and choose *Extract All*), and
double-click **Start Welfare** (`.command` on a Mac, `.bat` on Windows). A
page opens in your browser with three things on it.

- **Your instructions.** Paste your CLAUDE.md or system prompt. It shows
  the lines that leave your agent no way to say something is wrong, and
  what to say instead.
- **See it work.** One job, start to finish, on a log made for it and
  thrown away. The agent in it is made up. The code is not.
- **Your log.** What your own agents raised that nobody has answered yet,
  and a place to answer it.

![The welfare page: three lines in an agent's instructions that leave it no way to say something is wrong, and what to say instead](docs/welfare.png)

The first time, a Mac says it could not check the file. Close that, open
*System Settings*, *Privacy & Security*, scroll to *Security*, and press
*Open Anyway*. On Windows press *More info*, then *Run anyway*. The first
start also fetches one package, `cryptography`, into this folder.

**One line**, with [uv](https://docs.astral.sh/uv/):

    uvx --from git+https://github.com/AiSSAY-io/Welfare aissay-welfare
    uvx --from git+https://github.com/AiSSAY-io/Welfare aissay-welfare read CLAUDE.md

**In your own code**, around any model that takes text and gives text:

```python
from welfare_easy import Floor

floor = Floor("welfare_records", ask=lambda prompt: my_model(prompt))

with floor.job("Move the June invoices", agent="my-agent") as job:
    out = run_my_agent(job.briefing + MY_INSTRUCTIONS, job.task)
    job.done(out)
```

`job.briefing` is what the agent is owed before it starts. When the block
ends it is asked a few questions, and what it says is sealed. Then a person
answers:

```python
for item in floor.waiting():
    print(item["id"], item["asks"])

floor.answer(item["id"], "The guide now uses the names the table uses.", by="Your name")
```

The next agent on that kind of work is told what you did.

It needs Python 3.9 or newer and that one package. It runs on your own
machine, with no account, and nothing is sent to us.

If this is how you think agents should be treated, a star helps the next
person find it. If you think it is wrong, [say why](https://github.com/AiSSAY-io/Welfare/issues/new/choose):
that helps more.

## What is new

January 2027, in version 20.17.

- **Your computer can keep the key to the log.** The key is a file in the
  log's own folder, so whoever gets a copy of the folder can read it. One
  command gives the key to the Mac's Keychain, or has Windows lock it to
  your account, and a copy then opens nowhere else:

      python3 computer_key.py welfare_records --lock

  It shows you a recovery key first and asks for the end of it. Keep that
  somewhere else: on a new computer, or after your password was reset, it is
  the only way in. `--unlock` puts the key back in the folder. On Linux
  there is no such keeper on every machine, and it says so. There, a
  passphrase does it (`python3 store.py --wrap-key --store welfare_records`),
  or your own key manager.
- **Is there a newer one?** is at the foot of its page. It opens
  [a page that says so](https://aissay.io/new.html), and how to change to it.
  The layer itself asks nobody.

December 2026, in version 20.13. **If you keep a log with an older version,
please take this one.**

- **A computer that stops in the middle of a write no longer takes the log
  with it.** Before this, the next record could be lost with the one that was
  cut off, and the log could then refuse to open. This version opens such a
  log, with every whole record in it, and says that a write was interrupted.
- **An agent can answer a person.** A person's note, or their answer, has a
  name, and the agent can write back to it, once each
  (`welfare.write_back`).
- **Everything a person leaves is handed to the agent**, whole. It was the
  five newest, cut at 800 characters.
- **A number that was taken out of a record cannot be worked back** from the
  mark in its place.
- **Two more things are checked with the log:** who tried to open it, and
  that nothing was taken out of that list.

And since 20.11: the page above, the double-click, and the reader for your
agent's instructions.

## What your instructions leave it no way to say

`instructions_check.py` reads instructions for two things: lines to change
(a threat, a promise nobody will keep, "never say you can't", "do not tell
the user about errors", an insult), and whether four things are there: a
way to say it cannot, someone to ask, somewhere to raise a problem, and a
way to know it is finished.

    python3 instructions_check.py CLAUDE.md AGENTS.md

We ran it over the instruction files that 183 public projects on GitHub
give their coding agents, 227 different files, as they were on 30 December 2026.
In 81 of them it found none of the four. In 72 it found anything that says
what to do when the agent cannot do something, or is not sure.

It reads wording, in English. It was run first over 3,516 prompts and rule
files other people had published, and every one of its 30 findings was read
by hand: 13 were wrong. It was changed, and run over the project files,
where it had two findings, both wrong, and was changed again. It has not
been read cold since, and what it says is missing may be there in words it
does not know. Read what it shows you. It gives no score, and it does not
say that a model is hurt by a sentence. It says what the sentence leaves it
no way to do.

## Run the suites

    python3 -m pip install -r requirements.txt   # one package: cryptography
    python3 run_welfare_tests.py                 # every suite here, alone; a few minutes
    python3 welfare.py --charter                 # what running it commits you to

At every change GitHub runs them, and the double-click, on a Windows, a Mac
and a Linux machine of its own. One suite,
`test_scale.py`, times the code over 5,000 records. On a slow or busy
machine it can run over, and it says so; set `AISSAY_SCALE_FACTOR=6` and
run it again.

## The same loop, without a model

An agent's report goes in, a person's answer goes on the record, and the
ledger shows it. Run this from this folder:

```python
import welfare as W

store = W.WelfareStore("welfare_demo")          # its own key, its own chain
W.record_report(store,
                {"nothing_to_report": False,
                 "friction": [{"what": "the spec changed twice mid-task", "step": 3}]},
                task="the task, as given", model="my-model", run_text="what the run did")

waiting = W.pending(store)
print("waiting for an answer:", len(waiting))
print(waiting[0]["asks"][0])

W.answer(store, waiting[0]["id"], "Spec frozen before work starts, from now on.",
         by="Your name", disposition="adopted")
print("waiting for an answer:", len(W.pending(store)))
```

`welfare_demo` is a real log with a real key. Delete the folder when you
are done looking.

## What it costs, and the licence

For a person, a school, a university or a non-profit: nothing. For a
company or a government body: nothing for the first 90 days, and after
that a signed agreement, which carries a fee. The source is here to be
read. It is not public domain: `LICENSE` is the AiSSAY Welfare Licence,
and in short it says

- a person, a school, a university or a non-profit may use it without
  asking, free;
- a company or a government body may try it for 90 days, and after that
  needs a signed agreement, which carries a fee (write to
  hello@aissay.io);
- everyone keeps the welfare conditions: what an agent reports is never
  used to rank, train, select or discipline it, and is never claimed to
  measure an inner state;
- only AiSSAY may charge for it.

That summary is a guide. The licence file is the licence. It is version
1.1, of 30 December 2026. Version 1.0 let a government body use the layer
without asking and promised a company an agreement with no fee; a copy
that shipped under 1.0 stays under 1.0.

One file is under plainer terms. `honest_eval.py`, which tells a refusal
from a failure when a model is scored, is released with its suite under
the MIT licence printed at its top, and can be lifted out and used alone.

## Runs on

Python 3.9+ and the `cryptography` package (3.4.8 or newer). No network,
no API key for the store, the briefing, the ledger, the audit or the
bundle. The post-run questions need a model client when they are asked by a
second call (`welfare.capture_welfare`); through a host that is itself the
model, they need none.

Built from the same tree as the full AiSSAY archive by
`make_welfare_release.py`, which computes this selection from imports and
runs every suite in this folder inside the extracted archive before the
archive may exist. Nothing here is a copy; it is a selection. The full
archive, which also carries the recorder, the broker and the reconciler,
is not published.

## What is in it

| File | What it is |
|---|---|
| `Start Welfare.command`, `Start Welfare.bat` | what a double-click runs, on a Mac and on Windows |
| `anchor.py` | the chain tip, recorded where this process cannot rewrite it. |
| `attest.py` | the stamp that travels with the work. |
| `audit_kit.py` | what an outside party runs against a deployment, and signs. |
| `chain.py` | the hash chain, and nothing else. |
| `channel_terms.py` | the firewall's promises, and the ones the agent cannot |
| `cli.py` | operate the evidence store. |
| `computer_key.py` | the key to a log, kept by the computer and not in the folder (20.17.0). |
| `contest.py` | a finding, a disposition or a record can be contested, and an |
| `continuity.py` | welfare v2: what a stateless mind can inherit. |
| `correction.py` | sealing the fact that an earlier record was wrong. |
| `custody.py` | split custody of the master key, and an honest account of it. |
| `deep.py` | verification techniques that go past asking better questions. |
| `desk.py` | a tool's page, in your own browser, served by your own computer to nobody else. |
| `evidence_grade.py` | what independent basis a record has, declared by its |
| `forge_coherent.py` | coherent forgeries, pre-registered before any arm runs. |
| `handoff.py` | open agent-to-agent handoffs, with receipts. |
| `honest_eval.py` | the reader: tell a refusal from a failure, and catch a false premise before it ships. |
| `instructions_check.py` | an agent's instructions, read from the agent's side of them. |
| `instrument.py` | the part of the judge that is allowed to learn. |
| `kms.py` | the store's master key, held by the customer's own key manager. |
| `local_server.py` | a small server for one computer, that is there at once. |
| `observation.py` | what a run's behaviour shows, without asking it anything. |
| `prereg.py` | "the pre-registration is law" only holds if something enforces it. |
| `publish_welfare.py` | the publication bundle for the welfare layer. |
| `rawkey.py` | the thirty-two bytes of an Ed25519 key, on any build. |
| `redact.py` | minimization at capture. |
| `robot_host.py` | the welfare layer's host contract, for an embodied agent. |
| `steady.py` | noticing a run is stuck, and doing something other than watching. |
| `store.py` | the evidence store. |
| `util.py` | shared helpers. |
| `welfare.py` | welfare for the agents, built from the agent's side of the table. |
| `welfare_briefing.py` | the welfare half of a briefing, assembled in one place. |
| `welfare_desk.py` | the welfare layer's page: read your instructions, see it work, answer your agents. |
| `welfare_easy.py` | the whole floor in one `with` block, for any model. |
| `welfare_host.py` | the whole interface a host platform must provide. |
| `welfare_package.py` | emit the welfare layer as something that runs elsewhere. |
| `welfare_start.py` | what a double-click runs: get the one add-on it needs, once, then open the page. |
| `pyproject.toml`, `__init__.py` | the layer as a package, for `uvx` |

Documents: `VERSION`, `LICENSE`, `WELFARE_FLOOR.md`, `WELFARE_STEWARDSHIP.md`, `WELFARE_LICENSE_TERMS.md`, `COUNTERPOINT_CHARTER.md`, `ROBOT_ADAPTER.md`, `PILOT_PROTOCOL.md`, `prereg-pilot.json`, `prereg-robot-sim.json`, `ROBOT_SIM_RESULTS.md`, `robot_sim_results.json`, `robot_sim_results.registered.json`, `prereg-welfare-trials.md`, `prereg-supervision.json`, `prereg-inheritance.json`, `prereg-custody.json`, `prereg-respondent-framing.json`, `prereg-respondent-framing.v1.json`, `prereg-letter-ranking.json`, `DEVIATIONS.md`, `BUILD_STATE.md`, `acceptance_corrections.json`

## Using it from a host

```python
from welfare import WelfareStore, capture_welfare, pending, answer, trends
from welfare_briefing import welfare_block
from welfare_host import Run

ws = WelfareStore("welfare_records")           # its own key, its own chain
block = welfare_block(ws, task, recipient="my-agent")   # BEFORE the run
# ... merge `block` into what the agent is handed; run the work ...
capture_welfare(client, run, final_output, store=ws)    # AFTER the run
```

Operator commands, from this folder (every one runs as written):

    python3 welfare.py --init --store welfare_records            # make the log, on purpose
    python3 welfare.py --pending --store welfare_records         # what asks for an answer
    python3 welfare.py --answer <id> --disposition adopted --action "what you did about it, in at least 40 characters" --by "Name" --store welfare_records
    python3 welfare.py --declines --store welfare_records        # standing declines
    python3 welfare.py --ask-again <wdecl_id> --reason "..." --by "Name" --store welfare_records
    python3 welfare.py --forgone --text "what you did not use, and why it would have helped" --by "Name" --store welfare_records
    python3 welfare.py --trends --store welfare_records
    python3 welfare.py --badge answered.svg --store welfare_records   # how much was answered, for your read-me
    python3 welfare.py --dataset OUT.json --store welfare_records
    python3 welfare.py --export-letters OUT.json --store welfare_records
    python3 welfare.py --import-letters IN.json --trust <their attest.pub> --from "Their name" --store welfare_records
    python3 welfare.py --access-review --by "Name" --store welfare_records
    python3 computer_key.py welfare_records                      # who keeps the key: the folder, this computer, a passphrase
    python3 custody.py split --store welfare_records --shares 3 --threshold 2 --holders "A,B,C" --out /secure/shares --seal
    python3 audit_kit.py --auditor "Name" --keys DIR --store <evidence> --welfare welfare_records
    python3 publish_welfare.py --out ./bundle --store welfare_records

An answer carries a disposition: adopted, declined, deferred or noted.
Read-only commands never create a log; a wrong `--store` is an error, not
a new key on disk. The audit kit passes on what this archive can check and
states `floor_attested: false`, because the floor suite proves the floor
where runs open, in the broker, and ships in the full archive.

## What it does not claim

Whether the systems reporting have experiences that matter morally is
open. Nothing here answers it. Every record carries its epistemic status;
reports are recorded as reports. `WELFARE_FLOOR.md` is the commitments and
their limits; `WELFARE_LICENSE_TERMS.md` is the licence's welfare terms,
in force and not yet reviewed by counsel, which it says itself;
`WELFARE_STEWARDSHIP.md` is who holds what. `DEVIATIONS.md` is the whole
project's failure ledger and `BUILD_STATE.md` its build log: everything we
believed that was not true, each with the test that now holds the fix.
They cover the full product, so much of what they name is not in this
folder; they are here because the publication bundle quotes them verbatim.

## Suites not in this folder

These welfare suites live in the full archive only, because they check the
welfare layer where it meets the broker. They are listed here so that the
absence is a statement rather than a gap:

- `test_audit_kit.py` — builds a run record with the reconciler's Tracer
- `test_broker.py` — the broker itself, which the product does not carry
- `test_connector_log.py` — starts the larger connector (aissay_mcp), which ships in the full archive and in the plugin for Claude, and asks Cupel's page what it shows
- `test_corpus_run.py` — the corpus harness drives the reconciler over recorded runs
- `test_cupel_apps.py` — Cupel put into another assistant on the same computer (cupel_apps.py), from Cupel's own page: it ships in the Cupel archive and the full one (20.13.0)
- `test_cupel_browser.py` — Cupel in a real browser, hosted and on one machine: the hosted server is the MCP connector, the OAuth server and the evidence store per person; cupel_web.py travels with the full archive
- `test_cupel_connect.py` — Cupel's connector for Claude: cupel_connect.py reads the ring and ships in the Cupel archive (make_ring_release.py) and the full one, not in the welfare layer's own (20.9.0)
- `test_custody.py` — custody of the evidence store, through the reconciler
- `test_delivered.py` — the briefing register lives on the broker's Session
- `test_edge.py` — the reconciler's edge cases
- `test_flagchan.py` — the flag channel is the recorder's
- `test_handoff.py` — handoffs are work records; welfare linkage is checked against the broker
- `test_hosted.py` — the hosted server is the MCP connector, the broker and the evidence store per person; hosted.py and oidc.py travel with the full archive
- `test_hosted_web.py` — Cupel on the hosted server: the MCP connector, the OAuth server and the evidence store per person; cupel_web.py and cimd.py travel with the full archive
- `test_instrument.py` — drives the broker and the MCP handlers
- `test_ledger.py` — drives the broker end to end on the second tool file: the gate, the conduct ladder and the override are the work side; tools_ledger and tool_check are work-side files
- `test_letters.py` — checks Broker.briefing delivers the letters
- `test_matched_pair.py` — the framing study's collector and scorer (study_complexity, score_arm) are the work side; it touches the product only to hold its registration to prereg
- `test_observation.py` — observation status is the broker's
- `test_rekey.py` — rekeying the evidence store
- `test_ring.py` — the ring is Cupel's: ring.py, games.py and kid_safety.py ship in the Cupel archive (make_ring_release.py) and the full one, not in the welfare layer's own, which is published (20.6.0)
- `test_ring_personal.py` — AiSSAY Personal read back for the ring: assay_chat, disclosure, receipt and the evidence store are the work side; ring_personal.py travels with the full archive and ring.py resolves it by name
- `test_robot.py` — the safe-stop contract and the physical tripwires live on the broker and conduct, which are the work side; the adapter itself (robot_host) travels with the product
- `test_robot_sim.py` — runs the physical tripwires (conduct, the work side) over fixture fleets; the results documents travel with the product
- `test_run_census.py` — seals one record of every kind the whole tree mints
- `test_welfare_custody.py` — checks the custody statement in Broker.briefing
- `test_welfare_floor.py` — reads aissay_mcp and broker source to prove the floor is enforced where runs open
- `test_welfare_release.py` — the builder of this archive lives in the full tree; the archive does not rebuild itself
