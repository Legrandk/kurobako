"""Synthetic tests: no vendor files or tools needed."""
import json
from pathlib import Path
import tempfile
import unittest
from lab import digest, select_input, run_command


class LabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.inputs = root / "inputs"
        self.catalog = root / "catalog"
        self.inputs.mkdir()
        entry = self.catalog / "sample" / "1.0"
        entry.mkdir(parents=True)
        self.source = self.inputs / "sample.bin"
        self.source.write_bytes(b"synthetic data")
        self.record = {"id": "sample-100", "body_id": "sample", "version": "1.0",
                       "update": {"size": self.source.stat().st_size,
                                  "sha256": digest(self.source)}}
        (entry / "firmware.json").write_text(json.dumps(self.record))

    def test_exact_match(self):
        source, record, sha = select_input(self.inputs, self.catalog)
        self.assertEqual(source, self.source)
        self.assertEqual(record, self.record)
        self.assertEqual(sha, digest(self.source))

    def test_changed_input(self):
        self.source.write_bytes(b"synthetic datb")
        with self.assertRaises(ValueError):
            select_input(self.inputs, self.catalog)

    def test_duplicate_input(self):
        duplicate = self.inputs / "copy.bin"
        duplicate.write_bytes(self.source.read_bytes())
        with self.assertRaises(ValueError):
            select_input(self.inputs, self.catalog)
        self.assertEqual(select_input(self.inputs, self.catalog, "sample.bin")[0], self.source)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            select_input(self.inputs, self.catalog, "../sample.bin")

    def test_symlink(self):
        link = self.inputs / "link.bin"
        link.symlink_to(self.source)
        with self.assertRaises(ValueError):
            select_input(self.inputs, self.catalog, "link.bin")

    def test_command_exit(self):
        log = Path(self.temp.name) / "test.log"
        result = run_command(["sh", "-c", "echo test; exit 2"], log, 5)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(log.read_text().strip(), "test")

    def test_timeout(self):
        log = Path(self.temp.name) / "timeout.log"
        result = run_command(["sleep", "3"], log, 0.1)
        self.assertTrue(result["timeout"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
