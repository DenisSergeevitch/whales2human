"""Sliding a 12-minute window, with the same comparison clocks throughout."""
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


def read(panel):
    enc, mom, pieces = [records(panel, f, sha) for f, sha in
                        zip(("encounters", "moments", "pieces"), HASHES[panel])]
    lists, checks = defaultdict(list), defaultdict(dict)
    for r in pieces:
        lists[r["encounter"]].append((int(r["at"]), float(r["way"])))
    for r in mom:
        checks[r["encounter"]][int(r["moment"])] = r
    checked = 0
    for r in enc:
        i = r["encounter"]
        times = checks[i]
        stamp = float(r["clock"])
        days = {datetime.fromtimestamp(stamp+t, timezone.utc).date().isoformat()
                for t in (-7200, 0, 7200)}
        if (r["holes"] or len(r["clicks"].split()) != 280 or
                (r["deployment"] == "dep04_s9" and max(days) >= "2020-04-02") or
                any(times[t]["whole"] != "1" for t in CLOCKS)):
            print("excluded", panel, i)
            continue
        x = np.array(sorted(lists[i])).reshape(-1, 2)
        at, way = x.T
        counts = np.column_stack((way <= -.3, abs(way) < .3, way >= .3))
        cumul = np.vstack((np.zeros(3, int), np.cumsum(counts, axis=0)))

        def window(start, end):
            lo = np.searchsorted(at, CLOCKS + 60*start, side="right")
            hi = np.searchsorted(at, CLOCKS + 60*end, side="right")
            up, flat, down = (cumul[hi]-cumul[lo]).T
            return (down-up)/(up+flat+down+3)

        fixed = window(6, 18)
        for j, t in enumerate(CLOCKS):
            q = times[t]
            v = way[(at > t+360) & (at <= t+1080)]
            want = [int(q[k]) for k in ("rising", "level", "sinking")]
            assert [(v <= -.3).sum(), (abs(v) < .3).sum(), (v >= .3).sum()] == want
            assert abs(fixed[j] - float(q["net"])) <= .00005001
            checked += 1
        values = np.stack([window(a, a+12) for a in range(13)])
        # Independent direct sum at the call across the entire lag grid.
        for a in range(13):
            v = way[(at > a*60) & (at <= (a+12)*60)]
            assert values[a, 0] == (sum(v >= .3)-sum(v <= -.3))/(len(v)+3)
        # As in group-turns/details.md. Distinguish moved S1, S3 and S9.
        dep, station, *_ = r["deployment"].split("_")
        if station in {"s1", "s3", "s9"} and int(dep[-2:]) >= 3:
            station += " moved"
        yield dict(dates=days, station=station,
                   fixed=fixed, scan=values, shorter=window(8, 16), panel=panel)
    print("verified", panel, checked, "whole moments")


def samples():
    rows = [*read("known"), *read("new")]
    blocks = []
    for row in rows:
        merged = row["dates"].copy()
        for group in blocks[:]:
            if merged & group:
                merged.update(group)
                blocks.remove(group)
        blocks.append(merged)
    for row in rows:
        row["block"] = min(next(g for g in blocks if g & row["dates"]))
    known, new = [[r for r in rows if r["panel"] == p] for p in ("known", "new")]
    held = {r["block"] for r in new}
    other = [r for r in known if r["block"] not in held]
    assert (len(new), len(known), len(other)) == (73, 87, 66)
    return new, other


def peaks(v):
    return np.flatnonzero(v >= np.max(v)-1e-12)


def simultaneous(point, draws):
    noise = draws-point
    gap = np.ptp(noise, axis=1)
    brute = np.max(np.abs(noise[:100, :, None]-noise[:100, None, :]), axis=(1, 2))
    assert np.allclose(brute, gap[:100])
    width = np.quantile(gap, .95, method="higher")
    return width, np.flatnonzero(max(point)-point <= width+1e-12)


def view(rows, symmetric=False):
    mask = (CLOCKS != 0) & (CLOCKS <= 45*60)
    if symmetric:
        mask &= CLOCKS >= -45*60

    def diff(x):
        return x[..., 0]-x[..., mask].mean(axis=-1)

    y = np.stack([diff(r["scan"]) for r in rows])
    point = y.mean(axis=0)
    original = np.stack([r["fixed"] for r in rows])
    print("\n", rows[0]["panel"], "n", len(rows), "controls", mask.sum())
    print("original call, 26 controls, difference",
          *(f"{x:.6f}" for x in (original[:, 0].mean(), original[:, 1:].mean(),
                                 original[:, 0].mean()-original[:, 1:].mean())))
    short = np.mean([diff(r["shorter"]) for r in rows])
    print("8-16 descriptive", f"{short:.6f}")

    names, group = np.unique([r["block"] for r in rows], return_inverse=True)
    unit = np.stack([y[group == g].sum(axis=0) for g in range(len(names))])
    count = np.bincount(group)
    rng = np.random.default_rng(438612)
    weights = rng.multinomial(len(names), np.full(len(names), 1/len(names)), size=50000)
    draws = weights @ unit / (weights @ count)[:, None]
    width, candidates = simultaneous(point, draws)
    best = draws >= draws.max(axis=1, keepdims=True) - 1e-12
    share = (best / best.sum(axis=1, keepdims=True)).mean(axis=0)
    print("dates connected", len(names), "max", peaks(point), "width", f"{width:.6f}",
          "retained", candidates)
    print("start end difference bootstrap_peak_share")
    for j in range(13):
        print(j, j+12, f"{point[j]:+.6f} {share[j]:.5f}")

    def omissions(labels):
        return {label: peaks(y[labels != label].mean(axis=0)).tolist()
                for label in sorted(set(labels.tolist()))}

    leave = omissions(np.array([r["block"] for r in rows]))
    print("omit date block", leave)
    print("omit station", omissions(np.array([r["station"] for r in rows])))
    any_in = any(3 <= j <= 9 for j in candidates)
    all_in = all(3 <= j <= 9 for j in [*candidates, *(v for s in leave.values() for v in s)])
    # Additional diagnostic. Calibrate separately by spread of each
    # difference, still looking simultaneously at all 78 differences.
    i, j = np.triu_indices(13, k=1)
    contrast = point[i]-point[j]
    centered = draws[:, i]-draws[:, j]-contrast
    scale = np.std(centered, axis=0, ddof=1)
    assert (scale > 0).all()
    bound = np.quantile(np.max(abs(centered/scale), axis=1), .95, method="higher")
    rejected = set(j[contrast > bound*scale]) | set(i[contrast < -bound*scale])
    print("additional scaled band", f"{bound:.4f}",
          [k for k in range(13) if k not in rejected])
    print("precise" if all_in else "unresolved" if any_in else "contrary")


if __name__ == "__main__":
    assert len(simultaneous(np.ones(13), np.ones((10, 13)))[1]) == 13
    for panel in samples():
        view(panel)
        view(panel, True)
