"""T-3326. Post hoc sensitivity to nearby timing errors and to the choice of rival."""

import csv
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cancel
from mixtures import arc, conditions, deployments

SHIFTS = (0, 1, 2, 4, 8)


def score(wave, a, b):
    values = (cancel.agreement(wave, a, b), cancel.agreement(wave, b, a))
    return -np.inf if None in values or np.array_equal(a, b) else min(values)


def rivals(blocks, block, x, y):
    alternatives = [
        z
        for key, files in blocks.items()
        if key != block
        for file in files
        for z in file
        if min(abs(arc(z.bearing, d.bearing)) for d in (x, y)) >= 200
    ]
    # Stable ties retain block, file, rank order.
    return sorted(alternatives, key=lambda z: np.linalg.norm(z.delay - y.delay))


def one_setting(x, y, rank, ms, db, others, row):
    half = ms * 8 * (1 if rank % 2 else -1)
    mixes = conditions(x, y, 8000 - half, 8000 + half, db)
    a, b = x.response, y.response
    result = []
    for shift in SHIFTS:
        passes = []
        for offset in (-shift, shift) if shift else (0,):
            start = 8000 + offset * 16 - 64
            waves = [cancel.spectra(m[start : start + 128]) for m in mixes]
            calls = [cancel.decide(w, a, b) for w in waves]
            if not shift:
                keys = ("both", "onlyA", "onlyB", "background", "delayed")
                if calls != [int(row[k]) for k in keys] or (x.t, y.t) != (int(row["a"]), int(row["b"])):
                    raise ValueError("unshifted cases differ")
                true = score(waves[0], a, b)
                alt = np.array([score(waves[0], a, z.response) for z in others])
            passes.append(np.array(calls) == 1)
        result.append(np.mean(passes, axis=0))
    if not len(others):
        return result, None
    own, nearest = true > 0.5, alt[0] > 0.5
    return result, [
        len(others),
        np.mean(alt > 0.5),
        np.max(alt) > 0.5,
        true > np.max(alt),
        own and not nearest,
        own and nearest,
        not own and nearest,
        not own and not nearest,
    ]


def show(label, shifts, rivals):
    print(
        f"{label:5}",
        f"{rivals[0]:6.1f}",
        *[f"{100 * v:6.2f}" for v in rivals[1:]],
        " |",
        *[f"{100 * r[0]:6.2f}" for r in shifts],
    )


def inspect(dev, blocks, published):
    print("Block rivals   avg%   any%   top%   own%  both%   alt%  none%  |   0 ms   1 ms   2 ms   4 ms   8 ms")
    groups, tests = [], []
    for key, donors in blocks.items():
        timing, competition = [], []
        for rank, (x, y) in enumerate(zip(*donors, strict=False), 1):
            if abs(arc(x.bearing, y.bearing)) < 200:
                continue
            alts = rivals(blocks, key, x, y)
            for ms, db in itertools.product(range(4), (-6, 0, 6)):
                row = published.pop((dev, key, rank, ms, db))
                shifts, trial = one_setting(x, y, rank, ms, db, alts, row)
                timing.append(shifts)
                if trial is not None:
                    competition.append(trial)
        if len(competition) != len(timing):
            print("Settings without a rival", len(timing) - len(competition))
        groups.append(np.mean(timing, axis=0))
        tests.append(np.mean(competition, axis=0))
        show(key, groups[-1], tests[-1])
    avg = np.mean(groups, axis=0)
    show("Mean", avg, np.mean(tests, axis=0))
    print("Shift  both%  onlyA  onlyB  noise   copy")
    for ms, values in zip(SHIFTS, avg, strict=True):
        print(f"{ms:2}ms", *[f"{100 * v:6.2f}" for v in values])


def run(development, test):
    with (HERE / "test/mix.csv").open() as f:
        published = {
            (r["year"], r["block"], int(r["rank"]), int(r["ms"]), int(r["db"])): r
            for r in csv.DictReader(f)
            if int(r["ms"]) < 4
        }
    for panel, folder in (("development", development), ("test", test)):
        clipping = []
        for dev, _, blocks, _ in deployments(folder, panel, clipping):
            print(
                dev,
                "donors",
                len(clipping),
                "sample-channel exceedances (cut, centre, background, flanks)",
                *np.sum(clipping, axis=0),
            )
            clipping.clear()
            if panel == "test":
                inspect(dev, blocks, published)
    if published:
        raise ValueError("missing settings")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
