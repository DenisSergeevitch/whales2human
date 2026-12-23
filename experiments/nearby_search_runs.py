"""Can the search-click matches in #429 bracket the 091 crossing in #892?"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

PINS = {
    "S429C/clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "S06/sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "S06/sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
DATES = ("sw15_091", "sw15_090", "sw14_119")
SEARCH, CODA = 2011.470, 2000.202


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(name)
    return path


def crossings(root):
    for tag, up in (("091a", 141498), ("091b", 124069)):
        data = loadmat(checked(root, f"S06/sw15_{tag}prh10.mat"),
                       squeeze_me=True, variable_names=["p", "fs"])
        z = data["p"]
        assert data["fs"] == 10 and z[up] <= 10 < z[up-1]
        k = up + int(np.flatnonzero(z[up:] >= 30)[0])
        assert np.isfinite(z[up:k+1]).all()
        print("crossing", tag, up, k, k/10)
        yield k/10


def clicks(root):
    depths = {}
    series = {day+letter: [] for day in DATES for letter in "ab"}
    with checked(root, "S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            _, time, tag, z = line.split()
            key = tag.strip('"')
            if key in series:
                series[key].append(float(time))
                if key.startswith("sw15_091"):
                    record = Decimal(time), float(z)
                    if depths.setdefault((key, float(time)), record) != record:
                        raise ValueError("inconsistent duplicate time")
    return {k: np.unique(v) for k, v in series.items()}, depths


class Match(NamedTuple):
    a: float
    b: float
    end_a: float
    end_b: float

    @property
    def lag(self):
        return self.a-self.b


def windows(times):
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(times), 8)
    ok = (gaps.min(1) > .2) & (gaps.max(1) < 3) & (gaps.std(1) > .004)
    return gaps[ok], np.flatnonzero(ok)


def matches(a, b, reverse):
    x, y = (b, a) if reverse else (a, b)
    gx, ix = windows(x)
    gy, iy = windows(y)
    tree = cKDTree(gy)
    two, indices = tree.query(gx, k=2, p=np.inf, distance_upper_bound=.004)
    dist, nearest = two[:, 0], indices[:, 0]
    print("eligible", len(ix), len(iy), "multiple", np.isfinite(two[:, 1]).sum(),
          "tied nearest", (np.isfinite(dist) & (two[:, 0] == two[:, 1])).sum())
    out = []
    for i in np.flatnonzero(np.isfinite(dist)):
        j, k = ix[i], iy[nearest[i]]
        if reverse:
            j, k = k, j
        out.append(Match(a[j], b[k], a[j+8], b[k+8]))
    return sorted(out, key=lambda m: m.lag)


def stretches(rows, gap):
    """Union components across both recorders. A chain can alternate tags."""
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for axis in (0, 1):
        last = None
        for i in sorted(range(len(rows)), key=lambda j: rows[j][axis]):
            if last is None or rows[i][axis]-rows[last][axis+2] > gap:
                last = i
            else:
                parent[find(i)] = find(last)
                if rows[i][axis+2] > rows[last][axis+2]:
                    last = i
    groups = defaultdict(list)
    for i, m in enumerate(rows):
        groups[find(i)].append(m)
    return list(groups.values())


def whole_day(rows):
    lags = np.array([m.lag for m in rows])
    counts = np.searchsorted(lags, lags+4)-np.arange(len(rows))
    i = int(np.argmax(counts))
    band = rows[i:i+counts[i]]
    overlap = stretches(band, 0)
    groups = stretches(band, 60)
    print("matches", len(rows), "band", len(band), "lag min median max",
          *np.quantile([m.lag for m in band], [0, .5, 1]),
          "sharing", sum(len(g) for g in overlap if len(g) > 1),
          "components", len(overlap), "stretches", len(groups),
          "sizes", sorted(map(len, groups), reverse=True))


def usual(t):
    gap = np.diff(t) > .2
    return t[np.r_[True, gap] & np.r_[gap, True]]


def support(rows, target, center, gap, radius, verbose=False):
    ha, hb = target
    chosen = [m for m in rows if abs(m.lag-center) <= 2]
    groups = stretches(chosen, gap)
    count = Counter()
    nearest = {}
    room = []
    for group in groups:
        if all(m.end_a < ha and m.end_b < hb for m in group):
            side = "before"
            distances = [max(ha-m.a, hb-m.b) for m in group]
        elif all(m.a > ha and m.b > hb for m in group):
            side = "after"
            distances = [max(m.end_a-ha, m.end_b-hb) for m in group]
        else:
            count["straddles"] += 1
            continue
        nearest[side] = min(nearest.get(side, np.inf), min(distances))
        local = [m for m, d in zip(group, distances) if d <= radius]
        if local:
            count[side] += 1
            count["windows"] += len(local)
            for m in local:
                error = 1 + .00005*max(abs(m.a-ha), abs(m.b-hb))
                room.append(m.lag - (ha-hb+.1) - error)
    if verbose:
        print("clock", center, "gap", gap, "radius", radius, "windows", len(chosen),
              "groups", len(groups), "local", dict(count),
              "nearest full window", {k: round(float(v), 3) for k, v in nearest.items()},
              "min spare", round(float(min(room)), 6) if room else None)
    return count["before"], count["after"]


def compare(rows, target, gap, radius):
    search, coda = [support(rows, target, c, gap, radius, True) for c in (SEARCH, CODA)]
    decoys = [support(rows, target, SEARCH+d, gap, radius)
              for d in range(-1800, 1801, 30) if d]
    print("before/after", search, "coda", coda, "decoys", dict(Counter(decoys)),
          "best weaker side", max(map(min, decoys)))


def errors(times, listed, pressure, adjustments, exchange=False):
    per_tag = []
    for k in range(2):
        idx = [int((time + adjustments[k])*10) for time in times[k]]
        if min(idx) < 0 or max(idx) >= len(pressure[k]):
            raise ValueError("uncovered time")
        delta = pressure[k][idx] - listed[1-k if exchange else k]
        if not np.isfinite(delta).all():
            raise ValueError("missing depth")
        per_tag.append(float(np.median(np.abs(delta))))
    return tuple(per_tag + [sum(per_tag)/2])


def lower_bound(times, listed, pressure, delta):
    # One recorder moves by at least half the discrepancy. Let its optimal
    # shift vary click by click and give the other recorder zero error.
    medians = []
    for k, sign in enumerate((-1, 1)):
        minima = []
        for t, z in zip(times[k], listed[k]):
            lo, hi = sorted(int((t+sign*d)*10) for d in (delta/2, delta))
            minima.append(np.min(np.abs(pressure[k][lo:hi+1]-z)))
        medians.append(np.median(minima))
    if not np.isfinite(medians).all():
        raise ValueError("missing pressure in shift range")
    return min(medians)/2


def local_depth(root, records, a, b, rows):
    pressure = [loadmat(root / f"S06/sw15_091{k}prh10.mat", squeeze_me=True,
                        variable_names=["p"])["p"] for k in "ab"]
    delta = Decimal("11.268")
    splits = sorted({Decimal(i)/10 for i in range(113)} | {delta, delta/2})
    groups = stretches([m for m in rows if abs(m.lag-SEARCH) <= 2], 60)
    for number, group in enumerate(sorted(groups, key=lambda g: min(m.a for m in g)), 1):
        for length in (9, 1):
            pairs = set()
            for m in group:
                ia, ib = np.searchsorted(a, m.a), np.searchsorted(b, m.b)
                pairs.update(zip(a[ia:ia+length], b[ib:ib+length]))
            times, listed = [], []
            for col, label in zip(zip(*sorted(pairs)), ("091a", "091b")):
                if len(set(col)) != len(pairs):
                    raise ValueError("click assignment is not one to one")
                t, z = zip(*(records["sw15_"+label, v] for v in col))
                times.append(t)
                listed.append(np.array(z))
            inputs = times, listed, pressure
            base = errors(*inputs, (0, 0))
            swapped = errors(*inputs, (0, 0), exchange=True)
            shifted = {x: errors(*inputs, (-x, delta-x)) for x in splits}
            best = min(splits, key=lambda x: shifted[x][-1])
            print("stretch", number, "positions", length, "pairs", len(pairs), "best x", best,
                  "bound", f"{lower_bound(*inputs, delta):.7f}")
            for name, values in (("own", base), ("exchange", swapped),
                                 ("B later", shifted[0]), ("A earlier", shifted[delta]),
                                 ("best", shifted[best])):
                print(name, *(f"{v:.7f}" for v in values))


def main(root):
    target = tuple(crossings(root))
    assert target == (15050.6, 13050.0)
    raw, records = clicks(root)
    for filtered in (True, False):
        for day in DATES:
            a, b = (raw[day+k] for k in "ab")
            if filtered:
                a, b = usual(a), usual(b)
            for reverse in ([False, True] if day == "sw15_091" else [False]):
                print(day, "usual" if filtered else "raw", "B to A" if reverse else "A to B",
                      len(a), len(b))
                rows = matches(a, b, reverse)
                whole_day(rows)
                if day == "sw15_091":
                    for gap, radius in [(60, 3600), (20, 3600), (120, 3600),
                                        (60, 1800), (60, 7200)]:
                        compare(rows, target, gap, radius)
                    if filtered and not reverse:
                        local_depth(root, records, a, b, rows)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    main(parser.parse_args().data)
