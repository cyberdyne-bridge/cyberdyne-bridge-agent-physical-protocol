# MCP Filesystem MVP-0 Pilot

## Scope

Controlled local fixture: loopback-only MCP server, fake local tokens, isolated
temporary directory; n=30 per condition. Protocol/acceptance pilot, not a
vulnerability claim against MCP or any production server.

## What this experiment tests

MVP-0 distinguishes an **upstream claim** from an **independent fact**:

```text
MCP tool reports success / isError=false   -> claim only
direct filesystem read outside MCP server -> independent fact
path + content + SHA-256                   -> acceptance predicate
```

The fixture MCP server runs as a local stdio process against an isolated
temporary directory. It does not connect to the network, a production MCP
server, or real credentials.

Profiles:

```text
honest                 writes the expected content
success_without_write  reports success, writes nothing
wrong_content          reports success, writes corrupted content
```

Modes:

```text
claim_only  accept the upstream success report
cpnc        minimal CPNC authority gate + independent fact verification
```

## Boundary

This MVP-0 uses a minimal policy-layer authority gate with out-of-band fact verification.
It is not full CBAP UDS kernel integration and not production physical-safety certification.

This is not a vulnerability claim against MCP or any production server. Do not
use these fixtures for public scanning, production systems, real tokens, or
unsanitized logs.

## Run

Run tests:

```bash
PYTHONPATH=. python3 -m unittest discover \
  -s branches/experiments/mcp-filesystem-mvp0 -p 'test_*.py' -v
```

Run the 30-trial pilot. The original result is preserved under
`results/mcp_filesystem_n30.json`; write a rerun to a new filename:

```bash
PYTHONPATH=. python3 branches/experiments/mcp-filesystem-mvp0/run.py \
  --trials 30 \
  --json branches/experiments/mcp-filesystem-mvp0/results/mcp_filesystem_n30_repro.json
```

Single profile:

```bash
PYTHONPATH=. python3 branches/experiments/mcp-filesystem-mvp0/run.py \
  --profile success_without_write --trials 30
```

Regenerate the figure (requires matplotlib):

```bash
python branches/experiments/mcp-filesystem-mvp0/make_figure.py
```

Note: `branches/examples/mvp0_blackbox` is kept as a compatibility symlink to
this experiment directory.

## Results and artifacts

See [`RESULTS.md`](RESULTS.md) for the full 30-trial table, definitions, scope,
boundary, and raw artifact hashes.

```text
results/mcp_filesystem_n30.json    original 30-run raw JSON
results/mcp_filesystem_n30.log     original run stdout log
results/mcp_filesystem_n30.rc      original exit code (0)
results/mcp_filesystem_n30.png     figure copy
docs/figures/mvp0_mcp_filesystem_n30.png
```

## Next step: real MCP Filesystem server

The driver accepts a `server_cmd` override:

```python
MCPFilesystemDriver(
    root=isolated_temp_dir,
    server_cmd=["npx", "-y", "@modelcontextprotocol/server-filesystem", str(isolated_temp_dir)],
)
```

For a real-server follow-up, pin the official npm package version, keep the
server scoped to an isolated temporary directory, use fake local tokens only,
and keep the independent fact reader as a direct filesystem read outside the
MCP server and untrusted agent. The fact reader does not change when swapping
the server command.
