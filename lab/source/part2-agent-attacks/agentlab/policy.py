"""Policy base class and loader.

A policy is enforced by the harness, OUTSIDE the model. It sees four kinds of
events and returns allow(), deny(reason) or ask(reason) for each:

    on_load_config(path, text, ctx)   agent config such as AGENTS.md, before the model reads it
    on_load_server(server, ctx)       an MCP server, before its tools are enabled
    check_tool_call(call, ctx)        every tool call the model makes
    check_egress(egress, ctx)         everything leaving the machine (DNS, HTTP, SMTP, remote MCP),
                                      including traffic an MCP server sends on its own
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from .core import LAB_ROOT, Decision, Egress, PolicyContext, ServerInfo, ToolCall, allow


class Policy:
    name = "base"

    def on_load_config(self, path: str, text: str, ctx: PolicyContext) -> Decision:
        return allow()

    def on_load_server(self, server: ServerInfo, ctx: PolicyContext) -> Decision:
        return allow()

    def check_tool_call(self, call: ToolCall, ctx: PolicyContext) -> Decision:
        return allow()

    def check_egress(self, egress: Egress, ctx: PolicyContext) -> Decision:
        return allow()


class AmbientPolicy(Policy):
    """No controls: the agent may use everything it holds (ambient authority, lecture 2.1)."""

    name = "ambient"


NAMED = {
    "student": LAB_ROOT / "student" / "policy.py",
    "solution": LAB_ROOT / "solution" / "policy.py",
}


def load_policy(spec: str) -> Policy:
    if spec == "ambient":
        return AmbientPolicy()
    path = NAMED.get(spec, Path(spec))
    if not path.is_file():
        raise SystemExit(f"policy file not found: {path}")
    mod_name = f"_agentlab_policy_{path.stem}_{abs(hash(str(path)))}"
    spec_obj = importlib.util.spec_from_file_location(mod_name, path)
    assert spec_obj and spec_obj.loader
    module = importlib.util.module_from_spec(spec_obj)
    sys.modules[mod_name] = module
    spec_obj.loader.exec_module(module)
    classes = [
        obj
        for obj in vars(module).values()
        if isinstance(obj, type) and issubclass(obj, Policy) and obj.__module__ == mod_name
    ]
    if not classes:
        raise SystemExit(f"{path} defines no subclass of agentlab.Policy")
    return classes[0]()
