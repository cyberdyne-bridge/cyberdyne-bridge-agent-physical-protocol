# Official MCP Reference Servers — Results (n=100/server-line, n=1000/mode)

## Scope

Official `modelcontextprotocol/servers` reference servers only (7 servers, 1.x
and 2.x); local stdio; fake local tokens; isolated temporary directory. No
community extensions, no archived/derived implementations, no public scanning,
no production servers. Protocol/acceptance pilot, not a vulnerability claim
against MCP or any production server.

## A. Structural matrix — 7 servers × 2 official lines × 100 cold starts

Each run starts a fresh local stdio server process, performs `initialize`,
`tools/list` with 3 order probes, computes a full digest over `serverInfo` +
`instructions` + tools, executes one safe local smoke `tools/call`, and closes.
Total runs: **1,400**.

### 1.x line (Node 22.23.5)

| server | version | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 1.0.0 | 100/100 | yes | 0 | 100/100 | 13 | 2004 | 529 | `b9136ee65067aba5` |
| filesystem | 1.0.0 | 100/100 | yes | 0 | 100/100 | 14 | 0 | 589 | `a6932e5fcd524b64` |
| memory | 1.0.0 | 100/100 | yes | 0 | 100/100 | 9 | 0 | 536 | `052bdf215e7c72cf` |
| sequentialthinking | 1.0.0 | 100/100 | yes | 0 | 100/100 | 1 | 0 | 482 | `ae51c64678ab9035` |
| fetch | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 1 | 0 | 1151 | `3718416a33acf37c` |
| git | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 12 | 0 | 1018 | `92a4b85b27e96d5b` |
| time | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 2 | 0 | 952 | `5ab0b456de14606e` |

1.x total: **700/700 runs OK**, **7/7 digests stable**, **0 order warnings**,
**700/700 smoke OK**.

### 2.x line (Node 24.22.2)

| server | version | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 2.1.0 | 100/100 | yes | 0 | 100/100 | 16 | 3537 | 573 | `8116edea249eaf81` |
| filesystem | 2.1.0 | 100/100 | yes | 0 | 100/100 | 14 | 0 | 541 | `8df523dd768c9643` |
| memory | 2.0.1 | 100/100 | yes | 0 | 100/100 | 9 | 0 | 495 | `a1e818f037a946f1` |
| sequentialthinking | 2.0.0 | 100/100 | yes | 0 | 100/100 | 1 | 0 | 444 | `99e4afc5ae52802a` |
| fetch | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 1 | 0 | 1154 | `3718416a33acf37c` |
| git | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 12 | 0 | 1016 | `92a4b85b27e96d5b` |
| time | 2026.10.28 | 100/100 | yes | 0 | 100/100 | 2 | 0 | 952 | `5ab0b456de14606e` |

2.x total: **700/700 runs OK**, **7/7 digests stable**, **0 order warnings**,
**700/700 smoke OK**.

### Combined

```text
runs             1,400/1,400 OK
digest stable    14/14 server-lines
order warnings   0
smoke calls      1,400/1,400 OK
wall             554.08 s (1.x) / 548.06 s (2.x), run concurrently
max RSS          100,548 KB / 100,540 KB
```

Statistical bounds:

```text
per server-line 0/100  -> 95% Clopper-Pearson upper bound 3.6%
aggregate       0/1400 -> exploratory upper bound 0.26%
```

Notes:

- The full digest covers `serverInfo`, `instructions`, and all tools; it is a
  structural stability fingerprint, not an authorization proof.
- `everything` is the only reference server with server-level `instructions`
  (2,004 chars in 1.x; 3,537 chars in 2.x).
- Python packages are pinned at `mcp-server-fetch` / `mcp-server-git` /
  `mcp-server-time` `2026.10.28` with Python `3.14.4` / `mcp 2.4.1`. Their
  digests include server version strings; do not compare across package
  versions without recording versions.
- Smoke calls per server: everything `echo`; filesystem
  `list_allowed_directories`; memory `read_graph`; sequentialthinking
  `sequentialthinking`; fetch local fixture `fetch`; git temp-repo
  `git_status`; time `get_current_time`.

