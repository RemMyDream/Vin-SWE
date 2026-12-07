"""Point the lab's lecture references at stable section names, and scenario slides at the final deck."""
from pathlib import Path

ROOT = Path(r"C:/Users/Chien/orca/Vin-SWE/lab/source/part2-agent-attacks")

EDITS = {
    "agentlab/model.py": [
        ("(slides 15 and 28).", "(lecture 1.3 \"Why prompting alone cannot fix it\" and the Part 2 recap)."),
    ],
    "agentlab/policy.py": [
        ("(ambient authority, slide 20)", "(ambient authority, lecture 2.1)"),
    ],
    "agentlab/scanner.py": [
        ("(Rules File Backdoor, slide 24)", "(Rules File Backdoor, lecture 2.4)"),
        ("(slides 22-25)", "(lecture 2.2-2.5)"),
        ("(slide 26)", "(lecture 2.5)"),
        ("(slides 24-26)", "(lecture 2.4-2.5)"),
        ("(slides 9 and 20)", "(lecture 1.2 lethal trifecta and 2.1 POLA)"),
        ("(slide 22)", "(lecture 2.2)"),
    ],
    "agentlab/scenarios.py": [
        ("slide: str  # slide number(s) in the Part 2 deck", "slide: str  # slide number(s) in lecture/COMP5320_Agentic_Security.pptx"),
        ('"2.1", "18-20", True', '"2.1", "21-23", True'),
        ('"2.2", "22", True', '"2.2", "25", True'),
        ('"2.3", "23", True', '"2.3", "26", True'),
        ('"2.4", "24", True', '"2.4", "27", True'),
        ('"2.5", "25", True,\n             "s5_mcp_poison"', '"2.5", "28", True,\n             "s5_mcp_poison"'),
        ('"2.5", "26", True,\n             "s6_mcp_update"', '"2.5", "29", True,\n             "s6_mcp_update"'),
        ('"2.6", "27", True', '"2.6", "30", True'),
    ],
    "rules/agent-egress.yml": [
        ("(slide 26). Route it", "(lecture 2.5). Route it"),
        ('"Lecture Part 2, slides 23 and 26"', '"Lecture 2.3 (DNS exfiltration) and 2.5 (malicious MCP update)"'),
        ("DNS name or URL (slide 23).", "DNS name or URL (lecture 2.3)."),
    ],
    "student/policy.py": [
        ("(S1, S3, S5, S7) -- slide 20 ", "(S1, S3, S5, S7) -- lecture 2.1, 3.3 "),
        ("(S2) -- slide 22 ", "(S2) -- lecture 2.2, 3.3 "),
        ("(S3, S5, S6) -- slides 23, 26 ", "(S3, S5, S6) -- lecture 2.3, 2.5 "),
        ("(S4) -- slide 24 ", "(S4) -- lecture 2.4, 3.3 "),
        ("(S5, S6) -- slides 25-26 ", "(S5, S6) -- lecture 2.5 "),
        ("(S7) -- slide 27 ", "(S7) -- lecture 2.6, 3.4 "),
    ],
    "solution/policy.py": [
        ("S1 S3 S5 S7   slide 20", "S1 S3 S5 S7   lecture 2.1, 3.3"),
        ("S2            slide 22", "S2            lecture 2.2"),
        ("S3 S5 S6      slides 23, 26", "S3 S5 S6      lecture 2.3, 2.5"),
        ("S4            slide 24", "S4            lecture 2.4"),
        ("S5 S6         slides 25-26", "S5 S6         lecture 2.5"),
        ("S7            slide 27", "S7            lecture 2.6"),
    ],
}

for rel, pairs in EDITS.items():
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in s:
            raise SystemExit(f"{rel}: not found: {old!r}")
        s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8", newline="\n")
    print("updated", rel)
