# Chapter 9 Lab · Can An ship?

One lab, one notebook, one story that follows the four lecture parts. **An** is Acme's AI coding agent. Students watch An get fooled, trace exactly how, write the rules that hold even when An *is* fooled, test those rules against a real model, and finally decide whether An's next release can ship. Each section hands its evidence to the next; the last cell turns all of it into a **SHIP / HOLD** verdict.

```
lab/
├── Chapter9_Lab.ipynb     ← students: the only file they need (Colab or Jupyter, Python 3.10+)
└── mentor/                ← presenters and mentors: Agent Village demo, live-demo fixtures
```

## Session flows

| Lecture part | Lab slides | Notebook | What students do | Evidence carried forward | Time |
|---|---|---|---|---|---|
| – | 59–61 | **Setup** | open the notebook in Colab, save a copy, run Setup | lab unpacked | 5 min |
| Part 1 · Foundations (4–16) | 62–63 | **Section 1** · An reads Issue #247 | unsafe vs guarded toy agent, first flow card, scenario edits | the flow-card method | 15 min |
| Part 2 · Attacks (17–28) | 64–66 | **Section 2** · Seven ways to borrow An's authority | replay S1–S7 in the harness, read traces, flow cards | baseline 0/7 blocked, 8/8 jobs | 25 min |
| Part 3 · Defences (29–46) | 67–71 | **Section 3** · Change the office, not An | write six controls (C1–C6) until 7/7 · 8/8 · ≤3 prompts; two tempting shortcuts; **Break An** against Gemini | a passing policy; Break An Level 6 held | 50 min |
| Part 4 · Verification (47–58) | 72–73 | **Section 4** · Verify what An ships | scan the release config (the S4 and S6 files come back), fix it; run pip-audit; read the CI gates | scan exit 0, audit exit 0 | 15 min |
| – | 74 | **Sign-off** · Can An ship? | run the verdict cell, write the release note | SHIP or HOLD with reasons | 5 min |


## For students

1. Download `Chapter9_Lab.ipynb` (or use the Canvas link). In [Google Colab](https://colab.research.google.com) choose *File → Upload notebook*, then *File → Save a copy in Drive*. (Or open it in Jupyter with Python 3.10+.)
2. Run the **Setup** cell once, then work top to bottom. Cells marked **Your turn** are yours to edit; text cells with ✍️ hold your answers.
3. **Submit** the notebook with outputs and answers (*File → Download → .ipynb*). After class: two CI screenshots (Section 4.3) and the verification log with your AI coding agent (sign-off section).

Everything runs offline with fake secrets and reserved `.example` domains, except Break An (Section 3.4), which sends tickets to Colab's built-in Gemini, and the dependency audit (Section 4.2), which contacts PyPI. Outside Colab, Break An switches to a backup toy An; offline, the audit falls back to results recorded on 6 Dec 2026 and says so.
