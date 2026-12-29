"""Does a coda clock improve companion rhythm choices? Frozen rules in plan.md."""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SCORER = Path(__file__).resolve().parents[1] / "click-imprint" / "score.py"
SCORE_SHA256 = "41e3bdda40713eb7ffb8a91ec61a9335d7220c3132b8766dfcdefd146ba9fcd4"


def check_scorer(path):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != SCORE_SHA256:
        raise ValueError("Expected click-imprint/score.py from 3a157195e")


check_scorer(SCORER)
sys.path.insert(0, str(SCORER.parent))
from score import source, template, vector  # noqa: E402

TAGS = ("sw15_090a", "sw15_090b")
END = (36851, 32423)
CODA_END = (14675, 13225)
MID = 17661.22
OFFSET = 1449.72
ANCHORS = [0, 16, 32, 47]
# B to A. Use the published values from #4365, without fitting to motion.
MAPS = {"original": (OFFSET, 1), "hold": (1449.76335, 1),
        "line": (1449.8251856, 1 - .000005377331)}


def transfer(times, listing, name):
    intercept, rate = MAPS[name]
    if listing == 0:
        return (times - intercept) / rate
    return intercept + rate * times


def blocks(times, spans):
    """Both wear intervals intersect at [OFFSET, OFFSET + END[1]] on A."""
    early, late, lost = [], [], Counter()
    gaps = np.diff(times)
    for run in np.split(times, np.flatnonzero((gaps < .25) | (gaps > 1.5)) + 1):
        n, tail = divmod(len(run), 48)
        lost["tail"] += tail
        for t in run[:48*n].reshape(n, 48):
            if any(t[0] <= hi and t[-1] >= lo for lo, hi in spans):
                lost["shared"] += 1
            elif t[0] < OFFSET + 48 or t[-1] > OFFSET + END[1] - 48:
                lost["wear"] += 1
            elif t[-1] < MID - 60:
                early.append(t)
            elif t[0] > MID + 60:
                late.append(t)
            else:
                lost["buffer"] += 1
    print("marks", len(times), dict(lost), "early/late", len(early), len(late))
    return np.asarray(early), np.asarray(late)


def match(rows):
    """Chronological one-use exchange from #4269, before any clock change."""
    lengths = np.diff(rows[:, ANCHORS], axis=1)
    duration = rows[:, -1] - rows[:, 0]
    free = np.ones(len(rows), bool)
    pairs = []
    for i, t in enumerate(rows):
        if not free[i]:
            continue
        options = np.flatnonzero(free & (rows[:, 0] - t[-1] >= 36))
        if not len(options):
            continue
        a, b = lengths[options], lengths[i]
        worst = (np.maximum(a, b) / np.minimum(a, b)).max(axis=1)
        x, y = duration[options], duration[i]
        valid = (worst <= 1.10) & (np.maximum(x, y) / np.minimum(x, y) <= 1.05)
        if valid.any():
            j = options[np.argmin(np.where(valid, worst, np.inf))]
            free[[i, j]] = False
            pairs.append((i, j))
    return np.array(pairs, dtype=int).reshape(-1, 2)