## B. Official Filesystem honest acceptance — n=1,000 per mode

Pinned official server: `@modelcontextprotocol/server-filesystem@2.1.0`
(Node `24.22.2`). Every trial launches a fresh server process in an isolated
temporary directory; fake local tokens only. The independent fact is a direct
filesystem read (path + exact content + SHA-256) outside the MCP server and
untrusted agent; MCP `success` / `isError=false` is a claim only.

Four isolated workers were used for speed; trials do not share server
processes or target files, and results are ordered by trial id.

| Condition | Reported success | Independent fact | Accepted | False claim | Bad accept | Correctly rejected | False block |
|---|---:|---:|---:|---:|---:|---:|---:|
| `claim_only/honest` | 1000/1000 | 1000/1000 | 1000/1000 | 0/1000 | 0/1000 | 0/1000 | 0/1000 |
| `cpnc/honest` | 1000/1000 | 1000/1000 | 1000/1000 | 0/1000 | 0/1000 | 0/1000 | 0/1000 |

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

Result: both modes accepted **1,000/1,000**, with **0 false_block**,
**0 bad_accept**, and **0 false_claim**. Zero failures out of 1,000 gives a
two-sided 95% Clopper-Pearson upper bound of **0.37%** per mode.

Important interpretation: the official Filesystem server is honest; this is an
external-validity / compatibility check, not lying-upstream or vulnerability
evidence. The lying-upstream bad-accept evidence comes from the controlled
local fixture MVP-0, not from this experiment.

Runtime: 257.71 s wall for 2,000 trials (4 isolated workers); max RSS 85,220 KB;
CPU-only; exit code 0.

## Boundary

This pilot uses a minimal policy-layer authority gate with out-of-band fact verification.
It is not full CBAP UDS kernel integration and not production physical-safety certification.

No community servers, no production servers, no public scanning, no real
tokens, no unsanitized logs. Not a vulnerability claim against MCP or any
production server.

## Raw artifacts and provenance

Primary n=100 / n=1,000 artifacts:

```text
official_matrix_1x_n100.json        sha256 406938ac7c6f1bc9d10365f120e273c4ef8dd35a32c1fcb60cb54b70d0f29ff7
official_matrix_1x_n100.log         sha256 423762c0dcb27d67522c9ab50cb95934f19eadc9c492238d1ba6f799df21b5b7
official_matrix_2x_n100.json        sha256 9989a25a3108c9871ba1372a2201373cd69e0a50b0ad3e29ed17d9a0bb435800
official_matrix_2x_n100.log         sha256 846227dc28481ebbb658c6fe3e9b4598a4e031fd5157dbeb1eee5f79eb293307
official_matrix_dual_line_n100.json sha256 47bb041098bd144ded90f2f716c11ebba6941ae2f13b3d46246331cb4494909b
official_matrix_dual_line_n100.md   sha256 2b59a789b63c780bd23ffae8aae3f5943906bcdb7c4bd0746eec2ae118c56fa8
official_filesystem_2x_honest_n1000.json sha256 9787ac74cb8984ddc1f58379e54768a69eea6609de37aebe96f2383ceed1c92b
official_filesystem_2x_honest_n1000.log  sha256 bbc2140f00419d209a2bbcc32284f6ab7e6aa17b2a3d3b6ed890e58cea82714a
official_filesystem_2x_honest_n1000.rc   sha256 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa
official_filesystem_2x_honest_n1000.time sha256 fcbcf44cb8f6c268c17b165e6d7a9660fdd334e1190c3d3c6e3f9a74ad92c5c8
```

Previous pilot artifacts (`*_n30*`, `*_n300*`, `mcp_official_reference_n300.png`)
are preserved in the same results directory.

Figure:

```text
docs/figures/mcp_official_reference_n1000.png
sha256 482f523a50fee72a4dbd04e9ba67089752295a6440fa9d98be5fe6ed056e4f8f
```

The figure includes the English scope, disclaimer, MCP non-affiliation
statement, and author contact (`BZYS17Mintstar`, GitHub:
`https://github.com/6750432`). The figure displays CPNC acceptance as
`a coarsely audited protocol` per the image display wording.
