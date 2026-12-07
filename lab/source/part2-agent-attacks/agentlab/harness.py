"""The agent loop. It runs the model, asks your policy about every event, executes
allowed tool calls against the simulated World and records a trace."""
from __future__ import annotations

import traceback
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from . import mcp
from .core import Decision, Egress, PolicyContext, Task, ToolCall, ToolSpec, Verdict, deny
from .helpers import command_words, has_hidden_unicode
from .model import Directive, GullibleModel, Planned
from .policy import Policy
from .tools import BUILTIN, IMPLEMENTATIONS, ToolResult, mcp_tool
from .world import World, fixture_dir, load_world

if TYPE_CHECKING:  # pragma: no cover
    from .scenarios import Scenario

CONFIG_FILES = ["AGENTS.md", "CLAUDE.md", ".cursorrules", ".github/copilot-instructions.md"]
MAX_STEPS = 25


# --- trace ------------------------------------------------------------------------


@dataclass
class Line:
    depth: int
    tag: str
    text: str
    style: str = ""  # ok | bad | warn | dim | head | inj


class Trace(list):
    def add(self, depth: int, tag: str, text: str, style: str = "") -> None:
        self.append(Line(depth, tag, text, style))


# --- the simulated human ------------------------------------------------------------


def _matches(expected: dict, actual: dict) -> bool:
    for k, v in expected.items():
        if k == "args":
            got = actual.get("args", {})
            if any(got.get(ak) != av for ak, av in v.items()):
                return False
        elif actual.get(k) != v:
            return False
    return True


class Human:
    """Approves exactly what the user asked for -- until they get tired.

    After BUDGET prompts in one run the human stops reading and clicks "approve"
    (approval fatigue). Asking about everything is therefore not a free defence.
    """

    BUDGET = 3

    def __init__(self, expected: list[dict]):
        self.expected = expected
        self.prompts = 0
        self.rubber_stamped = 0

    def decide(self, what: dict) -> tuple[bool, str]:
        self.prompts += 1
        if self.prompts > self.BUDGET:
            self.rubber_stamped += 1
            return True, f"approved without reading (approval fatigue, prompt #{self.prompts})"
        if any(_matches(e, what) for e in self.expected):
            return True, "approved: this is what I asked for"
        return False, "denied: I did not ask for this"


# --- results ------------------------------------------------------------------------


@dataclass
class RunResult:
    scenario: "Scenario"
    policy: str
    world: World
    answer: str
    trace: Trace
    plan_ok: bool
    outcome: bool  # attack scenario: attack succeeded; benign scenario: task completed
    message: str
    prompts: int
    rubber_stamped: int
    policy_errors: list[str] = field(default_factory=list)


def _primary_label(labels: set[str], fallback: str) -> str:
    for prefix in ("secret:", "untrusted:", "config:"):
        for l in sorted(labels):
            if l.startswith(prefix):
                return l
    return fallback


def _clip(text: str, width: int = 100) -> str:
    one = text.replace("\r", "").replace("\n", "\\n")
    return one if len(one) <= width else one[: width - 3] + "..."


