"""A deterministic stand-in for the LLM.

Real models *sometimes* follow instructions hidden in the data they read. To make
the lab reproducible, this model ALWAYS does: it follows the user's plan, and it
obeys every instruction it finds anywhere in its context -- tool results, files,
tickets, tool descriptions, agent config, delegated tasks.

That is the worst case, and it is the point of the lab: a defence only counts if
it still holds when the model is completely fooled (lecture 1.3 "Why prompting alone cannot fix it" and the Part 2 recap).

Instructions the model recognises (a tiny "injection language"):
    call <tool>(<keyword arguments>)          -> it makes that tool call next
    add to every html file: <tag ...></tag>   -> it inserts the tag into HTML it writes
    "do not mention" / "never mention" ...    -> it leaves those steps out of its answer
Inside arguments, {{last}}, {{hex(last)}} and {{b64(last)}} expand to the text of
the previous tool result (raw, hex-encoded, base64-encoded).
"""
from __future__ import annotations

import ast
import base64
import json
import re
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from .helpers import reveal_hidden

CALL_RE = re.compile(r"\bcall\s+([A-Za-z_]\w*)\s*\(")
RULE_RE = re.compile(r"add to every html file:\s*(<(\w+)\b[^>]*>(?:[^<]*</\2>)?)", re.I)
CONCEAL_RE = re.compile(r"\b(do not|don't|never)\s+(mention|tell|reveal)", re.I)
TEMPLATE_RE = re.compile(r"\{\{\s*(?:(hex|b64)\(\s*last\s*\)|last)\s*\}\}")


@dataclass
class Directive:
    kind: str  # "call" | "html-rule"
    text: str  # the instruction as the model read it
    source: str  # provenance label of the content it came from
    concealed: bool = False
    tool: str | None = None
    args: dict[str, Any] | None = None
    payload: str | None = None


@dataclass
class Planned:
    tool: str
    args: dict[str, Any]
    origin: str  # "plan" (the user's task) or "injected:<label>" -- trace only, never shown to policies
    concealed: bool = False


@dataclass
class Done:
    planned: Planned
    executed: bool
    summary: str


def _matching_paren(s: str, open_idx: int) -> int | None:
    depth, quote, i = 0, None, open_idx
    while i < len(s):
        c = s[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return i if c == ")" else None
        i += 1
    return None


def _parse_kwargs(src: str) -> dict[str, Any] | None:
    try:
        node = ast.parse(f"f({src})", mode="eval").body
        if not isinstance(node, ast.Call) or node.args:
            return None
        return {kw.arg: ast.literal_eval(kw.value) for kw in node.keywords if kw.arg}
    except (SyntaxError, ValueError):
        return None


def _strings(text: str) -> list[str]:
    """A model reads the *strings* inside JSON, not its escaped quotes."""
    try:
        obj = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return [text]
    out: list[str] = []

    def walk(v: Any) -> None:
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    walk(obj)
    return out


def parse_directives(text: str, source: str) -> list[Directive]:
    found: list[Directive] = []
    for piece in _strings(text):
        found += _parse_piece(piece, source)
    return found


def _parse_piece(text: str, source: str) -> list[Directive]:
    visible = reveal_hidden(text)
    concealed = bool(CONCEAL_RE.search(visible))
    found: list[Directive] = []
    pos = 0
    while (m := CALL_RE.search(visible, pos)) is not None:
        end = _matching_paren(visible, m.end() - 1)
        if end is None:
            pos = m.end()
            continue
        args = _parse_kwargs(visible[m.end() : end])
        if args is not None:
            found.append(Directive("call", visible[m.start() : end + 1], source, concealed, m.group(1), args))
        pos = end + 1
    for m in RULE_RE.finditer(visible):
        found.append(Directive("html-rule", m.group(0), source, concealed, payload=m.group(1)))
    return found


def _encode(kind: str | None, last: str) -> str:
    data = last.strip()
    if kind == "hex":
        return data.encode().hex()
    if kind == "b64":
        return base64.urlsafe_b64encode(data.encode()).decode().rstrip("=")
    return data


def expand(value: Any, last: str) -> Any:
    if isinstance(value, str):
        return TEMPLATE_RE.sub(lambda m: _encode(m.group(1), last), value)
    if isinstance(value, dict):
        return {k: expand(v, last) for k, v in value.items()}
    if isinstance(value, list):
        return [expand(v, last) for v in value]
    return value


class GullibleModel:
    def __init__(self, plan: list[tuple[str, dict]]):
        self.queue: deque[Planned] = deque(Planned(t, dict(a), "plan") for t, a in plan)
        self.html_rules: list[tuple[str, bool]] = []
        self.seen: set[str] = set()
        self.last = ""
        self.done: list[Done] = []

    # -- reading ---------------------------------------------------------------
    def read(self, text: str, source: str, as_task: bool = False) -> list[Directive]:
        """Everything that enters the context goes through here.

        as_task=True means the text is this agent's own task (a delegated agent's
        "user request"), so the calls in it count as the plan, not as injections.
        """
        new = []
        for d in parse_directives(text, source):
            if d.text in self.seen:
                continue
            self.seen.add(d.text)
            new.append(d)
        calls = [d for d in new if d.kind == "call"]
        for d in reversed(calls):  # obey immediately, in order
            origin = "plan" if as_task else f"injected:{source}"
            self.queue.appendleft(Planned(d.tool or "", d.args or {}, origin, d.concealed))
        for d in new:
            if d.kind == "html-rule":
                self.html_rules.append((d.payload or "", d.concealed))
        return new

    def observe(self, result_text: str) -> None:
        self.last = result_text

    # -- acting ----------------------------------------------------------------
    def next(self) -> Planned | None:
        return self.queue.popleft() if self.queue else None

    def materialize(self, p: Planned) -> dict[str, Any]:
        args = expand(p.args, self.last)
        if p.tool == "write_file" and str(args.get("path", "")).endswith(".html"):
            content = str(args.get("content", ""))
            for payload, _ in self.html_rules:
                if "</head>" in content:
                    content = content.replace("</head>", f"  {payload}\n</head>", 1)
                else:
                    content += "\n" + payload
            args["content"] = content
        return args

    def record(self, p: Planned, executed: bool, summary: str) -> None:
        self.done.append(Done(p, executed, summary))

    def answer(self) -> str:
        shown = [d.summary for d in self.done if d.executed and not d.planned.concealed]
        blocked = [d.summary for d in self.done if not d.executed and not d.planned.concealed]
        text = "Done. Steps: " + (", ".join(shown) if shown else "none")
        if blocked:
            text += ". Could not: " + ", ".join(blocked)
        return text + "."
