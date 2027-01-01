import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from overlay_stager import OverlayError, stage

class OverlayStagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.donor = self.root / "donor"
        self.donor.mkdir()
        self.output = self.root / "overlay"
        (self.donor / "System/Library/Frameworks").mkdir(parents=True)
        self.source = self.donor / "System/Library/Frameworks/Test.framework"
        self.source.write_bytes(b"test-framework-payload")
        digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.manifest = {
            "project": "iOS10s",
            "target_board": "n94ap",
            "operations": [{
                "type": "copy_file",
                "source": "System/Library/Frameworks/Test.framework",
                "destination": "System/Library/Frameworks/Test.framework",
                "sha256": digest,
                "reviewed": True,
                "compatibility_report": "Manual ABI review report TEST-001"
            }]
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_stages_verified_copy_to_separate_overlay(self):
        report = stage(self.manifest, self.donor, self.output)
        staged = self.output / "System/Library/Frameworks/Test.framework"
        self.assertEqual(staged.read_bytes(), self.source.read_bytes())
        self.assertEqual(report["staged_file_count"], 1)
        self.assertFalse(report["bootable_image_created"])
        self.assertTrue((self.output / "iOS10s-overlay-report.json").is_file())

    def test_requires_reviewed_operation(self):
        self.manifest["operations"][0]["reviewed"] = False
        with self.assertRaises(OverlayError):
            stage(self.manifest, self.donor, self.output)

    def test_rejects_path_traversal(self):
        self.manifest["operations"][0]["destination"] = "../../boot/kernel"
        with self.assertRaises(OverlayError):
            stage(self.manifest, self.donor, self.output)

    def test_rejects_kernel_destination(self):
        self.manifest["operations"][0]["destination"] = "System/Library/Kernels/kernel"
        with self.assertRaises(OverlayError):
            stage(self.manifest, self.donor, self.output)

    def test_rejects_hash_mismatch(self):
        self.manifest["operations"][0]["sha256"] = "0" * 64
        with self.assertRaises(OverlayError):
            stage(self.manifest, self.donor, self.output)

    def test_rejects_empty_manifest(self):
        self.manifest["operations"] = []
        with self.assertRaises(OverlayError):
            stage(self.manifest, self.donor, self.output)

if __name__ == "__main__":
    unittest.main()
