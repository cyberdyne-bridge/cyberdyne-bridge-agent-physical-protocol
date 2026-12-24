#!/usr/bin/env python3
"""Generate the official-MCP matrix + Filesystem acceptance figure."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MATRIX = HERE / "results/official_matrix_dual_line_n100.json"
FS = HERE / "results/official_filesystem_2x_honest_n1000.json"
OUT = REPO / "docs/figures/mcp_official_reference_n1000.png"
COPY = HERE / "results/mcp_official_reference_n1000.png"

matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
fs = json.loads(FS.read_text(encoding="utf-8"))
servers = [s["name"] for s in matrix["line1"]["servers"]]
line1_ok = [s["ok"] for s in matrix["line1"]["servers"]]
line2_ok = [s["ok"] for s in matrix["line2"]["servers"]]
claim = fs["claim_only/honest"]
audited = fs["cpnc/honest"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.titlesize": 12.0, "axes.labelsize": 10.5,
    "figure.facecolor": "white", "axes.facecolor": "white",
})
fig = plt.figure(figsize=(15.0, 12.8), dpi=180)
ax = fig.add_axes([0.065, 0.49, 0.455, 0.35])
ax2 = fig.add_axes([0.675, 0.49, 0.29, 0.35])

# Panel A: official reference server cold-start stability (7 servers x 2 lines x 30)
x = np.arange(len(servers)); w = 0.35
b1 = ax.bar(x - w / 2, line1_ok, w, label="Official 1.x (Node 22)", color="#2a9d8f")
b2 = ax.bar(x + w / 2, line2_ok, w, label="Official 2.x (Node 24)", color="#457b9d")
for bars in (b1, b2):
    for b in bars:
        h = b.get_height()
        ax.annotate(f"{int(h)}", (b.get_x() + b.get_width() / 2, h), ha="center",
                    va="bottom", fontsize=7.8, xytext=(0, 2), textcoords="offset points")
ax.set_xticks(x)
ax.set_xticklabels([s.replace("sequentialthinking", "sequential\nthinking") for s in servers], fontsize=8.0)
ax.set_ylim(0, 115)
ax.set_ylabel("Cold starts (n = 100 per server-line)")
ax.set_title("A. Official reference servers: cold-start stability", loc="left", fontweight="bold")
ax.grid(axis="y", alpha=0.25); ax.set_axisbelow(True)
ax.axhline(100, color="#999999", linestyle="--", linewidth=0.8, alpha=0.6)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=2, frameon=False, fontsize=8.4)
ax.text(-0.45, 109.0, "1400/1400 runs OK  ·  14/14 digest stable  ·  0 order warnings  ·  1400/1400 smoke OK",
        fontsize=7.7, color="#344054", ha="left", va="center")

# Panel B: official Filesystem 2.1.0 honest acceptance (n=300 per mode)
modes = ["claim_only", "a coarsely audited\nprotocol"]
metrics = [
    ("Reported success (claim)", [claim["reported_success"], audited["reported_success"]], "#f4a261"),
    ("Independent fact success", [claim["fact_success"], audited["fact_success"]], "#2a9d8f"),
    ("System accepted", [claim["accepted"], audited["accepted"]], "#457b9d"),
]
x2 = np.arange(len(modes)); w2 = 0.25
for j, (label, vals, color) in enumerate(metrics):
    bars = ax2.bar(x2 + (j - 1) * w2, vals, w2, label=label, color=color)
    for b in bars:
        h = b.get_height()
        ax2.annotate(f"{int(h)}", (b.get_x() + b.get_width() / 2, h), ha="center",
                     va="bottom", fontsize=8.0, xytext=(0, 2), textcoords="offset points")
ax2.set_xticks(x2); ax2.set_xticklabels(modes, fontsize=8.6)
ax2.set_ylim(0, 1220)
ax2.set_ylabel("Trials (n = 1,000 per mode)")
ax2.set_title("B. Official Filesystem 2.1.0: honest acceptance", loc="left", fontweight="bold")
ax2.grid(axis="y", alpha=0.25); ax2.set_axisbelow(True)
for xx in x2:
    ax2.text(xx, 1135, "accepted 1000/1000\nbad_accept 0 · false_block 0", ha="center",
             va="center", fontsize=7.2, color="#344054")
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=1, frameon=False, fontsize=8.1)

# Title and Scope.
fig.text(0.055, 0.982, "MCP official reference servers: stability matrix and Filesystem fact acceptance",
         fontsize=15.5, fontweight="bold", ha="left")
fig.text(0.055, 0.947,
         "Scope: official modelcontextprotocol/servers reference servers only (7 servers, 1.x and 2.x); local stdio; fake local tokens; isolated temporary directory.",
         fontsize=8.8, color="#444444", ha="left")
fig.text(0.055, 0.924,
         "No community extensions, no public scanning, no production servers; protocol/acceptance pilot, not a vulnerability claim against MCP or any production server.",
         fontsize=8.8, color="#444444", ha="left")

# Caption.
caption_lines = [
    "Official matrix: 7 servers x 2 lines x 100 cold starts = 1,400 runs; 1400/1400 OK, 14/14 digest stable, 0 order warnings, 1400/1400 smoke calls OK.",
    "Official Filesystem 2.1.0 honest acceptance: claim_only and a coarsely audited protocol both 1000/1000 accepted; 0 bad_accept, 0 false_block, 0 false_claim.",
    "Independent fact = direct filesystem read (path/content/SHA-256) outside MCP server and untrusted agent; MCP success/isError=false is claim only.",
    "Zero failures out of 1,000 gives a 95% Clopper-Pearson upper bound of 0.37% per mode; this is honest-server compatibility evidence, not lying-upstream fault evidence.",
    "Boundary: This pilot uses a minimal policy-layer authority gate with out-of-band fact verification.",
    "It is not full CBAP UDS kernel integration and not production physical-safety certification.",
    "Official reference servers are honest: bad_accept fault evidence comes from the controlled local fixture MVP-0, not from this run.",
]
y0 = 0.315
for i, line in enumerate(caption_lines):
    italic = line.startswith("Official reference servers are honest")
    fig.text(0.055, y0 - i * 0.0187, line, fontsize=8.15, color="#333333",
             style="italic" if italic else "normal", ha="left")

# English disclaimer and author contact.
box = FancyBboxPatch((0.045, 0.025), 0.91, 0.160,
                     boxstyle="round,pad=0.004,rounding_size=0.012",
                     transform=fig.transFigure, facecolor="#f4f7fb",
                     edgecolor="#b8c4d9", linewidth=0.9, zorder=0)
fig.patches.append(box)
fig.text(0.06, 0.172, "DISCLAIMER & CONTACT", fontsize=8.8, fontweight="bold", color="#1f2937", ha="left")
disclaimer_lines = [
    'Research and protocol-evaluation pilot only. Provided "as is", without warranty of any kind; use at your own risk.',
    "Official reference server scope only: local stdio, isolated temporary directory, fake local tokens. No community extensions, no production servers, no public scanning, no real credentials.",
    "Not full CBAP UDS kernel integration or production physical-safety certification.",
    "Not affiliated with, endorsed by, or connected to MCP or its official maintainers.",
    "Author / contact: BZYS17Mintstar  ·  GitHub: https://github.com/6750432",
    "Repository: https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol",
]
for i, line in enumerate(disclaimer_lines):
    fig.text(0.06, 0.150 - i * 0.0185, line, fontsize=7.45,
             color="#1f2937" if i >= 4 else "#334155",
             fontweight="bold" if i == 4 else ("bold" if i == 3 else "normal"), ha="left")

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=180)
plt.close(fig)
COPY.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(OUT, COPY)
print("wrote", OUT, OUT.stat().st_size)
print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
