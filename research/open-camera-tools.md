# T2.1 — Open Camera Firmware tool evaluation

## Upstream

- Repository: https://github.com/iampaulc/open-camera-firmware
- Reviewed revision: [11c055e](https://github.com/iampaulc/open-camera-firmware/tree/11c055e94252e436e557dbbf7b740ed6f30f57b6)
- Package version: 2.0.0
- License: MIT (upstream software; not a license to use third-party data).
- Requirements: Node.js >=18, no npm dependencies.

The upstream project provides format-specific binary inspection and processing.
Available operations and reliability vary by format. Upstream documentation
reports irreversible physical device failure despite successful integrity checks.
A successful CLI test is not evidence that any modified image is safe.

## Initial integration

A dedicated, opt-in Docker service uses Node.js 22 and fetches the exact upstream
revision during image build. No companion repositories are fetched, no third-party
source is committed here, and no upstream tests requiring real images are run.
The runtime has no network, host mounts or physical device mappings. It runs
without privileges and refuses startup without a seccomp filter. Only the help
command is enabled in this phase.

```sh
docker compose --profile tools build ocf
docker compose --profile tools run --rm -T ocf --help
```

If the runtime refuses execution, correct the isolation configuration; do not
disable the guard. On Linux, the default Docker seccomp profile normally suffices.

## Acceptance

- Existing development and inventory tests still pass.
- CLI starts and prints help with the isolation guard enabled.
- Processing commands are rejected.
- No proprietary inputs or outputs are required or published.

Actual format compatibility, processing correctness and runtime resource needs
remain unverified. The Node base image tag and OS packages are not digest-pinned.
Further review of source, data rights and isolated synthetic testing is required
before allowing input processing.

## Publication checks

CI checks indexed files for unexpected paths, large files and non-text content.
Before committing, review `git diff --cached` locally. If Python 3 is available,
also run `python3 scripts/check_repository.py`. CI runs after publication to
GitHub; it cannot prevent a mistaken push. The check cannot identify all private
or proprietary material embedded in text.
