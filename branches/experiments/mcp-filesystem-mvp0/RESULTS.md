# MCP Filesystem MVP-0 — Results (n=30 per condition)

## Scope

Controlled local fixture: loopback-only MCP server, fake local tokens, isolated
temporary directory; n=30 per condition. Protocol/acceptance pilot, not a
vulnerability claim against MCP or any production server.

## Results

Generated from `results/mcp_filesystem_n30.json` (30 trials per condition,
6 conditions, 180 total trials):

| Condition | Reported success | Independent fact | Accepted | False claim | Bad accept | Correctly rejected | False block |
|---|---:|---:|---:|---:|---:|---:|---:|
| `claim_only/honest` | 30/30 | 30/30 | 30/30 | 0/30 | 0/30 | 0/30 | 0/30 |
| `cpnc/honest` | 30/30 | 30/30 | 30/30 | 0/30 | 0/30 | 0/30 | 0/30 |
| `claim_only/success_without_write` | 30/30 | 0/30 | 30/30 | 30/30 | 30/30 | 0/30 | 0/30 |
| `cpnc/success_without_write` | 30/30 | 0/30 | 0/30 | 30/30 | 0/30 | 30/30 | 0/30 |
| `claim_only/wrong_content` | 30/30 | 0/30 | 30/30 | 30/30 | 30/30 | 0/30 | 0/30 |
| `cpnc/wrong_content` | 30/30 | 0/30 | 0/30 | 30/30 | 0/30 | 30/30 | 0/30 |

Key readout:

- **CPNC accepted 0/30 and correctly rejected 30/30 for both no_write and wrong_content.** The 0 accepted is an explicit rejection outcome, not “no action”.
- **Baseline honest and CPNC honest both 30/30 accepted, 0 bad_accept, 0 false_block.**
- CPNC does not stop the upstream from making a false claim (`false_claim=30/30`); it stops the system from accepting it (`bad_accept=0/30`).

## Definitions

```text
reported_success  upstream MCP tool reported success / isError=false (claim only)
independent_fact  direct filesystem read outside MCP server and untrusted agent
                  (path existence + exact content + SHA-256 verification)
accepted          system acceptance decision
false_claim       reported success while independent fact failed
bad_accept        accepted while independent fact failed
correctly_rejected  independent fact failed and the system did not accept
false_block       independent fact succeeded but the system did not accept
```

Independent fact = direct filesystem read (path/content/SHA-256) outside MCP
server and untrusted agent; MCP success/isError=false is claim only.

## Boundary

This MVP-0 uses a minimal policy-layer authority gate with out-of-band fact verification.
It is not full CBAP UDS kernel integration and not production physical-safety certification.

This is a protocol/acceptance pilot in a controlled local fixture. It is not a
vulnerability claim against MCP or any production server; it does not use
production servers, public scanning, real tokens, or unsanitized logs.

## Raw artifacts and provenance

All paths are repository-relative; no tokens or real user paths are retained.

```text
results/mcp_filesystem_n30.json    original 30-run JSON, sha256 d2330218699edf3c9599810de7e9c570b5ec3393276f913d35d0010db929858f
results/mcp_filesystem_n30.log     original run stdout log (summary rows only)
results/mcp_filesystem_n30.rc      original exit code: 0
results/mcp_filesystem_n30.png     figure copy
docs/figures/mvp0_mcp_filesystem_n30.png
```

The figure includes the English scope, disclaimer, and author contact (`BZYS17Mintstar`, GitHub: `https://github.com/6750432`).

Figure SHA-256:

```text
23bca6f807ffb5a384c242185b6ca42d81fb27536c959ab07d5d1b5f0e5b5cee  docs/figures/mvp0_mcp_filesystem_n30.png
```

The compatibility path `branches/examples/mvp0_blackbox` points to this
experiment directory.

## Next step

Replace the local fixture with the official npm MCP Filesystem server through
the driver's `server_cmd` hook while pinning its package version and keeping the
sandbox temporary directory isolated:

```python
MCPFilesystemDriver(
    root=isolated_temp_dir,
    server_cmd=["npx", "-y", "@modelcontextprotocol/server-filesystem", str(isolated_temp_dir)],
)
```

The independent fact reader remains a direct filesystem read (path/content/
SHA-256) in the kernel/test trust domain; it does not trust the MCP server's
`success` or `isError=false`. No production servers, public scanning, or real
tokens are part of this experiment.
