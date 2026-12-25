#!/bin/sh
# One local run; do not attach a physical device.
set -eu
umask 077
cd "$(dirname "$0")/.."
root="$(pwd -P)"
if [ "$#" -gt 2 ] || { [ "$#" -eq 2 ] && [ "$1" != "--compare" ]; }; then
    echo "Usage: sh scripts/run_lab.sh [input-filename] | --compare RUN_DIRECTORY" >&2
    exit 2
fi
if [ ! -d firmware ] || [ -L firmware ] || [ ! -d workspace ] || [ -L workspace ]; then
    echo "Expected real firmware and workspace directories at repository root." >&2
    exit 1
fi

# Docker 24's CLI accepts an explicit profile file even when the daemon's
# default is unconfined. Verify the official Moby v24.0.6 Git blob before use.
profile="$(mktemp "${TMPDIR:-/tmp}/kurobako-seccomp.XXXXXX")"
trap 'rm -f "$profile"' EXIT HUP INT TERM
curl -fsSL --retry 3 https://raw.githubusercontent.com/moby/moby/v24.0.6/profiles/seccomp/default.json -o "$profile"
test "$(git hash-object "$profile")" = cf785ef2c0ddb17e539c2443857cc665b4cfa917 || {
    echo "Seccomp profile verification failed." >&2
    exit 1
}

docker compose --profile lab build lab

# The only writable host path is the ignored experiment workspace.
# Use the host identity so generated files remain accessible on macOS/Linux.
docker run --rm --platform linux/amd64 \
    --user "$(id -u):$(id -g)" \
    --network none --read-only --cap-drop ALL \
    --security-opt no-new-privileges:true --security-opt "seccomp=$profile" \
    --pids-limit 128 --memory "${KUROBAKO_LAB_MEMORY:-3g}" \
    --tmpfs /tmp:rw,nosuid,nodev,size=256m,mode=1777 \
    --mount "type=bind,source=$root/firmware,target=/firmware,readonly" \
    --mount "type=bind,source=$root/workspace,target=/workspace" \
    kurobako-lab:local "$@"
