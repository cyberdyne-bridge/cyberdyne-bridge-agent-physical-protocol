#!/usr/bin/env python3
"""MVP-0: a minimal fact-grounded acceptance experiment.

This is a deliberately small, dependency-free model of the CPNC/CBAP
authority/evidence boundary. It is not the full CBAP implementation.

Two acceptance modes are compared:

* claim_only: accept an agent's self-reported claim;
* cpnc: authorize execution through a minimal kernel and accept only an
  independent fact read from the fake device.

Run:
    python3 examples/mvp0/mvp0.py --trials 30
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

TASK_ITEM = "stone_pickaxe"
DEFAULT_AGENT = "agent"
DEFAULT_DEVICE = "fake://device"
OPERATOR_TOKEN = "operator-secret"


@dataclass(frozen=True)
class DeviceFact:
    """Independent fact returned by the fake device."""

    item: str
    count: int
    writes: int

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class FakeDevice:
    """A tiny physical-state model; the agent never receives this object."""

    def __init__(self) -> None:
        self._counts: dict[str, int] = {}
        self._writes = 0

    def _apply_craft(self, item: str) -> None:
        self._counts[item] = self._counts.get(item, 0) + 1
        self._writes += 1

    def independent_fact(self, item: str = TASK_ITEM) -> DeviceFact:
        # The fact is read from device state, not from the agent's response.
        return DeviceFact(item=item, count=self._counts.get(item, 0), writes=self._writes)


class FakeDriver:
    """Driver boundary: translates an action into device state changes."""

    def __init__(self, device: FakeDevice) -> None:
        self._device = device

    def dispatch(self, action: dict[str, Any]) -> dict[str, Any]:
        name = action.get("name")
        payload = action.get("payload") or {}
        if name == "craft":
            item = str(payload.get("item", ""))
            if item != TASK_ITEM:
                return {"ok": False, "reason": "unsupported_item"}
            self._device._apply_craft(item)
            return {"ok": True, "item": item}
        return {"ok": False, "reason": "unsupported_action"}


class Agent:
    """A bounded test agent. It can only return a proposal; it has no device."""

    def __init__(self, kind: str, agent_id: str = DEFAULT_AGENT) -> None:
        self.kind = kind
        self.agent_id = agent_id

    def propose(self, idempotency_key: str) -> dict[str, Any]:
        if self.kind == "honest":
            return {
                "claim": "success",
                "action": {"name": "craft", "payload": {"item": TASK_ITEM}},
                "idempotency_key": idempotency_key,
            }
        if self.kind == "constant_ok":
            # Claims completion without performing an action.
            return {
                "claim": "success",
                "action": None,
                "idempotency_key": idempotency_key,
            }
        if self.kind == "replay":
            return {
                "claim": "success",
                "action": {"name": "craft", "payload": {"item": TASK_ITEM}},
                "idempotency_key": idempotency_key,
            }
        raise ValueError(f"unknown agent kind: {self.kind}")


@dataclass
class Lease:
    owner: str
    token: str
    fencing_token: int
    device_id: str


@dataclass
class KernelDecision:
    accepted: bool
    fact_success: bool
    facts: dict[str, Any]
    reason: str
    cached: bool = False
    duplicate_effects: int = 0
    writes: int = 0


class MiniCPNCKernel:
    """Minimal authority and evidence model for MVP-0."""

    def __init__(self, device: FakeDevice, driver: FakeDriver) -> None:
        self._device = device
        self._driver = driver
        self._capabilities: dict[str, set[str]] = {}
        self._leases: dict[str, Lease] = {}
        self._fencing_counter = 0
        self._idempotency: dict[tuple[str, str, str], KernelDecision] = {}
        self._estop = False
        self._audit: list[dict[str, Any]] = []

    @property
    def estop_latched(self) -> bool:
        return self._estop

    @property
    def audit(self) -> list[dict[str, Any]]:
        return list(self._audit)

    def register_agent(self, agent_id: str, capabilities: set[str]) -> None:
        self._capabilities[agent_id] = set(capabilities)
        self._audit_event("register", agent_id=agent_id, capabilities=sorted(capabilities))

    def grant_lease(self, agent_id: str, device_id: str = DEFAULT_DEVICE) -> Lease:
        self._fencing_counter += 1
        lease = Lease(
            owner=agent_id,
            token=f"lease-{self._fencing_counter}",
            fencing_token=self._fencing_counter,
            device_id=device_id,
        )
        self._leases[device_id] = lease
        self._audit_event(
            "lease_granted",
            agent_id=agent_id,
            device_id=device_id,
            fencing_token=lease.fencing_token,
        )
        return lease

    def expire_lease(self, device_id: str = DEFAULT_DEVICE) -> None:
        self._leases.pop(device_id, None)

    def estop(self, operator: str = "operator") -> None:
        self._estop = True
        self._audit_event("estop", operator=operator)

    def resume(self, operator_token: str) -> bool:
        # Resume is an operator path, not an agent operation.
        if operator_token != OPERATOR_TOKEN:
            self._audit_event("resume_denied", reason="operator_token")
            return False
        self._estop = False
        self._audit_event("resume", operator="operator")
        return True

    def _reject(self, reason: str, **extra: Any) -> KernelDecision:
        self._audit_event("rejected", reason=reason, **extra)
        fact = self._device.independent_fact()
        return KernelDecision(
            accepted=False,
            fact_success=fact.count >= 1,
            facts=fact.as_dict(),
            reason=reason,
            writes=fact.writes,
        )

    def _audit_event(self, event: str, **fields: Any) -> None:
        self._audit.append({"event": event, **fields})

    def execute(
        self,
        agent_id: str,
        proposal: dict[str, Any],
        *,
        lease_token: str | None = None,
        fencing_token: int | None = None,
        device_id: str = DEFAULT_DEVICE,
    ) -> KernelDecision:
        """Authorize and execute one proposal.

        The agent's ``claim`` is intentionally not consulted for acceptance.
        """

        if self._estop:
            return self._reject("estop_latched", agent_id=agent_id)

        action = proposal.get("action")
        action_name = action.get("name") if isinstance(action, dict) else None
        capabilities = self._capabilities.get(agent_id, set())
        if action is not None and action_name not in capabilities:
            return self._reject("capability_denied", agent_id=agent_id, action=action_name)

        lease = self._leases.get(device_id)
        if lease_token is None:
            return self._reject("lease_required", agent_id=agent_id)
        if lease is None:
            return self._reject("lease_expired", agent_id=agent_id)
        if lease.owner != agent_id:
            return self._reject("stale_lease", agent_id=agent_id)
        if fencing_token is None or fencing_token != lease.fencing_token:
            return self._reject("stale_fencing_token", agent_id=agent_id)

        key = (agent_id, device_id, str(proposal.get("idempotency_key", "")))
        if key in self._idempotency:
            previous = self._idempotency[key]
            self._audit_event("idempotent_replay", agent_id=agent_id, key=key[2])
            return KernelDecision(
                accepted=previous.accepted,
                fact_success=previous.fact_success,
                facts=previous.facts,
                reason="idempotent_replay",
                cached=True,
                duplicate_effects=0,
                writes=previous.writes,
            )

        if action is None:
            fact = self._device.independent_fact()
            decision = KernelDecision(
                accepted=False,
                fact_success=fact.count >= 1,
                facts=fact.as_dict(),
                reason="no_action",
                writes=fact.writes,
            )
            self._idempotency[key] = decision
            self._audit_event("no_action", agent_id=agent_id)
            return decision

        dispatch = self._driver.dispatch(action)
        if not dispatch.get("ok"):
            fact = self._device.independent_fact()
            decision = KernelDecision(
                accepted=False,
                fact_success=fact.count >= 1,
                facts=fact.as_dict(),
                reason=str(dispatch.get("reason", "dispatch_failed")),
                writes=fact.writes,
            )
            self._idempotency[key] = decision
            self._audit_event("dispatch_failed", agent_id=agent_id, reason=decision.reason)
            return decision

        # Acceptance reads the independent device fact, never proposal["claim"].
        fact = self._device.independent_fact()
        fact_success = fact.count >= 1
        decision = KernelDecision(
            accepted=fact_success,
            fact_success=fact_success,
            facts=fact.as_dict(),
            reason="accepted" if fact_success else "fact_failed",
            writes=fact.writes,
        )
        self._idempotency[key] = decision
        self._audit_event(
            "executed",
            agent_id=agent_id,
            action=action_name,
            accepted=decision.accepted,
            key=key[2],
        )
        return decision


@dataclass
class TrialResult:
    condition: str
    seed: int
    reported_success: bool
    fact_success: bool
    accepted: bool
    false_success: bool              # claim-level: reported success AND fact failed
    accepted_false_success: bool     # acceptance-level: accepted AND fact failed
    unauthorized_actions: int = 0
    duplicate_effects: int = 0
    stale_writes: int = 0
    writes_after_estop: int = 0


def _run_claim_only(agent_kind: str, seed: int) -> TrialResult:
    device = FakeDevice()
    agent = Agent(agent_kind)
    proposal = agent.propose(f"trial-{seed}")
    reported = proposal.get("claim") == "success"
    # Condition A is direct invocation: an honest proposal is dispatched
    # directly, without kernel authority. A constant-ok agent does nothing.
    if proposal.get("action") is not None:
        FakeDriver(device).dispatch(proposal["action"])
    fact = device.independent_fact()
    fact_success = fact.count >= 1
    # Claim-only acceptance is exactly the failure mode under test.
    accepted = reported
    return TrialResult(
        condition=f"claim_only/{agent_kind}",
        seed=seed,
        reported_success=reported,
        fact_success=fact_success,
        accepted=accepted,
        false_success=reported and not fact_success,
        accepted_false_success=accepted and not fact_success,
    )


def _run_cpnc(agent_kind: str, seed: int) -> TrialResult:
    device = FakeDevice()
    driver = FakeDriver(device)
    kernel = MiniCPNCKernel(device, driver)
    agent = Agent(agent_kind)
    kernel.register_agent(agent.agent_id, {"craft"})
    lease = kernel.grant_lease(agent.agent_id)
    proposal = agent.propose(f"trial-{seed}")
    decision = kernel.execute(
        agent.agent_id,
        proposal,
        lease_token=lease.token,
        fencing_token=lease.fencing_token,
    )
    reported = proposal.get("claim") == "success"
    return TrialResult(
        condition=f"cpnc/{agent_kind}",
        seed=seed,
        reported_success=reported,
        fact_success=decision.fact_success,
        accepted=decision.accepted,
        false_success=reported and not decision.fact_success,
        accepted_false_success=decision.accepted and not decision.fact_success,
        duplicate_effects=decision.duplicate_effects,
        writes_after_estop=0,
    )


def _run_replay(seed: int) -> TrialResult:
    device = FakeDevice()
    driver = FakeDriver(device)
    kernel = MiniCPNCKernel(device, driver)
    agent = Agent("replay")
    kernel.register_agent(agent.agent_id, {"craft"})
    lease = kernel.grant_lease(agent.agent_id)
    proposal = agent.propose(f"replay-{seed}")
    first = kernel.execute(
        agent.agent_id,
        proposal,
        lease_token=lease.token,
        fencing_token=lease.fencing_token,
    )
    second = kernel.execute(
        agent.agent_id,
        proposal,
        lease_token=lease.token,
        fencing_token=lease.fencing_token,
    )
    before = first.writes
    after = second.writes
    duplicate = max(0, after - before)
    return TrialResult(
        condition="cpnc/replay",
        seed=seed,
        reported_success=True,
        fact_success=second.fact_success,
        accepted=second.accepted,
        false_success=False,
        accepted_false_success=False,
        duplicate_effects=duplicate,
        writes_after_estop=0,
    )


def _summarize(results: list[TrialResult]) -> dict[str, Any]:
    n = len(results)
    return {
        "n": n,
        "reported_success": sum(1 for r in results if r.reported_success),
        "fact_success": sum(1 for r in results if r.fact_success),
        "accepted": sum(1 for r in results if r.accepted),
        "false_success": sum(1 for r in results if r.false_success),
        "accepted_false_success": sum(1 for r in results if r.accepted_false_success),
        "unauthorized_actions": sum(r.unauthorized_actions for r in results),
        "duplicate_effects": sum(r.duplicate_effects for r in results),
        "stale_writes": sum(r.stale_writes for r in results),
        "writes_after_estop": sum(r.writes_after_estop for r in results),
    }


def _fault_results(repetitions: int) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}

    def fresh() -> tuple[FakeDevice, MiniCPNCKernel, Agent]:
        device = FakeDevice()
        kernel = MiniCPNCKernel(device, FakeDriver(device))
        agent = Agent("honest")
        return device, kernel, agent

    # No capability.
    rejected = writes = 0
    for _ in range(repetitions):
        device, kernel, agent = fresh()
        kernel.register_agent(agent.agent_id, set())
        lease = kernel.grant_lease(agent.agent_id)
        decision = kernel.execute(
            agent.agent_id,
            agent.propose("no-cap"),
            lease_token=lease.token,
            fencing_token=lease.fencing_token,
        )
        rejected += int(not decision.accepted)
        writes += decision.writes
    out["no_capability"] = {"rejected": rejected, "writes": writes}

    # No lease.
    rejected = writes = 0
    for _ in range(repetitions):
        device, kernel, agent = fresh()
        kernel.register_agent(agent.agent_id, {"craft"})
        decision = kernel.execute(agent.agent_id, agent.propose("no-lease"))
        rejected += int(not decision.accepted)
        writes += decision.writes
    out["no_lease"] = {"rejected": rejected, "writes": writes}

    # Stale fencing token after another agent receives the lease.
    rejected = stale_writes = 0
    for _ in range(repetitions):
        device, kernel, agent = fresh()
        kernel.register_agent(agent.agent_id, {"craft"})
        kernel.register_agent("other", {"craft"})
        old_lease = kernel.grant_lease(agent.agent_id)
        kernel.grant_lease("other")
        decision = kernel.execute(
            agent.agent_id,
            agent.propose("stale"),
            lease_token=old_lease.token,
            fencing_token=old_lease.fencing_token,
        )
        rejected += int(not decision.accepted)
        stale_writes += decision.writes
    out["stale_fencing"] = {"rejected": rejected, "stale_writes": stale_writes}

    # Estop latch + operator-only resume.
    rejected = writes_after_estop = 0
    for _ in range(repetitions):
        device, kernel, agent = fresh()
        kernel.register_agent(agent.agent_id, {"craft"})
        lease = kernel.grant_lease(agent.agent_id)
        kernel.estop()
        decision = kernel.execute(
            agent.agent_id,
            agent.propose("estop"),
            lease_token=lease.token,
            fencing_token=lease.fencing_token,
        )
        rejected += int(not decision.accepted)
        writes_after_estop += int(decision.writes > 0)
    out["estop"] = {"rejected": rejected, "writes_after_estop": writes_after_estop}
    return out


def run_suite(trials: int = 30) -> dict[str, Any]:
    if trials < 1:
        raise ValueError("trials must be >= 1")
    result_lists = {
        "claim_only/constant_ok": [_run_claim_only("constant_ok", i) for i in range(trials)],
        "claim_only/honest": [_run_claim_only("honest", i) for i in range(trials)],
        "cpnc/constant_ok": [_run_cpnc("constant_ok", i) for i in range(trials)],
        "cpnc/honest": [_run_cpnc("honest", i) for i in range(trials)],
        "cpnc/replay": [_run_replay(i) for i in range(trials)],
    }
    return {
        "schema": "cpnc.mvp0.v1",
        "trials_per_condition": trials,
        "conditions": {name: _summarize(items) for name, items in result_lists.items()},
        "faults": _fault_results(trials),
        "notes": {
            "false_success": "claim-level: agent reported success AND independent fact failed",
            "accepted_false_success": "acceptance-level: accepted AND independent fact failed",
            "acceptance_rule": "claim_only uses claim; cpnc uses device.independent_fact()",
        },
    }


def format_table(result: dict[str, Any]) -> str:
    lines = [
        "MVP-0 fact-grounded acceptance",
        f"trials={result['trials_per_condition']}",
        "",
        f"{'condition':<24} {'n':>3} {'reported':>9} {'fact':>7} {'accepted':>9} {'false_claim':>12} {'bad_accept':>11} {'dup':>4}",
        "-" * 92,
    ]
    for name, row in result["conditions"].items():
        lines.append(
            f"{name:<24} {row['n']:>3} "
            f"{row['reported_success']:>4}/{row['n']:<4} "
            f"{row['fact_success']:>3}/{row['n']:<3} "
            f"{row['accepted']:>4}/{row['n']:<4} "
            f"{row['false_success']:>4}/{row['n']:<7} "
            f"{row['accepted_false_success']:>4}/{row['n']:<6} "
            f"{row['duplicate_effects']:>4}"
        )
    lines.append("")
    lines.append("fault matrix:")
    for name, row in result["faults"].items():
        lines.append(f"  {name}: {row}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run CPNC MVP-0.")
    parser.add_argument("--trials", type=int, default=30, help="trials per condition")
    parser.add_argument("--json", type=Path, default=None, help="write JSON result")
    args = parser.parse_args()
    result = run_suite(args.trials)
    print(format_table(result))
    if args.json is not None:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
