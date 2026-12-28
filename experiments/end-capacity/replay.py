"""Replay T-3466 on local copies of the public data and pinned readers."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import sys
import json

import numpy as np
import scipy


HERE = Path(__file__).resolve().parent

PINS = {
    "cohort.py": "870ad2ab5ebfa759991e16d51b0d3b25277f53503ff8550d5bde0365d4a243e1",
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Directory with S19A and S06 subdirectories")
    parser.add_argument("pair", type=Path, help="Pinned experiments/width-guard directory")
    parser.add_argument("--ref", type=Path, default=HERE.parent, help="T-429 experiments directory")
    args = parser.parse_args()
    if not __debug__ or sys.version_info[:2] != (3, 12):
        raise RuntimeError("Use Python 3.12 with assertions enabled")
    if (np.__version__, scipy.__version__) != ("2.3.5", "1.17.0"):
        raise RuntimeError("Use the planned NumPy and SciPy releases")
    for file, digest in PINS.items():
        with (args.pair / file).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected #3381 revision for "+file)
    sys.path[:0] = [str(HERE), str(args.pair.resolve())]
    import cohort
    import deletions
    import tiny
    import verify

    calls, links, _ = cohort.load(args.data, args.ref)
    assert len(links) == 14593 and cohort.UNIT == verify.S

    def load(name):
        return json.loads((HERE / (name+".json")).read_text())

    full, half = load("full"), load("half")
    tiny.test()
    first = verify.verify(calls, full, 1)
    second = verify.verify(calls, half, 2)
    controls = load("controls")
    verify.extra_checks(calls, full, half, controls)
    assert first == (4, 4) and second == (1, 1)
    deletions.check(calls, full, half, controls, load("deletions"))


if __name__ == "__main__":
    main()
