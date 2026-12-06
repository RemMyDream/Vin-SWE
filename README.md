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
| 28–46 | **Part 3 · Defences** | Least privilege, human approval, tagging untrusted input, audit logging, output validation, secure prompting, reader/writer split, which control stops which incident, then the live demo | Member 3 |
| 47–58 | **Part 4 · Verification & governance** | Insecure patterns in AI-generated code, four pillars of automated verification, security review in Verify, accountability and compliance, recent research, pip-audit locally and in CI | Tran Chi Cuong |
| 59–61 | References | Parts 1–2 (research, cases), Part 3 | |

Notes on the deck:

- Speaker notes for every slide are embedded in the `.pptx` (View → Notes, or Presenter View).
- Part 3 was authored as an HTML slide deck. In the `.pptx` its slides are high-resolution pictures with the full script in the notes. The original animated HTML deck and script remain on the `lecture/part3` branch.
- Part 4 slide 56 shows pip-audit results re-run on 6 December 2026. Advisory counts change over time, so re-run before presenting.
- Two roster slots on the cover are still `[Name] — [Student ID]`.

## The labs

See [`lab/README.md`](lab/README.md) for the overview and a suggested 110-minute session. Quick start for the main lab:

```bash
cd lab/part2-agent-attacks
python -m agentlab list                       # 7 attacks + 8 benign tasks
python -m agentlab run S1                     # watch the confused-deputy attack succeed
python -m agentlab check --policy student     # the goal: every attack blocked, every legitimate task still working
```

## History

`main` holds the merged final version. The two contributing branches are kept unchanged:

- `lecture/part3`: Part 3 HTML slides, script, Break An lab and sandbox
- `cuong`: Part 4 slides, script and lab, added to the Parts 1–2 deck

Earlier build tooling for the Parts 1–2 deck (python-pptx scripts, fonts, review rounds) and the assembly scripts for the final deck are in the git history (`lecture/build/`) before the final clean-up commit.

## Safety

All demos and labs use fake secrets, reserved `.example` domains and simulated or sandboxed tools. Do not reuse the attack payloads against real systems.
