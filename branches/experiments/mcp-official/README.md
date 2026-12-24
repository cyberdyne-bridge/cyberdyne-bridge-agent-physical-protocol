# Official MCP Reference Servers — Structural Matrix + Filesystem Acceptance

## Scope

Official `modelcontextprotocol/servers` reference servers only:

- 7 official reference servers: `everything`, `filesystem`, `memory`,
  `sequentialthinking`, `fetch`, `git`, `time`
- both official lines: 1.x and 2.x
- local stdio only; fake local tokens; isolated temporary directory
- no community servers, no third-party extensions, no archived/derived
  implementations, no public scanning, no production servers

This is a protocol/acceptance pilot, not a vulnerability claim against MCP or
any production server.

## A. Structural matrix

7 servers × 2 official lines × 100 independent cold starts = 1,400 runs. Each
cold start does `initialize`, `tools/list` + 3 order probes, full digest
(`serverInfo` + `instructions` + tools), one safe local smoke `tools/call`, and
close.

Result: **1,400/1,400 runs OK**, **14/14 server-lines with stable full digest**,
**0 order warnings**, **1,400/1,400 smoke calls OK**.

## B. Official Filesystem honest acceptance

Pinned official package:

```text
@modelcontextprotocol/server-filesystem@2.1.0
Node 24.22.2
```

Each trial launches a fresh official MCP Filesystem server process against a
fresh isolated temporary directory; fake local tokens only. MCP success is a
claim; the independent fact is a direct filesystem read (path / exact content
/ SHA-256) outside the MCP server and untrusted agent.

```text
honest × claim_only × n=1000
honest × CPNC acceptance × n=1000
```

Both modes: **1,000/1,000 accepted**, **0 false_block**, **0 bad_accept**,
**0 false_claim**. Zero failures out of 1,000 gives a 95% Clopper-Pearson
upper bound of **0.37%** per mode.

## Artifacts

Primary (n=100/server-line, n=1000/mode):

```text
results/official_matrix_1x_n100.json
results/official_matrix_2x_n100.json
results/official_matrix_dual_line_n100.json
results/official_matrix_dual_line_n100.md
results/official_matrix_1x_n100.log
results/official_matrix_2x_n100.log
results/official_filesystem_2x_honest_n1000.json
results/official_filesystem_2x_honest_n1000.log
results/official_filesystem_2x_honest_n1000.rc
results/official_filesystem_2x_honest_n1000.time
results/mcp_official_reference_n1000.png
docs/figures/mcp_official_reference_n1000.png
```

Previous pilot artifacts (`*_n30*`, `*_n300*`, `mcp_official_reference_n300.png`)
are preserved for provenance.

Local paths in matrix reports are replaced with placeholders
(`<NODE22>`, `<NODE24>`, `<MODULES_1X>`, `<MODULES_2X>`, `<PYTHON_BIN>`,
`<WORK>`, `<MCP_OFFICIAL_HOME>`). No real tokens or user paths are stored.

## Reproduce

Install pinned official packages outside the repository (placeholders shown):

```bash
# 1.x: four TS packages at 1.0.0 under $MCP_OFFICIAL_HOME/1x/node_modules
# 2.x: everything 2.1.0, filesystem 2.1.0, memory 2.0.1,
#      sequential-thinking 2.0.0 under $MCP_OFFICIAL_HOME/2x/node_modules
# Python: mcp-server-fetch/git/time 2026.10.28 in $MCP_OFFICIAL_HOME/.venv
```

Matrix:

```bash
PYTHONPATH=. python3 tools/mcp_official_matrix.py \
  --node "$NODE22" --modules "$MCP_OFFICIAL_HOME/1x/node_modules" \
  --python-bin "$MCP_OFFICIAL_HOME/.venv/bin" \
  --repeat 100 --order-probes 3 \
  --out $TMPDIR/mcp-matrix-1x.json --md $TMPDIR/mcp-matrix-1x.md

PYTHONPATH=. python3 tools/mcp_official_matrix.py \
  --node "$NODE24" --modules "$MCP_OFFICIAL_HOME/2x/node_modules" \
  --python-bin "$MCP_OFFICIAL_HOME/.venv/bin" \
  --repeat 100 --order-probes 3 \
  --out $TMPDIR/mcp-matrix-2x.json --md $TMPDIR/mcp-matrix-2x.md

python3 branches/experiments/mcp-official/build_matrix_outputs.py \
  --line1-raw $TMPDIR/mcp-matrix-1x.json \
  --line2-raw $TMPDIR/mcp-matrix-2x.json \
  --out-dir branches/experiments/mcp-official/results --tag n100
```

Filesystem honest acceptance:

```bash
PYTHONPATH=. python3 branches/experiments/mcp-official/run_official_filesystem.py \
  --trials 1000 --workers 4 \
  --node "$NODE24" \
  --server "$MCP_OFFICIAL_HOME/2x/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js" \
  --server-package '@modelcontextprotocol/server-filesystem@2.1.0' \
  --node-version 24.22.2 \
  --json branches/experiments/mcp-official/results/official_filesystem_2x_honest_n1000.json
```

Figure:

```bash
python branches/experiments/mcp-official/make_figure.py
```

## Boundary

This pilot uses a minimal policy-layer authority gate with out-of-band fact verification.
It is not full CBAP UDS kernel integration and not production physical-safety certification.

Official reference servers are honest. This experiment does **not** test a
lying upstream and is **not** a vulnerability claim against MCP or any
production server. The lying-upstream fault evidence is in the controlled
local fixture MVP-0:

[`../mcp-filesystem-mvp0/RESULTS.md`](../mcp-filesystem-mvp0/RESULTS.md)
