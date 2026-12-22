"""Can an earlier count change beat both histories and a late control?"""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import file_digest
import math
from pathlib import Path

import numpy as np
import rdata

S = 10**9
PINS = {
    "S429C/clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "S299R/Supplement_data.csv": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
    "S148M/Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}
# Origin UTC seconds after midnight of the first day, as in T-119 and #385.
START = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
WINDOW = {"182": (63360, 80280), "186": (85200, 101520)}
MODELS = ("zero", "repeat", "common", "early", "late", "stale")


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(name)
    return path


def clicks(root):
    keep = {f'"sw17_{k}"'.encode(): k for k in START}
    data = {k: {} for k in START}
    duplicates = Counter()
    with checked(root, "S429C/clall.txt").open("rb") as stream:
        next(stream)
        for line in stream:
            _, sec, tag, _ = line.split()
            if tag not in keep:
                continue
            k = keep[tag]
            u = START[k]*S + round(float(sec)*S)
            if u in data[k]:
                duplicates[k] += 1
            else:
                data[k][u] = None
    print("duplicate times removed", dict(duplicates))
    return {k: sorted(v) for k, v in data.items()}


def positions(root):
    tables = defaultdict(dict)
    with checked(root, "S299R/Supplement_data.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k = r["ind"].removeprefix("sw17_")
            if k not in START or r["label"] not in ("BUZZ", "RC"):
                continue
            u = round(float(r["sfromtot"])*S)
            base = datetime(2017, 7, 1 if k.startswith("182") else 5)
            if (datetime.fromisoformat(r["GMTtime"])-base).total_seconds() != START[k]+u//S:
                raise ValueError("unexpected UTC origin")
            xyz = tuple(float(r[x]) if r[x] not in ("NA", "") else math.nan
                        for x in ("Lat_whale", "Lon_whale", "depth_first"))
            t = START[k]*S + u
            if all(map(math.isfinite, xyz)) and t >= WINDOW[k[:3]][0]*S:
                tables[k].setdefault(t, xyz)
    return {k: (sorted(table), table) for k, table in tables.items()}


def pressure(root):
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    path = checked(root, "S148M/Manuscript_mtab_etab.Rd")
    frame = rdata.read_rda(path, constructor_dict=classes)["mtab"]
    tables = defaultdict(dict)
    for k in START:
        day = 1 if k[:3] == "182" else 5
        epoch = datetime(2017, 7, day, tzinfo=timezone.utc).timestamp()
        for row in frame[frame.Tag_ID == "sw17_"+k].itertuples():
            # Actual start, including tenths of seconds. Key by completion.
            start = round((row.Start_UTC-epoch)*1000)
            if start >= WINDOW[k[:3]][0]*1000:
                if start+60000 in tables[k]:
                    raise ValueError("duplicate minute")
                tables[k][start+60000] = float(row.depth_mean)
    return {k: (sorted(table), table) for k, table in tables.items()}


def chord(a, b):
    x, y, z = a
    u, v, w = b
    rad = math.radians
    h = (math.sin(rad(x-u)/2)**2 +
         math.cos(rad(x))*math.cos(rad(u))*math.sin(rad(y-v)/2)**2)
    return math.sqrt((z-w)**2+4*(6371000-z)*(6371000-w)*h)


def context(keys, tracks, minutes, t, error):
    pos, ages, depths = [], [], []
    for k in keys:
        ticks, data = tracks[k]
        i = bisect_right(ticks, (t-90)*S)-1
        if i < 0 or ticks[i] < (t-300)*S:
            return "no recent pair"
        ages.append(t-ticks[i]/S)
        pos.append(data[ticks[i]])
    d = chord(*pos)
    uncertainty = 2*error + 10*(sum(ages)+6)
    if d-uncertainty <= 1600*6:
        return "late could arrive"
    h = math.ceil(2+(d+uncertainty)/1400)+2
    if h > 80:
        return "early too old"
    for k in keys:
        ends, data = minutes[k]
        i = bisect_right(ends, t*1000)-1
        if (i < 1 or ends[i] < (t-60)*1000 or ends[i]-ends[i-1] != 60000
                or not all(math.isfinite(data[u]) for u in ends[i-1:i+1])):
            return "missing pressure"
        depths.extend((data[ends[i]], data[ends[i]]-data[ends[i-1]]))
    return h, d/1000, depths


def count(series, end, length):
    return bisect_left(series, end*S)-bisect_left(series, (end-length)*S)


def history(series, t):
    j = bisect_left(series, t*S)
    bins = [count(series, t-2*i, 2) for i in range(6)]
    recent = [t*S, *reversed(series[max(0, j-6):j])]
    gaps = [min(10, (u-v)/S) for u, v in zip(recent, recent[1:])]
    return [*bins, 2*count(series, t, 1)-bins[0], *gaps, *([10]*(6-len(gaps))),
            count(series, t, 60)]


def design(data, pair, shift=0, error=1000):
    streams, tracks, minutes = data
    low, high = WINDOW[pair]
    rows, stats = [], Counter()
    for first in ("a", "b"):
        a, b = pair+first, pair+("b" if first == "a" else "a")
        source = [u+shift*S for u in streams[a] if low*S <= u+shift*S < high*S]
        target = [u for u in streams[b] if low*S <= u < high*S]
        for tick, t in enumerate(range(low+180, high, 2)):
            state = context((a, b), tracks, minutes, t, error)
            if isinstance(state, str):
                stats[state] += 1
                continue
            h, km, depths = state
            x = history(target, t)
            cue = []
            for e in (t-h, t, t-h-60):
                total = count(source, e, 2)
                x.extend([total, count(source, e-2, 8)])
                cue.append(2*count(source, e, 1)-total)
            x.extend([count(source, t, 60), *depths, km, h, first == "a"])
            y = count(target, t+2, 2)
            rows.append([t, tick, y, *x, *cue])
    print(pair, "source shift", shift, "position error", error, "excluded", dict(stats),
          "eligible", len(rows), "of", high-low-180)
    if not rows:
        raise ValueError("no scoreable rows")
    return np.asarray(rows, dtype=float)


def ridge(train, test, columns, penalty):
    x = train[:, columns]
    y = train[:, 2]
    center, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1
    tx = (x-center)/scale
    beta = np.linalg.solve(tx.T@tx + len(x)*penalty*np.eye(len(columns)), tx.T@(y-y.mean()))
    return (test[:, columns]-center)/scale@beta + y.mean(), beta[-1]


def optimum(y, base, effect):
    """Oracle weight, using even the held answers. Clipping adds zero crossings."""
    moving = effect != 0
    roots = np.concatenate([(level-base[moving])/effect[moving]
                            for level in (0, y[moving])])
    candidates = np.unique(np.append(roots[np.isfinite(roots) & (roots >= 0)], 0.))
    best = (math.inf, 0.)
    for i in range(0, len(candidates), 64):
        weights = candidates[i:i+64]
        forecasts = np.maximum(0, base + weights[:, None]*effect)
        losses = np.abs(forecasts-y).mean(axis=1)
        j = np.argmin(losses)
        best = min(best, (float(losses[j]), abs(float(weights[j]))))
    return best


def hindsight(train, test, penalty, common):
    y = test[:, 2]
    base, _ = ridge(train, test, common, penalty)
    scale = train[:, -3].std()
    mean = train[:, -3].mean()
    z = (train[:, -3]-mean)/scale
    # Fit the common model twice, at fixed cue weights zero and one.
    adjusted = train.copy()
    adjusted[:, 2] -= z
    unit, _ = ridge(adjusted, test, common, penalty)
    effect = unit + (test[:, -3]-mean)/scale - base
    original, beta = ridge(train, test, common+[-3], penalty)
    np.testing.assert_allclose(base+beta*effect, original, rtol=1e-9, atol=1e-9)
    for name, u, v in (("ridge", base, effect), ("repeat", test[:, 3], test[:, -3])):
        err, weight = optimum(y, u, v)
        zero = np.mean(abs(y-np.maximum(0, u)))
        print("hindsight", name, "MAE, weight, % saved vs own zero slope",
              f"{err:.10f} {weight:.10f} {100*(1-err/zero):.8f}")


def score(pair, train, test, penalty, details):
    t, tick, y, prior, previous = test[:, :5].T
    total = test[:, 17]  # Three keys, then 14 history features.
    km, lag, source_a, early, late, stale = test[:, -6:].T
    common = list(range(3, test.shape[1]-3))
    predicted = [np.zeros(len(y)), prior]
    slopes = []
    for extra in ([], [-3], [-2], [-1]):
        raw, slope = ridge(train, test, common+extra, penalty)
        predicted.append(np.maximum(0, raw))
        if extra:
            slopes.append(slope)
    pred = np.column_stack(predicted)
    loss = abs(y[:, None]-pred)
    avg = loss.mean(0)
    print(pair, "penalty", penalty, "standardized slopes", np.round(slopes, 9))
    print("MAE", *[f"{z:.9f}" for z in avg])
    support = min(np.count_nonzero(early), np.count_nonzero(y)) >= 100
    passed = slopes[0] > 0 and avg[3] <= .99*min(np.delete(avg, 3))
    print(("pass" if passed else "fail") if support else "inconclusive")
    if not details:
        return
    hindsight(train, test, penalty, common)
    print("early changes", np.count_nonzero(early), "nonempty B", np.count_nonzero(y),
          "km", round(km.min(), 2), round(km.max(), 2), "H", lag.min(), lag.max())
    masks = {"a to b": source_a == 1, "b to a": source_a == 0,
             "active unchanged": (total > 0) & (early == 0),
             "changed": early != 0, "no A listings": total == 0,
             "prior B stable": prior == previous, "thin from first": tick % 90 == 0,
             "thin from 90th": (tick+1) % 90 == 0}
    for hour in sorted(set(t//3600)):
        masks[f"drop hour {int(hour)}"] = t//3600 != hour
    for label, mask in masks.items():
        part = loss[mask, 2:4]
        print(label, len(part), np.round(part.mean(0), 8) if len(part) else "empty")
    harm = loss[:, 3]-loss[:, 2]
    for j in (harm.argmin(), harm.argmax()):
        print("A", "a" if source_a[j] else "b", "t H cue B", int(t[j]), int(lag[j]),
              int(early[j]), int(y[j]), "forecasts", np.round(pred[j], 6),
              "harm", round(harm[j], 6))


def main(root):
    data = clicks(root), positions(root), pressure(root)
    print("models", *MODELS)
    for shift, error in ((0, 1000), (-2, 1000), (2, 1000), (0, 2000)):
        primary = not shift and error == 1000
        tables = {pair: design(data, pair, shift, error) for pair in WINDOW}
        for held, other in (("182", "186"), ("186", "182")):
            score(held, tables[other], tables[held], .01, primary)
            if primary:
                score(held, tables[other], tables[held], .1, False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
