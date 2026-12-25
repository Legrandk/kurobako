#!/bin/sh
set -eu

# Refuse execution when the runtime does not enforce a syscall filter.
if ! grep -Eq '^Seccomp:[[:space:]]+2$' /proc/self/status ||
   ! grep -Eq '^NoNewPrivs:[[:space:]]+1$' /proc/self/status ||
   ! grep -Eq '^CapEff:[[:space:]]+0+$' /proc/self/status ||
   [ "$(id -u)" -eq 0 ]; then
    echo "Required sandbox protections are missing; refusing execution." >&2
    exit 1
fi

if [ -e /firmware ] || [ -e /workspace ] || [ -e /var/run/docker.sock ]; then
    echo "Unexpected research input or Docker socket; refusing execution." >&2
    exit 1
fi

# This first integration only evaluates CLI startup; no input processing.
if [ "$#" -ne 1 ] || [ "$1" != "--help" ]; then
    echo "T2.1 permits --help only." >&2
    exit 2
fi

exec node /opt/ocf/open-camera-firmware.mjs --help
