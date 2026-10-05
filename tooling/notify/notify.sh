#!/usr/bin/env bash
# One entry point for hooks and build scripts. Delegates to notify.py.
# All arguments are passed through unchanged.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${HERE}/../.." && pwd)"
PYTHON="${OMNI_PY:-/usr/bin/python3}"

cd "${REPO_ROOT}"
exec "${PYTHON}" -m tooling.notify.notify "$@"
