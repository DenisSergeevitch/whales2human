"""Scene 8. Separate a change of membership from measuring new times."""
import argparse
from pathlib import Path

import numpy as np

from sparring_tempo import cases, read, times, trend


def score(a, b):
    keys = set()
    errors = []
    for name, other, focal in (("Ali", b, a), ("Daren", a, b)):
        j, *_, err = cases(other, focal)
        keys.update((name, int(k)+1) for k in j)
        errors.extend(err[:, :2])
    return keys, np.array(errors)


def run(plots, tables):
    ali, daren = (times(8, plots[8][name]) for name in ("Ali", "Daren"))
    keys, err = score(ali, daren)
    j = 43
    i = np.searchsorted(daren, ali[j]-.100, side="right")-1
    assert ("Ali", 44) not in keys and i == 52 and len(keys) == 48
    age = ali[j]-daren[i]
    recent = trend(ali, j)[0]
    extra = recent*trend(daren, i)[1]/4
    actual = (ali[j+3]-ali[j])/3
    loss = 1000*np.abs([recent-actual, recent+extra-actual])
    print("Ali 44, Daren", i+1, "age ms", 1000*age, "loss if admitted", loss)
    print("figure MAE", err.mean(axis=0), "append this case only", (err.sum(axis=0)+loss)/49)
    # Even granting rounding up to the next half unit in the last place.
    print("drop in total error at least (ms)",
          err.sum(axis=0)-49*(np.array([17.799, 17.436])+.0005))
    if tables:
        data = [np.loadtxt(path, ndmin=1) for path in tables]
        for x, size in zip(data, (82, 53)):
            if x.shape != (size,) or not np.isfinite(x).all() or not (np.diff(x) > 0).all():
                raise ValueError(f"Expected {size} increasing times in seconds")
        other, raw = score(*data)
        print("table", len(other), "MAE", raw.mean(axis=0))
        print("added", sorted(other-keys), "removed", sorted(keys-other))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--times", type=Path, nargs=2, metavar=("ALI", "DAREN"))
    args = parser.parse_args()
    run(read(args.pdf), args.times)
