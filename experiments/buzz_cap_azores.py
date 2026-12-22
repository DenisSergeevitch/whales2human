"""T-742. Post hoc phase sensitivity on Tønnesen's sw17_196a annotation list."""
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_cap_replay import measure
from buzz_cap_replay_check import count

MAT = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"


def events(path):
    if sha256(path.read_bytes()).hexdigest() != MAT:
        raise ValueError("Expected Tønnesen sw17_196a_data.mat")
    archive = loadmat(path, simplify_cells=True)["whale"]
    starts, first = [], []
    dives = 0
    for row in archive:
        marks = np.atleast_1d(row["buzz_start"])
        if not np.isfinite(row["buzz_no"]):
            assert not np.isfinite(marks).any()
            continue
        trains = [row["CLbuzz"]] if row["buzz_no"] == 1 else row["CLbuzz"]
        assert len(marks) == len(trains) == row["buzz_no"]
        dives += 1
        for t, train in zip(marks, trains):
            initial = np.atleast_1d(train)[0]
            assert np.isfinite(t) and abs(initial-t) < 1e-7
            starts.append(Decimal(str(t)))
            first.append(Fraction(str(initial)))
    assert len(starts) == len(set(starts)) and starts == sorted(starts)
    print("dives, with marks, starts", len(archive), dives, len(starts))
    return starts, first


def replay(times, clicks, offset, origin=0):
    # Preserve the relative clock phase when moving the common origin.
    _, known, forced = measure([x-origin for x in times], offset)
    assert count({x-origin for x in clicks}, Fraction(offset)) == (known, forced)
    return known, forced


def main(path):
    times, clicks = events(path)
    for shift in ("35.2", "0", "10", "20", "30"):
        print("phase, multiple, forced", shift, *replay(times, clicks, shift))
    values = [replay(times, clicks, "35.2", k) for k in range(60)]
    scored = [(Fraction(m, n), k, n, m) for k, (n, m) in enumerate(values) if n]
    print("anchors with no multiple bin", len(values)-len(scored))
    if scored:
        for label, (rate, k, n, m) in [("minimum", min(scored)), ("maximum", max(scored))]:
            print(label, "origin, multiple, forced, fraction", k, n, m, float(rate))
        print("reached half", sum(2*m >= n for _, _, n, m in scored), "of", len(scored))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
