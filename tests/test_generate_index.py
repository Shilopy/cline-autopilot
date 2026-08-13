"""Tests for RULES_INDEX generator (tools/generate_rules_index.py)."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import generate_rules_index as g  # noqa: E402


class TestGenerateIndex(unittest.TestCase):
    def test_generates_index_with_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            rules = project / ".clinerules"
            (rules / "core").mkdir(parents=True)
            (rules / "base.md").write_text("# Базовые правила\n", encoding="utf-8")
            (rules / "core" / "error-handling.md").write_text(
                "# Обработка ошибок\n", encoding="utf-8"
            )

            result = g.generate_index(project)

            self.assertTrue(result["ok"])
            self.assertGreater(result["rules"], 0)

            index = (project / "RULES_INDEX.md").read_text(encoding="utf-8")
            self.assertIn("base.md", index)
            self.assertIn("error-handling.md", index)

    def test_missing_rules_dir_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".clinerules").mkdir()
            result = g.generate_index(project)
            self.assertTrue(result["ok"])
            self.assertEqual(result["rules"], 0)


if __name__ == "__main__":
    unittest.main()
