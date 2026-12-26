"""T-3329. Transfer the T-1875 warning to four pressure records."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pair_range import S06, load_depth

NS = 10**9
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
OFFSET = {"119": 187017, "078": 246684, "090": 144972, "091": 201147}
END = dict(zip("119a 119b 078a 078c 090a 090b 091a 091b".split(),
               [33440, 31580, 35570, 36143, 36851, 32480, 31520, 29540]))
# Tenths of seconds on the pressure clock, before adding the 1 s guard.
FAULT = {"119a": [(0, 12)], "119b": [(0, 12), (10212, 10213), (28198, 28198)],
         "078a": [(0, 12), (39991, 39991)], "090b": [(0, 10)], "091b": [(0, 11)]}


def read(path):
    tags = {f'"{name}"'.encode(): tag for tag, name in S06.items()}
    marks = defaultdict(list)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("wrong S429C")
    with path.open("rb") as stream:
        next(stream)
        for line in stream:
            _, time, name, _ = line.split()
            if name in tags:
                marks[tags[name]].append(round(Decimal(time.decode())*NS))
    for tag, values in sorted(marks.items()):
        print("marks", tag, len(values), len(set(values)))
    return {tag: np.unique(values) for tag, values in marks.items()}


def sensor(tag, now, recipient):
    """Centiseconds on the local sensor clock or None outside coverage."""
    lo, hi = now-12000, now+3000*recipient
    if tag == "078c" and hi >= 1634600:
        return None
    if tag == "091a" and hi >= 643200:
        if lo < 644323:
            return None
        lo, hi, now = lo-1123, hi-1123, now-1123
    if lo < 0 or hi >= END[tag]*100:
        return None
    if recipient and any(lo <= (y+10)*10 and hi >= (x-10)*10
                         for x, y in FAULT.get(tag, [])):
        return None
    return now


def rhythm(times, now):
    end = times.searchsorted(now, side="right")
    if end < 11 or now-times[end-1] > 2*NS:
        return None
    train = times[end-11:end]
    gaps = np.diff(train)
    if min(gaps) < NS//10 or max(gaps) > 2*NS:
        return None
    tight = 10*sorted(gaps[5:])[2] <= 9*sorted(gaps[:5])[2]
    return tight, train-now


def shared(a, b):
    delta = (a[:, None]-b).ravel()
    x = np.sort(delta[abs(delta) <= 3*NS])
    return np.any(x[3:]-x[:-3] <= NS//250)


def sample(marks, depth, shift, details):
    rows = {}
    for day, offset in OFFSET.items():
        pair = sorted(k for k in S06 if k.startswith(day))
        for b, a in (pair, pair[::-1]):
            counts = Counter()
            delta = (offset+shift*100)*(1 if b == pair[1] else -1)
            for t in range(30, int(marks[b][-1]//NS)+1, 30):
                now = sensor(b, t*100, True)
                if now is None or sensor(a, t*100+delta, False) is None:
                    counts["coverage"] += 1
                    continue
                k = now//10
                p = depth[b]
                z = p[[k-600, k-300, k-50, k]]
                if not np.isfinite(z).all() or min(z[[0, 1, 3]]) < 100:
                    counts["depth"] += 1
                    continue
                first, last = z[1]-z[0], z[3]-z[1]
                if min(abs(first), abs(last)) < 3 or first*last <= 0:
                    counts["trend"] += 1
                    continue
                at = t*NS+delta*(NS//100)
                own = rhythm(marks[b], t*NS)
                cue = rhythm(marks[a], at)
                stale = rhythm(marks[a], at-120*NS)
                if None in (own, cue, stale):
                    counts["rhythm"] += 1
                    continue
                if shared(own[1], cue[1]):
                    counts["shared"] += 1
                    continue
                brake = 2*abs(last) <= abs(first)
                underway = (z[3]-z[2])*last < 0
                base = .25 if brake or own[0] else .10
                if k+300 >= len(p) or not np.isfinite(p[k+300]):
                    counts["missing tight" if cue[0] else "missing other"] += 1
                    continue
                travel = np.sign(last)*(p[k+300]-z[3])
                rows[b, t] = (base, int(cue[0]), int(stale[0]), int(brake),
                              int(underway), int(travel <= -3))
                counts["kept"] += 1
                if details:
                    print("case", shift, b, t, *rows[b, t], *z, travel)
            print("pool", shift, b, sum(counts.values()), dict(counts))
    return rows


def score(rows, shift):
    means = {}
    clean, gated = [], []
    for key in [*sorted(S06), *OFFSET]:
        values = [row for (b, t), row in rows.items() if b.startswith(key)]
        if not values:
            print("empty", key)
            continue
        base, cue, stale, brake, moving, y = np.array(values).T
        forecasts = np.array([base, base+.15*cue, base+.15*stale])
        losses = (forecasts-y)**2
        early = (forecasts-brake)**2
        alarm = forecasts[1] >= .25
        print("score", shift, key, len(y), int(cue.sum()), int(y.sum()), int(cue@y),
              sum(alarm & (y == 0)), sum(~alarm & (y == 1)), *losses.mean(1))
        if key in OFFSET:
            means[key] = np.r_[losses.mean(1), early[:2].mean(1)]
            keep = moving == 0
            gated.append(np.mean((base+.15*cue*keep-y)**2))
            print("underway", key, int(moving.sum()), int(moving@cue),
                  int((moving*cue)@y), gated[-1])
            if any(keep):
                clean.append(losses[:, keep].mean(1))
                print("not turning", key, sum(keep), int(cue@keep), *clean[-1])
    print("dates", shift, len(means), *np.mean(list(means.values()), axis=0))
    if gated:
        print("fixed sample", shift, np.mean(gated))
    if clean:
        print("clean", shift, len(clean), *np.mean(clean, axis=0))
    for day in means:
        print("omit", day, *np.mean([v for d, v in means.items() if d != day], axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    marks = read(args.table)
    depth = {tag: load_depth(args.root, tag) for tag in S06}
    nominal = sample(marks, depth, 0, args.rows)
    score(nominal, 0)
    for shift in (-2, 2):
        other = sample(marks, depth, shift, args.rows)
        common = nominal.keys() & other.keys()
        print("removed added changed", shift, len(nominal)-len(common),
              len(other)-len(common), sum(nominal[k][1] != other[k][1] for k in common))
        score(other, shift)
