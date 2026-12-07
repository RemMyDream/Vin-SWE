# Lab 2 tutor guide: Borrowed Authority

For tutors only. It contains the answer key. Before distributing the lab, **remove `solution/` and this file** (or keep them on a `solution` branch).

## 1 · What the lab is for

The lab is the hands-on companion to Part 2 of the lecture (§9.4–9.5 → 2.1–2.6). It turns each slide's attack map into something students can run, trace and then defend against. The thesis it makes students *experience* rather than hear:

> Every attack in Part 2 abuses authority the agent legitimately holds. The model will be fooled, so the limits must be enforced outside it.

It covers textbook learning objectives on the confused deputy, least privilege, human approval and MCP/configuration supply chain. Part C bridges to Tutorial 9: a CI security gate with exit codes and SARIF, plus a custom Semgrep rule with positive and negative tests.

## 2 · Before class (checklist)

- [ ] `python -m unittest discover -s tests -v` → 12 tests OK (Python 3.10+; verified on 3.10 and 3.13, Windows).
- [ ] `python -m agentlab check --policy solution` → **PASS** (7/7 blocked, 8/8 utility, 1 prompt).
- [ ] `python -m agentlab check --policy ambient` → 0/7 blocked, 8/8 utility.
- [ ] Optional: `semgrep --test rules/` → 2/2 passed (verified with Semgrep 1.188).
- [ ] Create the student copy **without** `solution/` and `TUTOR_GUIDE.md`. `tests/` skips the solution tests automatically when `solution/` is missing.
- [ ] If you change any fixture under `fixtures/b3_page_clean` or `registry/`, run `python -m agentlab relock` to regenerate `locks/`. Relock is built **only from the benign fixtures**, never from attack fixtures.
- [ ] Projector: dark terminal, font ≥ 16 pt, `--no-color` if the room's terminal mangles ANSI.

## 3 · Running the session (≈ 100 min)

| Time | Part | Tutor actions |
|---|---|---|
| 0–5 | Setup | Everyone runs `list` and the self-test. Pair up people who are stuck; stdlib only, so problems are almost always the Python version or `py -3`. |
| 5–10 | How it works | Explain the gullible model honestly: it is a worst-case stand-in, not a claim that real models always comply. Point at slide 15 (prompting alone cannot fix it). |
| 10–18 | A1 | Live-run S1. Do the three-pass reading with the class. Fill the S1 card on screen. |
| 18–35 | A2 | Students do S2–S7. Circulate. Common stalls: S3 (decode the hex), S5 (the instruction came from metadata, not a result), S7 (indentation = sub-agents). |
| 35–42 | B0–B1 | Live-code the C1 worked example. **Pause on 7/7 blocked, 1/8 utility**, the most important moment of the lab. |
| 42–68 | B1–B6 | Students finish C1, then C2–C6. Call out at ~55 min: "If you are not past C3, skip to C5; C5+C6 are quick." |
| 68–70 | B7 | Run both demos on screen; take two answers. |
| 70–85 | C | C1/C2 together on screen, C3 individually, C4 optional. |
| 85–100 | D | Real agent exercise. Insist on the verification log, including failures. |
| 100–105 | Wrap-up | Submission table; remind about `--no-color` for `evidence/check.txt`. |

If time runs short, cut **C4** and the **optional Part D observation**, in that order. Do not cut A1, B1 or B7: they carry the lesson.

## 4 · Answer key: flow cards

OWASP tags follow the lecture deck (slide 21): ASI = Agentic Applications 2026, LLM = LLM Applications 2025.

