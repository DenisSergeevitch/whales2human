"""T01 / #333 post hoc checks. Rebuild #100 and the transfer from two raw tables."""
import argparse
import csv
from collections import Counter
import hashlib
from itertools import product
from pathlib import Path

import numpy as np
import rdata

S23 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
S160W = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
TRAIN = "241a 241b 243a 244a 245a 248b 250a 259a 259b".split()
TEST = ["255b", "255c", "255d"]


def load(csv_path, r_path):
    if (hashlib.sha256(csv_path.read_bytes()).hexdigest() != S23 or
            hashlib.sha256(r_path.read_bytes()).hexdigest() != S160W):
        raise ValueError("Check S23 and S160W hashes")
    # Each array has columns for clock (s), depth, mark, strokes and source locator.
    starts = {"199a": 47147, "199b": 52995, "199c": 61032}
    data = {k: [] for k in starts}
    with csv_path.open(newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            k = row["tagid"].removeprefix("sw05_")
            if k in starts:
                t = starts[k] + round(float(row["sfromtot"]))
                data[k].append([t, float(row["depth"]), int(row["buzz"]), np.nan, i])
    raw = rdata.read_rda(r_path)
    f = raw["mtab"]
    for k in TRAIN + TEST:
        mask = (f.ind == "sw19_" + k) & raw["fitBool_baseline"]
        x = f.loc[mask, ["datetime", "depth_first", "BUZZ_pres", "fluken"]]
        data[k] = np.column_stack((x.to_numpy(dtype=float), np.flatnonzero(mask) + 1))
        data[k][:, 0] = np.round(data[k][:, 0], 3)
    return {k: np.asarray(v) for k, v in data.items()}, f[["UPAS_2h", "TS", "NS"]]


def windows(track, past, ahead):
    n = past + ahead
    # Each track is on a one-minute grid with some study periods removed.
    assert np.all(np.diff(track[:, 0]) >= 60)
    for i in np.flatnonzero(np.isclose(track[n:, 0] - track[:-n, 0], n*60, rtol=0)):
        yield i + past


def cases(data, keys):
    """Match donor bins backwards by elapsed seconds, independent of clock phase."""
    for k in keys:
        b = data[k]
        other = [a for a in keys if a != k]
        for j in windows(b, 2, 2):
            t, z = b[j, :2]
            if z < 50:
                continue
            donors, layers, flags = [], [], []
            for name in other:
                a = data[name]
                lag = t - a[1:, 0]  # end of each candidate minute
                hit = np.flatnonzero((lag >= 60) & (lag < 120) & (np.diff(a[:, 0]) == 60))
                if hit.size == 1:
                    i = hit[0]
                    donors.append((name, i))
                    layers.append(a[i:i+2, 1].mean())
                    flags.append(a[i, 2])
            if sorted(flags) != [0, 1]:
                continue
            delta = z - b[j-2, 1]
            p = max(0, z + delta/2)
            steps = np.clip(np.array(layers) - p, -10, 10)
            if np.ptp(steps) >= 10:
                yield k, j, donors, flags.index(1), np.array(layers), p + steps


def direction(data, rows, end=0):
    eligible, selected, ties = Counter(), Counter(), 0
    shared, buzz, blind, retained = [], [], [], []
    for k, j, _, pos, layers, choices in rows:
        b = data[k]
        target = b[j+2, 1]
        shared.append(abs(choices.mean() - target))
        buzz.append(abs(choices[pos] - target))
        if j < end+2 or b[j, 0] - b[j-end-2, 0] != 60*(end+2):
            continue
        z = b[j-end, 1]
        delta = z - b[j-end-2, 1]
        allowed = delta * (layers - z) <= 0
        eligible[int(allowed.sum())] += 1
        if allowed[pos]:
            selected[int(allowed.sum())] += 1
            if delta == 0:
                ties += 1
                continue
            guess = np.argmin(layers) if delta > 0 else np.argmax(layers)
            blind.append(abs(choices[guess] - target))
            retained.append((pos == guess, buzz[-1]))
    print("informative / Shared / Buzz", len(rows), np.mean(shared), np.mean(buzz))
    print("lookback", end, "allowed", dict(eligible), "retained", dict(selected),
          "zero motion", ties, "agree", sum(x[0] for x in retained), "/", len(blind))
    if blind:
        print("MAE direction / Buzz on moving subset", np.mean(blind),
              np.mean([x[1] for x in retained]))


def depth_only(data, rows, details):
    """Keep the one-mark gate. Ignore which donor carries the mark."""
    disagree, marks, quarters = Counter(), set(), set()
    errors = []
    for k, j, donors, pos, layers, choices in rows:
        b = data[k]
        deep = int(np.argmax(layers))
        y = b[j+2, 1]
        diff = abs(choices[deep] - choices[pos])
        errors.append((abs(choices[deep] - y), abs(choices[pos] - y), diff))
        if deep != pos:
            disagree[k] += 1
            tag, index = donors[pos]
            loc = int(data[tag][index, 4])
            marks.add(loc)
            quarters.add(int(b[j, 0] // 900))
            if details:
                print("disagree", k, int(b[j, 4]), tag, loc, *errors[-1][:2])
    print("depth disagreements / bins / quarters", dict(disagree), len(marks), len(quarters))
    print("MAE deeper / Buzz / upper bound on MAE gap", *np.mean(errors, axis=0))
    print("Buzz wins over deeper", sum(cue < deep for deep, cue, _ in errors))


def blend(data, rows):
    """With a 10 m step, loss is 10 times the distance to the target ratio."""
    ratios = []
    for k, j, _, pos, _, choices in rows:
        shared = choices.mean()
        step = choices[pos] - shared
        assert abs(abs(step) - 10) < 1e-9
        ratios.append((data[k][j+2, 1] - shared) / step)
    ratios.sort()
    # Any median minimizes the absolute loss. Restrict weights to [0, 1].
    lo, hi = ratios[(len(rows)-1)//2], ratios[len(rows)//2]
    print("optimal Buzz weights", *np.clip([lo, hi], 0, 1))


def setting(data, rows, flags):
    """Describe background flags once per used minute, outside the forecast."""
    used = set()
    for k, j, donors, _, _, _ in rows:
        used.update(data[k][j-5:j+3, 4].astype(int))
        for a, i in donors:
            used.update(data[a][i-5:i+2, 4].astype(int))
    background = flags.iloc[np.array(sorted(used)) - 1]
    assert not background.isna().any().any()
    print("unique minutes including histories", len(used),
          {str(k): int(n) for k, n in background.sum().items()})


def verify(data, rows, path, *, old):
    """Check all nominal informative rows and errors against a saved CLI run."""
    observed, histories = {}, {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        v = line.split()
        if v[:2] == ["case", "0"] and (float(v[10]) >= 10 if old else v[8] == "1"):
            loc = int(v[4] if old else v[3])
            assert loc not in observed
            observed[loc] = v
        if not old and v[:1] == ["history"] and v[1].isdigit():
            assert int(v[1]) not in histories
            histories[int(v[1])] = np.array(v[2:], float)
    assert len(observed) == len(rows)
    for k, j, donors, pos, layers, choices in rows:
        b = data[k]
        loc = int(b[j, 4])
        r = observed.pop(loc)
        assert r[2] == (k[-1] if old else k)
        z, y = b[j, 1], b[j+2, 1]
        delta = z - b[j-2, 1]
        prior = int(delta * (layers[pos] - z) > 0)
        metadata = [loc, *(data[a][i, 4] for a, i in donors), b[j+2, 4], pos]
        pred = np.array([max(0, z + delta/2), choices.mean(), choices[pos], choices[1-pos]])
        if old:
            actual, expected = r[4:], [*metadata, prior, np.ptp(choices)]
        else:
            actual, expected = r[3:22], [*metadata, 1, prior, *layers, z, y, *pred]
            t = round(b[j, 0] * 1000)
            lags = [t - round(data[a][i+1, 0] * 1000) for a, i in donors]
            assert list(map(int, r[22:])) == [t % 86_400_000, *lags]
        np.testing.assert_allclose(np.array(actual, float), [*expected, *abs(pred-y)],
                                   rtol=0, atol=1e-8, err_msg=f"row {loc}")
    print("verified source rows and errors", len(rows))
    return histories


def state(a, j):
    z = a[j, 1]
    return [z/200, (z-a[j-1, 1])/50, (z-a[j-2, 1])/100, (z-a[j-5, 1])/200,
            a[j-2:j, 3].sum()/10, a[j-2:j, 2].mean()]


def history(data, rows, details, reference):
    train = np.array([state(a, j) + [a[j+2, 1]-a[j, 1], a[j, 2]]
                      for k in TRAIN for a in [data[k]] for j in windows(a, 5, 2)])
    assert np.isfinite(train).all()
    print("history training", len(train))

    def nearest(key, j):
        a = data[key]
        assert j >= 5 and a[j, 0] - a[j-5, 0] == 300
        d = np.linalg.norm(train[:, :6] - state(a, j), axis=1)
        return train[np.argsort(d, kind="stable")[:50]]

    scores, cycles = [], []
    for k in TEST:
        group, labels = [], []
        for tag, j, donors, pos, layers, original in rows:
            if k != tag:
                continue
            b = data[k]
            y = b[j+2, 1]
            p = max(0, b[j, 1] + np.median(nearest(k, j)[:, 6]))
            choices = p + np.clip(layers - p, -10, 10)
            counts = np.array([nearest(*d)[:, 7].sum() for d in donors])
            odds = (1 + counts) / (51 - counts)
            weighted = choices @ odds / odds.sum()
            likely = choices[counts.argmax()] if counts[0] != counts[1] else choices.mean()
            guesses = np.array([p, weighted, choices[pos], choices.mean(), likely])
            if reference is not None:
                loc = int(b[j, 4])
                expected = [*counts, *guesses[:3], *abs(guesses[:3] - y)]
                np.testing.assert_allclose(reference.pop(loc), expected, rtol=0, atol=1e-8,
                                           err_msg=f"history row {loc}")
            end = b[j+2, 0] if k == "255d" else data["255d"][dict(donors)["255d"]+1, 0]
            kept = end <= data["255d"][-1, 0] - 1800
            gain = abs(original.mean() - y) - abs(original[pos] - y)
            scores.append([TEST.index(k), b[j, 0]//900, kept, gain, *abs(guesses - y)])
            group.append(abs(choices - y))
            labels.append(pos)
            if details:
                print("audit", int(b[j, 4]), *(int(data[a][i, 4]) for a, i in donors),
                      pos, *original, y, *guesses)
        cycles.append([sum(cost[label] for cost, label in zip(group, np.roll(labels, i)))
                       for i in range(len(labels))])

    if reference is not None:
        assert not reference
        print("verified history predictions and errors", len(scores))
    x = np.array(scores)
    print("n / original saving / MAEs own, context, buzz, equal, likely / context saving")
    for title, sub in [("all", x), ("trim", x[x[:, 2] == 1]), ("removed", x[x[:, 2] == 0]),
                       *(("omit "+k, x[x[:, 0] != i]) for i, k in enumerate(TEST))]:
        print(title, len(sub), *sub[:, 3:].mean(axis=0), np.mean(sub[:, 5] - sub[:, 6]))
    gain = x[:, 5] - x[:, 6]
    drops = [gain[x[:, 1] != q].mean() for q in set(x[:, 1])]
    better = sum(sum(c) <= x[:, 6].sum() + 1e-9 for c in product(*cycles))
    print("drop quarter", min(drops), max(drops), "rotation MAE / at least as good / total",
          sum(np.mean(c) for c in cycles)/len(x), better, np.prod(list(map(len, cycles))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s23", type=Path)
    parser.add_argument("s160w", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--verify", nargs=2, type=Path, metavar=("REPLAY", "TRANSFER"),
                        help="check saved buzz_depth and buzz_choice --details outputs")
    args = parser.parse_args()
    tracks, flags = load(args.s23, args.s160w)
    old = list(cases(tracks, ["199a", "199b", "199c"]))
    test = list(cases(tracks, TEST))
    reference = None
    if args.verify:
        verify(tracks, old, args.verify[0], old=True)
        reference = verify(tracks, test, args.verify[1], old=False)
    direction(tracks, old)
    depth_only(tracks, old, args.details)
    setting(tracks, test, flags)
    direction(tracks, test)
    direction(tracks, test, 3)
    depth_only(tracks, test, args.details)
    blend(tracks, test)
    history(tracks, test, args.details, reference)
