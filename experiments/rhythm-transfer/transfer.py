"""Read a matched search rhythm with a template from other named wearers."""

import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "matched-search-rhythm"))
import run as matched
from score import native, source, template, unit, vector

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# Tag -> expected wearer and early block count.
TRAIN = {
    "sw14_106a": (5720, 232), "sw14_106b": (5719, 156),
    "sw14_114a": (5979, 160), "sw14_114b": (5987, 251),
    "sw15_100a": (5981, 122), "sw15_100b": (5979, 189),
    "sw16_115b": (5712, 31), "sw16_133a": (5987, 237),
}
# Pair index in click_motion.PAIRS -> shared chains, (wearer, early, late) per tag.
TEST = {
    0: (1, (6052, 249, 303), (5759, 116, 272)),
    4: (0, (5151, 31, 173), (5133, 0, 211)),
    2: (3, (5560, 148, 203), (5151, 202, 209)),
    3: (3, (5759, 148, 192), (5726, 152, 203)),
}


def identities(path):
    matched.order.check(path, S19A)
    names, ids = defaultdict(set), defaultdict(set)
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = row["Tag"]
            names[key].add(row["Name"])
            if row["IDN"] not in ("0", "9999"):
                ids[key].add(int(row["IDN"]))
    train = {t: spec[0] for t, spec in TRAIN.items()}
    test = {tag: spec[0] for i, (_, *specs) in TEST.items()
            for tag, spec in zip(source.PAIRS[i][:2], specs, strict=True)}
    for tag, wearer in list(train.items()) + list(test.items()):
        key = "sw" + tag[5:]
        if ids[key] != {wearer} or len(names[key]) != 1 or names[key] & {"", "UNID"}:
            raise ValueError(f"Check identity for {tag}")
    for key in (lambda t: t[:-1], lambda t: next(iter(names["sw" + t[5:]]))):
        if set(map(key, train)) & set(map(key, test)):
            raise ValueError("Shared date or name")
    left, right = set(train.values()), set(test.values())
    if left & right or len(left) != 6 or len(right) != 6:
        raise ValueError("Check wearer split")
    return train, test


def inputs(root, tags):
    path = root / "S429C/clall.txt"
    matched.order.check(path, source.edge.SHA256)
    wear = source.LABELS / "deployments.csv"
    if hashlib.sha256(wear.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != source.WEAR:
        raise ValueError("Wear estimates changed")
    with wear.open(encoding="utf8") as f:
        bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                  for r in csv.DictReader(f)}
    manifest = (source.LABELS / "inputs.sha256").read_text().splitlines()
    pins = {name: h for h, name in map(str.split, manifest)}

    def sensor(tag):
        p = root / "S06" / f"{tag}prh10.mat"
        matched.order.check(p, pins[p.name])
        raw = loadmat(p, variable_names=["A", "fs"], squeeze_me=True)
        assert raw["fs"] == 10 and raw["A"].shape[1] == 3
        return np.diff(raw["A"].astype(float), 2, axis=0)

    return source.next_click.read(path, tags), bounds, sensor


def gram(v):
    # Columns rotate with the mount. Inner products between rows do not.
    x = v.reshape(*v.shape[:-1], 5, 3)
    i, j = np.triu_indices(5)
    return (x @ x.swapaxes(-2, -1))[..., i, j]


def average(values, groups):
    buckets = defaultdict(list)
    for tag, value in values.items():
        buckets[groups[tag]].append(value)
    return {k: np.mean(v, axis=0) for k, v in buckets.items()}


def features(d, tag, offset, rows):
    return np.stack([vector(d, native(tag, t-offset))[:3] for t in rows])


def fit(train, marks, wear, sensor):
    fits = {}
    for tag in train:
        print("train", tag, end=" ")
        early, _ = matched.order.blocks(marks[tag], *wear[tag])
        assert len(early) == TRAIN[tag][1]
        v = features(sensor(tag), tag, 0, early)
        fits[tag] = unit(np.stack([template(gram(v)), template(v)]))
    return average(fits, train)


