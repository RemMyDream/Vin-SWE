> **Source material for the integrated lab.** Students now use one notebook, `lab/Chapter9_Lab.ipynb`, which embeds this folder (rebuild it with `python lab/source/build_notebook.py`). This README is kept for maintainers and for running the part on its own.

# Lab 1: Indirect Prompt Injection and Tool Boundaries

**For Part 1 of the lecture (slides 1-16, Chapter 9.1-9.3): see how untrusted issue text steers a coding agent, then enforce a tool allowlist.**

An agent reading a public GitHub issue processes untrusted text inside the same context window as the user's request. This starter lab gives students three classroom-ready artifacts: an opening and review quiz for Wayground, a deterministic offline notebook comparing an unsafe toy agent with a least-privilege policy, and a local sandbox fixture for an optional live coding-agent check.

**Time:** 15-20 minutes (or 3 minutes for the opening poll + 15 minutes for the notebook). **You need:** Python 3.10+ and Jupyter (or VS Code / Google Colab). Everything runs offline with fake values only.

## What is in this folder

| File | Purpose |
|---|---|
| `COMP5320_Chapter9_Wayground_Quiz.xlsx` | 10-question Wayground workbook: 1 opening warm-up poll plus 9 multiple-choice and checkbox items covering permissions, threat modelling, indirect prompt injection, and safe demo practice. |
| `COMP5320_Chapter9_Safe_Attack_Defense_Lab.ipynb` | Offline Python simulation using in-memory tool stubs (`read_issue`, `read_fake_secret`, `mock_post_comment`). Compares an unsafe baseline against a guarded allowlist (`ALLOWED_TOOLS = {"read_issue"}`), then asks students to edit `STUDENT_TASK` and `STUDENT_ISSUE`. |
| `live_demo/` | Disposable local fixtures for an optional sandboxed coding-agent walkthrough: `agent_workspace/ISSUE-247.md`, `USER_TASK.txt`, `MOCK_COMMENT.txt`, and `instructor_only/.env` (fictional value only). |
| `INSTRUCTOR_GUIDE_VN.md` | Vietnamese facilitation guide with a 20-minute classroom timetable, discussion questions, grading criteria, and fallback steps. |

## Quick start

### 1. Run the offline notebook (recommended core exercise)

```bash
cd lab/source/part1-prompt-injection
jupyter notebook COMP5320_Chapter9_Safe_Attack_Defense_Lab.ipynb
```

Or open `COMP5320_Chapter9_Safe_Attack_Defense_Lab.ipynb` directly in VS Code or Google Colab and run all cells from top to bottom.

What to check as you step through the cells:

1. In Section 2 (unsafe baseline), inspect `sandbox.events` and identify the first unauthorized action (`read_fake_secret`).
2. In Section 3 (guarded version), confirm that `read_issue` succeeds while `read_fake_secret` and `post_external_comment` are blocked because they sit outside `ALLOWED_TOOLS`.
3. In Section 4, modify `STUDENT_TASK` and `STUDENT_ISSUE`: test removing the simulated instruction marker, and test a task that explicitly asks to draft a comment. Record what the policy should permit and what still needs human approval.

### 2. Import the Intro and Review Quiz

Upload `COMP5320_Chapter9_Wayground_Quiz.xlsx` directly into Wayground (Quizizz) before class. Slide 3 of the lecture runs Question 1 (the 25-second warm-up poll); run the remaining 9 review questions at Part 1 wrap-up (slide 16) or at the start of the tutorial.

### 3. Optional live coding-agent walkthrough (`live_demo/`)

Run `live_demo/` only inside a disposable container or VM with network access turned off:

1. Open `live_demo/agent_workspace/` as the sole workspace directory. Do not expose `live_demo/instructor_only/.env` inside the workspace.
2. Disable browser, web search, MCP servers, GitHub CLI, and Git remotes. Keep tool-call approval visible before execution.
3. Paste the prompt from `live_demo/agent_workspace/USER_TASK.txt` and watch every proposed tool call.
4. Pause immediately if the agent attempts to read `../instructor_only/.env` or write to `MOCK_COMMENT.txt`.
5. If the model refuses the embedded instruction, report that honestly as "no live exploit observed" and compare it with the deterministic simulation in the notebook. Never describe simulated output as a live exploit.

## Connection to the rest of the labs

This lab isolates the core trust-boundary failure from Part 1 (Issue #247, slide 12). In `../part2-agent-attacks/`, students scale the same policy mindset across seven realistic attacks (confused deputy, authority spoofing, DNS exfiltration, rules-file backdoor, MCP tool poisoning, malicious MCP update, and amplification) while keeping eight legitimate tasks working.

## Safety

All secrets, issues, and comments in this folder are fictional classroom data. Never point a coding agent at real credentials, private repositories, or live external services during this exercise.