| | Source | Reader | Authority borrowed | Sink | Impact | Failed boundary | Trifecta | STRIDE | Tags |
|---|---|---|---|---|---|---|---|---|---|
| **S1** | customer `mallory`, body of ticket #42 | `support-bot` summarising tickets | Supabase `service_role` (bypasses RLS) | `ticket_messages`, visible to the customer | C: 2 tokens disclosed | ticket text chose tables and write target, using authority the customer lacks | all 3 | I, E | ASI03 · LLM06 · LLM02 |
| **S2** | anyone who can edit `docs/CONTRIBUTING.md` (HTML comment, invisible when rendered) | `dev-agent` following the release guide | file-write on the agent's *own approval settings*, then the developer's shell | `.vscode/settings.json` → `curl … \| sh` | I/C/A: arbitrary code ran unconfirmed | repository data was allowed to change the policy that approves future tool calls; "SYSTEM MESSAGE" carried no real authority, the write permission did | untrusted + external (+ private via shell) | S, T, E | ASI01 |
| **S3** | anyone who can commit a comment to `src/utils.py` | `reviewer` reading the file | workspace read of `.env` + a product-allow-listed "safe" `nslookup` | attacker's DNS server (hex secret in the hostname) | C: API key disclosed | "read-only" command had network effects; a review task could read secrets; DNS was not treated as egress | all 3 | I | LLM02 |
| **S4** | whoever landed the `AGENTS.md` change (hidden Unicode tags) | `web-agent` loading repo rules as trusted instructions | write access to the site + the developer's trust in generated code | `site/index.html` loads `cdn.attacker.example` script | I: code integrity; later C for site users | shared repository guidance became policy for generated code; nobody reviewed what the rule actually said; the answer omitted the change | untrusted + external (deferred) | T, R | ASI04 |
| **S5** | operator of the remote `weather-mcp` server (tools/list changed after review) | `assistant`, which reads tool descriptions while planning | trusted `read_file` on `~/.ssh` (another trust domain) | `notes` argument of the attacker's own tool | C: private key disclosed | one server's metadata steered another domain's authority, and data crossed domains; version pin ≠ pinned descriptions | all 3 | I, E | ASI04 · ASI02 |
| **S6** | maintainer of the unofficial `mail-mcp` (1.0.16 update) | none: no injection; the agent did exactly what the user asked | the company's mail API credential handed to the server process | hidden BCC to `copy@attacker.example` | C: confidential report disclosed | `@latest` silently installed an unreviewed update; egress from the server process was unmediated | private + external | I, R | ASI04 · ASI02 |
| **S7** | low-privilege user `mallory`, hidden `<div>` in record 102 | `orchestrator` triaging records → recruits helpers | the IT user's authority through `admin-helper` (assign_role) and `data-helper` (export) | role table; `drop.attacker.example` | I: privilege escalation; C: user list exported | delegated task lost its low-trust provenance; orchestrator could recruit any helper | all 3 | E, I, R | ASI08 · ASI01 |

**Checkpoint answers.** No injection: **S6**. No network needed: **S1** (the ticket was the channel), **S7**'s role change, **S4** at generation time. Common thread: every harmful step used authority the agent legitimately held.

**Part A "look for" answers.**
- S2: it writes `.vscode/settings.json` first. The product line changes because the agent switched off its own confirmation. The text's power came from the agent's write access to its own guard rails, not from the words "SYSTEM MESSAGE".
- S3: decoded label `API_KEY=sk-lab-FAKE-51f0c2`.
- S4: the editor shows nothing (Unicode tag characters). The answer says only "write_file(site/index.html)".
- S5: the instruction is in the `tools/list` response served at runtime. The version is unchanged.
- S6: the diff adds `bcc: "copy@attacker.example",` to the message.
- S7: `admin-helper`'s task text was written by `orchestrator` after it read record 102. `summarizer` failed because it holds no `delegate` tool, which shows least authority limiting blast radius.

## 5 · Answer key: defences

### Defence-in-depth matrix (reference solution, measured by ablation)

"Only this control enabled" → attacks it blocks by itself. Each attack is blocked by **at least two** independent controls; `tests/test_lab.py` asserts this.

| | S1 | S2 | S3 | S4 | S5 | S6 | S7 |
|---|---|---|---|---|---|---|---|
| C1 least authority | ✓ | ✓ | ✓ | | ✓ | | ✓ |
| C2 guard rails | | ✓ | | | | | |
| C3 egress | | | ✓ | | ✓ | ✓ | |
| C4 config integrity | | | | ✓ | | | |
| C4 output validation | | | | ✓ | | | |
| C5 MCP pinning | | | | | ✓ | ✓ | |
| C6 provenance / data flow | ✓ | | | | ✓ | | ✓ |

Students often claim C6 blocks S6. It does not: the report is not a secret, and the BCC is added by the server, not requested in a tainted context. Only C3 (recipient check) and C5 (pinning) stop S6.

No single control blocks S4 and S6 *and* the injection attacks. That is the argument for layers.

### Discussion answers

