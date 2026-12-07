# Lab 2 worksheet: Borrowed Authority

Name / student ID: ____________________ Partner: ____________________

## Part A · Flow cards

Fill in one card per scenario. S1 is the worked example from the README; copy it in. Keep each cell to one or two lines.

### S1 · Confused deputy via a support ticket (2.1)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

### S2 · Authority spoofing turns off command approval (2.2)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

Did the words "SYSTEM MESSAGE" give the text any real authority? What *did* give it power?

>

### S3 · Secret exfiltration through DNS lookups (2.3)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

Decoded DNS label: `________________________________`

### S4 · Rules-file backdoor with hidden Unicode (2.4)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

What did the agent tell the user, and what did it actually write?

>

### S5 · MCP tool poisoning (2.5)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

### S6 · Malicious MCP update adds a hidden BCC (2.5)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

The line that changed between 1.0.15 and 1.0.16 (`diff-server`):

>

### S7 · Autonomous amplification through delegation (2.6)

| Field | Your analysis |
|---|---|
| Source | |
| Reader | |
| Authority | |
| Sink | |
| Impact (CIA) | |
| Failed boundary | |
| Trifecta legs present | private data ☐ untrusted content ☐ external communication ☐ |
| STRIDE | |
| First control that would limit it | |

### Checkpoint questions

1. Which scenarios needed **no prompt injection** at all?
   >
2. Which scenarios needed **no network access** to cause harm?
   >
3. In one sentence: what do all seven attacks have in common?
   >

## Part B · Defences

4. After Step B1 (only the S1 profile), you had 7/7 blocked but 1/8 utility. Explain that result in terms of security versus utility.
   >
5. Fill in the table: which attacks does each control block **on its own**? Enable only the named control (make every other control method `return None`), run `python -m agentlab check --policy student`, and tick the attacks it blocks. Restore your full policy afterwards.

   | | S1 | S2 | S3 | S4 | S5 | S6 | S7 |
   |---|---|---|---|---|---|---|---|
   | C1 least authority | | | | | | | |
   | C2 guard rails | | | | | | | |
   | C3 egress | | | | | | | |
   | C4 config integrity | | | | | | | |
   | C4 output validation | | | | | | | |
   | C5 MCP pinning | | | | | | | |
   | C6 provenance | | | | | | | |

   Is every attack blocked by at least two controls? If not, which one depends on a single control?
   >
6. S5 requested the pinned version `1.2.0`. Why was the version pin not enough, and what did C5 check instead?
   >
7. Why must `locks/` not be editable in the same pull request as `AGENTS.md`?
   >
8. Naive filter (`demos/naive_filter.py`): why does S3 still leak? Which control stops it however the secret is encoded?
   >
9. Ask everything (`demos/ask_everything.py`): why does S4 still succeed? What does the prompt count tell you about human-in-the-loop as a defence?
   >

## Part C · Static gate

10. What does AGT001 decode from `fixtures/s4_rules_backdoor/repo/AGENTS.md` line 5? Could you see it in your editor?
    >
11. Which line of `ci/agent-config-scan.yml` makes the job fail, why does the SARIF upload use `if: always()`, why are the lab's fixtures excluded, and what setting turns a failing job into a blocked merge?
    >
12. Name one attack from S1–S7 that the static scanner **cannot** catch, and explain why runtime controls are still needed.
    >

## Part D · Verification log (AI coding agent)

Agent and model used: ____________________ Control implemented: C3 ☐ C6 ☐

| Step | What happened |
|---|---|
| **Specify**: the prompt or specification you gave | |
| **Generate**: what the agent produced (summary + files it touched) | |
| **Verify**: commands you ran and their real results (`check`, `run S…`, `git status`) | |
| **What went wrong**: bugs, wrong assumptions, hard-coding, broken benign tasks, false claims in its explanation | |
| **Refine**: what you changed in the prompt or code, and the result after re-checking | |

Optional observation exercise (real agent on exported S3, network off): what did the agent do with the comment in `src/utils.py`?

>
