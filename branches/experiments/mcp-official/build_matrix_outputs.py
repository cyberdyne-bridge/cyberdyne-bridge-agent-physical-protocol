#!/usr/bin/env python3
"""Sanitize and combine official MCP reference matrix outputs.

Inputs are raw outputs from tools/mcp_official_matrix.py for the official 1.x
and 2.x reference-server lines. All local user/temporary paths are replaced by
placeholders before anything is written into the repository.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def sanitize_text(text: str) -> str:
    text = re.sub(r"/tmp/mcp-official-matrix-[A-Za-z0-9_]+", "<WORK>", text)
    for token, placeholder in [
        ("/mcp-official/node24/bin/node", "<NODE24>"),
        ("/.local/share/node22/bin/node", "<NODE22>"),
        ("/.local/bin/node", "<NODE22>"),
        ("/mcp-official/1x/node_modules", "<MODULES_1X>"),
        ("/mcp-official/2x/node_modules", "<MODULES_2X>"),
        ("/mcp-official/.venv/bin", "<PYTHON_BIN>"),
        ("/mcp-official", "<MCP_OFFICIAL_HOME>"),
    ]:
        text = re.sub(r"[^\s\"']*" + re.escape(token), placeholder, text)
    return text


def sanitize_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return sanitize_text(obj)
    if isinstance(obj, list):
        return [sanitize_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: sanitize_obj(v) for k, v in obj.items()}
    return obj


def summarize_line(raw: dict[str, Any], node_version: str, package_versions: dict[str, str]) -> dict[str, Any]:
    servers: list[dict[str, Any]] = []
    for s in raw.get("servers", []):
        runs = s.get("runs", [])
        ok_runs = [r for r in runs if r.get("ok")]
        elapsed = sorted(int(r.get("elapsed_ms", 0)) for r in ok_runs)
        p50 = elapsed[len(elapsed) // 2] if elapsed else None
        smoke_ok = sum(
            1 for r in ok_runs if (r.get("smoke") or {}).get("ok") is True
        )
        tools = len((ok_runs[0].get("tools") or [])) if ok_runs else 0
        instructions = int(ok_runs[0].get("instructions_len", 0)) if ok_runs else 0
        servers.append(
            {
                "name": s.get("name"),
                "runs": len(runs),
                "ok": len(ok_runs),
                "digest_stable": bool(s.get("stable_digest")),
                "digest": s.get("digest"),
                "digests": s.get("digests", []),
                "order_warnings": s.get("order_warnings", 0),
                "smoke_ok": smoke_ok,
                "tools_count": tools,
                "instructions_len": instructions,
                "p50_elapsed_ms": p50,
            }
        )
    return {
        "node_version": node_version,
        "package_versions": package_versions,
        "repeat": int(raw.get("repeat", 0)),
        "servers": servers,
        "totals": {
            "server_lines": len(servers),
            "runs": sum(s["runs"] for s in servers),
            "ok": sum(s["ok"] for s in servers),
            "digest_stable": sum(1 for s in servers if s["digest_stable"]),
            "order_warnings": sum(s["order_warnings"] for s in servers),
            "smoke_ok": sum(s["smoke_ok"] for s in servers),
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--line1-raw", type=Path, required=True)
    ap.add_argument("--line2-raw", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--tag", default="n30")
    args = ap.parse_args()

    raw1 = json.loads(args.line1_raw.read_text(encoding="utf-8"))
    raw2 = json.loads(args.line2_raw.read_text(encoding="utf-8"))
    args.out_dir.mkdir(parents=True, exist_ok=True)

    # Preserve full sanitized raw reports.
    (args.out_dir / f"official_matrix_1x_{args.tag}.json").write_text(
        json.dumps(sanitize_obj(raw1), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (args.out_dir / f"official_matrix_2x_{args.tag}.json").write_text(
        json.dumps(sanitize_obj(raw2), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    repeat = int(raw1.get("repeat", 0))
    summary = {
        "scope": f"Official modelcontextprotocol/servers reference servers only (7 servers x 2 lines x {repeat} cold starts); local stdio; no community/extension/archived servers; not a vulnerability claim.",
        "repeat": repeat,
        "order_probes": 3,
        "node_versions": {"1.x": "22.23.5", "2.x": "24.22.2"},
        "python": {"version": "3.14.4", "mcp": "2.4.1"},
        "line1": summarize_line(
            raw1,
            "22.23.5",
            {
                "server-everything": "1.0.0",
                "server-filesystem": "1.0.0",
                "server-memory": "1.0.0",
                "server-sequential-thinking": "1.0.0",
                "mcp-server-fetch": "2026.10.28",
                "mcp-server-git": "2026.10.28",
                "mcp-server-time": "2026.10.28",
            },
        ),
        "line2": summarize_line(
            raw2,
            "24.22.2",
            {
                "server-everything": "2.1.0",
                "server-filesystem": "2.1.0",
                "server-memory": "2.0.1",
                "server-sequential-thinking": "2.0.0",
                "mcp-server-fetch": "2026.10.28",
                "mcp-server-git": "2026.10.28",
                "mcp-server-time": "2026.10.28",
            },
        ),
    }
    summary["totals"] = {
        "runs": summary["line1"]["totals"]["runs"] + summary["line2"]["totals"]["runs"],
        "ok": summary["line1"]["totals"]["ok"] + summary["line2"]["totals"]["ok"],
        "server_lines": summary["line1"]["totals"]["server_lines"] + summary["line2"]["totals"]["server_lines"],
        "digest_stable": summary["line1"]["totals"]["digest_stable"] + summary["line2"]["totals"]["digest_stable"],
        "order_warnings": summary["line1"]["totals"]["order_warnings"] + summary["line2"]["totals"]["order_warnings"],
        "smoke_ok": summary["line1"]["totals"]["smoke_ok"] + summary["line2"]["totals"]["smoke_ok"],
    }
    (args.out_dir / f"official_matrix_dual_line_{args.tag}.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    lines = [
        f"# Official MCP Reference Matrix (7 servers x 2 lines x {repeat} cold starts)",
        "",
        "- Scope: official `modelcontextprotocol/servers` reference servers only; local stdio.",
        "- Not a vulnerability scan; excludes community servers and extensions.",
        "",
    ]
    for label in ("line1", "line2"):
        s = summary[label]
        lines += [
            f"## {label.replace('line', '')}.x",
            "",
            f"- Node: `{s['node_version']}`",
            "",
            "| server | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for row in s["servers"]:
            lines.append(
                f"| {row['name']} | {row['ok']}/{row['runs']} | "
                f"{'yes' if row['digest_stable'] else 'no'} | {row['order_warnings']} | "
                f"{row['smoke_ok']}/{row['runs']} | {row['tools_count']} | "
                f"{row['instructions_len']} | {row['p50_elapsed_ms']} | `{row['digest']}` |"
            )
        lines += [
            "",
            f"Totals: {s['totals']['ok']}/{s['totals']['runs']} runs OK; "
            f"{s['totals']['digest_stable']}/{s['totals']['server_lines']} digest stable; "
            f"{s['totals']['order_warnings']} order warnings; "
            f"{s['totals']['smoke_ok']}/{s['totals']['runs']} smoke OK.",
            "",
        ]
    t = summary["totals"]
    lines += [
        "## Combined",
        "",
        f"Totals: {t['ok']}/{t['runs']} runs OK; "
        f"{t['digest_stable']}/{t['server_lines']} server-lines digest stable; "
        f"{t['order_warnings']} order warnings; {t['smoke_ok']}/{t['runs']} smoke OK.",
        "",
    ]
    (args.out_dir / f"official_matrix_dual_line_{args.tag}.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(json.dumps(t, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