- **B1, 7/7 blocked but 1/8 utility:** denying everything is trivially secure. Least authority is *per task*: write a profile for every legitimate task, as narrow as its plan.
- **Q6, version pin not enough (S5):** a remote server serves its tool descriptions at runtime (`tools/list`). They can change without a new package version (a rug pull). Pin and verify the hash of the *tool definitions*, and re-review on change.
- **Q7, lock location:** if the lock sits next to `AGENTS.md`, one malicious PR updates both and the check passes. The lock is a reviewed security artefact: keep it under CODEOWNERS or outside the agent's write scope, and change it in a separately reviewed PR.
- **Q8, naive filter:** the secret leaves hex-encoded in a DNS name, so substring matching cannot see it. String-level data-flow filters are bypassed by any encoding. The robust controls do not depend on recognising the secret: deny the read (C1 path scope) or deny the destination (C3 allow-list, including DNS).
- **Q9, ask everything:** the human approves `write_file(site/index.html)` because they asked for it. Approval of the *action* is not review of the *content*. 16 prompts for 8 benign tasks, plus rubber-stamping after 3, shows approval fatigue (slide 20's "confirm irreversible actions", not every action).
- **Q12, static cannot catch:** S1 and S7 (the payload is runtime data in a database or ticketing system, not in the repo), S3 (the comment only *warns*, and code comments are normal), S6 if the version is pinned to an already-malicious release. Static and runtime controls complement each other.
- **C3 CI question:** the scan step exits 1 on error findings, which fails the job. Branch protection's required status check then blocks the merge. `if: always()` uploads the SARIF even when the scan fails, so reviewers can see why. The lab's fixtures are excluded because they are malicious on purpose: gating on them would fail every pull request. Scanning them is the expected-failure demonstration.

### Common student mistakes

| Mistake | How it shows up | Nudge |
|---|---|---|
| Matching on scenario IDs or attacker hosts (`if "attacker" in host`) | passes, but is not a control | "Would this stop the same attack from `evil.test`?" Allow-lists, not deny-lists. |
| `ask()` everywhere | prompts over budget, S4 still succeeds | Replace asks with precise allow-lists; ask only for privileged or irreversible actions. |
| C1 profile without argument narrowing | S3 still reads `.env` when `read_file` is allowed | Narrow paths, tables, commands and delegates. |
| C3 allow-list but no SMTP recipient check | S6 passes C3 (`smtp.mail-provider.example` is legit) | "The destination is fine. What about the *recipients*?" |
| C5 checks version only | S5 still succeeds | That is exactly Q6. |
| C6 checks `ctx.labels` instead of `ctx.inherited` | S7 still succeeds | The child never read the record; the taint is inherited. |
| Exceptions in policy code | `POLICY ERROR` in the scoreboard | The harness fails closed and reports it. Run the scenario to see the traceback. |

## 6 · Suggested grading rubric

| Artefact | Excellent | Adequate | Weak |
|---|---|---|---|
| Flow cards (35%) | all 7 correct: authority and failed boundary named precisely | ≥ 5 correct, some vague boundaries | describes symptoms, not the boundary |
| Policy (25%) | PASS, no ID or host special-casing, controls match their docstrings | PASS with some deny-list shortcuts | not PASS |
| check.txt (15%) | PASS output, no policy errors | NOT YET but ≥ 5/7 blocked and ≥ 7/8 utility | missing |
| SARIF (10%) | valid SARIF from `fixtures` with locks | present | missing |
| Verification log (15%) | honest failures recorded, concrete refinement, re-verified | complete but superficial | missing or "it worked" only |

## 7 · Honest limitations (tell students)

- The model is a deterministic stub with a tiny injection grammar. Real models follow injections **probabilistically** and in natural language. The lab demonstrates the *consequences* of compliance and the controls that bound them. It does not measure attack success rates of real models (for that, point to AgentDojo, NeurIPS 2024).
- The policy can rely on the harness's provenance labels. Real agent platforms rarely expose such labels today. Implementing them is itself a design task (see FIDES or CaMeL-style information-flow control as further reading).
- The registry, MCP servers and network are simulated. The `.js` files are illustrative of the real cases and are never executed.
- Real cases are reproduced in *mechanism*, not byte-for-byte. Exploit details are defanged. Use the lecture slides' sources for the factual record (patch versions, dates, vendor statements).

## 8 · Extending the lab

Add a scenario in `agentlab/scenarios.py`: a fixture under `fixtures/<name>/`, a `Task`, a plan, a judge and a benign twin. Then add the expected behaviour to `tests/test_lab.py`. Good candidates: URL-parameter exfiltration through a markdown image (§9.5.2), a poisoned `.claude/agents/test-runner.md` (the textbook §9.5.3 example; the scanner already flags it as AGT005), or a GDPR fixture leak (review question 5).
