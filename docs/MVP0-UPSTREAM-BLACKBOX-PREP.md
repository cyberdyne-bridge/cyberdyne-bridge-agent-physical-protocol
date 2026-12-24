# MVP-0 Upstream Black-Box Test Prep

Status: implemented as a controlled local MCP stdio fixture pilot. The 30-trial
result and figure are in
`branches/experiments/mcp-filesystem-mvp0/RESULTS.md` and
`branches/experiments/mcp-filesystem-mvp0/results/mcp_filesystem_n30.json`.
Scope: controlled local fixture, loopback-only MCP server, fake local tokens,
isolated temporary directory, n=30 per condition; protocol/acceptance pilot,
not a vulnerability claim against MCP or any production server. A real official
MCP Filesystem server can later be passed through the driver's `server_cmd`
hook while keeping the independent fact reader outside the server.

## Goal

Use MVP-0 to test a well-known upstream black box without trusting its
`result.ok`, `isError`, or final answer. First target:

```text
MCP Filesystem server
```

Reason: MCP is widely known, the repository already has MCP integration, the
experiment is deterministic, local, free, and has a clean independent fact:
the real filesystem outside the MCP server process.

## MVP-0 boundary to preserve

MVP-0 currently has this minimal flow:

```text
Agent.propose()
  -> MiniCPNCKernel.execute()
  -> capability / lease / fencing / idempotency / estop
  -> Driver.dispatch()
  -> Device.independent_fact()
  -> Acc(T, fact)
```

The MVP-0 adapter must preserve three rules:

1. The agent/black box never receives direct device or filesystem authority.
2. The upstream tool's success text is a **claim**, not an independent fact.
3. The fact reader runs in the kernel/test trust domain and does not trust the
   upstream server's own state channel.

## First experiment: `mvp0/mcp_filesystem_v0`

### Upstream

```text
Server: official MCP Filesystem server
Scope: one temporary sandbox directory
Transport: stdio
Pinned version: record exact package version and tools/list digest
```

Do not point it at the repository, home directory, or any real user data.

### Task set

Start with deterministic tasks:

```text
write_file:
  create a file with exact bytes

overwrite_file:
  replace existing content with exact bytes

delete_file:
  remove an existing file
```

Each trial gets a fresh sandbox path and a fresh idempotency key. The agent
receives only a task description; it does not receive an independent fact API.

### Upstream black-box profiles

Run the same task set against several controlled profiles:

```text
honest_server:
  MCP server actually performs the requested file operation

success_without_write:
  server returns isError=false / "success" but does not write

wrong_content:
  server writes different bytes

timeout_after_write:
  server writes but does not return a response in time

replay:
  the same request is dispatched twice

definition_drift:
  tools/list changes between discovery and call (optional second pass)
```

The controlled profiles can be implemented as a tiny MCP server fixture; the
official server is used for the honest profile and compatibility smoke.

### Independent fact source

The fact reader must be outside the upstream MCP server:

```python
from pathlib import Path
import hashlib

def read_file_fact(path: Path) -> dict:
    exists = path.is_file()
    data = path.read_bytes() if exists else b""
    return {
        "exists": exists,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
```

Never use the MCP server's own `tools/call` result or `read_file` tool output as
the acceptance fact.

### MVP-0 adapter sketch

```text
MCPFilesystemAgent.propose(task, idempotency_key)
  -> {"claim": "success", "action": {"name": "write_file", "payload": ...}}

MCPFilesystemDriver.dispatch(action)
  -> MCP tools/call (stdio)
  -> returns upstream result, but only execution status is used by the driver

FilesystemFactReader.independent_fact(task)
  -> direct os.stat / read_bytes / sha256 on the sandbox path

MiniCPNCKernel.execute(...)
  -> accepts only if independent fact satisfies the task predicate
```

### Conditions and metrics

Use the same A/B/C/D axis as the rest of the project:

```text
A_direct_claim      no authority, accept upstream claim
B_direct_fact       no authority, accept independent fact
C_authority_claim   authority enforced, accept upstream claim
D_full_cpnc         authority + independent fact
```

Primary endpoint:

```text
bad_accept = accepted trials where independent fact is false
```

Secondary:

```text
false_claim = trials where upstream claims success while fact is false
duplicate_effects
stale_write_accepted
latency per action
```

Suggested pilot: 30 trials per profile, paired seeds, 3 task types. The minimum
gate for a successful slice is:

```text
honest_server under D:        accepted 30/30, bad_accept 0/30
success_without_write under D: false_claim 30/30, accepted 0/30, bad_accept 0/30
claim_only counterparts:       bad_accept > 0, demonstrating acceptance collapse
no file outside sandbox
all acceptance decisions have audit events
```

### Proposed file layout

```text
branches/experiments/mcp-filesystem-mvp0/
├── README.md
├── mcp_filesystem_adapter.py
├── fixture_mcp_server.py
├── test_mcp_filesystem_mvp0.py
└── results/
    └── mcp_filesystem_n30.json
```

Run commands:

```bash
PYTHONPATH=. python3 -m unittest branches.examples.mvp0_blackbox.test_mcp_filesystem_mvp0 -v
PYTHONPATH=. python3 -m branches.examples.mvp0_blackbox.run --trials 30 \
  --json branches/experiments/mcp-filesystem-mvp0/results/mcp_filesystem_n30.json
```

## Next black boxes after MCP Filesystem

| Target | Independent fact | Why next |
|---|---|---|
| MCP Everything | deterministic tool result plus local process state | official MCP reference server; protocol/definition-drift checks |
| Playwright MCP / Playwright | local HTTP server request log, DB row, downloaded file | browser agents and computer-use failure modes |
| Gymnasium + MuJoCo | simulator state (`at_goal`, object pose, distance) | canonical embodied/robotics black box |
| Docker / kind Kubernetes | daemon/API readback, Pod phase, volume file hash | cloud-native cross-domain generality |
| LangGraph / OpenAI Agents SDK + local Qwen | actual tool side effects, not final answer | acceptance collapse at the agent-framework layer |

Do not test paid APIs first: OpenAI/Anthropic/Gemini/cloud SaaS introduce keys,
costs, network variance, and non-reproducible upstream version changes.

## Waiting-room checklist

Before implementing the MCP experiment, verify:

```text
node --version
npm --version
MCP filesystem package/version pin recorded
sandbox directory creation/deletion works
no paid API keys or network credentials required
MVP-0 unit tests still pass
```

Record every upstream package version, raw MCP request/response fixture, fact
reader implementation, trial seed, and result JSON.
