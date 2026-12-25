"""Identify a locally acquired research binary without modifying it."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

FIRMWARE_DIR = Path("/firmware")


def sample_path(filename: str) -> Path:
    if filename in {"", ".", ".."} or Path(filename).name != filename:
        raise ValueError("Provide a filename inside /firmware, not a path.")
    return FIRMWARE_DIR / filename


def inventory(path: Path, expected_sha256: str | None = None) -> dict:
    if expected_sha256 is not None:
        if not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha256):
            raise ValueError("Expected SHA-256 must contain exactly 64 hex digits.")
        expected_sha256 = expected_sha256.lower()

    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Research input must be a regular file, not a symlink.")

    sha256 = hashlib.sha256()
    sha1 = hashlib.sha1(usedforsecurity=False)
    size = 0
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            size += len(chunk)
            sha256.update(chunk)
            sha1.update(chunk)
    if size == 0:
        raise ValueError("Research input is empty.")
    digest = sha256.hexdigest()
    return {
        "filename": path.name,
        "size_bytes": size,
        "sha1": sha1.hexdigest(),
        "sha256": digest,
        "expected_sha256": expected_sha256,
        "checksum_status": (
            "recorded_unverified" if expected_sha256 is None
            else "match" if digest == expected_sha256
            else "mismatch"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", help="Local research filename within /firmware")
    parser.add_argument("--expected-sha256", help="Independently trusted reference digest")
    args = parser.parse_args()
    try:
        result = inventory(sample_path(args.filename), args.expected_sha256)
    except (OSError, ValueError) as exc:
        print(f"Firmware inventory failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["checksum_status"] == "mismatch" else 0


if __name__ == "__main__":
    raise SystemExit(main())
