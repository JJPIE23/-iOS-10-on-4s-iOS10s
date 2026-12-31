import json
import tempfile
import unittest
from pathlib import Path

from validate_project import ROOT, validate

class ConfigValidationTests(unittest.TestCase):
    def test_repository_profile_is_valid(self):
        self.assertEqual(validate(ROOT), [])

    def test_detects_budget_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "config").mkdir()
            for name in ("n94ap.json", "memory-budget.json"):
                source = ROOT / "config" / name
                (root / "config" / name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
            budget_path = root / "config" / "memory-budget.json"
            budget = json.loads(budget_path.read_text(encoding="utf-8"))
            budget["allocations_mb"]["foreground_app_heap"] = 196
            budget_path.write_text(json.dumps(budget), encoding="utf-8")
            self.assertTrue(any("sum to" in error for error in validate(root)))

if __name__ == "__main__":
    unittest.main()
