# COMP5320 · Chapter 9: Security of Agentic AI Coding Tools

Team lecture and tutorial lab for COMP5320 Advanced Software Engineering (VinUniversity), based on Chapter 9 of *Agentic Software Engineering* (Tantithamthavorn, 2026).

```
.
├── lecture/
│   └── COMP5320_Agentic_Security.pptx    the final deck: Parts 1-4, 61 slides, speaker notes embedded
├── lab/                                   hands-on tutorials (start at lab/README.md)
│   ├── part2-agent-attacks/               Parts 1-2: attack an agent, then build the policy that stops it
│   ├── part3-break-an/                    Part 3: "Break An", a Colab game against a Gemini agent
│   ├── part3-agent-village/               Part 3: interactive attack/defence demo (offline HTML)
│   └── part4-dependency-audit/            Part 4: pip-audit locally and as a CI gate
├── chapter_9.pdf                          the textbook chapter
└── COMP5320_Chapter9_3Week_Plan.html      the original 3-week study and task-split plan
```

## The lecture

One thread runs through all four parts: an agent reads attacker-controlled text and holds real authority. Parts 1–2 show how that authority gets borrowed, Part 3 limits what a fooled agent can do, and Part 4 verifies what agents ship.

| Slides | Part | Content | Presenter |
|---|---|---|---|
| 1–2 | Opening | Cover, overview of the four parts | |
| 3–15 | **Part 1 · Foundations** | Why agents change the threat model, threat modelling and STRIDE, the lethal trifecta, direct and indirect prompt injection, GitHub MCP case | Bui Khac Chien |
| 16–27 | **Part 2 · Attack mechanisms** | Confused deputy (Supabase MCP case), ambient authority and POLA, five attack vectors traced as attack maps: authority spoofing, DNS exfiltration, rules-file backdoor, MCP tool poisoning, malicious MCP update, autonomous amplification | Bui Khac Chien |
| 28–46 | **Part 3 · Defences** | Least privilege, human approval, tagging untrusted input, audit logging, output validation, secure prompting, reader/writer split, which control stops which incident, then the live demo | Member 3 (slides and script by nnZoey) |
| 47–58 | **Part 4 · Verification & governance** | Insecure patterns in AI-generated code, four pillars of automated verification, security review in Verify, accountability and compliance, recent research, pip-audit locally and in CI | Tran Chi Cuong |
| 59–61 | References | Parts 1–2 (research, cases), Part 3 | |

Notes on the deck:

- Speaker notes for every slide are embedded in the `.pptx` (View → Notes, or Presenter View).
- Part 3 was authored as an HTML slide deck. In the `.pptx` its slides are high-resolution pictures with the full script in the notes. The original animated HTML deck and script remain on the `lecture/part3` branch. On slides 35 and 38 the second round of each demo (the defence applied) fades in on click.
- Part 4 slide 56 shows pip-audit results re-run on 6 December 2026. Advisory counts change over time, so re-run before presenting.
- Two roster slots on the cover are still `[Name] — [Student ID]`; fill them in before presenting.

## The labs

See [`lab/README.md`](lab/README.md) for the overview and a suggested 110-minute session. Quick start for the main lab:

```bash
cd lab/part2-agent-attacks
python -m agentlab list                       # 7 attacks + 8 benign tasks
python -m agentlab run S1                     # watch the confused-deputy attack succeed
python -m agentlab check --policy student     # the goal: every attack blocked, every legitimate task still working
```

## History

The final version incorporates both contributor branches; it was prepared on the `final` branch. The contributor branches are kept unchanged:

- `lecture/part3` (tip `2535e10`, by nnZoey): Part 3 HTML slides and script, the Break An Colab lab, the Agent Village demo and the sandbox plan. Merged in `49ca488`.
- `cuong` (tip `5145ed5`, by Tran Chi Cuong): Part 4 slides and speaker notes added to the Parts 1–2 deck, including the pip-audit and CI example on slides 37–39 of his deck. Merged in `49abc1e`. The runnable `lab/part4-dependency-audit/` was built from those slides during the merge.

The deck was assembled in `8162df6` and revised after the two Codex review rounds in `ac446df` and `b5463cf`; the assembly scripts are in those commits under `lecture/build/final_assembly/` (the latest in `b5463cf`). Earlier build tooling for the Parts 1–2 deck (python-pptx scripts, fonts, review rounds) is in the history before the clean-up commit `a6c7186`.

## Safety

Use synthetic classroom data only. The Part 2 lab is fully simulated, with fake secrets and reserved `.example` domains. Break An simulates its tools but sends prompts to Colab's Gemini service. The dependency audit contacts PyPI and advisory services. Do not reuse the attack payloads against real systems.
