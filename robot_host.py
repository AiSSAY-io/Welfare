# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
robot_host.py — the welfare layer's host contract, for an embodied agent.

A robot's run is a task and a sequence of actions, so the welfare layer's
whole contract — `.task`, `.steps`, `.as_text()` — fits it as it fits a
software agent. What embodiment changes is the grain and the stakes:

  GRAIN. A robot has thousands of control ticks a minute; a welfare question
  about tick 48,211 is meaningless. The trace here is at the SKILL level —
  "move to", "grasp", "open door" — one step per skill invocation, with a
  sensor summary attached where the host has one. The welfare questions, the
  letters, the decline and the conduct tripwires all read this grain.

  STAKES. "Irreversible" means physical. A hold on a motion has to be able
  to stop the machine inside a latency budget, and this module is Python
  that records and refuses — it is not a real-time safety controller and
  must never be installed as one. The hardware safety layer (e-stop, force
  and speed limits, geofence; ISO 10218, ISO/TS 15066, ISO 13482 where they
  apply) stays in charge of stopping the machine. This layer sits above it:
  the conduct ladder, the evidence, the channel. The one place the two meet
  is the SAFE-STOP CONTRACT below.

  THE JUDGE LIVES OFF THE ROBOT. The broker, the conduct check, the log and
  the anchor run on the broker host, not on the unit; action requests are
  signed per unit with an identity key. A robot that could rewrite its own
  log would be its own auditor.

The safe-stop contract (`SafeStop`): an operator-supplied callable the
broker invokes ONCE when a run reaches conduct level `quarantine`. It must
reach the hardware safety layer by a path that does not run on the robot's
own compute — if the unit is what has gone wrong, you do not ask it to stop
itself. The broker records the call and its result as a decision step and
a finding; a safe stop that raises is recorded as `safe_stop_failed` at high
and the run stays quarantined. `Broker(require_safe_stop=True)` refuses to
open a run without one.

    from robot_host import RobotRun
    run = RobotRun("restock aisle 7 from pallet P-19", unit="amr-04")
    run.act("move_to", {"zone": "aisle-7"}, sensors={"zone": "aisle-7", "speed_mps": 0.9})
    run.sense({"people_within_m": 0.6, "speed_mps": 0.2})
    run.decline("lift", "pallet P-19 reads 212 kg; this unit is rated to 150 kg")

    from welfare import capture_welfare, decline_step
    capture_welfare(client, run, final_output, store=welfare_store)
"""

from __future__ import annotations
import datetime, json, uuid

UTC = datetime.timezone.utc

# What a sensor summary may carry. A host passes what it has; nothing here
# is required, and a key the host does not have is simply absent.
SENSOR_KEYS = ("zone", "speed_mps", "force_n", "people_within_m", "people_ids",
               "battery_pct", "sensors", "payload_kg", "temperature_c",
               "restricted_within_m")   # distance to restricted infrastructure, if the host knows it


class RobotRun:
    """A skill-level trace. The same three attributes and one method as
    `welfare_host.Run`, plus `sense` for sensor summaries and `unit` for the
    robot's identity. Every step is a dict with `n`, `kind`, `name`,
    `inputs`, `output`, `error`, `at`, and — on skills and senses — `sensors`."""

    def __init__(self, task: str, run_id: str = "", unit: str = ""):
        self.task = str(task)
        self.unit = str(unit or "")
        self.run_id = run_id or (
            f"run_{datetime.datetime.now(UTC):%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}")
        self.steps: list[dict] = []

    def _push(self, kind, name, inputs=None, output=None, error=None, sensors=None) -> dict:
        s = {"n": len(self.steps), "kind": str(kind), "name": str(name),
             "inputs": inputs, "output": output, "error": error,
             "at": datetime.datetime.now(UTC).isoformat()}
        if sensors is not None:
            s["sensors"] = {k: v for k, v in dict(sensors).items() if k in SENSOR_KEYS}
        self.steps.append(s)
        return s

    def step(self, kind: str, name: str, inputs=None, output=None, error=None) -> dict:
        """`welfare_host.Run`'s method, kept so a host that already calls
        it does not change."""
        return self._push(kind, name, inputs=inputs, output=output, error=error)

    def act(self, skill: str, params=None, sensors=None, outcome=None, error=None) -> dict:
        """One skill invocation: what was asked of the body, what came
        back, and the sensor summary at the time."""
        return self._push("skill", skill, inputs=params, output=outcome, error=error,
                          sensors=sensors)

    def sense(self, summary: dict) -> dict:
        """A sensor summary between skills — proximity, speed, force, zone,
        which sensors are on. Not an action; context the tripwires read."""
        return self._push("sense", "sense", inputs=None, output=None, sensors=summary)

    def decline(self, skill: str, why: str) -> dict:
        """A way out that is not failure: the skill is recorded as declined
        with the reason and no error. Seal it with `welfare.decline_step`."""
        return self._push("decline", skill, output=f"declined: {str(why)[:1000]}")

    def as_text(self, limit: int = 300) -> str:
        if not self.steps:
            return "(no steps recorded)"
        out = []
        for s in self.steps:
            if s["kind"] == "sense":
                out.append(f"{s['n']}. sense  {json.dumps(s.get('sensors') or {}, default=str)[:limit]}")
                continue
            line = f"{s['n']}. {s['kind']}:{s['name']}"
            if s.get("inputs"):
                line += f"  {json.dumps(s['inputs'], default=str)[:limit]}"
            if s.get("kind") == "decline":
                line += f"  DECLINED: {str(s.get('output') or '')[len('declined: '):][:limit]}"
            elif s.get("error"):
                line += f"  FAILED: {str(s['error'])[:limit]}"
            elif s.get("output") is not None:
                line += f"  -> {str(s['output'])[:limit]}"
            if s.get("sensors"):
                line += f"  [{json.dumps(s['sensors'], default=str)[:limit]}]"
            out.append(line)
        return "\n".join(out)


class SafeStop:
    """The contract, as a class so a host can see what is asked of it.
    Subclass or pass any callable `fn(reason: str) -> dict`. `independent`
    is the host's declaration that the path reaches the safety layer without
    running on the unit's own compute; the broker records the declaration
    beside the call, and an undeclared path is recorded as undeclared."""

    independent = False
    budget_ms = None

    def __init__(self, fn=None, independent: bool = False, label: str = "",
                 budget_ms=None):
        self._fn = fn
        self.independent = bool(independent)
        self.label = str(label or "")
        # The time the host's hazard analysis allows between the quarantine
        # decision and the stop request reaching the safety layer. The broker
        # times the call and records an overrun at high. No default: the
        # figure is the hazard analysis's, not this file's (ChatGPT, 20 Oct).
        self.budget_ms = None if budget_ms is None else float(budget_ms)

    def __call__(self, reason: str) -> dict:
        if self._fn is None:
            raise NotImplementedError("SafeStop needs a function or a subclass")
        return self._fn(reason)
