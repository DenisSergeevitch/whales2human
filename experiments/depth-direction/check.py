"""Rebuild T-1581 with time buckets and augmented least squares."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

# Tag times in seconds on the first clock of each deployment.
OFFSETS = {
    "sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84,
    "sw15_090a": 0, "sw15_090b": 1449.72, "sw18_140a": 0, "sw18_140b": 2093.46,
    "sw19_241a": 0, "sw19_241b": 4230.11, "sw21_215a": 0, "sw21_215b": 13570.05,
}
NS = 1_000_000_000


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong release for {path.name}")


def bucket(path):
    verify(path, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    result = {tag: defaultdict(list) for tag in OFFSETS}
    offsets = {tag: round(dt*NS) for tag, dt in OFFSETS.items()}
    with path.open(newline="") as f:
        rows = csv.reader(f, delimiter=" ")
        next(rows)
        for loc, s, tag, z in rows:
            if tag in result:
                tick = round(Decimal(s)*NS) + offsets[tag]
                result[tag][tick//(10*NS)].append((tick, float(z) if z != "NA" else np.nan, int(loc)))
    return result


def summarize(group):
    if len(group) < 2:
        return None
    t, z, loc = zip(*sorted(group))
    if t[-1]-t[0] < 6*NS or not np.isfinite([z[0], z[-1]]).all():
        return None
    speed = (z[-1]-z[0]) / ((t[-1]-t[0]) / (10*NS))
    gaps = np.diff(t)
    valid = (len(gaps) >= 5 and np.isfinite(z).all() and
             np.all((gaps >= 250000000) & (gaps <= 1500000000)))
    return t, z[-1], loc, speed, np.median(gaps), valid


def shared(left, right):
    delta = np.subtract.outer(left, right)
    d = np.sort(delta[np.abs(delta) <= 3*NS])
    count = np.searchsorted(d, d+4000000, side="right") - np.arange(d.size)
    peak = count.max(initial=0)
    return peak >= 4 and 5*peak >= min(len(left), len(right))


def reconstruct(data):
    for day in sorted({tag[:-1] for tag in data}):
        tags = [t for t in data if t[:-1] == day]
        starts = set(data[tags[0]]) & set(data[tags[1]])
        for t in sorted(k for k in starts if k % 4 == 0):
            bins = {s: [summarize(data[s][t+i]) for i in range(3)] for s in tags}
            if not all(b and b[-1] for track in bins.values() for b in track):
                continue
            if shared(*(np.concatenate([b[0] for b in bins[s]]) for s in tags)):
                continue
            for caller, other in [tags, tags[::-1]]:
                a, b = bins[caller], bins[other]
                za, zb = a[2][1], b[2][1]
                if za < 100 or zb < 100 or abs(za-zb) < 10:
                    continue
                sign = np.sign(za-zb)
                q = np.clip(np.log(a[0][4]/a[1][4])/np.log(1.2), -1, 1)
                gaps = [h[4]/NS for h in b+a]
                gaps[3:5] = sorted(gaps[3:5])
                x = [sign*h[3] for h in a+b] + [za, zb, abs(zb-za), sign] + gaps
                key = (day, caller[-1]+other[-1], t*10, a[-1][2][-1], b[-1][2][-1])
                target = summarize(data[other][t+3])
                ends = (target[2][0], target[2][-1]) if target else (None, None)
                y = target[3]*sign if target else np.nan
                yield key + ends, q, y, x, (a[-1][0][-1], b[-1][0][-1])


def refit(x, y, train):
    center = np.average(x[train], axis=0)
    sd = np.sqrt(np.average((x[train]-center)**2, axis=0))
    sd[sd == 0] = 1
    design = np.column_stack((np.ones(len(y)), (x-center)/sd))
    penalty = np.sqrt(10)*np.identity(design.shape[1])[1:]
    coef = np.linalg.lstsq(np.vstack((design[train], penalty)),
                           np.r_[y[train], np.zeros(len(sd))], rcond=None)[0]
    return design @ coef


def pressure(root):
    from scipy.io import loadmat

    pins = Path(__file__).resolve().parents[1] / "frame-qc" / "files.tsv"
    hashes = dict(line.split()[:2] for line in pins.read_text().splitlines())
    flags = {"sw14_119a": 33470, "sw14_119b": 31620, "sw15_061b": 26830, "sw15_090b": 32485}
    result = {}
    for tag in list(OFFSETS)[:6]:
        name = tag + "prh10.mat"
        verify(root / name, hashes[name])
        data = loadmat(root / name, variable_names=["p", "fs"], squeeze_me=True)
        if data["fs"] != 10 or data["p"].ndim != 1:
            raise ValueError(name)
        stop = (flags[tag]-30)*10 if tag in flags else None
        result[tag] = np.asarray(data["p"][:stop], dtype=float)
    return result


def local(tag, ns):
    """Return the index at or before a time on the first tag clock."""
    return (ns-round(OFFSETS[tag]*NS)) // (NS//10)


def check_pressure(root, keys, ticks, x, observed, base, fixed):
    traces = pressure(root)
    target = np.full(len(keys), np.nan)
    diffs = defaultdict(list)
    for i, (day, pair, start, *_) in enumerate(keys):
        a, b = (day+c for c in pair)
        if b not in traces:
            continue
        end = (start+40)*NS
        if any(local(tag, end) > len(traces[tag]) for tag in (a, b)):
            continue
        for tag, when, depth in zip((a, b), ticks[i], x[i, 6:8]):
            diffs[tag].append(abs(traces[tag][local(tag, when)]-depth))
        # Include the first sample at or after issue.
        start_index = local(b, end-10*NS-1) + 1
        z = traces[b][start_index:start_index+100]
        if len(z) == 100 and np.isfinite(z).all():
            target[i] = x[i, 9] * (z[-1]-z[0]) * 100/99
    for tag, values in sorted(diffs.items()):
        print(tag, "median / max absolute depth difference", np.median(values), max(values))
    dates = np.array([key[0] for key in keys])
    for name, mask in [("scored", observed), ("missing", ~observed), ("all", np.ones_like(observed))]:
        scores = []
        for day in sorted(set(dates))[:3]:
            use = mask & (dates == day) & np.isfinite(target)
            mse = [np.mean((p[use]-target[use])**2) for p in (base, fixed)]
            print(name, day, use.sum(), "of", (mask & (dates == day)).sum(), np.array(mse))
            scores.append(mse)
        print(name, "equal dates", np.mean(scores, axis=0))
        use = mask & np.isfinite(target)
        print("pooled median absolute error", np.median(abs(base[use]-target[use])),
              np.median(abs(fixed[use]-target[use])))


def main(source, saved, sensors=None):
    keys, q, y, x, ticks = zip(*reconstruct(bucket(source)))
    q, y, x = map(np.array, (q, y, x))
    days = np.array([key[0] for key in keys])
    observed = np.isfinite(y)
    base = np.empty_like(y)
    learned = np.empty_like(y)
    errors = []
    for day in sorted(set(days)):
        train = (days != day) & observed
        pred = refit(x, y, train)
        use = days == day
        base[use] = pred[use]
        beta = np.sum(q[train]*(y[train]-pred[train]))/np.sum(q[train]**2)
        learned[use] = pred[use]+q[use]*max(0, beta)
        ok = use & observed
        errors.append([np.mean((y[ok]-pred[ok]-k*q[ok])**2) for k in (0, .5)])
        print(day, "issued / scored, unrestricted weight", use.sum(), ok.sum(), beta)
    fixed = base + .5*q
    found = {key: i for i, key in enumerate(keys) if observed[i]}
    if len(found) != observed.sum():
        raise ValueError("Duplicate locator")
    with saved.open(newline="") as f:
        for row in list(csv.reader(f))[1:]:
            key = (*row[:2], *map(int, row[2:7]))
            i = found.pop(key)
            np.testing.assert_allclose(list(map(float, row[7:])),
                                       [q[i], y[i], base[i], fixed[i], learned[i]],
                                       rtol=0, atol=1e-9, err_msg=str(key))
    if found:
        raise ValueError(f"{len(found)} missing locators")
    print("verified", observed.sum(), "equal-date MSE", np.mean(errors, axis=0))
    if sensors:
        check_pressure(sensors, keys, ticks, x, observed, base, fixed)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
