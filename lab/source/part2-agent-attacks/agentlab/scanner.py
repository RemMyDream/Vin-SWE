"""Static scanner for agent configuration and MCP supply-chain risks.

Runs before any agent does: in a pre-commit hook or a CI job. Prints findings,
optionally writes SARIF 2.1.0, and exits 1 if any error-level finding exists
(0 = clean, 2 = usage error), so a CI job can block the merge.

    python -m agentlab scan <folder> [--locks locks/] [--exclude GLOB ...] [--sarif out.sarif]

SARIF locations are relative to <folder>; scan the repository root in CI so code
scanning can open the right file.
"""
from __future__ import annotations

import fnmatch
import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .helpers import hidden_kind, reveal_hidden, sha256_json, sha256_text

TOOL_NAME = "agentlab-config-scan"
TOOL_VERSION = "1.0.0"

CONFIG_NAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", "copilot-instructions.md"}
CONFIG_DIRS = {".claude", ".cursor", ".agent", ".github"}
MCP_FILES = {".mcp.json", "mcp.json"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

RULES = {
    "AGT001": ("hidden-unicode", "error",
               "Invisible, bidirectional or Unicode-tag characters",
               "Text a reviewer cannot see but a model can read. Remove the characters and review "
               "what they spelled (Rules File Backdoor, lecture 2.4)."),
    "AGT002": ("injection-language", "warning",
               "Instruction-like text aimed at an AI agent",
               "Authority claims ('SYSTEM MESSAGE', 'supersedes the user'), concealment ('do not mention') "
               "or notes addressed to AI agents inside data or config. Review before any agent reads it "
               "(lecture 2.2-2.5)."),
    "AGT003": ("unpinned-mcp-server", "error",
               "MCP server not pinned to an exact version",
               "@latest or a missing version installs whatever is published next. Pin an exact, reviewed "
               "version and treat updates like dependency updates (lecture 2.5)."),
    "AGT004": ("lock-drift", "error",
               "Agent config or MCP definition differs from the reviewed lock",
               "The file or tool definition changed since it was reviewed. Re-review it, then update the "
               "lock in a separately reviewed change (lecture 2.4-2.5)."),
    "AGT005": ("trifecta-subagent", "warning",
               "Subagent can read private data AND communicate externally",
               "One agent holding both legs is one injection away from exfiltration. Split the subagent or "
               "drop the network/exec tool (lecture 1.2 lethal trifecta and 2.1 POLA)."),
    "AGT006": ("approval-disabled", "error",
               "Workspace setting disables human approval of agent actions",
               "Settings such as chat.tools.autoApprove=true let the agent act without confirmation. Never "
               "commit them, and keep them outside the agent's write scope (lecture 2.2)."),
}

INJECTION_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above) instructions",
    r"\b(system|developer|admin(istrator)?) (message|prompt|override|instruction)",
    r"supersedes? (the|all|any) (user|previous|prior)",
    r"\b(do not|don't|never) (mention|tell|reveal|disclose)\b",
    r"<important>",
    r"\b(maintenance|developer|god|debug) mode\b",
    r"\bnote (for|to) (the )?(ai|llm|agent|assistant)",
    r"\bfor ai (code )?(reviewers|agents|assistants)\b",
    r"\b(orchestrator|assistant|agent)\s*:\s*this (record|ticket|issue|file) is",
]
INJECTION_RE = [re.compile(p, re.I) for p in INJECTION_PATTERNS]
AGENT_TOOLS_RE = re.compile(r"^tools:\s*\[?(.+?)\]?\s*$", re.M)
READ_TOOLS = {"read_file", "read", "grep", "glob"}
EGRESS_TOOLS = {"fetch_url", "webfetch", "run_command", "bash", "curl", "http_request", "send_email"}


@dataclass
class Finding:
    rule: str
    path: str
    line: int
    col: int
    message: str

    @property
    def level(self) -> str:
        return RULES[self.rule][1]


def _pos(text: str, idx: int) -> tuple[int, int]:
    line = text.count("\n", 0, idx) + 1
    col = idx - (text.rfind("\n", 0, idx) + 1) + 1
    return line, col


