"""Local-only extraction and baseline emulation. Never creates an update image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from startup_compare import run_comparison

INPUTS = Path("/firmware")
OUTPUTS = Path("/workspace")
CATALOG = Path("/opt/reference/firmware")
OCF = "/opt/ocf/open-camera-firmware.mjs"
EMULATOR = "/opt/emulator/bin/fujimod-emulator"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def mount_options(target):
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        fields = line.split()
        if fields[4] == target:
            return set(fields[5].split(","))
    raise RuntimeError(f"Missing mount: {target}")


def sandbox():
    status = dict(line.split(":", 1) for line in
                  Path("/proc/self/status").read_text().splitlines() if ":" in line)
    if (os.getuid() == 0 or int(status["CapEff"].strip(), 16) != 0
            or status["NoNewPrivs"].strip() != "1"
            or status["Seccomp"].strip() != "2"):
        raise RuntimeError("Sandbox protections missing; no tools executed.")
    if ("ro" not in mount_options("/") or "ro" not in mount_options("/firmware")
            or "rw" not in mount_options("/workspace")
            or Path("/var/run/docker.sock").exists()):
        raise RuntimeError("Unexpected mounts; no tools executed.")
    for interface in Path("/sys/class/net").iterdir():
        if interface.name != "lo" and int((interface / "flags").read_text(), 16) & 1:
            raise RuntimeError("External network interface is active.")


def records(catalog):
    result = []
    for path in sorted(catalog.glob("*/*/firmware.json")):
        record = json.loads(path.read_text())
        update = record.get("update")
        if isinstance(update, dict) and update.get("sha256") and update.get("size"):
            result.append(record)
    return result


def select_input(directory, catalog, filename=None):
    if filename is not None and (not filename or Path(filename).name != filename
                                 or filename in {".", ".."}):
        raise ValueError("Provide a filename, not a path.")
    choices = [directory / filename] if filename else sorted(directory.iterdir())
    entries = records(catalog)
    by_size = {}
    for entry in entries:
        by_size.setdefault(entry["update"]["size"], []).append(entry)
    matches = []
    for path in choices:
        if path.is_symlink() or not path.is_file():
            continue
        candidates = by_size.get(path.stat().st_size, [])
        if not candidates:
            continue
        sha = digest(path)
        matches.extend((path, entry, sha) for entry in candidates
                       if entry["update"]["sha256"] == sha)
    if len(matches) != 1:
        raise ValueError(f"Expected one exact catalog match; found {len(matches)}. "
                         "Select a single known input filename or review catalog support locally.")
    return matches[0]


def run_command(args, log, timeout):
    with log.open("xb") as stream:
        try:
            completed = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT,
                                       stdin=subprocess.DEVNULL, timeout=timeout, check=False)
            return {"exit_code": completed.returncode, "log": log.name}
        except subprocess.TimeoutExpired:
            return {"exit_code": None, "timeout": True, "log": log.name}
        except OSError as exc:
            stream.write(str(exc).encode())
            return {"exit_code": None, "error": "process start failed", "log": log.name}


def experiment(filename=None):
    sandbox()
    source, record, original_sha = select_input(INPUTS, CATALOG, filename)
    os.umask(0o077)
    out = Path(tempfile.mkdtemp(prefix="run-", dir=OUTPUTS))
    report = {"input": source.name, "sha256": original_sha, "catalog": record["id"],
              "stages": {}, "physical_device_testing": "not permitted",
              "modification": "blocked pending verified baseline"}
    print(f"Private output: workspace/{out.name}", flush=True)
    try:
        stages = report["stages"]
        stages["info"] = run_command(["node", OCF, "info", str(source)],
                                     out / "info.log", 120)
        if stages["info"]["exit_code"] == 0:
            stages["extract"] = run_command(["node", OCF, "unpack", str(source),
                                              str(out / "extracted")],
                                             out / "extract.log", 300)
            files = sorted((out / "extracted").glob("*.bin"))
            files = [p for p in files if p.is_file() and not p.is_symlink()]
            stages["extract"]["binary_count"] = len(files)
            stages["extract"]["components"] = [
                {"file": p.name, "size": p.stat().st_size, "sha256": digest(p)}
                for p in files if p.is_file() and not p.is_symlink()
            ]
        else:
            stages["extract"] = {"status": "blocked by inspection"}
        description = {"body": record["body_id"], "firmware": record["version"],
                       "firmware_files": {"update": str(source)}}
        (out / "camera.json").write_text(json.dumps(description, indent=2))
        screenshot = out / "baseline.png"
        stages["baseline"] = run_command(
            [EMULATOR, "boot", "--camera", str(out / "camera.json"),
             "--wall-seconds", "120", "--instruction-limit", "500000000",
             "--screenshot", str(screenshot)], out / "baseline.log", 180)
        # A screenshot and a successful exit are evidence to review, not proof
        # of a functional camera or safe deployment.
        stages["baseline"]["screenshot"] = screenshot.is_file() and not screenshot.is_symlink() and screenshot.stat().st_size > 8
        report["baseline_review"] = (
            "manual review required" if stages["baseline"]["exit_code"] == 0
            and stages["baseline"]["screenshot"] else "not established")
    finally:
        report["input_unchanged"] = digest(source) == original_sha
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Inspection:", report["stages"].get("info", {}).get("exit_code"))
        print("Extraction:", report["stages"].get("extract", {}).get("exit_code"))
        print("Emulator:", report["stages"].get("baseline", {}).get("exit_code"))
        print("Original unchanged:", report["input_unchanged"])
        print("Review private report.json and logs; no update image was created.")
    extraction = report["stages"].get("extract", {})
    return 0 if (report["input_unchanged"] and extraction.get("exit_code") == 0
                 and extraction.get("binary_count", 0) > 0
                 and report.get("baseline_review") == "manual review required") else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", nargs="?")
    parser.add_argument("--compare", metavar="RUN_DIRECTORY")
    args = parser.parse_args()
    try:
        if args.compare:
            if args.filename:
                parser.error("--compare cannot be combined with a filename")
            sandbox()
            os.umask(0o077)
            return run_comparison(INPUTS, OUTPUTS, CATALOG, args.compare)
        return experiment(args.filename)
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"Stopped: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
