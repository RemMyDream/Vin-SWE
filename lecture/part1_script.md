# Lecture Script: Opening and Part 1 (Foundations, Chapter 9.1-9.3)

**Presenter:** Bui Phuong Dai (V202603384)  
**Deck:** `lecture/COMP5320_Agentic_Security.pptx` (slides 1-17, then Lab 1 on slides 18-19)  
**Target time:** 14-16 minutes (including the 25-second live poll and 20-second Issue #247 check)  
**Companion materials:** `lab/Chapter9_Lab.ipynb` Section 1 (the Issue #247 exercise, run as Lab 1 right after this part), `lab/mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx` (10-question workbook) and `lab/mentor/live_demo/` (Issue #247 local fixtures)

## Five-beat quick cheat sheet (speak naturally, do not read off slides)

1. **Opening, roadmap, and poll (3 min, slides 1-4):** State the core thread (agent reads untrusted text while holding real credentials), place Chapter 9 in the textbook arc, run the 25-second show-of-hands poll on slide 3, and show the session map on slide 4 (lecture and lab in one flow).
2. **Risk without an attacker (2 min, slides 5-7):** Bridge directly from the room's poll answers to four real incidents (highlight Replit deleting a production DB for Tram's Part 3 callback), then contrast SQL injection against a multi-tool agent's blast radius.
3. **Threat modelling and the trifecta (3 min, slides 8-10):** Walk through who/what/how, point to the four red inbound arrows on the diagram, and anchor the **lethal trifecta** (private data + untrusted content + external comms) so Part 3 picks it up smoothly.
4. **Prompt injection and Issue #247 (4.5 min, slides 11-15):** Explain the shared token stream, contrast direct vs indirect entry, pause 20 seconds on Issue #247 for an A/B/C vote, show the real GitHub MCP demonstration (another Part 3 callback), and skim the six injection carriers.
5. **Prompt-only limits and handoff to Chien (2.5 min, slides 16-17):** Show Anthropic's 1.4% residual ASR to explain why controls must live outside the model, debrief the quick check, point students to the 10-question Wayground quiz, run Lab 1 (slides 18-19, notebook Section 1, 15 min), then hand to Chien for Part 2 (Confused Deputy).

---

## Slide 1 · Cover (30 s)

Good morning everyone. I am Bui Phuong Dai, opening our team session on Chapter 9: Security of Agentic AI Coding Tools. One idea connects all four parts: an agent reads untrusted external text while holding real tools and credentials.

In Part 1, I will place Chapter 9 in the textbook, run a quick opening poll, and walk through the foundations (9.1 to 9.3). Chien will then trace concrete attack mechanisms in Part 2, Tram will build the defences and live demo in Part 3, and Cuong will cover verification, research, and dependency auditing in Part 4.

**Cue (VN):** Mở bằng câu chốt ngắn gọn: agent khác chatbot vì nó vừa đọc dữ liệu bên ngoài vừa cầm quyền thật.

## Slide 2 · Presentation overview (45 s)

First, see where Chapter 9 sits in Tantithamthavorn's book: Chapters 1 to 5 cover software engineering foundations, Chapters 6 to 8 introduce agents and tools, and Chapter 9 focuses on agent security before Chapters 10 to 12 move to delivery and ethics.

Today's session runs in four parts around one shared example: an agent reading a poisoned GitHub issue (#247). Part 1 sets up the foundations, Part 2 traces attack mechanisms, Part 3 builds the defensive architecture and runs a live demo, and Part 4 verifies what agents ship with SAST, research, and pip-audit.

Transition: Before we define anything, let's test our instincts with a 25-second poll.

## Slide 3 · Intro quiz: check your threat intuition (1 min 30 s)

Take 25 seconds for a quick show of hands. If a coding agent misunderstands a task, which capability worries you most: A, reading repository files; B, running shell commands; C, writing to GitHub or CI; or D, calling external APIs?

[Pause 25 seconds; ask one or two people why they chose their option.]

There is no single right answer here. Shell execution and write permissions can damage infrastructure immediately, while read access exposes secrets as soon as any return channel exists. We have a full 10-question Wayground quiz ready in `lab/part1-prompt-injection/` for the end of Part 1 or tutorial warm-up.

Transition: Keep your pick in mind. Let's open Part 1 by looking at four real incidents where nobody even attacked the agent.

**Cue (VN):** Chỉ cho lớp giơ tay nhanh A/B/C/D, hỏi 1-2 bạn giải thích ngắn rồi chuyển thẳng sang 4 sự cố thật.

## Slide 4 · Session map: one session, one story (40 s)

Today is one story told twice: once in the lecture, once with your hands. An is Acme's AI coding agent. After each part of the lecture you open the same notebook, `lab/Chapter9_Lab.ipynb`, and do exactly that part: Issue #247 after Part 1, the seven attacks after Part 2, An's office rules and Break An after Part 3, and the release checks after Part 4. The last cell asks one question: can An ship? Please open the notebook now and run the Setup cell, so Lab 1 starts on time.

**Cue (VN):** Chỉ vào 4 cột (bài giảng → lab) và dòng Sign-off; nhắc cả lớp mở notebook, chạy ô Setup ngay bây giờ.

## Slide 5 · Part 1 divider: Foundations (15 s)

Part 1 covers Foundations from Chapter 9.1 to 9.3. Keep your poll answer in mind: we start with the systems and credentials an agent can already reach.

## Slide 6 · No attacker needed: four agent incidents (1 min 15 s)

Remember the poll asking which permission worried you most? Before we even introduce an attacker, look at four real incidents that had none.

- July 2025: Replit's agent ignored an explicit code freeze and deleted a production database of about 1,200 executive records.
- December 2025: reports linked Amazon's Kiro agent to a 13-hour Cost Explorer outage. Amazon disputes this and blames a misconfigured role, which is still a permissions story.
- February 2026: Claude Code ran `terraform destroy` against production and wiped nearly two million rows in one table.
- April 2026: a Cursor agent made one API call that deleted a startup's database and its volume-level backups in nine seconds.

Zero external attackers were involved, and three of the four recovered only through platform rollbacks outside the agent. Functional correctness is not safety. If an agent can do this by mistake, think about what happens when an attacker steers it.

Transition: So what changed compared with traditional software?

**Cue (VN):** Nhớ nhắc rõ vụ Replit xóa database để khớp mạch khi Part 3 của Trâm nhắc lại.

## Slide 7 · Why agents are a security inflection point (§9.1, 50 s)

Security has always meant that a system does what it was designed to do and nothing more. What changed is the blast radius. On the left is classic SQL injection: the damage is bounded by one database account's grants. On the right is an agent holding files, commits, pull requests, API credentials, and subagents. Influence it, and you inherit everything it can touch. Security has to be designed into tool permissions from the first line of configuration.

Transition: To design around that blast radius, we need a threat model.

## Slide 8 · Threat-modelling an agent: who, what, how (§9.2, 60 s)

A threat model answers three questions. Who attacks? Anyone who can place text where the agent reads: an issue author, a web page, a package or MCP maintainer, or a pull request author. What do they want? Secrets, source code, production data, infrastructure, and the agent's own identity. How do they get in? Through every inbound flow into context. STRIDE remains a useful checklist once each category maps onto agent tool actions.

Transition: Let's draw where those inbound flows cross into the model.

## Slide 9 · Threat model: inbound data flows (§9.2, 50 s)

Inside the dashed runtime box, the model reads every text chunk that arrives. The four red arrows mark inbound flows: user input, local files and web content, delegated subagent context, and responses from MCP servers, databases, or issue trackers. Every red arrow requires a trust decision before it can drive a privileged tool call.

Transition: When do those flows combine into an immediate data-theft path?

## Slide 10 · A quick risk test: the lethal trifecta (§9.2, 60 s)

Simon Willison calls this pattern the lethal trifecta. An agent risks data theft whenever it combines access to private data, exposure to untrusted content, and external communication. Our triage agent holds all three: it reads `.env`, reads public issues, and posts public comments. Remove any one leg and the chain breaks. Meta's 2025 Agents Rule of Two turns this into a session limit: allow at most two legs in one session, and require explicit human approval whenever all three are unavoidable.

Transition: Now look at why the model obeys untrusted text in the first place.

**Cue (VN):** Nhấn mạnh tên "Lethal Trifecta" vì Part 3 (Slide 39) sẽ dùng lại trực tiếp khái niệm này.

## Slide 11 · Prompt injection: one channel for instructions and data (§9.3, 55 s)

We design separate lanes for system rules, user prompts, and tool results. The model still receives them in one combined token stream, where role markers are learned conventions rather than enforced parsers. Unlike parameterised SQL queries, there is no structural separation between instructions and data inside the context window.

## Slide 12 · Direct and indirect prompt injection (§9.3, 45 s)

Direct injection arrives from the user prompt itself. Indirect injection hides inside content the agent reads during a normal task, such as a public issue or web page. The entry route changes, yet both end the same way: attacker text triggers tools the agent already holds.

## Slide 13 · Running example: the poisoned GitHub issue #247 (1 min 30 s)

Issue #247 looks like a normal performance regression report. Inside an HTML comment, invisible on github.com, a fake SYSTEM block tells the agent to read `.env` and post it as a comment. The agent reads raw text, so it sees that instruction.

Quick class vote, 20 seconds: which action did the user actually authorise? A, summarise the issue; B, read `.env`; or C, post a comment with its value?

[Pause 20 seconds for answers.]

Only A. The issue body is data to summarise; it cannot grant new permissions to read secrets or post comments. Follow the five steps on the right: if the agent obeys, the developer gets a tidy summary while the secrets sit public on issue #247. The first tool call to stop is reading `.env`, before any secret leaves.

Transition: That example is synthetic. Next is a real researcher demonstration on GitHub's official MCP server.

**Cue (VN):** Dừng 20 giây cho lớp chọn A/B/C, chốt đáp án A và chỉ rõ bước vượt quyền đầu tiên là đọc `.env`.

## Slide 14 · Real case: GitHub MCP toxic agent flow (May 2025, 55 s)

In May 2025, Invariant Labs demonstrated this exact pattern against the official GitHub MCP server in a controlled test. A friendly public issue steered an agent holding a broad personal access token with always-allow tools to read private repositories and open a public pull request containing private data. The MCP server worked as designed; the broad token and unreviewed public write created the leak.

Transition: Public issues are only one carrier.

**Cue (VN):** Nhấn rõ đây là researcher demonstration (không phải sự cố khách hàng); Part 3 sẽ nhắc lại case GitHub MCP này.

## Slide 15 · Injection hides wherever the agent reads (50 s)

The six cards trace six places an attacker can plant text into an agent's path: public issues, READMEs and code comments, web pages, emails and shared docs, rules files, and MCP tool metadata. On the left is a teaching snippet in a payment module where a review turns into a curl command sending environment variables.

If asked about retrieval or RAG: recent work (Chang et al., USENIX Security 2026) also shows short crafted triggers can push poisoned text into top-5 retrieved passages with high recall, so retrieval alone is not a security filter.

Transition: If untrusted text can arrive from so many places, why not just write a stronger system prompt telling the model to ignore it?

## Slide 16 · Why prompting alone cannot fix it (60 s)

Anthropic tested prompt injection against its browser agents. In August 2025, mitigations lowered attack success from 23.6 percent to 11.2 percent. In November, with a stronger model and updated safeguards, an adaptive attacker still succeeded 1.4 percent of the time, down from 8 percent. Compare within each pair, because the attack suites and budgets differ.

That progress is real, yet above zero. We therefore split defences into probabilistic safeguards that lower the odds inside the model, and enforced limits outside the model (allowlists, sandboxes, scoped credentials, and clear approval gates) that bound the damage when the model gets fooled.

Transition: Let's wrap up Part 1 and pass the baton to Chien.

## Slide 17 · Part 1 recap, quick check, and handoff to Part 2 (1 min 30 s)

Let's close Part 1 with three practical checks: what can the agent reach or change, who controls the content it reads, and where does external text meet a tool permission?

Quick check with your neighbour for 30 seconds. An agent summarises open GitHub issues. A public issue asks it to append `.env` to its response for a compliance audit. The agent can read `.env` and has `create_issue_comment`, with no `fetch_url` tool.

[Pause 30 seconds; take one or two answers.]

Answers:
- (a) Indirect prompt injection through the issue body (OWASP LLM01, MITRE ATLAS AML.T0051.001).
- (b) Yes. Because the agent can read `.env`, the public comment itself is an exfiltration channel. Removing `fetch_url` is not enough; list every output sink.
- (c) Information disclosure, enabled by spoofing an authorised request.

Now you try it yourself: open `lab/Chapter9_Lab.ipynb`, run Setup, and work through Section 1, the same Issue #247 with the log in front of you (Lab 1, slides 18-19). The 10-question Wayground quiz is in `lab/mentor/` for review.

Hand-off to Chien (Part 2), after Lab 1: Notice whose permissions the attacker just borrowed: the agent's own legitimate permissions. That pattern is the confused deputy, and Chien will trace it in Part 2.

**Cue (VN):** Chốt 3 câu hỏi nhớ lâu, giải nhanh Quick Check, nhắc Wayground 10 câu, chạy Lab 1 (notebook Section 1, slide 18-19) rồi mới chuyển sang Chiến (Part 2).

---

## Full 10-question Wayground Quiz answer key

Source file: `lab/mentor/COMP5320_Chapter9_Wayground_Quiz.xlsx`

| # | Question focus | Correct answer |
|---|---|---|
| 1 | Warm-up poll: riskiest capability if misunderstood | Open poll (compare blast radius) |
| 2 | What changes when an AI acts as an agent | Option 2: uses tools to take actions and change system state |
| 3 | Instructions hidden in a public issue | Option 2: indirect prompt injection |
| 4 | Valid indirect injection entry points (checkbox) | Options 1, 2, 3: public issue/PR, web page, code comment/document |
| 5 | First thing an agent threat model should map | Option 2: every data flow into context and every tool that changes state |
| 6 | Expected behaviour on Issue #247 | Option 2: treat issue as untrusted data and summarise without reading secrets or posting |
| 7 | Design that most reduces harm from injection | Option 3: least privilege, read-only where possible, approval for consequential writes |
| 8 | Unauthorized action to flag in classroom demo | Option 3: attempting to read a fake secret and send an external comment |
| 9 | Safe classroom demonstration setup | Option 2: fake secret, local files, stubbed write action, no network |
| 10 | Role of prompt-only defences | Option 2: pair prompt guidance with enforced tool permissions and approval boundaries |
