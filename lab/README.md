# Labs: Security of Agentic AI Coding Tools

Hands-on material for the four lecture parts. Each folder is self-contained and has its own tutorial.

| Folder | Lecture part | What students do | Time | Needs |
|---|---|---|---|---|
| [`part2-agent-attacks/`](part2-agent-attacks/README.md) | Parts 1–2 (prompt injection → confused deputy, authority spoofing, DNS exfiltration, rules-file backdoor, MCP poisoning and malicious updates, amplification) | Run 7 attacks against a simulated agent, trace each flow, write a policy that blocks all 7 without breaking 8 legitimate tasks, then scan agent config and MCP files with a CI gate (SARIF, exit codes) | 100 min (core 60) | Python 3.10+, offline. Semgrep and an AI coding agent are optional. |
| [`part3-break-an/`](part3-break-an/tutor/TUTOR_NOTES.md) | Part 3 (defensive architecture and secure prompting) | "Break An": six levels of attacking a Gemini-powered support agent in Google Colab. Each level adds one defence; level 6 (the trifecta rule) cannot be beaten. | 30 min | Google account (Colab's built-in Gemini) |
| [`part3-agent-village/`](part3-agent-village/README.md) | Part 3 live demo | Interactive animation: 5 attacks, then 7 defences switched on one at a time; Sandbox mode for free play | 5–10 min | A browser |
| [`part4-dependency-audit/`](part4-dependency-audit/README.md) | Part 4 (verification and governance, 4.7–4.8) | Audit agent-written requirements with pip-audit, fix them, and make GitHub Actions or GitLab CI block the merge | 15 min | Python 3.10+, network |

## Suggested 110-minute tutorial session

| Time | Activity |
|---|---|
| 0–5 | Setup: `python -m agentlab list` in `part2-agent-attacks/`; open the Break An Colab link |
| 5–35 | **Part 2 lab, Part A**: run S1 together, then S2–S7 with flow cards |
| 35–70 | **Part 2 lab, Part B**: build the policy (C1 worked example, then C2–C6) to PASS |
| 70–95 | **Break An** levels 1–6 (Part 3): the same lesson against a real model |
| 95–105 | **Dependency audit** steps 1–4 (Part 4) |
| 105–110 | Submission: worksheet, `evidence/check.txt`, SARIF, Break An notebook, CI screenshots, verification log |

If the session must stay shorter, Part C (static scanner) and Part D (real agent) of the Part 2 lab work as homework, and Agent Village can be shown during the lecture instead.

## For tutors

- Part 2: answer key, timing, ablation matrix and rubric in `part2-agent-attacks/TUTOR_GUIDE.md`. Remove `solution/` and `TUTOR_GUIDE.md` before giving the folder to students (or keep them on a separate branch).
- Part 3: hand out only `Break_An.ipynb`. `tutor/` holds answers, marking and the game source.
- Every lab uses fake secrets and reserved `.example` domains. Never point the exercises at real credentials or real repositories.
