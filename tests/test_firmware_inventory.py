"""Inventory tests use synthetic files only; no proprietary binary is needed."""

import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from firmware_inventory import inventory, sample_path


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.bin"
        self.payload = b"synthetic test data only"
        self.path.write_bytes(self.payload)

    def test_inventory(self):
        result = inventory(self.path)
        self.assertEqual(result["size_bytes"], len(self.payload))
        self.assertEqual(result["sha256"], hashlib.sha256(self.payload).hexdigest())
        self.assertEqual(result["checksum_status"], "recorded_unverified")
        self.assertEqual(result["sha1"], hashlib.sha1(self.payload, usedforsecurity=False).hexdigest())
        self.assertEqual(self.path.read_bytes(), self.payload)

    def test_match(self):
        self.assertEqual(inventory(self.path, hashlib.sha256(self.payload).hexdigest().upper())["checksum_status"], "match")

    def test_mismatch(self):
        self.assertEqual(inventory(self.path, "0" * 64)["checksum_status"], "mismatch")

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            inventory(self.path, "not-a-hash")

    def test_empty_file(self):
        self.path.write_bytes(b"")
        with self.assertRaises(ValueError):
            inventory(self.path)

    def test_sample_path(self):
        self.assertEqual(sample_path("sample.bin"), Path("/firmware/sample.bin"))
        for name in ("", ".", "..", "../sample.bin", "/tmp/sample.bin"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                sample_path(name)

    def test_missing_file(self):
        self.path.unlink()
        with self.assertRaises(FileNotFoundError):
            inventory(self.path)

    def test_symlink(self):
        target = self.path.with_name("target")
        self.path.rename(target)
        self.path.symlink_to(target)
        with self.assertRaises(ValueError):
            inventory(self.path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
