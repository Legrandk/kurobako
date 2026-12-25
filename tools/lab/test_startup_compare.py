"""Synthetic reference comparisons, without third-party binaries."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from startup_compare import compare


class StartupComparisonTests(unittest.TestCase):
    def test_exact_anchor_and_relative_range(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "input.bin"
            source.write_bytes(b"abcdEFGHijklMNOP")
            catalog = root / "catalog"
            record_dir = catalog / "sample" / "1"
            record_dir.mkdir(parents=True)
            hash_bytes = lambda b: hashlib.sha256(b).hexdigest()
            record = {"firmware_id": "sample-1", "flash": {"dat_offset": 0},
                      "images": [
                          {"address": 4096, "size": 4, "dat_offset": 0,
                           "encoding": "raw", "sha256": hash_bytes(b"EFGH")},
                          {"address": 8192, "size": 4, "dat_offset": 8,
                           "encoding": "raw", "sha256": hash_bytes(b"MNOP")}]}
            (record_dir / "application-startup.generated.json").write_text(json.dumps(record))
            evidence = {"raw_header_candidates": [
                {"file_offset": "0x4", "encoding": "stored", "base": 4096,
                 "entry": 4096, "declared_size": 4}]}
            report = compare(source, evidence, catalog)
            self.assertEqual(report["exact_anchor_matches"], 1)
            self.assertEqual(report["exact_reference_ranges"], 2)
            self.assertEqual(report["boot_plan"], "not established")
            source.write_bytes(b"abcdXXXXijklMNOP")
            report = compare(source, evidence, catalog)
            self.assertEqual(report["exact_anchor_matches"], 0)
            self.assertEqual(report["exact_reference_ranges"], 1)

    def test_inverted_and_out_of_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "input.bin"
            source.write_bytes(bytes(x ^ 255 for x in b"abcd"))
            evidence = {"raw_header_candidates": [
                {"file_offset": "0x0", "encoding": "inverted", "base": 0,
                 "entry": 0, "declared_size": 4},
                {"file_offset": "0x3", "encoding": "inverted", "base": 0,
                 "entry": 0, "declared_size": 4}]}
            report = compare(source, evidence, root)
            self.assertEqual(len(report["candidates"]), 1)
            self.assertEqual(report["candidates"][0]["sha256"], hashlib.sha256(b"abcd").hexdigest())


if __name__ == "__main__":
    unittest.main(verbosity=2)
