# CPNC / CBAP Agent and Researcher Guide

This file is the short operating guide for automated coding agents and external
researchers working with this repository.

## Scope

- **CPNC** (*Critical Protocol: NEKXSR Core*) is an experimental,
  fact-grounded control-plane protocol family.
- **CBAP** is the Agent–device control subprotocol under CPNC (v1).
- **Acceptance collapse** is the failure mode in which acceptance depends only
  on agent claims rather than independent device/server facts.
- CPNC does not solve perception, representation learning, or general planning.
- See [`NAMING.md`](NAMING.md) for the canonical terminology.

## Read first

```text
README.md                              project overview
NAMING.md                              terminology and naming hierarchy
docs/ARCHITECTURE.md                   architecture and evidence flow
spec/README.md                         specification entry point
spec/cbap-v1.md                        CBAP v1 protocol
docs/README.md                         full documentation index
docs/EVALUATION-PROTOCOL.md            evaluation protocol and reporting gates
llms.txt                               machine-readable index for LLM agents
```

## Repository map

```text
kernel/        CBAP Kernel: sessions, leases, fencing, approvals, estop, audit
console/       Local operator console
spec/          CBAP v1, device contracts, schemas, examples
drivers/       CBAP-D drivers and adapters
agents/        Agent adapter subrepositories
body/          MC Body SDK and fake body
tests/         Conformance, security, MCP, native, body, JS tests
tools/         Conformance, fault injection, audit, scanning, acceptance tools
docs/          Protocol, security, evaluation, paper draft, figures
archive/       Historical research notes (not current specification)
```

## Validation commands

```bash
python3 -m compileall -q kernel agents tools
PYTHONPATH=. python3 -m unittest discover -s tests/cbap -p 'test_*.py'
PYTHONPATH=. python3 -m unittest discover -s tests/mcp -p 'test_*.py'
PYTHONPATH=. python3 -m unittest discover -s tests/native -p 'test_*.py'
PYTHONPATH=. python3 -m unittest discover -s tests/body -p 'test_*.py'
python3 tools/扫吞异常.py --baseline=tools/吞异常基线.json
python3 tools/secret_scan.py
```

Node checks:

```bash
cd agents/cyberdyne/hand/node && npm ci --ignore-scripts
node --test --experimental-test-coverage ../../../../tests/js/*.test.js
```

## Invariants for contributors

1. **Fact-grounded acceptance:** do not treat `result.ok`, tool return values,
   or model predictions as physical facts. Completion must come from
   independent device/server facts.
2. **Authority separation:** agents propose actions; the kernel grants
   capabilities and leases. Do not move device authority into agent code.
3. **Emergency stop asymmetry:** estop must not require agent approval; resume
   must remain a restricted operator/admin path.
4. **Fail closed, and report:** unknown input, stale state, exceptions, and
   audit failures must not be silently swallowed.
5. **No secrets or runtime state in commits:** do not commit credentials,
   runtime logs, or auto-generated plugin state files (for example
   `agents/cyberdyne/plugins/编组.json` and `车钩-自省.json`).
6. **Keep scope:** CBAP owns device control and evidence. Model/runtime, tool
   discovery, and agent-to-agent protocols remain adapters, not kernel features.
7. **Tests and conformance:** protocol changes require corresponding tests,
   conformance cases, and updated specification text.

## Security boundaries

The kernel assumes it is trusted and the agent is not. Out-of-scope threats
include a compromised host/root, compromised device firmware, and leaked audit
signing keys. See:

```text
docs/SECURITY-HARDENING.md
docs/M1-Trust-Boundary.md
SECURITY.md
```

## Archive policy

Material under `archive/legacy-notes/` and `archive/site-research/` is kept for
provenance and may use older terminology. It is not current normative
specification.
