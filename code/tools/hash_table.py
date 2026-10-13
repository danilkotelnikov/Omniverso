"""Print the SHA-256 index of the delivered code as a Markdown pipe table (table tab_s6_hashes).

Run from the repository root:  py -3 -B code/tools/hash_table.py

Rule: the same as code/tools/make_manifest.py. Every file below code/ is listed except files below
a __pycache__, .pytest_cache, out or runs directory, *.pyc and *.docx files and the two index files
MANIFEST.sha256 and MANIFEST.json. Paths are relative to the repository root, use "/" and are sorted
as text. Files are hashed as raw bytes. The script reuses collect() and build_entries() of
make_manifest.py and writes nothing.
"""

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "make_manifest", BASE / "code" / "tools" / "make_manifest.py"
)
mm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mm)

entries = mm.build_entries(BASE, mm.collect(BASE, ["code"]))
print("| Path | Bytes | SHA-256 |")
print(
    "|------------------------------|---------:|----------------------------------------------------------------|"
)
for e in entries:
    print(f"| `{e['path']}` | {e['bytes']} | `{e['sha256']}` |")
print(
    f"\n{len(entries)} files, {sum(e['bytes'] for e in entries)} bytes.",
    file=sys.stderr,
)
