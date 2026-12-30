import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import compare_rules as cr


class CompareRulesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.claude = self.root / "claude"
        (self.claude / "rules").mkdir(parents=True)
        (self.claude / "skills").mkdir()
        (self.claude / "rules" / "a.md").write_text("# A\n\n- old\n")
        (self.claude / "rules" / "b.md").write_text("# B\n")
        (self.claude / "settings.json").write_text(
            json.dumps({"model": "m", "enabledPlugins": {"p": True}}))
        self.codex = self.root / "codex"
        self.codex.mkdir()
        (self.codex / "AGENTS.md").write_text("intro\n\n# A\n\n- old\n\n# B\n")
        (self.codex / "config.toml").write_text(
            'model = "x"\n[mcp_servers.s]\ncommand = "c"\n[model_providers.p]\nname = "p"\n')
        self.out = self.root / "out"
        self.out.mkdir()

    def test_front_matter_is_removed_only_at_the_start(self):
        self.assertEqual(cr.strip_front_matter("---\nd: x\n---\n\n# A\n\n---\n"), "# A\n\n---\n")
        self.assertEqual(cr.strip_front_matter("# A\n"), "# A\n")

    def test_claude_variants_differ_only_in_the_changed_rule(self):
        cr.prepare_claude(self.out, self.claude, {"a": "# A\n\n- new\n"})
        old, new = self.out / "claude-old", self.out / "claude-new"
        self.assertEqual((old / "rules/a.md").read_text(), "# A\n\n- old\n")
        self.assertEqual((new / "rules/a.md").read_text(), "# A\n\n- new\n")
        self.assertEqual((old / "rules/b.md").read_text(), (new / "rules/b.md").read_text())
        self.assertEqual(json.loads((new / "settings.json").read_text()),
                         {"model": "m", "autoMemoryEnabled": False})
        self.assertTrue((new / "skills").is_symlink())
        self.assertEqual((self.claude / "rules/a.md").read_text(), "# A\n\n- old\n")

    def test_unknown_rule_is_rejected(self):
        with self.assertRaises(SystemExit):
            cr.prepare_claude(self.out, self.claude, {"missing": "x"})

    def test_codex_variant_replaces_the_rule_and_drops_mcp_servers(self):
        cr.prepare_codex(self.out, self.claude, self.codex, {"a": "# A\n\n- new\n"})
        self.assertEqual((self.out / "codex-new/AGENTS.md").read_text(),
                         "intro\n\n# A\n\n- new\n\n# B\n")
        config = (self.out / "codex-new/config.toml").read_text()
        self.assertIn("[model_providers.p]", config)
        self.assertNotIn("mcp_servers", config)

    def test_codex_text_that_is_missing_or_repeated_is_rejected(self):
        for text in ("none", "x x"):
            with self.assertRaises(SystemExit):
                cr.replace_once(text, "x", "y", "a")

    def test_removing_a_section_keeps_the_others(self):
        rules = self.claude / "rules"
        (rules / "c.md").write_text("# C\n\n## One\n\n```\n## not a heading\n```\n\n## Two\n\n- x\n")
        self.assertEqual(cr.changed_rules([], ["c#One"], rules), {"c": "# C\n\n## Two\n\n- x\n"})
        self.assertEqual(cr.changed_rules([], ["a"], rules), {"a": ""})
        for missing in ("c#Three", "missing"):
            with self.assertRaises(SystemExit):
                cr.changed_rules([], [missing], rules)

    def test_verdicts(self):
        for old, new, expected in (
                ([True, True], [True, True], "same"),
                ([True, True], [True, False], "regression"),
                ([False, True], [True, True], "only new passes"),
                ([False, False], [False, False], "unclear"),
                ([True, True], [True, None], "incomplete")):
            self.assertEqual(cr.verdict(old, new), expected)

    def test_transcripts_of_both_clients(self):
        claude = [json.dumps({"type": "assistant", "message": {"content": [
                      {"type": "tool_use", "name": "Bash", "input": {"command": "rg x"}}]}}),
                  "not json",
                  json.dumps({"type": "result", "result": "done", "total_cost_usd": 0.5})]
        self.assertEqual(cr.parse_transcript("claude", claude), ("done", ["rg x"], 0.5))
        codex = [json.dumps({"type": "item.completed", "item": item}) for item in (
            {"type": "command_execution", "command": "ls"},
            {"type": "agent_message", "text": "first"}, {"type": "agent_message", "text": "last"})]
        self.assertEqual(cr.parse_transcript("codex", codex), ("last", ["ls"], 0.0))


if __name__ == "__main__":
    unittest.main()
