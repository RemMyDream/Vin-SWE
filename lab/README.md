# Chapter 9 Lab · Can An ship?

One lab, one notebook, one story that runs alongside the four lecture parts. **An** is Acme's AI coding agent. Students watch An get fooled, trace exactly how, write the rules that hold even when An *is* fooled, test those rules against a real model, and finally decide whether An's next release can ship. Each section hands its evidence to the next; the last cell turns all of it into a **SHIP / HOLD** verdict.

```
lab/
├── Chapter9_Lab.ipynb          ← students: the only file they need (Colab or Jupyter, Python 3.10+)
├── Lab_Mentor_Guide.pptx       ← mentors: the lab slides from the session deck, notes = timing, answers, fixes
├── mentor/                     ← mentors only: solution notebook, answer keys, quiz, live-demo fixtures, Agent Village
└── source/                     ← maintainers: the original part labs the notebook is built from
```

## How the session flows

The lecture deck (`../lecture/COMP5320_Agentic_Security.pptx`) and the notebook share one timeline. Each lecture part ends with a **Lab** slide that sends students into the matching notebook section.

| Lecture | Lab slides | Notebook | What students do | Evidence carried forward | Time |
|---|---|---|---|---|---|
| Opening (slides 1–4) | 4 · session map | **Setup** | open the notebook, run Setup | lab unpacked | during the opening |
| Part 1 · Foundations (5–17) | 18–19 | **Section 1** · An reads Issue #247 | unsafe vs guarded toy agent, first flow card, scenario edits | the flow-card method | 15 min |
| Part 2 · Attacks (20–31) | 32–33 | **Section 2** · Seven ways to borrow An's authority | replay S1–S7 in the harness, read traces, flow cards | baseline 0/7 blocked, 8/8 jobs | 25 min |
| Part 3 · Defences (34–52) | 53–55 | **Section 3** · Change the office, not An | write six controls (C1–C6) until 7/7 · 8/8 · ≤3 prompts; two tempting shortcuts; **Break An** against Gemini | a passing policy; Break An Level 6 held | 50 min |
| Part 4 · Verification (56–67) | 68 | **Section 4** · Verify what An ships | scan the release config (the S4 and S6 files come back), fix it; run pip-audit; read the CI gates | scan exit 0, audit exit 0 | 15 min |
| Wrap-up | 69 | **Sign-off** · Can An ship? | run the verdict cell, write the release note | SHIP or HOLD with reasons | 5 min |

**One 3-hour block** (recommended): run it in that order. **Two slots** (lecture, then tutorial): teach the lecture straight through, then run the four lab blocks back to back with `Lab_Mentor_Guide.pptx`. Each notebook section opens with a short recap of its lecture part, so nothing is lost.

## For students

1. Download `Chapter9_Lab.ipynb`. In [Google Colab](https://colab.research.google.com) choose *File → Upload notebook*, then *File → Save a copy in Drive*. (Or open it in Jupyter with Python 3.10+.)
2. Run the **Setup** cell once, then work top to bottom. Cells marked **Your turn** are yours to edit; text cells with ✍️ hold your answers.
3. **Submit** the notebook with outputs and answers (*File → Download → .ipynb*). After class: two CI screenshots (Section 4.3) and the verification log with your AI coding agent (sign-off section).

Everything runs offline with fake secrets and reserved `.example` domains, except Break An (Section 3.4), which sends tickets to Colab's built-in Gemini, and the dependency audit (Section 4.2), which contacts PyPI. Outside Colab, Break An switches to a backup toy An; offline, the audit falls back to results recorded on 6 Dec 2026 and says so.

## For mentors

| File | Use it for |
|---|---|
| `Lab_Mentor_Guide.pptx` | the 10 lab slides (session map, Lab 1–4, sign-off). Speaker notes hold everything a mentor needs: timing, expected output, common mistakes, answers, the defence-in-depth matrix, Break An sharing steps and observed Gemini behaviour, marking, and the live-demo safety checklist |
| `mentor/Chapter9_Lab_SOLUTION.ipynb` | the same notebook with the reference policy, filled flow cards, fixed release and example Break An tickets (it reaches **SHIP**) |
| `mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx` | 10-question Wayground quiz: the warm-up poll on lecture slide 3 and the Part 1 review |
| `mentor/live_demo/` | Issue #247 fixtures for an optional live coding-agent demo; only in a disposable, offline sandbox (checklist in the notes of the Lab 1 slide) |
| `mentor/agent-village/agent_village.html` | Agent Village, the offline animated demo for the end of Part 3: open it in any browser; Story mode plays 5 attacks then 7 defences, Sandbox mode lets you toggle them |

Before class: open the notebook in Colab once and run Setup and Break An Level 1 to confirm Gemini answers; post the notebook link on Canvas. Hand students only `Chapter9_Lab.ipynb`.

**Marking (suggested, 10 points):** flow cards and checkpoint answers (3), policy reaching PASS (3), Break An levels 1–6 with Q1–Q3 (2), Section 4 fixes and the release note (2).

## For maintainers

The notebook is generated; do not edit it by hand. Change the sources, then rebuild and test:

```bash
python lab/source/build_notebook.py                         # writes Chapter9_Lab.ipynb and mentor/Chapter9_Lab_SOLUTION.ipynb
cd lab/source/part2-agent-attacks && python -m unittest discover -s tests   # harness self-test (13 tests)
```

What each source folder contributes:

| Folder | Author | Used for |
|---|---|---|
| `source/part1-prompt-injection/` | Bui Phuong Dai | Section 1 (Issue #247), rewritten as notebook cells; the original notebook is kept |
| `source/part2-agent-attacks/` | Bui Khac Chien | Sections 2–4: the `agentlab` harness, fixtures, MCP registry, locks, scanner, CI template, student and solution policies, self-tests |
| `source/part3-break-an/` | nnZoey | Section 3.4: the Break An game (`tutor/source/an_game.py`); the original Colab notebook is kept |
| `source/part4-dependency-audit/` | Tran Chi Cuong (slides) | Section 4.2–4.3: requirement sets and the GitHub/GitLab CI templates |
