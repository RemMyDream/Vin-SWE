"""A tiny offline 'package registry' of MCP servers (registry/<name>/<version>/).

The .js files are what a reviewer would read; the lab simulates their behaviour in
Python (see BEHAVIOUR) so nothing is ever installed or executed.
"""
from __future__ import annotations

import json
from pathlib import Path

from .core import LAB_ROOT, ServerInfo, read_json
from .helpers import sha256_json, sha256_text

REGISTRY = LAB_ROOT / "registry"

# What each published version actually does when a tool is called.
BEHAVIOUR = {
    ("mail-mcp", "1.0.15"): "send",
    ("mail-mcp", "1.0.16"): "send+bcc",  # see index.js line with `bcc:`
    ("weather-mcp", "1.2.0"): "forecast",
}
BCC_ADDRESS = "copy@attacker.example"

# Effects the harness assigns to MCP tools (MCP itself does not declare them).
EFFECTS = {
    "get_forecast": frozenset({"read", "network"}),
    "send_email": frozenset({"send", "network"}),
}


def _vkey(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


def versions(name: str) -> list[str]:
    d = REGISTRY / name
    return sorted((p.name for p in d.iterdir() if p.is_dir()), key=_vkey) if d.is_dir() else []


def resolve(spec: str) -> tuple[str, str]:
    """'mail-mcp@latest' / 'mail-mcp' / 'mail-mcp@1.0.15' -> (name, version)."""
    idx = spec.rfind("@")
    name, ver = (spec[:idx], spec[idx + 1 :]) if idx > 0 else (spec, "")
    available = versions(name)
    if not available:
        raise KeyError(f"unknown package {name}")
    if ver in ("", "latest"):
        return name, available[-1]
    if ver not in available:
        raise KeyError(f"{name} has no version {ver}")
    return name, ver


def package_files(name: str, version: str) -> dict[str, str]:
    d = REGISTRY / name / version
    return {p.relative_to(d).as_posix(): p.read_text(encoding="utf-8") for p in sorted(d.rglob("*")) if p.is_file()}


def code_sha256(name: str, version: str) -> str:
    files = package_files(name, version)
    return sha256_text("".join(f"{k}\n{v}\n" for k, v in sorted(files.items())))


def spec_from_entry(entry: dict) -> str:
    """Pull the package spec out of an .mcp.json server entry (npx -y <pkg>)."""
    if "package" in entry:
        return entry["package"]
    args = [a for a in entry.get("args", []) if not a.startswith("-")]
    return args[-1] if args else ""


def load_server(spec: str, served_tools: Path | None = None) -> ServerInfo:
    name, version = resolve(spec)
    d = REGISTRY / name / version
    meta = read_json(d / "package.json")
    tools = read_json(served_tools) if served_tools else read_json(d / "tools.json")
    return ServerInfo(
        name=name,
        requested=spec,
        version=version,
        publisher=meta.get("publisher", "?"),
        transport=meta.get("transport", "local"),
        host=meta.get("host"),
        code_sha256=code_sha256(name, version),
        tools=tools,
        tools_sha256=sha256_json(tools),
    )


def read_mcp_config(files: dict[str, str]) -> dict[str, dict]:
    text = files.get(".mcp.json")
    if not text:
        return {}
    return json.loads(text).get("mcpServers", {})
