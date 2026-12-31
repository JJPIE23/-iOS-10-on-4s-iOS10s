import plistlib
import unittest

from firmware_manifest import parse_manifest

class ManifestTests(unittest.TestCase):
    def test_extracts_n94ap_identity(self):
        value = {
            "ProductVersion": "9.3.6",
            "ProductBuildVersion": "13G37",
            "BuildIdentities": [
                {"Info": {"DeviceClass": "n94ap", "Variant": "Customer Upgrade Install",
                          "RestoreBehavior": "Update", "ApChipID": 0x8940, "ApBoardID": 0x08}}
            ]
        }
        result = parse_manifest(plistlib.dumps(value))
        self.assertEqual(result["product_version"], "9.3.6")
        self.assertEqual(result["product_build_version"], "13G37")
        self.assertEqual(result["build_identities"][0]["device_class"], "n94ap")
        self.assertEqual(result["build_identities"][0]["ap_chip_id"], str(0x8940))

    def test_rejects_non_dictionary_root(self):
        with self.assertRaises(ValueError):
            parse_manifest(plistlib.dumps(["not", "a", "dictionary"]))

    def test_rejects_invalid_build_identity_list(self):
        with self.assertRaises(ValueError):
            parse_manifest(plistlib.dumps({"BuildIdentities": "invalid"}))

if __name__ == "__main__":
    unittest.main()
