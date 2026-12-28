"""Synthetic T-3305 forecasts. 'pair' means two simulated direct sources."""
import csv
from pathlib import Path
import sys
import numpy as np
import scipy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import original
from scenes import GRID, PANELS, T, observations

LENGTHS = (280, 250, 89.037)
MARGIN = .119075


def pass_margin(row):
    return row["image"]-row["two"] > MARGIN and row["two"] < row["constant"]


def quality(row):
    return all(row[k+"_physical"] and not row[k+"_cap"] for k in ("image", "two"))


def controls():
    v = (2, -1, .5)
    expected = {"side": (.384487, .265412, 1.940386),
                "pair": (1.279620, .366249, 2.098465)}
    for panel, losses in expected.items():
        d, lag = observations(panel, v)
        row, _ = original.models(T, d, lag, 280)
        got = [row[k] for k in ("image", "two", "constant")]
        print(panel, *got, file=sys.stderr, flush=True)
        if np.max(abs(np.array(got)-losses)) > .001:
            raise RuntimeError("Reference control not reproduced")


def evaluate(panel, velocity):
    d, lag = observations(panel, velocity)
    good = True
    for length in LENGTHS:
        scores, _ = original.models(T, d, lag, length)
        yield dict(panel=panel, x=velocity[0], y=velocity[1], z=velocity[2],
                   length=length, **scores)
        good = good and quality(scores)
        if not pass_margin(scores) or (length == 250 and not good):
            break


def main():
    print("numpy", np.__version__, "scipy", scipy.__version__, file=sys.stderr)
    controls()
    if sys.argv[1:] == ["--controls"]:
        return
    if sys.argv[1:]:
        raise SystemExit("use no argument for the whole grid or --controls")
    writer = None
    for panel in PANELS:
        for velocity in GRID:
            for row in evaluate(panel, velocity):
                if writer is None:
                    writer = csv.DictWriter(sys.stdout, list(row), lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
            sys.stdout.flush()
        print(panel, "complete", len(GRID), file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
