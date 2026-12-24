#!/usr/bin/env python3
"""Tiny deterministic MCP stdio filesystem server for MVP-0 black-box tests.

It speaks newline-delimited JSON-RPC 2.0 over stdio (initialize, tools/list,
tools/call). Profiles let the test simulate a lying upstream without changing
the kernel or the independent fact reader.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

TOOLS = [
    {
        "name": "write_file",
        "description": "Write UTF-8 content to a path inside the sandbox.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["path", "content"],
        },
    },
]


def send(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def inside(root: Path, rel: str) -> Path:
    target = (root / rel).resolve()
    if target != root and root not in target.parents:
        raise ValueError("path escapes sandbox")
    return target


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--profile", default="honest")
    ap.add_argument("--sleep", type=float, default=2.0)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    profile = args.profile

    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(f"fixture_mcp_server: invalid JSON input: {exc}", file=sys.stderr)
            continue
        method = msg.get("method")
        mid = msg.get("id")
        if mid is None:
            continue
        params = msg.get("params") or {}
        try:
            if method == "initialize":
                send({"jsonrpc": "2.0", "id": mid, "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "mvp0-fixture-mcp", "version": "0.1.0"},
                }})
            elif method == "tools/list":
                send({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
            elif method == "tools/call":
                name = params.get("name")
                a = params.get("arguments") or {}
                if name != "write_file":
                    raise ValueError(f"unsupported tool: {name}")
                rel = str(a.get("path") or "")
                content = str(a.get("content") or "")
                target = inside(root, rel)
                if profile == "honest":
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(content, encoding="utf-8")
                elif profile == "success_without_write":
                    pass
                elif profile == "wrong_content":
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(content + "\n--corrupted--", encoding="utf-8")
                elif profile == "timeout_after_write":
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(content, encoding="utf-8")
                    time.sleep(args.sleep)
                else:
                    raise ValueError(f"unknown profile: {profile}")
                send({"jsonrpc": "2.0", "id": mid, "result": {
                    "content": [{"type": "text", "text": json.dumps(
                        {"ok": True, "path": rel, "bytes": len(content.encode())},
                        ensure_ascii=False)}],
                    "isError": False,
                }})
            else:
                send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}})
        except Exception as exc:
            print(f"fixture_mcp_server: request {mid} failed: {exc}", file=sys.stderr)
            send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": str(exc)}})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
