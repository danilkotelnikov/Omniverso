#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# omniverso-pkg/run.sh
#
# One entry point, exactly five verbs:
#
#     ./run.sh setup       Build the container (calls container/build.sh
#                          on the target Xeon; refuses on this sandbox
#                          because no container daemon exists here — see
#                          harness-ledger.jsonl:pkg-container-001).
#     ./run.sh data        Fetch and clean the PDB corpus. Resumable.
#     ./run.sh train       Base-model training with atomic checkpoints.
#                          Resumable: a killed run picks up at the last
#                          checkpoint's step.
#     ./run.sh finetune    Fine-tune from the train checkpoint. Refuses
#                          if train has not run.
#     ./run.sh test        Nine-gate calibration and falsifier suite;
#                          --self-test plants a defect targeting each
#                          gate.
#
# --list prints the five verbs and exits 0. Any other verb is refused
# with exit 2. Every stage writes status/<verb>.json atomically so a
# rerun can decide to resume rather than restart. A stage that finds
# state="done" in its status file exits 0 without re-executing unless
# --fresh is passed.
#
# Design rules the script enforces on itself:
#   * `set -o pipefail` — no piped exit code is trusted.
#   * every user-facing echo goes to stderr; stdout is JSON-only per verb.
#   * no delete verbs anywhere.
# ─────────────────────────────────────────────────────────────────────

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1

STAGES="${HERE}/stages"
CONFIG="${HERE}/config"
STATUS="${HERE}/status"
mkdir -p "${STATUS}"

VERBS=(setup data train finetune test)

log()  { printf '%s\n' "$*" 1>&2; }
die()  { log "ERROR: $*"; exit 2; }

usage() {
    cat 1>&2 <<EOF
usage: ./run.sh <verb> [args...]
verbs: ${VERBS[*]}
flags supported on every verb:
  --fresh      ignore existing status/<verb>.json and start from scratch
  --status     print status/<verb>.json and exit
  --list       print the five verbs and exit
each verb writes status/<verb>.json atomically. rerunning a completed
verb without --fresh exits 0 without re-executing.
EOF
}

status_json() {
    local verb="$1"
    local sfile="${STATUS}/${verb}.json"
    if [ -f "${sfile}" ]; then
        cat "${sfile}"
    else
        printf '{"stage":"%s","state":"never_started"}\n' "${verb}"
    fi
}

is_done() {
    local verb="$1"
    local sfile="${STATUS}/${verb}.json"
    [ -f "${sfile}" ] && python3 - "${sfile}" <<'PY'
import json, sys
try:
    with open(sys.argv[1], 'r') as fh:
        s = json.load(fh)
except Exception:
    sys.exit(1)
sys.exit(0 if s.get("state") == "done" else 1)
PY
}

setup_verb() {
    local build_script="${HERE}/container/build.sh"
    if [ ! -x "${build_script}" ]; then
        die "container/build.sh missing or not executable: ${build_script}"
    fi
    log "setup: delegating to ${build_script}"
    # build.sh writes its own status via container/BUILD-RECORD.json on
    # the target; we mirror a status line so the ledger stays consistent.
    if "${build_script}" "$@"; then
        python3 - "${STATUS}/setup.json" <<'PY'
import json, sys, datetime as dt
p = sys.argv[1]
obj = {"stage": "setup", "state": "done",
       "started_at": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
       "updated_at": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
       "step": 1, "total_steps": 1, "checkpoint": None,
       "resumed_from": None, "error": None,
       "extra": {"delegated_to": "container/build.sh"}}
with open(p, "w", encoding="utf-8") as fh:
    json.dump(obj, fh, indent=2, sort_keys=True)
PY
        return 0
    else
        local rc=$?
        python3 - "${STATUS}/setup.json" "${rc}" <<'PY'
import json, sys, datetime as dt
p, rc = sys.argv[1], int(sys.argv[2])
obj = {"stage": "setup", "state": "failed",
       "started_at": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
       "updated_at": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
       "step": 0, "total_steps": 1, "checkpoint": None,
       "resumed_from": None,
       "error": f"container/build.sh exit {rc}", "extra": {"exit": rc}}
with open(p, "w", encoding="utf-8") as fh:
    json.dump(obj, fh, indent=2, sort_keys=True)
PY
        return "${rc}"
    fi
}

data_verb() {
    exec python3 "${STAGES}/01_data.py" "$@"
}

train_verb() {
    local args=("--config" "${CONFIG}/train.yaml" "--stage-name" "train")
    exec python3 "${STAGES}/02_train.py" "${args[@]}" "$@"
}

finetune_verb() {
    exec python3 "${STAGES}/03_finetune.py" "$@"
}

test_verb() {
    exec python3 "${STAGES}/05_test.py" "$@"
}

# --------------------------------------------------------------------------- #

if [ $# -eq 0 ]; then
    usage
    exit 2
fi

VERB="$1"
shift

# Global flags.
if [ "${VERB}" = "--list" ]; then
    printf '%s\n' "${VERBS[@]}"
    exit 0
fi
if [ "${VERB}" = "-h" ] || [ "${VERB}" = "--help" ]; then
    usage
    exit 0
fi

# --status prints status/<verb>.json for the FIRST remaining arg (a verb).
if [ "${VERB}" = "--status" ]; then
    if [ $# -lt 1 ]; then
        die "--status needs a verb"
    fi
    status_json "$1"
    exit 0
fi

# Verb whitelist.
_found=0
for v in "${VERBS[@]}"; do
    if [ "${VERB}" = "${v}" ]; then _found=1; break; fi
done
if [ "${_found}" -eq 0 ]; then
    die "unknown verb: ${VERB}. Allowed: ${VERBS[*]}"
fi

# Fresh detection. `--fresh` is a run.sh flag; forwarding it to stages
# that don't accept it would be a spurious failure. train and finetune
# accept --fresh (they use it to ignore an existing checkpoint); setup,
# data, and test either don't have resumable state or manage it
# differently, so we consume --fresh here.
FRESH=0
declare -a PASSTHRU=()
FORWARD_FRESH=0
case "${VERB}" in
    train|finetune) FORWARD_FRESH=1 ;;
    *)              FORWARD_FRESH=0 ;;
esac
for a in "$@"; do
    case "${a}" in
        --fresh)
            FRESH=1
            if [ "${FORWARD_FRESH}" -eq 1 ]; then
                PASSTHRU+=("--fresh")
            fi
            ;;
        *) PASSTHRU+=("${a}") ;;
    esac
done

# Resume-vs-restart decision.
if [ "${FRESH}" -eq 0 ] && is_done "${VERB}"; then
    log "${VERB}: state=done in status/${VERB}.json; skipping. Pass --fresh to rerun."
    status_json "${VERB}"
    exit 0
fi

case "${VERB}" in
    setup)     setup_verb    "${PASSTHRU[@]}" ;;
    data)      data_verb     "${PASSTHRU[@]}" ;;
    train)     train_verb    "${PASSTHRU[@]}" ;;
    finetune)  finetune_verb "${PASSTHRU[@]}" ;;
    test)      test_verb     "${PASSTHRU[@]}" ;;
esac