def windows(index, marks, wear):
    first, second, offset = source.PAIRS[index]
    tags, offsets = (first, second), (0, offset)
    streams = marks[first], marks[second]+offset
    chains = source.edge.bouts(*streams)
    expected, *counts = TEST[index]
    assert len(chains) == expected
    spans = [(a[0, 0]-60, a[-1, 0]+60) for a in chains]
    on, off = wear[first]
    if first == "sw15_091a":
        off += 11.23
    mid = (max(on, wear[second][0]+offset) + min(off, wear[second][1]+offset))/2

    def inside(tag, dt, row):
        t = native(tag, row-dt)
        lo, hi = wear[tag]
        return t is not None and lo+48 <= t[0] and t[-1] <= hi-48

    parts = []
    for times, (_, n, m) in zip(streams, counts, strict=True):
        early, late = [], []
        gap = np.diff(times)
        for run in np.split(times, np.flatnonzero((gap < .25) | (gap > 1.5))+1):
            for row in run[:len(run)//48*48].reshape(-1, 48):
                if any(row[0] <= b and row[-1] >= a for a, b in spans):
                    continue
                if not all(inside(tag, dt, row) for tag, dt in zip(tags, offsets)):
                    continue
                if row[-1] < mid-60:
                    early.append(row)
                elif row[0] > mid+60:
                    late.append(row)
        assert (len(early), len(late)) == (n, m)
        parts.append((early, np.array(late)))
    return tags, offsets, parts


def scores(v, weights, local):
    # Listed and alternative schedules use the same frozen weights at all shifts.
    g = gram(v)
    cols = [g @ weights[0, 0], v @ weights[0, 1], (v*v).sum(-1)]
    cols.extend(g @ w[0] for w in weights[1:])
    if local is not None:
        cols.append(v @ local)
    return np.stack(cols, axis=-1)


def evaluate(index, marks, wear, sensor, weights):
    tags, offsets, parts = windows(index, marks, wear)
    d = [sensor(t) for t in tags]
    local = [None, None]
    if all(len(early) >= 20 for early, _ in parts):
        local = [template(features(d[j], tags[j], offsets[j], parts[j][0])) for j in range(2)]

    def read(j, rows):
        return scores(features(d[j], tags[j], offsets[j], rows), weights, local[j])

    for j, (early, late) in enumerate(parts):
        pairs = matched.match(late)
        print(tags[j], "early/late/pairs/unmatched", len(early), len(late),
              len(pairs), len(late)-2*len(pairs))
        if len(pairs) < 20:
            raise SystemExit("Inconclusive: fewer than 20 pairs on a list")
        actual = late[pairs].reshape(-1, 48)
        other = matched.swap(late[pairs], matched.ANCHORS).reshape(-1, 48)
        own = read(j, actual)
        for task, margin in (("rhythm", own-read(j, other)), ("tag", own-read(1-j, actual))):
            # Pair directions are adjacent. Keep both and give them equal weight.
            assert np.isfinite(margin).all()
            votes = .5 + .5*np.sign(margin)
            miss = [int(i)+1 for i, v in sorted(zip(pairs.ravel(), votes[:, 0, 0])) if v == 0]
            print(task, "G first miss (late rank)", miss[:1], "G/signed/energy % and shifts",
                  fmt(votes.mean(0)[:, :3].T))
            yield task, tags[j], votes


def fmt(a):
    return np.array2string(np.asarray(a)*100, precision=4, suppress_small=True)


def without_dates(by_tag, test, skip):
    """Post hoc: remove the wearer even as the alternative sensor, then reweight."""
    dates = {tag[:-1] for tag, wearer in test.items() if wearer == skip}
    kept = {tag: values for tag, values in by_tag.items() if tag[:-1] not in dates}
    return np.mean(list(average(kept, test).values()), axis=0)


def summary(results, test, donors):
    # Last dimension of each score is nominal and the two translated controls.
    by_tag = {t: v.mean(0).T for t, v in results.items()}
    by_wearer = average({t: a[:3+len(donors)] for t, a in by_tag.items()}, test)
    mean = np.mean(list(by_wearer.values()), axis=0)
    dates = average({t: a[:3] for t, a in by_tag.items()}, {t: t[:-1] for t in by_tag})
    pooled = np.concatenate([v[:, 0, :3] for v in results.values()])
    print("G/signed/energy pooled hits, misses, ties", *(list(map(int, (pooled == x).sum(0)))
                                                       for x in (1, 0, .5)))
    print("wearer mean G/signed/energy, then G without each donor", donors, fmt(mean))
    local = {t: a[[0, -1]] for t, a in by_tag.items() if len(a) == 4+len(donors)}
    print("common tags", list(local), "G/local signed",
          fmt(np.mean(list(average(local, test).values()), axis=0)))
    print("dates", list(dates), "G/signed/energy", fmt(list(dates.values())))
    print("equal dates", fmt(np.mean(list(dates.values()), axis=0)))
    grouped = average(dates, {k: "adjacent" if k in ("sw15_090", "sw15_091") else k for k in dates})
    print("090/091 grouped", fmt(np.mean(list(grouped.values()), axis=0)))

    def lift(a):
        return a[..., 0] - a[..., 1:].mean(-1)

    omissions = np.array([np.mean([a for k, a in by_wearer.items() if k != skip], axis=0)
                          for skip in by_wearer])
    print("without each test wearer", list(by_wearer), "G, lift, lead over energy",
          fmt(np.stack([omissions[:, 0, 0], lift(omissions[:, 0]), omissions[:, 0, 0]-omissions[:, 2, 0]], 1)))
    robust = np.vstack([mean[0], omissions[:, 0]])
    passes = (np.all(robust[:, 0] >= .55) and np.all(lift(robust) >= .05)
              and all(lift(d[0]) > 0 for d in dates.values()) and np.all(lift(mean[3:]) > 0))
    adds = (passes and mean[0, 0]-mean[2, 0] >= .02
            and np.all(omissions[:, 0, 0] > omissions[:, 2, 0]))
    print("G accuracy, lift, lead over energy", fmt([mean[0, 0], lift(mean[0]), mean[0, 0]-mean[2, 0]]))
    print("transfer", bool(passes), "training adds value", bool(adds))
    full = np.array([without_dates({t: a[0] for t, a in by_tag.items()}, test, k)
                     for k in by_wearer])
    print("post hoc, omit both roles", list(by_wearer), "G, lift",
          fmt(np.column_stack([full[:, 0], lift(full)])))
    print("post hoc, G fixed/spoiled vs energy",
          np.sum(pooled[:, 0] > pooled[:, 2]), np.sum(pooled[:, 0] < pooled[:, 2]))


def main(root):
    if not __debug__:
        raise RuntimeError("Enable input checks")
    train, test = identities(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    marks, wear, sensor = inputs(root, train.keys() | test.keys())
    fits = fit(train, marks, wear, sensor)
    weights = np.stack([np.mean([v for k, v in fits.items() if k != omit], axis=0)
                        for omit in [None, *fits]])
    results = defaultdict(dict)
    for index in TEST:
        for task, tag, votes in evaluate(index, marks, wear, sensor, weights):
            results[task][tag] = votes
    for task, data in results.items():
        print(task)
        summary(data, test, list(fits))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
