"""Replay T-3439 on local copies of the public data and pinned readers."""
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
    "guard.py": "af22d60016f9acf8cfbf96204294efdb39b8f142579c1b8ad0346a7460b663b7",
    "identity.py": "83f1e67a68d47149a923b8f394183614fafd5eb6de51c74f8e07bfabd68d5466",
    "check.py": "c256758051238d8fcb50bdaac547d7cf5b00db66121b362779fc13b10fa285d9",
    "clipping.py": "5551957a1d1866754c773bb21ad15a5db956af2eac5418570fdc90f8af205ebc",
    "witness.py": "1b6f5dd60ea9fbc9988d382a5f795463f3618dda10c9274ce47ec15499679904",
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Directory with S19A and S06 subdirectories")
    parser.add_argument("pair", type=Path, help="Pinned experiments/width-guard directory")
    parser.add_argument("--ref", type=Path, default=HERE.parent, help="T-429 experiments directory")
    parser.add_argument("--extension", action="store_true",
                        help="Only the supplemental census, no movement scores")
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
    import certify
    import clipping
    import cohort
    import filters
    import motion
    import power
    import small
    import triples
    import witness

    calls, links, traces = cohort.load(args.data, args.ref)
    certify.abstract()
    by_line = {c.line: i for i, c in enumerate(calls)}
    pair = SimpleNamespace(i=by_line[444], j=by_line[644])
    witness.applies(calls, [pair], cohort.UNIT)
    clipping.run(args.data / "S19A/retag.csv")

    if args.extension:
        import extension
        extension.census(calls, links)
        return

    idx = triples.inventory(calls, links)
    triples.wider_limit(calls)
    kept = filters.run(calls, idx, "primary")
    if not kept:
        print("No positive support, stop before movement scoring")
        return
    certify.challenge(calls, kept, "primary")
    certify.exact(calls, kept)
    small.applies(calls, kept, cohort.UNIT)
    certify.clipping_limit(calls, kept)
    for name in ("all_paces", "half", "arbitrary"):
        alt = filters.run(calls, [r.ids for r in kept], name)
        certify.challenge(calls, alt, name)

    chosen = motion.select(calls, kept)
    if not chosen:
        print("No disjoint support, stop before movement scoring")
        return
    study = motion.Study(calls, chosen)
    y = motion.describe(study, traces)
    motion.raw_check(args.data, study, traces)
    power.simulation(study, calls, y)


if __name__ == "__main__":
    main()
