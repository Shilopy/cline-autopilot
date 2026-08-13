"""Tests for the rules validator (_autopilot/core/validator.py)."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from _autopilot.core import validator as v  # noqa: E402


class TestExtractSections(unittest.TestCase):
    def test_extracts_h2_sections(self):
        content = "# Title\n\n## Что\n\ntext\n\n## Пример\n"
        self.assertEqual(v.extract_sections(content), ["## Что", "## Пример"])

    def test_ignores_h3(self):
        content = "## Что\n### подраздел\n"
        self.assertEqual(v.extract_sections(content), ["## Что"])


class TestCheckRuleCompleteness(unittest.TestCase):
    def test_missing_section_reported(self):
        content = "# Rule\n\n## Что\n\nописание\n"
        errors = v.check_rule_completeness(content)
        self.assertTrue(any("## Почему" in e for e in errors))

    def test_full_rule_passes(self):
        content = (
            "# Rule\n\n"
            "## Что\n\n## Когда применять\n\n## Когда НЕ применять\n\n"
            "## Почему\n\n## Пример\n\n## Антипаттерн\n"
        )
        self.assertEqual(v.check_rule_completeness(content), [])

    def test_example_requires_antipattern(self):
        content = "# Rule\n\n## Что\n\n## Почему\n\n## Пример\n"
        errors = v.check_rule_completeness(content)
        self.assertTrue(any("Антипаттерн" in e for e in errors))


class TestValidate(unittest.TestCase):
    def test_empty_project_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            errors, warnings, reports = v.validate(Path(tmp))
            self.assertEqual((errors, warnings), (0, 0))
            self.assertEqual(reports, [])

    def test_missing_related_rule_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            rules = Path(tmp) / ".clinerules"
            (rules / "core").mkdir(parents=True)
            bad = rules / "core" / "broken.md"
            bad.write_text(
                "# Broken\n\n## Что\n\n## Когда применять\n\n## Когда НЕ применять\n\n"
                "## Почему\n\n## Пример\n\n## Антипаттерн\n\n"
                "## Связанные правила\n- `core/does-not-exist.md` — нет такого файла\n",
                encoding="utf-8",
            )
            errors, warnings, reports = v.validate(Path(tmp))
            self.assertGreater(errors, 0)
            self.assertIn("does-not-exist.md", reports[0]["errors"][0])


if __name__ == "__main__":
    unittest.main()
