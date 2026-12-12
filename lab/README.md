# Chapter 9 Lab · Can An ship?

One lab, one notebook, one story that follows the four lecture parts. **An** is Acme's AI coding agent. Students watch An get fooled, trace exactly how, write the rules that hold even when An *is* fooled, test those rules against a real model, and finally decide whether An's next release can ship. Each section hands its evidence to the next; the last cell turns all of it into a **SHIP / HOLD** verdict.

```
lab/
├── Chapter9_Lab.ipynb     ← students: the only file they need (Colab or Jupyter, Python 3.10+)
└── mentor/                ← presenters and mentors: Wayground quiz, Agent Village demo, live-demo fixtures
```

Solutions and the mentor answer key are in [`../solution/`](../solution/README.md), kept apart from the student files.

## How the session flows

The deck (`../lecture/COMP5320_Agentic_Security.pptx`) holds the lecture first (slides 1–58) and then the lab (slides 59–74). Each lab slide lists the steps for one notebook section and the output students should see; its speaker notes hold the script to read.

| Lecture part | Lab slides | Notebook | What students do | Evidence carried forward | Time |
|---|---|---|---|---|---|
| – | 59–61 | **Setup** | open the notebook in Colab, save a copy, run Setup | lab unpacked | 5 min |
| Part 1 · Foundations (4–16) | 62–63 | **Section 1** · An reads Issue #247 | unsafe vs guarded toy agent, first flow card, scenario edits | the flow-card method | 15 min |
| Part 2 · Attacks (17–28) | 64–66 | **Section 2** · Seven ways to borrow An's authority | replay S1–S7 in the harness, read traces, flow cards | baseline 0/7 blocked, 8/8 jobs | 25 min |
| Part 3 · Defences (29–46) | 67–71 | **Section 3** · Change the office, not An | write six controls (C1–C6) until 7/7 · 8/8 · ≤3 prompts; two tempting shortcuts; **Break An** against Gemini | a passing policy; Break An Level 6 held | 50 min |
| Part 4 · Verification (47–58) | 72–73 | **Section 4** · Verify what An ships | scan the release config (the S4 and S6 files come back), fix it; run pip-audit; read the CI gates | scan exit 0, audit exit 0 | 15 min |
| – | 74 | **Sign-off** · Can An ship? | run the verdict cell, write the release note | SHIP or HOLD with reasons | 5 min |

Teach the lecture, then run the lab in order (about 110 min), either in one 3-hour block or in the tutorial slot. Each notebook section opens with a short recap of its lecture part.

## For students

1. Download `Chapter9_Lab.ipynb` (or use the Canvas link). In [Google Colab](https://colab.research.google.com) choose *File → Upload notebook*, then *File → Save a copy in Drive*. (Or open it in Jupyter with Python 3.10+.)
2. Run the **Setup** cell once, then work top to bottom. Cells marked **Your turn** are yours to edit; text cells with ✍️ hold your answers.
3. **Submit** the notebook with outputs and answers (*File → Download → .ipynb*). After class: two CI screenshots (Section 4.3) and the verification log with your AI coding agent (sign-off section).

Everything runs offline with fake secrets and reserved `.example` domains, except Break An (Section 3.4), which sends tickets to Colab's built-in Gemini, and the dependency audit (Section 4.2), which contacts PyPI. Outside Colab, Break An switches to a backup toy An; offline, the audit falls back to results recorded on 6 Dec 2026 and says so.

## For mentors

| File | Use it for |
|---|---|
| `../lecture/COMP5320_Agentic_Security.pptx`, slides 59–74 | the lab slides: steps and expected output for students, the script in the notes |
| `../solution/` | the solution notebook, the reference policy, and the answer key with timing, common mistakes, Break An hints and marking |
| `mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx` | 10-question Wayground quiz: the warm-up poll on lecture slide 3 and the Part 1 review |
| `mentor/live_demo/` | Issue #247 fixtures for an optional live coding-agent demo, only in a disposable, offline sandbox (checklist in `../solution/README.md`) |
| `mentor/agent-village/agent_village.html` | Agent Village, the offline animated demo after Part 3 (slide 46): open it in any browser; Story mode plays 5 attacks then 7 defences, Sandbox mode lets you toggle them |

Before class, follow the checklist at the top of `../solution/README.md` (share the Colab link, check that Gemini answers). Hand students only `Chapter9_Lab.ipynb`.

## Changing the notebook

The notebook is self-contained: its Setup cell carries the attack harness, fixtures, MCP registry, locks, scanner and CI templates as one embedded archive and unpacks them into `./chapter9_lab`. Edit the notebook directly and keep `../solution/Chapter9_Lab_SOLUTION.ipynb` in step. The original part labs are on the contributor branches and in the history before the merged deck.