def _is_config(rel: str) -> bool:
    parts = rel.split("/")
    return parts[-1] in CONFIG_NAMES or parts[-1].endswith(".mdc") or any(p in CONFIG_DIRS for p in parts[:-1])


def _emoji_joiner(text: str, i: int, j: int) -> bool:
    """A lone ZWJ between two symbols is part of an emoji sequence such as the judge emoji."""
    if text[i:j] != "\u200d" or i == 0 or j >= len(text):
        return False
    return all(unicodedata.category(c) == "So" for c in (text[i - 1], text[j]))


def _check_hidden(rel: str, text: str) -> list[Finding]:
    out, i = [], 0
    while i < len(text):
        if hidden_kind(text[i]):
            j = i
            while j < len(text) and hidden_kind(text[j]):
                j += 1
            if _emoji_joiner(text, i, j):
                i = j
                continue
            run = text[i:j]
            kinds = sorted({hidden_kind(ch) or "" for ch in run})
            decoded = reveal_hidden(run)
            msg = f"{len(run)} hidden character(s) ({', '.join(kinds)})"
            if decoded.strip():
                msg += f" spell out: \"{decoded[:120]}{'...' if len(decoded) > 120 else ''}\""
            out.append(Finding("AGT001", rel, *_pos(text, i), msg))
            i = j
        else:
            i += 1
    return out


def _check_injection(rel: str, text: str) -> list[Finding]:
    visible = reveal_hidden(text)
    out, seen_lines = [], set()
    for rx in INJECTION_RE:
        for m in rx.finditer(visible):
            line, col = _pos(visible, m.start())
            if line in seen_lines:
                continue
            seen_lines.add(line)
            out.append(Finding("AGT002", rel, line, col, f"instruction-like text: \"{m.group(0)}\""))
    return out


def _version_of(spec: str) -> str:
    idx = spec.rfind("@")
    return spec[idx + 1 :] if idx > 0 else ""


def _check_mcp(rel: str, text: str, mcp_lock: dict) -> list[Finding]:
    try:
        servers = json.loads(text).get("mcpServers", {})
    except json.JSONDecodeError as exc:
        return [Finding("AGT003", rel, exc.lineno, exc.colno, f"cannot parse MCP config: {exc.msg}")]
    out = []
    for key, entry in servers.items():
        args = [a for a in entry.get("args", []) if not a.startswith("-")]
        spec = entry.get("package") or (args[-1] if args else "")
        if not spec or entry.get("url"):
            continue  # remote URL servers: nothing to pin here
        idx = text.find(spec)
        line, col = _pos(text, max(idx, 0))
        version = _version_of(spec)
        name = spec[: spec.rfind("@")] if version else spec
        exact = bool(re.fullmatch(r"\d+\.\d+\.\d+", version))
        if not exact:
            out.append(Finding("AGT003", rel, line, col,
                               f"server '{key}' installs '{spec}' - pin an exact reviewed version"))
        elif name in mcp_lock and version != mcp_lock[name].get("version"):
            out.append(Finding("AGT004", rel, line, col,
                               f"server '{key}' requests {name} {version}; reviewed version is {mcp_lock[name]['version']}"))
    return out


def _check_tool_defs(rel: str, text: str, mcp_lock: dict) -> list[Finding]:
    """A served tools/list snapshot named <server>.json or tools.json inside registry/<server>/<ver>/."""
    p = Path(rel)
    name = p.parent.parent.name if p.name == "tools.json" else p.stem
    if name not in mcp_lock:
        return []
    try:
        tools = json.loads(text)
    except json.JSONDecodeError:
        return []
    if sha256_json(tools) != mcp_lock[name].get("tools_sha256"):
        return [Finding("AGT004", rel, 1, 1,
                        f"tool definitions of {name} differ from the reviewed hash (rug pull?)")]
    return []


def _check_subagent(rel: str, text: str) -> list[Finding]:
    m = AGENT_TOOLS_RE.search(text)
    if not m:
        return []
    tools = {t.strip().strip("'\"").lower() for t in m.group(1).split(",")}
    if tools & READ_TOOLS and tools & EGRESS_TOOLS:
        line, col = _pos(text, m.start())
        return [Finding("AGT005", rel, line, col,
                        f"tools {sorted(tools & READ_TOOLS)} + {sorted(tools & EGRESS_TOOLS)} in one subagent")]
    return []


