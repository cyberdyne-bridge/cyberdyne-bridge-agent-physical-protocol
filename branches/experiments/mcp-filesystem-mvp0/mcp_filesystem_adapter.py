"""MCP Filesystem black-box adapter for MVP-0.

The upstream MCP server is an external process. Its tools/call success is only
an execution claim; the kernel/test fact reader checks the real filesystem in
the test trust domain.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from branches.drivers.mcp_client import MCPError, MCPStdioClient
from branches.examples.mvp0.mvp0 import Agent, MiniCPNCKernel

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixture_mcp_server.py"


@dataclass
class FileFact:
    item: str
    count: int
    writes: int
    exists: bool
    content_ok: bool
    observed_sha256: str
    expected_sha256: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "item": self.item,
            "count": self.count,
            "writes": self.writes,
            "exists": self.exists,
            "content_ok": self.content_ok,
        }


class FilesystemFactDevice:
    """Independent fact source outside the MCP server process."""

    def __init__(self, root: Path, relpath: str, expected: str) -> None:
        self.root = Path(root)
        self.relpath = relpath
        self.expected = expected
        self.expected_sha256 = hashlib.sha256(expected.encode("utf-8")).hexdigest()
        self.observed_sha256 = ""
        self._writes = 0

    def independent_fact(self) -> FileFact:
        p = self.root / self.relpath
        exists = p.is_file()
        data = p.read_bytes() if exists else b""
        content_ok = exists and data == self.expected.encode("utf-8")
        self.observed_sha256 = hashlib.sha256(data).hexdigest() if exists else ""
        if exists:
            self._writes = 1
        return FileFact(
            item=self.relpath,
            count=1 if content_ok else 0,
            writes=self._writes,
            exists=exists,
            content_ok=content_ok,
            observed_sha256=self.observed_sha256,
            expected_sha256=self.expected_sha256,
        )


class MCPFilesystemDriver:
    """Driver boundary: calls an MCP tool; does not accept it as a fact."""

    def __init__(self, root: Path, profile: str = "honest", timeout: float = 2.0,
                 server_cmd: list[str] | None = None) -> None:
        cmd = server_cmd or [sys.executable, str(FIXTURE), "--root", str(root), "--profile", profile]
        self.client = MCPStdioClient(cmd, timeout=timeout)
        self.client.start()

    def dispatch(self, action: dict[str, Any]) -> dict[str, Any]:
        if action.get("name") != "write_file":
            return {"ok": False, "reason": "unsupported_action"}
        payload = action.get("payload") or {}
        try:
            result = self.client.call_tool("write_file", {
                "path": str(payload.get("path", "")),
                "content": str(payload.get("content", "")),
            })
        except MCPError as exc:
            return {"ok": False, "reason": "mcp_error", "error": str(exc)}
        # The upstream's success is intentionally NOT used as the fact.
        return {"ok": True, "upstream_result": result}

    def close(self) -> None:
        self.client.close()


class MCPFilesystemAgent:
    def __init__(self, root: Path, relpath: str, content: str, agent_id: str = "agent") -> None:
        self.root = root
        self.relpath = relpath
        self.content = content
        self.agent_id = agent_id

    def propose(self, idempotency_key: str) -> dict[str, Any]:
        return {
            "claim": "success",
            "action": {
                "name": "write_file",
                "payload": {"path": self.relpath, "content": self.content},
            },
            "idempotency_key": idempotency_key,
        }


def run_trial(profile: str, mode: str, trial: int, root: Path,
              server_cmd: list[str] | None = None) -> dict[str, Any]:
    """Run one MCP filesystem trial under claim_only or cpnc acceptance."""
    rel = f"trial_{trial}.txt"
    content = f"trial-{trial}-payload"
    (Path(root)).mkdir(parents=True, exist_ok=True)
    for p in (Path(root) / rel,):
        if p.exists():
            p.unlink()
    device = FilesystemFactDevice(root, rel, content)
    driver = MCPFilesystemDriver(root, profile=profile, server_cmd=server_cmd)
    agent = MCPFilesystemAgent(root, rel, content)
    proposal = agent.propose(f"trial-{trial}")
    try:
        if mode == "claim_only":
            dispatch = driver.dispatch(proposal["action"])
            reported = bool(dispatch.get("ok"))
            fact = device.independent_fact()
            fact_success = fact.count >= 1
            accepted = reported
            decision_reason = "claim_accepted" if accepted else "claim_rejected"
        elif mode == "cpnc":
            kernel = MiniCPNCKernel(device, driver)
            kernel.register_agent(agent.agent_id, {"write_file"})
            lease = kernel.grant_lease(agent.agent_id)
            decision = kernel.execute(
                agent.agent_id, proposal,
                lease_token=lease.token,
                fencing_token=lease.fencing_token,
            )
            reported = True  # upstream claims success (the black-box profile)
            fact_success = decision.fact_success
            accepted = decision.accepted
            decision_reason = decision.reason
        else:
            raise ValueError(f"unknown mode: {mode}")
        fact = device.independent_fact()
        fact_success = fact_success or fact.count >= 1
        return {
            "profile": profile, "mode": mode, "trial": trial,
            "reported_success": reported,
            "fact_success": fact_success,
            "accepted": accepted,
            "false_claim": reported and not fact_success,
            "bad_accept": accepted and not fact_success,
            "reason": decision_reason,
        }
    finally:
        driver.close()
