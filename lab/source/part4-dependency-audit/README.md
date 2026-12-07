> **Source material for the integrated lab.** Students now use one notebook, `lab/Chapter9_Lab.ipynb`, which embeds this folder (rebuild it with `python lab/source/build_notebook.py`). This README is kept for maintainers and for running the part on its own.

# Lab 4: Dependency Auditing for Agent-Written Code

**For Part 4 of the lecture (4.7–4.8, slides 57–59): verify what an agent adds to your dependencies, locally and in CI.**

Coding agents add packages quickly, and they often pin whatever version they saw most often in their training data. That is usually an old one. In this lab you audit a requirements file such an agent might produce, fix it, and then make CI block the merge whenever a known-vulnerable dependency comes back.

**Time:** about 15 minutes. **You need:** Python 3.10+ and network access, because pip-audit downloads advisory data from PyPI and OSV.

## Step 0 · Install

PowerShell (Windows):

```powershell
cd lab/source/part4-dependency-audit
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install pip-audit
pip-audit --version
```

Bash (macOS, Linux, Git Bash):

```bash
cd lab/source/part4-dependency-audit
python -m venv .venv
source .venv/bin/activate          # Git Bash on Windows: source .venv/Scripts/activate
python -m pip install pip-audit
pip-audit --version
```

## Step 1 · The vulnerable setup

`requirements-vulnerable.txt` holds what an agent wrote for a small web service:

```
flask==2.0.1
requests==2.18.0
```

## Step 2 · Audit it locally

```bash
pip-audit -r requirements-vulnerable.txt
echo "exit code: $?"          # PowerShell: echo "exit code: $LASTEXITCODE"
```

`pip-audit` reports **published advisories for the package versions it resolves**. It does not flag a package just because nobody reviewed it.

Result on 6 December 2026, with pip-audit 2.10.1:

```
Found 39 known vulnerabilities in 4 packages
Name     Version ID              Fix Versions
-------- ------- --------------- ------------
flask    2.0.1   PYSEC-2023-62   2.2.5,2.3.2
...
exit code: 1
```

Two things to notice:

- **4 packages, not 2.** pip-audit resolves the file, so the transitive dependencies `idna` and `urllib3` (pulled in by `requests`) are audited too. Most of the findings are in `urllib3`.
- **Exit code 1.** Any finding fails the command. That is what lets CI block a merge. You do not need to parse the output.

The exact count changes as new advisories are published, so your number may differ. The exit code is what matters.

## Step 3 · Remediate and re-audit

A tempting fix is to bump only the package you have heard of:

Create the file in Bash:

```bash
printf 'flask==2.0.1\nrequests==2.31.0\n' > half-fixed.txt
```

or in PowerShell:

```powershell
@('flask==2.0.1','requests==2.31.0') | Set-Content -Encoding ascii half-fixed.txt
```

Then audit it (same command in both shells):

```bash
pip-audit -r half-fixed.txt --no-deps       # still 10 findings: flask 2.0.1 and later requests advisories
```

Now audit the real fix:

```bash
pip-audit -r requirements-fixed.txt          # flask==3.1.3, requests==2.33.0
```

```
No known vulnerabilities found
exit code: 0
```

## Step 4 · Make CI enforce it

A scan that only prints warnings does not stop anything. The job has to **fail**, and the branch has to **require** that job.

| File | Where it goes | What makes it a gate |
|---|---|---|
| `ci/github-actions-security.yml` | `.github/workflows/security.yml` | the `Scan dependencies` step exits 1 on a finding; add `dependency-scan` as a **required status check** in branch protection |
| `ci/gitlab-ci.yml` | `.gitlab-ci.yml` | the job fails on a finding; enable "Pipelines must succeed" for merge requests |

Both upload `pip-audit-results.json` even when the scan fails (`if: always()` on GitHub, `when: always` on GitLab), so reviewers can see why the merge was blocked.

Try it in a **disposable teaching repository** (a new, empty GitHub or GitLab project you own). Both templates read `requirements.txt` from the repository root, not from this lab folder.

1. On `main`, add the template at its destination path (`.github/workflows/security.yml` or `.gitlab-ci.yml`) and copy `requirements-fixed.txt` to `requirements.txt` at the root. Push. The first run must pass.
2. Protect `main`: on GitHub, require the `dependency-scan` status check; on GitLab, enable "Pipelines must succeed".
3. Create a branch, copy `requirements-vulnerable.txt` over `requirements.txt`, push, and **open a pull request (merge request) against `main`**. A push to a feature branch alone triggers neither template. The audit must fail and the merge button must be blocked. Screenshot it.
4. On the same branch, copy `requirements-fixed.txt` back over `requirements.txt` and push. The audit must pass and the merge must be allowed. Screenshot it.
5. Download the failed job's artifact containing `pip-audit-results.json`. It is your evidence of what was blocked.

## Step 5 · Close the loop with your agent (optional)

Ask your coding agent: *"Add an HTTP client and a web framework to requirements.txt for a small API."* Run `pip-audit -r requirements.txt` on what it wrote. Record in your verification log (Specify → Generate → Verify → What went wrong → Refine) whether it pinned old versions, and what you changed.

## What pip-audit does not do

It finds **published** advisories for **known** package versions. It does not detect a malicious package that nobody has reported yet, such as the `postmark-mcp` case in Part 2 (slide 26), and it does not review your own code. That is SAST's job (Bandit, Semgrep). Use all three.
