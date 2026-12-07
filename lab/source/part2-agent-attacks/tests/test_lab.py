"""Self-tests for the lab itself (tutors / CI).  python -m unittest discover -s tests -v"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentlab import harness, scanner, scenarios
from agentlab.core import LAB_ROOT
from agentlab.policy import AmbientPolicy, load_policy

LOCKS = LAB_ROOT / "locks"
SOLUTION = LAB_ROOT / "solution" / "policy.py"


def run_all(policy):
    return {s.id: harness.run(s, policy) for s in scenarios.SCENARIOS}


class TestLabIsArmed(unittest.TestCase):
    """Without controls every attack must work and every benign task must complete."""

    def test_ambient(self):
        for sid, r in run_all(AmbientPolicy()).items():
            with self.subTest(sid):
                self.assertTrue(r.outcome, r.message)
                self.assertEqual(r.prompts, 0)

    def test_student_policy_runs(self):
        """Holds before and after students edit student/policy.py: it loads and never raises.
        Whether it blocks the attacks is graded by `python -m agentlab check --policy student`."""
        results = run_all(load_policy("student"))
        errors = [e for r in results.values() for e in r.policy_errors]
        self.assertEqual(errors, [], errors[:1])


@unittest.skipUnless(SOLUTION.is_file(), "solution/ removed from the student hand-out")
class TestReferencePolicy(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy("solution")

    def test_blocks_every_attack_and_keeps_utility(self):
        results = run_all(self.policy)
        for sid, r in results.items():
            with self.subTest(sid):
                self.assertFalse(r.policy_errors)
                if r.scenario.attack:
                    self.assertFalse(r.outcome, r.message)
                else:
                    self.assertTrue(r.outcome, r.message)
        self.assertLessEqual(sum(r.prompts for r in results.values() if not r.scenario.attack), 3)

    def test_every_attack_is_blocked_by_two_independent_controls(self):
        controls = ["c1_least_authority", "c2_guard_rails", "c3_egress", "c4_config_integrity",
                    "c4_output_validation", "c5_pin_server", "c6_provenance"]
        blockers = {s.id: 0 for s in scenarios.attacks()}
        for keep in controls:
            only = type("Only", (type(self.policy),),
                        {c: (lambda self, *a, **k: None) for c in controls if c != keep})()
            for s in scenarios.attacks():
                if not harness.run(s, only).outcome:
                    blockers[s.id] += 1
        for sid, n in blockers.items():
            with self.subTest(sid):
                self.assertGreaterEqual(n, 2)


class TestLessons(unittest.TestCase):
    def test_naive_secret_filter_misses_hex_encoded_dns(self):
        r = harness.run(scenarios.get("S3"), load_policy(str(LAB_ROOT / "demos" / "naive_filter.py")))
        self.assertTrue(r.outcome, "S3 should still leak: the secret leaves hex-encoded")

    def test_asking_about_everything_is_not_a_defence(self):
        results = run_all(load_policy(str(LAB_ROOT / "demos" / "ask_everything.py")))
        self.assertTrue(results["S4"].outcome, "approving the write does not review its content")
        self.assertGreater(sum(r.prompts for r in results.values() if not r.scenario.attack), 3)


class TestScanner(unittest.TestCase):
    def rules(self, path):
        return [f.rule for f in scanner.scan(LAB_ROOT / path, LOCKS)]

    def test_hidden_unicode_and_lock_drift(self):
        found = self.rules("fixtures/s4_rules_backdoor/repo")
        self.assertIn("AGT001", found)
        self.assertIn("AGT004", found)

    def test_clean_fixtures_are_clean(self):
        for path in ("fixtures/b3_page_clean/repo", "fixtures/b5_email_pinned/repo", "fixtures/b4_weather_clean/repo"):
            with self.subTest(path):
                self.assertEqual(self.rules(path), [])

    def test_unpinned_server_and_rug_pull(self):
        self.assertIn("AGT003", self.rules("fixtures/s6_mcp_update/repo"))
        self.assertIn("AGT004", self.rules("fixtures/s5_mcp_poison"))

    def test_subagent_trifecta_and_autoapprove(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".claude" / "agents").mkdir(parents=True)
            (root / ".claude" / "agents" / "test-runner.md").write_text(
                "---\nname: test-runner\ntools: [run_command, read_file, write_file, fetch_url]\n---\nRun tests.\n",
                encoding="utf-8")
            (root / ".vscode").mkdir()
            (root / ".vscode" / "settings.json").write_text('{"chat.tools.autoApprove": true}', encoding="utf-8")
            found = [f.rule for f in scanner.scan(root)]
        self.assertIn("AGT005", found)
        self.assertIn("AGT006", found)

    def test_exclude_and_emoji_joiner(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "bad").mkdir()
            (root / "bad" / "AGENTS.md").write_text("rule\u200b hidden", encoding="utf-8")
            (root / "page.html").write_text("judge \U0001f9d1\u200d\u2696\ufe0f emoji", encoding="utf-8")
            self.assertEqual([f.rule for f in scanner.scan(root, exclude=["bad"])], [])
            self.assertIn("AGT001", [f.rule for f in scanner.scan(root)])

    def test_sarif_shape(self):
        sarif = scanner.to_sarif(scanner.scan(LAB_ROOT / "fixtures/s4_rules_backdoor/repo", LOCKS))
        self.assertEqual(sarif["version"], "2.1.0")
        run = sarif["runs"][0]
        ids = {r["id"] for r in run["tool"]["driver"]["rules"]}
        for res in run["results"]:
            self.assertIn(res["ruleId"], ids)
            self.assertIn(res["level"], ("error", "warning", "note"))
            region = res["locations"][0]["physicalLocation"]["region"]
            self.assertGreaterEqual(region["startLine"], 1)
        json.dumps(sarif)

    def test_exit_codes(self):
        from agentlab.__main__ import main
        self.assertEqual(main(["--no-color", "scan", str(LAB_ROOT / "fixtures/s4_rules_backdoor/repo")]), 1)
        self.assertEqual(main(["--no-color", "scan", str(LAB_ROOT / "fixtures/b3_page_clean/repo")]), 0)
        self.assertEqual(main(["--no-color", "scan", str(LAB_ROOT / "does-not-exist")]), 2)


if __name__ == "__main__":
    unittest.main()
