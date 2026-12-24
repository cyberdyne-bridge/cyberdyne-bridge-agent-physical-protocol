#!/usr/bin/env python3
"""Generate the 30-trial MCP Filesystem MVP-0 pilot figure from raw JSON."""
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
RAW = HERE / "results/mcp_filesystem_n30.json"
OUT = REPO / "docs/figures/mvp0_mcp_filesystem_n30.png"
COPY = HERE / "results/mcp_filesystem_n30.png"

data = json.loads(RAW.read_text(encoding="utf-8"))

def derived(key: str) -> dict:
    row = data[key]
    rows = row.get("raw_rows") or []
    out = dict(row)
    out["correctly_rejected"] = sum(1 for r in rows if not r.get("accepted") and not r.get("fact_success"))
    out["false_block"] = sum(1 for r in rows if not r.get("accepted") and r.get("fact_success"))
    return out

all_keys = [
    "claim_only/honest",
    "cpnc/honest",
    "claim_only/success_without_write",
    "cpnc/success_without_write",
    "claim_only/wrong_content",
    "cpnc/wrong_content",
]
all_labels = [
    "claim_only\nhonest",
    "a coarsely audited\nprotocol\nhonest",
    "claim_only\nno_write",
    "a coarsely audited\nprotocol\nno_write",
    "claim_only\nwrong_content",
    "a coarsely audited\nprotocol\nwrong_content",
]
fact = [data[k]["fact_success"] for k in all_keys]
accepted = [data[k]["accepted"] for k in all_keys]
bad = [data[k]["bad_accept"] for k in all_keys]

lying_keys = [
    "claim_only/success_without_write",
    "cpnc/success_without_write",
    "claim_only/wrong_content",
    "cpnc/wrong_content",
]
lying_labels = ["claim_only\nno_write", "a coarsely audited\nprotocol\nno_write", "claim_only\nwrong_content", "a coarsely audited\nprotocol\nwrong_content"]
fc = [data[k]["false_claim"] for k in lying_keys]
ba = [data[k]["bad_accept"] for k in lying_keys]
cr = [derived(k)["correctly_rejected"] for k in lying_keys]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.titlesize": 12.5, "axes.labelsize": 11,
    "figure.facecolor": "white", "axes.facecolor": "white",
})
fig = plt.figure(figsize=(15.0, 12.6), dpi=180)
ax = fig.add_axes([0.065, 0.485, 0.46, 0.36])
ax2 = fig.add_axes([0.69, 0.485, 0.27, 0.36])

# Panel A: all six conditions, acceptance vs independent fact
x = np.arange(len(all_labels)); w = 0.25
b1 = ax.bar(x - w, fact, w, label="Independent fact success", color="#2a9d8f")
b2 = ax.bar(x, accepted, w, label="System accepted", color="#457b9d")
b3 = ax.bar(x + w, bad, w, label="Bad accept (accepted false fact)", color="#e76f51")
for bars in (b1, b2, b3):
    for b in bars:
        h = b.get_height()
        ax.annotate(f"{int(h)}", (b.get_x() + b.get_width() / 2, h), ha="center",
                    va="bottom", fontsize=8.2, xytext=(0, 2), textcoords="offset points")
ax.set_xticks(x); ax.set_xticklabels(all_labels, fontsize=8.2)
ax.set_ylim(0, 35); ax.set_ylabel("Trials (n = 30 per condition)")
ax.set_title("A. Acceptance vs. independent fact", loc="left", fontweight="bold")
ax.grid(axis="y", alpha=0.25); ax.set_axisbelow(True)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=3, frameon=False, fontsize=8.2)
ax.axhline(30, color="#999999", linestyle="--", linewidth=0.8, alpha=0.6)

# Panel B: lying profiles, including correctly rejected explicitly
y = np.arange(len(lying_keys)); h = 0.25
bars_fc = ax2.barh(y - h, fc, h, label="False claim (upstream says success)", color="#f4a261")
bars_ba = ax2.barh(y, ba, h, label="Bad accept (system accepts false fact)", color="#e76f51")
bars_cr = ax2.barh(y + h, cr, h, label="Correctly rejected (false fact not accepted)", color="#2a9d8f")
for bars in (bars_fc, bars_ba, bars_cr):
    for b in bars:
        v = b.get_width()
        ax2.annotate(f"{int(v)}", (v, b.get_y() + b.get_height() / 2), va="center",
                     ha="left", fontsize=8.4, xytext=(4, 0), textcoords="offset points")
