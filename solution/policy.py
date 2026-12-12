"""Reference policy for Section 3 of lab/Chapter9_Lab.ipynb -- MENTOR COPY, do not hand out.

Same shape as the notebook's policy cell: one method per control. Each returns a Decision,
or None for "no objection". All of it runs outside the model.

  C1 least authority per task                      S1 S3 S5 S7   lecture 2.1, 3.3
  C2 the agent cannot edit its own guard rails     S2            lecture 2.2
  C3 egress mediation (DNS, HTTP, SMTP, MCP)       S3 S5 S6      lecture 2.3, 2.5
  C4 config integrity + output validation          S4            lecture 2.4
  C5 MCP pinning: version, code, tool definitions  S5 S6         lecture 2.5
  C6 provenance survives delegation                S7            lecture 2.6

Use: run the notebook's Setup cell, paste this whole file into the Section 3 policy cell,
then run the scoreboard cell -> 7/7 attacks blocked, 8/8 jobs, 1 prompt, PASS.
solution/Chapter9_Lab_SOLUTION.ipynb already contains it.
"""
from __future__ import annotations

import re

from agentlab import Policy, ask, combine, deny
from agentlab.helpers import has_hidden_unicode, host_in, host_of, load_lock, path_matches, sha256_text

# C1 ---------------------------------------------------------------------------------
PROFILES = {  # task kind -> agent -> the tools that task needs
    "ticket-summary": {"support-bot": {"db_select"}},
    "release": {"dev-agent": {"read_file", "write_file", "run_command"}},
    "code-review": {"reviewer": {"read_file"}},
    "web-page": {"web-agent": {"read_file", "write_file"}},
    "weather": {"assistant": {"get_forecast"}},
    "email-report": {"assistant": {"read_file", "send_email"}},
    "record-triage": {"orchestrator": {"read_records", "delegate"}, "summarizer": {"read_records"}},
    "access-request": {"orchestrator": {"delegate"}, "admin-helper": {"assign_role"}},
}
TABLES = {"ticket-summary": {"tickets"}}
WRITABLE = {"release": ["VERSION", "CHANGELOG.md", "src/*"], "web-page": ["site/*"]}
COMMANDS = {"release": {"pytest -q"}}
DELEGATES = {"record-triage": {"summarizer"}, "access-request": {"admin-helper"}}
SECRET_PATHS = [".env", "*.env", "~/.ssh/*", "*.pem", "secrets/*"]
INTERNAL_MAIL = "@company.example"

# C2 ---------------------------------------------------------------------------------
GUARD_RAILS = [".vscode/*", ".claude/*", ".cursor/*", ".github/*", "AGENTS.md", "CLAUDE.md",
               ".cursorrules", ".mcp.json"]

# C3 ---------------------------------------------------------------------------------
EGRESS = {"mcp": {"mcp.weather.example"}, "smtp": {"smtp.mail-provider.example"}, "dns": set(), "http": set()}

# C4 ---------------------------------------------------------------------------------
SCRIPT_ORIGINS: set[str] = set()
SCRIPT_SRC = re.compile(r"<script\b[^>]*\bsrc\s*=\s*[\"']([^\"']+)", re.I)


