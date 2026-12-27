"""T-784. Score projection misses on pressure even without a fourth click bin."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pair_range import S06, load_depth

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Centiseconds added to the second tag. See #429 and #775.
OFF = {"119": 187017, "078": 246684, "090": 144972, "091": 201147}
S = 10**9


def read(path):
    selected = {f'"{v}"'.encode(): k for k, v in S06.items()}
    rows = defaultdict(list)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Check S429C version")
    with path.open("rb") as stream:
        next(stream)
        for line in stream:
            loc, t, name, z = line.split()
            if name in selected:
                rows[selected[name]].append((round(Decimal(t.decode())*S),
                                             float(z) if z != b"NA" else np.nan,
                                             int(loc.strip(b'"'))))
    return {k: tuple(map(np.array, zip(*sorted(v)))) for k, v in rows.items()}


def block(track, start):
    times, z, ids = track
    ix = times.searchsorted(start+np.arange(5)*10*S)
    gaps = []
    for lo, hi in zip(ix, ix[1:]):
        diff = np.diff(times[lo:hi])
        ok = len(diff) >= 5 and diff.min() >= S//4 and diff.max() <= 3*S//2
        gaps.append(np.median(diff)/S if ok else np.nan)
    last = ix[3]-1
    return (times[ix[0]:ix[3]]-start, np.array(gaps), ids[last], times[last], z[last])


def shared(x, y):
    lag = (x[:, None]-y).ravel()
    lag = np.sort(lag[abs(lag) <= 3*S])
    counts = lag.searchsorted(lag+4_000_000, side="right")-np.arange(len(lag))
    return counts.max(initial=0) >= max(4, min(len(x), len(y))/5)


def sample(data, root, shift=0, repair=None):
    for day, offset in OFF.items():
        tags = sorted(k for k in S06 if k.startswith(day))
        tracks = [data[k] for k in tags]
        pressure = [load_depth(root, k) for k in tags]
        offsets = np.array([0, offset*(S//100)+shift*S])
        counts, check = Counter(), defaultdict(list)
        first = max(c[0][0]+o for c, o in zip(tracks, offsets))
        stop = min(c[0][-1]+o for c, o in zip(tracks, offsets))
        # Count edge blocks as in #775. Include a trailing history even
        # if the fourth bin is empty on one or both instruments.
        for start in range(int(first//(40*S))*40, int(stop//S)+1, 40):
            local = start*S-offsets
            clicks = [block(c, t) for c, t in zip(tracks, local)]
            if not all(np.isfinite(c[1][:3]).all() for c in clicks):
                counts["history"] += 2
                continue
            if shared(clicks[0][0], clicks[1][0]):
                counts["shared"] += 2
                continue
            # Click bins stay on the acoustic clocks. Convert only the
            # pressure lookup, including the last-mark diagnostic.
            skip = np.zeros(2, dtype=np.int64)
            if repair and day == "078" and local[1]+40*S > 16346*S:
                counts["march"] += 2
                continue
            if repair == "both" and day == "091" and local[0]+40*S >= 6432*S:
                if local[0] < 644323*(S//100):
                    counts["april"] += 2
                    continue
                skip[0] = 1123*(S//100)
            ix = (local-skip)//(S//10)
            if any(i < 0 or i+300 >= len(p) for i, p in zip(ix, pressure)):
                counts["edge"] += 2
                continue
            depth = np.array([p[i:i+301:100] for i, p in zip(ix, pressure)])
            if not np.isfinite(depth).all():
                counts["pressure"] += 2
                continue
            for tag, c, p, adjust in zip(tags, clicks, pressure, skip):
                check[tag].append(abs(c[4]-p[(c[3]-adjust)//(S//10)]))
            for a, b in ((0, 1), (1, 0)):
                if depth[b, -1] < 20:
                    counts["shallow"] += 1
                    continue
                k = ix[b]+400
                if k >= len(pressure[b]) or not np.isfinite(pressure[b][k]):
                    counts["followup"] += 1
                    continue
                za, zb = depth[a], depth[b]
                steps = np.diff(depth[[a, b]], axis=1)
                ga, gb = clicks[a][1], clicks[b][1]
                features = np.r_[za[-1], zb[-1], steps.ravel(), abs(np.diff(steps)).ravel(),
                                 np.log(gb[:3]), np.log(ga[:2]), np.log(ga[1]/ga[2])]
                miss = abs(pressure[b][k]-2*zb[-1]+zb[-2])
                counts["kept"] += 1
                yield (day, tags[b], start, clicks[a][2], clicks[b][2],
                       np.isfinite(gb[3]), abs(gb[2]-gb[1]) <= .05*gb[1],
                       abs(steps[1, 2]-steps[1, 1]) > 2, miss, features)
        print(day, "clicks", *(len(c[0]) for c in tracks), dict(counts))
        for tag, diffs in check.items():
            x = np.array(diffs)
            print("alignment", tag, len(x), np.isfinite(x).sum(), (x > 2).sum(),
                  np.nanmedian(x), np.nanmax(x))


def predict(x, y, test):
    sd = x[~test].std(axis=0)
    z = (x-x[~test].mean(axis=0))/np.where(sd == 0, 1, sd)
    fit = z[~test]
    beta = np.linalg.solve(fit.T@fit+10*np.eye(x.shape[1]), fit.T@y[~test])
    return np.clip(y[~test].mean()+z[test]@beta, 0, 1), beta[-1]


def score(rows, details, extra=False):
    day, tag, t, a, b, cont, stable, prior, miss, x = map(np.array, zip(*rows))
    y = (miss > 2).astype(float)
    pred = np.empty((len(y), 4))
    for d in np.unique(day):
        test = day == d
        pred[test, 0] = y[~test].mean()
        pred[test, 1], _ = predict(x[:, :-1], y, test)
        pred[test, 2], slope = predict(x, y, test)
        pred[test, 3], _ = predict(np.delete(x, 14, axis=1), y, test)
        print("slope", d, slope)
    if details:
        for i in range(len(y)):
            print("case", day[i], tag[i], t[i], a[i], b[i], int(cont[i]),
                  int(stable[i]), int(prior[i]), miss[i], *x[i], *pred[i])
    loss = (y[:, None]-pred)**2

    def report(label, mask):
        groups = [loss[mask & (day == d)].mean(axis=0) for d in np.unique(day[mask])]
        if groups:
            print(label, mask.sum(), int(y[mask].sum()), len(groups), *np.mean(groups, axis=0))

    report("all", day != "")
    if extra:
        return
    for d in np.unique(day):
        report(d, day == d)
        report("omit "+d, day != d)
    for name in np.unique(tag):
        report(name, tag == name)
    for name, flag in (("continues", cont), ("stable", stable), ("prior", prior)):
        report(name, flag)
        report("other "+name, ~flag)
    best = []
    for d in np.unique(day):
        mask = day == d
        residual = (pred[:, 1]-y)[mask]
        delta = (pred[:, 2]-pred[:, 1])[mask]
        square = delta@delta
        weight = np.clip(-(residual@delta)/square, 0, 1) if square else 0
        best.append(np.mean((residual+weight*delta)**2))
        print("oracle", d, weight, best[-1])
    print("oracle equal", np.mean(best))
    subset = np.flatnonzero(day == "078")
    change = (loss[:, 2]-loss[:, 1])[subset]
    for i in subset[[change.argmin(), change.argmax()]]:
        print("extreme", tag[i], t[i], a[i], b[i], miss[i], *pred[i, 1:3])


def controls(data, root, rows):
    print("March only")
    march = list(sample(data, root, repair="march"))
    score(march, False, True)
    old = {(r[1], r[2]): r[8] > 2 for r in march}
    flips = Counter()
    by_tag = defaultdict(list)
    rotated = []
    for i, row in enumerate(rows):
        key = row[1], row[2]
        if key in old:
            flips[row[1], int(old[key]), int(row[8] > 2)] += 1
        by_tag[row[1]].append(i)
        rotated.append((*row[:-1], row[-1].copy()))
    print("old to new", sorted(flips.items()))
    for indices in by_tag.values():
        for i, previous in zip(indices, indices[-1:]+indices[:-1]):
            rotated[i][-1][-1] = rows[previous][-1][-1]
    print("rotated")
    score(rotated, False, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--repair", action="store_const", const="both",
                        help="apply the March and April pressure clock repairs")
    args = parser.parse_args()
    data = read(args.file)
    rows = list(sample(data, args.root, repair=args.repair))
    score(rows, args.rows)
    if args.repair:
        controls(data, args.root, rows)
    for d in OFF:
        print("refit without", d)
        score([r for r in rows if r[0] != d], False, True)
    for shift in (-2, 2):
        print("shift", shift)
        score(list(sample(data, args.root, shift, args.repair)), False, True)
