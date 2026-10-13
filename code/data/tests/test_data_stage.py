"""Tests for `stages/01_data.py`, `lib/pdb_fetch.py`, `lib/clean.py` and `lib/status.py`.

No test uses the network. Web mode runs against `FakeRcsb`, which serves
synthetic entries in place of `pdb_fetch._http_get`. Properties checked:

  T1  web mode builds a manifest, removes a duplicate, rejects a low-resolution entry;
  T2  a rerun reuses the markers and makes no request, and the manifest digest is unchanged;
  T3  the resolution ceiling is re-applied to cached records;
  T4  a failed fetch gives exit code 1 and a failed status;
  T5  local mode verifies a good bundle and fails (exit 3) on a missing file,
      a changed file and an edited manifest;
  T6  the command line runs from another working directory;
  T7  retry rules of the HTTP helper, metadata parsing, chain labelling, status files.
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

import synthetic
from lib import clean, pdb_fetch, status

DATA_ROOT = Path(__file__).resolve().parents[1]


def _entries():
    first = synthetic.make_complex("1AAA", 1, "2020-01-01")
    second = synthetic.make_complex("2BBB", 2, "2021-06-01")
    copy = first.renamed("3CCC", "2022-02-02")  # same antibody chains as 1AAA
    coarse = synthetic.make_complex("4DDD", 4, "2023-03-03", resolution=4.5)
    return [first, second, copy, coarse]


@pytest.fixture()
def built(tmp_path, data_stage, data_config, fake_rcsb, capsys):
    """Run web mode once; return (root, config path, fake server, exit code, printed JSON)."""
    root = tmp_path / "root"
    cfg_path = data_config([e.pdb_id.lower() for e in _entries()])
    fake = fake_rcsb(_entries())
    code = data_stage._cli(
        ["--config", str(cfg_path), "--source", "web", "--root", str(root)]
    )
    out = json.loads(capsys.readouterr().out)
    return root, cfg_path, fake, code, out


def test_web_mode_builds_manifest_dedups_and_applies_qc(built):
    root, _cfg, fake, code, out = built
    assert code == 0
    assert out["counts"] == {
        "fetched": 4,
        "cached": 0,
        "failed": 0,
        "records_total": 4,
        "records_kept": 2,
        "records_dropped": 2,
    }
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    by_id = {r["pdb_id"]: r for r in manifest["records"]}
    assert [by_id[k]["kept"] for k in ("1AAA", "2BBB", "3CCC", "4DDD")] == [
        True,
        True,
        False,
        False,
    ]
    assert "to 1AAA" in by_id["3CCC"]["dedup_reason"]
    assert by_id["4DDD"]["qc_rejected"] == "resolution 4.5 > 4.0"
    assert by_id["1AAA"]["antibody_chains"] == ["H", "L"] and by_id["1AAA"][
        "antigen_chains"
    ] == ["A"]
    assert (
        by_id["1AAA"]["renumber_applied"] is False
    )  # ANARCI is not part of this package
    assert manifest["bundle_manifest_sha256"] == out["manifest_sha256"]
    assert len(fake.calls) == 8  # one metadata and one file request per entry
    state = status.read(root / "status", "data")
    assert state["state"] == "done" and state["step"] == state["total_steps"] == 4


def test_rerun_makes_no_request_and_keeps_the_digest(
    built, data_stage, monkeypatch, capsys
):
    root, cfg_path, _fake, _code, first = built

    def refuse(*_a, **_k):
        raise AssertionError("a rerun with a warm cache must not request anything")

    monkeypatch.setattr(pdb_fetch, "_http_get", refuse)
    code = data_stage._cli(
        ["--config", str(cfg_path), "--source", "web", "--root", str(root)]
    )
    second = json.loads(capsys.readouterr().out)
    assert code == 0
    assert second["counts"]["fetched"] == 0 and second["counts"]["cached"] == 4
    assert second["manifest_sha256"] == first["manifest_sha256"]


def test_resolution_ceiling_is_reapplied_to_cached_records(
    built, data_stage, data_config, monkeypatch, capsys
):
    root, _cfg, _fake, _code, _first = built
    monkeypatch.setattr(
        pdb_fetch, "_http_get", lambda *a, **k: pytest.fail("network used")
    )
    stricter = data_config(
        [e.pdb_id.lower() for e in _entries()], qc__resolution_max_A=1.5
    )
    assert (
        data_stage._cli(
            ["--config", str(stricter), "--source", "web", "--root", str(root)]
        )
        == 0
    )
    out = json.loads(capsys.readouterr().out)
    assert out["counts"]["records_kept"] == 0  # every synthetic entry is at 2.0 or 4.5


def test_failed_fetch_gives_exit_1_and_failed_status(
    tmp_path, data_stage, data_config, fake_rcsb, capsys
):
    fake_rcsb(_entries()[:1])
    cfg = data_config(["1aaa", "9zzz"])  # 9ZZZ is unknown to the fake server
    root = tmp_path / "root"
    assert (
        data_stage._cli(["--config", str(cfg), "--source", "web", "--root", str(root)])
        == 1
    )
    out = json.loads(capsys.readouterr().out)
    assert out["counts"]["failed"] == 1 and out["counts"]["records_total"] == 1
    assert status.read(root / "status", "data")["state"] == "failed"


def test_local_mode_verifies_a_good_bundle(built, data_stage, capsys):
    root, cfg, *_ = built
    capsys.readouterr()
    assert (
        data_stage._cli(
            ["--config", str(cfg), "--source", "local", "--root", str(root)]
        )
        == 0
    )
    out = json.loads(capsys.readouterr().out)
    assert out["verified"] == 4 and out["failed"] == 0


@pytest.mark.parametrize("damage", ["missing", "changed", "manifest"])
def test_local_mode_rejects_a_damaged_bundle(built, data_stage, damage):
    root, cfg, *_ = built
    victim = root / "cache" / "1AAA.cif"
    if damage == "missing":
        victim.rename(victim.with_suffix(".moved"))
    elif damage == "changed":
        raw = bytearray(victim.read_bytes())
        raw[len(raw) // 2] ^= 0xFF
        victim.write_bytes(bytes(raw))
    else:
        path = root / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["records"][0]["resolution"] = 0.1
        path.write_text(json.dumps(manifest), encoding="utf-8")
    assert (
        data_stage._cli(
            ["--config", str(cfg), "--source", "local", "--root", str(root)]
        )
        == 3
    )


def test_local_mode_without_manifest_exits_3(tmp_path, data_stage, data_config):
    assert (
        data_stage._cli(
            [
                "--config",
                str(data_config([])),
                "--source",
                "local",
                "--root",
                str(tmp_path / "empty"),
            ]
        )
        == 3
    )


def test_storage_guard_makes_a_stage_exit_2(
    tmp_path, data_stage, data_config, monkeypatch
):
    monkeypatch.setenv("OMNIVERSO_ALLOWED_ROOT", str(tmp_path / "storage"))
    args = ["--config", str(data_config([])), "--source", "local"]
    assert data_stage._cli(args + ["--root", str(tmp_path / "home")]) == 2
    assert (
        data_stage._cli(args + ["--root", str(tmp_path / "storage" / "data")]) == 3
    )  # root accepted; no manifest yet


def test_configuration_errors_exit_2(tmp_path, data_stage):
    assert (
        data_stage._cli(
            [
                "--config",
                str(tmp_path / "absent.yaml"),
                "--source",
                "local",
                "--root",
                str(tmp_path),
            ]
        )
        == 2
    )
    broken = tmp_path / "broken.json"
    broken.write_text(json.dumps({"paths": {}}), encoding="utf-8")
    assert (
        data_stage._cli(
            ["--config", str(broken), "--source", "local", "--root", str(tmp_path)]
        )
        == 2
    )


def test_command_line_runs_from_another_directory(built, tmp_path):
    root, *_ = built
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    done = subprocess.run(
        [
            sys.executable,
            "-B",
            str(DATA_ROOT / "stages" / "01_data.py"),
            "--source",
            "local",
            "--root",
            str(root),
        ],
        cwd=elsewhere,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert done.returncode == 0, done.stderr
    assert (
        json.loads(done.stdout)["verified"] == 4
    )  # default config.yaml found next to the stage


# ── lib/pdb_fetch.py ────────────────────────────────────────────────
class _Response:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def _http_error(code):
    return urllib.error.HTTPError("http://x", code, "err", {}, None)


def _call(**over):
    kw = dict(user_agent="t", timeout_s=1.0, max_retries=2, backoff_s=0.0)
    kw.update(over)
    return pdb_fetch._http_get("http://example.invalid/x", **kw)


def test_http_helper_retries_server_errors_then_succeeds(monkeypatch):
    attempts = iter(
        [_http_error(503), urllib.error.URLError("reset"), _Response(b"ok")]
    )

    def fake_urlopen(*_a, **_k):
        item = next(attempts)
        if isinstance(item, Exception):
            raise item
        return item

    monkeypatch.setattr(pdb_fetch.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(pdb_fetch.time, "sleep", lambda _s: None)
    assert _call() == b"ok"


def test_http_helper_does_not_retry_client_errors(monkeypatch):
    calls = []

    def fake_urlopen(*_a, **_k):
        calls.append(1)
        raise _http_error(404)

    monkeypatch.setattr(pdb_fetch.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(pdb_fetch.FetchError, match="HTTP 404"):
        _call()
    assert len(calls) == 1


def test_http_helper_gives_up_after_max_retries(monkeypatch):
    calls = []

    def fake_urlopen(*_a, **_k):
        calls.append(1)
        raise _http_error(500)

    monkeypatch.setattr(pdb_fetch.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(pdb_fetch.time, "sleep", lambda _s: None)
    with pytest.raises(pdb_fetch.FetchError, match="HTTP 500"):
        _call()
    assert len(calls) == 3  # first attempt plus two retries
    with pytest.raises(ValueError):
        _call(max_retries=-1)


def test_metadata_parsing_handles_missing_resolution(monkeypatch):
    entry = synthetic.make_complex("5EEE", 5, "2024-12-31", resolution=None)
    monkeypatch.setattr(
        pdb_fetch, "_http_get", lambda *_a, **_k: json.dumps(entry.metadata()).encode()
    )
    meta = pdb_fetch.fetch_entry_metadata(
        "5eee",
        entry_api="http://x",
        user_agent="t",
        timeout_s=1,
        max_retries=0,
        backoff_s=0,
    )
    assert meta == {
        "pdb_id": "5EEE",
        "deposit_date": "2024-12-31",
        "release_date": "2024-12-31",
        "resolution": None,
        "title": "synthetic antibody-antigen complex",
    }


def test_fetch_mmcif_reuses_a_file_with_matching_hash(tmp_path, monkeypatch):
    entry = synthetic.make_complex("6FFF", 6, "2020-01-01")
    dest = tmp_path / "6FFF.cif"
    dest.write_text(entry.cif_text(), encoding="utf-8")
    monkeypatch.setattr(
        pdb_fetch, "_http_get", lambda *_a, **_k: pytest.fail("network used")
    )
    kw = dict(
        dest_path=dest,
        files_base="http://x",
        user_agent="t",
        timeout_s=1,
        max_retries=0,
        backoff_s=0,
    )
    first = pdb_fetch.fetch_mmcif("6fff", **kw)
    again = pdb_fetch.fetch_mmcif("6fff", cached_sha256=first["sha256"], **kw)
    assert (
        first["from_cache"]
        and again["from_cache"]
        and first["sha256"] == again["sha256"]
    )


# ── lib/clean.py ────────────────────────────────────────────────────
def test_chain_labels_follow_the_length_thresholds():
    seqs = {
        c: "A" * n
        for c, n in {"a": 29, "b": 30, "c": 250, "d": 251, "e": 500, "f": 501}.items()
    }
    assert clean.classify_chains(seqs) == {
        "a": "peptide",
        "b": "likely_antibody",
        "c": "likely_antibody",
        "d": "mid",
        "e": "mid",
        "f": "likely_antigen",
    }


def test_sequence_extraction_marks_unknown_residues_and_drops_empty_chains(tmp_path):
    entry = synthetic.make_complex("7GGG", 7, "2020-01-01", antigen_len=40)
    entry.chains["H"] = ("A" * 5 + "C" * 5, entry.chains["H"][1][:10])
    entry.non_standard = {"Z": "HOH"}  # a chain that holds only a water molecule
    path = tmp_path / "7GGG.cif"
    path.write_text(entry.cif_text(), encoding="utf-8")
    seqs = clean.extract_chain_sequences(path)
    assert (
        seqs["H"] == "AAAAACCCCC" and "Z" not in seqs and set(seqs) == {"H", "L", "A"}
    )


def test_unreadable_cif_raises_value_error(tmp_path):
    path = tmp_path / "bad.cif"
    path.write_text("not an mmCIF file\n", encoding="utf-8")
    with pytest.raises(ValueError):
        clean.canonical_record(
            path,
            {
                "pdb_id": "X",
                "title": "",
                "deposit_date": None,
                "release_date": None,
                "resolution": None,
            },
            "0",
        )


def test_identity_and_duplicate_rules():
    assert clean.hamming_identity("ABCD", "ABXD") == 0.75
    assert (
        clean.hamming_identity("AB", "ABCD") == 1.0
    )  # compared over the shorter length only
    assert clean.hamming_identity("", "AB") == 0.0
    assert clean.is_duplicate("ABCD", [], 0.95) == (False, 0.0, -1)
    assert clean.is_duplicate("ABCD", ["WXYZ", "ABCD"], 0.95) == (True, 1.0, 1)


# ── lib/status.py ───────────────────────────────────────────────────
def test_status_file_keeps_started_at_and_tolerates_corruption(tmp_path):
    first = status.write(
        tmp_path, "demo", "running", 1, 10, started_at="2026-01-01T00:00:00Z"
    )
    status.write(tmp_path, "demo", "done", 10, 10)
    state = status.read(tmp_path, "demo")
    assert state["started_at"] == "2026-01-01T00:00:00Z" and state["state"] == "done"
    assert set(state) == {
        "stage",
        "state",
        "started_at",
        "updated_at",
        "step",
        "total_steps",
        "checkpoint",
        "resumed_from",
        "error",
        "extra",
    }
    first.write_text("{ torn", encoding="utf-8")
    assert status.read(tmp_path, "demo") is None
    assert status.read(tmp_path, "never-written") is None