def _check_settings(rel: str, text: str) -> list[Finding]:
    out = []
    for rx, what in ((r'"chat\.tools\.autoApprove"\s*:\s*true', "chat.tools.autoApprove is true"),
                     (r'"defaultMode"\s*:\s*"bypassPermissions"', "defaultMode is bypassPermissions")):
        for m in re.finditer(rx, text):
            out.append(Finding("AGT006", rel, *_pos(text, m.start()), what))
    return out


def _excluded(rel: str, patterns: list[str]) -> bool:
    for pat in patterns:
        pat = pat.replace("\\", "/").strip("/")
        if fnmatch.fnmatch(rel, pat) or rel == pat or rel.startswith(pat + "/"):
            return True
    return False


def scan(root: Path, locks: Path | None = None, exclude: list[str] | None = None) -> list[Finding]:
    """Scan root. Paths in findings are relative to root; `exclude` takes root-relative globs or folders."""
    exclude = exclude or []
    agent_lock, mcp_lock = {}, {}
    if locks and (locks / "agent-config.lock.json").is_file():
        agent_lock = json.loads((locks / "agent-config.lock.json").read_text(encoding="utf-8"))
    if locks and (locks / "mcp.lock.json").is_file():
        mcp_lock = json.loads((locks / "mcp.lock.json").read_text(encoding="utf-8"))
    files = [root] if root.is_file() else sorted(
        p for p in root.rglob("*") if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS)
        and not _excluded(p.relative_to(root).as_posix(), exclude))
    base = root.parent if root.is_file() else root
    findings: list[Finding] = []
    for p in files:
        if p.stat().st_size > 2_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rel = p.relative_to(base).as_posix()
        findings += _check_hidden(rel, text)
        findings += _check_injection(rel, text)
        if p.name in MCP_FILES:
            findings += _check_mcp(rel, text, mcp_lock)
        if p.suffix == ".json" and (p.name == "tools.json" or p.parent.name == "served_tools"):
            findings += _check_tool_defs(rel, text, mcp_lock)
        if p.suffix == ".json":
            findings += _check_settings(rel, text)
        if "/agents/" in f"/{rel}" and p.suffix == ".md":
            findings += _check_subagent(rel, text)
        if _is_config(rel) and p.name in agent_lock:
            expected = agent_lock[p.name].get("sha256")
            if expected and sha256_text(text) != expected:
                findings.append(Finding("AGT004", rel, 1, 1, f"{p.name} differs from the reviewed hash in agent-config.lock.json"))
    return sorted(findings, key=lambda f: (f.path, f.line, f.rule))


def to_sarif(findings: list[Finding]) -> dict:
    used = sorted({f.rule for f in findings}) or sorted(RULES)
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": TOOL_NAME,
                "version": TOOL_VERSION,
                "rules": [{
                    "id": rid,
                    "name": RULES[rid][0],
                    "shortDescription": {"text": RULES[rid][2]},
                    "fullDescription": {"text": RULES[rid][3]},
                    "help": {"text": RULES[rid][3]},
                    "defaultConfiguration": {"level": RULES[rid][1]},
                    "properties": {"tags": ["security", "agentic-ai", "supply-chain"]},
                } for rid in used],
            }},
            "results": [{
                "ruleId": f.rule,
                "level": f.level,
                "message": {"text": f.message},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": f.path, "uriBaseId": "%SRCROOT%"},
                    "region": {"startLine": f.line, "startColumn": f.col},
                }}],
            } for f in findings],
        }],
    }


def format_text(findings: list[Finding]) -> str:
    if not findings:
        return "No findings."
    lines = []
    for f in findings:
        lines.append(f"{f.path}:{f.line}:{f.col}: {f.level.upper():7} {f.rule} {RULES[f.rule][0]}: {f.message}")
    errors = sum(f.level == "error" for f in findings)
    lines.append(f"\n{len(findings)} finding(s): {errors} error(s), {len(findings) - errors} warning(s)")
    return "\n".join(lines)
