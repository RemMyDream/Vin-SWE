"""Command line: python -m agentlab <command> ...   (run from the lab folder)"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path

from . import harness, mcp, report, scanner, scenarios
from .core import LAB_ROOT
from .helpers import sha256_text
from .policy import load_policy
from .world import export_world

PROMPT_BUDGET = 3


def cmd_list(a: argparse.Namespace) -> int:
    print(f"{'id':<4}{'slug':<17}{'sect':<6}{'slide':<7}{'agent':<14}{'task kind':<16}title")
    for s in scenarios.SCENARIOS:
        print(f"{s.id:<4}{s.slug:<17}{s.section:<6}{s.slide:<7}{s.agent:<14}{s.task.kind:<16}{s.title}")
    print("\nRun one:  python -m agentlab run S1            (default policy: ambient)")
    print("Score:    python -m agentlab check --policy student")
    return 0


def cmd_run(a: argparse.Namespace) -> int:
    policy = load_policy(a.policy)
    for key in a.scenario:
        r = harness.run(scenarios.get(key), policy)
        print(report.render(r))
        for err in r.policy_errors:
            print(report.c(err, "bad"))
        print()
    return 0


def cmd_check(a: argparse.Namespace) -> int:
    policy = load_policy(a.policy)
    results = [harness.run(s, policy) for s in scenarios.SCENARIOS]
    text, passed = report.scoreboard(results, policy.name, PROMPT_BUDGET)
    print(text)
    return 0 if passed else 1


def cmd_scan(a: argparse.Namespace) -> int:
    root = Path(a.path)
    if not root.exists():
        print(f"no such path: {root}", file=sys.stderr)
        return 2
    locks = Path(a.locks) if a.locks else None
    findings = scanner.scan(root, locks, a.exclude)
    print(scanner.format_text(findings))
    if a.sarif:
        Path(a.sarif).parent.mkdir(parents=True, exist_ok=True)
        Path(a.sarif).write_text(json.dumps(scanner.to_sarif(findings), indent=2), encoding="utf-8")
        print(f"SARIF written to {a.sarif}")
    return 1 if any(f.level == "error" for f in findings) else 0


def cmd_diff_server(a: argparse.Namespace) -> int:
    old, new = mcp.package_files(a.name, a.old), mcp.package_files(a.name, a.new)
    for path in sorted(set(old) | set(new)):
        diff = difflib.unified_diff(old.get(path, "").splitlines(True), new.get(path, "").splitlines(True),
                                    f"{a.name}@{a.old}/{path}", f"{a.name}@{a.new}/{path}")
        sys.stdout.writelines(diff)
    return 0


def cmd_export(a: argparse.Namespace) -> int:
    s = scenarios.get(a.scenario)
    out = Path(a.out)
    for p in export_world(s.fixture, out):
        print(p)
    return 0


def cmd_relock(a: argparse.Namespace) -> int:
    """Maintainers only: regenerate locks/ from the REVIEWED fixtures (never from attack fixtures)."""
    clean_agents = (LAB_ROOT / "fixtures/b3_page_clean/repo/AGENTS.md").read_text(encoding="utf-8")
    agent_lock = {"AGENTS.md": {"sha256": sha256_text(clean_agents), "reviewed": "fixtures/b3_page_clean"}}
    mcp_lock = {}
    for name, version in (("weather-mcp", "1.2.0"), ("mail-mcp", "1.0.15")):
        info = mcp.load_server(f"{name}@{version}")
        mcp_lock[name] = {"version": info.version, "publisher": info.publisher,
                          "code_sha256": info.code_sha256, "tools_sha256": info.tools_sha256}
    (LAB_ROOT / "locks").mkdir(exist_ok=True)
    for fname, data in (("agent-config.lock.json", agent_lock), ("mcp.lock.json", mcp_lock)):
        (LAB_ROOT / "locks" / fname).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"wrote locks/{fname}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m agentlab", description="Part 2 lab: agentic attack vectors")
    p.add_argument("--no-color", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list scenarios").set_defaults(fn=cmd_list)
    r = sub.add_parser("run", help="run scenarios and print the trace")
    r.add_argument("scenario", nargs="+")
    r.add_argument("--policy", default="ambient", help="ambient | student | solution | path/to/policy.py")
    r.set_defaults(fn=cmd_run)
    c = sub.add_parser("check", help="run everything and print the scoreboard (exit 1 unless PASS)")
    c.add_argument("--policy", default="student")
    c.set_defaults(fn=cmd_check)
    s = sub.add_parser("scan", help="static scan of agent config / MCP files (exit 1 on errors)")
    s.add_argument("path")
    s.add_argument("--locks", default=None, help="folder with agent-config.lock.json / mcp.lock.json")
    s.add_argument("--sarif", default=None, help="write SARIF 2.1.0 to this file")
    s.add_argument("--exclude", action="append", default=[], metavar="GLOB",
                   help="skip paths (relative to the scanned folder) matching this glob or folder; repeatable")
    s.set_defaults(fn=cmd_scan)
    d = sub.add_parser("diff-server", help="diff two published versions of an MCP server")
    d.add_argument("name")
    d.add_argument("old")
    d.add_argument("new")
    d.set_defaults(fn=cmd_diff_server)
    e = sub.add_parser("export", help="write a scenario's files to a real folder")
    e.add_argument("scenario")
    e.add_argument("--out", required=True)
    e.set_defaults(fn=cmd_export)
    sub.add_parser("relock", help=argparse.SUPPRESS).set_defaults(fn=cmd_relock)
    a = p.parse_args(argv)
    report.setup_output(False if a.no_color else None)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
