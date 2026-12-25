"""Compare local raw mapping candidates with upstream reference digests.

Only exact byte equality is corroborated. Relative offsets and matching
headers are hypotheses; no boot configuration or update is produced.
"""
import hashlib
import json
from pathlib import Path


def checked_child(parent, name):
    if not name or Path(name).name != name or name in {".", ".."}:
        raise ValueError("Expected a single filename or directory name.")
    path = parent / name
    if path.is_symlink():
        raise ValueError("Symbolic links are not accepted.")
    return path


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def raw_references(catalog):
    for path in sorted(catalog.glob("*/*/application-startup.generated.json")):
        record = json.loads(path.read_text())
        flash = record.get("flash", {})
        if not isinstance(flash.get("dat_offset"), int):
            continue
        images = [i for i in record.get("images", [])
                  if i.get("encoding") == "raw"]
        yield record, flash["dat_offset"], images


def compare(source, evidence, catalog):
    data = source.read_bytes()
    inverted = data.translate(bytes(range(255, -1, -1)))
    candidates = []
    for candidate in evidence["raw_header_candidates"]:
        offset = int(candidate["file_offset"], 16)
        size = candidate["declared_size"]
        encoding = candidate["encoding"]
        if encoding not in {"stored", "inverted"}:
            raise ValueError("Unknown storage encoding.")
        blob = inverted if encoding == "inverted" else data
        if not (size > 0 and 0 <= offset <= len(blob) - size):
            continue
        digest = hashlib.sha256(memoryview(blob)[offset:offset+size]).hexdigest()
        result = {"offset": candidate["file_offset"], "encoding": encoding,
                  "base": candidate["base"], "entry": candidate["entry"],
                  "size": size, "sha256": digest, "references": []}
        for ref, flash_offset, images in raw_references(catalog):
            for anchor in images:
                if anchor.get("address") != candidate["base"] or anchor.get("size") != size:
                    continue
                # A common anchor suggests a relative-layout comparison only.
                # This does not establish a bank boundary or runtime placement.
                delta = offset - anchor["dat_offset"]
                matched = []
                checked = 0
                for image in images:
                    start = image["dat_offset"] + delta
                    length = image["size"]
                    if not (length > 0 and 0 <= start <= len(blob) - length):
                        continue
                    checked += 1
                    h = hashlib.sha256(memoryview(blob)[start:start+length]).hexdigest()
                    if h == image["sha256"]:
                        matched.append({"offset": f"0x{start:x}", "size": length,
                                        "reference_address": image["address"],
                                        "sha256": h})
                result["references"].append({
                    "reference": ref["firmware_id"],
                    "anchor_exact": digest == anchor["sha256"],
                    "reference_flash_offset": flash_offset,
                    "relative_offset_delta": delta,
                    "raw_ranges_checked": checked,
                    "exact_matches": matched})
        candidates.append(result)
    return {
        "input_sha256": hashlib.sha256(data).hexdigest(),
        "candidates": candidates,
        "distinct_candidate_digests": len({c["sha256"] for c in candidates}),
        "exact_anchor_matches": sum(r["anchor_exact"] for c in candidates for r in c["references"]),
        "exact_reference_ranges": sum(len(r["exact_matches"]) for c in candidates for r in c["references"]),
        "boot_plan": "not established",
        "notes": ["Exact hashes establish byte equality, not runtime equivalence.",
                  "Relative offsets are hypotheses only; no mapping is inferred.",
                  "Startup registers, handoff, bank selection and hardware remain unverified."]}


def run_comparison(inputs, outputs, catalog, run_directory):
    run = checked_child(outputs, run_directory)
    extracted = checked_child(run, "extracted")
    manifest = json.loads(checked_child(extracted, "manifest.json").read_text())
    source = checked_child(inputs, manifest["source"])
    if file_hash(source) != manifest["sha256"]:
        raise ValueError("Input and manifest do not match.")
    evidence = json.loads(checked_child(run, "mapping-evidence.json").read_text())
    result = compare(source, evidence, catalog)
    if result["input_sha256"] != manifest["sha256"]:
        raise ValueError("Input changed during comparison.")
    with (run / "startup-comparison.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print("Private report: workspace/" + run.name + "/startup-comparison.json")
    print("Candidate digests:", result["distinct_candidate_digests"])
    print("Exact anchor matches:", result["exact_anchor_matches"])
    print("Exact reference ranges:", result["exact_reference_ranges"])
    print("Boot plan: not established")
    return 0
