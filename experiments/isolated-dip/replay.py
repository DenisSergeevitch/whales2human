"""Replay T-3498 on local copies of the public data and pinned readers."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import scipy


HERE = Path(__file__).resolve().parent

PINS = {
    "cohort.py": "870ad2ab5ebfa759991e16d51b0d3b25277f53503ff8550d5bde0365d4a243e1",
    "identity.py": "83f1e67a68d47149a923b8f394183614fafd5eb6de51c74f8e07bfabd68d5466",
    "witness.py": "1b6f5dd60ea9fbc9988d382a5f795463f3618dda10c9274ce47ec15499679904",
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
    import identity
    import verify
    import witness

    calls, links, _ = cohort.load(args.data, args.ref)
    assert len(links) == 14593 and cohort.UNIT == verify.S
    by_line = {c.line: i for i, c in enumerate(calls)}
    pair = SimpleNamespace(i=by_line[444], j=by_line[644])
    # The earlier binary test. Require every pair exclusion and the positive example.
    identity.audit(calls, links, [pair])
    witness.applies(calls, [pair], cohort.UNIT)
    assert abs(calls[pair.i].s-calls[pair.j].s) > 18
    verify.verify(calls)


if __name__ == "__main__":
    main()
