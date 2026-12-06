# Agent Village: interactive demo for Part 3

`agent_village.html` is a self-contained, offline animation of the whole chapter. Five attacks hit an AI agent, then seven defences are switched on one at a time until nothing leaks. Use it for the Part 3 live demo, the "same attack, run twice" moment announced on slide 46, or let students explore it in Sandbox mode.

**Open it:** double-click `agent_village.html`. It runs in any modern browser, with no server, no install and no network.

| Mode | What it does |
|---|---|
| **Story** | 15 guided stages: a normal day → 5 attacks (poisoned issue, malicious tool, confused deputy, destructive command, insecure AI-written code) → damage report → 7 defences (least privilege, human approval, tag untrusted input, split readers from writers, audit log, validate outputs at the CI gate, vet your tools) → finale with every attack replayed against all defences |
| **Sandbox** | Toggle any defence and launch any attack yourself. The scoreboard compares "no defences" with "with defences", and the audit log records every attempt. |

Controls: drag to rotate, scroll to zoom, Shift + drag to pan, double-click to reset the view. ◀ / Next ▶ step through the story, and the speed buttons change the pace.

**Suggested use (5 min):** in Story mode, play Attack 1 and the damage report, then jump to the finale. Ask: "Which single defence would you add first?" Then switch to Sandbox and turn on only that defence.

`Sandbox_Plan.md` (in Vietnamese) is the team's original design for a Docker-based, chapter-wide sandbox (Gitea, MCP servers, a policy proxy). It was the planning document behind this demo. It is not required to run anything here.
