# CPNC Figures

Current protocol figures live in this directory (SVG + PNG):

- `cpnc-architecture.*` — CPNC/CBAP layering and evidence flow.
- `cbap-sequence.*` — one fact-grounded action, authorization to acceptance.
- Graphviz sources: `cpnc-architecture.dot`, `cbap-sequence.dot`.

Regenerate:

```bash
dot -Tsvg cpnc-architecture.dot -o cpnc-architecture.svg
dot -Tpng -Gdpi=180 cpnc-architecture.dot -o cpnc-architecture.png
dot -Tsvg cbap-sequence.dot -o cbap-sequence.svg
dot -Tpng -Gdpi=180 cbap-sequence.dot -o cbap-sequence.png
```

Older diagrams are preserved under `archive/legacy-diagrams/` for provenance and
are not current protocol figures.
