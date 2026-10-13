#!/usr/bin/env bash
# Source before running Python or building a container.
if ! mountpoint -q /mnt/fox2; then
    printf '%s\n' 'Refused: /mnt/fox2 is not mounted.' >&2
    return 1 2>/dev/null || exit 1
fi
export OMNIVERSO_ROOT="${OMNIVERSO_ROOT:-/mnt/fox2/omniverso}"
OMNIVERSO_ROOT="$(realpath -m -- "$OMNIVERSO_ROOT")"
case "$OMNIVERSO_ROOT" in
    /mnt/fox2/*) ;;
    *) printf '%s\n' 'Refused: storage root must be under /mnt/fox2.' >&2
       return 1 2>/dev/null || exit 1 ;;
esac
export OMNIVERSO_ALLOWED_ROOT="$OMNIVERSO_ROOT"
export XDG_CACHE_HOME="$OMNIVERSO_ROOT/cache/xdg"
export TORCH_HOME="$OMNIVERSO_ROOT/cache/torch"
export HF_HOME="$OMNIVERSO_ROOT/cache/hf"
export TRITON_CACHE_DIR="$OMNIVERSO_ROOT/cache/triton"
export TORCHINDUCTOR_CACHE_DIR="$OMNIVERSO_ROOT/cache/inductor"
export CUDA_CACHE_PATH="$OMNIVERSO_ROOT/cache/cuda"
export PIP_CACHE_DIR="$OMNIVERSO_ROOT/cache/pip"
export TMPDIR="$OMNIVERSO_ROOT/tmp"
export APPTAINER_CACHEDIR="$OMNIVERSO_ROOT/cache/apptainer"
export APPTAINER_TMPDIR="$OMNIVERSO_ROOT/tmp/apptainer"
export SINGULARITY_CACHEDIR="$OMNIVERSO_ROOT/cache/singularity"
export PYTHONPYCACHEPREFIX="$OMNIVERSO_ROOT/cache/pycache"
# No bytecode write, so nothing reaches the home directory before the guard runs.
export PYTHONDONTWRITEBYTECODE=1
for storage_path in "$XDG_CACHE_HOME" "$TORCH_HOME" "$HF_HOME" "$TRITON_CACHE_DIR" \
    "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$PIP_CACHE_DIR" "$TMPDIR" \
    "$APPTAINER_CACHEDIR" "$APPTAINER_TMPDIR" "$SINGULARITY_CACHEDIR" "$PYTHONPYCACHEPREFIX"; do
    resolved_path="$(realpath -m -- "$storage_path")"
    case "$resolved_path" in
        "$OMNIVERSO_ROOT"/*) ;;
        *) printf '%s\n' 'Refused: a cache or temporary directory resolves outside storage root.' >&2
           return 1 2>/dev/null || exit 1 ;;
    esac
done
mkdir -p -- "$OMNIVERSO_ROOT" "$XDG_CACHE_HOME" "$TORCH_HOME" "$HF_HOME" \
    "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" \
    "$PIP_CACHE_DIR" "$TMPDIR" "$APPTAINER_CACHEDIR" "$APPTAINER_TMPDIR" \
    "$SINGULARITY_CACHEDIR" "$PYTHONPYCACHEPREFIX" || { return 1 2>/dev/null || exit 1; }
