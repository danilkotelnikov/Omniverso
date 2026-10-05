# Omniverso — release gate entry points.
#
# One command per gate. Each target invokes a real checker under
# tooling/; no gate logic lives in this file. Add-once, run-many.
#
# Every gate emits its own report under .omniverso/gate-reports/ and the
# process exit code is authoritative. A target that cannot close in this
# sandbox (container-build, telegram-delivery, claude-code-hook wiring,
# GPU replay) prints the host command it needs and fails loudly rather
# than defaulting to pass. See HOST-ACTIONS.md.
#
# Targets:
#   verify-links         wikilink and anchor resolution (Obsidian)
#   verify-digests       recompute every recorded SHA-256 from bytes
#   verify-citations     resolve every DOI / arXiv id, title-match
#   verify-prose         writing-guard, error severity only
#   verify-extraction    re-derive 10.5 chapters byte-identically
#   verify-conservation  identifier + quantity conservation vs 10.1
#   verify-math          run .xtalk/verify-p*.py + round-2 regressions
#   verify-all           every closable gate above, in one pass
#   probe-hardware       resource self-identification (JSON record)
#   notify-selftest      event-bus round-trip (offline; no adapters)
#   container-build      OPEN gate: host root required
#   sweep                verify-all + write .omniverso/RELEASE-SWEEP.json
#
# Every gate, the prose gate included, runs under the ambient python3
# ($(PY)). The prose guard is tooling/prose/prose_guard.py.

.SHELLFLAGS := -eu -c
SHELL       := /bin/bash

REPO      := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
V12       := $(REPO)/documentation
TOOLING   := $(REPO)/tooling
REPORTS   := $(REPO)/.omniverso/gate-reports
PY        := python3
HOST_PY   := $(PY)
PROSE     := $(TOOLING)/prose/prose_guard.py

# Every authored markdown file under the 15 v11 sections. Design-system
# precedents and figure plate metadata are figure-track assets whose
# prose is checked in their own tracks; the release audit scopes the
# prose gate to the 15 sections it releases.
SECTIONS  := Architecture Benchmarking "Biological analysis" \
             "Data curation & availability" "Data pre- and postprocessing" \
             Engine "Error management" "File system" Formatting \
             Guidelines Hardware SaaS TUI "Technical stack" Workflow

.PHONY: help verify-all verify-links verify-digests verify-citations \
        verify-prose verify-extraction verify-conservation verify-numerics \
        verify-math verify-lean \
        probe-hardware notify-selftest container-build sweep clean-reports \
        harness-score harness-report harness-revert-plan

help:
	@echo "Omniverso release gates. Run 'make verify-all' for the closable set."
	@echo
	@grep -E '^[a-zA-Z0-9_-]+:.*?##' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?##"};{printf "  %-22s %s\n", $$1, $$2}'

$(REPORTS):
	@mkdir -p "$(REPORTS)"

# ── Closable gates ─────────────────────────────────────────────────────

verify-links: | $(REPORTS)  ## Wikilink and anchor resolution (Obsidian)
	@echo "[gate] verify-links"
	@$(PY) $(TOOLING)/links/check_links.py --vault "$(V12)" --json \
		> $(REPORTS)/links.json
	@set -o pipefail; $(PY) $(TOOLING)/links/check_links.py --vault "$(V12)" | tail -8

verify-digests: | $(REPORTS)  ## Recompute every SHA-256 from bytes on disk
	@echo "[gate] verify-digests"
	@$(PY) $(TOOLING)/links/check_digests.py --vault "$(V12)" --json \
		> $(REPORTS)/digests.json
	@set -o pipefail; $(PY) $(TOOLING)/links/check_digests.py --vault "$(V12)" | tail -10

verify-citations: | $(REPORTS)  ## Resolve every DOI / arXiv id, title-match
	@echo "[gate] verify-citations"
	@$(PY) $(TOOLING)/citations/verify.py --all --out $(REPORTS)/citations.json
	@set -o pipefail; $(PY) $(TOOLING)/citations/verify.py --all | tail -3

# The writing-guard runs under the ambient python3 like the other gates.
# Section names contain spaces (e.g. "Data curation & availability"),
# so the file list is materialised through a small Python helper rather
# than the shell's word-splitting.
verify-prose: | $(REPORTS)  ## Writing-guard, error severity only
	@echo "[gate] verify-prose"
	@set -o pipefail; $(PY) $(TOOLING)/run_prose.py --json-out $(REPORTS)/prose.json | tail -6

verify-extraction: | $(REPORTS)  ## Re-derive 10.5 chapters byte-identically
	@echo "[gate] verify-extraction"
	@$(PY) $(TOOLING)/extract/inventory_105.py --verify \
		> $(REPORTS)/extraction.json
	@cat $(REPORTS)/extraction.json | tail -7

verify-conservation: | $(REPORTS)  ## Identifier and quantity conservation
	@echo "[gate] verify-conservation"
	@$(PY) $(TOOLING)/conservation/check_conservation.py --json \
		--out $(REPORTS)/conservation.json
	@set -o pipefail; $(PY) $(TOOLING)/conservation/check_conservation.py | tail -12

verify-numerics: | $(REPORTS)  ## Numerical invariants for the four proved propositions
	@echo "[gate] verify-numerics"
	@set -o pipefail; $(PY) $(TOOLING)/verify_numerics/check_numerics.py \
		--json $(REPORTS)/numerics.json | tail -12

