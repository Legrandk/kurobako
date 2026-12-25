# Simplified research workflow

## Run the local experiment

On an x86-64 Docker host, place a legally usable input in the ignored input
directory, then run from the project root:

```sh
sh scripts/run_lab.sh
```

If several inputs match the reference catalog, pass the desired filename as
the sole argument. No device connection, uploading or manual tool installation
is required. Builds require network access; experiments run offline.

The runner requests the official Moby 24.0.6 syscall profile explicitly, checks
its Git blob hash and refuses execution if the kernel does not apply the filter.
It selects the input by exact size and SHA-256 from the upstream catalog,
inspects and extracts into a new private workspace directory, and attempts a
bounded stock emulation. See the local report and logs. A nonzero exit indicates
an incomplete experiment, not permission to bypass checks.

## Dependencies

- [Open Camera Firmware](https://github.com/iampaulc/open-camera-firmware/tree/11c055e94252e436e557dbbf7b740ed6f30f57b6),
  MIT, revision pinned, no npm dependencies.
- [OpenFugaku Tools](https://github.com/openfugaku/openfugaku-tools/releases/tag/build-dc3701974e5c6c921ffda8bbab19028aec10773e),
  GPL-2.0, prebuilt Linux x64 CLI, archive SHA-256 verified against release metadata.
- [Moby syscall profile](https://github.com/moby/moby/blob/v24.0.6/profiles/seccomp/default.json),
  Apache-2.0, downloaded to a temporary host file, not vendored.

No companion repositories, proprietary data or third-party binaries are committed.
The upstream release and catalog are fetched during image construction. The
Ubuntu base tag and apt packages are not digest-pinned.

## Milestones

| Stage | Acceptance criteria |
| --- | --- |
| Extract | Exact catalog identity, nonempty extracted components, original unchanged. |
| Emulate | A reproducible stock run reaches a visually verified working screen. |
| First change | One identified, reversible change demonstrated in the emulator against the stock baseline. |
| Feature development | Changes verified independently through repeatable regressions. |
| Safety | No physical testing in this scope. Any future proposal requires verified recovery, legal permission and independent safety evidence. |

The initial implementation deliberately stops at the stock baseline. Catalog
identity alone is not proof of runnable hardware or startup definitions.
The upstream emulator validates input identity; modified-image support must
be established rather than bypassing integrity checks. No speculative offsets,
patches, generated update images or physical deployment commands are provided.

All reports, logs, screenshots and extracted components stay in the ignored
workspace. Review staged content before pushing; ignore rules are not a
guarantee against accidental disclosure.

## Inspect extracted mappings

After extraction, the development image can inspect a previous run without
rebuilding the upstream tools or re-extracting data:

```sh
docker compose build dev
docker compose run --rm -T dev python /opt/kurobako/scripts/analyze_components.py RUN_DIRECTORY
```

Replace RUN_DIRECTORY with the local run directory basename. This generates
an exclusive private mapping-evidence.json report. Header-derived ranges and
raw marker candidates are not a validated application startup plan. Overlapping
units remain separate and missing bytes are not fabricated.

## Compare startup candidates with the reference catalog

After collecting mapping evidence, run `sh scripts/run_lab.sh --compare RUN_DIRECTORY`.
The existing lab checks candidate hashes against published raw-image digests
and tests relative file offsets. Only exact byte matches count as corroboration;
no addresses or startup state are copied into an executable plan. The private
`startup-comparison.json` report distinguishes matching bytes from unverified
layout hypotheses.
