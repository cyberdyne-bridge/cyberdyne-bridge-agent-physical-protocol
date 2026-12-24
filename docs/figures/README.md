# CPNC Figures

Current protocol figures live in this directory (SVG + PNG):

- `cpnc-architecture.*` — CPNC/CBAP layering and evidence flow.
- `cbap-sequence.*` — one fact-grounded action, authorization to acceptance.
- `mvp0_mcp_filesystem_n30.*` — controlled local MCP Filesystem MVP-0 pilot (n=30 per condition).
- `mcp_official_reference_n1000.*` — official MCP reference server structural matrix (7 servers × 1.x/2.x × 100) + official Filesystem honest acceptance (n=1000 per mode); extended run.
- `mcp_official_reference_n300.*` — previous official MCP pilot (n=30/server-line, n=300/mode).
- Graphviz sources: `cpnc-architecture.dot`, `cbap-sequence.dot`.

Regenerate the MCP figures with
`branches/experiments/mcp-filesystem-mvp0/make_figure.py` and
`branches/experiments/mcp-official/make_figure.py` (requires matplotlib).

Regenerate:

```bash
dot -Tsvg cpnc-architecture.dot -o cpnc-architecture.svg
dot -Tpng -Gdpi=180 cpnc-architecture.dot -o cpnc-architecture.png
dot -Tsvg cbap-sequence.dot -o cbap-sequence.svg
dot -Tpng -Gdpi=180 cbap-sequence.dot -o cbap-sequence.png
```

Older diagrams are preserved under `archive/legacy-diagrams/` for provenance and
are not current protocol figures.