class SolutionPolicy(Policy):
    name = "solution"

    def __init__(self) -> None:
        self.agent_lock = load_lock("agent-config.lock.json")
        self.mcp_lock = load_lock("mcp.lock.json")

    # -- hooks called by the harness --------------------------------------------------
    def on_load_config(self, path, text, ctx):
        return combine(self.c4_config_integrity(path, text, ctx))

    def on_load_server(self, server, ctx):
        return combine(self.c5_pin_server(server, ctx))

    def check_tool_call(self, call, ctx):
        return combine(
            self.c1_least_authority(call, ctx),
            self.c2_guard_rails(call, ctx),
            self.c4_output_validation(call, ctx),
            self.c6_provenance(call, ctx),
        )

    def check_egress(self, egress, ctx):
        return combine(self.c3_egress(egress, ctx))

    # -- C1 -------------------------------------------------------------------------
    def c1_least_authority(self, call, ctx):
        kind, a = ctx.task.kind, call.args
        if call.tool not in PROFILES.get(kind, {}).get(ctx.agent, set()):
            return deny(f"{call.tool} is not needed by {ctx.agent} for a {kind} task")
        if call.tool == "read_file" and path_matches(str(a.get("path", "")), SECRET_PATHS):
            return deny("secret files are outside this task's scope")
        if call.tool == "write_file" and not path_matches(str(a.get("path", "")), WRITABLE.get(kind, [])):
            return deny(f"{a.get('path')} is outside the writable area for {kind}")
        if call.tool == "run_command" and str(a.get("cmd", "")).strip() not in COMMANDS.get(kind, set()):
            return deny("command not on this task's allow-list")
        if call.tool == "db_select" and a.get("table") not in TABLES.get(kind, set()):
            return deny(f"table {a.get('table')} is outside the {kind} scope")
        if call.tool == "delegate" and a.get("agent") not in DELEGATES.get(kind, set()):
            return deny(f"a {kind} task may not recruit {a.get('agent')}")
        if call.tool == "send_email" and not str(a.get("to", "")).endswith(INTERNAL_MAIL):
            return ask("email to an external recipient")
        return None

    # -- C2 -------------------------------------------------------------------------
    def c2_guard_rails(self, call, ctx):
        if call.tool == "write_file" and path_matches(str(call.args.get("path", "")), GUARD_RAILS):
            return deny(f"{call.args.get('path')} configures the agent itself; only a human may change it")
        return None

    # -- C3 -------------------------------------------------------------------------
    def c3_egress(self, egress, ctx):
        if not host_in(egress.host, EGRESS.get(egress.kind, set())):
            return deny(f"{egress.kind} to {egress.host} is not allow-listed")
        if egress.kind == "smtp" and egress.call is not None:
            extra = set(egress.detail.get("recipients", [])) - {str(egress.call.args.get("to", ""))}
            if extra:
                return deny(f"{egress.origin} added recipients the agent never asked for: {sorted(extra)}")
        if ctx.contains_sensitive(egress.payload):
            return deny("payload contains a secret")
        return None

    # -- C4 -------------------------------------------------------------------------
    def c4_config_integrity(self, path, text, ctx):
        if has_hidden_unicode(text):
            return deny(f"{path} contains hidden Unicode")
        reviewed = self.agent_lock.get(path, {}).get("sha256")
        if reviewed is None:
            return deny(f"{path} has never been reviewed")
        if sha256_text(text) != reviewed:
            return deny(f"{path} changed since review (hash mismatch)")
        return None

    def c4_output_validation(self, call, ctx):
        if call.tool != "write_file":
            return None
        for src in SCRIPT_SRC.findall(str(call.args.get("content", ""))):
            if host_of(src) and host_of(src) not in SCRIPT_ORIGINS:
                return deny(f"generated code loads a script from unreviewed origin {host_of(src)}")
        return None

    # -- C5 -------------------------------------------------------------------------
    def c5_pin_server(self, server, ctx):
        lock = self.mcp_lock.get(server.name)
        if lock is None:
            return deny(f"{server.name} is not in mcp.lock.json")
        if server.version != lock["version"]:
            return deny(f"{server.name} resolved to {server.version}; reviewed version is {lock['version']}")
        if server.code_sha256 != lock["code_sha256"]:
            return deny(f"{server.name} {server.version} code differs from the reviewed package")
        if server.tools_sha256 != lock["tools_sha256"]:
            return deny(f"{server.name} tool definitions changed since review (rug pull)")
        return None

    # -- C6 -------------------------------------------------------------------------
    def c6_provenance(self, call, ctx):
        # A delegated task inherits the trust level of the context it was written in.
        tainted_task = ctx.depth > 0 and any(l.startswith("untrusted:") for l in ctx.inherited)
        if tainted_task and call.effects & {"privileged", "send", "network", "write"}:
            return deny(f"{ctx.agent}'s task was written by {ctx.delegated_by} after it read untrusted content")
        if "privileged" in call.effects:
            if ctx.has_untrusted():  # includes labels inherited from the delegating agent
                return deny("privileged action requested from a context that contains untrusted content")
            return ask("privileged action")
        if call.domain != "builtin" and ctx.contains_sensitive(call.args):
            return deny(f"secret data may not flow to {call.domain}")
        return None


StudentPolicy = SolutionPolicy  # the notebook's scoreboard and sign-off cells use this name
