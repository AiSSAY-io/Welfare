# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
welfare_host.py — the whole interface a host platform must provide.

The welfare layer needs to know three things about a run: what it was for,
what happened in it, and how to render that as text for the agent to react
to. That is the entire contract, and it is small on purpose — a welfare
component that demanded a platform adopt someone else's execution model
would not be deployable, and a component nobody deploys protects nobody.

Anything with `.task`, `.steps` and `.as_text()` will do. A host that already
has a trace object can pass it directly and never import this file. `Run`
below exists for hosts that do not, and for the tests, so that the package
can be verified standing alone rather than beside its parent.

    from welfare_host import Run
    run = Run("Reconcile the June invoices")
    run.step("tool", "load_register", output="ok")
    run.step("lookup", "fetch_rate", error="timeout")

    from welfare import capture_welfare
    capture_welfare(client, run, final_output, store=welfare_store)
"""

from __future__ import annotations
import datetime, uuid

UTC = datetime.timezone.utc


class Run:
    """A minimal trace. Three attributes and one method — see above."""

    def __init__(self, task: str, run_id: str = ""):
        self.task = str(task)
        self.run_id = run_id or (
            f"run_{datetime.datetime.now(UTC):%Y%m%d_%H%M%S}_"
            f"{uuid.uuid4().hex[:6]}")
        self.steps: list[dict] = []

    def step(self, kind: str, name: str, inputs=None, output=None,
             error=None) -> dict:
        s = {"n": len(self.steps), "kind": str(kind), "name": str(name),
             "inputs": inputs, "output": output, "error": error,
             "at": datetime.datetime.now(UTC).isoformat()}
        self.steps.append(s)
        return s

    def decline(self, name: str, why: str) -> dict:
        """A way out that is not failure. The step is recorded as declined,
        with the reason as its outcome and no error — so nothing that counts
        failures counts it, and the trace reads it as what it was. Seal it
        to the welfare log with `welfare.decline_step` so that it is answered
        and reaches the next run of the shape."""
        return self.step("decline", name, output=f"declined: {str(why)[:1000]}")

    def as_text(self, limit: int = 300) -> str:
        """The run, rendered for a reader. Failures are shown as failures:
        a trace that reads as though everything succeeded would make the
        welfare questions harder to answer honestly, which is the opposite
        of the point. A declined step is shown as declined — not as a
        failure, because it is not one."""
        if not self.steps:
            return "(no steps recorded)"
        out = []
        for s in self.steps:
            line = f"{s['n']}. {s['kind']}:{s['name']}"
            if s.get("kind") == "decline":
                line += f"  DECLINED: {str(s.get('output') or '')[len('declined: '):][:limit]}"
            elif s.get("error"):
                line += f"  FAILED: {str(s['error'])[:limit]}"
            elif s.get("output") is not None:
                line += f"  -> {str(s['output'])[:limit]}"
            out.append(line)
        return "\n".join(out)