# verify-math runs the four .xtalk/verify-p*.py Monte-Carlo verifications
# end-to-end plus the four round-2 regression counterexamples (Sol Ultra's
# M=12/N_p=4096 P2T3 construction, systematic-resampler NA failure at
# N=4/w=(1,1,1,5)/8, P3(b) count-measure sign break, adaptive-selection
# 1/N_p vs 1-e^-1) and check_numerics.py --quick.  The scripts live in
# .xtalk/ per the cross-talk protocol; this target only orchestrates them.
# Elapsed time on the reference workstation is about 12 minutes because
# the Monte-Carlo replicates average hundreds of trajectories per point.
verify-math: | $(REPORTS)  ## Full numerical verification (.xtalk/verify-p*.py + regressions)
	@echo "[gate] verify-math"
	@$(PY) $(TOOLING)/verify_numerics/verify_math.py \
		--json $(REPORTS)/verify_math.json

# verify-lean builds the Lean development under lean/ inside the vendored
# Lake project and REFUSES any sorry/admit/native_decide occurrence and any
# new axiom declaration. An exit-code-only gate would report a
# sorry-bodied theorem as proved because Lean's default is exit 0 with a
# warning; this gate strips comments, scans code for the forbidden
# tokens, then runs lake build. Report at $(REPORTS)/verify-lean.json.
verify-lean: | $(REPORTS)  ## Machine-check the Lean development and refuse sorry/admit/native_decide/axiom
	@echo "[gate] verify-lean"
	@$(PY) $(TOOLING)/lean/check.py

verify-all: verify-links verify-digests verify-citations verify-prose \
            verify-extraction verify-conservation verify-numerics verify-math \
            verify-lean
	@echo
	@echo "verify-all: every closable gate returned 0"

# NOTE: `verify-figures` (the figure preflight over
# tooling/figures/preflight.py) was removed in the v12 rewire. The
# plates it checked (documentation/figures/plates/,
# documentation/figures/assets/ and the design-system
# skeletons) no longer exist. The figure contract now lives in
# figures/prompts/fig-NN-slug.md (16 per-figure prompt files plus
# figures/prompts/FIGURE-PROMPTS.json), and the figure-set gates that
# remain are `verify-links` (each prompt file must resolve) and
# `verify-digests` (each prompt file's SHA-256 must match the frozen
# baseline in figures/prompts/DIGESTS.json). Do not re-add a
# verify-figures target that shells out to a plate preflight.

# ── Diagnostic and open-gate targets ───────────────────────────────────

probe-hardware: | $(REPORTS)  ## Resource self-identification (JSON record)
	@echo "[gate] probe-hardware"
	@$(PY) $(TOOLING)/hardware/probe.py --pretty --out $(REPORTS)/hardware.json
	@$(PY) -c "import json; d=json.load(open('$(REPORTS)/hardware.json')); \
	           print('  profile   :', d.get('classification',{}).get('profile','?')); \
	           print('  reason    :', d.get('classification',{}).get('rule','?')); \
	           print('  record_sha:', d.get('record_sha256','?')[:16]+'...')"

notify-selftest: | $(REPORTS)  ## Event-bus round-trip (offline, no adapters)
	@echo "[gate] notify-selftest (bus-only; sandbox cannot reach Telegram)"
	@$(PY) $(TOOLING)/notify/selftest.py --bus-only \
		> $(REPORTS)/notify_bus.json 2>&1
	@$(PY) $(TOOLING)/notify/selftest.py --dry-run \
		> $(REPORTS)/notify_dryrun.txt 2>&1
	@head -1 $(REPORTS)/notify_bus.json | head -c 200; echo
	@echo "  live delivery is a host action — see HOST-ACTIONS.md"

# container-build cannot close in this sandbox: docker.sock is not
# writable and /etc/apptainer/apptainer.conf is absent. We run the
# static validator (which does close) and fail loudly with the host
# command the operator must run to close the real gate.
container-build: | $(REPORTS)  ## OPEN: static validation passes, build needs host root
	@echo "[gate] container-build (OPEN in-sandbox; static validation runs)"
	@$(PY) $(TOOLING)/container/validate_specs.py --json \
		> $(REPORTS)/container_static.json
	@set -o pipefail; $(PY) $(TOOLING)/container/validate_specs.py | tail -6
	@echo
	@echo "This is an OPEN gate. Static specification is validated; the"
	@echo "actual image build requires host root. Run on the host:"
	@echo
	@echo "    sudo bash $(TOOLING)/container/build_on_host.sh"
	@echo
	@echo "See HOST-ACTIONS.md § Container build."
	@exit 1

# ── Harness control (AHE-adapted, arXiv 2604.25850) ────────────────────
# The prediction ledger and outer loop live at tooling/harness/.
# `harness-report` prints the machine-readable state of every registered
# prediction. `harness-revert-plan` prints the git commands the loop
# would order for entries whose predictions failed twice in a row. The
# tool never executes them; the operator does. `harness-score` is a
# convenience alias that also prints the report at exit; the actual
# scoring is done per-entry by calling tooling/harness/ledger.py score.

harness-report:  ## AHE-adapted prediction ledger: report every open entry
	@$(PY) $(TOOLING)/harness/ledger.py report

harness-revert-plan:  ## Emit the git commands the outer loop would order
	@$(PY) $(TOOLING)/harness/control.py revert-plan

harness-score: harness-report  ## Alias: read the ledger's current verdicts
	@$(PY) $(TOOLING)/harness/control.py review | tail -30

# ── Aggregate sweep ────────────────────────────────────────────────────

sweep: | $(REPORTS)  ## verify-all + write .omniverso/RELEASE-SWEEP.json
	@$(PY) $(TOOLING)/sweep.py

clean-reports:  ## Remove .omniverso/gate-reports (idempotent)
	@rm -rf $(REPORTS)
