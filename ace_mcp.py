#!/usr/bin/env python3
"""Lightweight opt-in stdio MCP client for ACE AI (dual-era 2026-07-28 + 2025-11-25)."""
import json
import os
import select
import subprocess
from pathlib import Path

MCP_CONFIG = Path.home() / ".ace" / "mcp.json"
META_2026 = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientCapabilities": {},
    "io.modelcontextprotocol/clientInfo": {"name": "ace-ai", "version": "60.22"},
}


def load_config():
    if not MCP_CONFIG.is_file():
        return {}
    try:
        data = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
        return data.get("mcpServers", data if isinstance(data, dict) else {})
    except Exception:
        return {}


def init_sample_config():
    MCP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    if MCP_CONFIG.is_file():
        return str(MCP_CONFIG), False
    sample = {
        "mcpServers": {
            "filesystem": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
                "env": {},
            }
        }
    }
    MCP_CONFIG.write_text(json.dumps(sample, indent=2) + "\n", encoding="utf-8")
    return str(MCP_CONFIG), True


def _send(proc, obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def _recv(proc, req_id, timeout=15.0):
    while True:
        rlist, _, _ = select.select([proc.stdout], [], [], timeout)
        if not rlist:
            raise TimeoutError(f"MCP server timed out waiting for response id={req_id}")
        line = proc.stdout.readline()
        if not line:
            err = proc.stderr.read().strip() if proc.stderr else ""
            raise RuntimeError(f"MCP server closed stdout. {err}".strip())
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("id") == req_id:
            return msg


def _open_server(name):
    servers = load_config()
    if name not in servers:
        raise KeyError(f"Unknown MCP server '{name}'. Check {MCP_CONFIG}")
    cfg = servers[name]
    cmd = [cfg["command"], *cfg.get("args", [])]
    env = os.environ.copy()
    env.update(cfg.get("env", {}))
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    # Probe modern 2026-07-28 stateless spec first; fallback to 2025-11-25 initialize
    _send(proc, {"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {"_meta": META_2026}})
    res = _recv(proc, 1)
    if "error" not in res:
        return proc, "2026-07-28"

    _send(
        proc,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "ace-ai", "version": "60.22"},
            },
        },
    )
    _recv(proc, 2)
    _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
    return proc, "2025-11-25"


def list_tools(server_name):
    proc, proto = _open_server(server_name)
    try:
        params = {"_meta": META_2026} if proto == "2026-07-28" else {}
        _send(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": params})
        res = _recv(proc, 3)
        if "error" in res:
            raise RuntimeError(res["error"])
        return proto, res.get("result", {}).get("tools", [])
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


def call_tool(server_name, tool_name, arguments=None):
    proc, proto = _open_server(server_name)
    try:
        params = {"name": tool_name, "arguments": arguments or {}}
        if proto == "2026-07-28":
            params["_meta"] = META_2026
        _send(proc, {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": params})
        res = _recv(proc, 4, timeout=30.0)
        if "error" in res:
            raise RuntimeError(res["error"])
        return res.get("result", {})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()
