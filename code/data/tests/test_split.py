"""Tests for `lib/split.py`, `stages/01b_split.py` and `config/split.yaml`.

All structures are synthetic (see `synthetic.py`); no test uses the network.

  T1  a planted near-duplicate (same chains, same coordinates, deposited after T*) is
      caught by the identity check and by the fold check, and passes the temporal check;
  T2  an unrelated record (other sequences, a different fold) is caught by neither;
  T3  a test record deposited before the cutoff is blocked on the temporal rule;
  T4  the stage drops the planted duplicate, keeps the unrelated record, reads each
      structure file once, excludes undated records, and sets the exit code;
  T5  `config/split.yaml` restates T* and the four axes of the dataset registry, section 5
      (against fixed values, and against the registry file when it is present).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import synthetic
from lib import clean, config, split as split_lib

DATA_ROOT = Path(__file__).resolve().parents[1]


def _cfg():
    return config.load(DATA_ROOT / "config" / "split.yaml")


def _thresholds(cfg):
    return (
        cfg["temporal"]["cutoff"],
        cfg["local_checks"]["antibody_identity"]["threshold"],
        cfg["local_checks"]["fold_proxy"]["threshold"],
    )


def _write_bundle(root: Path, entries: list[synthetic.Entry]) -> list[dict]:
    """Write cache/*.cif and manifest.json for `entries`, as the data stage would."""
    cache = root / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    records = []
    for e in entries:
        path = cache / f"{e.pdb_id}.cif"
        path.write_text(e.cif_text(), encoding="utf-8")
        meta = {
            "pdb_id": e.pdb_id,
            "title": e.title,
            "deposit_date": e.deposit_date,
            "release_date": e.deposit_date,
            "resolution": e.resolution,
        }
        rec = clean.canonical_record(path, meta, "0" * 64)
        rec.update(kept=True, dedup_reason=None, qc_rejected=None)
        records.append(rec)
    (root / "manifest.json").write_text(
        json.dumps({"bundle_manifest_sha256": "test", "records": records}),
        encoding="utf-8",
    )
    return records


@pytest.fixture()
def donor(tmp_path):
    entry = synthetic.make_complex("1AAA", 1, "2020-01-01", antigen_shape="rod")
    _write_bundle(tmp_path, [entry])
    return entry, tmp_path / "cache"


def test_planted_duplicate_is_caught_on_identity_and_fold_but_passes_temporal(
    donor, tmp_path
):
    entry, cache = donor
    cutoff, id_thr, hom_thr = _thresholds(_cfg())
    plant = entry.renamed(
        "PLNT", "2025-03-01"
    )  # after T*, so the temporal rule is satisfied
    (cache / "PLNT.cif").write_text(plant.cif_text(), encoding="utf-8")
    records = {
        r["pdb_id"]: r
        for r in json.loads((tmp_path / "manifest.json").read_text())["records"]
    }
    plant_record = dict(records["1AAA"], pdb_id="PLNT", deposit_date="2025-03-01")
    pair = split_lib.certify_pair(
        records["1AAA"],
        plant_record,
        cutoff=cutoff,
        id_threshold=id_thr,
        hom_threshold=hom_thr,
        train_fp=split_lib.structural_fingerprint(cache / "1AAA.cif", ["A"]),
        test_fp=split_lib.structural_fingerprint(cache / "PLNT.cif", ["A"]),
    )
    assert pair["identity"] == 1.0 and pair["identity_leaks"] is True
    assert pair["homology"] == pytest.approx(1.0) and pair["homology_leaks"] is True
    assert pair["temporal_ok"] is True and pair["leaks_any"] is True


def test_unrelated_record_is_caught_by_neither_similarity_check(tmp_path):
    train = synthetic.make_complex("1AAA", 1, "2020-01-01", antigen_shape="rod")
    other = synthetic.make_complex("2BBB", 2, "2025-03-01", antigen_shape="globule")
    records = _write_bundle(tmp_path, [train, other])
    cutoff, id_thr, hom_thr = _thresholds(_cfg())
    cache = tmp_path / "cache"
    pair = split_lib.certify_pair(
        records[0],
        records[1],
        cutoff=cutoff,
        id_threshold=id_thr,
        hom_threshold=hom_thr,
        train_fp=split_lib.structural_fingerprint(cache / "1AAA.cif", ["A"]),
        test_fp=split_lib.structural_fingerprint(cache / "2BBB.cif", ["A"]),
    )
    assert (
        pair["identity"] < id_thr
        and pair["homology"] < hom_thr
        and pair["leaks_any"] is False
    )


def test_temporal_rule_blocks_dates_on_the_wrong_side_and_missing_dates():
    cutoff = _cfg()["temporal"]["cutoff"]
    assert (
        split_lib.temporal_ok("2020-01-01", "2025-01-01", cutoff) is True
    )  # on T*: holdout
    assert (
        split_lib.temporal_ok("2020-01-01", "2024-12-31", cutoff) is False
    )  # test before T*
    assert (
        split_lib.temporal_ok("2025-01-01", "2025-06-01", cutoff) is False
    )  # train on T*
    assert split_lib.temporal_ok(None, "2025-06-01", cutoff) is False
    assert split_lib.temporal_ok("2020-01-01", "", cutoff) is False


def test_distance_histogram_and_cosine_basics():
    hist = split_lib._distance_histogram(
        [(0, 0, 0), (3, 0, 0), (0, 50, 0)]
    )  # 3 A, 50 A, ~50.1 A
    assert (
        sum(hist) == pytest.approx(1.0) and hist[3] == 1.0
    )  # pairs beyond 40 A are not counted
    assert split_lib._distance_histogram([(0, 0, 0)]) == [0.0] * 40
    assert (
        split_lib.cosine([1, 0], [0, 1]) == 0.0
        and split_lib.cosine([0, 0], [1, 1]) == 0.0
    )
    with pytest.raises(ValueError):
        split_lib.cosine([1.0], [1.0, 2.0])


def _entries_for_stage():
    return [
        synthetic.make_complex("1AAA", 1, "2020-01-01", antigen_shape="rod"),
        synthetic.make_complex("2BBB", 2, "2021-05-05", antigen_shape="globule"),
        synthetic.make_complex(
            "3CCC", 3, "2025-03-01", antigen_shape="globule"
        ),  # unrelated
        synthetic.make_complex(
            "4DDD", 1, "2025-04-01", antigen_shape="rod"
        ),  # same seed: copy of 1AAA
    ]


def test_stage_drops_the_planted_copy_keeps_the_unrelated_record(
    tmp_path, split_stage, capsys
):
    _write_bundle(tmp_path, _entries_for_stage())
    assert split_stage._cli(["--root", str(tmp_path)]) == 1  # one candidate dropped
    out = json.loads((tmp_path / "splits.json").read_text(encoding="utf-8"))
    assert out["schema_version"] == "splits/2"
    assert out["train"] == ["1AAA", "2BBB"] and out["test_kept"] == ["3CCC"]
    assert out["counts"] == {
        "train_records": 2,
        "test_records": 2,
        "test_kept": 1,
        "test_dropped": 1,
        "dropped_by": {"identity": 1, "homology": 0},
        "undated_excluded": 0,
    }
    verdict = {v["test_pdb_id"]: v for v in out["verdicts"]}
    assert verdict["4DDD"]["trigger"]["train_pdb_id"] == "1AAA"
    assert (
        verdict["4DDD"]["worst_identity"] == 1.0 and verdict["3CCC"]["trigger"] is None
    )
    assert out["axis_coverage"] == {
        "A1": "none",
        "A2": "fold_proxy",
        "A3": "none",
        "A4": "none",
    }
    assert out["config"]["temporal"]["cutoff"] == "2025-01-01"
    state = json.loads((tmp_path / "status" / "split.json").read_text(encoding="utf-8"))
    assert state["state"] == "done" and state["step"] == state["total_steps"] == 2


def test_stage_exit_code_is_zero_when_nothing_is_dropped(tmp_path, split_stage):
    _write_bundle(tmp_path, _entries_for_stage()[:3])
    assert split_stage._cli(["--root", str(tmp_path)]) == 0
    assert (
        json.loads((tmp_path / "splits.json").read_text())["counts"]["test_dropped"]
        == 0
    )


def test_undated_and_rejected_records_are_excluded(tmp_path, split_stage):
    records = _write_bundle(tmp_path, _entries_for_stage()[:3])
    records[0]["deposit_date"] = None  # 1AAA has no date
    records[1]["qc_rejected"] = "resolution 5 > 4.0"  # 2BBB failed QC
    (tmp_path / "manifest.json").write_text(
        json.dumps({"bundle_manifest_sha256": "test", "records": records}),
        encoding="utf-8",
    )
    split_stage._cli(["--root", str(tmp_path)])
    out = json.loads((tmp_path / "splits.json").read_text(encoding="utf-8"))
    assert (
        out["counts"]["train_records"] == 0 and out["counts"]["undated_excluded"] == 1
    )
    assert out["test_kept"] == ["3CCC"]  # no training record to leak against


def test_each_structure_file_is_read_once_per_run(tmp_path, monkeypatch):
    entries = _entries_for_stage()
    records = _write_bundle(tmp_path, entries)
    reads = []
    original = split_lib.structural_fingerprint
    monkeypatch.setattr(
        split_lib,
        "structural_fingerprint",
        lambda path, chain_ids=None, **k: (
            reads.append(Path(path).name),
            original(path, chain_ids, **k),
        )[1],
    )
    cutoff, id_thr, hom_thr = _thresholds(_cfg())
    train, tests = records[:2], records[2:]
    memo: dict = {}
    for rec in tests:
        split_lib.certify_test_record(
            train,
            rec,
            cutoff=cutoff,
            id_threshold=id_thr,
            hom_threshold=hom_thr,
            cache_dir=tmp_path / "cache",
            fingerprints=memo,
        )
    assert sorted(reads) == ["1AAA.cif", "2BBB.cif", "3CCC.cif", "4DDD.cif"]


def test_storage_guard_makes_the_split_stage_exit_2(tmp_path, split_stage, monkeypatch):
    home = tmp_path / "home"
    _write_bundle(home, _entries_for_stage()[:3])
    monkeypatch.setenv("OMNIVERSO_ALLOWED_ROOT", str(tmp_path / "storage"))
    assert (
        split_stage._cli(["--root", str(home)]) == 2
    )  # a valid bundle, but outside the storage root
    assert not (home / "splits.json").exists()
    monkeypatch.delenv("OMNIVERSO_ALLOWED_ROOT")
    assert (
        split_stage._cli(["--root", str(home)]) == 0
    )  # the same bundle splits without the guard


def test_stage_without_manifest_exits_2(tmp_path, split_stage):
    assert split_stage._cli(["--root", str(tmp_path)]) == 2


@pytest.mark.parametrize(
    "edit,message",
    [
        (lambda c: c["temporal"].update(cutoff="Jan 2025"), "ISO date"),
        (lambda c: c["axes"].pop("A3"), "exactly"),
        (lambda c: c["local_checks"]["fold_proxy"].update(threshold=1.5), "floats in"),
        (lambda c: c["axes"]["A1"].update(local_check="blast"), "unknown local_check"),
        (lambda c: c["paths"].pop("splits_out"), "missing paths"),
    ],
)
def test_split_configuration_errors_are_reported(split_stage, edit, message):
    cfg = _cfg()
    edit(cfg)
    with pytest.raises(ValueError, match=message):
        split_stage.check_config(cfg)


def test_split_config_restates_the_registry():
    """Values of the dataset registry, section 5.1 (axes) and 5.2 (T*)."""
    cfg = _cfg()
    assert cfg["temporal"]["cutoff"] == "2025-01-01"
    axes = cfg["axes"]
    assert list(axes) == ["A1", "A2", "A3", "A4"]
    assert (
        axes["A1"]["object"],
        axes["A1"]["identity_min"],
        axes["A1"]["coverage_min"],
    ) == ("antigen sequence", 0.40, 0.80)
    assert (
        axes["A2"]["object"],
        axes["A2"]["tm_score_min"],
        axes["A2"]["coverage_min"],
    ) == ("antigen structure", 0.50, 0.80)
    assert (axes["A3"]["object"], axes["A3"]["jaccard_min"]) == (
        "epitope residue set",
        0.30,
    )
    assert axes["A4"]["identity_min"] == 0.80 and axes["A4"]["coverage_min"] == 0.80
    assert (
        axes["A4"]["object"].startswith("CDR-H3")
        and "105 to 117" in axes["A4"]["object"]
    )


REGISTRY = (
    DATA_ROOT.parents[1]
    / "documentation"
    / "Data curation & availability"
    / "00 Dataset Registry.md"
)


@pytest.mark.skipif(
    not REGISTRY.is_file(),
    reason="dataset registry not found: the package is outside the repository",
)
def test_split_config_agrees_with_the_registry_file():
    """Read the axis table of section 5.1 and the cutoff of section 5.2 from the registry itself."""
    text = REGISTRY.read_text(encoding="utf-8")
    table = text[text.index("### 5.1 The four leakage axes") : text.index("### 5.3")]
    rows = re.findall(
        r"^\| \*\*(A\d)\*\* \| ([^|]+) \| [^|]+ \| ([^|]+) \|$", table, re.M
    )
    assert [r[0] for r in rows] == ["A1", "A2", "A3", "A4"]
    fields = {
        "A1": ("identity_min", "coverage_min"),
        "A2": ("tm_score_min", "coverage_min"),
        "A3": ("jaccard_min",),
        "A4": ("identity_min", "coverage_min"),
    }
    axes = _cfg()["axes"]
    for axis, obj, threshold in rows:
        numbers = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", threshold)]
        wanted = [x / 100 if x > 1 else x for x in numbers]  # '40' means 40 %
        assert axes[axis]["object"].lower().startswith(obj.strip().lower()), axis
        assert [axes[axis][f] for f in fields[axis]] == pytest.approx(wanted), axis
    cutoff = re.search(r"T\^\\ast = \\text\{(\d{4}-\d{2}-\d{2})", text).group(1)
    assert _cfg()["temporal"]["cutoff"] == cutoff
