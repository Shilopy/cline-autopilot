"""Tests for the stack scanner (_autopilot/core/scanner.py)."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from _autopilot.core import scanner as s  # noqa: E402


class TestDetectFromRequirements(unittest.TestCase):
    def test_detects_framework_db_testing(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "requirements.txt").write_text(
                "streamlit==1.40.0\npsycopg2-binary==2.9\npytest==8.0\n",
                encoding="utf-8",
            )
            result = s.detect_from_requirements_txt(project)
            self.assertIn("Streamlit", result["frameworks"])
            self.assertIn("PostgreSQL", result["databases"])
            self.assertIn("pytest", result["testing"])

    def test_empty_requirements(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "requirements.txt").write_text("", encoding="utf-8")
            result = s.detect_from_requirements_txt(project)
            for key in ("frameworks", "databases", "testing", "tools"):
                self.assertEqual(result[key], [])

    def test_missing_requirements(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = s.detect_from_requirements_txt(Path(tmp))
            self.assertEqual(result["frameworks"], [])


class TestDetectFromPackageJson(unittest.TestCase):
    def test_detects_js_frameworks(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "package.json").write_text(
                '{"dependencies": {"express": "^4.0.0", "pg": "^8.0.0"}}\n',
                encoding="utf-8",
            )
            result = s.detect_from_package_json(project)
            self.assertIn("Express.js", result["frameworks"])


if __name__ == "__main__":
    unittest.main()
