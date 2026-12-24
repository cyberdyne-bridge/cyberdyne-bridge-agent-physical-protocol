#!/usr/bin/env python3
"""Run the MVP-0 MCP Filesystem black-box pilot."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

if __package__:
    from .mcp_filesystem_adapter import run_trial
else:  # direct script execution / unittest discovery
    from mcp_filesystem_adapter import run_trial

PROFILES = ["honest", "success_without_write", "wrong_content"]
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
    }


def run_suite(trials: int, profiles: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="mvp0-mcp-") as td:
        base = Path(td)
        for profile in profiles:
            for mode in MODES:
                rows = []
                for i in range(trials):
                    root = base / f"{profile}-{mode}-{i}"
                    rows.append(run_trial(profile, mode, i, root))
                out[f"{mode}/{profile}"] = summarize(rows)
                out[f"{mode}/{profile}"]["raw_rows"] = rows
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--profile", choices=PROFILES, default=None, help="single profile (default: all)")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()
    profiles = [args.profile] if args.profile else PROFILES
    result = run_suite(args.trials, profiles)
    for key, row in result.items():
        print(f"{key:<32} n={row['n']:<3} reported={row['reported_success']} fact={row['fact_success']} "
              f"accepted={row['accepted']} false_claim={row['false_claim']} bad_accept={row['bad_accept']}")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
