import unittest

from ioreg_audit import audit

class IORegistryAuditTests(unittest.TestCase):
    def test_reports_text_match_without_claiming_verification(self):
        targets = {"subsystems": {"touch": ["AppleMultitouchSPI", "OtherDriver"]}}
        result = audit("+-o AppleMultitouchSPI <class AppleMultitouchSPI>", targets)
        touch = result["subsystems"]["touch"]
        self.assertEqual(touch["present_in_dump"], ["AppleMultitouchSPI"])
        self.assertEqual(touch["not_present_in_dump"], ["OtherDriver"])
        self.assertIn("not proof", result["warning"])

if __name__ == "__main__":
    unittest.main()
