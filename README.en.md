# Critical Protocol: NEKXSR Core (CPNC)

**A fact-grounded control-plane protocol for agents acting in the physical world**

> Critical Protocol: NEKXSR Core (CPNC) is an experimental, fact-grounded
> control-plane protocol family. **CBAP** is its Agent–device control
> subprotocol (v1). This repository contains the specification, reference
> implementation, security validation, and evaluation artifacts.
> Minecraft is used only as a low-cost, observable, reproducible sandbox.

[![CPNC](https://img.shields.io/badge/CPNC-Critical%20Protocol-0f766e?style=flat-square)](spec/README.md)
[![CBAP](https://img.shields.io/badge/CBAP-v1-14b8a6?style=flat-square)](spec/README.md)
[![Conformance](https://img.shields.io/badge/conformance-132%2F132-14b8a6?style=flat-square)](tools/cbap_conformance.py)
[![PQ TLS](https://img.shields.io/badge/PQ%20TLS-TLS%201.3%20%2B%20X25519MLKEM768-0f766e?style=flat-square)](docs/CPNC-TLS-PQC.md)
[![Verify](https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol/actions/workflows/verify.yml/badge.svg)](https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol/actions/workflows/verify.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](kernel/)
[![License](https://img.shields.io/badge/license-MIT-111827?style=flat-square)](LICENSE)

[中文版](README.md) · [Website](https://www.cyberdyne-bridge.com/) · [Specification](spec/README.md) · [Security boundary](docs/SECURITY-HARDENING.md) · [Documentation index](docs/README.md)

---

## Abstract

The outcome of a physical-world agent cannot be established by the agent's own
report. Prediction losses, tool return values, and the agent-reported
`result.ok` are proxies: they can indicate success while the physical state has
not changed. This repository uses the term **acceptance collapse** for the
failure mode in which an acceptance predicate depends only on agent claims, or
lacks an independent source of facts; when this happens, a constant `ok` becomes
a degenerate optimal strategy.

CPNC (Critical Protocol: NEKXSR Core) studies this problem and specifies an
**experimental, fact-grounded control plane**. Agents propose actions; a kernel
grants capabilities and leases with fencing tokens, enforces approvals and
emergency stops, and accepts outcomes only from independent server/device facts.
CBAP is the Agent–device control subprotocol under CPNC; it defines sessions,
leases, idempotency, cancellation, emergency stop, fact reporting, and audit.

**Terminology note:** acceptance collapse is the problem, not CPNC itself; CPNC
is an experimental protocol approach to the problem. See [`NAMING.md`](NAMING.md).

---

## 1. Research Question

What interface, authority boundary, and acceptance criterion does an agent need
when information is incomplete, actions have cost, and the world changes?

This project focuses on four issues:

1. **Execution authority:** an agent may propose actions, but does not obtain
   device write authority by itself; concurrent agents require leases and
   fencing.
2. **Fact-grounded acceptance:** task completion is determined by independent
   device/server facts, not by an agent's self-report.
3. **Controlled failure:** unknown input, stale state, exceptions, and audit
   failures fail closed; emergency stop does not require agent approval.
4. **Observability and reproducibility:** critical actions are auditable, and
   evaluation can be repeated in new randomized environments.

CPNC does not address perception, representation learning, or general planning.
It defines the authority and evidence boundary for physical execution. A working
paper draft is available at [`docs/CPNC-PAPER-DRAFT-2026-11-19.md`](docs/CPNC-PAPER-DRAFT-2026-11-19.md).

---

## 2. Design Claims

```text
Agents are replaceable.
Device drivers are replaceable.
Acceptance criteria must be independent of the agent.
```

- Agents are fallible proposers, not sources of fact.
- The kernel holds device authority, not the agent.
- Acceptance reads independent device/server facts.
- Failure is fail-closed; emergency stop needs no agent approval.
- Recovery/resume is a restricted human/operator path.
- Critical actions are recorded in a verifiable audit chain.

---

## 3. Architecture

![CPNC architecture: Agent, CBAP-U, Kernel, CBAP-D, Driver, and independent facts](docs/figures/cpnc-architecture.png)

*Figure 1. Control plane and evidence plane. The kernel holds execution authority; acceptance reads independent device/server facts.*

![One fact-grounded action](docs/figures/cbap-sequence.png)

*Figure 2. Authorization, device execution, fact return, and acceptance.*

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md). For automated agents and researchers, see [`AGENTS.md`](AGENTS.md), [`llms.txt`](llms.txt), and [`CITATION.cff`](CITATION.cff).

```text
          ┌──────────────────────────────────────────────┐
          │                   Agent                      │
          │       planner / policy / learned model       │
          └──────────────────────┬───────────────────────┘
                                 │ CBAP-U
                                 │ intent / action / lease
          ┌──────────────────────▼───────────────────────┐
          │               CPNC Kernel                    │
          │ capability · lease · fencing · approval      │
          │ estop · audit · independent-fact validation  │
          └──────────────────────┬───────────────────────┘
                                 │ CBAP-D
                                 │ device action / state
          ┌──────────────────────▼───────────────────────┐
          │                Driver / Adapter              │
          │     Minecraft · MCP · desktop · simulator    │
          └──────────────────────┬───────────────────────┘
                                 │
                       ┌─────────▼─────────┐
                       │ Device / Server   │
                       │ independent facts │
                       └───────────────────┘
```

- **CBAP-U:** Agent-side system-call and request surface.
- **CBAP Kernel:** sessions, capabilities, leases, fencing, approval, emergency
  stop, cancellation, audit, and fact validation.
- **CBAP-D:** device-side driver ABI.
- **Driver:** device/environment adapter; it does not decide task completion.
- **Device / Server:** independent source of facts.

See [`spec/README.md`](spec/README.md) and [`docs/REPO_LAYOUT.md`](docs/REPO_LAYOUT.md).

---

## 4. CBAP v1 Protocol Surface

CBAP v1 uses a local Unix socket and NDJSON:

```text
open / close
read / write / ioctl / poll
lease / release
estop / resume
stat / device_list
approval_list / approval_approve / approval_deny
admin_release / registry_reload
```

| Mechanism | Semantics |
|---|---|
| **Capability** | Per-agent device and operation permissions; ordinary agents have no estop/admin |
| **Lease** | Single writer per device; FIFO waiters; TTL; explicit release |
| **Fencing** | A stale owner is rejected after ownership changes |
| **Idempotency** | Same key does not repeat execution within the replay window; TTL and capacity bounds |
| **Approval** | Only policy-configured high-risk actions; estop needs no approval |
| **Estop / resume** | Estop latches; resume is a restricted operator/admin path |
| **Independent facts** | Acceptance reads independent device/server facts, not agent claims |
| **Audit** | Append-only JSONL, sequence, hash chain, checkpoint |

Normative details: [`spec/cbap-v1.md`](spec/cbap-v1.md).

---

## 5. Security and Evidence Model

CPNC does not assume that an agent is trusted, and does not equate a tool return
with a physical fact.

| Layer | Implemented controls |
|---|---|
| Identity | Private Unix socket; peer UID check; token/operator token separation; `O_NOFOLLOW` |
| Permissions | Device allowlist; separated read/write/lease/estop/admin capabilities |
| Concurrency | Per-device lease, FIFO, fencing, inflight limits |
| Failure handling | Fail-closed; reject unknown/stale input; explicit exception audit |
| Stop and recovery | Estop needs no agent approval; console has no resume endpoint; restricted resume |
| Audit | JSONL hash chain; checkpoint; optional HMAC; optional remote ack; fail-closed on write failure |
| Device isolation | MCP environment allowlist, rlimits, process-group cleanup, output caps, manifest pin |
| Supply chain and regression | Conformance, unit tests, silent-exception ratchet, secret scan, static checks, dependency audit |

Full controls and residual risks: [`docs/SECURITY-HARDENING.md`](docs/SECURITY-HARDENING.md),
[`docs/M1-Trust-Boundary.md`](docs/M1-Trust-Boundary.md),
[`docs/M2-Protocol-1.1.md`](docs/M2-Protocol-1.1.md),
[`docs/M3-Operator-Productization.md`](docs/M3-Operator-Productization.md), and
[`docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md`](docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md).

---

## 6. Reference Implementation and Agent Adapters

```text
kernel/                 CBAP Kernel: sessions / leases / security / estop / audit
console/                Local operator console
spec/                   CBAP v1 and device contracts
drivers/                Device drivers and adapters
agents/                 Agent adapter subrepositories
tests/                  Conformance, security, MCP, native, and body tests
tools/                  Conformance, fault injection, audit, scanning, acceptance tools
docs/                   Protocol, security, evaluation records, and paper drafts
archive/                Historical research notes and archived material
```

Active Agent adapters:

| Adapter | Device | Integration |
|---|---|---|
| [`agents/cyberdyne`](agents/cyberdyne/) | Minecraft bot | CBAP adapter; native task stack/hand is optional |
| [`agents/mcp-mineflayer`](agents/mcp-mineflayer/) | Minecraft MCP | MCP stdio JSON-RPC |
| [`agents/mindcraft`](agents/mindcraft/) | Minecraft agent | state / prompt / stop |
| [`agents/voyager`](agents/voyager/) | Minecraft agent | state / exec / forward / say / stop |

Historical engineering notes are archived under
[`archive/legacy-notes/`](archive/legacy-notes/) and are not current protocol
specification.

---

## 7. Evaluation and Reproducibility

Basic conformance check:

```bash
python3 tools/cbap_conformance.py --target fake
```

Current CI covers:

```text
Python compile
CBAP / CPNC tests
MCP tests
Native tests
Body tests
JS behavior tests
silent-exception ratchet
secret scan
ruff fatal rules
bandit high-severity gate
npm audit
```

Primary evaluation records:

- Randomized-world end-to-end acceptance (native adapter, cleared inventory,
  randomized location, server inventory fact):
  [`docs/NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md`](docs/NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md)
- Code review and residual risk:
  [`docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md`](docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md)
- MCP status and boundary:
  [`docs/MCP-UPSTREAM-STATUS.md`](docs/MCP-UPSTREAM-STATUS.md)

Limitations:

- The primary validation environment is a Minecraft sandbox, not a general
  physical robot.
- CPNC does not claim to solve JEPA/representation learning or physical safety.
- The audit chain is not a hardware root of trust.
- Historical reports are experimental records, not current normative clauses.

---

## 8. Documentation

Full index: [`docs/README.md`](docs/README.md).

Core entry points:

```text
NAMING.md                              naming hierarchy and terminology
spec/README.md                         specification entry point
spec/cbap-v1.md                        CBAP v1 specification
docs/CPNC-PAPER-DRAFT-2026-11-19.md    working paper draft
docs/EVALUATION-PROTOCOL.md            evaluation protocol, metrics, fault matrix, reporting gates
docs/SECURITY-HARDENING.md             security hardening and residual risk
docs/CBAP-参数手册.md                  protocol/kernel/driver/console parameters
docs/START-10MIN.md                    quick validation path
docs/REPO_LAYOUT.md                    main repository/subrepository/archive layout
```

---

## 9. Status and Limitations

```text
Reference implementation: CBAP v1
Source release: v1.7.6
Primary validation environment: Minecraft 1.21.1 sandbox
Active Agent adapters: 4
Main repository scope: protocol, kernel, security, audit, validation artifacts
```

```text
No physical-safety guarantee
No perception, representation-learning, or general-planning solution
No acceptance of agent self-report as physical fact
Minecraft-specific behavior is not general protocol semantics
Archived historical documents are not current specification
```

---

## 10. Citation, License, and Contributions

- Working paper draft: `docs/CPNC-PAPER-DRAFT-2026-11-19.md` (not submitted;
  verify the version before citing).
- License: MIT; third-party components and patches retain their own licenses.
  See [`LICENSE`](LICENSE), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md),
  and [`TRADEMARKS.md`](TRADEMARKS.md).
- Security disclosure: [`SECURITY.md`](SECURITY.md).
- Contributions: [`CONTRIBUTING.md`](CONTRIBUTING.md).
- Use boundaries: [`DISCLAIMER.md`](DISCLAIMER.md) and [`LEGAL/`](LEGAL/).

This is research software provided **AS IS**. Minecraft is a trademark of
Mojang Studios; this project is not affiliated with Mojang, Microsoft, NetEase,
or the other third parties listed in the notices.