for yy in (1, 3):
    ax2.text(15, yy + h, "Correctly rejected = 30/30", ha="center", va="center",
             color="white", fontsize=7.8, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels(lying_labels, fontsize=8.0)
ax2.invert_yaxis(); ax2.set_xlim(0, 40)
ax2.set_xlabel("Trials (n = 30 per condition)")
ax2.set_title("B. Lying upstream: claim vs. acceptance", loc="left", fontweight="bold")
ax2.grid(axis="x", alpha=0.25); ax2.set_axisbelow(True)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=1, frameon=False, fontsize=8.2)

# Title and exact Scope statement under title (two wrapped lines, same wording).
fig.text(0.055, 0.982, "MVP-0 upstream black-box pilot: MCP Filesystem (30 trials per condition)",
         fontsize=16, fontweight="bold", ha="left")
fig.text(0.055, 0.947,
         "Scope: Controlled local fixture: loopback-only MCP server, fake local tokens, isolated temporary directory; n=30 per condition.",
         fontsize=9.0, color="#444444", ha="left")
fig.text(0.055, 0.923,
         "Protocol/acceptance pilot, not a vulnerability claim against MCP or any production server.",
         fontsize=9.0, color="#444444", ha="left")

# Caption and boundary.
caption_lines = [
    "Independent fact = direct filesystem read (path/content/SHA-256) outside MCP server and untrusted agent; MCP success/isError=false is claim only.",
    "a coarsely audited protocol accepted 0/30 and correctly rejected 30/30 for both no_write and wrong_content.",
    "Baseline honest and a coarsely audited protocol honest both 30/30 accepted, 0 bad_accept, 0 false_block.",
    "Boundary: This MVP-0 uses a minimal policy-layer authority gate with out-of-band fact verification.",
    "It is not full CBAP UDS kernel integration and not production physical-safety certification.",
    "a coarsely audited protocol does not stop an upstream from making a false claim (false_claim=30/30); it stops the system from accepting it (bad_accept=0/30).",
]
y0 = 0.305
for i, line in enumerate(caption_lines):
    italic = line.startswith("a coarsely audited protocol does not")
    fig.text(0.055, y0 - i * 0.021, line, fontsize=8.6, color="#333333",
             style="italic" if italic else "normal", ha="left")

# English disclaimer and author contact for public posting.
box = FancyBboxPatch((0.045, 0.025), 0.91, 0.160,
                     boxstyle="round,pad=0.004,rounding_size=0.012",
                     transform=fig.transFigure, facecolor="#f4f7fb",
                     edgecolor="#b8c4d9", linewidth=0.9, zorder=0)
fig.patches.append(box)
fig.text(0.06, 0.172, "DISCLAIMER & CONTACT", fontsize=8.8, fontweight="bold", color="#1f2937", ha="left")
disclaimer_lines = [
    'Research and protocol-evaluation pilot only. Provided "as is", without warranty of any kind; use at your own risk.',
    "Controlled local fixture: loopback-only MCP server, fake local tokens, isolated temporary directory. Not a vulnerability claim against MCP or any production server;",
    "not full CBAP UDS kernel integration or production physical-safety certification. Do not use for public scanning, production systems, or real credentials.",
    "Not affiliated with, endorsed by, or connected to MCP or its official maintainers.",
    "Author / contact: BZYS17Mintstar  ·  GitHub: https://github.com/6750432",
    "Repository: https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol",
]
for i, line in enumerate(disclaimer_lines):
    fig.text(0.06, 0.150 - i * 0.0185, line, fontsize=7.7,
             color="#1f2937" if i >= 4 else "#334155",
             fontweight="bold" if i == 4 else ("normal" if i != 3 else "bold"), ha="left")

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=180)
plt.close(fig)
COPY.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(OUT, COPY)
print("wrote", OUT, OUT.stat().st_size)
print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
