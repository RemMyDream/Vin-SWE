# Labs: Security of Agentic AI Coding Tools

Hands-on material for the four lecture parts. Each folder is self-contained and has its own tutorial.

| Folder | Lecture part | What students do | Time | Needs |
|---|---|---|---|---|
| [`part1-prompt-injection/`](part1-prompt-injection/README.md) | Part 1 (slides 1–16: Intro Quiz, permissions, threat modelling, Issue #247 indirect prompt injection) | Run the 10-question Wayground Intro/Review Quiz, compare an unsafe toy agent against a least-privilege allowlist in an offline notebook, and inspect optional sandboxed Issue #247 fixtures. | 15–20 min (or 3 min poll + notebook) | Python 3.10+, Jupyter / VS Code / Colab, offline. |
| [`part2-agent-attacks/`](part2-agent-attacks/README.md) | Parts 1–2 (prompt injection → confused deputy, authority spoofing, DNS exfiltration, rules-file backdoor, MCP poisoning and malicious updates, amplification) | Run 7 attacks against a simulated agent and trace each flow (Part A). Write a policy that blocks all 7 without breaking 8 legitimate tasks (Part B). Scan agent config and MCP files with a CI gate using SARIF and exit codes (Part C). Build one control with an AI coding agent and verify it (Part D). | A+B 60 min, C+D 30 min | Python 3.10+, offline. Semgrep and an AI coding agent for C4/D. |
| [`part3-break-an/`](part3-break-an/Break_An.ipynb) | Part 3 (defensive architecture and secure prompting) | "Break An": six levels of attacking a Gemini-powered support agent in Google Colab. Each level adds one defence; level 6 (the trifecta rule) cannot be beaten. **Open it:** download `Break_An.ipynb`, go to [colab.research.google.com](https://colab.research.google.com), then choose *File → Upload notebook*. Or use the link your tutor posts on Canvas. | 30 min | Google account (Colab's built-in Gemini) |
| [`part3-agent-village/`](part3-agent-village/README.md) | Part 3 live demo | Interactive animation: 5 attacks, then 7 defences switched on one at a time; Sandbox mode for free play | 5–10 min | A browser |
| [`part4-dependency-audit/`](part4-dependency-audit/README.md) | Part 4 (verification and governance, 4.7–4.8) | Audit agent-written requirements with pip-audit, fix them, and make GitHub Actions or GitLab CI block the merge | 15 min local + CI after class | Python 3.10+, network; a disposable GitHub/GitLab repo for the CI step |

## Suggested 110-minute tutorial session

**Before class:** install Python 3.10+, clone this repository, run `python -m unittest discover -s tests` in `part2-agent-attacks/` (expect OK), and install pip-audit (Part 4, Step 0).

| Time | Activity |
|---|---|
| 0–5 | Check setup (`python -m agentlab list` in `part2-agent-attacks/`; open Break An in Colab) and optional 5-minute Wayground review from `part1-prompt-injection/` |
| 5–35 | **Part 2 lab, Part A**: run S1 together, then S2–S7 with flow cards |
| 35–70 | **Part 2 lab, Part B**: build the policy (C1 worked example, then C2–C6) until PASS |
| 70–95 | **Break An** levels 1–6 (Part 3): the same lesson against a real model |
| 95–105 | **Dependency audit** Steps 1–3 (Part 4), run locally |
| 105–110 | Collect the in-class work: flow cards (worksheet Part A–B), `evidence/check.txt`, the Break An notebook |

**After class (submit within the week):** Part 2 lab Part C (`evidence/agent-config.sarif`, worksheet Part C) and Part D (verification log), and Part 4 Step 4 (two CI screenshots: blocked and passing).

## How this maps to the original plan

The team plan (`../COMP5320_Chapter9_3Week_Plan.html`) split Tutorial 9 into Parts A–E. Delivered here:

- **B–C** (runner, exit codes, SARIF, custom rule): Part 2 lab, Part C (`agentlab scan`, `rules/agent-egress.yml` with Semgrep tests).
- **D** (CI security gate): Part 2 lab, `ci/agent-config-scan.yml`, and Part 4, Step 4.
- **E** (pip-audit): Part 4 lab.
- **A** (Bandit and Semgrep on vulnerable vs fixed code): planned only. Not delivered as a separate lab; the Semgrep exercise in Part 2 C4 covers the rule-writing half.

## For tutors

- Part 1: Vietnamese facilitation timetable, safe sandbox checklist, and fallback rules in [`part1-prompt-injection/INSTRUCTOR_GUIDE_VN.md`](part1-prompt-injection/INSTRUCTOR_GUIDE_VN.md); full 10-question Wayground key in `../lecture/part1_script.md`.
- Part 2: answer key, timing, ablation matrix and rubric in `part2-agent-attacks/TUTOR_GUIDE.md`. Remove `solution/` and `TUTOR_GUIDE.md` before giving the folder to students, or keep them on a separate branch.
- Part 3: tutor notes, answers and marking in [`part3-break-an/tutor/TUTOR_NOTES.md`](part3-break-an/tutor/TUTOR_NOTES.md). Hand out only `Break_An.ipynb`.

## Safety

Use synthetic classroom data only. Both `part1-prompt-injection/` and `part2-agent-attacks/` are fully simulated and use reserved `.example` domains and fake secrets. Break An simulates its file and message tools, but sends prompts to Colab's Gemini service. The dependency audit contacts PyPI and advisory services. Never point any exercise at real credentials or real production repositories.
