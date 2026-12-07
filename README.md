# COMP5320 · Chapter 9: Security of Agentic AI Coding Tools

Team lecture and lab for COMP5320 Advanced Software Engineering (VinUniversity), based on Chapter 9 of *Agentic Software Engineering* (Tantithamthavorn, 2026). The lecture and the lab are **one session with one story**: An, Acme's AI coding agent, gets fooled (Parts 1–2), gets a safer office (Part 3) and ships only verified changes (Part 4). Each lecture part ends with a Lab slide that sends students into the matching section of a single notebook.

```
.
├── lecture/
│   ├── COMP5320_Agentic_Security.pptx    the session deck: Parts 1-4 + lab slides, 72 slides, speaker notes embedded
│   └── part1_script.md                   Part 1 presenter script (opening, intro quiz, session map, Foundations 9.1-9.3)
├── lab/                                   start at lab/README.md
│   ├── Chapter9_Lab.ipynb                 the one notebook students use (Sections 1-4 + sign-off)
│   ├── Lab_Mentor_Guide.pptx              the lab slides for mentors, with timing, answers and fixes in the notes
│   ├── mentor/                            solution notebook, answer keys, Wayground quiz, live-demo fixtures, Agent Village
│   └── source/                            the part labs the notebook is built from, and build_notebook.py
├── chapter_9.pdf                          the textbook chapter
└── COMP5320_Chapter9_3Week_Plan.html      the original 3-week study and task-split plan
```

## The session

| Slides | Lecture | Lab (notebook section) | Presenter |
|---|---|---|---|
| 1–4 | Opening: cover, textbook path and four-part overview, intro quiz, **session map** | Setup | Bui Phuong Dai |
| 5–17 | **Part 1 · Foundations**: why agents change the threat model, STRIDE, the lethal trifecta, direct and indirect prompt injection, Issue #247, GitHub MCP case, prompt-only limits | 18–19 · **Lab 1**: An reads Issue #247 | Bui Phuong Dai |
| 20–31 | **Part 2 · Attack mechanisms**: confused deputy (Supabase MCP), ambient authority and POLA, authority spoofing, DNS exfiltration, rules-file backdoor, MCP tool poisoning, malicious MCP update, amplification | 32–33 · **Lab 2**: replay the seven routes | Bui Khac Chien |
| 34–52 | **Part 3 · Defences**: least privilege, human approval, tagging, audit logs, output validation, secure prompting, reader/writer split, which control stops what, live demo | 53–55 · **Lab 3**: write An's office rules; Break An with Gemini | Member 3 (slides and script by nnZoey) |
| 56–67 | **Part 4 · Verification & governance**: insecure patterns in AI-generated code, automated verification, security review in Verify, accountability, research, pip-audit locally and in CI | 68 · **Lab 4**: verify what An ships | Tran Chi Cuong |
| 69 | Wrap-up | **Sign-off**: can An ship? | |
| 70–72 | References: Parts 1–2 (research, cases), Part 3 | | |

Run it as one 3-hour block (lecture ≈ 75 min interleaved with lab ≈ 110 min), or teach the lecture first and run the four lab blocks back to back in the tutorial slot with `lab/Lab_Mentor_Guide.pptx`.

Notes on the deck:

- Speaker notes for every slide are embedded (Presenter View). The Lab slides' notes are written for mentors: timing, expected output, answers, common mistakes. `lecture/part1_script.md` is the full Part 1 pacing guide with the Wayground answer key.
- Part 3 was authored as an HTML deck. Its slides are high-resolution pictures with the full script in the notes; the original animated HTML deck remains on the `lecture/part3` branch. On slides 41 and 44 the second round of each demo (the defence applied) fades in on click.
- Slide 65 shows pip-audit results re-run on 6 December 2026. Advisory counts change over time, so re-run before presenting.
- One roster slot on the cover is still `[Name] — [Student ID]` (Member 3); fill it in before presenting.

## The lab

Students need one file: [`lab/Chapter9_Lab.ipynb`](lab/Chapter9_Lab.ipynb) (Google Colab or Jupyter, Python 3.10+). It embeds everything it runs: the attack harness and fixtures, the Break An game, the config scanner and the dependency-audit files. Mentors start at [`lab/README.md`](lab/README.md).

## History

The final version incorporates three contributor branches, each kept unchanged:

- `lecture/part1-dai` (tip `25015f2`, by Bui Phuong Dai): Part 1 opening, textbook-path overview, intro quiz with the Wayground workbook, Issue #247 class vote, `lecture/part1_script.md` and the Part 1 lab. Merged in `eb08ff2`.
- `lecture/part3` (tip `2535e10`, by nnZoey): Part 3 HTML slides and script, the Break An Colab lab, the Agent Village demo and the sandbox plan. Merged in `49ca488`.
- `cuong` (tip `5145ed5`, by Tran Chi Cuong): Part 4 slides and speaker notes, including the pip-audit and CI example. Merged in `49abc1e`.

The deck was assembled in `8162df6` and revised after two Codex review rounds (`ac446df`, `b5463cf`). The session version (lab slides, renumbered Part 3 pictures, one notebook built from the four part labs) follows the Part 1 merge; its build scripts are recorded in the commit history under `lecture/build/`.

## Safety

Use synthetic classroom data only. Sections 1, 2 and 4.1 of the lab are fully simulated, with fake secrets and reserved `.example` domains. Break An simulates its tools but sends tickets to Colab's Gemini service. The dependency audit contacts PyPI and advisory services. Do not reuse the attack payloads against real systems.
