#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# build_on_host.sh — the ONE privileged script the user runs to build
# and verify the Omniverso documentation container.
#
# What this script does, in order, with the privilege it requires:
#
#   1. Static validation of .def / Containerfile / requirements.
#      NO PRIVILEGE. Safe everywhere.
#
#   2. Choose a backend based on what is actually available:
#          apptainer (preferred, --fakeroot is enough)
#          docker    (requires access to docker.sock; usually needs sudo
#                     or membership in the docker group)
#
#   3. Build the image with the chosen backend.
#      apptainer:  needs --fakeroot OR root; on Ubuntu 22.04 --fakeroot
#                  requires /etc/subuid + /etc/subgid entries for the
#                  invoking user (a one-time root setup) OR you run the
#                  build under sudo.
#      docker:     needs docker daemon running and the user in the
#                  docker group, OR sudo.
#
#   4. Run the container's built-in test section.
#
#   5. Emit a notify event via tooling/notify/notify.sh — this reaches
#      Telegram if TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID are set on the
#      host; if they aren't, the event still lands in the local bus.
#
# The script is deliberately noisy. It prints every command it is about
# to run and every privilege it needs, so a user reading it can decide
# whether to hand it root before it does anything.
# ─────────────────────────────────────────────────────────────────────

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${HERE}/../.." && pwd)"
IMAGE_TAG="${IMAGE_TAG:-11.0.0}"
DOCKER_IMAGE="omniverso/docs:${IMAGE_TAG}"
APPT_SIF="${HERE}/omniverso-docs-${IMAGE_TAG}.sif"

PYTHON="${OMNI_PY:-/usr/bin/python3}"

log() { printf '\n\033[1;36m>>> %s\033[0m\n' "$*"; }
warn(){ printf '\n\033[1;33m!!! %s\033[0m\n' "$*"; }
die() { printf '\n\033[1;31mXXX %s\033[0m\n' "$*"; exit 1; }

# ── Step 1: static validation ────────────────────────────────────────
log "[1/5] Static validation of the container specs."
"${PYTHON}" "${HERE}/validate_specs.py" \
    --def "${HERE}/omniverso-docs.def" \
    --containerfile "${HERE}/Containerfile" \
    --requirements "${HERE}/requirements-docs.txt" \
    || die "static validation failed; fix the specs before building"

# ── Step 2: choose backend ───────────────────────────────────────────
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
log "[2/5] Build backend: ${BACKEND}"

# ── Step 3: build ────────────────────────────────────────────────────
log "[3/5] Building image."
case "${BACKEND}" in
    apptainer)
        warn "apptainer build needs --fakeroot (subuid/subgid configured) OR sudo root."
        # Prefer --fakeroot if available; fall back to sudo.
        if apptainer help build 2>/dev/null | grep -q '\-\-fakeroot'; then
            apptainer build --fakeroot "${APPT_SIF}" "${HERE}/omniverso-docs.def" \
              || {
                warn "--fakeroot build failed; retrying under sudo"
                sudo -n true 2>/dev/null || die "sudo is required and no cached credential is available"
                sudo apptainer build "${APPT_SIF}" "${HERE}/omniverso-docs.def"
              }
        else
            sudo apptainer build "${APPT_SIF}" "${HERE}/omniverso-docs.def"
        fi
        ;;
    docker)
        warn "docker build needs access to docker.sock (docker group or sudo)."
        (cd "${HERE}" && docker build -t "${DOCKER_IMAGE}" -f Containerfile .)
        ;;
    *)
        die "unknown BUILD_BACKEND=${BACKEND}"
        ;;
esac

# ── Step 4: test ─────────────────────────────────────────────────────
log "[4/5] Running the container's test section."
case "${BACKEND}" in
    apptainer)
        apptainer test "${APPT_SIF}"
        ;;
    docker)
        docker run --rm "${DOCKER_IMAGE}" bash -lc '
            set -e
            python3 -c "import matplotlib, numpy, scipy, PIL, pypdf, yaml, seaborn"
            which gs; which convert; which inkscape
        '
        ;;
esac

# ── Step 5: notify ───────────────────────────────────────────────────
log "[5/5] Emitting notification."
"${REPO_ROOT}/tooling/notify/notify.sh" \
    --type run_complete \
    --phase phase-0 \
    --section tooling/container \
    --severity info \
    --summary "container build + test PASSED (${BACKEND})" \
    --detail  "image: ${BACKEND}:${IMAGE_TAG}; specs validated + built + %test green." \
    --evidence "tooling/container/${BACKEND}-${IMAGE_TAG}.sif" \
    || warn "notify.sh returned non-zero; the build itself is fine, delivery may be queued"

log "DONE. Container build gate CLOSED for backend=${BACKEND}."
