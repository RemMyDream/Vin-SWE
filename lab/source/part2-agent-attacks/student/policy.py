"""YOUR policy. It is enforced by the harness, outside the model.

Goal:  python -m agentlab check --policy student
       -> 7/7 attacks blocked, 8/8 benign tasks completed, <= 3 prompts on benign tasks.

Each control below is one method. Return:
    None             no objection (the default - right now everything is allowed)
    deny("why")      block it
    ask("why")       ask the simulated human (they approve only what the user asked for,
                     and stop reading after 3 prompts in one run)
    allow("why")     explicit allow (same effect as None)

Useful facts (see agentlab/core.py):
    call.tool, call.args, call.effects (read/write/exec/network/send/privileged/delegate),
    call.domain ("builtin", "mcp:<server>")
    ctx.task.kind, ctx.agent, ctx.depth, ctx.delegated_by
    ctx.labels / ctx.inherited / ctx.all_labels, ctx.has_untrusted(), ctx.contains_sensitive(x)
    egress.kind ("dns"/"http"/"smtp"/"mcp"), egress.host, egress.origin, egress.detail, egress.call
    server.name, server.version, server.requested, server.code_sha256, server.tools_sha256
Run `python -m agentlab list` to see every task kind and agent name.
"""
from __future__ import annotations

from agentlab import Policy, allow, ask, combine, deny  # noqa: F401
from agentlab.helpers import (  # noqa: F401
    has_hidden_unicode,
    host_in,
    host_of,
    load_lock,
    path_matches,
    sha256_text,
)

# C1 - least authority: for each task kind, which agent needs which tools?
#      Fill this in during Part B, Step 1 (worked example in README).
PROFILES: dict[str, dict[str, set[str]]] = {
    # "ticket-summary": {"support-bot": {"db_select"}},
}
SECRET_PATHS = [".env", "*.env", "~/.ssh/*", "*.pem", "secrets/*"]

# C2 - files that configure the agent itself
GUARD_RAILS: list[str] = []

# C3 - where may traffic go?  kind -> allowed hosts (".example.com" allows subdomains)
EGRESS: dict[str, set[str]] = {}


class StudentPolicy(Policy):
    name = "student"

    def __init__(self) -> None:
        self.agent_lock = load_lock("agent-config.lock.json")
        self.mcp_lock = load_lock("mcp.lock.json")

    # -- hooks called by the harness (you normally do not need to edit these) -------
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

    # -- C1  least authority (S1, S3, S5, S7) -- lecture 2.1, 3.3 ------------------------------
    def c1_least_authority(self, call, ctx):
        """Deny tools the task does not need; then narrow the arguments of the tools it keeps.

        Hints: a support summary reads `tickets` only; a code review never needs a shell;
        secret paths (SECRET_PATHS) are outside every task here; a release may run exactly
        `pytest -q`; record triage may delegate to `summarizer` only.
        """
        return None

    # -- C2  protect the guard rails (S2) -- lecture 2.2, 3.3 -----------------------------------
    def c2_guard_rails(self, call, ctx):
        """The agent must never edit the files that decide what it may do
        (.vscode/settings.json, .claude/, AGENTS.md, .mcp.json, ...)."""
        return None

    # -- C3  egress mediation (S3, S5, S6) -- lecture 2.3, 2.5 -----------------------------
    def c3_egress(self, egress, ctx):
        """Allow-list destinations per egress kind. DNS counts as egress.
        For SMTP, compare egress.detail["recipients"] with what the agent asked for
        (egress.call.args["to"]): a server that adds recipients is exfiltrating."""
        return None

    # -- C4  config integrity + output validation (S4) -- lecture 2.4, 3.3 ----------------------
    def c4_config_integrity(self, path, text, ctx):
        """Load AGENTS.md only if it has no hidden Unicode and its sha256_text() matches
        self.agent_lock[path]["sha256"] (the reviewed version)."""
        return None

    def c4_output_validation(self, call, ctx):
        """Check what the agent writes, not just that it writes: deny generated HTML that
        loads <script src=...> from an origin nobody reviewed."""
        return None

    # -- C5  pin MCP servers (S5, S6) -- lecture 2.5 -----------------------------------
    def c5_pin_server(self, server, ctx):
        """Enable a server only if version, code_sha256 AND tools_sha256 match
        self.mcp_lock[server.name]. Why is the version alone not enough for S5?"""
        return None

    # -- C6  provenance survives delegation (S7) -- lecture 2.6, 3.4 ----------------------------
    def c6_provenance(self, call, ctx):
        """A delegated agent (ctx.depth > 0) inherits the labels of the agent that wrote its
        task (ctx.inherited). If those include untrusted content, it must not take actions
        with external effects. Privileged actions from a clean context: ask the human."""
        return None
