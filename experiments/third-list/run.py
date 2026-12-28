"""T-2648: reject schedules from a hidden third list. See plan.md."""
import argparse
import csv
import hashlib
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-imprint"))
from score import source, template, unit, vector

# A, B, hidden C. Seconds to add to each list to obtain A time.
DATES = [
    ("061", "bca", (0, 3833.84, -4986), (37, 52, 35)),
    ("078", "abc", (0, 1224.22, 2466.84), (66, 74, 65)),
    ("090", "abc", (0, 1449.72, 4789), (131, 142, 135)),
]
# Integer 10 Hz ticks. Column zero is always nominal.
TICKS = np.r_[0, -170, 170, -50:0, 1:51]


def inputs(table):
    with table.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == source.edge.SHA256
    path = source.LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == source.WEAR
    with path.open(encoding="utf8") as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f)}
    tags = ["sw15_" + day + j for day, order, _, _ in DATES for j in order]
    marks = source.next_click.read(table, tags)
    cut = source.next_click.SKIP
    c = "sw15_078c"
    wear[c] = (wear[c][0], cut)
    marks[c] = marks[c][marks[c] <= cut]
    return wear, marks


def split(stream, left, right, spans):
    halves = [[], []]
    mid = (left + right) / 2
    gaps = np.diff(stream)
    for run in np.split(stream, np.flatnonzero((gaps < .25) | (gaps > 1.5)) + 1):
        for t in run[:len(run)//48*48].reshape(-1, 48):
            if t[0] < left + 53 or t[-1] > right - 53:
                continue
            if any(t[0] <= hi and t[-1] >= lo for lo, hi in spans):
                continue
            if t[-1] < mid - 65:
                halves[0].append(t)
            elif t[0] > mid + 65:
                halves[1].append(t)
    return [np.asarray(part) for part in halves]


def match(rows):
    """Greedy eligibility from #4268. Each member keeps its own timing."""
    parts = np.diff(rows[:, [0, 16, 32, 47]], axis=1)
    full = rows[:, -1] - rows[:, 0]
    free = np.ones(len(rows), bool)
    pairs = []
    for i, t in enumerate(rows):
        if not free[i]:
            continue
        js = np.flatnonzero(free & (rows[:, 0] - t[-1] >= 36))
        if not len(js):
            continue
        worst = (np.maximum(parts[js], parts[i]) / np.minimum(parts[js], parts[i])).max(axis=1)
        total = np.maximum(full[js], full[i]) / np.minimum(full[js], full[i])
        valid = (worst <= 1.10) & (total <= 1.05)
        if valid.any():
            j = js[np.argmin(np.where(valid, worst, np.inf))]
            free[[i, j]] = False
            pairs.append((i, j))
    return np.asarray(pairs, dtype=int).ravel()


def panel(tags, offsets, expected, wear, marks):
    streams = [marks[t] + x for t, x in zip(tags, offsets)]
    left = max(max(u[0], wear[t][0] + x) for u, t, x in zip(streams, tags, offsets))
    right = min(min(u[-1], wear[t][1] + x) for u, t, x in zip(streams, tags, offsets))
    chains = [source.edge.bouts(u, v) for u, v in combinations(streams, 2)]
    spans = [(q[0, 0] - 60, q[-1, 0] + 60) for group in chains for q in group]
    print(tags[0][5:8], "overlap seconds", round(right-left, 2), "chains AB AC BC", *map(len, chains))
    blocks = [split(u, left, right, spans) for u in streams]
    ids = [[match(r) for r in halves] for halves in blocks]
    for tag, halves, kept, count in zip(tags, blocks, ids, expected):
        assert min(map(len, halves)) >= 20 and sum(map(len, kept)) == count*2 and count >= 20
        print(tag, "eligible", *map(len, halves), "matched", *map(len, kept))
    return blocks, ids


def acceleration(folder, tag):
    pins = (source.LABELS / "inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in map(str.split, pins)}
    path = folder / (tag + "prh10.mat")
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == hashes[path.name]
    data = loadmat(path, variable_names=["A", "fs"], squeeze_me=True)
    assert data["fs"] == 10 and data["A"].shape[1] == 3
    return data["A"].astype(float)


def synthetic(seed, end, halves, offset, pulse):
    raw = np.random.default_rng(seed).standard_normal(((end+50)*10, 3))
    if pulse:
        t = np.concatenate(halves).ravel() - offset
        np.add.at(raw[:, 0], np.floor(t*10 + .5).astype(int), .5)
    return raw


def project(d, t, w, ticks):
    """Same features as vector(), batching shifts that span whole samples."""
    at = 10*t
    i = np.floor(at).astype(int)
    f = (at-i)[None, :, None, None]
    ix = ticks[:, None, None] + i[None, :, None] + np.arange(-3, 2)
    assert ix.min() >= 0 and ix.max()+1 < len(d)
    v = d[ix]*(1-f) + d[ix+1]*f
    assert np.isfinite(v).all()
    return unit(v.reshape(len(ticks), len(t), 15)).mean(axis=1) @ w


def scores(blocks, ids, offsets, sensors, ticks):
    # One row per original schedule, in half, list and matched-pair order.
    rows, labels = [], []
    for half in (0, 1):
        test = []
        for j in range(3):
            for i in ids[j][half]:
                test.append(blocks[j][half][i])
                labels.append((half, j, i+1))
        readings = []
        for k, raw in enumerate(sensors):
            d = np.diff(raw, 2, axis=0)
            calibration = blocks[k][1-half] - offsets[k]
            w = template(np.stack([vector(d, t) for t in calibration]))
            readings.append([project(d, t-offsets[k], w, ticks) for t in test])
        rows.append(np.stack(readings, axis=-1))
    return np.asarray(labels).T, np.concatenate(rows)


def auc(x, c):
    """Fraction of comparisons won by x, with half credit for ties."""
    diff = x[:, None] - c[None, :]
    return .5 + .5*np.sign(diff).mean(axis=(0, 1))


def boundary(correct):
    """Take exactly 80% of the known correct decisions, splitting ties."""
    target = .8*len(correct)
    cut = np.sort(correct)[::-1][int(np.ceil(target))-1]
    fraction = (target - (correct > cut).sum()) / (correct == cut).sum()
    return cut, fraction


def accept(conf, tied, cut, fraction):
    # A tied sensor choice always abstains, even above the confidence cutoff.
    return np.where(tied, 0., (conf > cut) + fraction*(conf == cut))


def operating(day, labels, correct, tied, conf, name):
    half, side, index = labels
    outside = side == 2
    wrong = ~outside & ~correct
    cut, fraction = boundary(conf[correct, 0])
    kept = accept(conf, tied, cut, fraction)
    if name == "peak":
        print(day, "correct A/B accepted after nonzero shifts %.6f" % kept[correct, 3:].mean())
    kept = kept[:, 0]
    print(day, name, "cut %.6f tie %.4f C rejected %.6f of %d errors kept %.4f coverage %.6f" %
          (cut, fraction, (1-kept[outside]).sum(), outside.sum(), kept[wrong].sum(),
           kept[~outside].mean()))
    for group, mask in (("C accepted", outside & (kept > 0)),
                        ("error kept", wrong & (kept > 0)),
                        ("correct rejected", correct & (kept < 1))):
        if mask.any():
            i = np.flatnonzero(mask)[0]
            print(day, name, group, ("early", "late")[half[i]], "ABC"[side[i]], index[i])


def evaluate(day, labels, values):
    half, side, _ = labels
    a, b = values.transpose(2, 0, 1)
    correct = ((side == 0) & (a[:, 0] > b[:, 0])) | ((side == 1) & (b[:, 0] > a[:, 0]))
    conf = np.stack((np.maximum(a, b), abs(a-b)), axis=-1)
    nominal, all_ab, moved, delayed, accuracy = [], [], [], [], []
    for h, j in product((0, 1), repeat=2):
        ab = (half == h) & (side == j)
        good = ab & correct
        c = (half == h) & (side == 2)
        if good.sum() < 5 or not c.any():
            raise ValueError("Inconclusive: too few decisions in a stratum")
        accuracy.append(correct[ab].mean())
        nominal.append(auc(conf[good, 0], conf[c, 0]))
        all_ab.append(auc(conf[ab, 0], conf[c, 0]))
        if values.shape[1] > 1:
            # The correct set is fixed before any schedules move.
            moved.append(auc(conf[good, 1:3], conf[c, 1:3]))
            delayed.append(auc(conf[good, :1], conf[c]))
            print(day, ("early", "late")[h], "AB"[j], "right/total", good.sum(), ab.sum())
    peak, gap = np.mean(nominal, axis=0)
    row = [np.mean(accuracy), peak, gap, peak-gap, *np.mean(all_ab, axis=0)]
    if moved:
        print(day, "AB correct/wrong", correct.sum(), ((side != 2) & ~correct).sum(),
              "AB ties", ((side != 2) & (a[:, 0] == b[:, 0])).sum(), "C", (side == 2).sum())
        for k, name in enumerate(("peak", "gap")):
            operating(day, labels, correct, a == b, conf[:, :, k], name)
        delay = np.mean(delayed, axis=0)
        diff = delay[:, 0] - delay[:, 1]
        grid = np.flatnonzero(abs(TICKS) <= 50)
        worst = grid[np.argmin(diff[grid])]
        print(day, "worst C shift (s)", TICKS[worst]/10)
        row.extend([*np.mean(moved, axis=(0, 1)), diff[worst]])
    return np.array(row)


def report(label, rows):
    print(label, "percent: AB peak gap D all-peak all-gap" +
          (" shifted-peak shifted-gap worst-D" if label == "A" else ""))
    for name, row in zip([d[0] for d in DATES]+["mean"], [*rows, np.mean(rows, axis=0)]):
        print(name, *(f"{100*x:.6f}" for x in row))
    if label == "A":
        delta = np.array(rows)[:, 3]
        for i, (day, *_) in enumerate(DATES):
            print("omit", day, "D %.6f points" % (100*np.delete(delta, i).mean()))
        flips = np.array(list(product((-1, 1), repeat=len(delta))))
        print("sign flips", ((flips*delta).sum(axis=1) >= delta.sum()).sum(), "of", len(flips))
        ab, peak, _, gain, _, _, shifted, _, worst = np.mean(rows, axis=0)
        passed = (min(ab, peak) >= .55 and gain >= .05 and np.all(delta > 0)
                  and peak-shifted >= .05 and worst > 0)
        print("Observed checks", passed)


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions to verify inputs")
    wear, marks = inputs(table)
    results = {"A": []} if folder else {"noise": [], "pulse": []}
    for i, (day, order, offsets, counts) in enumerate(DATES):
        tags = ["sw15_"+day+j for j in order]
        blocks, ids = panel(tags, offsets, counts, wear, marks)
        for label, rows in results.items():
            if folder:
                sensors = [acceleration(folder, tag) for tag in tags[:2]]
            else:
                sensors = [synthetic(28122030+2*i+j, wear[tag][1], blocks[j], offsets[j],
                                     label == "pulse") for j, tag in enumerate(tags[:2])]
            labels, values = scores(blocks, ids, offsets, sensors, TICKS if folder else TICKS[:1])
            rows.append(evaluate(day, labels, values))
    for label, rows in results.items():
        report(label, rows)
    if not folder:
        noise, pulse = [np.mean(rows, axis=0)[1] for rows in results.values()]
        print("Control checks", abs(noise-.5) <= .10 and pulse >= .60 and pulse-noise >= .10)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("folder", nargs="?", type=Path)
    args = cli.parse_args()
    main(args.table, args.folder)
