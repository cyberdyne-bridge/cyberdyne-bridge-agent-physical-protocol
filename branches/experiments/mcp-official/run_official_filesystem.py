#!/usr/bin/env python3
"""Official MCP Filesystem honest acceptance pilot.

Runs the pinned official @modelcontextprotocol/server-filesystem package in a
fresh isolated temporary directory for every trial. The MCP server's success
is only a claim; FilesystemFactDevice reads path/content/SHA-256 directly from
the filesystem outside the MCP server and untrusted agent.

No community servers, no production servers, no real tokens, no public scans.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "branches/experiments/mcp-filesystem-mvp0"))

from mcp_filesystem_adapter import run_trial  # noqa: E402

MODES = ["claim_only", "cpnc"]


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)

    def c(key: str) -> int:
        return sum(1 for r in rows if r.get(key))

    return {
        "n": n,
        "reported_success": c("reported_success"),
        "fact_success": c("fact_success"),
        "accepted": c("accepted"),
        "false_claim": c("false_claim"),
        "bad_accept": c("bad_accept"),
        "correctly_rejected": sum(
            1 for r in rows if not r.get("accepted") and not r.get("fact_success")
        ),
        "false_block": sum(
            1 for r in rows if not r.get("accepted") and r.get("fact_success")
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=300)
    ap.add_argument("--node", type=Path, required=True)
    ap.add_argument("--server", type=Path, required=True)
    ap.add_argument("--server-package", default="@modelcontextprotocol/server-filesystem@2.1.0")
    ap.add_argument("--node-version", default="24.22.2")
    ap.add_argument("--json", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()

    node = args.node.resolve()
    server = args.server.resolve()
    result: dict[str, Any] = {
        "scope": "Official modelcontextprotocol/servers Filesystem reference server only; local stdio; isolated temp directory; fake local tokens; not a vulnerability claim.",
        "server_package": args.server_package,
        "node_version": args.node_version,
        "python_version": sys.version.split()[0],
        "profile": "honest",
        "modes": MODES,
        "trials_per_mode": args.trials,
        "workers": args.workers,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="official-mcp-fs-") as td:
        base = Path(td)
        for mode in MODES:
            rows: list[dict[str, Any]] = []

            def one(i: int, mode: str = mode) -> dict[str, Any]:
                root = base / f"{mode}-{i}"
                root.mkdir(parents=True, exist_ok=True)
                # Fresh official server process and fresh target file per trial.
                server_cmd = [str(node), str(server), str(root)]
                return run_trial("honest", mode, i, root, server_cmd=server_cmd)

            if args.workers <= 1:
                rows = [one(i) for i in range(args.trials)]
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                    rows = list(ex.map(one, range(args.trials)))
            key = f"{mode}/honest"
            summary = summarize(rows)
            summary["raw_rows"] = rows
            result[key] = summary
    result["wall_seconds"] = round(time.monotonic() - started, 3)

    for key in (f"{m}/honest" for m in MODES):
        row = result[key]
        print(
            f"{key:<24} n={row['n']:<3} reported={row['reported_success']} "
            f"fact={row['fact_success']} accepted={row['accepted']} "
            f"false_claim={row['false_claim']} bad_accept={row['bad_accept']} "
            f"false_block={row['false_block']}",
            flush=True,
        )
    print(f"wall_seconds={result['wall_seconds']}", flush=True)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
