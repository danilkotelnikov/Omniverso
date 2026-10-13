"""Shared fixtures for the data tests. Nothing here uses the network.

`data_stage` and `split_stage` load the two stage files by path (their names
start with a digit, so they cannot be imported by name). `fake_rcsb` installs
`FakeRcsb` in place of the HTTP helper, and `data_config` writes a data
configuration with chosen entries.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

DATA_ROOT = Path(__file__).resolve().parents[1]
for path in (DATA_ROOT, DATA_ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import synthetic  # noqa: E402
from lib import config, pdb_fetch  # noqa: E402


def _load_stage(filename: str):
    spec = importlib.util.spec_from_file_location(
        "stage_" + filename.split("_")[0], DATA_ROOT / "stages" / filename
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(autouse=True)
def _storage_guard_off(monkeypatch):
    """The storage guard is opt-in; the tests that exercise it set the variable themselves."""
    monkeypatch.delenv("OMNIVERSO_ALLOWED_ROOT", raising=False)


@pytest.fixture(scope="session")
def data_stage():
    return _load_stage("01_data.py")


@pytest.fixture(scope="session")
def split_stage():
    return _load_stage("01b_split.py")


@pytest.fixture()
def data_config(tmp_path):
    """Return a function that writes data.yaml's content with chosen entries to tmp_path."""

    def make(entries: list[str], **overrides) -> Path:
        cfg = config.load(DATA_ROOT / "config" / "data.yaml")
        cfg["web"]["entries"] = entries
        for dotted, value in overrides.items():
            section, key = dotted.split("__")
            cfg[section][key] = value
        out = tmp_path / "data_test_config.json"
        out.write_text(json.dumps(cfg), encoding="utf-8")
        return out

    return make


@pytest.fixture()
def fake_rcsb(monkeypatch):
    """Return a function that installs a `FakeRcsb` serving the given entries."""

    def install(entries):
        cfg = config.load(DATA_ROOT / "config" / "data.yaml")["network"]
        fake = synthetic.FakeRcsb(entries, cfg["entry_api"], cfg["files_base"])
        monkeypatch.setattr(pdb_fetch, "_http_get", fake)
        return fake

    return install
