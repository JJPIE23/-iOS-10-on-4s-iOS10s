import plistlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from ipsw_audit import compare, inspect_ipsw

def make_ipsw(path: Path, version: str, build: str, board: str):
    manifest = {
        "ProductVersion": version,
        "ProductBuildVersion": build,
        "BuildIdentities": [{
            "Info": {
                "DeviceClass": board,
                "Variant": "Customer Upgrade Install",
                "RestoreBehavior": "Update",
                "ApChipID": 0x8940,
                "ApBoardID": 0x08
            }
        }]
    }
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("BuildManifest.plist", plistlib.dumps(manifest))
        archive.writestr("Restore.plist", plistlib.dumps({}))
        archive.writestr("kernelcache.release.test", b"kernel-placeholder")
        archive.writestr("058-00000-001.dmg", b"dmg-placeholder")

class IPSWAuditTests(unittest.TestCase):
    def test_base_and_donor_manifest_comparison(self):
        with tempfile.TemporaryDirectory() as temp:
            base_path = Path(temp) / "base.ipsw"
            donor_path = Path(temp) / "donor.ipsw"
            make_ipsw(base_path, "9.3.6", "13G37", "n94ap")
            make_ipsw(donor_path, "10.3.3", "14G60", "n42ap")
            base = inspect_ipsw(base_path)
            donor = inspect_ipsw(donor_path)
            result = compare(base, donor)
            self.assertTrue(result["base_has_target_identity"])
            self.assertTrue(result["base_version_matches"])
            self.assertTrue(result["donor_is_ios10"])
            self.assertFalse(result["donor_has_target_identity"])
            self.assertTrue(result["metadata_checks_pass"])
            self.assertFalse(result["bootable_image_ready"])

    def test_rejects_non_zip_input(self):
        with tempfile.TemporaryDirectory() as temp:
            file_path = Path(temp) / "not.ipsw"
            file_path.write_bytes(b"not a zip")
            with self.assertRaises(ValueError):
                inspect_ipsw(file_path)

    def test_missing_target_base_blocks(self):
        with tempfile.TemporaryDirectory() as temp:
            base_path = Path(temp) / "base.ipsw"
            donor_path = Path(temp) / "donor.ipsw"
            make_ipsw(base_path, "9.3.6", "13G37", "n42ap")
            make_ipsw(donor_path, "10.3.3", "14G60", "n42ap")
            result = compare(inspect_ipsw(base_path), inspect_ipsw(donor_path))
            self.assertFalse(result["metadata_checks_pass"])
            self.assertTrue(any("n94ap" in item for item in result["blockers"]))

if __name__ == "__main__":
    unittest.main()
