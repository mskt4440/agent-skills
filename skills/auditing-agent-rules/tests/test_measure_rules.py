import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import measure_rules as mr

GIT = "# Git\n\n## Working Directory\n\ntext\n\n## Cherry-pick\n\ntext\n"
SHELL = "# Shell\n\n## Working Directory\n\ntext\n\n## Output (ASCII-only)\n\n### Markers\n\ntext\n"


def claude(stamp, *blocks):
    return json.dumps({"type": "assistant", "timestamp": stamp, "message": {"content": blocks}})


class MeasureRulesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "git.md").write_text(GIT)
        (self.root / "shell.md").write_text(SHELL)
        self.rows, self.lookup = mr.load_rules(self.root)

    def cited(self, text):
        return list(mr.cited_sections(text, self.lookup))

    def test_sizes_add_up_to_the_files(self):
        self.assertEqual(sum(size for _, size in self.rows), len((GIT + SHELL).encode()))

    def test_citation_forms(self):
        self.assertEqual(self.cited("Ref: git.md#Cherry-pick, shell.md#Output (ASCII-only)"),
                         [("git", "Cherry-pick"), ("shell", "Output (ASCII-only)")])
        self.assertEqual(self.cited("Ref: shell.md#Output, x"), [("shell", "Output (ASCII-only)")])
        self.assertEqual(self.cited("Ref: shell.md#Markers"), [("shell", "Output (ASCII-only)")])

    def test_unknown_and_ambiguous_headings_are_unmatched(self):
        self.assertEqual(self.cited("Ref: git.md#Retired"), [None])
        self.assertEqual(self.cited("Ref: AGENTS.md#Working Directory"), [None])
        self.assertEqual(self.cited("Ref: AGENTS.md#Cherry-pick"), [("git", "Cherry-pick")])
        self.assertEqual(self.cited("Ref: README.md#Cherry-pick"), [])

    def test_scan_of_both_clients(self):
        log = self.root / "a.jsonl"
        log.write_text("\n".join([
            claude("2026-01-01T00:00:00Z", {"type": "text", "text": "git.md#Cherry-pick"}),
            claude("2026-02-01T00:00:00Z", {"type": "text", "text": "git.md#Cherry-pick"},
                   {"type": "tool_use", "input": {"command": "git cherry-pick x"}}),
            "broken"]))
        codex = self.root / "b.jsonl"
        codex.write_text("\n".join(json.dumps(
            {"type": "response_item", "timestamp": "2026-02-02T00:00:00Z", "payload": p}) for p in (
            {"type": "message", "role": "assistant", "content": [{"text": "AGENTS.md#Cherry-pick"}]},
            {"type": "custom_tool_call", "input": "git cherry-pick y"})))
        result = mr.scan([log, codex], self.lookup,
                         mr.parse_situations(["pick=git cherry-pick"]), "2026-01-15")
        self.assertEqual(result["cites"][("git", "Cherry-pick")], 2)
        self.assertEqual(result["sessions"][("git", "Cherry-pick")], 2)
        self.assertEqual(result["situations"]["pick"], 2)
        self.assertEqual(result["period"], ["2026-02-01", "2026-02-02"])


if __name__ == "__main__":
    unittest.main()
