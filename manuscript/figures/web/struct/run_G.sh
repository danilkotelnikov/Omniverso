#!/usr/bin/env bash
# Re-render the shared structure groups in palette G, one group per ChimeraX run, then trim. Usage: run_G.sh [group ...]
cd "$(dirname "$0")/../../../.."   # repo root
export OMNI_TAG=G
groups=${@:-c1 anat series poses}
for g in $groups; do
  echo "== $g"
  py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_assets.py "$g"
done
py -3 -B manuscript/figures/web/struct/trim.py
echo done
