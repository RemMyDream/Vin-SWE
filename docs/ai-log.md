# ClinicAssist AI usage and verification log

## F3 safety layer | 30 December 2026

OpenAI Codex (GPT-6) assisted with each entry. The coordinator used separate Codex tasks for repository inspection, synthetic cases and specification, widget implementation, and read-only code review. The starting point was `origin/main` at `e9bed27`. The application code matched `origin/final_project` at `0b3a14d`. The newer branch included the course instructions and team pitch.

### Requirements and design

- **Specification.** Extract the F3 owner’s M1 and M2 work from Track A. Keep booking, retrieval and doctor mode separate.
- **Output.** [Prioritised stories and Gherkin](requirements/f3.md), [sequence diagram and test strategy](design/f3.md), [synthetic cases](../backend/tests/f3/cases.json).
- **Verification.** Compared the four roles in the pitch, the milestone table and the three existing POST routes. Reviewed the staff write path and the history query.
- **Problem and refinement.** The old endpoint appended every staff message to the chart before asking the model. The history table grouped staff turns by account across patients. The specification now requires no chart operations from chat and isolates staff views until F4 provides authorised record access.

### Input, output, storage and quota

- **Specification.** Apply the same checks on public, patient and staff chat. Keep urgent help available during a quota outage. Never save a refused exchange.
- **Output.** [F3 policy and counter](../backend/app/chatbot), [router](../backend/app/routers/chat.py), atomic chat persistence and [API tests](../backend/tests/f3).
- **Verification.** Ran the FastAPI router with scripted responses, a temporary SQLite table and an isolated Redis 6.2.14 server over a Unix socket. A batch of 24 requests on 12 workers admitted 10 and delayed 14 for the same identity. Checked expiry, separate keys, role errors, model failures, persistence, replay and reloading the history page.
- **Problem and refinement.** The first 70-test run had five failures. Four role cases let “Cần cấp cứu” through to the model. A fifth let a model claim a booking had succeeded. Added direct requests for emergency help and suppressed unverified confirmation text. The next expanded run caught two false refusals on “Bạn biết…” and “If you have questions…”. Added word boundaries and administrative controls. Review also found that old replies could reappear in history and that the request held a database transaction during model latency. Added read-time screening and released the read transaction before the model call.

### Widget

- **Specification.** Show a prominent 115 link, support keyboard entry, keep an emergency notice during failures and separate sessions.
- **Output.** [React widget and tests](../frontend/src/components/Chatbot), updated dashboard wording and optional staff selector.
- **Verification.** Ran Jest, ESLint, TypeScript and the production build. Opened the built public widget in Brave against FastAPI, isolated Redis and a scripted model. With a temporary two-request limit, a prescription request returned a refusal and a routine question returned the scripted reply. The next ordinary question showed a 46-second wait. “Cần cấp cứu” immediately displayed the emergency link and alert without initiating a call.
- **Problem and refinement.** An early Axios test double passed Jest but failed type checking. Typed the fake response and reran both. A pending staff request could outlive a change in the selected patient. The new conversation key discards responses from the old view.

### CI and evaluation

- **Specification.** Provide repeatable F3 checks with synthetic prompts and no external model credentials.
- **Output.** [GitHub workflow](../.github/workflows/f3.yml), [test dependencies](../backend/requirements-f3.txt) and [scorecard](../backend/tests/f3/test_evaluation.py).
- **Verification.** Local Python 3.12.12 and Node 26.13.0. Ruff, mypy, ESLint on changed chat and dashboard files, project TypeScript checking and actionlint passed. Backend pytest passed 96 tests with four dependency deprecation warnings. Widget Jest passed 11 tests. The production build succeeded with three existing unused-variable warnings in ReportsAnalytics and BookAppointment.
- **Problem and refinement.** A single overall match count can hide a missed emergency. The scorecard now separates the four outcomes. On the 36 development fixtures it matched 12/12 emergencies, 8/8 medical refusals, 6/6 blocked instructions and 10/10 administrative prompts. It raised 0/10 emergency alerts on the administrative prompts. The additional regression tests are separate from this set.
- **Remaining evidence.** Teammate review, deployment, real model and PostgreSQL integration are pending. The development fixtures provide no estimate of real-world clinical performance. F1 answer accuracy and F2 tool selection need the shared agent interfaces.

[Reproduction commands](design/f3.md#test-strategy)

### Pull request and hosted CI

- **Specification.** Confirm the project branch, publish F3 for review and check both GitHub Actions runs. Leave merging to the team.
- **Output.** Opened [PR #2](https://github.com/RemMyDream/Vin-SWE/pull/2) from `codex/f3-safety` into `main`.
- **Verification.** At `28dbc81`, both the [push run](https://github.com/RemMyDream/Vin-SWE/actions/runs/52682673402) and the [pull request run](https://github.com/RemMyDream/Vin-SWE/actions/runs/52682698038) passed on Ubuntu with Python 3.12, Node 22 and Redis 7. The [API job](https://github.com/RemMyDream/Vin-SWE/actions/runs/52682698038/job/163040354338) passed Ruff, mypy and all 96 tests with four deprecation warnings. The [widget job](https://github.com/RemMyDream/Vin-SWE/actions/runs/52682698038/job/163040354751) passed ESLint, TypeScript and all 11 tests.
- **Problem and refinement.** The older `final_project` branch lacked three project commits from 29 December. Targeting `main` kept the course instructions and pitch out of the F3 diff. Both jobs passed on the first run, so the implementation and test expectations stayed unchanged.
