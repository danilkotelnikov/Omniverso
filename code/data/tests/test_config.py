"""Tests for `lib/config.py`: the stdlib reader for the package's YAML subset."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lib import config

DATA_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["data.yaml", "split.yaml"])
def test_shipped_configs_parse_like_pyyaml(name):
    yaml = pytest.importorskip(
        "yaml", reason="PyYAML is only used here as a cross-check"
    )
    path = DATA_ROOT / "config" / name
    assert config.load(path) == yaml.safe_load(path.read_text(encoding="utf-8"))


def test_scalars_lists_comments_and_nesting():
    text = """
# header comment
a: 1
b: 2.5            # trailing comment
c: "quoted # not a comment"   # but this is
d: [1, 2.0, "x", yes]
e:
  f: ~
  g:
    - 7bz5   # id
    - 1e10
    - "0001"
  h: null
i: no
j: 2025-01-01
k:
"""
    assert config.parse_yaml(text) == {
        "a": 1,
        "b": 2.5,
        "c": "quoted # not a comment",
        "d": [1, 2.0, "x", True],
        "e": {"f": None, "g": ["7bz5", "1e10", "0001"], "h": None},
        "i": False,
        "j": "2025-01-01",
        "k": None,
    }


@pytest.mark.parametrize(
    "text",
    [
        "just text",  # no key
        "a: 1\n  b: 2",  # unexpected indent
        "a: {x: 1}",  # flow mapping with bare keys
        "a: [1, 2",  # unterminated list
        "- a\n- b",  # top level is a list
        "a:\n\tb: 1",  # tab indentation
    ],
)
def test_unsupported_or_malformed_input_is_refused(text):
    with pytest.raises(ValueError):
        config.parse_yaml(text)


def test_load_reads_json_and_reports_missing_files(tmp_path):
    path = tmp_path / "c.json"
    path.write_text(json.dumps({"paths": {"x": "a/b"}}), encoding="utf-8")
    cfg = config.load(path)
    assert cfg == {"paths": {"x": "a/b"}}
    with pytest.raises(FileNotFoundError):
        config.load(tmp_path / "absent.yaml")
    path.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValueError):
        config.load(path)


def test_storage_guard_refuses_paths_outside_the_allowed_root(tmp_path, monkeypatch):
    storage = tmp_path / "storage"
    monkeypatch.setenv("OMNIVERSO_ALLOWED_ROOT", str(storage))
    inside = config.resolve_paths({"paths": {"a": "x/y"}}, storage / "data")
    assert inside["a"] == storage / "data" / "x" / "y"
    for cfg, root in [
        ({"paths": {"a": "x"}}, tmp_path / "home"),  # root outside
        ({"paths": {"a": "../../escape"}}, storage / "data"),  # '..' leaves the root
        ({"paths": {"a": str(tmp_path / "abs")}}, storage / "data"),
    ]:  # absolute path outside
        with pytest.raises(ValueError, match="outside OMNIVERSO_ALLOWED_ROOT"):
            config.resolve_paths(cfg, root)
    monkeypatch.delenv("OMNIVERSO_ALLOWED_ROOT")
    assert (
        config.resolve_paths({"paths": {"a": "x"}}, tmp_path / "home")["a"]
        == tmp_path / "home" / "x"
    )


def test_resolve_paths_places_relative_entries_under_the_root(tmp_path):
    absolute = tmp_path / "elsewhere"
    resolved = config.resolve_paths(
        {"paths": {"a": "x/y", "b": str(absolute)}}, tmp_path / "root"
    )
    assert resolved == {"a": tmp_path / "root" / "x" / "y", "b": absolute}
    with pytest.raises(ValueError):
        config.resolve_paths({}, tmp_path)
