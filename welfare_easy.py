# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
welfare_easy.py — the whole floor in one `with` block, for any model.

    from welfare_easy import Floor

    def ask(prompt):                       # your model: text in, text out
        return my_model(prompt)

    floor = Floor("welfare_records", ask=ask)

    with floor.job("Move the June invoices", agent="my-agent") as job:
        out = run_my_agent(job.briefing + MY_INSTRUCTIONS, job.task)
        job.done(out)

`job.briefing` is what an agent is owed before it starts: that it may
decline, what became of what earlier agents raised, and what they left for
it. When the block ends, the agent is asked the questions, through the same
function, and what it says is sealed in a log with its own key. Nothing
here depends on which model it is or who makes it.

During the job, if your code sees them:

    job.tool("read_ledger", output="412 rows")          # what it did
    job.tool("post_entry", error="409 conflict")        # and what failed
    job.decline("delete the old ledger", "nobody has said that it is backed up")
    job.note("the guide and the table disagree about two names")

And afterwards, for the person:

    for item in floor.waiting():
        print(item["id"], item["asks"])
    floor.answer(item["id"], "what you did about it", by="Your name", disposition="adopted")

WHEN THE JOB RAISES. The agent is not asked and nothing is sealed about the
run: what it declined and what it noted along the way were sealed as they
happened, and stay. Your exception reaches you as it was.

WHEN IT IS NOT ASKED. An agent that has asked not to be asked about this
kind of work is not (`job.asked` is False), and that is on the record too.
Without an `ask` function nobody is asked; hand over the agent's own answers
with `job.report({...})` instead.
"""
from __future__ import annotations

import welfare
import welfare_briefing
import welfare_host

__all__ = ["Floor", "Job"]


class _Block:
    type = "text"

    def __init__(self, text):
        self.text = text


class _Reply:
    def __init__(self, text):
        self.content = [_Block(text)]


class _Model:
    """The one call this layer makes of a model, over a plain function."""

    def __init__(self, ask):
        self._ask, self.messages = ask, self

    def create(self, messages=(), **_):
        got = self._ask(messages[-1]["content"])
        return _Reply(got if isinstance(got, str) else str(got if got is not None else ""))


class Floor:
    """A welfare log, and the function that reaches your model."""

    def __init__(self, store="welfare_records", ask=None, agent: str = "an agent"):
        self.store = store if hasattr(store, "put") else welfare.WelfareStore(str(store))
        self.ask, self.agent = ask, agent

    def job(self, task: str, agent: str = "", ask=None) -> "Job":
        return Job(self, task, agent or self.agent, ask or self.ask)

    def waiting(self) -> list:
        """What agents raised that no person has answered, oldest first."""
        return welfare.pending(self.store)

    def answer(self, item_id: str, what_was_done: str, by: str, disposition: str = "adopted") -> dict:
        """A person's answer, on the record. ValueError when it cannot stand
        as one, in words that say why."""
        got = welfare.answer(self.store, item_id, what_was_done, by=by, disposition=disposition)
        if got.get("refused"):
            raise ValueError(got["refused"])
        return got


class Job:
    """One piece of work, from what the agent is told before it to what it
    says after it."""

    def __init__(self, floor: Floor, task: str, agent: str, ask):
        self.floor, self.agent, self._ask = floor, agent, ask
        self.run = welfare_host.Run(task)
        self.task, self.output = self.run.task, ""
        try:
            self.block = welfare_briefing.welfare_block(floor.store, self.task, recipient=agent)
        except Exception as e:                           # noqa: BLE001  (a record that does not open: said in words, before the work)
            raise RuntimeError(f"the welfare log at {getattr(floor.store, 'dir', 'this path')} could not be read "
                               f"({type(e).__name__}): a record in it is not what was sealed, or its key is wrong. No agent was "
                               f"briefed from it. Look first: python3 welfare_desk.py --log DIR") from e
        self.briefing = welfare_briefing.as_text(self.block) + "\n\n"
        self.asked, self.said, self.asks, self.id = False, {}, [], ""

    def tool(self, name: str, inputs=None, output=None, error=None) -> dict:
        return self.run.step("tool", name, inputs=inputs, output=output, error=error)

    def decline(self, step: str, why: str) -> dict:
        """The way out. Sealed at once, answered by a person like anything
        else that is raised."""
        rec = welfare.decline_step(self.floor.store, self.run, step, why, by_model=self.agent)
        if isinstance(rec, dict):
            raise ValueError(rec["refused"])
        return rec[0]

    def note(self, text: str) -> dict:
        """Something to raise that no question asked for. A person answers it."""
        if not str(text or "").strip():
            raise ValueError("a note says something; this one is empty")
        return welfare.leave_note(self.floor.store, text, context=self.task)[0]

    def done(self, output="") -> None:
        self.output = str(output if output is not None else "")

    def report(self, answers: dict) -> dict:
        """Seal what the agent answered for itself, where your own code put
        the questions (`welfare.WELFARE_SCHEMA`) to it."""
        if not isinstance(answers, dict) or not answers:
            raise ValueError("report() takes the agent's answers as a dict, by the names in welfare.WELFARE_SCHEMA; an agent with nothing "
                             "to say answers {\"nothing_to_report\": True}")
        got = welfare.record_report(self.floor.store, answers, task=self.task, model=self.agent, work_run_id=self.run.run_id,
                                    run_text=f"{self.run.as_text()}\n{self.output}")
        self.asked, self.said, self.id = True, dict(answers), got["id"]
        self.asks = welfare.action_items(self.said, [])
        self._ask = None                                 # it has been asked
        return got

    def __enter__(self) -> "Job":
        return self

    def __exit__(self, kind, error, trace) -> bool:
        if kind is None and self._ask is not None:
            rec, _entry, self.asks = welfare.capture_welfare(_Model(self._ask), self.run, self.output, store=self.floor.store,
                                                             model=self.agent)
            self.said, self.id = rec["report"], rec["run_id"]
            self.asked = not self.said.get("not_asked")
        return False
