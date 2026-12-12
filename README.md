# COMP5320 · Chapter 9: Security of Agentic AI Coding Tools

Team lecture and lab for COMP5320 Advanced Software Engineering (VinUniversity), based on Chapter 9 of *Agentic Software Engineering* (Tantithamthavorn, 2026). One deck tells one story: An, Acme's AI coding agent, gets fooled (Parts 1–2), gets a safer office (Part 3) and ships only verified changes (Part 4). After the lecture, the lab lets students do all of it themselves in a single notebook.

```
.
├── lecture/
│   └── COMP5320_Agentic_Security.pptx    the one deck: lecture (1-58), then lab (59-74), references (75-77); script in the notes
├── lab/                                   start at lab/README.md
│   ├── Chapter9_Lab.ipynb                 the one notebook students use (Setup, Sections 1-4, sign-off)
│   └── mentor/                            Wayground quiz, Agent Village demo, live-demo fixtures
├── solution/                              mentors only: solution notebook, reference policy, answer key
└── chapter_9.pdf                          the textbook chapter
```

## The deck

| Slides | Content | Presenter |
|---|---|---|
| 1–3 | Opening: cover, textbook path and four-part overview, intro quiz | Bui Phuong Dai |
| 4–16 | **Part 1 · Foundations**: why agents change the threat model, STRIDE, the lethal trifecta, direct and indirect prompt injection, Issue #247, GitHub MCP case, prompt-only limits | Bui Phuong Dai |
| 17–28 | **Part 2 · Attack mechanisms**: confused deputy (Supabase MCP), ambient authority and POLA, authority spoofing, DNS exfiltration, rules-file backdoor, MCP tool poisoning, malicious MCP update, amplification | Bui Khac Chien |
| 29–46 | **Part 3 · Defences**: least privilege, human approval, tagging, audit logs, output validation, secure prompting, reader/writer split, which control stops what; then the Agent Village live demo | Nguyen Ngoc Bao Tram |
| 47–58 | **Part 4 · Verification & governance**: insecure patterns in AI-generated code, automated verification, security review in Verify, accountability, research, pip-audit locally and in CI | Tran Chi Cuong |
| 59–74 | **Lab**: roadmap, setup, then Labs 1–4 and the sign-off, each as step-by-step instructions with the output students should see | lab mentors |
| 75–77 | References: Parts 1–2 (research, cases), Part 3 | |

Teach the lecture (about 75 min), then run the lab (about 110 min): in one 3-hour block, or the lab in the tutorial slot.

Notes on the deck:

- Every slide's speaker notes start with **SCRIPT · presenter · time**, followed by a short script to read in Presenter View. Lab answers are not in the notes; they are in [`solution/README.md`](solution/README.md).
- All text is set in **Montserrat**; code stays in Consolas so it lines up. Both fonts are embedded, so the deck renders the same on other machines. Install [Montserrat](https://fonts.google.com/specimen/Montserrat) before editing text.
- Slide numbers are fields, so they update when slides move.
- Slide 56 shows pip-audit results re-run on 6 December 2026. Advisory counts change over time, so re-run before presenting.

## The lab

Students need one file: [`lab/Chapter9_Lab.ipynb`](lab/Chapter9_Lab.ipynb) (Google Colab or Jupyter, Python 3.10+). It embeds everything it runs: the attack harness and fixtures, the Break An game, the config scanner and the dependency-audit files. Mentors start at [`lab/README.md`](lab/README.md); the solutions are in [`solution/`](solution/README.md).

## History

The deck incorporates three contributor branches, each kept unchanged:

- `lecture/part1-dai` (tip `25015f2`, by Bui Phuong Dai): Part 1 opening, textbook-path overview, intro quiz with the Wayground workbook, Issue #247 class vote, the Part 1 presenter script and the Part 1 lab. Merged in `eb08ff2`.
- `lecture/part3` (tip `2535e10`, by Nguyen Ngoc Bao Tram): Part 3 slides and script, the Break An Colab lab, the Agent Village demo and the sandbox plan. Merged in `49ca488`; Part 3 rebuilt as native slides in `05a00cb`.
- `cuong` (tip `5145ed5`, by Tran Chi Cuong): Part 4 slides and speaker notes, including the pip-audit and CI example. Merged in `49abc1e`.

The deck was assembled in `8162df6` and revised after two Codex review rounds (`ac446df`, `b5463cf`). The current version merges the separate lab mentor deck into the session deck after the lecture, rewrites the lab slides as step-by-step instructions, sets all text in Montserrat, puts a presentation script in every slide's notes and moves the solutions to `solution/`. The notebook build scripts, the original part labs (`lab/source/`) and the 3-week planning page were removed from `main`; they remain in the history (for example at `05a00cb`) and on the contributor branches.

## Safety

Use synthetic classroom data only. Sections 1, 2 and 4.1 of the lab are fully simulated, with fake secrets and reserved `.example` domains. Break An simulates its tools but sends tickets to Colab's Gemini service. The dependency audit contacts PyPI and advisory services. Do not reuse the attack payloads against real systems.
