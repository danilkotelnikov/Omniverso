"""Tests for make_manifest.py and make_package.py, on a small tree in a temporary directory.

Run: py -3 -B -m pytest code/tools/test_tools.py -p no:cacheprovider
(or `py -3 code/tools/run_tests.py --suite tools`, which writes tools/TEST-LOG.txt)
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_manifest as mm  # noqa: E402
import make_package as mp  # noqa: E402


B_PY = b"print('b')\n"
Z_TXT = b"z\n"


@pytest.fixture(autouse=True)
def _no_storage_roots(monkeypatch):
    for name in ("OMNIVERSO_ALLOWED_ROOT", "OMNIVERSO_ROOT"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture()
def tree(tmp_path):
    """A small repository: three package roots, run output, caches and a file outside the roots."""
    base = tmp_path / "repo"
    files = {
        "code/b.py": B_PY,
        "code/a/z.txt": Z_TXT,
        "code/a/__pycache__/z.cpython-311.pyc": b"x",
        "code/a/stale.pyc": b"x",
        "code/out/result.txt": b"generated",
        "code/training/runs/local/ckpt.pt": b"checkpoint",
        "code/notes.docx": b"x",
        "manuscript/figures/src/fig.py": b"fig\n",
        "manuscript/build/assemble.py": b"asm\n",
        "manuscript/build/out/old.zip": b"old",
        "manuscript/other/ignored.txt": b"not in a root",
    }
    for rel, data in files.items():
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return base


def test_collect_sorts_and_applies_the_exclusions(tree):
    found = [
        p.as_posix()
        for p in mm.collect(
            tree, ["code", "manuscript/figures/src", "manuscript/build"]
        )
    ]
    assert found == [
        "code/a/z.txt",
        "code/b.py",
        "manuscript/build/assemble.py",
        "manuscript/figures/src/fig.py",
    ]  # no runs/, out/, caches, docx


def test_files_under_a_storage_root_inside_the_base_are_excluded(tree, monkeypatch):
    roots = ["code"]
    blob = tree / "code" / "store" / "cache" / "blob.bin"
    blob.parent.mkdir(parents=True)
    blob.write_bytes(b"under a storage root")
    assert "code/store/cache/blob.bin" in [
        p.as_posix() for p in mm.collect(tree, roots)
    ]
    monkeypatch.setenv("OMNIVERSO_ALLOWED_ROOT", str(tree / "code" / "store"))
    assert "code/store/cache/blob.bin" not in [
        p.as_posix() for p in mm.collect(tree, roots)
    ]
    # A storage root that contains the base (a checkout on the storage disk) excludes nothing.
    monkeypatch.setenv("OMNIVERSO_ALLOWED_ROOT", str(tree.parent))
    assert "code/b.py" in [p.as_posix() for p in mm.collect(tree, roots)]


def test_missing_root_and_root_outside_the_base_are_refused(tree):
    with pytest.raises(ValueError):
        mm.collect(tree, ["nothing"])
    with pytest.raises(ValueError):
        mm.collect(tree, [".."])


def test_manifest_files_match_the_file_contents(tree, tmp_path):
    out = tmp_path / "idx"
    assert mm.main(["--base", str(tree), "--out", str(out), "code"]) == 0
    lines = (out / "MANIFEST.sha256").read_bytes().decode().splitlines()
    assert lines == [
        f"{hashlib.sha256(Z_TXT).hexdigest()}  code/a/z.txt",
        f"{hashlib.sha256(B_PY).hexdigest()}  code/b.py",
    ]
    doc = json.loads((out / "MANIFEST.json").read_text())
    assert [f["path"] for f in doc["files"]] == ["code/a/z.txt", "code/b.py"]
    assert [f["bytes"] for f in doc["files"]] == [2, 11] and doc["roots"] == ["code"]
    assert b"\r" not in (out / "MANIFEST.sha256").read_bytes()


def test_package_is_deterministic_sorted_and_stamped(tree, tmp_path):
    first, digest1, count1 = mp.build(tree, tmp_path / "one")
    # Touch a file's modification time: the archive must not change.
    (tree / "code" / "b.py").touch()
    second, digest2, count2 = mp.build(tree, tmp_path / "two")
    assert digest1 == digest2 and count1 == count2 == 6  # 4 files and 2 index files
    with zipfile.ZipFile(first) as zf:
        names = zf.namelist()
        assert names == sorted(names)
        assert names[:2] == ["MANIFEST.json", "MANIFEST.sha256"]
        assert "code/out/result.txt" not in names and not any(
            n.endswith((".pyc", ".docx")) for n in names
        )
        for info in zf.infolist():
            assert info.date_time == (2026, 10, 11, 0, 0, 0)
            assert (
                info.create_system == 3
                and info.external_attr == 0o100644 << 16
                and info.extra == b""
            )
        assert zf.testzip() is None
        listed = zf.read("MANIFEST.sha256").decode().splitlines()
        for line in listed:
            digest, path = line.split("  ", 1)
            assert hashlib.sha256(zf.read(path)).hexdigest() == digest
        assert len(listed) == 4


def test_package_changes_when_a_file_changes(tree, tmp_path):
    _p1, digest1, _ = mp.build(tree, tmp_path / "one")
    (tree / "code" / "b.py").write_bytes(b"print('changed')\n")
    _p2, digest2, _ = mp.build(tree, tmp_path / "two")
    assert digest1 != digest2
