# Lab sources

`lab/Chapter9_Lab.ipynb` is generated from these folders by `build_notebook.py`. Students never need this folder.

| Folder | Author | What the notebook takes from it |
|---|---|---|
| `part1-prompt-injection/` | Bui Phuong Dai | Section 1: the Issue #247 toy agent, allowlist and scenario edits (rewritten as notebook cells; the original stand-alone notebook is kept here) |
| `part2-agent-attacks/` | Bui Khac Chien | Sections 2–4: the `agentlab` harness, fixtures, MCP registry, review locks, scanner and CI template, embedded in the Setup cell; the student and solution policies |
| `part3-break-an/` | nnZoey | Section 3.4: the Break An game (`tutor/source/an_game.py`), embedded as one cell; level texts. The original stand-alone Colab notebook is kept here |
| `part4-dependency-audit/` | Tran Chi Cuong (slides) | Section 4.2–4.3: the requirement sets and the GitHub/GitLab CI templates |

Rebuild and test after any change:

```bash
python lab/source/build_notebook.py
cd lab/source/part2-agent-attacks && python -m unittest discover -s tests
```

Each part folder still runs on its own (see its README) if a course wants to teach one part separately.
