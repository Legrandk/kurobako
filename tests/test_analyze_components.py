import sys
import struct
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_components import header, scan_raw, child


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.data = struct.pack("<8I", 0, 0x1000, 64, 0x1010, 0, 0, 0, 0xAAAAFFFF) + bytes(32)

    def test_header(self):
        self.assertEqual(header(self.data)["base"], 0x1000)
        self.assertTrue(header(self.data)["entry_in_range"])

    def test_short_header(self):
        self.assertIsNone(header(self.data[:20]))

    def test_raw_scan(self):
        self.assertEqual(len(list(scan_raw(self.data, 0))), 1)

    def test_inverted_scan(self):
        data = bytes(x ^ 255 for x in self.data)
        self.assertEqual(list(scan_raw(data, 0))[0]["encoding"], "inverted")

    def test_traversal(self):
        with self.assertRaises(ValueError):
            child(Path("/tmp"), "../test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
