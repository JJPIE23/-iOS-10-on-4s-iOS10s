import struct
import unittest

from kernel_inspector import MachOError, parse_file

def make_macho32():
    endian = "<"
    header = struct.pack(endian + "IiiIIII", 0xFEEDFACE, 12, 9, 2, 1, 56, 0)
    seg = struct.pack(endian + "II16sIIIIIIII", 1, 56, b"__TEXT\0", 0x1000,
                      0x1000, 84, 16, 7, 5, 0, 0)
    return header + seg + b"\0" * 16

class InspectorTests(unittest.TestCase):
    def test_parse_arm32_macho(self):
        parsed = parse_file(make_macho32())[0]
        self.assertEqual(parsed.cpu_type, 12)
        self.assertFalse(parsed.is_64)
        self.assertEqual(parsed.segments[0].name, "__TEXT")
        self.assertEqual(parsed.segments[0].fileoff, 84)
        self.assertEqual(parsed.segments[0].flags, 0)

    def test_bad_magic_rejected(self):
        with self.assertRaises(MachOError):
            parse_file(b"not a Mach-O")

    def test_truncated_header_rejected(self):
        with self.assertRaises(MachOError):
            parse_file(b"\xce\xfa\xed\xfe" + b"\0" * 5)

if __name__ == "__main__":
    unittest.main()
