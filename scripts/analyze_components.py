"""Read-only static mapping evidence; does not construct an emulator boot plan."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

MARKER = 0xAAAAFFFF
INPUTS = Path("/firmware")
OUTPUTS = Path("/workspace")


def child(parent, name):
    if not name or Path(name).name != name or name in {".", ".."}:
        raise ValueError("Expected a single filename or directory name.")
    path = parent / name
    if path.is_symlink():
        raise ValueError("Symbolic links are not accepted.")
    return path


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def header(data, offset=0):
    if offset < 0 or offset + 32 > len(data):
        return None
    words = struct.unpack_from("<8I", data, offset)
    zero, base, size, entry = words[:4]
    if zero != 0 or words[7] != MARKER or not size:
        return None
    return {"base": base, "declared_size": size, "entry": entry,
            "entry_in_range": base <= (entry & ~1) < base + size,
            "words": [f"0x{v:08x}" for v in words]}


def scan_raw(data, payload_offset):
    # Candidate header records, not validated raw mappings. Both storage
    # encodings are inspected separately; no unknown fields are interpreted.
    for encoding, blob in (("stored", data), ("inverted", data.translate(
            bytes.maketrans(bytes(range(256)), bytes(reversed(range(256))))))):
        marker = struct.pack("<I", MARKER)
        pos = payload_offset
        while True:
            hit = blob.find(marker, pos)
            if hit < 0:
                break
            pos = hit + 1
            start = hit - 28
            if start < payload_offset or (start - payload_offset) % 4:
                continue
            h = header(blob, start)
            if (h and h["entry_in_range"] and h["declared_size"] <= len(blob)
                    and h["base"] + h["declared_size"] <= 2**32):
                yield {"encoding": encoding, "file_offset": f"0x{start:x}",
                       "declared_extent_within_file": start + h["declared_size"] <= len(blob),
                       **h}


def analyze(source, extracted):
    manifest = json.loads((extracted / "manifest.json").read_text())
    if source.name != manifest["source"] or sha(source) != manifest["sha256"]:
        raise ValueError("Input and manifest do not match.")
    units = []
    for item in manifest["streams"]:
        path = child(extracted, item["file"])
        size = path.stat().st_size
        with path.open("rb") as f:
            h = header(f.read(32))
        if h is None:
            raise ValueError("An extracted component lacks a recognized 32-bit header.")
        expected = item["innerHeader"]
        if (size != item["unpackedSize"] or expected["wordBits"] != 32
                or any(h[key] != int(expected[field], 16) for key, field in (
                    ("base", "baseHex"), ("declared_size", "initializedSizeHex"),
                    ("entry", "entryHex")))):
            raise ValueError("Extracted component differs from manifest metadata.")
        units.append({"index": item["index"], "file": path.name, "sha256": sha(path),
                      "decoded_bytes": size, "declared_minus_decoded": h["declared_size"] - size,
                      "entry_within_decoded_bytes": 0 <= (h["entry"] & ~1) - h["base"] < size,
                      **h})
    overlaps = []
    for i, a in enumerate(units):
        for b in units[i+1:]:
            if max(a["base"], b["base"]) < min(a["base"] + a["declared_size"],
                                                b["base"] + b["declared_size"]):
                overlaps.append([a["index"], b["index"]])
    candidates = []
    for item in scan_raw(source.read_bytes(), int(manifest["payloadOffsetHex"], 16)):
        candidates.append(item)
        if len(candidates) >= 256:
            break
    return {"units": units, "overlapping_units": overlaps,
            "raw_header_candidates": candidates,
            "raw_scan_limit_reached": len(candidates) == 256,
            "boot_plan": "not established",
            "notes": ["Header values are observations, not verified startup state.",
                      "No padding, merging or guessing of loader/register values.",
                      "Raw marker hits require independent validation; may be false positives."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory")
    args = parser.parse_args()
    run = child(OUTPUTS, args.run_directory)
    extracted = child(run, "extracted")
    manifest = json.loads((extracted / "manifest.json").read_text())
    source = child(INPUTS, manifest["source"])
    report = analyze(source, extracted)
    # Exclusive creation avoids overwriting earlier evidence or following links.
    with (run / "mapping-evidence.json").open("x") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print("Private report: workspace/" + run.name + "/mapping-evidence.json")
    print("Components:", len(report["units"]))
    print("Overlapping pairs:", len(report["overlapping_units"]))
    print("Raw header candidates:", len(report["raw_header_candidates"]))
    print("Boot plan: not established")


if __name__ == "__main__":
    main()
