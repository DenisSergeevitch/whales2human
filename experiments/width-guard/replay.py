"""Reproduce T-3381 with the archive outside the repository."""
import argparse
from pathlib import Path
import sys

import scipy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check
import cohort
import guard
import identity
import witness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Directory containing S19A and S06")
    parser.add_argument("--ref", type=Path, default=HERE.parent,
                        help="Directory containing the two T-429 readers")
    args = parser.parse_args()
    if scipy.__version__ != "1.17.0":
        raise ValueError("Use the specified SciPy 1.17.0 for solver tie handling")
    calls, links, traces = cohort.load(args.data, args.ref)
    check.synthetic()
    for level in range(3):
        retained = guard.screen(calls, links, level)
    if not retained:
        print("No primary comparison. Stop before movement scoring and calibration.")
        return
    identity.audit(calls, links, retained)
    witness.applies(calls, retained, cohort.UNIT)
    from score import Score, adverse, observations
    from calibrate import simulate
    design = Score(calls, retained)
    worst, near = adverse(design, calls, retained)
    y = observations(design, calls, retained, traces)
    check.sensor_check(args.data, retained[0], calls, traces, cohort.movement)
    simulate(design, calls, retained, y, worst, near)


if __name__ == "__main__":
    main()
