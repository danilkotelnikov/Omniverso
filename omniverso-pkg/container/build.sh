#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# omniverso-pkg/container/build.sh
#
# One privileged script to build and verify the Omniverso runtime
# container on the Xeon Gold + A100 target host.
#
# What it does, in order:
#
#   1. Lint the .def file (`lint_def.py`) — sections present, %files
#      sources exist, pin/test agreement. NO PRIVILEGE. Refuses to
#      proceed on any FAIL.
#
#   2. Resolve every pin in requirements.lock against pypi.org via
#      `tooling/container/validate_specs.py`. NO PRIVILEGE. Refuses
#      to proceed on any FAIL.
#
#   3. Check nvidia-smi driver version >= 525.60.13 (CUDA 12.1
#      driver floor). NO PRIVILEGE for the check; a missing GPU
#      driver is a warning here — the container still builds — but
#      %test will fail on `torch.cuda.get_arch_list()`.
#
#   4. Choose a backend (apptainer preferred; docker fallback), build
#      the image, and run its %test.
#
#   5. Record the resulting SIF SHA-256 in
#      omniverso-pkg/container/BUILD-RECORD.json so a later `bin/setup`
#      can verify the image against the manifest before running any
#      stage.
#
# This script is deliberately noisy. It prints every command and every
# privilege it needs before it runs.
# ─────────────────────────────────────────────────────────────────────

set -euo pipefail
set -o pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PKG_ROOT="$(cd "${HERE}/.." && pwd)"
REPO_ROOT="$(cd "${PKG_ROOT}/.." && pwd)"

IMAGE_TAG="${IMAGE_TAG:-11.0.0}"
DOCKER_IMAGE="omniverso/runtime:${IMAGE_TAG}"
APPT_SIF="${HERE}/omniverso-${IMAGE_TAG}.sif"
BUILD_RECORD="${HERE}/BUILD-RECORD.json"

PYTHON="${OMNI_PY:-/usr/bin/python3}"

log() { printf '\n\033[1;36m>>> %s\033[0m\n' "$*"; }
warn(){ printf '\n\033[1;33m!!! %s\033[0m\n' "$*"; }
die() { printf '\n\033[1;31mXXX %s\033[0m\n' "$*"; exit 1; }

# ── Step 1: def linter ──────────────────────────────────────────────
log "[1/5] Linting omniverso.def"
"${PYTHON}" "${HERE}/lint_def.py" \
    --def "${HERE}/omniverso.def" \
    --pkg-root "${PKG_ROOT}" \
    --requirements "${HERE}/requirements.lock" \
    || die "def linter failed; fix the spec before building"

# ── Step 2: pin resolution against PyPI ─────────────────────────────
log "[2/5] Resolving every pin against pypi.org"
"${PYTHON}" "${REPO_ROOT}/tooling/container/validate_specs.py" \
    --def "${HERE}/omniverso.def" \
    --containerfile "${REPO_ROOT}/tooling/container/Containerfile" \
    --requirements "${HERE}/requirements.lock" \
    || die "pin validation failed; fix requirements.lock before building"

# ── Step 3: driver floor (advisory) ─────────────────────────────────
log "[3/5] Checking nvidia driver floor (CUDA 12.1 requires >= 525.60.13)"
if command -v nvidia-smi >/dev/null 2>&1; then
    DRV="$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1 || echo 'unknown')"
    log "nvidia-smi driver_version=${DRV}"
    "${PYTHON}" - <<PY || die "nvidia driver ${DRV} < 525.60.13; %test will fail"
drv = "${DRV}".strip()
try:
    parts = [int(x) for x in drv.split(".")]
    floor = [525, 60, 13]
    ok = parts >= floor
except Exception:
    ok = False
raise SystemExit(0 if ok else 1)
PY
else
    warn "nvidia-smi not on PATH; container will still build but %test's sm_80 assertion will fail if no A100 is attached"
fi

# ── Step 4: build + %test ───────────────────────────────────────────
BACKEND="${BUILD_BACKEND:-}"
if [ -z "${BACKEND}" ]; then
    if command -v apptainer >/dev/null 2>&1; then
        BACKEND=apptainer
    elif command -v docker >/dev/null 2>&1; then
        BACKEND=docker
    else
        die "neither apptainer nor docker found on PATH"
    fi
fi
log "[4/5] Building image with backend=${BACKEND}"

case "${BACKEND}" in
    apptainer)
        warn "apptainer build needs --fakeroot (subuid/subgid configured) OR sudo root."
        if apptainer help build 2>/dev/null | grep -q '\-\-fakeroot'; then
            (cd "${HERE}" && apptainer build --fakeroot "${APPT_SIF}" omniverso.def) \
              || {
                warn "--fakeroot build failed; retrying under sudo"
                sudo -n true 2>/dev/null || die "sudo required and no cached credential"
                (cd "${HERE}" && sudo apptainer build "${APPT_SIF}" omniverso.def)
              }
        else
            (cd "${HERE}" && sudo apptainer build "${APPT_SIF}" omniverso.def)
        fi
        log "Running container %test"
        apptainer test "${APPT_SIF}"
        DIGEST="$(sha256sum "${APPT_SIF}" | awk '{print $1}')"
        SIZE="$(stat -c%s "${APPT_SIF}")"
        IMAGE_PATH="${APPT_SIF}"
        ;;
    docker)
        warn "docker build needs access to docker.sock (docker group or sudo)."
        (cd "${HERE}" && docker build -t "${DOCKER_IMAGE}" -f Containerfile ..)
        # Run each pinned import and the arch-list check inline; the
        # apptainer %test section is not read by docker.
        docker run --rm --gpus all "${DOCKER_IMAGE}" bash -lc '
            set -e
            /opt/venv/bin/python -c "import torch, numpy, scipy, pandas, yaml, Bio, matplotlib"
            /opt/venv/bin/python -c "import torch; assert \"sm_80\" in torch.cuda.get_arch_list()"
            which mmseqs; which foldseek; which gs; which convert; which inkscape
        '
        DIGEST="$(docker image inspect "${DOCKER_IMAGE}" --format='{{.Id}}')"
        SIZE="$(docker image inspect "${DOCKER_IMAGE}" --format='{{.Size}}')"
        IMAGE_PATH="docker://${DOCKER_IMAGE}"
        ;;
    *)
        die "unknown BUILD_BACKEND=${BACKEND}"
        ;;
esac

# ── Step 5: record ──────────────────────────────────────────────────
log "[5/5] Writing BUILD-RECORD.json"
"${PYTHON}" - <<PY
import json, datetime, socket, os, sys
rec = {
    "schema_version": "build-record/1",
    "backend": "${BACKEND}",
    "image_tag": "${IMAGE_TAG}",
    "image_path": "${IMAGE_PATH}",
    "digest_sha256": "${DIGEST}",
    "size_bytes": int("${SIZE}"),
    "built_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "built_on_host": socket.gethostname(),
    "def_path": "omniverso-pkg/container/omniverso.def",
    "lock_path": "omniverso-pkg/container/requirements.lock",
}
with open("${BUILD_RECORD}", "w", encoding="utf-8") as fh:
    json.dump(rec, fh, indent=2, sort_keys=True)
    fh.write("\n")
print(json.dumps(rec, indent=2, sort_keys=True))
PY

log "DONE. Container build gate CLOSED for backend=${BACKEND}."
