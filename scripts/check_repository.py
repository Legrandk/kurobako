"""Check the Git index for unexpected private or binary artefacts.

A precaution, not a copyright or secret scanner. Run before pushing as well
as in CI. Do not print rejected file names or contents in CI logs.
"""
import subprocess
from pathlib import PurePosixPath

PLACEHOLDERS = {"firmware/.gitignore", "workspace/.gitignore"}
ROOT_FILES = {".gitignore", ".dockerignore", "Dockerfile", "LICENSE",
              "README.md", "compose.yaml"}
SOURCE_DIRS = {"scripts", "tests", "research", "tools", ".github"}
TEXT_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".sh", ".json", ".txt"}
MAX_BYTES = 256 * 1024


def git(*args):
    return subprocess.check_output(["git", *args])


def allowed(path):
    p = PurePosixPath(path)
    if path in ROOT_FILES or path in PLACEHOLDERS:
        return True
    return (len(p.parts) > 1 and p.parts[0] in SOURCE_DIRS
            and (p.suffix in TEXT_SUFFIXES or p.name in
                 {"Dockerfile", ".dockerignore", ".gitignore"}))


def main():
    rejected = 0
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        meta, raw_path = entry.split(b"\t", 1)
        mode, oid, stage = meta.decode("ascii").split()
        path = raw_path.decode("utf-8", errors="surrogateescape")
        if (stage != "0" or mode not in {"100644", "100755"}
                or not allowed(path)
                or int(git("cat-file", "-s", oid)) > MAX_BYTES):
            rejected += 1
            continue
        data = git("cat-file", "blob", oid)
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            rejected += 1
            continue
        if b"\x00" in data or data.startswith(b"version https://git-lfs.github.com/spec/v1"):
            rejected += 1
    if rejected:
        raise SystemExit(f"Repository policy rejected {rejected} index entries. Review locally.")
    print("Repository index policy: OK")


if __name__ == "__main__":
    main()
