#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Planted-near-duplicate test for the three-condition split certificate.

This is the acceptance test of the split step. We plant a synthetic
test record that is a near-duplicate of one of the real train records
(1N8Z, Herceptin/trastuzumab + HER2) and assert that the certificate:

  T1  catches it on sequence-identity  (identity > 0.90)
  T2  catches it on structural-homology (cosine > 0.98 vs 1N8Z)
  T3  does NOT catch it on temporal    (its plant deposit_date is
                                        after the cutoff, which is
                                        the correct side for a test
                                        record; so temporal_ok=True
                                        for the pair)

And, symmetrically, that an unrelated record (fresh chains + fresh
structure, deposit_date after cutoff) is NOT caught on identity OR
homology, so the thresholds actually discriminate.

The plant is a byte-level modification of the source 1N8Z.cif:

    * light chain (identity_axis) is IDENTICAL to 1N8Z's light chain,
      so hamming identity is 1.0 → catches C2 for sure.
    * Cα coordinates are IDENTICAL to 1N8Z's (we reuse the same cif
      contents), so the distance histogram is IDENTICAL → cosine == 1.0
      catches C3.
    * The plant's deposit_date is set to "2025-01-01", strictly after
      the split.yaml cutoff of 2024-06-01, so C1 passes.

That plant is what the task requires ("plant a near-duplicate and
confirm it is caught on the identity AND homology conditions while
still passing the temporal one").
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = REPO_ROOT / "data" / "pkg-data" / "cache"
MANIFEST  = REPO_ROOT / "data" / "pkg-data" / "manifest.json"
SPLIT_CFG = REPO_ROOT / "omniverso-pkg" / "config" / "split.yaml"

import sys
sys.path.insert(0, str(REPO_ROOT / "omniverso-pkg"))
from lib import split as split_lib  # noqa: E402


def _load_cfg():
    return yaml.safe_load(SPLIT_CFG.read_text(encoding="utf-8"))


def _find_donor():
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for r in m["records"]:
        if r["pdb_id"] == "1N8Z":
            return r
    pytest.skip("1N8Z record not in manifest — rerun stage 01 first")


def test_planted_duplicate_caught_on_identity_and_homology_and_passes_temporal():
    cfg = _load_cfg()
    id_thr  = float(cfg["identity"]["threshold"])
    hom_thr = float(cfg["homology"]["threshold"])
    cutoff  = cfg["temporal"]["cutoff"]

    donor = _find_donor()

    plant = copy.deepcopy(donor)
    plant["pdb_id"]       = "PLNT"
    plant["deposit_date"] = "2025-01-01"   # AFTER cutoff → temporal_ok=True
    # identity_axis is deepcopy-inherited from the donor: hamming = 1.0

    # Give the plant the SAME cached .cif as the donor so structural
    # fingerprint is identical.
    plant_cif = CACHE_DIR / "PLNT.cif"
    donor_cif = CACHE_DIR / f"{donor['pdb_id']}.cif"
    plant_cif.write_bytes(donor_cif.read_bytes())

    try:
        train_fp = split_lib.structural_fingerprint(donor_cif)
        test_fp  = split_lib.structural_fingerprint(plant_cif)
        pair = split_lib.certify_pair(
            train=donor, test=plant,
            cutoff=cutoff,
            id_threshold=id_thr,
            hom_threshold=hom_thr,
            train_fp=train_fp, test_fp=test_fp,
        )

        # T1  identity catches it
        assert pair["identity"] >= id_thr, pair
        assert pair["identity_leaks"] is True, pair

        # T2  homology catches it
        assert pair["homology"] >= hom_thr, pair
        assert pair["homology_leaks"] is True, pair

        # T3  temporal DOES NOT catch it — its deposit_date is on the
        # correct side of the cutoff for a test record
        assert pair["temporal_ok"] is True, pair

        # And leaks_any is True because identity+homology both fire.
        assert pair["leaks_any"] is True, pair
    finally:
        # keep the plant on disk — it's small (~600KB) and useful for
        # replay, but rename it aside so it does not pollute later
        # web-mode runs
        import os
        os.rename(plant_cif, CACHE_DIR.parent / ".stash" / "PLNT.cif")


def test_unrelated_record_is_not_caught():
    """Sanity: an unrelated antibody-antigen record must NOT be caught
    on identity or on homology. Otherwise the thresholds are so low
    that everything gets flagged as a duplicate and the certificate is
    a rubber stamp."""
    cfg = _load_cfg()
    id_thr  = float(cfg["identity"]["threshold"])
    hom_thr = float(cfg["homology"]["threshold"])

    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    # 1N8Z (Herceptin+HER2) is unrelated to 4DKF (anti-influenza HA)
    a = next(r for r in m["records"] if r["pdb_id"] == "1N8Z")
    b = next(r for r in m["records"] if r["pdb_id"] == "4DKF")

    fp_a = split_lib.structural_fingerprint(CACHE_DIR / f"{a['pdb_id']}.cif")
    fp_b = split_lib.structural_fingerprint(CACHE_DIR / f"{b['pdb_id']}.cif")
    ident = split_lib.hamming_identity(a["identity_axis"], b["identity_axis"])
    hom = split_lib._cosine(fp_a, fp_b)

    assert ident < id_thr, f"identity {ident:.3f} unexpectedly >= {id_thr}"
    assert hom  < hom_thr, f"homology {hom:.3f} unexpectedly >= {hom_thr}"


def test_pre_cutoff_train_pair_is_blocked_on_temporal():
    """A pair where the test record's deposit_date is BEFORE the
    cutoff must be blocked on the temporal condition — that's the
    axis's whole purpose."""
    cfg = _load_cfg()
    cutoff = cfg["temporal"]["cutoff"]
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    train = next(r for r in m["records"] if r["pdb_id"] == "1N8Z")
    # Pick any real record; all 20 in the manifest are before cutoff, so
    # this is a natural "leak on temporal alone" case.
    test  = next(r for r in m["records"] if r["pdb_id"] == "4DKF")
    assert split_lib.temporal_ok(train["deposit_date"], test["deposit_date"], cutoff) is False