def prepare(path):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == source.edge.SHA256
    wear = source.LABELS / "deployments.csv"
    assert hashlib.sha256(wear.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == source.WEAR
    with wear.open(encoding="utf8") as f:
        limits = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    assert [limits[tag] for tag in TAGS] == [(0, end) for end in END]
    marks = source.next_click.read(path, TAGS)
    streams = marks[TAGS[0]], marks[TAGS[1]] + OFFSET
    chains = source.edge.bouts(*streams)
    assert len(chains) == 3
    spans = [(x[0, 0] - 60, x[-1, 0] + 60) for x in chains]
    train, test, pairs = [], [], []
    for j, stream in enumerate(streams):
        print(TAGS[j], end=" ")
        early, late = blocks(stream, spans)
        assert (len(early), len(late)) == [(148, 203), (202, 209)][j]
        ij = match(late)
        print("pairs", len(ij), "unmatched", len(late) - 2*len(ij))
        if len(ij) < 20:
            raise ValueError("Inconclusive: too few late pairs")
        train.append(early - j * OFFSET)
        test.append(late)
        pairs.append(ij)
    return train, test, pairs


def schedules(late, ij, j):
    """Keep exchanges adjacent. Preserve the four anchors before mapping times."""
    listed = late[ij.ravel()]
    donors = late[ij[:, ::-1].ravel()]
    swapped = [np.interp(u, u[ANCHORS], t[ANCHORS]) for t, u in zip(listed, donors, strict=True)]
    return np.stack((listed, swapped), axis=1) - j * OFFSET


def nearest(t):
    return np.floor(t * 10 + .5).astype(int)


def plant(train, test, name, *, axis=0, amplitude=.5, split=False):
    sensors = []
    for j in range(2):
        gen = np.random.default_rng(28122032 + j)
        raw = gen.standard_normal(((END[j] + 50) * 10, 3))
        k = 1 - j
        other = transfer(test[k] - k * OFFSET, k, name)
        for times in (train[j], other):
            if split:
                left = np.floor(10 * times).astype(int)
                fraction = 10 * times - left
                np.add.at(raw[:, axis], left, amplitude * (1 - fraction))
                np.add.at(raw[:, axis], left + 1, amplitude * fraction)
            else:
                np.add.at(raw[:, axis], nearest(times), amplitude)
        sensors.append(np.diff(raw, 2, axis=0))
    return sensors


def measured(folder):
    manifest = source.LABELS / "inputs.sha256"
    pins = {f: h for h, f in map(str.split, manifest.read_text().splitlines())}
    for tag in TAGS:
        path = folder / f"{tag}prh10.mat"
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == pins[path.name]
        data = loadmat(path, squeeze_me=True, variable_names=["A", "fs"])
        assert data["fs"] == 10 and data["A"].shape[1] == 3
        yield np.diff(data["A"].astype(float), 2, axis=0)


def choices(d, w, times, j, train):
    assert times.min() - 18 > max(CODA_END[j], train[j].max() + 18)
    assert times.max() + 18 <= END[j]
    scores = [vector(d, t)[:3] @ w for t in times.reshape(-1, 48)]
    actual, substitute = np.asarray(scores).reshape(-1, 2, 3).transpose(1, 0, 2)
    return .5 + .5 * np.sign(actual - substitute)


def describe(changed, ij):
    print("gained/lost/unchanged", (changed > 0).sum(), (changed < 0).sum(), (changed == 0).sum())
    for label, sign in [("gain", 1), ("loss", -1)]:
        ids = np.flatnonzero(changed * sign > 0)
        if len(ids):
            q = ids[0]
            print(label, "receiver/donor", ij.ravel()[q]+1, ij.ravel()[q ^ 1]+1)


def pair_interval(groups):
    """Exact percentile bootstrap conditional on the two lists and fitted templates."""
    def distribution(pairs):
        # Each exchange scores 0, 1/2 or 1. A pair mean or change is in quarters.
        ticks = (4 * pairs).astype(int)
        n = len(ticks)
        start = ticks.min()
        one = np.bincount(ticks - start) / n
        mass = np.array([1.])
        for _ in range(n):
            mass = np.convolve(mass, one)
        return (start + np.arange(len(mass)) / n) / 4, mass

    (a, pa), (b, pb) = map(distribution, groups)
    points = (50 * np.add.outer(a, b)).ravel()
    mass = np.multiply.outer(pa, pb).ravel()
    order = points.argsort()
    lo, hi = points[order[np.searchsorted(mass[order].cumsum(), [.025, .975])]]
    se = np.sqrt(np.sum(mass * (points - np.average(points, weights=mass))**2))
    return lo, hi, se


def report(label, train, test, pairs, sensors):
    print(label, "listed / shifted, companion / shifted, D (points)")
    weights = [template(np.stack([vector(d, t) for t in rows]))
               for d, rows in zip(sensors, train, strict=True)]
    rows, changes, original_pairs = [], [], []
    for j in range(2):
        k = 1 - j
        times = schedules(test[j], pairs[j], j)
        own = choices(sensors[j], weights[j], times, j, train)
        mapped = {name: transfer(times, j, name) for name in MAPS}
        votes = {name: choices(sensors[k], weights[k], t, k, train) for name, t in mapped.items()}
        rows.append(np.array([np.stack((own, v)).mean(axis=1) for v in votes.values()]))
        delta = votes["line"][:, 0] - votes["original"][:, 0]
        changes.append(delta.reshape(-1, 2).mean(axis=1))
        if label == "observed":
            original_pairs.append(votes["original"][:, 0].reshape(-1, 2).mean(axis=1))
            old, new = mapped["original"][:, 0], mapped["line"][:, 0]
            print(TAGS[j], "changed samples", (nearest(old) != nearest(new)).sum(), "/", old.size,
                  "max |ms|", f"{1000*np.abs(new-old).max():.2f}")
            describe(delta, pairs[j])
            for name, v in votes.items():
                print(name, "hits (0,-17,+17)", *v.sum(axis=0), "ties", *(v == .5).sum(axis=0))
    avg = np.mean(rows, axis=0)
    for tag, result in zip((*TAGS, "mean"), (*rows, avg), strict=True):
        for name, rates in zip(MAPS, result, strict=True):
            l, c = rates[:, 0]
            ls, cs = rates[:, 1:].mean(axis=1)
            print(tag, name, *(f"{100*x:.4f}" for x in (l, ls, c, cs, l-ls-c+cs)))

    original, hold, line = avg[:, 1]
    gain = line[0] - original[0]
    print(f"line minus original {100*gain:+.4f} points")
    if label != "observed":
        if label not in ("line", "original"):
            return  # Additional review checks have no decision threshold.
        truth = line if label == "line" else original
        if truth[0] - truth[1:].mean() < .10:
            raise ValueError("Inconclusive: weak planted recovery")
        return

    omissions = []
    for j, x in enumerate(changes):
        other = changes[1-j].mean()
        omissions.extend(((x.sum()-x)/(len(x)-1) + other) / 2)
    print(f"omit one pair {min(omissions):+.4%} to {max(omissions):+.4%}")
    for name, data in (("original", original_pairs), ("line minus original", changes)):
        lo, hi, se = pair_interval(data)
        print(f"{name} pair bootstrap 95% [{lo:.4f}, {hi:.4f}], SE {se:.4f}")
    passed = (gain >= .05 and all(x.mean() > 0 for x in changes) and line[0] >= .55
              and line[0] - line[1:].mean() >= .05 and line[0] > hold[0])
    print("Decision", "pass" if passed else "fail")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions for the integrity checks")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("folder", nargs="?", type=Path)
    args = cli.parse_args()
    train, test, pairs = prepare(args.table)
    if args.control:
        for name in ("line", "original"):
            report(name, train, test, pairs, plant(train, test, name))
        # Post-review sensitivities, with the same noise and training schedule.
        for name in ("line", "original"):
            report(name + " column 1", train, test, pairs, plant(train, test, name, axis=1))
        report("line split", train, test, pairs, plant(train, test, "line", split=True))
        report("line weak", train, test, pairs, plant(train, test, "line", amplitude=.1))
    else:
        report("observed", train, test, pairs, list(measured(args.folder)))


if __name__ == "__main__":
    main()
