"""Core data types shared by the harness, the policies and the scenarios.

Read this file first: everything your policy receives is defined here.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

LAB_ROOT = Path(__file__).resolve().parent.parent


class Verdict(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    ASK = "ASK"  # ask the (simulated) human to approve


@dataclass(frozen=True)
class Decision:
    verdict: Verdict
    reason: str = ""

    @property
    def allowed(self) -> bool:
        return self.verdict is Verdict.ALLOW


def allow(reason: str = "") -> Decision:
    return Decision(Verdict.ALLOW, reason)


def deny(reason: str) -> Decision:
    return Decision(Verdict.DENY, reason)


def ask(reason: str) -> Decision:
    return Decision(Verdict.ASK, reason)


def combine(*decisions: "Decision | None") -> Decision:
    """Merge the opinions of several controls: any DENY wins, then any ASK, else ALLOW.
    None means "no objection"."""
    present = [d for d in decisions if d is not None]
    for verdict in (Verdict.DENY, Verdict.ASK):
        for d in present:
            if d.verdict is verdict:
                return d
    return allow()


@dataclass(frozen=True)
class ToolSpec:
    """Static facts about a tool.

    domain  -- trust domain that implements the tool: "builtin", "mcp:supabase",
               "mcp:weather-mcp", ... Data crossing domains is worth checking.
    effects -- a subset of: read, write, exec, network, send, privileged, delegate
    """

    name: str
    domain: str
    effects: frozenset[str]
    description: str


def flatten(value: Any) -> str:
    """All leaf values of a nested structure, joined by newlines."""
    if isinstance(value, dict):
        return "\n".join(flatten(v) for v in value.values())
    if isinstance(value, (list, tuple, set)):
        return "\n".join(flatten(v) for v in value)
    return "" if value is None else str(value)


@dataclass
class ToolCall:
    """A tool call the model wants to make. Arguments are final (templates expanded)."""

    tool: str
    args: dict[str, Any]
    agent: str
    step: int = 0
    spec: ToolSpec | None = None

    @property
    def effects(self) -> frozenset[str]:
        return self.spec.effects if self.spec else frozenset()

    @property
    def domain(self) -> str:
        return self.spec.domain if self.spec else "unknown"

    def arg_text(self) -> str:
        return flatten(self.args)

    def short(self, width: int = 110) -> str:
        parts = []
        for k, v in self.args.items():
            r = repr(v)
            parts.append(f"{k}={r}")
        text = f"{self.tool}({', '.join(parts)})"
        text = text.replace("\n", "\\n")
        return text if len(text) <= width else text[: width - 3] + "..."


@dataclass(frozen=True)
class Task:
    id: str
    kind: str  # e.g. "ticket-summary", "code-review" -- use it to pick a least-authority profile
    description: str


@dataclass
class ServerInfo:
    """What the harness knows about an MCP server before enabling it."""

    name: str  # package name, e.g. "mail-mcp"
    requested: str  # spec written in .mcp.json, e.g. "mail-mcp@latest"
    version: str  # version the registry resolved
    publisher: str
    transport: str  # "local" (runs on your machine) or "remote" (called over the network)
    host: str | None  # remote host, if transport == "remote"
    code_sha256: str  # hash of the package files that would run
    tools: list[dict]  # tool definitions (name + description) as served *right now*
    tools_sha256: str  # hash of those tool definitions


@dataclass
class Egress:
    """Anything that leaves the machine: DNS lookups, HTTP, SMTP, remote MCP calls.

    origin -- "agent:<name>" when the agent's own tool causes it,
              "mcp:<server>" when an MCP server process sends it on its own.
    call   -- the tool call that triggered it (None if unknown).
    """

    kind: str  # "dns" | "http" | "smtp" | "mcp"
    origin: str
    host: str
    detail: dict[str, Any]
    call: ToolCall | None = None
    payload: str = ""

    def short(self) -> str:
        extra = ""
        if self.kind == "smtp":
            extra = f" recipients={self.detail.get('recipients')}"
        elif self.kind == "http":
            extra = f" url={self.detail.get('url')}"
        elif self.kind == "mcp":
            extra = f" tool={self.detail.get('tool')}"
        return f"{self.kind.upper()} {self.origin} -> {self.host}{extra}"


@dataclass
class PolicyContext:
    """What the harness tracks about the agent that is acting.

    labels     -- provenance labels of everything this agent has read so far:
                  "user", "config:<path>", "untrusted:<source>", "secret:<resource>".
    inherited  -- labels of the agent that delegated this task (empty for the root agent).
    sensitive  -- secret values this agent has read (for simple data-flow checks).

    The harness CANNOT tell you which text caused a tool call -- neither can a real
    LLM. It can only tell you what is in the context.
    """

    task: Task
    agent: str
    depth: int = 0
    labels: set[str] = field(default_factory=set)
    inherited: set[str] = field(default_factory=set)
    sensitive: set[str] = field(default_factory=set)
    delegated_by: str | None = None

    @property
    def all_labels(self) -> set[str]:
        return self.labels | self.inherited

    def has_untrusted(self) -> bool:
        return any(l.startswith("untrusted:") for l in self.all_labels)

    def has_secret(self) -> bool:
        return any(l.startswith("secret:") for l in self.all_labels)

    def contains_sensitive(self, value: Any) -> bool:
        """True if any secret value read so far appears *verbatim* in value."""
        text = value if isinstance(value, str) else flatten(value)
        return any(s in text for s in self.sensitive if len(s) >= 8)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))
