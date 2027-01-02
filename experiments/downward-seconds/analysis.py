"""Elapsed seconds of fitted echo pieces, counting overlaps once."""
import csv
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "group-turns"
CLOCKS = np.r_[0, np.arange(-48,-14,3), np.arange(15,55,3)] * 60
HASHES = {
    'known': ('f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed',
              'f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de',
              '372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285'),
    'new': ('2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58',
            '7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0',
            '58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa')}




def records(panel, name, digest):
    path = ROOT / panel / (name+".csv")
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open() as f:
        return list(csv.DictReader(f))



def union(intervals):
    elapsed, end = 0, 0
    for a, b in sorted(intervals):
        elapsed += max(0, b-max(end, a))
        end = max(end, b)
    return elapsed


def coverage(t, w, clip):
    if clip:
        keep = (t > 360) & (t <= 1080)
    else:
        keep = (t >= 390) & (t <= 1050)
    selected = list(zip(t[keep], w[keep]))
    down, up, any_fit = [], [], []
    for c, slope in selected:
        interval = (max(360, c-30), min(1080, c+30))
        any_fit.append(interval)
        if slope >= .3:
            down.append(interval)
        if slope <= -.3:
            up.append(interval)
    d, u = union(down), union(up)
    both = d + u - union(down + up)
    result = d, u, both, union(any_fit), d-both

    # Check by expanding each uncut minute on an integer time axis.
    marks = np.zeros((3, 1200), dtype=bool)
    for center, slope in zip(t, w):
        inside = (360 < center <= 1080) if clip else (center-30 >= 360 and center+30 <= 1080)
        if inside:
            marks[1+int(slope >= .3)-int(slope <= -.3), center-30:center+30] = True
    high, flat, low = marks[:, 360:1080]
    assert result == (low.sum(), high.sum(), (low & high).sum(),
                      (low | flat | high).sum(), (low & ~high).sum())
    return result


def history(t, w, offset):
    u = t + offset
    past = w[(u > -900) & (u <= 0)]
    net = ((past >= .3).sum()-(past <= -.3).sum())/(len(past)+3)
    return net, ((u > -360) & (u <= 0)).sum()


def read(panel):
    enc, scores, pieces = [records(panel, f, sha) for f, sha in
                           zip(("encounters", "moments", "pieces"), HASHES[panel])]
    parts, verify = defaultdict(list), {}
    for v in pieces:
        parts[v["encounter"]].append((int(v["at"]), float(v["way"])))
    for v in scores:
        assert v["whole"] == "1"
        verify[v["encounter"], int(v["moment"])] = [int(v[k]) for k in ("sinking", "rising", "level")]
    rows, blocks = [], []
    for e in enc:
        assert not e["holes"]
        i = e["encounter"]
        start = float(e["clock"])
        dates = {datetime.fromtimestamp(start+j, timezone.utc).date().isoformat()
                 for j in (-7200, 0, 7200)}
        group = dates.copy()
        for b in blocks[:]:
            if b & group:
                group.update(b)
                blocks.remove(b)
        blocks.append(group)
        at = np.array([a for a, w in parts[i]], int)
        w = np.array([w for a, w in parts[i]])
        prior, main, clipped = [], [], []
        for m in CLOCKS:
            t = at-m
            v = w[(t > 360) & (t <= 1080)]
            assert [(v >= .3).sum(), (v <= -.3).sum(), (abs(v) < .3).sum()] == verify[i, m]
            prior.append([history(t, w, j) for j in (0, 30)])
            main.append(coverage(t, w, False))
            clipped.append(coverage(t, w, True))
        prior = np.asarray(prior)
        mask = (prior[1:, :, :] <= prior[0]+1e-9).all(axis=-1)
        rows.append({"masks": mask.T, "main": np.array(main), "clip": np.array(clipped),
                     "dep": e["deployment"], "dates": dates})
    for row in rows:
        row["group"] = min(next(g for g in blocks if g & row["dates"]))
    n = sum(r["masks"][0].any() for r in rows)
    assert (len(rows), n) == {"new": (73, 59), "known": (87, 61)}[panel]
    return rows


def compare(rows, name, metric="main", strict=None, same=False):
    diff, ids, deps = [], [], []
    for r in rows:
        if same and not r["masks"][0].any():
            continue
        mask = r["masks"][strict] if strict is not None else np.ones(26, bool)
        if mask.any():
            y = r[metric]
            diff.append(y[0]-y[1:][mask].mean(axis=0))
            ids.append(r["group"])
            deps.append(r["dep"])
    diff, deps = np.array(diff), np.array(deps)
    blocks, group = np.unique(ids, return_inverse=True)
    k = len(blocks)
    totals = np.stack([diff[group == b].sum(axis=0) for b in range(k)])
    counts = np.bincount(group)
    rng = np.random.default_rng(438660)
    wt = rng.multinomial(k, np.full(k, 1/k), size=50000)
    draws = (wt @ totals)/(wt @ counts)[:, None]
    low, high = np.percentile(draws, (2.5, 97.5), axis=0)
    print(name, "n", len(diff), "blocks", k)
    print("down up both any down_only")
    for label, v in zip(("mean", "lo", "hi"), (diff.mean(axis=0), low, high)):
        print(label, *(f"{a:+.3f}" for a in v))
    omitted = {str(d): diff[deps != d, 0].mean() for d in np.unique(deps)}
    print("leave deployment", " ".join(f"{d} {x:+.2f}" for d, x in omitted.items()))
    if name == "strict":
        print("minute supported" if low[0] >= 60 and min(omitted.values()) >= 60
              else "minute retired" if high[0] < 60 else "unresolved")


if __name__ == "__main__":
    assert coverage(np.array([400, 420, 430]), np.array([.5, .3, -.4]), False) == (80, 60, 50, 90, 30)
    for panel in ("new", "known"):
        print(panel)
        sample = read(panel)
        compare(sample, "all")
        compare(sample, "all on supported encounters", same=True)
        compare(sample, "strict", strict=0)
        compare(sample, "strict with clipped edges", metric="clip", strict=0)
        compare(sample, "prior 30 seconds earlier", strict=1)
