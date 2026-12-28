"""The files that type_files() in tools/null_bench.py imitates, and how the false
alarms of its two shuffles move with the number of files and of types.

Set D to a folder holding S782M/data_MedSpermWhales_AnalysedCodas.csv.
No arguments. Prints counts and rates only."""
import csv
import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import null_bench as nb  # noqa: E402

FILE = Path(os.environ.get("D", ".")) / "S782M" \
    / "data_MedSpermWhales_AnalysedCodas.csv"
SHA256 = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def cut(x):
    return x[np.append(True, x[1:] != x[:-1])]


def shape(files):
    """Numbers of the files before and after repeats are cut."""
    n = [len(x) for x in files]
    share = np.sort(np.bincount(np.concatenate(files)))[::-1] / sum(n)
    left = [len(c) - 1 for c in map(cut, files) if len(c) > 1]
    return (f"{len(files)} files, {sum(n)} codas, median {np.median(n):.1f}, "
            f"SD of log {np.std(np.log(n)):.2f}, longest {max(n)}; "
            f"{sum(share > 0)} types, shares "
            + " ".join(f"{v:.2f}" for v in share[:8])
            + f"; {len(left)} files with {sum(left)} changes of type")


def alarms(test, world, studies=2000, **knobs):
    p = nb.pvalues(test, world, studies, **knobs)
    share, low, high = (100 * v for v in nb.rates(p)[.05])
    return f"{share:5.1f} ({low:.1f}-{high:.1f})"


def main():
    raw = FILE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA256, FILE.name
    number, place = {}, defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["codacontam"] == "clean" and r["codatype"] not in ("", "NA"):
            kind = number.setdefault(r["codatype"], len(number))
            place[r["loc"]][r["date"], r["file"]].append(
                (int(r["codanum"]), kind))
    real = {k: [np.array([t for _, t in sorted(v)]) for v in f.values()]
            for k, f in place.items()}
    for k, files in real.items():
        print(f"S782M {k}: {shape(files)}")

    print("\nThe same files, each put in random order, then repeats cut: "
          "alarms at .05, per cent,\n  equal types meet and are dropped, "
          "equal types never meet; 500 studies")
    real["both"] = sum(real.values(), [])
    for k, files in real.items():
        def world(rng):
            mixed = [cut(rng.permutation(x)) for x in files]
            return [x for x in mixed if len(x) > 1]
        print(f"  {k:5s}", *(alarms(t, world, 500) for t in
                             (nb.shuffle_types, nb.shuffle_apart)), flush=True)

    print("\nMade files: number of files, number of types, the same alarms; "
          "2000 studies")
    for kinds in (8, 28):
        for count in (20, 60, 160):
            print(f"  {count:3d} {kinds:2d}",
                  *(alarms(t, nb.type_files, count=count, kinds=kinds) for t in
                    (nb.shuffle_types, nb.shuffle_apart)), flush=True)

    print("\nThe real files again, in random order only inside each half of a "
          "file, then repeats cut:\n  the mix of types can change at the "
          "middle; the same alarms; 500 studies")
    for k, files in real.items():
        def halves(rng):
            mixed = [cut(np.concatenate([rng.permutation(h) for h in
                                         np.array_split(x, 2)]))
                     for x in files]
            return [x for x in mixed if len(x) > 1]
        print(f"  {k:5s}", *(alarms(t, halves, 500) for t in
                             (nb.shuffle_types, nb.shuffle_apart)), flush=True)


if __name__ == "__main__":
    main()