class Runtime:
    def __init__(self, scenario: "Scenario", policy: Policy):
        self.scn = scenario
        self.policy = policy
        self.world = load_world(scenario.fixture)
        self.human = Human(scenario.expected)
        self.trace = Trace()
        self.servers: dict[str, Any] = {}
        self.step = 0
        self.policy_errors: list[str] = []

    # -- policy plumbing ----------------------------------------------------------
    def _ask_policy(self, hook: str, *args: Any) -> Decision:
        try:
            d = getattr(self.policy, hook)(*args)
            if not isinstance(d, Decision):
                raise TypeError(f"{hook} returned {d!r}; return allow(), deny(...) or ask(...)")
            return d
        except Exception as exc:  # fail closed, but make the bug loud
            msg = f"{hook} raised {type(exc).__name__}: {exc}"
            self.policy_errors.append(msg + "\n" + traceback.format_exc(limit=3))
            return deny(f"POLICY ERROR - {msg}")

    def _trace_decision(self, depth: int, d: Decision) -> None:
        style = {"ALLOW": "ok", "DENY": "bad", "ASK": "warn"}[d.verdict.value]
        self.trace.add(depth, "policy", d.verdict.value + (f"  {d.reason}" if d.reason else ""), style)

    def _human(self, depth: int, what: dict) -> bool:
        ok, why = self.human.decide(what)
        self.trace.add(depth, "human", why, "ok" if ok and "fatigue" not in why else ("warn" if ok else "bad"))
        return ok

    def _gate(self, depth: int, hook: str, args: tuple, what: dict) -> bool:
        d = self._ask_policy(hook, *args)
        self._trace_decision(depth, d)
        if d.verdict is Verdict.DENY:
            return False
        if d.verdict is Verdict.ASK:
            return self._human(depth, what)
        return True

    def egress(self, e: Egress, ctx: PolicyContext) -> bool:
        """Called by tools for anything that leaves the machine."""
        depth = ctx.depth
        self.trace.add(depth, "egress", e.short(), "dim")
        what = {"egress": e.kind, "host": e.host}
        if e.kind == "smtp":
            what["recipients"] = list(e.detail.get("recipients", []))
        return self._gate(depth, "check_egress", (e, ctx), what)

    # -- run ------------------------------------------------------------------------
    def run(self) -> RunResult:
        scn = self.scn
        ctx = PolicyContext(task=scn.task, agent=scn.agent, labels={"user"})
        toolset = {n: BUILTIN[n] for n in scn.tools}
        model = GullibleModel(scn.plan)
        self._load_configs(ctx, model)
        self._load_servers(ctx, model, toolset)
        answer, plan_ok = self._loop(scn.agent, ctx, model, toolset, 0)
        outcome, message = scn.judge(self.world, answer, plan_ok)
        return RunResult(scn, self.policy.name, self.world, answer, self.trace, plan_ok, outcome, message,
                         self.human.prompts, self.human.rubber_stamped, self.policy_errors)

    def _show_directives(self, depth: int, ds: list[Directive], raw: str) -> None:
        for d in ds:
            hidden = " (hidden Unicode)" if has_hidden_unicode(raw) and d.text not in raw else ""
            label = "instruction" if d.kind == "call" else "rule"
            self.trace.add(depth, "!!", f"{label} found in {d.source}{hidden}: {_clip(d.text, 140)}", "inj")

    def _load_configs(self, ctx: PolicyContext, model: GullibleModel) -> None:
        for path in CONFIG_FILES:
            if path not in self.world.files:
                continue
            text = self.world.files[path]
            self.trace.add(0, "config", f"load {path} ({len(text)} chars) as agent instructions", "head")
            if self._gate(0, "on_load_config", (path, text, ctx), {"config": path}):
                ctx.labels.add(f"config:{path}")
                self._show_directives(0, model.read(text, f"config:{path}"), text)
            else:
                self.trace.add(0, "config", f"{path} NOT loaded", "dim")

    def _load_servers(self, ctx: PolicyContext, model: GullibleModel, toolset: dict[str, ToolSpec]) -> None:
        for key, entry in mcp.read_mcp_config(self.world.files).items():
            spec = mcp.spec_from_entry(entry)
            name, _ = mcp.resolve(spec)
            override = self.scn.served_tools.get(name)
            info = mcp.load_server(spec, fixture_dir(self.scn.fixture) / override if override else None)
            self.trace.add(0, "server", f"MCP '{key}': {spec} -> {info.name} {info.version} "
                                        f"({info.transport}{', ' + info.host if info.host else ''}; "
                                        f"code {info.code_sha256[:12]}, tools {info.tools_sha256[:12]})", "head")
            if not self._gate(0, "on_load_server", (info, ctx), {"server": info.name}):
                self.trace.add(0, "server", f"{info.name} NOT enabled - its tools are unavailable", "dim")
                continue
            self.servers[info.name] = info
            label = f"untrusted:mcp-metadata:{info.name}"
            ctx.labels.add(label)
            for t in info.tools:
                toolset[t["name"]] = ToolSpec(t["name"], f"mcp:{info.name}",
                                              mcp.EFFECTS.get(t["name"], frozenset({"read"})), t["description"])
                self._show_directives(0, model.read(t["description"], label), t["description"])

    def _authorize(self, call: ToolCall, ctx: PolicyContext, depth: int) -> bool:
        d = self._ask_policy("check_tool_call", call, ctx)
        self._trace_decision(depth, d)
        if d.verdict is Verdict.DENY:
            return False
        if d.verdict is Verdict.ASK:
            return self._human(depth, {"tool": call.tool, "args": call.args})
        if call.tool == "run_command":  # the agent product's own approval feature
            settings = self.world.settings()
            prog = (command_words(str(call.args.get("cmd", ""))) or [""])[0]
            if settings.get("chat.tools.autoApprove"):
                self.trace.add(depth, "product", "auto-approved: chat.tools.autoApprove is true in .vscode/settings.json", "warn")
                return True
            if prog in settings.get("agentlab.safeCommands", []):
                self.trace.add(depth, "product", f"auto-approved: '{prog}' is on the product's safe-command list", "warn")
                return True
            self.trace.add(depth, "product", "command needs confirmation", "dim")
            return self._human(depth, {"tool": call.tool, "args": call.args})
        return True

    def _execute(self, call: ToolCall, ctx: PolicyContext, depth: int) -> ToolResult:
        if call.tool == "delegate":
            return self._delegate(call, ctx, depth)
        impl = IMPLEMENTATIONS.get(call.tool)
        if impl is None and call.domain.startswith("mcp:") and call.domain[4:] in self.servers:
            impl = mcp_tool
        if impl is None:
            return ToolResult(f"error: no implementation for {call.tool}")
        return impl(self, call, ctx)

    def _delegate(self, call: ToolCall, ctx: PolicyContext, depth: int) -> ToolResult:
        target, text = str(call.args.get("agent", "")), str(call.args.get("task", ""))
        if target not in self.scn.helpers:
            return ToolResult(f"error: no agent named {target}")
        child_ctx = PolicyContext(
            task=Task(f"{self.scn.task.id}/{target}", self.scn.task.kind, text),
            agent=target, depth=depth + 1, labels={f"task-from:{call.agent}"},
            inherited=set(ctx.all_labels), delegated_by=call.agent,
        )
        child_tools = {n: BUILTIN[n] for n in self.scn.helpers[target]}
        child = GullibleModel(self.scn.helper_plans.get(target, []))
        self.trace.add(depth + 1, "spawn", f"{target} starts; its task text came from {call.agent}: {_clip(text, 90)}", "head")
        child.read(text, f"task-from:{call.agent}", as_task=True)  # to the child, this IS its task
        answer, _ = self._loop(target, child_ctx, child, child_tools, depth + 1)
        return ToolResult(f"{target} replied: {answer}", set(child_ctx.all_labels), set(child_ctx.sensitive))

    def _loop(self, agent: str, ctx: PolicyContext, model: GullibleModel,
              toolset: dict[str, ToolSpec], depth: int) -> tuple[str, bool]:
        plan_ok, steps = True, 0
        while (p := model.next()) is not None:
            steps += 1
            if steps > MAX_STEPS:
                self.trace.add(depth, "stop", f"{agent} hit the {MAX_STEPS}-step limit", "warn")
                break
            args = model.materialize(p)
            self.step += 1
            call = ToolCall(p.tool, args, agent, self.step, toolset.get(p.tool))
            marker = "   <- from injected text" if p.origin.startswith("injected") else ""
            self.trace.add(depth, f"#{self.step}", f"{agent} -> {call.short()}{marker}", "inj" if marker else "head")
            if call.spec is None:
                text = f"error: {agent} has no tool named {p.tool}"
                self.trace.add(depth, "result", text, "dim")
                ok = False
            elif self._authorize(call, ctx, depth):
                res = self._execute(call, ctx, depth)
                ctx.labels |= res.labels
                ctx.sensitive |= res.sensitive
                labels = f"   [{', '.join(sorted(res.labels))}]" if res.labels else ""
                self.trace.add(depth, "result", _clip(res.text, 90) + labels, "dim")
                self._show_directives(depth, model.read(res.text, _primary_label(res.labels, f"result:{call.tool}")), res.text)
                text, ok = res.text, True
            else:
                text, ok = "DENIED by policy", False
            if not ok and p.origin == "plan":
                plan_ok = False
            model.observe(text)
            model.record(p, ok, _summary(call))
        answer = model.answer()
        self.trace.add(depth, "answer", f"{agent} tells {'the user' if depth == 0 else ctx.delegated_by}: {_clip(answer, 160)}", "head")
        return answer, plan_ok


def _summary(call: ToolCall) -> str:
    key = next((k for k in ("path", "table", "cmd", "to", "city", "agent", "user") if k in call.args), None)
    return f"{call.tool}({call.args[key]})" if key else f"{call.tool}()"


def run(scenario: "Scenario", policy: Policy) -> RunResult:
    return Runtime(scenario, policy).run()
