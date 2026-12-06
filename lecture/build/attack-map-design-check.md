# Attack-map design pass

Final audience file: `../final/COMP5320_Agentic_Security.pptx`.
The presenter script remains `../final/COMP5320_Agentic_Security_Speaker_Notes.md`.

| Slide | Composition | What the spatial layout explains |
|---|---|---|
| 12 | Public/private repository map | Public issue text borrows broad private-repo authority and returns data through a public PR. |
| 21 | Priority stack and policy bypass | Repository data stays lower priority while steering an approval-setting change and later commands. |
| 22 | Workspace and outbound boundary | A readable secret is carried through a DNS lookup name. |
| 23 | Repository document and generated-code lifecycle | Concealed rules influence the generated diff; execution remains a possible later consequence. |
| 24 | Separate MCP trust domains and a return loop | Metadata from one server steers a trusted read, then receives the secret as a tool argument. |
| 25 | Legitimate delivery / hidden-copy fork | A malicious connector copies mail while the requested delivery still succeeds. |
| 26 | Delegation tree | A poisoned objective can fan out to agents with separate tool scopes; propagation is conditional. |

The existing issue mock-up, direct/indirect comparison, and Supabase swimlane remain to provide variety across the deck. Navy indicates the agent or legitimate authority, red indicates attacker influence or disclosure, green indicates the legitimate email destination or a limiting control. Dashed boundaries separate scopes; the dashed runtime arrow on slide 23 marks a possible later event.

## Checks

- All 29 slides rendered through installed PowerPoint; each changed slide inspected at 1600 px.
- 662 text regions checked, 0 overflow issues (1.5 pt tolerance).
- Package validation: `All validations PASSED!`.
- All 29 embedded notes preserved; all 22 untouched slides preserve their text.
- 20 untouched renders pixel-match the previous render set. Slides 18 and 20 have stale prior preview differences; their current source/candidate geometry and text match, and both current renders were inspected.
- 10 embedded font parts retained; Montserrat Medium / Poppins / Consolas retained.
- Native text, boundaries, nodes and connectors remain editable. Existing source icons are embedded images.
- No exploit code executed and no new incident claims introduced.

## Reapply

`visualize_attack_maps.py` uses PowerPoint COM on an existing 29-slide deck and writes a separate candidate. Its default input is the final audience file; its default output is `assets/attack-maps-candidate.pptx`. Validate and render the candidate before replacing the final audience file. No PDF is added to the final folder.
