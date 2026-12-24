# CPNC / CBAP Documentation Index

This index separates the current protocol specification, security material,
evaluation records, implementation notes, and archived historical research.

## 1. Protocol and specification

| Document | Purpose |
|---|---|
| [`../NAMING.md`](../NAMING.md) | Naming hierarchy and conceptual terminology (CPNC, CBAP, acceptance collapse) |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Architecture, evidence flow, figures |
| [`../AGENTS.md`](../AGENTS.md) | Guide for automated agents and researchers |
| [`../llms.txt`](../llms.txt) | Machine-readable documentation index |
| [`../CITATION.cff`](../CITATION.cff) | Citation metadata |
| [`figures/README.md`](figures/README.md) | Current protocol figures and regeneration commands |
| [`../spec/README.md`](../spec/README.md) | Specification entry point |
| [`../spec/cbap-v1.md`](../spec/cbap-v1.md) | CBAP v1 Agent–device control subprotocol |
| [`../spec/conformance-v1.md`](../spec/conformance-v1.md) | Conformance contract |
| [`AGENT-PROTOCOL-ROADMAP.md`](AGENT-PROTOCOL-ROADMAP.md) | Protocol scope, boundaries, and long-term plan |
| [`REPO_LAYOUT.md`](REPO_LAYOUT.md) | Main repository, agent adapters, and archive layout |

## 2. Security and trust boundary

| Document | Purpose |
|---|---|
| [`SECURITY-HARDENING.md`](SECURITY-HARDENING.md) | Security controls and residual risk |
| [`M1-Trust-Boundary.md`](M1-Trust-Boundary.md) | Trust boundary, isolation, audit anchors, recovery |
| [`M2-Protocol-1.1.md`](M2-Protocol-1.1.md) | Feature negotiation, polling, TCP/TLS |
| [`M3-Operator-Productization.md`](M3-Operator-Productization.md) | Lease, approval, MCP onboarding, probing |
| [`DEVICE-PARITY.md`](DEVICE-PARITY.md) | Device contracts, policy, quotas, trust, portal |
| [`ENTERPRISE-CODE-REVIEW-2026-11-19.md`](ENTERPRISE-CODE-REVIEW-2026-11-19.md) | Independent code/security review and release evidence |
| [`CODE-AUDIT-2026-10-26.md`](CODE-AUDIT-2026-10-26.md) | Historical code audit (retained with terminology note) |

## 3. Implementation and operations

| Document | Purpose |
|---|---|
| [`CBAP-内核化设计-2026-10-23.md`](CBAP-内核化设计-2026-10-23.md) | Kernel design |
| [`CBAP-参数手册.md`](CBAP-参数手册.md) | Protocol/kernel/driver/console parameters |
| [`CBAP-OS-Host-Bridge.md`](CBAP-OS-Host-Bridge.md) | CPNC OS and host bridge |
| [`MC-BODY-API.md`](MC-BODY-API.md) | MC Body API v0 |
| [`MC-BODY-ADR.md`](MC-BODY-ADR.md) | MC Body architecture decision |
| [`../console/README.md`](../console/README.md) | Operator console |
| [`../drivers/mcp_device/README.md`](../drivers/mcp_device/README.md) | MCP device driver and fact validation |
| [`START-10MIN.md`](START-10MIN.md) | Minimal validation path |

## 4. Evaluation and research

| Document | Purpose |
|---|---|
| [`CPNC-PAPER-DRAFT-2026-11-19.md`](CPNC-PAPER-DRAFT-2026-11-19.md) | Working paper draft: fact-grounded control and acceptance collapse |
| [`EVALUATION-PROTOCOL.md`](EVALUATION-PROTOCOL.md) | Evaluation protocol: conditions, metrics, fault matrix, statistics, artifact schema |
| [`NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md`](NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md) | Randomized-world end-to-end acceptance |
| [`P1-LOCAL-AI-WORKPLAN.md`](P1-LOCAL-AI-WORKPLAN.md) | Local-model task division and acceptance protocol |
| [`MCP-UPSTREAM-STATUS.md`](MCP-UPSTREAM-STATUS.md) | MCP upstream status and local mitigation |
| [`MCP-protocol-security-2026-10-24.md`](MCP-protocol-security-2026-10-24.md) | MCP protocol security analysis |
| [`MCP-device-audit-2026-10-24.md`](MCP-device-audit-2026-10-24.md) | MCP device fact-audit |
| [`CPNC-JEPA-INTACT-OVERVIEW.svg`](CPNC-JEPA-INTACT-OVERVIEW.svg) | Relationship between CPNC and SADL/INTACT |

## 5. Agent adapters

```text
agents/cyberdyne/          native Minecraft agent adapter
agents/mcp-mineflayer/     MCP Minecraft body
agents/mindcraft/          Mindcraft adapter
agents/voyager/            Voyager bridge adapter
```

Each adapter owns its own contract, driver/adapter, smoke test, and documentation.

## 6. Archive

Historical engineering notes, diaries, milestone reports, and early design
records are preserved under [`archive/legacy-notes/`](../archive/legacy-notes/).
They are provenance material, not current normative specification.
