from test_support import run_test
from pathlib import Path
import re
from train import CACHE_VARIABLES


def check():
    root = Path(__file__).resolve().parents[1]
    # Byte sequences keep the scanner's own source free of forbidden identifiers.
    tokens = [
        bytes(sequence)
        for sequence in (
            (98, 111, 108, 116, 122, 103, 101, 110),
            (99, 111, 109, 112, 108, 101, 120, 97),
            (102, 114, 111, 109, 95, 112, 114, 101, 116, 114, 97, 105, 110, 101, 100),
            (
                112,
                121,
                116,
                111,
                114,
                99,
                104,
                95,
                109,
                111,
                100,
                101,
                108,
                46,
                98,
                105,
                110,
            ),
            (
                109,
                111,
                100,
                101,
                108,
                46,
                115,
                97,
                102,
                101,
                116,
                101,
                110,
                115,
                111,
                114,
                115,
            ),
        )
    ]
    count = 0
    for path in root.rglob("*"):
        if path.is_file():
            count += 1
            raw = path.read_bytes().lower()
            for token in tokens:
                assert token not in raw, (path, token)
    environment = (root / "scripts" / "env_fox2.sh").read_text(encoding="utf-8")
    required = ("OMNIVERSO_ROOT", *CACHE_VARIABLES)
    for variable in required:
        assert re.search(r"export\s+" + variable + r"=", environment), variable
    assert "mountpoint -q /mnt/fox2" in environment
    assert "return 1" in environment and "exit 1" in environment
    return {
        "scanned_files": count,
        "forbidden_tokens": len(tokens),
        "environment_variables": len(required),
        "matches": 0,
    }


if __name__ == "__main__":
    run_test("A14", check)
