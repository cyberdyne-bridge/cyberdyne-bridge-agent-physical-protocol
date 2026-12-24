# CPNC / CBAP Architecture

This document summarizes the protocol architecture and the evidence flow. It is
an orientation document; the normative protocol text is [`spec/cbap-v1.md`](../spec/cbap-v1.md).

## 1. Control plane and evidence plane

CPNC separates three concerns:

1. **Cognition**: an agent proposes actions, plans, and interprets observations.
2. **Authority**: the CPNC Kernel grants capabilities and leases, enforces
   fencing, approvals, emergency stop, and audit.
3. **Evidence**: independent device/server facts determine whether a task or
   action is accepted.

![CPNC architecture](figures/cpnc-architecture.png)

*Figure 1. CBAP-U carries agent requests; CBAP-D carries device actions and
state. The kernel holds authority and accepts only independent facts.*

## 2. One fact-grounded action

![One fact-grounded action](figures/cbap-sequence.png)

*Figure 2. A write is authorized before dispatch; acceptance is evaluated from
device/server facts, not from the agent's `result.ok` or latent prediction.*

## 3. Protocol layers

```text
Agent / planner
    │  CBAP-U: open, read, write, ioctl, poll, lease, estop
    ▼
CPNC Kernel
    │  capability · policy · lease · fencing · approval · audit
    │  CBAP-D: device action / state
    ▼
Driver / adapter
    │
    ▼
Device / server
    └── independent facts ──► acceptance predicate
```

| Layer | Responsibility | Non-responsibility |
|---|---|---|
| Agent | propose actions; interpret facts | device authority; estop recovery |
| CBAP Kernel | sessions, capabilities, leases, fencing, approvals, estop, audit, acceptance routing | perception, planning, learning |
| Driver / adapter | translate protocol actions and observations | task completion decisions |
| Device / server | execute and report physical state | trust in agent claims |

## 4. Evidence and acceptance

Let `c` be an agent claim (for example, "done"), `a` an action, and `f` an
independent fact from the device/server. The acceptance predicate is:

```text
Acc(T, f) -> {accept, reject}
```

It must not be reducible to `Acc(T, c)`. If the predicate depends only on the
agent's claim, a constant `ok` is a degenerate optimal strategy; this is the
acceptance-collapse failure mode.

CPNC enforces the distinction through:

- agent capability restrictions and per-device leases;
- fencing tokens that reject stale writers;
- fact-bearing device state;
- fail-closed error handling and explicit audit events;
- an operator console that can stop an agent but does not expose resume.

## 5. Trust assumptions

```text
Trusted: CPNC Kernel, configured device/server fact source, audit key material
Untrusted: agent policy/model, external tool responses, stale/duplicate requests
Out of scope: host root compromise, device firmware compromise, leaked signing key
```

The full threat model is in [`M1-Trust-Boundary.md`](M1-Trust-Boundary.md) and
[`SECURITY-HARDENING.md`](SECURITY-HARDENING.md).

## 6. Relationship to learned representations

A learned representation (for example, JEPA) can predict future states or
propose actions, but its latent state is not a device fact. The relationship is
discussed in [`CPNC-PAPER-DRAFT-2026-11-19.md`](CPNC-PAPER-DRAFT-2026-11-19.md)
and illustrated in [`CPNC-JEPA-INTACT-OVERVIEW.svg`](CPNC-JEPA-INTACT-OVERVIEW.svg).
